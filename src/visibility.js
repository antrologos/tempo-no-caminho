/* As URLs de contingência são fixas. A escolha das estações é local. */
const Visibility = (() => {
  const base = 'https://mesonet.agron.iastate.edu';
  const currents = base + '/api/1/currents.geojson?network=BR__ASOS';
  const catalogue = base + '/geojson/network/BR__ASOS.geojson';
  const world = base + '/cgi-bin/request/asos.py?data=metar&hours=1&latlon=yes&elev=yes&format=tdf&tz=UTC&report_type=3&report_type=4';
  let stations = null, reports = [], request = null, next = 0, timer, failed = false;
  let worldAfter = 0;
  let summary = '';
  const option = $('#pref-visibility'), output = $('#station-visibility');
  const nearby = Nearby.nearby;

  function elevations(collection){
    const elevations = new Map();
    for(const f of collection.features){
      const p = f.properties || {};
      if(Number.isFinite(p.elevation) && p.online !== false) elevations.set(f.id || p.sid, p.elevation);
    }
    if(!elevations.size) throw new Error('Cadastro de estações indisponível');
    return elevations;
  }

  // Mesmas unidades e censuras que lab/visibility.py. Um vento variável
  // ou uma tendência posterior não pode ser confundido com a medição.
  function rangeOf(raw){
    const token = raw.match(/\b(?:\d{3}|VRB)\d{2,3}(?:G\d{2,3})?(?:KT|MPS)\s+(?:\d{3}V\d{3}\s+)?(CAVOK|\d{4}(?:NDV)?|[MP]?(?:\d{1,2} )?\d{1,2}(?:\/\d{1,2})?SM)(?=\s|$|=)/)?.[1];
    if(!token) return null;
    if(!token.endsWith('SM')){
      const code = token.replace(/NDV$/, '');
      if(code === 'CAVOK' || code === '9999') return {metres:10000,bound:'min'};
      return {metres:Number(code),bound:code === '0000' ? 'max' : ''};
    }
    const parts = token.match(/^([MP]?)(?:(\d+) )?(\d+)(?:\/(\d+))?SM$/);
    const [,prefix,whole,n,d] = parts;
    if(whole && (prefix || !d) || d && !(+n > 0 && +n < +d)) return null;
    const miles = Number(whole || 0) + Number(n)/Number(d || 1);
    if(!(miles > 0 && miles <= 60)) return null;
    const m = miles * 1609.344;
    if(prefix === 'M') return {metres:Math.ceil(m),bound:'below'};
    if(prefix === 'P') return {metres:Math.floor(m),bound:'above'};
    if(miles === 10 && /\bAUTO\b/.test(raw)) return {metres:Math.floor(m),bound:'atleast'};
    return {metres:Math.round(m),bound:''};
  }

  function observation(p, alt, country){
    if(!Number.isFinite(alt) || alt < -500 || alt > 6000) return null;
    if(!Number.isFinite(p.lat) || !Number.isFinite(p.lon) || Math.abs(p.lat) > 90 || Math.abs(p.lon) > 180) return null;
    const time = /(?:Z|[+-]\d\d:\d\d)$/.test(p.utc_valid) ? Date.parse(p.utc_valid) : NaN;
    if(!Number.isFinite(time)) return null;
    const message = String(p.raw || '');
    if(!message || /\$|\bVISNO\b/.test(message)) return null;
    const raw = message.split(/\b(?:RMK|TEMPO|BECMG|NOSIG|PROB\d{2})\b/)[0];
    if(/\bNIL\b/.test(raw)) return null;
    const header = raw.match(/^(?:(?:METAR|SPECI)\s+)?(?:COR\s+)?([A-Z][A-Z0-9]{3})\s+(\d{6})Z\b/);
    const utc = new Date(time).toISOString();
    if(!header || header[1] !== p.station || header[2] !== utc.slice(8,10)+utc.slice(11,13)+utc.slice(14,16)) return null;
    const range = rangeOf(raw);
    if(!range) return null;
    const wx = /\bPWINO\b/.test(message) || /\bCAVOK\b/.test(raw) ? '' : raw;
    const fogType = wx.match(/\b(?:MI|BC|PR|FZ)?FG\b/)?.[0] || '', mist = /\bBR\b/.test(wx);
    return {id:p.station, country, name:p.name || p.station, time, lat:p.lat, lon:p.lon, source:'IEM',
      alt, ...range, fogType, fog:!!fogType, mist, low:range.metres < 2000 && !['above','atleast'].includes(range.bound)};
  }

  function decode(p, heights){
    if(!p || !/^[A-Z]{4}$/.test(p.station) || !heights.has(p.station)) return null;
    return observation(p, heights.get(p.station), 'BR');
  }

  function decodeWorld(text, now){
    const lines = text.split(/\r?\n/);
    const header = lines.findIndex(row => !row.startsWith('#'));
    if(lines[header] !== 'station\tvalid\tlon\tlat\televation\tmetar') return [];
    const latest = new Map();
    for(let i=header+1; i<lines.length; i++){
      const parts = lines[i].split('\t');
      if(parts.length !== 6) continue;
      const [code,stamp,lon,lat,alt,raw] = parts;
      if(!/^(?:[A-Z0-9]{3}|[A-Z][A-Z0-9]{3})$/.test(code) ||
         !/^\d{4}-\d\d-\d\d \d\d:\d\d$/.test(stamp)) continue;
      const utc_valid = stamp.replace(' ','T')+':00Z', time = Date.parse(utc_valid);
      if(!(time <= now && time > now-HOUR) || new Date(time).toISOString().slice(0,16) !== utc_valid.slice(0,16)) continue;
      // IEM omite o K inicial nos identificadores dos EUA contíguos.
      // O código completo e o dia/hora devem coincidir no próprio boletim.
      const station = code.length === 3 ? 'K'+code : code;
      const corrected = /\bCOR\b/.test(raw.split(/\bRMK\b/)[0]);
      const prev = latest.get(station);
      if(prev && (prev.time > time || prev.time === time && prev.corrected && !corrected)) continue;
      let obs = [lat,lon,alt].every(v => /^-?\d+(?:\.\d+)?$/.test(v)) ?
        observation({station,utc_valid,lat:+lat,lon:+lon,raw}, +alt, '') : null;
      if(prev && prev.time === time && prev.corrected === corrected && (!prev.obs || prev.row !== lines[i])) obs = null;
      latest.set(station,{time,corrected,obs,row:lines[i]});
    }
    return Array.from(latest.values(),entry=>entry.obs).filter(Boolean);
  }

  async function fetchWorld(signal, started){
    const ctl = new AbortController(), abort = () => ctl.abort();
    if(signal.aborted) abort();
    signal.addEventListener('abort', abort, {once:true});
    const timeout = setTimeout(abort,15000);
    try{
      const r = await fetch(world, {signal:ctl.signal,credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',cache:'no-store'});
      if(ctl.signal.aborted) return [];
      // Ancorar na mesma rodada do timer. A latência do download não
      // obriga a aguardar outra rodada inteira ao fim da hora.
      worldAfter = started + HOUR;
      if(!r.ok || Number(r.headers.get('Content-Length')) > 2000000) throw new Error('Lote IEM indisponível');
      const text = await r.text();
      if(text.length > 2000000) throw new Error('Lote IEM grande demais');
      return decodeWorld(text, Date.now());
    }finally{
      clearTimeout(timeout);
      signal.removeEventListener('abort', abort);
    }
  }

  const fogTypes = new Map([['MIFG','nevoeiro raso'], ['BCFG','bancos de nevoeiro'],
                            ['PRFG','nevoeiro parcial'], ['FZFG','nevoeiro congelante']]);
  function visibilityText(o){
    if(o.bound === 'min') return 'pelo menos 10 km';
    if(o.bound === 'max') return 'menos de 50 m';
    if(o.metres == null) return 'alcance não informado';
    const prefix = o.bound === 'above' ? 'mais de ' : o.bound === 'below' ? 'menos de ' :
      o.bound === 'atleast' ? 'pelo menos ' : '';
    return prefix + (o.metres >= 2000 && !prefix ? nf(o.metres / 1000, 1) + ' km' : nf(o.metres) + ' m');
  }
  function describe(o, now){
    const condition = o.fog ? (fogTypes.get(o.fogType) || 'nevoeiro observado') + ' na estação' : o.mist ? 'névoa úmida na estação'
      : o.low ? 'visibilidade reduzida na estação' : 'visibilidade na estação';
    const range = visibilityText(o);
    const when = new Date(o.time).toISOString().slice(11,16) + ' UTC';
    const station = o.name === o.id ? o.id : o.name + ' (' + o.id + ')';
    return station + ', a ' + kmText(o.distance) + ' do km ' + nf(o.km,1) + ', desnível de ' + nf(o.delta) + ' m. ' +
      when + ' (há ' + Math.floor((now - o.time) / MIN) + ' min), ' + condition + ', ' + range + '.';
  }

  function display(message,brief=message){
    const line=$('#airport-brief');
    if(line && line!==output){
      line.hidden=!brief;
      if(line.textContent!==brief) line.textContent=brief;
    }
    output.hidden = !message;
    if(output.textContent !== message) output.textContent = message;
  }
  function cancel(){
    if(request){ request.abort(); next = 0; }
    request = null;
  }
  // O retângulo de cobertura brasileiro inclui países vizinhos. Consultar o
  // fuso local, quando disponível, antes de escolher o lote nacional menor.
  function domestic(points){
    if(!points.every(Nearby.inBrazil)) return false;
    if(typeof tzlookup !== 'function' || typeof zoneCountries === 'undefined') return true;
    return [points[0],points[points.length-1]].every(p=>{
      try{ return zoneCountries[tzlookup(p.lat,p.lon)] === 'BR'; }
      catch(_){ return false; }
    });
  }

  // Não substituir boletim útil por falha de rede, cache atrasado ou outra
  // cópia da mesma observação. No empate a fonte primária tem preferência.
  function accept(rows){
    const now = Date.now(), latest = new Map();
    for(const o of reports.concat(rows)){
      if(!(o.time <= now && o.time > now-HOUR)) continue;
      const prev = latest.get(o.id);
      if(!prev || o.time > prev.time || o.time === prev.time &&
          (o.source === prev.source || o.source === 'NOAA/AWC')) latest.set(o.id,o);
    }
    reports = Array.from(latest.values());
  }
  async function refresh(points){
    const current = request = new AbortController();
    const options = {signal:current.signal, timeout:15000};
    const started = Date.now();
    next = started + 10 * MIN;
    let primary = [], generated = NaN;
    try{
      if(typeof Snapshots !== 'undefined'){
        try{
          const snapshot = await Snapshots.get('visibility', {signal:current.signal});
          primary = Nearby.decode(snapshot, Date.now());
          generated = Date.parse(snapshot.generated_at);
        }catch(_){ /* tentar contingência */ }
        if(request !== current) return;
      }
      accept(primary);
      const now = Date.now();
      if(now-generated <= 12*MIN && nearby(primary, points, now).length){
        failed = false;
        return;
      }
      if(domestic(points)){
        const [index, data] = await Promise.all([
          stations || getJSON(catalogue, options).then(elevations),
          getJSON(currents, options)
        ]);
        if(request !== current) return;
        const received = Date.now();
        const parsed = data.features.map(f => decode(f.properties, index))
          .filter(o => o && o.time > received-HOUR && o.time <= received && Nearby.inBrazil(o));
        if(!parsed.length) throw new Error('Sem observações válidas');
        stations = index;
        accept(parsed);
      }else if(now >= worldAfter){
        const parsed = await fetchWorld(current.signal, started);
        if(request !== current) return;
        if(!parsed.length) throw new Error('Sem observações internacionais');
        accept(parsed);
      }else{
        failed = !reports.length;
        return;
      }
      failed = false;
    }catch(_){
      if(request !== current) return;
      current.abort(); failed = true;
    }finally{
      if(request === current){ request = null; sync(); }
    }
  }
  function matches(){
    if(!option?.checked || !S.trip || S.demo || document.hidden || !S.extra?.relief?.pts ||
      (typeof Live !== 'undefined' && Live.on() && (!Live.hasFix() || Live.etaPaused()))) return [];
    const now = Date.now(), trip = S.trip;
    if(trip.dep > now + HOUR || trip.arr < now) return [];
    const start = S.liveDistance ?? S.samples[trip.first || 0]?.dist ?? 0;
    return nearby(reports, Nearby.applicable(S.extra.relief.pts, trip, start, now), now);
  }
  function sync(fetchAllowed = true){
    if(!option || !output) return;
    clearTimeout(timer); summary = '';
    if(!option.checked || !S.trip || S.demo || document.hidden){
      cancel(); display(''); return;
    }
    if(typeof Live !== 'undefined' && Live.on() && (!Live.hasFix() || Live.etaPaused())){
      cancel(); display('Comparação com estações pausada até confirmar a posição na rota.'); return;
    }
    const now = Date.now(), trip = S.trip;
    if(trip.dep > now + HOUR || trip.arr < now){
      if(trip.dep > now + HOUR) timer = setTimeout(()=>sync(), Math.min(DAY, trip.dep-now-HOUR));
      cancel(); display('Observações apenas para trajetos atuais ou com saída na próxima hora.'); return;
    }
    const relief = S.extra?.relief;
    if(!relief){
      cancel(); display('Sem altitude do trajeto para comparar as estações.'); return;
    }
    const start = S.liveDistance ?? S.samples[trip.first || 0].dist ?? 0;
    const points = Nearby.applicable(relief.pts, trip, start, now);
    if(!points.length){
      timer = setTimeout(()=>sync(), MIN);
      cancel(); display('Sem trecho próximo para comparar.'); return;
    }
    if(fetchAllowed && !request && now >= next) refresh(points);
    const candidates = nearby(reports, points, now);
    const shown = candidates.slice(0,2), provider = shown[0]?.source;
    const reduced = candidates.find(o => o.low || o.fog);
    if(reduced){
      const condition = reduced.low ? 'visibilidade de ' + visibilityText(reduced) : (fogTypes.get(reduced.fogType) || 'nevoeiro');
      summary = reduced.id + ' · ' + condition + ' no aeroporto há ' +
        Math.floor((now-reduced.time)/MIN) + ' min (' + reduced.source + ').';
    }
    const message = candidates.length
      ? 'METAR/SPECI · ' + shown.map((o,i) => (!i || o.source!==provider ? o.source+'. ' : '') + describe(o,now)).join(' ') +
        ' A visibilidade na pista pode ser diferente' + (candidates.some(o=>o.steep) ? ', sobretudo na serra.' : '.')
      : request ? 'Consultando estações…' : failed ? 'Sem observações disponíveis.' :
        'Sem estação próxima com observação recente e altitude compatível.';
    const brief = reduced ? 'Perto do km ' + nf(reduced.km,1) + ', o aeroporto registrou ' +
      (reduced.low ? 'baixa visibilidade' : 'nevoeiro') + ' há ' + Math.floor((now-reduced.time)/MIN) +
      ' min. A situação na estrada pode ser diferente.' : candidates.length ?
      'Há medições de visibilidade em aeroportos próximos. A situação na estrada pode ser diferente.' : message;
    display(message,brief);
    const expires = candidates.map(o => o.expires - now + 1);
    timer = setTimeout(() => sync(), Math.max(1, Math.min(MIN, ...expires)));
  }
  if(option && output){
    option.checked = Prefs.get().visibility === true;
    option.addEventListener('change', () => {
      Prefs.set({visibility:option.checked});
      if(!option.checked){ reports = []; stations = null; next = 0; failed = false; }
      sync();
    });
    document.addEventListener('visibilitychange', () => sync());
    if(typeof window !== 'undefined') window.addEventListener('online', ()=>{
      if(!option.checked) return;
      if(request) cancel();
      next = 0;
      sync();
    });
  }
  return {sync, elevations, decode, decodeWorld, nearby, describe, matches, mini:()=>summary};
})();
