/* Consultas opcionais durante o acompanhamento. Só a contagem de páginas é persistida.
   A previsão de minutos permanece separada da previsão horária. */
const Short = (() => {
  const services = {
    rain: {path: 'forecast/minutes', label: 'Chuva por minuto', field: 'segments'},
    official: {path: 'publicAlerts', label: 'Avisos oficiais', field: 'weatherAlerts'}
  };
  const intensity = {MID_LIGHT: 'muito fraca', LIGHT: 'fraca', MID_MODERATE: 'fraca a moderada',
    MODERATE: 'moderada', MID_HEAVY: 'moderada a forte', HEAVY: 'forte'};
  const severity = {EXTREME: 5, SEVERE: 4, MODERATE: 3, MINOR: 2};
  const selected = name => !!$('#short-' + name)?.checked;
  const names = () => Object.keys(services).filter(selected);
  const interval = 10 * MIN;
  const credits = new Map();
  let routeId = null, due = 0, controller = null, timer = null, rows = [], incomplete = [], html = '';
  const label = i => 'km ' + nf(S.samples[i].dist / 1000, 1);
  const stamp = t => dayLabel(t) + ' às ' + hhmm(t);

  function usage(){
    const el = $('#short-usage');
    if(!el) return;
    const count = n => Goog.usage(n) ?? 'indisponível';
    el.textContent = 'Páginas neste mês e navegador. Horas ' + count('hours') + ' e avisos ' +
      count('official') + ' (avisos param em 9.000 no total). Minutos ' + count('rain') +
      ' de 4.500. Os limites locais não garantem gratuidade.';
  }
  /* Somente pontos à frente. Para avisos, incluir o destino mesmo em viagens longas. */
  function points(name, from, now){
    const pts = S.trip.pts, last = pts.length - 1, end = pts[last].t;
    const times = name === 'official' ? [0, 1/3, 2/3, 1].map(x => now + (end - now) * x)
      : (S.routeMode === 'car' ? [0,10,30,60] : [0,5,15,30]).map(m => Math.min(end, now + m * MIN));
    // Uma única consulta por coordenada, inclusive em rotas de ida e volta.
    // Cada passagem usa o próprio horário previsto e pode ter um aviso diferente.
    const locations = new Map();
    for(const t of times){
      let i = from;
      for(let j = from + 1; j <= last; j++) if(Math.abs(pts[j].t - t) < Math.abs(pts[i].t - t)) i = j;
      const sm = S.samples[i], lat = sm.lat.toFixed(4), lon = sm.lon.toFixed(4), id = lat + ',' + lon;
      if(!locations.has(id)) locations.set(id, {i, lat, lon, visits:new Set()});
      locations.get(id).visits.add(i);
    }
    return locations.values();
  }
  async function read(name, point, valid, signal){
    const spec = services[name], query = new URLSearchParams({'location.latitude': point.lat,
      'location.longitude': point.lon, key: Goog.getKey()});
    if(name === 'official') query.set('languageCode', 'pt-BR');
    const records = [], tokens = new Set(), when = Date.now();
    let partial = false;
    for(let page = 0; page < 5; page++){
      if(signal.aborted || !valid()) return null;
      let j;
      try{ j = await Goog.request(name, 'https://weather.googleapis.com/v1/' + spec.path + ':lookup?' + query, signal); }
      catch(e){
        // Uma página posterior indisponível não deve apagar avisos já recebidos.
        if(records.length) return {name, ...point, when, records, partial:true, blocked:Goog.globalError(e)};
        throw e;
      }
      const entries = j?.[spec.field];
      if(Array.isArray(entries)){
        for(const a of entries){
          if(name === 'official' && /^(TEST|EXERCISE|DRAFT|SYSTEM|DEMO)$/i.test(a?.status)) continue;
          if(name === 'official' && (!plain(a?.alertId).trim() || (!cancelled(a) && (!plain(a.dataSource?.name) ||
            !plain(a.alertTitle?.text || a.alertTitle || a.eventType) ||
            (a.startTime && !Number.isFinite(Goog.instant(a.startTime))) ||
            (a.expirationTime && !Number.isFinite(Goog.instant(a.expirationTime))) ||
            (a.startTime && a.expirationTime && Goog.instant(a.startTime) > Goog.instant(a.expirationTime)))))){
            partial = true;
            continue;
          }
          records.push(a);
        }
      }else if(name !== 'official' || entries != null || !j?.regionCode){
        if(records.length) return {name, ...point, when, records, partial:true};
        throw new Error('resposta incompleta');
      }
      // A Weather API também devolve somente regionCode se faltar um campo
      // obrigatório da autoridade. Essa resposta não confirma ausência de avisos.
      else partial = true;
      if(!j.nextPageToken) return {name, ...point, when, records, partial};
      if(tokens.has(j.nextPageToken)) break;
      tokens.add(j.nextPageToken);
      query.set('pageToken', j.nextPageToken);
    }
    if(records.length) return {name, ...point, when, records, partial:true};
    throw new Error('paginação incompleta');
  }
  /* A autoridade já filtra por coordenada. Se houver polígono GeoJSON, conferir também o ponto consultado. */
  function inside(poly, x, y){
    try{
      const geo = typeof poly === 'string' ? JSON.parse(poly) : poly;
      const ring = a => {
        if(!Array.isArray(a) || a.length < 4 || a.some(p => !Number.isFinite(p?.[0]) || !Number.isFinite(p?.[1])) ||
          a[0][0] !== a[a.length-1][0] || a[0][1] !== a[a.length-1][1]) throw new Error('anel inválido');
        let hit = false;
        for(let i = 0, j = a.length - 1; i < a.length; j = i++){
          const [xi, yi] = a[i], [xj, yj] = a[j];
          if((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) hit = !hit;
        }
        return hit;
      };
      const polygon = a => ring(a[0]) && !a.slice(1).some(ring);
      if(geo?.type === 'Polygon') return polygon(geo.coordinates);
      if(geo?.type === 'MultiPolygon' && geo.coordinates?.length) return geo.coordinates.some(polygon);
    }catch(_){ /* manter o aviso da autoridade se não houver geometria legível */ }
    return true;
  }
  function minute(row, eta, now){
    // Segmentos sobrepostos não dão uma resposta única para a passagem.
    const active = row.records.filter(s => Goog.instant(s?.timeFrame?.startTime) <= eta && eta < Goog.instant(s?.timeFrame?.endTime));
    if(active.length !== 1) return null;
    const [seg] = active;
    const start = Goog.instant(seg.timeFrame.startTime), end = Goog.instant(seg.timeFrame.endTime);
    if(end <= now) return null;
    const kind = {RAIN:'Chuva', SNOW:'Neve', HAIL:'Granizo', NONE:'Sem precipitação prevista'}[seg.type];
    const prob = Number.isFinite(seg.probability) && seg.probability >= 0 && seg.probability <= 100 ? seg.probability : null;
    const q = seg.qpf;
    const mm = Number.isFinite(q?.quantity) && q.quantity >= 0 ?
      q.quantity * ({MILLIMETERS:1, INCHES:25.4}[q.unit] ?? NaN) : null;
    const strength = intensity[seg.intensity];
    if(!kind && !strength && prob == null && !Number.isFinite(mm)) return null;
    const conflict = seg.type === 'NONE' && (mm > 0 || strength || prob > 0);
    const what = conflict ? 'Precipitação incerta (dados divergentes)' :
      (kind || 'Precipitação') + (strength && seg.type !== 'NONE' ? ' ' + strength : '');
    const line = what + ' no ' + label(row.i) + ', ' + hhmm(start) + '–' + hhmm(end) +
      (prob == null ? '' : ', chance de ' + nf(prob) + '%') + (Number.isFinite(mm) ? ', ' + nf(mm, 2) + ' mm no intervalo' : '');
    // A hora do risco é a da passagem, mesmo se o intervalo já começou.
    // Usar os mesmos fenômenos da previsão horária para não tocar duas vezes.
    const risk = !conflict && (seg.type === 'HAIL' || ['HEAVY','MID_HEAVY','MODERATE'].includes(seg.intensity));
    const event = risk ? {
      kind: {RAIN:'rain', SNOW:'snow', HAIL:'hail'}[seg.type] || 'precipitation',
      level: seg.type === 'HAIL' || seg.type === 'SNOW' || seg.intensity === 'HEAVY' ? 3 : 2,
      i: row.i, end: row.i, at: eta, from: start, to: end
    } : null;
    return {i: row.i, line, end, event};
  }
  const plain = s => typeof s === 'string' ? s : '';
  const cancelled = a => /CANCEL/i.test(a?.status || '') || /CANCEL/i.test(a?.messageType || '');
  function notice(row, a, eta, now){
    if(!a?.alertId || a.urgency === 'PAST' || cancelled(a)) return null;
    const start = a.startTime ? Goog.instant(a.startTime) : -Infinity;
    const end = a.expirationTime ? Goog.instant(a.expirationTime) : Infinity;
    if(!(start <= eta && eta < end && end > now) || !inside(a.polygon, +row.lon, +row.lat)) return null;
    const title = plain(a.alertTitle?.text || a.alertTitle || a.eventType);
    const source = plain(a.dataSource?.name), url = plain(a.dataSource?.authorityUri);
    if(!title || !source) return null;
    const credit = /^https?:\/\//i.test(url) ? '<a target="_blank" rel="noopener noreferrer" href="' + esc(url) + '">' + esc(source) + '</a>' : esc(source);
    const line = 'Aviso oficial de ' + title + ' no ' + label(row.i);
    const details = [a.description, ...(Array.isArray(a.instruction) ? a.instruction : [a.instruction]),
      ...(Array.isArray(a.safetyRecommendations) ? a.safetyRecommendations.flatMap(r => [r?.directive, r?.subtext]) : [])];
    const dates = (Number.isFinite(start) ? 'Início ' + stamp(start) + '. ' : '') +
      (Number.isFinite(end) ? 'Válido até ' + stamp(end) + '.' : 'Sem fim informado.');
    const part = '<p>' + credit + ' · ' + esc(plain(a.areaName)) +
      '</p><details><summary>' + esc(line) + '</summary><p>' + esc(dates) + '</p>' +
      details.map(plain).filter(Boolean).map(d => '<p>' + esc(d) + '</p>').join('') + '</details>';
    return {id: source + '/' + a.alertId, level: severity[a.severity] || 1, i: row.i, line, end, part, credit};
  }
  function current(now = Date.now()){
    const seen = new Map(), rain = [], gaps = new Set(incomplete);
    rows = rows.filter(r => selected(r.name) && Goog.fresh(r) && r.i >= (S.liveFrom || 0));
    for(const row of rows){
      if(row.partial) gaps.add(services[row.name].label + ' com cobertura parcial (resposta incompleta no ' + label(row.i) + ')');
      const eta = Math.max(now, S.trip.pts[row.i].t);
      if(row.name === 'rain'){
        const item = minute(row, eta, now);
        if(item) rain.push(item);
        else gaps.add('Sem previsão por minuto para o ' + label(row.i));
      }else for(const a of row.records){
        const item = notice(row, a, eta, now);
        if(item && !seen.has(item.id)) seen.set(item.id, item);
      }
    }
    for(const name of names()){
      if(!rows.some(r => r.name === name)) gaps.add(services[name].label + ' sem cobertura confirmada');
    }
    const official = [...seen.values()].sort((a, b) => b.level - a.level || a.i - b.i);
    return {official, rain, gaps: [...gaps]};
  }
  const tracking = () => Live.on() && Live.hasFix() && !Live.etaPaused();
  function report(now = Date.now()){
    credits.clear();
    if(!tracking() || !names().length || !S.trip) return {alerts:[], events:[]};
    if(!Goog.allowed()) return {alerts:['Recursos de curto prazo do Google indisponíveis'], events:[]};
    if(routeId !== S.routeId) return {alerts:['Consultas de curto prazo pendentes'], events:[]};
    const {official, rain, gaps} = current(now);
    for(const a of official) credits.set(a.line, a.credit);
    for(const a of rain) credits.set(a.line, 'Google Maps');
    const risks = rain.filter(m => m.event);
    return {
      alerts: [...official.map(a => a.line), ...risks.map(m => m.line), ...gaps],
      events: risks.map(m => m.event)
    };
  }
  const alerts = () => report().alerts;
  function formatAlert(line){
    return esc(line) + (credits.has(line) ? ' · ' + credits.get(line) : '');
  }
  function render(){
    const el = $('#short-live');
    if(!el) return;
    const show = Live.on() && S.trip && names().length;
    el.hidden = !show;
    let out = '';
    clearTimeout(timer);
    if(show && !Live.hasFix()) out = 'Consultas de curto prazo em pausa. Aguardando o GPS.';
    else if(show && Live.etaPaused()) out = 'Consultas de curto prazo em pausa até atualizar o trajeto.';
    else if(show && (!Goog.allowed() || routeId !== S.routeId)) out = esc(alerts()[0] || '');
    else if(show){
      const {official, rain, gaps} = current();
      if(selected('official')){
        const partial = gaps.some(g => g.startsWith(services.official.label));
        out += '<b>Avisos oficiais</b>' + official.map(a => a.part).join('');
        if(controller) out += '<p>Consultando avisos oficiais…</p>';
        else if(!partial && !official.length) out += '<p>Nenhum aviso válido retornado nos pontos consultados.</p>';
      }
      if(selected('rain')) out += '<b>Previsão por minuto</b>' + rain.map(m => '<p>' + esc(m.line) + '</p>').join('');
      out += gaps.map(g => '<p class="live-warn">' + esc(g) + '.</p>').join('');
      out += '<p class="live-calm">Inclui dados meteorológicos do Google Maps. A consulta por pontos pode deixar lacunas entre eles.' +
        (rows.length ? ' Coleta mais antiga às ' + hhmm(Math.min(...rows.map(r => r.when))) + '.' : '') + '</p>';
      const next = Math.min(...rows.map(r => r.when + HOUR), ...[...official, ...rain].map(a => a.end));
      if(Number.isFinite(next)) timer = setTimeout(() => Live.render(), Math.max(1, next - Date.now()));
    }
    if(out !== html){ el.innerHTML = out; html = out; }
  }
  function stop(){
    controller?.abort(); controller = null;
    clearTimeout(timer);
    credits.clear();
    rows = []; routeId = null; due = 0; incomplete = []; html = '';
    const el = $('#short-live');
    if(el){ el.innerHTML = ''; el.hidden = true; }
  }
  async function refresh(from, valid = () => true){
    if(!tracking() || !S.trip || !valid() || !names().length || document.hidden || !Goog.allowed()) return;
    if(routeId !== S.routeId){ stop(); routeId = S.routeId; }
    if(controller || Date.now() < due) return;
    const now = Date.now(), task = new AbortController(), id = routeId;
    const active = () => valid() && !task.signal.aborted && id === S.routeId && tracking() && Goog.allowed() && !document.hidden;
    controller = task; due = now + interval;
    const results = [], errors = [];
    try{
      await Promise.all(names().map(async name => {
        for(const {visits, ...point} of points(name, from, now)){
          if(!active()) return;
          try{
            const row = await read(name, point, active, task.signal);
            if(row) for(const i of visits) results.push({...row, i});
            if(row?.blocked) break;
          }catch(e){
            const blocked = Goog.globalError(e);
            const reason = /limite mensal|contador indisponível/.test(e.message) ? e.message :
              blocked ? 'acesso indisponível' : 'indisponível no ' + label(point.i);
            errors.push(services[name].label + ' com cobertura parcial (' + reason + ')');
            // Falha local não deve suprimir avisos adiante. O máximo é de quatro pontos.
            if(blocked || e.message === 'Google indisponível') break;
          }
        }
      }));
      if(!active()){ if(controller === task) due = 0; return; }
      /* Um erro de rede não cancela um aviso anterior ainda válido. */
      const prior = rows.filter(r => r.name === 'official' &&
        (errors.some(e => e.startsWith(services.official.label)) || results.some(q => q.name === r.name && q.i === r.i && q.partial)) &&
        !results.some(q => q.name === r.name && q.i === r.i && !q.partial));
      // Um cancelamento em qualquer ponto invalida o mesmo ID em outras páginas e nas cópias anteriores.
      const identity = a => plain(a.dataSource?.name) + '/' + a.alertId;
      const cancelledIds = new Set(results.filter(r => r.name === 'official')
        .flatMap(r => r.records.filter(cancelled).map(identity)));
      rows = results.concat(prior).sort((a,b) => a.i - b.i);
      if(cancelledIds.size) for(const r of rows) if(r.name === 'official'){
        r.records = r.records.filter(a => !cancelledIds.has(identity(a)) && !cancelledIds.has('/' + a.alertId));
      }
      incomplete = errors;
    } finally {
      if(controller === task){ controller = null; usage(); Live.render(); }
    }
  }
  function bind(){
    for(const name of Object.keys(services)){
      const input = $('#short-' + name);
      if(!input) continue;
      input.checked = false;
      input.addEventListener('change', () => { stop(); if(Live.on()) Live.render(); usage(); });
    }
    usage();
  }
  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bind); else bind();
  window.addEventListener('tnc-goog', usage);
  window.addEventListener('storage', e => { if(e.key === 'tnc-gkey' || !e.key) stop(); });
  document.addEventListener('visibilitychange', () => {
    if(document.hidden && controller){ controller.abort(); controller = null; due = 0; }
    else if(!document.hidden && Live.on()) Live.render();
  });
  return {refresh, stop, render, report, alerts, formatAlert};
})();
