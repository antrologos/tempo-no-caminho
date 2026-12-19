/* Diagnóstico opcional. A requisição é nacional e não contém pontos da rota.
   O METAR descreve a estação. Não muda a previsão nem cancela alertas. */
const Visibility = (() => {
  const base = 'https://mesonet.agron.iastate.edu';
  const currents = base + '/api/1/currents.geojson?network=BR__ASOS';
  const catalogue = base + '/geojson/network/BR__ASOS.geojson';
  const maxAge = 60 * MIN, maxDistance = 5000, maxHeight = 100;
  let stations = null, reports = null, request = null, next = 0, timer, failed = false;
  const option = $('#pref-visibility'), output = $('#station-visibility');

  function elevations(collection){
    const elevations = new Map();
    for(const f of collection.features){
      const p = f.properties || {};
      if(Number.isFinite(p.elevation)) elevations.set(f.id || p.sid, p.elevation);
    }
    if(!elevations.size) throw new Error('Cadastro de estações indisponível');
    return elevations;
  }

  function decode(p, heights){
    if(!p || !/^[A-Z]{4}$/.test(p.station) || !heights.has(p.station)) return null;
    if(!Number.isFinite(p.lat) || !Number.isFinite(p.lon) || Math.abs(p.lat) > 90 || Math.abs(p.lon) > 180) return null;
    /* Sem indicação de fuso, o Date.parse usaria o horário local do aparelho. */
    const time = /(?:Z|[+-]\d\d:\d\d)$/.test(p.utc_valid) ? Date.parse(p.utc_valid) : NaN;
    if(!Number.isFinite(time)) return null;
    const raw = String(p.raw || '').split(/\b(?:RMK|TEMPO|BECMG|NOSIG)\b/)[0];
    const fog = /\b(?:MI|BC|PR|FZ)?FG\b/.test(raw), mist = /\bBR\b/.test(raw);
    const clear = /\bCAVOK\b/.test(raw);
    /* No METAR internacional a visibilidade vem em metros logo após o vento.
       O campo numérico vsby da IEM usa milhas terrestres. Preservar os limites. */
    const match = raw.match(/\b(?:\d{3}|VRB)\d{2,3}(?:G\d{2,3})?(?:KT|MPS)(?:\s+\d{3}V\d{3})?\s+(\d{4})(?:NDV)?\b/);
    const metres = clear || match?.[1] === '9999' ? 10000 : match ? Number(match[1])
      : Number.isFinite(p.vsby) && p.vsby >= 0 ? Math.round(p.vsby * 1609.344) : null;
    if(metres == null && !fog && !mist) return null;
    const bound = clear || match?.[1] === '9999' ? 'min' : match?.[1] === '0000' ? 'max' : '';
    return {id:p.station, name:p.name || p.station, time, lat:p.lat, lon:p.lon,
      alt:heights.get(p.station), metres, bound, fog, mist, low:metres != null && metres < 2000};
  }

  /* Até uma hora à frente. O perfil tem pontos mais próximos que as amostras
     de previsão. Usar o tempo de passagem atualizado e só o trecho restante. */
  function nearby(rows, points, now){
    const found = [];
    for(const obs of rows){
      if(!obs || obs.time > now || now - obs.time > maxAge) continue;
      let best = null;
      for(const p of points){
        if(!Number.isFinite(p.h) || Math.abs(p.h - obs.alt) > maxHeight) continue;
        if(Math.abs(p.lat - obs.lat) > 0.05) continue;
        const distance = hav([p.lon,p.lat], [obs.lon,obs.lat]);
        if(distance <= maxDistance && (!best || best.distance > distance)) best = {...obs, distance, km:p.d/1000};
      }
      if(best) found.push(best);
    }
    return found.sort((a,b) => Number(b.fog || b.low) - Number(a.fog || a.low) ||
      a.distance - b.distance || b.time - a.time);
  }

  function describe(o, now){
    const condition = o.fog ? 'nevoeiro observado na estação' : o.mist ? 'névoa úmida na estação'
      : o.low ? 'visibilidade reduzida na estação' : 'visibilidade na estação';
    const range = o.bound === 'min' ? 'pelo menos 10 km' : o.bound === 'max' ? 'menos de 50 m'
      : o.metres == null ? 'alcance não informado' : o.metres >= 2000 ? nf(o.metres / 1000, 1) + ' km' : nf(o.metres) + ' m';
    const when = new Date(o.time).toISOString().slice(11,16) + ' UTC';
    return o.name + ' (' + o.id + '), a ' + kmText(o.distance) + ' do km ' + nf(o.km,1) + '. ' +
      when + ' (há ' + Math.floor((now - o.time) / MIN) + ' min), ' + condition + ', ' + range + '.';
  }

  function display(message){
    output.hidden = !message;
    const line = message ? 'METAR experimental · IEM. ' + message : '';
    if(output.textContent !== line) output.textContent = line;
  }
  function cancel(){
    if(request){ request.abort(); next = 0; }
    request = null;
  }
  async function refresh(){
    const current = request = new AbortController();
    const options = {signal:current.signal, timeout:15000};
    next = Date.now() + 10 * MIN;
    try{
      const [index, data] = await Promise.all([
        stations || getJSON(catalogue, options).then(elevations),
        getJSON(currents, options)
      ]);
      if(request !== current) return;
      const parsed = data.features.map(f => decode(f.properties, index)).filter(Boolean);
      if(!parsed.length) throw new Error('Sem observações válidas');
      stations = index; reports = parsed; failed = false;
    }catch(_){
      if(request !== current) return;
      current.abort(); failed = true;
    }finally{
      if(request === current){ request = null; sync(); }
    }
  }
  function sync(fetchAllowed = true){
    if(!option || !output) return;
    clearTimeout(timer);
    if(!option.checked || !S.trip || S.demo || document.hidden){
      cancel(); display(''); return;
    }
    const now = Date.now(), trip = S.trip;
    if(trip.dep > now + maxAge || trip.arr < now){
      cancel(); display('Observações apenas para trajetos atuais ou com saída na próxima hora.'); return;
    }
    const relief = S.extra.relief;
    if(!relief){
      display('Sem altitude do trajeto para comparar as estações.'); return;
    }
    const start = S.samples[trip.first || 0].t;
    const points = relief.pts.filter(p => {
      const t = trip.dep + p.t * 1000 * trip.k;
      return p.t >= start && t >= now - MIN && t <= now + maxAge;
    });
    if(!points.length){ display('Sem trecho próximo para comparar.'); return; }
    if(fetchAllowed && !request && now >= next) refresh();
    const candidates = nearby(reports || [], points, now);
    const message = candidates.length
      ? candidates.slice(0,2).map(o => describe(o,now)).join(' ') + ' A visibilidade na pista pode ser diferente.'
      : request ? 'Consultando estações…' : failed ? 'Sem observações disponíveis.' : 'Sem estação próxima com observação recente e altitude compatível.';
    display((failed ? 'Falha ao atualizar. ' : '') + message);
    /* Expirar no relógio da observação. Em planejamento só se renova a idade.
       O acompanhamento pode renovar os dados enquanto a página está visível. */
    const expires = candidates.map(o => o.time + maxAge - now + 1);
    timer = setTimeout(() => sync(Live.on()), Math.max(1, Math.min(MIN, ...expires)));
  }
  if(option && output){
    option.checked = Prefs.get().visibility === true;
    option.addEventListener('change', () => {
      Prefs.set({visibility:option.checked});
      if(!option.checked){ reports = stations = null; next = 0; failed = false; }
      sync();
    });
    document.addEventListener('visibilitychange', () => sync());
  }
  return {sync, elevations, decode, nearby, describe};
})();
