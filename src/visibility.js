/* Diagnóstico opcional. A consulta internacional nunca recebe o trajeto.
   Cada exibição usa apenas uma fonte para não duplicar o mesmo METAR. */
const Visibility = (() => {
  const base = 'https://mesonet.agron.iastate.edu';
  const currents = base + '/api/1/currents.geojson?network=BR__ASOS';
  const catalogue = base + '/geojson/network/BR__ASOS.geojson';
  let stations = null, reports = [], request = null, next = 0, timer, failed = false;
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

  function decode(p, heights){
    if(!p || !/^[A-Z]{4}$/.test(p.station) || !heights.has(p.station)) return null;
    if(!Number.isFinite(p.lat) || !Number.isFinite(p.lon) || Math.abs(p.lat) > 90 || Math.abs(p.lon) > 180) return null;
    const time = /(?:Z|[+-]\d\d:\d\d)$/.test(p.utc_valid) ? Date.parse(p.utc_valid) : NaN;
    if(!Number.isFinite(time)) return null;
    const raw = String(p.raw || '').split(/\b(?:RMK|TEMPO|BECMG|NOSIG|PROB\d{2})\b/)[0];
    if(!raw || /\bNIL\b/.test(raw)) return null;
    const header = raw.match(/^(?:(?:METAR|SPECI)\s+)?(?:COR\s+)?([A-Z]{4})\s+(\d{6})Z\b/);
    const utc = new Date(time).toISOString();
    if(!header || header[1] !== p.station || header[2] !== utc.slice(8,10)+utc.slice(11,13)+utc.slice(14,16)) return null;
    const fogType = raw.match(/\b(?:MI|BC|PR|FZ)?FG\b/)?.[0] || '', mist = /\bBR\b/.test(raw);
    const clear = /\bCAVOK\b/.test(raw);
    /* No METAR internacional a visibilidade vem em metros logo após o vento.
       O campo numérico vsby da IEM usa milhas terrestres. Preservar os limites. */
    const match = raw.match(/\b(?:\d{3}|VRB)\d{2,3}(?:G\d{2,3})?(?:KT|MPS)(?:\s+\d{3}V\d{3})?\s+(\d{4})(?:NDV)?\b/);
    const metres = clear || match?.[1] === '9999' ? 10000 : match ? Number(match[1])
      : Number.isFinite(p.vsby) && p.vsby > 0 && /\dSM\b/.test(raw) ? Math.round(p.vsby * 1609.344) : null;
    if(metres == null && !fogType && !mist) return null;
    const bound = clear || match?.[1] === '9999' ? 'min' : match?.[1] === '0000' ? 'max' : '';
    return {id:p.station, country:'BR', name:p.name || p.station, time, lat:p.lat, lon:p.lon, source:'IEM',
      alt:heights.get(p.station), metres, bound, fogType, fog:!!fogType, mist, low:metres != null && metres < 2000};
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
  async function refresh(points){
    const current = request = new AbortController();
    const options = {signal:current.signal, timeout:15000};
    next = Date.now() + 10 * MIN;
    let primary = [];
    try{
      if(typeof Snapshots !== 'undefined'){
        try{
          const snapshot = await Snapshots.get('visibility', {signal:current.signal});
          primary = Nearby.decode(snapshot, Date.now());
        }catch(_){ /* tentar contingência */ }
        if(request !== current) return;
      }
      if(!points.some(Nearby.inBrazil)){
        if(!primary.some(o => o.country !== 'BR')) throw new Error('Sem observações internacionais');
        reports = primary;
      }else if(nearby(primary, points, Date.now()).length){
        reports = primary;
      }else{
        const [index, data] = await Promise.all([
          stations || getJSON(catalogue, options).then(elevations),
          getJSON(currents, options)
        ]);
        if(request !== current) return;
        const parsed = data.features.map(f => decode(f.properties, index)).filter(Boolean);
        if(!parsed.length) throw new Error('Sem observações válidas');
        stations = index;
        reports = primary.concat(parsed); // a exibição escolhe uma única origem
      }
      failed = false;
    }catch(_){
      if(request !== current) return;
      current.abort(); failed = true; reports = primary;
    }finally{
      if(request === current){ request = null; sync(); }
    }
  }
  function candidatesAt(points, now){
    const all = nearby(reports, points, now);
    const provider = all.some(o => o.source === 'NOAA/AWC') ? 'NOAA/AWC' : 'IEM';
    return all.filter(o => o.source === provider);
  }
  function matches(){
    if(!option?.checked || !S.trip || S.demo || document.hidden || !S.extra?.relief?.pts ||
      (typeof Live !== 'undefined' && Live.on() && (!Live.hasFix() || Live.etaPaused()))) return [];
    const now = Date.now(), trip = S.trip;
    if(trip.dep > now + HOUR || trip.arr < now) return [];
    const start = S.liveDistance ?? S.samples[trip.first || 0]?.dist ?? 0;
    return candidatesAt(Nearby.applicable(S.extra.relief.pts, trip, start, now), now);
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
      cancel(); display('Observações apenas para trajetos atuais ou com saída na próxima hora.'); return;
    }
    const relief = S.extra?.relief;
    if(!relief){
      cancel(); display('Sem altitude do trajeto para comparar as estações.'); return;
    }
    const start = S.liveDistance ?? S.samples[trip.first || 0].dist ?? 0;
    const points = Nearby.applicable(relief.pts, trip, start, now);
    if(!points.length){ cancel(); display('Sem trecho próximo para comparar.'); return; }
    if(fetchAllowed && !request && now >= next) refresh(points);
    const candidates = candidatesAt(points, now);
    const provider = candidates[0]?.source;
    const reduced = candidates.find(o => o.low || o.fog);
    if(reduced){
      const condition = reduced.low ? 'visibilidade de ' + visibilityText(reduced) : (fogTypes.get(reduced.fogType) || 'nevoeiro');
      summary = reduced.id + ' · ' + condition + ' no aeroporto há ' +
        Math.floor((now-reduced.time)/MIN) + ' min (' + provider + ').';
    }
    const message = candidates.length
      ? 'METAR/SPECI · ' + provider + '. ' + candidates.slice(0,2).map(o => describe(o,now)).join(' ') +
        ' A visibilidade na pista pode ser diferente' + (candidates.some(o=>o.steep) ? ', sobretudo na serra.' : '.')
      : request ? 'Consultando estações…' : failed ? 'Sem observações disponíveis.' :
        'Sem estação próxima com observação recente e altitude compatível.';
    const brief = reduced ? 'Perto do km ' + nf(reduced.km,1) + ', o aeroporto registrou ' +
      (reduced.low ? 'baixa visibilidade' : 'nevoeiro') + ' há ' + Math.floor((now-reduced.time)/MIN) +
      ' min. A situação na estrada pode ser diferente.' : candidates.length ?
      'Há medições de visibilidade em aeroportos próximos. A situação na estrada pode ser diferente.' : message;
    display(message,brief);
    const expires = candidates.map(o => o.expires - now + 1);
    timer = setTimeout(() => sync(Live.on()), Math.max(1, Math.min(MIN, ...expires)));
  }
  if(option && output){
    option.checked = Prefs.get().visibility === true;
    option.addEventListener('change', () => {
      Prefs.set({visibility:option.checked});
      if(!option.checked){ reports = []; stations = null; next = 0; failed = false; }
      sync();
    });
    document.addEventListener('visibilitychange', () => sync());
  }
  return {sync, elevations, decode, nearby, describe, matches, mini:()=>summary};
})();
