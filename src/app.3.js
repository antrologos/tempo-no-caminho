
/* ================= mapa ================= */
const mqMobile = matchMedia('(max-width: 959px)');
const isMobile = () => mqMobile.matches;

const MapCtl = (() => {
  let kind = null, gl = null, glReady = false, needFit = false, el = null, mk = {}, hazMk = [], viaMk = [], altMk = [], picking = null, draft = null, gBase = false, sketchPts = [], styleTimer = null, userMoved = false, fitTimer = null;
  const isDark = () => { const t = document.documentElement.dataset.theme; return t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; };
  // Chance e quantidade têm camadas independentes. A ausência de uma
  // medida não altera a disponibilidade nem a intensidade da outra.
  const pausedMap = () => document.body?.classList.contains('live-deviation');
  const parts = () => {
    if(pausedMap()) return [{coords:S.route.coords,color:cssVar('--none')}];
    const dry = cssVar('--dry'), none = cssVar('--none'), A = [dry, cssVar('--a1'), cssVar('--a2'), cssVar('--a3')];
    const trip = displayTrip();
    const layer = trip ? S.layer : 'chuva';
    if(layer === 'noite' && trip?.sun?.spans.length) return Journey.mapParts(trip);
    if(layer === 'relevo' && S.extra.relief) return S.extra.relief.slices.map(q => ({coords: q.coords, color: A[q.cls || 0]}));
    return S.samples.map((s, i) => {
      const p = trip ? trip.pts[i] : null;
      let color = dry;
      if(!p || p.past) color = none;
      else if(layer === 'riscos'){
        const level = riskMapClass(p);
        color = level < 0 ? none : A[level];
      }
      else if(layer === 'vento') color = p.windPeak == null ? none : A[ p.windPeak >= 70 ? 3 : p.windPeak >= 50 ? 2 : p.windPeak >= 35 ? 1 : 0];
      else if(layer === 'noite') color = p.night == null ? none : p.night ? cssVar('--nightc') : dry;
      else if(layer === 'neblina') color = p.fog || p.lowVis ? A[2] : p.fogKnown ? dry : none;
      else if(layer === 'trovoada') color = p.thunder ? A[2] : p.thunderKnown ? dry : none;
      else if(layer === 'pista') color = s.pista === 'simples' ? A[2] : s.pista ? dry : none;
      else if(layer === 'transito'){ const tc = Traf.at(i); color = tc === 2 ? A[3] : tc === 1 ? A[1] : tc === 0 ? dry : none; }
      else color = catColor(rainMapClass(p, layer));
      return {coords: s.piece, color};
    });
  };
  const HAZ = [
    ['glare', 'sun', 'Possível ofuscamento'], ['thunder', 'storm', 'Trovoada'], ['fog', 'fog', 'Neblina'], ['wind', 'wind', 'Vento'],
    ['lowVis', 'info', 'Baixa visibilidade'], ['heat', 'sun', 'Calor'],
    ['freezing', 'info', 'Precipitação congelante'], ['ice', 'info', 'Gelo'],
    ['snow', 'cloud', 'Neve'], ['sleet', 'info', 'Precipitação mista'], ['hail', 'info', 'Granizo']
  ];
  const hazards = () => {
    if(pausedMap()) return [];
    const out = [];
    const trip = displayTrip();
    if(trip) for(const [fl, ic, label] of HAZ){
      const runs = runsOf(trip.pts, p => !p.past && p[fl] && (fl !== 'lowVis' || !p.fog));
      for(const [a, b] of runs) out.push({i:(a + b) >> 1, ic, label});
    }
    if(trip && !trip.wn && S.layer === 'riscos'){
      const runs = runsOf(trip.pts, p => !p.past && p.risks?.some(r=>r.kind==='rain'));
      for(const [a,b] of runs) out.push({i:(a+b)>>1, ic:'cloud', label:cap(precipName(trip))});
    }
    // Marcadores na mesma coordenada se encobrem. Agrupar os riscos do
    // mesmo trecho e manter a leitura dos detalhes ao tocar no marcador.
    const groups = new Map();
    for(const h of out){
      if(!groups.has(h.i)) groups.set(h.i, {...h, names:[]});
      groups.get(h.i).names.push(h.label);
    }
    return [...groups.values()].map(({i,ic,names}) => ({
      i, ic, label:names.slice(0,2).join(' · ') + (names.length > 2 ? ' +' + (names.length-2) : '')
    })).sort((p, q) => p.i - q.i);
  };
  const note = t => { const n = $('#mapnote'); n.textContent = t || ''; n.hidden = !t; };
  const nearest = (x, y, project) => {
    let best = -1, bd = Infinity;
    S.samples.forEach((s, i) => { const p = project(s, i); const d = Math.hypot(p[0] - x, p[1] - y); if(d < bd){ bd = d; best = i; } });
    return bd <= 48 ? best : -1;
  };
  /* área livre do mapa: no celular, entre a barra de viagem e o painel */
  function pad(){
    const chips = $('#layers').hidden ? 0 : 46 + (($('#layer-key').offsetHeight || 0) ? $('#layer-key').offsetHeight + 6 : 0);
    if(!isMobile()) return {top: 40 + chips, right: 44, bottom: 46, left: 44};
    const vh = window.innerHeight, plan = $('#plan'), lay = $('#layout');
    if(TripCamera.active() && lay.getBoundingClientRect().right <= $('#mapwrap').getBoundingClientRect().left+1){
      // Em paisagem o painel fica ao lado do mapa, fora da área de projeção.
      return {top:Math.max(65, $('#layers').getBoundingClientRect().bottom+6), right:48, bottom:60, left:28};
    }
    const top = (plan.classList.contains('is-min') ? Math.min(plan.getBoundingClientRect().bottom, vh * 0.25) : 70) + ($('#banner').hidden ? 18 : 56) + chips;
    let bottom = 28;
    if(lay.classList.contains('has-trip') && lay.dataset.sheet !== 'full') bottom = clamp(vh - lay.getBoundingClientRect().top + 20, 28, vh * 0.62);
    return {top, right: 28, bottom, left: 28};
  }

  /* ----- MapLibre GL ----- */
  function loadLib(){
    return new Promise((resolve, reject) => {
      if(window.maplibregl) return resolve();
      let k = 0;
      const next = () => {
        if(k >= API.maplibre.length) return reject(new Error('maplibre indisponível'));
        const base = API.maplibre[k++];
        const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = base + '/maplibre-gl.css';
        const js = document.createElement('script'); js.src = base + '/maplibre-gl.js'; js.async = true;
        js.onload = () => window.maplibregl ? resolve() : next();
        js.onerror = () => { css.remove(); js.remove(); next(); };
        document.head.append(css, js);
      };
      next();
      setTimeout(() => reject(new Error('tempo esgotado')), 20000);
    });
  }
  const plainStyle = () => ({version: 8, sources: {}, layers: [{id: 'fundo', type: 'background', paint: {'background-color': cssVar('--soft')}}]});

  function ensureLayers(){
    if(gl.getSource('trip')) return;
    gl.addSource('trip', {type: 'geojson', data: {type: 'FeatureCollection', features: []}});
    const layers = (gl.getStyle().layers || []);
    const before = (layers.find(l => l.type === 'symbol' && /^(label_|place_)/.test(l.id)) || {}).id;
    const round = {'line-cap': 'round', 'line-join': 'round'};
    const width = ['interpolate', ['linear'], ['zoom'], 4, 3.5, 9, 5.5, 13, 7.5];
    gl.addSource('alts', {type: 'geojson', data: {type: 'FeatureCollection', features: []}});
    /* as outras rotas possíveis: finas e tracejadas. Uma faixa larga e invisível por baixo facilita o toque. */
    gl.addLayer({id: 'alts-line', type: 'line', source: 'alts', layout: round, paint: {'line-color': cssVar('--muted'), 'line-opacity': 0.01, 'line-width': ['interpolate', ['linear'], ['zoom'], 4, 12, 9, 16, 13, 20]}}, before);
    gl.addLayer({id: 'alts-dash', type: 'line', source: 'alts', layout: {'line-cap': 'butt', 'line-join': 'round'},
      paint: {'line-color': cssVar('--muted'), 'line-opacity': 0.9, 'line-dasharray': [2, 1.5], 'line-width': ['interpolate', ['linear'], ['zoom'], 4, 2, 9, 3, 13, 4.5]}}, before);
    /* a rota escolhida ganha um contorno forte, na cor do texto, para se destacar mesmo quando o caminho é seco (cinza) */
    gl.addLayer({id: 'trip-halo', type: 'line', source: 'trip', layout: round,
      paint: {'line-color': cssVar('--ink'), 'line-opacity': 0.95, 'line-width': ['interpolate', ['linear'], ['zoom'], 4, 8.5, 9, 12.5, 13, 16]}}, before);
    gl.addLayer({id: 'trip-casing', type: 'line', source: 'trip', layout: round,
      paint: {'line-color': cssVar('--casing'), 'line-opacity': 0.92, 'line-width': ['interpolate', ['linear'], ['zoom'], 4, 6, 9, 9, 13, 12]}}, before);
    gl.addLayer({id: 'trip-line', type: 'line', source: 'trip', layout: round, paint: {'line-color': ['get', 'color'], 'line-width': width}}, before);
  }
  function pushGL(){
    if(!glReady || !gl.getSource('trip')) return;
    if(S.editing){
      for(const id of ['trip','alts']) gl.getSource(id)?.setData({type:'FeatureCollection',features:[]});
      return;
    }
    /* caminho traçado e ainda não confirmado: uma linha escura, sem as cores da previsão */
    const ps = draft ? [{coords: draft.alts[draft.i].route.coords, color: cssVar('--ink')}] : (S.samples ? parts() : []);
    gl.getSource('trip').setData({type: 'FeatureCollection', features: ps.map(q => ({type: 'Feature', properties: {color: q.color}, geometry: {type: 'LineString', coordinates: continuousLine(q.coords)}}))});
    gl.setPaintProperty('trip-casing', 'line-color', cssVar('--casing'));
    if(gl.getLayer('trip-halo')) gl.setPaintProperty('trip-halo', 'line-color', cssVar('--ink'));
    if(gl.getLayer('alts-dash')) gl.setPaintProperty('alts-dash', 'line-color', cssVar('--muted'));
    /* as outras rotas possíveis ficam tracejadas, por baixo; tocar numa delas a escolhe */
    const others = (draft ? draft.alts : (S.alts && !S.demo ? S.alts : [])).map((a, i) => ({a, i})).filter(o => o.i !== (draft ? draft.i : S.alt));
    if(gl.getSource('alts')) gl.getSource('alts').setData({type: 'FeatureCollection', features: others.map(o => ({type: 'Feature', properties: {i: o.i}, geometry: {type: 'LineString', coordinates: continuousLine(o.a.route.coords)}}))});
  }
  function hideMenu(){ const m = $('#mapmenu'); if(m) m.hidden = true; }
  function showMenu(lngLat, pt){
    if(S.demo || S.busy || picking) return;
    const m = $('#mapmenu'), w = el.clientWidth, h = el.clientHeight;
    m.dataset.lat = lngLat.lat; m.dataset.lon = lngLat.lng;
    m.hidden = false;
    m.style.left = Math.max(8, Math.min(w - 206, pt.x - 24)) + 'px';
    m.style.top = Math.max(8, Math.min(h - m.offsetHeight - 8, pt.y + 10)) + 'px';
  }
  const mkEl = (cls, html = '') => { const d = document.createElement('div'); d.className = 'mk ' + cls; d.innerHTML = html; return d; };
  /* ponto de uma rota alternativa que fica mais longe da rota escolhida: é onde vai a etiqueta dela */
  function farPoint(c, m){
    const ms = [];
    for(let j = 0; j < m.length; j += Math.max(1, Math.floor(m.length / 160))) ms.push(m[j]);
    let best = c[Math.floor(c.length / 2)], bd = -1;
    for(let j = Math.floor(c.length * 0.08); j < c.length * 0.92; j += Math.max(1, Math.floor(c.length / 48))){
      const p = c[j], kx = Math.cos(p[1] * Math.PI / 180);
      let d = Infinity;
      for(const q of ms){ const dx = (q[0] - p[0]) * kx, dy = q[1] - p[1], dd = dx * dx + dy * dy; if(dd < d) d = dd; }
      if(d > bd){ bd = d; best = p; }
    }
    return best;
  }
  /* etiquetas das rotas alternativas, com o tempo de cada uma e a diferença para a escolhida */
  function altLabels(){
    altMk.forEach(m => m.remove()); altMk = [];
    const list = draft ? draft.alts : (S.alts && !S.demo ? S.alts : []), cur = draft ? draft.i : S.alt;
    if(!list || list.length < 2 || !list[cur]) return;
    const k = 1 + S.slack, main = list[cur].route;
    list.forEach((al, i) => {
      if(i === cur) return;
      const dm = (al.route.dur - main.dur) * k / 60;
      const txt = al.stale ? 'outro caminho' : `${durText(al.route.dur * k)}, ${Math.abs(dm) < 1 ? 'mesmo tempo' : minText(Math.abs(dm)) + (dm > 0 ? ' a mais' : ' a menos')}`;
      const e = mkEl('mk-alt', esc(txt));
      e.setAttribute('role', 'button'); e.setAttribute('aria-label', 'Usar esta rota: ' + txt);
      e.addEventListener('click', ev => { ev.stopPropagation(); if(draft) selectDraft(i); else useAlt(i); });
      altMk.push(new maplibregl.Marker({element: e}).setLngLat(farPoint(al.route.coords, main.coords)).addTo(gl));
    });
  }
  /* Duas rotas quase coincidentes podem ter etiquetas no mesmo pixel. Posicione
     primeiro os avisos, depois as alternativas, usando o tamanho real no mapa. */
  function arrangeLabels(){
    if(!glReady || !(hazMk.length || altMk.length)) return;
    const area = el.getBoundingClientRect();
    const taken = [...el.querySelectorAll('.mk:not(.mk-alt):not(.mk-chip)'), ...$('#mapwrap').querySelectorAll('.mapbtn'), $('#layers'), $('#glogo'), isMobile() && $('#layout'), $('#plan'), $('#camera-mode'), $('#camera-resume')]
      .filter(e => e && e.offsetWidth).map(e => e.getBoundingClientRect());
    const place = (m, initial) => {
      const {width, height} = m.getElement().getBoundingClientRect();
      const p = gl.project(m.getLngLat());
      if(p.x < 0 || p.x > area.width || p.y < 0 || p.y > area.height) return;
      // Com o resumo aberto, pode só haver espaço ao lado de um aviso.
      for(const dx of [0, -width*.75, width*.75]){
        const x = clamp(p.x + dx, width / 2 + 5, area.width - width / 2 - 5);
        const left = area.left + x - width / 2, right = left + width;
        for(const dy of [0, -1, 1, -2, 2, -3, 3, -4, 4]){
          const y = initial + dy * (height + 6);
          const top = area.top + p.y + y - height / 2, bottom = top + height;
          if(top < area.top || bottom > area.bottom || taken.some(b => left < b.right + 4 && right > b.left - 4 && top < b.bottom + 4 && bottom > b.top - 4)) continue;
          m.setOffset([x - p.x, y]);
          taken.push({left, right, top, bottom});
          return;
        }
      }
      m.setOffset([0, initial]);
    };
    hazMk.forEach(m => place(m, -28));
    altMk.forEach(m => place(m, 0));
  }
  // O MapLibre só acompanha os dedos cujos alvos ainda pertencem ao mapa.
  // Recriar um aviso durante a pinça transforma o gesto em arrasto de um dedo.
  let touchingMarker = false, redrawMarkers = false;
  function trackMarkerTouch(e){
    touchingMarker = Array.from(e.touches).some(t =>
      el.contains(t.target) && t.target.closest?.('.mk'));
    if(!touchingMarker && redrawMarkers) requestAnimationFrame(()=>{
      if(redrawMarkers && glReady && kind === 'gl') markersGL();
    });
  }
  function markersGL(){
    if(touchingMarker){ redrawMarkers = true; return; }
    redrawMarkers = false;
    if(S.editing || (!draft && !S.samples)){
      for(const marker of [...altMk, ...hazMk, ...viaMk, mk.a, mk.b, mk.you, mk.handle]) marker?.remove();
      altMk = []; hazMk = []; viaMk = [];
      return;
    }
    altLabels();
    requestAnimationFrame(arrangeLabels);
    const dc = draft ? draft.alts[draft.i].route.coords : null;
    const a = draft ? {lon: dc[0][0], lat: dc[0][1]} : S.samples[0], b = draft ? {lon: dc[dc.length - 1][0], lat: dc[dc.length - 1][1]} : S.samples[S.samples.length - 1], s = draft ? a : S.samples[S.scrub];
    if(!mk.a){
      mk.a = new maplibregl.Marker({element: mkEl('mk-a')});
      mk.b = new maplibregl.Marker({element: mkEl('mk-b')});
      mk.you = new maplibregl.Marker({element: mkEl('mk-you')});
    }
    mk.a.setLngLat([a.lon, a.lat]).addTo(gl);
    mk.b.setLngLat([b.lon, b.lat]).addTo(gl);
    viaMk.forEach(m => m.remove());
    let nStop = 0;
    viaMk = (S.demo ? [] : ((draft ? draft.vias : S.vias) || [])).map(p => {
      const e = p.pass ? mkEl('mk-pass') : mkEl('mk-via', String(++nStop));
      if(p.pass){ e.title = 'Clique para tirar este ponto de passagem'; e.setAttribute('role', 'button'); e.addEventListener('click', ev => { ev.stopPropagation(); Vias.drop(p); }); }
      return new maplibregl.Marker({element: e}).setLngLat([p.lon, p.lat]).addTo(gl);
    });
    hazMk.forEach(m => m.remove());
    if(draft){ hazMk = []; mk.you.remove(); arrangeLabels(); return; }
    hazMk = hazards().map(h => {
      const chip = mkEl('mk-chip', icon(h.ic) + h.label);
      chip.setAttribute('role', 'button'); chip.setAttribute('aria-label', h.label + ' possível neste trecho');
      chip.addEventListener('click', ev => { ev.stopPropagation(); focusPoint(h.i); });
      return new maplibregl.Marker({element: chip, offset: [0, -28]})
        .setLngLat([S.samples[h.i].lon, S.samples[h.i].lat]).addTo(gl);
    });
    mk.you.setLngLat([s.lon, s.lat]).addTo(gl);
    mk.you.getElement().style.zIndex = '3';
    // Evita um quadro de sobreposição a cada atualização do mapa. O
    // próximo quadro ainda confere o enquadramento depois da animação.
    arrangeLabels();
  }
  /* a pessoa aproximou ou moveu o mapa, e o caminho novo passa pela área à vista: o enquadramento fica como está.
     Assim dá para fazer vários ajustes seguidos no mesmo ponto sem ter de voltar a ele. */
  function holds(R){
    if(!userMoved || !glReady || !R) return false;
    try{
      const b = gl.getBounds(), c = R.coords, step = Math.max(1, Math.floor(c.length / 500));
      for(let i = 0; i < c.length; i += step) if(b.contains(c[i])) return true;
    }catch(_){ /* sem mapa pronto */ }
    return false;
  }
  /* no celular, o logotipo do Google fica logo abaixo das camadas e da legenda */
  function placeCredit(){
    const box = $('#glogo');
    if(!box || box.hidden) return;
    if(!isMobile()){ box.style.top = ''; return; }
    const base = box.parentElement.getBoundingClientRect(), lay = $('#layers'), plan = $('#plan');
    const y = (!lay.hidden ? lay.getBoundingClientRect().bottom : plan.classList.contains('is-min') ? plan.getBoundingClientRect().bottom : 70) - base.top + 8;
    box.style.top = Math.round(y) + 'px';
  }
  function fitGL(animate = true){
    if(S.editing) return;
    if(TripCamera.active() && glReady) gl.jumpTo({pitch:0,bearing:0});
    const R = draft ? draft.alts[draft.i].route : S.route;
    if(!glReady || !R) { needFit = true; return; }
    needFit = false;
    let x0 = 180, x1 = -180, y0 = 90, y1 = -90;
    for(const p of continuousLine(R.coords)){ if(p[0] < x0) x0 = p[0]; if(p[0] > x1) x1 = p[0]; if(p[1] < y0) y0 = p[1]; if(p[1] > y1) y1 = p[1]; }
    gl.resize();
    try{ gl.fitBounds([[x0, y0], [x1, y1]], {padding: pad(), maxZoom: 14, duration: (animate && !reduceMotion()) ? 600 : 0}); }
    catch(_){ gl.fitBounds([[x0, y0], [x1, y1]], {padding: 30, maxZoom: 14, duration: 0}); }
  }
  /* o fundo do mapa: o do Google, quando a rota é pedida a ele e a Map Tiles API está liberada; senão, o do OpenStreetMap */
  async function baseStyle(){
    const g = await GMap.style(isDark());
    gBase = !!g;
    return g || API.style[isDark() ? 'dark' : 'light'];
  }
  /* logotipo e direitos do Google sobre o mapa dele, como os termos pedem */
  function gCredit(){
    const box = $('#glogo'), img = $('#glogo-img');
    box.hidden = !gBase;
    if(!gBase) return;
    placeCredit();
    if(img && !img.getAttribute('src')){ img.onerror = () => { img.hidden = true; $('#glogo-text').textContent = 'Google  ' + $('#glogo-text').textContent; }; img.src = 'https://maps.gstatic.com/mapfiles/api-3/images/google_gray.svg'; }
    clearTimeout(gCredit.t);
    gCredit.t = setTimeout(async () => { const c = await GMap.copyright(gl.getBounds(), gl.getZoom()); if(c) $('#glogo-text').textContent = (img.hidden ? 'Google · ' : '') + c; }, 1200);
  }
  async function initGL(){
    await loadLib();
    const st0 = await baseStyle();
    gl = new maplibregl.Map({
      container: el, style: st0, center: [-49, -15], zoom: 2.7,
      attributionControl: false, cooperativeGestures: !isMobile(),
      dragRotate: true, touchZoomRotate: true, bearingSnap: 0, pitchWithRotate: false, touchPitch: false,
      locale: {
        'CooperativeGesturesHandler.WindowsHelpText': 'Use Ctrl + rolagem para dar zoom no mapa',
        'CooperativeGesturesHandler.MacHelpText': 'Use ⌘ + rolagem para dar zoom no mapa',
        'CooperativeGesturesHandler.MobileHelpText': 'Use dois dedos para mover o mapa'
      }
    });
    kind = 'gl';
    for(const name of ['touchstart','touchend','touchcancel'])
      el.addEventListener(name, trackMarkerTouch, {capture:true,passive:true});
    $('#recenter').hidden = false;
    $('#fitall').hidden = !(draft || S.route);
    TripCamera.init(gl,fitGL);
    try{
      gl.addControl(new maplibregl.AttributionControl({compact: true}), isMobile() ? 'top-right' : 'bottom-right');
      gl.addControl(new maplibregl.NavigationControl({showCompass: false}), 'bottom-right');
    }catch(_){ /* opcional */ }
    gl.once('load', () => {
      /* em telas estreitas, começa com os créditos do mapa recolhidos no botão "i" */
      const a = el.querySelector('.maplibregl-ctrl-attrib');
      if(a && el.clientWidth < 560){ a.removeAttribute('open'); a.classList.remove('maplibregl-compact-show'); }
    });
    gl.on('style.load', () => {
      glReady = true; clearTimeout(styleTimer); gCredit();
      ensureLayers(); pushGL(); markersGL();
      if(TripCamera.active()) TripCamera.refresh(); else if(needFit) fitGL();
    });
    gl.on('click', e => {
      const menuOpen = !$('#mapmenu').hidden;
      hideMenu();
      if(menuOpen && !picking) return;                      /* com o menu aberto, um toque em qualquer ponto só o fecha */
      if(picking){ const cb = picking; picking = null; cb({lat: e.lngLat.lat, lon: e.lngLat.lng}); return; }
      if(S.editing){ showMenu(e.lngLat, e.point); return; }
      /* toque numa rota alternativa (em cinza), longe da rota atual: passa a usá-la */
      const box = [[e.point.x - 9, e.point.y - 9], [e.point.x + 9, e.point.y + 9]];
      let onMain = false, alt = null;
      try{ onMain = gl.queryRenderedFeatures(box, {layers: ['trip-line']}).length > 0; alt = gl.queryRenderedFeatures(box, {layers: ['alts-line']})[0] || null; }catch(_){ /* camadas ainda não prontas */ }
      if(!onMain && alt){ if(draft) selectDraft(+alt.properties.i); else useAlt(+alt.properties.i); return; }
      if(!draft && S.samples){
        const i = nearest(e.point.x, e.point.y, s => { const p = gl.project([s.lon, s.lat]); return [p.x, p.y]; });
        if(i >= 0){ setScrub(i); return; }
      }
      /* toque fora da rota: abre o menu para partir dali, passar por ali ou chegar ali */
      if(!onMain) showMenu(e.lngLat, e.point);
    });
    /* computador: a rota escolhida pode ser puxada com o mouse para passar por outro caminho, como nos apps de mapa.
       Ao passar o mouse sobre ela, o cursor vira uma mão e aparece um ponto branco; arrastar e soltar cria a passagem. */
    let pull = null;
    const canPull = () => !isMobile() && !picking && !S.busy && !S.demo && !S.editing && !!(draft || S.samples);
    const handle = () => { if(!mk.handle) mk.handle = new maplibregl.Marker({element: mkEl('mk-handle')}); return mk.handle; };
    gl.on('mousemove', 'trip-halo', e => { if(pull || !canPull()) return; gl.getCanvas().style.cursor = 'grab'; handle().setLngLat(e.lngLat).addTo(gl); });
    gl.on('mouseleave', 'trip-halo', () => { if(pull) return; gl.getCanvas().style.cursor = ''; if(mk.handle) mk.handle.remove(); });
    gl.on('mousedown', 'trip-halo', e => {
      if(!canPull() || (e.originalEvent && (e.originalEvent.button !== 0 || e.originalEvent.ctrlKey))) return;
      e.preventDefault();                                   /* o mapa fica parado enquanto a rota é puxada */
      pull = {x: e.point.x, y: e.point.y, ll: e.lngLat, moved: false};
      gl.getCanvas().style.cursor = 'grabbing';
    });
    gl.on('mousemove', e => {
      if(!pull) return;
      if(Math.hypot(e.point.x - pull.x, e.point.y - pull.y) > 6) pull.moved = true;
      handle().setLngLat(e.lngLat).addTo(gl);
    });
    gl.on('mouseup', e => {
      if(!pull) return;
      const p = pull; pull = null;
      gl.getCanvas().style.cursor = ''; if(mk.handle) mk.handle.remove();
      if(p.moved) passAt(e.lngLat.lat, e.lngLat.lng, {from: {lat: p.ll.lat, lon: p.ll.lng}});
    });
    window.addEventListener('mouseup', () => { if(pull){ pull = null; gl.getCanvas().style.cursor = ''; if(mk.handle) mk.handle.remove(); } });
    /* tocar e segurar (ou botão direito) num ponto do mapa: partir dali, parar ali ou chegar ali */
    gl.on('contextmenu', e => {
      const o = e.originalEvent;
      o?.preventDefault();
      // No celular só o temporizador de um dedo abre o menu.
      if(o?.pointerType !== 'touch' && !o?.sourceCapabilities?.firesTouchEvents) showMenu(e.lngLat, e.point);
    });
    let lp, lp0, blockTap = false;
    gl.on('touchstart', e => {
      clearTimeout(lp);
      blockTap = e.points.length > 1;
      if(blockTap){ hideMenu(); return; }
      const ll = e.lngLat, pt = e.point; lp0 = pt;
      lp = setTimeout(() => { blockTap = true; showMenu(ll, pt); }, 650);
    });
    gl.on('touchmove', e => { if(lp0 && e.point && Math.hypot(e.point.x - lp0.x, e.point.y - lp0.y) > 10) clearTimeout(lp); });
    gl.on('touchend', e => {
      clearTimeout(lp);
      // Evita o clique sintetizado após uma pinça, giro ou toque longo.
      if(blockTap && e.originalEvent.cancelable) e.originalEvent.preventDefault();
    });
    gl.on('touchcancel', () => clearTimeout(lp));
    gl.on('movestart', () => { clearTimeout(lp); hideMenu(); });
    gl.on('error', () => { /* falhas de tile não interrompem o app */ });
    gl.on('moveend', gCredit);
    gl.on('moveend', () => requestAnimationFrame(arrangeLabels));
    /* enquanto a pessoa não mexer no mapa, a rota continua enquadrada quando o tamanho muda */
    ['dragstart', 'zoomstart', 'rotatestart'].forEach(t => gl.on(t, e => { if(e.originalEvent) userMoved = true; }));
    if('ResizeObserver' in window) new ResizeObserver(() => {
      clearTimeout(fitTimer);
      fitTimer = setTimeout(() => { if(TripCamera.active()) TripCamera.refresh(); else if(kind === 'gl' && S.route && !userMoved) fitGL(false); }, 160);
    }).observe(el);
    styleTimer = setTimeout(() => {
      if(glReady) return;
      note('Mapa de fundo indisponível agora');
      if(gBase){ gBase = false; GMap.unavailable(); }
      try{ gl.setStyle(plainStyle()); }catch(_){ /* segue sem fundo */ }
    }, 9000);
  }

  /* ----- esquema sem mapa de fundo (modo exemplo ou sem WebGL) ----- */
  function drawSketch(){
    if(S.editing || (!draft && !S.samples)){ sketchPts=[]; el.innerHTML = ''; return; }
    const preview = draft?.alts[draft.i].route;
    const samples = preview ? sampleRoute(preview) : S.samples;
    const w = el.clientWidth || 320, h = el.clientHeight || 280, P0 = pad();
    const pd = {t: Math.max(44, P0.top + 10), r: 34, b: Math.max(44, P0.bottom + 6), l: 34};
    const mx = lon => wrapLon(lon - samples[0].lon) * Math.PI / 180, my = lat => Math.log(Math.tan(Math.PI / 4 + lat * Math.PI / 360));
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for(const s of samples) for(const p of s.piece){
      const x = mx(p[0]), y = my(p[1]);
      if(x < x0) x0 = x; if(x > x1) x1 = x; if(y < y0) y0 = y; if(y > y1) y1 = y;
    }
    const iw = Math.max(40, w - pd.l - pd.r), ih = Math.max(40, h - pd.t - pd.b);
    const sc = Math.min(iw / Math.max(1e-9, x1 - x0), ih / Math.max(1e-9, y1 - y0));
    const ox = pd.l + (iw - (x1 - x0) * sc) / 2, oy = pd.t + (ih - (y1 - y0) * sc) / 2;
    const P = (lon, lat) => [f1(ox + (mx(lon) - x0) * sc), f1(oy + (y1 - my(lat)) * sc)];
    const ps = preview ? [{coords:preview.coords,color:cssVar('--ink')}] : parts();
    const poly = piece => {
      const st = Math.max(1, Math.ceil(piece.length / 50));
      return piece.filter((_, k) => k % st === 0 || k === piece.length - 1).map(p => P(p[0], p[1]).join(',')).join(' ');
    };
    const lines = ps.map(q => poly(q.coords));
    let g = '';
    lines.forEach(l => { g += `<polyline points="${l}" fill="none" stroke="${cssVar('--casing')}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>`; });
    lines.forEach((l, i) => { g += `<polyline points="${l}" fill="none" stroke="${ps[i].color}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>`; });
    sketchPts = samples.map(s => P(s.lon, s.lat));

    /* alguns nomes de lugar, sem sobrepor */
    const n = samples.length, boxes = [], ink = cssVar('--ink'), halo = cssVar('--soft');
    const label = (i, bold) => {
      const nm = preview ? (i===0 ? draft.from.label : i===n-1 ? draft.to.label : '') : sampleName(i); if(!nm) return;
      const tw = textW(nm, 12, bold ? 700 : 500), [x, y] = sketchPts[i];
      const nb = i === 0 ? sketchPts[1] : i === n - 1 ? sketchPts[n - 2] : null;
      const below = nb ? nb[1] <= y : i % 2 === 1;
      let lx = clamp(x - tw / 2, 6, w - tw - 6), ly = below ? y + 24 : y - 14;
      if(ly < pd.t - 8) ly = y + 24;
      if(ly > h - pd.b + 30) ly = y - 14;
      const box = {a: lx - 6, b: lx + tw + 6, t: ly - 13, u: ly + 5};
      if(boxes.some(q => box.a < q.b && box.b > q.a && box.t < q.u && box.u > q.t)) return;
      if(boxes.some(q => q.nm === nm)) return;
      box.nm = nm; boxes.push(box);
      g += `<text x="${f1(lx)}" y="${f1(ly)}" font-size="12" font-weight="${bold ? 700 : 500}" fill="${ink}" stroke="${halo}" stroke-width="3.5" paint-order="stroke" stroke-linejoin="round">${esc(nm)}</text>`;
    };
    label(0, true); label(n - 1, true);
    const stepL = Math.max(1, Math.round((n - 1) / Math.max(2, Math.floor(w / 110))));
    for(let i = stepL; i < n - 1; i += stepL) label(i, false);

    const [ax, ay] = sketchPts[0], [bx, by] = sketchPts[n - 1], surf = cssVar('--surface'), yel = cssVar('--yellow'), ony = cssVar('--on-yellow');
    g += `<circle cx="${ax}" cy="${ay}" r="6" fill="${surf}" stroke="${ink}" stroke-width="3.5"/>`;
    g += `<circle cx="${bx}" cy="${by}" r="8.5" fill="${surf}" stroke="${ink}" stroke-width="1.5"/><circle cx="${bx}" cy="${by}" r="5" fill="${ink}"/>`;
    let prevH = -9, lift = 0;
    if(!preview) hazards().forEach(hz => {
      const [x, y] = sketchPts[hz.i], lab = hz.label, cw = textW(lab, 12, 700) + 32;
      lift = (hz.i - prevH <= 2) ? lift + 1 : 0; prevH = hz.i;
      const cx = clamp(x - cw / 2, 4, w - cw - 4), cy = y - 36 - lift * 28;
      g += `<g transform="translate(${f1(cx)},${f1(cy)})"><rect width="${f1(cw)}" height="24" rx="12" fill="${yel}" stroke="${ony}" stroke-width="1.5"/>` +
        `<use href="#i-${hz.ic}" x="7" y="5.5" width="13" height="13" fill="none" stroke="${ony}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>` +
        `<text x="24" y="16.5" font-size="12" font-weight="700" fill="${ony}">${lab}</text></g>`;
    });
    if(!preview){
      const [sx, sy] = sketchPts[S.scrub];
      g += `<circle cx="${sx}" cy="${sy}" r="11.5" fill="#fff" opacity=".95"/><circle cx="${sx}" cy="${sy}" r="8.5" fill="${yel}" stroke="${ony}" stroke-width="2.5"/>`;
    }
    el.innerHTML = `<svg class="sketch" viewBox="0 0 ${w} ${h}" role="img" aria-label="Esquema da rota, colorida pela camada selecionada">${g}</svg>`;
  }
  function initSketch(msg){
    if(gBase){ gBase = false; GMap.unavailable(); }
    kind = 'sketch';
    $('#recenter').hidden = $('#fitall').hidden = true;
    note(msg);
    el.addEventListener('click', e => {
      if(kind !== 'sketch' || S.editing || draft || !S.samples) return;
      const r = el.getBoundingClientRect();
      const i = nearest(e.clientX - r.left, e.clientY - r.top, (s, k) => sketchPts[k] || [1e9, 1e9]);
      if(i >= 0) setScrub(i);
    });
    if('ResizeObserver' in window) new ResizeObserver(() => { if(kind === 'sketch') drawSketch(); }).observe(el);
  }

  return {
    async init(live){
      el = $('#map');
      if(kind) return;
      if(live){
        try{ await initGL(); }
        catch(_){ if(gl){ try{ gl.remove(); }catch(__){ /* nada */ } gl = null; } el.innerHTML = ''; initSketch('Sem mapa de fundo neste navegador'); }
      } else initSketch(isMobile() ? '' : 'Esquema da rota de exemplo');
      if(S.samples) this.setTrip();
    },
    me(lon,lat,force,fix){ if(kind==='gl') TripCamera.setPosition(lon,lat,force,fix); },
    meOff(){ TripCamera.clear(); },
    follow(){ return TripCamera.follow(); },
    camera(active){ TripCamera.session(active); },
    _gl(){ return gl; },
    /* botão de enquadrar: volta a mostrar a rota inteira */
    fitAll(){ if(kind !== 'gl' || !(draft || S.route)) return; TripCamera.pause(true); userMoved = false; fitGL(true); },
    credit(){ placeCredit(); },                       /* para os testes */
    say(t){ note(t); clearTimeout(this._sayT); this._sayT = setTimeout(() => note(''), 6000); },
    /* troca o fundo do mapa (Google ou OpenStreetMap) quando a chave ou a escolha da rota muda */
    async restyle(){ if(kind !== 'gl') return; const st = await baseStyle(); glReady = false; try{ gl.setStyle(st); }catch(_){ /* mantém o estilo atual */ } },
    /* modo de escolha: o próximo toque no mapa devolve o ponto */
    canPick(){ return kind === 'gl' && glReady; },
    /* só para os testes: onde um ponto do mapa aparece na tela */
    _px(lon, lat){ if(kind !== 'gl' || !glReady) return null; const q = gl.project([lon, lat]), b = el.getBoundingClientRect(); return {x: b.left + q.x, y: b.top + q.y}; },
    /* mostra um caminho traçado e ainda não confirmado (ou volta ao normal, com null) */
    /* refit: consulta nova, enquadra o caminho inteiro; num ajuste, o mapa fica onde a pessoa deixou (ver holds) */
    setDraft(d, refit){
      draft = d;
      $('#fitall').hidden = kind !== 'gl' || !(d || S.route);
      if(kind === 'sketch'){ if(d) drawSketch(); return; }
      if(kind !== 'gl' || !glReady) return;
      pushGL(); markersGL();
      if(d && (refit || !holds(d.alts[d.i].route))){ userMoved = false; fitGL(true); }
    },
    pick(cb){ picking = cb; hideMenu(); },
    hideMenu,
    async goLive(){
      if(kind === 'gl') return;
      const old = el; kind = null;
      const fresh = old.cloneNode(false); old.replaceWith(fresh); el = fresh; note('');
      try{ await initGL(); }catch(_){ initSketch('Sem mapa de fundo neste navegador'); }
    },
    setTrip(refit){
      $('#fitall').hidden = kind !== 'gl' || !S.route;
      if(kind === 'gl'){ pushGL(); if(glReady) markersGL(); if(TripCamera.active()) TripCamera.refresh(); else if(refit || !holds(S.route)){ userMoved = false; requestAnimationFrame(() => { if(!TripCamera.active()) fitGL(true); }); } }
      else if(kind === 'sketch') drawSketch();
    },
    paint(){
      if(kind === 'gl'){ pushGL(); if(glReady) markersGL(); }
      else if(kind === 'sketch') drawSketch();
    },
    /* o espaço livre mudou (painel subiu ou desceu, tela girou): reenquadra se a pessoa não mexeu no mapa */
    refit(animate){
      if(TripCamera.active()){ TripCamera.refresh(); return; }
      if(kind === 'gl'){ if(S.route && !userMoved) fitGL(!!animate); }
      else if(kind === 'sketch') drawSketch();
    },
    resized(){
      if(TripCamera.active()){ TripCamera.refresh(); return; }
      if(kind === 'gl'){ try{ gl.resize(); }catch(_){ /* nada */ } if(S.route && !userMoved) fitGL(false); }
      else if(kind === 'sketch') drawSketch();
    },
    scrub(pan){
      if(S.editing || !S.samples) return;
      const s = S.samples[S.scrub];
      if(kind === 'gl' && mk.you){
        mk.you.setLngLat([s.lon, s.lat]);
        if(pan && glReady && !TripCamera.active()){
          const p = gl.project([s.lon, s.lat]), c = gl.getContainer(), pd = pad();
          if(p.x < 24 || p.y < pd.top - 10 || p.x > c.clientWidth - 24 || p.y > c.clientHeight - pd.bottom + 10) gl.easeTo({center: [s.lon, s.lat], padding: pd, duration: reduceMotion() ? 0 : 350});
        }
      } else if(kind === 'sketch') drawSketch();
    },
    theme(){
      if(kind === 'gl') this.restyle();
      else if(kind === 'sketch') drawSketch();
    }
  };
})();

/* ================= modo exemplo (quando não há acesso à internet) ================= */
const Demo = (() => {
  /* traçado aproximado Rio de Janeiro – São Paulo, só para ilustrar */
  const WP = [
    [-43.1790, -22.9030, 'Rio de Janeiro', 'u'], [-43.2250, -22.8930, '', 'u'], [-43.2800, -22.8500, '', 'u'], [-43.3350, -22.8250, '', 'u'],
    [-43.3700, -22.8050, 'São João de Meriti', 'h'], [-43.4500, -22.7700, 'Nova Iguaçu', 'h'], [-43.5500, -22.7250, 'Queimados', 'h'],
    [-43.6500, -22.7050, 'Seropédica', 'h'], [-43.7300, -22.6650, 'Paracambi', 's'], [-43.8000, -22.6400, 'Serra das Araras', 's'],
    [-43.8900, -22.6250, 'Piraí', 'h'], [-44.0000, -22.5700, 'Pinheiral', 'h'], [-44.1050, -22.5450, 'Volta Redonda', 'h'],
    [-44.1800, -22.5450, 'Barra Mansa', 'h'], [-44.3200, -22.4900, 'Porto Real', 'h'], [-44.4500, -22.4700, 'Resende', 'h'],
    [-44.5650, -22.4950, 'Itatiaia', 'h'], [-44.6900, -22.5050, 'Engenheiro Passos', 'h'], [-44.7750, -22.5400, 'Queluz', 'h'],
    [-44.9000, -22.5750, 'Lavrinhas', 'h'], [-45.0100, -22.6650, 'Cachoeira Paulista', 'h'], [-45.1250, -22.7350, 'Lorena', 'h'],
    [-45.1950, -22.8150, 'Guaratinguetá', 'h'], [-45.2350, -22.8500, 'Aparecida', 'h'], [-45.3050, -22.9000, 'Roseira', 'h'],
    [-45.4500, -22.9500, 'Pindamonhangaba', 'h'], [-45.5600, -23.0300, 'Taubaté', 'h'], [-45.7050, -23.1000, 'Caçapava', 'h'],
    [-45.8850, -23.1950, 'São José dos Campos', 'h'], [-45.9650, -23.3000, 'Jacareí', 'h'], [-46.1000, -23.3500, 'Guararema', 'h'],
    [-46.2300, -23.3400, 'Santa Isabel', 'h'], [-46.3200, -23.3950, 'Arujá', 'h'], [-46.4400, -23.4400, '', 'h'],
    [-46.5300, -23.4650, 'Guarulhos', 'u'], [-46.5900, -23.5150, '', 'u'], [-46.6330, -23.5500, 'São Paulo', 'u']
  ];
  const N = 8, SPEED = {u: 40, h: 96, s: 58};
  const g = (x, mu, s) => Math.exp(-0.5 * ((x - mu) / s) ** 2);
  /* campo de chuva inventado: uma pancada de tarde no meio do caminho, garoa de manhã na chegada, chuva à noite na saída */
  const field = (hl, u, q, wide, dayK) =>
    10.5 * q.amp * g(hl, 15.8 + q.dt, 1.5 * wide) * g(u, 0.43 + q.du, 0.09 * wide) * (dayK === 1 ? 0.55 : 1) +
    1.1 * q.amp * g(hl, 7.2 + q.dt * 0.5, 1.4 * wide) * g(u, 0.93, 0.07 * wide) +
    2.4 * q.amp * g(hl, 20.6 + q.dt, 1.6 * wide) * g(u, 0.08 + q.du, 0.08 * wide);
  const grid = day0 => ({t0: Math.floor((day0 - 2 * HOUR) / HOUR) * HOUR, nH: 24 * 3 + 6});
  const clockOf = ms => { const d = new Date(ms); return d.getHours() + d.getMinutes() / 60; };

  function route(){
    const coords = [], zone = [];
    for(let i = 0; i < WP.length - 1; i++){
      const p0 = WP[Math.max(0, i - 1)], p1 = WP[i], p2 = WP[i + 1], p3 = WP[Math.min(WP.length - 1, i + 2)];
      for(let k = 0; k < N; k++){
        const t = k / N, t2 = t * t, t3 = t2 * t;
        const cr = d => 0.5 * (2 * p1[d] + (-p0[d] + p2[d]) * t + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t2 + (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * t3);
        coords.push([cr(0), cr(1)]); zone.push(p1[3]);
      }
    }
    coords.push([WP[WP.length - 1][0], WP[WP.length - 1][1]]);
    const cumDist = [0], cumDur = [0];
    for(let i = 1; i < coords.length; i++){
      const d = hav(coords[i - 1], coords[i]) * 1.08;
      cumDist.push(cumDist[i - 1] + d);
      cumDur.push(cumDur[i - 1] + d / (SPEED[zone[i - 1]] / 3.6));
    }
    const last = coords.length - 1;
    const roads = [{label: 'Av. Brasil', from: 0, to: 4 * N}, {label: 'BR-116', from: 4 * N, to: 34 * N}, {label: 'Marginal Tietê', from: 34 * N, to: last}];
    return {coords, cumDist, cumDur, dist: cumDist[last], dur: cumDur[last], roads};
  }

  function places(samples){
    return samples.map(s => {
      let best = '', bd = Infinity;
      for(const w of WP){ if(!w[2]) continue; const d = hav([s.lon, s.lat], w); if(d < bd){ bd = d; best = w[2]; } }
      return bd < 13000 ? {city: best, district: '', street: '', county: ''} : null;
    });
  }

  /* cenários inventados: cada membro desloca a pancada no tempo e no espaço e muda a força dela */
  function ensembles(samples, day0){
    const {t0, nH} = grid(day0), total = samples[samples.length - 1].dist;
    const sizes = {ecmwf_ifs025: 51, gfs_seamless: 31, icon_seamless: 40};
    const bias = {ecmwf_ifs025: [0, 1], gfs_seamless: [0.6, 0.75], icon_seamless: [-0.4, 1.15]};
    let seed = 20261110;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const gauss = () => { let s = 0; for(let k = 0; k < 6; k++) s += rnd(); return (s - 3) / 0.7071; };
    const hl = [], dk = [];
    for(let h = 0; h < nH; h++){ hl.push(clockOf(t0 + h * HOUR)); dk.push(Math.floor((t0 + h * HOUR - day0) / DAY)); }
    const E = {list: ENS.slice(), data: {}, total: 0};
    for(const e of ENS){
      const M = sizes[e.id], b = bias[e.id];
      const par = Array.from({length: M}, () => ({dt: b[0] + gauss() * 1.1, amp: b[1] * 0.85 * Math.exp(gauss() * 0.55) * (rnd() < 0.12 ? 0 : 1), du: gauss() * 0.05}));
      const rows = samples.map(s => {
        const u = s.dist / total;
        return par.map(q => {
          const a = new Array(nH);
          for(let h = 0; h < nH; h++){ const p = field(hl[h], u, q, 1.15, dk[h]); a[h] = p < 0.08 ? 0 : Math.round(p * 10) / 10; }
          return a;
        });
      });
      E.data[e.id] = {t0, n: nH, m: M, rows}; E.total += M;
    }
    return E;
  }

  /* campo de tempo inventado, mas com a mesma forma dos dados reais */
  function weather(samples, day0){
    const {t0, nH} = grid(day0), total = samples[samples.length - 1].dist;
    const tune = {
      ecmwf_ifs: {dt: 0, amp: 1, du: 0, w: 0}, gfs_seamless: {dt: 0.9, amp: 0.62, du: 0.05, w: 4},
      icon_seamless: {dt: -0.5, amp: 1.3, du: -0.03, w: -3}, ukmo_seamless: {dt: 0.3, amp: 0.9, du: 0.02, w: 2}
    };
    const wx = {models: {}, list: MODELS.slice(), failed: [], beyond: [], extra: {list: [], data: {}}, lag: {data: {}, n: 0}, ens: ensembles(samples, day0)};
    for(const m of MODELS){
      const q = tune[m.id], data = {};
      VARS.forEach(v => { data[v] = samples.map(() => new Array(nH)); });
      samples.forEach((s, si) => {
        const u = s.dist / total;
        for(let h = 0; h < nH; h++){
          const hl = clockOf(t0 + h * HOUR), dayK = Math.floor((t0 + h * HOUR - day0) / DAY);
          let p = field(hl, u, q, 1, dayK);
          p = p < 0.08 ? 0 : Math.round(p * 10) / 10;
          const fog = g(hl, 5.8, 1.3) * g(u, 0.19, 0.045) > 0.45 && q.amp >= 0.9;
          data.precipitation[si][h] = p;
          data.showers[si][h] = Math.round(p * (hl >= 11 && hl < 23 ? 0.85 : 0.15) * 10) / 10;      /* à tarde é pancada; de manhã, chuva contínua */
          data.cape[si][h] = Math.round(300 + 1500 * g(hl, 15.5, 3));
          data.weather_code[si][h] = p >= 6 ? 95 : p >= 2 ? 63 : p >= 0.2 ? 61 : fog ? 45 : (hl > 11 && hl < 19 ? 2 : 1);
          data.temperature_2m[si][h] = Math.round((22 + 7 * Math.cos((hl - 15) / 24 * 2 * Math.PI) - 3.5 * g(u, 0.2, 0.07) - 2 * g(u, 0.52, 0.25) - (p > 1 ? 2.5 : 0)) * 10) / 10;
          data.wind_gusts_10m[si][h] = Math.round(16 + 9 * Math.max(0, Math.sin((hl - 9) / 12 * Math.PI)) + (p > 3 ? 30 * Math.min(1, p / 9) : 0) + q.w);
          data.visibility[si][h] = fog ? 400 : 24000;
          data.is_day[si][h] = Solar.position(s.lat,s.lon,t0 + h * HOUR)?.night ? 0 : 1;
        }
      });
      wx.models[m.id] = {t0, n: nH, data};
    }
    return wx;
  }

  /* relevo inventado, parecido com o da Dutra: baixada, serra, vale e a subida final */
  function reliefDemo(rt){
    const prof = [[0, 12], [0.14, 40], [0.185, 70], [0.205, 470], [0.26, 400], [0.33, 410], [0.38, 520], [0.45, 530], [0.6, 560], [0.8, 610], [0.9, 640], [0.95, 780], [1, 760]];
    const pts = alongByDist(rt, 110);
    pts.forEach(p => {
      const u = p.d / rt.dist; let k = 0;
      while(k < prof.length - 2 && prof[k + 1][0] < u) k++;
      const a = prof[k], b = prof[k + 1];
      p.h = a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]);
    });
    return relief(pts);
  }

  return {
    route, places, weather, reliefDemo,
    from: {label: 'Rio de Janeiro', detail: '', lat: WP[0][1], lon: WP[0][0]},
    to: {label: 'São Paulo', detail: '', lat: WP[WP.length - 1][1], lon: WP[WP.length - 1][0]}
  };
})();

/* ================= formulário e fluxo ================= */
const els = {};
S.pick = {from: null, to: null};
S.routeId = 0;
S.sheet = 'peek';
const sleep = ms => new Promise(r => setTimeout(r, ms));

function setBusy(on, msg = ''){
  S.busy = on;
  if(!on) S.openedDuringLoad=false;
  els.go.setAttribute('aria-busy', String(on));
  els.go.disabled = on;
  // Evita combinar um endereço digitado durante a consulta com a rota já solicitada.
  for(const field of $$('#plan-body > :is(.od,.od-extra,.when,#repeat-hour,.seg,.saved,.plan-edit)')) field.inert = on;
  els.status.textContent = on ? msg : '';
  els.layout.classList.toggle('is-loading', on && !!S.trip);
  if($('#vehicle').open) Vehicle.render();
}
function hideError(){ els.error.hidden = true; els.error.textContent = ''; }
function showError(e){
  els.error.textContent = (e && e.user) ? e.message : 'Algo não saiu como esperado. Tente de novo em instantes.';
  els.error.hidden = false;
  els.plan.classList.remove('is-min');          /* no celular, o erro aparece junto do formulário */
  if(!(e && e.user) && window.console) console.error(e);
  /* só a categoria: a mensagem pode trazer o que a pessoa digitou */
  if(!(e && e.user)) Stats.once('falha: erro inesperado');
  else if(/limite gratuito/.test(e.message)) Stats.once('falha: limite gratuito do Open-Meteo');
}

function readDepart(){
  // O instante é a referência. Os campos não distinguem duas ocorrências
  // da mesma hora, nem guardam segundos ou o fuso anterior do aparelho.
  if(Number.isFinite(S.liveDepart)) return S.liveDepart;
  return S.when.ms;
}
/* O horário de saída começa em "agora" e segue o relógio até a pessoa escolher outro. Nunca fica no passado
   (só o acompanhamento por GPS mexe nele por conta própria, porque ali a viagem já começou). */
S.nowMode = true;
let clockZone = deviceZone();
function writeWhen(ms){
  const date = isoLocal(ms), time = hhmm(ms);
  S.when = {ms, date, time};
  els.date.value = date;
  els.time.value = time;
  els.time.setCustomValidity('');
  const options = localInstants(date, time), repeat = $('#repeat-hour');
  repeat.hidden = options.length < 2;
  if(!repeat.hidden){
    const select = $('#occurrence');
    select.replaceChildren(...options.map((t, i) => new Option((i ? 'Segunda' : 'Primeira') + ' vez · ' + utcLabel(t), String(t))));
    select.value = String(Math.floor(ms / MIN) * MIN);
  }
  $('#device-zone').textContent = 'Saída no fuso do aparelho · ' + deviceZone().replaceAll('_', ' ') + ' (' + utcLabel(ms) + ')';
}
function commitWhen(occurrence = false){
  const date = els.date.value, time = els.time.value, options = localInstants(date, time);
  if(!options.length){
    const reason = !date || !time ? 'Informe a data e a hora da saída.' :
      'Neste dia, o relógio pula esse horário no fuso do aparelho. Escolha outra hora de saída.';
    $('#repeat-hour').hidden = true;
    els.time.setCustomValidity(reason);
    showError(new AppError(reason));
    return false;
  }
  // Se a primeira ocorrência já passou, ofereça a segunda ao planejar.
  const chosen = occurrence ? Number($('#occurrence').value) : Math.floor(S.when.ms / MIN) * MIN;
  const first = options.find(t => t >= Date.now() - 90000) ?? options[0];
  writeWhen(options.includes(chosen) ? chosen : first);
  hideError();
  return true;
}
function markNow(){
  const btn = $('#now-btn');
  if(btn) btn.setAttribute('aria-pressed', String(!!(S.pendingWhen?.now ?? S.nowMode)));
  els.date.min = isoLocal(Date.now());
  els.date.max = isoLocal(nextDay(Date.now(), 14));
}
function syncNow(){ writeWhen(Date.now()); markNow(); }
function stageNow(){
  const old = S.when;
  writeWhen(Date.now()); S.pendingWhen={when:S.when,now:true}; S.when=old;
  markNow(); showPending();
}
/* A mudança de fuso mantém o instante escolhido e os dados da previsão. */
function checkDeviceClock(){
  if(document.hidden || !S.when) return;
  const zone = deviceZone();
  if(zone === clockZone){
    if(els.date.min !== isoLocal(Date.now())) markNow();
    return;
  }
  clockZone = zone;
  if(S.pendingWhen){
    const active=S.when;
    writeWhen(S.pendingWhen.when.ms);
    S.pendingWhen.when=S.when;
    S.when=active;
  } else writeWhen(readDepart());
  markNow();
  if(S.trip){
    for(const p of S.trip.pts) if(!p.past) p.local = Journey.local(S.samples[p.i], p.t);
    for(const e of S.trip.sun?.events || []) e.local = Journey.local(e, Math.round(e.t / MIN) * MIN);
    S.slots = exploreDay(startOfDay(S.departMs));
    if(!S.draft){ renderAll(); WNChart.sync(); }
  }
  if(S.draft) renderDraft();
  if(S.draft || S.trip) updatePill();
}
/* devolve true se precisou trazer o horário para agora */
function clampWhen(){
  if(S.demo || Live.on()) return false;
  if(readDepart() >= Date.now() - 90 * 1000) return false;
  S.nowMode = true; syncNow();
  return true;
}
function canEditDeparture(){
  if(!Live.on() || S.editing) return true;
  writeWhen(S.liveDepart ?? S.departMs);
  showError(new AppError('O GPS está atualizando os horários da viagem. Pare o acompanhamento para planejar outra saída.'));
  return false;
}
function setDeparture(ms){
  if(!canEditDeparture()) return;
  Stats.once('função: outro horário de saída');
  if(!S.demo && !Live.on()){
    S.nowMode = ms <= Date.now() + 60 * 1000;
    if(S.nowMode) ms = Date.now();
  }
  writeWhen(ms); markNow();
  applyWhen();
}

/* ---------- modo app: barra de viagem no alto e painel embaixo ---------- */
const SHEETS = ['mini', 'peek', 'half', 'full'];        /* mini: só o mapa, com uma linha de estado */
function syncChrome(){
  if(els.plan.classList.contains('is-min')) document.documentElement.style.setProperty('--pill-h', Math.round(els.plan.getBoundingClientRect().height) + 'px');
  MapCtl.refit(false);
}
function minPlan(on){
  // Se a pessoa abriu a edição durante o recálculo, mantenha as paradas
  // acessíveis quando a resposta chegar e os campos forem reativados.
  els.plan.classList.toggle('is-min', !!on && !S.openedDuringLoad);
  $('#plan-close').hidden = false;
  if(on) updatePill();
  requestAnimationFrame(syncChrome);
}
function updatePill(){
  if(S.editing){
    $('#pill-od').textContent = $('#plan-new-label').hidden ? 'Editando a viagem' : 'Nova consulta';
    $('#pill-when').textContent = 'Toque para continuar';
    return;
  }
  const D = S.draft, F = D ? D.from : S.from, T = D ? D.to : S.to;
  if(!F || !T){ $('#pill-od').innerHTML = '<span>Planejar a viagem</span>'; $('#pill-when').textContent = 'Toque para dizer a partida e a chegada'; return; }
  $('#pill-od').innerHTML = `<span>${esc(F.label)}</span>${icon('arrow')}<span>${esc(T.label)}</span>`;
  const dep = D ? readDepart() : (S.departMs || readDepart());
  const vv = S.demo ? [] : ((D ? D.vias : S.vias) || []), nv = vv.filter(v => !v.pass).length, np = vv.length - nv;
  const pre = [nv ? `${nv} ${nv === 1 ? 'parada' : 'paradas'}` : '', np ? `${np} ${np === 1 ? 'ponto de passagem' : 'pontos de passagem'}` : ''].filter(Boolean).join(' e ');
  $('#pill-when').textContent = `${pre ? pre + '; ' : ''}${pre ? dayLabel(dep) : cap(dayLabel(dep))} às ${hhmm(dep)}${S.nowMode && !S.demo && !Live.on() ? ' (agora)' : ''}, ${MODES[S.mode].label.toLowerCase()}${D ? '; falta confirmar o caminho' : ''}`;
}
function setSheet(s){
  S.sheet = s;
  els.layout.dataset.sheet = s;
  $$('#sheetbar button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.sheet === s)));
  els.layout.scrollTop = 0;
  requestAnimationFrame(() => { if(S.trip && s !== 'peek' && s !== 'mini'){ renderRuler(); renderModels(); renderDepart(); } MapCtl.refit(true); });
}
/* leva o cursor a um ponto do trajeto e, no celular, abre o gráfico junto do mapa */
/* computador: as abas do painel da direita */
// O diário precisa estar na aba de verificação no computador e no menu do celular.
function placeDiary(){
  const diary=$('#conf'), drawer=$('#drawer');
  const onTab=!isMobile() && drawer.hidden && els.layout.dataset.tab==='ajustes';
  const parent=onTab?els.layout:$('#drawer-slots');
  if(diary.parentElement!==parent) parent.insertBefore(diary,!onTab && $('#about').parentElement===parent ? $('#about') : null);
}
function setTab(t){
  els.layout.dataset.tab = t;
  placeDiary();
  $$('#dtabs button').forEach(b => b.setAttribute('aria-selected', String(b.dataset.tab === t)));
  if(S.trip && !isMobile()) requestAnimationFrame(() => { if(t === 'grafico'){ renderRuler(); renderModels(); renderDepart(); } });
}
function focusPoint(i){
  setScrub(i, {pan: true, force: true});
  if(isMobile()){ if(S.sheet !== 'half') setSheet('half'); }
  else if(els.layout.dataset.tab !== 'grafico') setTab('grafico');      /* a leitura do ponto fica na aba do gráfico */
}
function applyMode(){
  placeDiary();
  const mw = $('#mapwrap'), pin = $('#pin');
  if(isMobile()){ if(mw.parentElement !== document.body) document.body.insertBefore(mw, $('#app')); }
  else { if(mw.parentElement !== pin) pin.insertBefore(mw, pin.firstChild); }
  if(S.editing) minPlan(S.folded);
  else if(S.route || S.draft || S.folded) minPlan(true); else els.plan.classList.remove('is-min');
  requestAnimationFrame(() => { MapCtl.resized(); if(S.trip){ renderRuler(); renderDepart(); } });
}

/* ---------- viagens salvas (ficam só neste aparelho) ---------- */
const Store = (() => { try{ const k = '__tnc'; window.localStorage.setItem(k, '1'); window.localStorage.removeItem(k); return window.localStorage; }catch(_){ return null; } })();
const SAVED_KEY = 'tempo-no-caminho:viagens';
const slim = p => Object.assign({label: p.label, detail: p.detail || '', lat: +p.lat.toFixed(5), lon: +p.lon.toFixed(5)}, p.here ? {here: true} : {}, p.pass ? {pass: true} : {});
const tripKey = (a, b, v) => [a].concat(v || [], [b]).map(p => `${p.lat.toFixed(3)},${p.lon.toFixed(3)}`).join('>');
function savedTrips(){
  if(!Store) return [];
  try{ const a = JSON.parse(Store.getItem(SAVED_KEY) || '[]'); return Array.isArray(a) ? a.filter(t => t && t.from && t.to && isFinite(t.from.lat) && isFinite(t.to.lat)) : []; }
  catch(_){ return []; }
}
function writeSaved(a){ try{ Store.setItem(SAVED_KEY, JSON.stringify(a.slice(0, 8))); }catch(_){ /* sem espaço: segue sem salvar */ } }
function renderSaved(){
  const list = savedTrips();
  $('#saved').hidden = !Store || S.demo || !list.length;
  $('#saved-list').innerHTML = list.map((t, i) =>
    `<span class="saved-item"><button type="button" class="saved-go" data-i="${i}"><span>${esc(t.from.label)}</span>${icon('arrow')}<span>${esc(t.to.label)}${t.via && t.via.length ? ` (${t.via.length} ${t.via.length === 1 ? 'parada' : 'paradas'})` : ''}</span></button>` +
    `<button type="button" class="saved-del" data-i="${i}" aria-label="Remover a viagem de ${esc(t.from.label)} a ${esc(t.to.label)}">${icon('close')}</button></span>`).join('');
}
function updateSaveBtn(){
  const b = $('#save-trip');
  if(!Store || S.demo || !S.from || !S.to){ b.hidden = true; return; }
  const on = savedTrips().some(t => tripKey(t.from, t.to, t.via) === tripKey(S.from, S.to, S.vias));
  b.hidden = false;
  b.setAttribute('aria-pressed', String(on));
  b.querySelector('span').textContent = on ? 'Viagem salva' : 'Salvar esta viagem';
}
function toggleSave(){
  if(!Store || !S.from || !S.to) return;
  const list = savedTrips(), key = tripKey(S.from, S.to, S.vias), k = list.findIndex(t => tripKey(t.from, t.to, t.via) === key);
  if(k >= 0) list.splice(k, 1); else list.unshift({from: slim(S.from), to: slim(S.to), via: (S.vias || []).map(slim), mode: S.mode, slack: S.slack});
  writeSaved(list); updateSaveBtn(); renderSaved();
}
function setMode(mode, slack){
  if(Object.hasOwn(MODES,mode)){ S.mode = mode; const r = $(`input[name="mode"][value="${mode}"]`); if(r) r.checked = true; }
  const sv = String(slack);
  if(['0', '0.1', '0.2', '0.3'].includes(sv)){ S.slack = +sv; const r = $(`input[name="slack"][value="${sv}"]`); if(r) r.checked = true; }
}
function openSaved(i){
  const t = savedTrips()[i];
  if(!t || S.busy) return;
  S.pick.from = t.from; S.pick.to = t.to;
  els.from.value = t.from.label; els.to.value = t.to.label;
  Vias.set((t.via || []).filter(p => p && isFinite(p.lat) && isFinite(p.lon)));
  setMode(t.mode, t.slack);
  plan({auto: true});
}

/* ---------- "minha localização", pelo GPS do aparelho ---------- */
const HERE_LABEL = 'Minha localização';
const hereObj = () => ({here: true, label: HERE_LABEL, detail: '', kind: 'pelo GPS deste aparelho'});
let lastFix = null;
/* a posição atual; reaproveita uma leitura de até um minuto atrás */
function locateNow(maxAge = 60 * 1000){
  return new Promise((res, rej) => {
    if(!navigator.geolocation) return rej(new AppError('Este navegador não informa a localização. Digite o endereço.'));
    if(lastFix && lastFix.at <= Date.now() && Date.now() - lastFix.at < maxAge) return res(lastFix);
    navigator.geolocation.getCurrentPosition(
      p => {
        const {latitude:lat, longitude:lon, accuracy:acc} = p.coords, at = p.timestamp;
        const age = Date.now() - at;
        if(![lat,lon,acc,at].every(Number.isFinite) || Math.abs(lat) > 90 || Math.abs(lon) > 180 ||
          acc < 0 || acc > 100 || age < -5000 || age > Math.max(maxAge, 5000))
          return rej(new AppError('Localização antiga ou imprecisa. Tente de novo ou digite o endereço.'));
        lastFix = {lat, lon, acc, at}; res(lastFix);
      },
      e => rej(new AppError(e && e.code === 1
        ? (location.protocol === 'https:' ? 'O app não tem permissão para ver a localização. Libere a localização para este site nas configurações do navegador, ou digite o endereço.'
          : 'A localização não funciona com o app aberto como arquivo. Abra pelo endereço https do site ou pelo app instalado, ou digite o endereço.')
        : 'Não consegui obter a sua localização agora. Tente de novo ou digite o endereço.')),
      {enableHighAccuracy: true, timeout: 15000, maximumAge: maxAge});
  });
}
/* marca a partida ou a chegada como "minha localização" e já pede a posição, para a consulta sair mais rápida */
function setHere(which, quiet){
  S.pick[which] = hereObj();
  els[which].value = HERE_LABEL;
  showPending();
  locateNow().catch(e => { if(!quiet) showError(e); });
}

/* Quando a pessoa puxa um trecho da rota para outro caminho, o resto deve ficar como estava. Para isso o app guarda
   alguns pontos da rota atual (pins) e pede ao Google que passe por eles. Eles valem enquanto a partida, a chegada
   e a lista de paradas não mudam, e somem quando a pessoa escolhe outra rota. */
const Pins = {
  list: [], ref: null, key: '',
  clear(){ this.list = []; this.ref = null; },
  check(from, to){
    const k = `${from.lat.toFixed(4)},${from.lon.toFixed(4)}>${to.lat.toFixed(4)},${to.lon.toFixed(4)}`;
    if(k !== this.key){ this.clear(); this.key = k; }
  }
};

/* ---------- paradas no caminho ----------
   Cada parada é uma linha do formulário, com as mesmas sugestões de lugar. A partida, as paradas e a chegada formam
   uma lista só: arrastar uma parada muda a ordem, e o conteúdo dos campos acompanha. */
const Vias = (() => {
  const MAX = 8;
  let rows = [], seq = 0;
  const text = p => p.detail ? `${p.label}, ${p.detail}` : p.label;
  const changed = keepPins => { if(!keepPins) Pins.clear(); if((S.route || S.draft) && !S.demo && !S.busy && els.from.value.trim() && els.to.value.trim()) plan({keep: true}); };
  function relabel(){
    let n = 0;
    rows.forEach(r => { r.el.querySelector('label').textContent = r.pick && r.pick.pass ? 'Passar por' : `Parada ${++n}`; });
    $('#via-add').hidden = rows.length >= MAX || !!S.demo;
  }
  function wire(row){
    row.close=placeCombo(row.input,row.list,'via',{
      selected:()=>row.pick,
      reset(){
        const was=row.pick?.pass;
        row.pick=null;
        if(was) relabel();
      },
      select(p){row.pick=p;row.input.value=text(p);changed();},
      submit(){plan();}
    });
    row.el.querySelector('.via-del').addEventListener('click', () => { const had = !!(row.pick || row.input.value.trim()); remove(row); if(had) changed(); });
    /* arrastar pelo ícone de três traços */
    const h = row.el.querySelector('.grab');
    h.addEventListener('pointerdown', e => {
      if(S.busy || S.demo) return;
      e.preventDefault();
      try{ h.setPointerCapture(e.pointerId); }catch(_){ /* sem captura: segue pelos eventos do documento */ }
      const slots = [els.from.closest('.field')].concat(rows.map(r => r.el), [els.to.closest('.field')]);
      const mids = slots.map(x => { const b = x.getBoundingClientRect(); return b.top + b.height / 2; });
      const from = slots.indexOf(row.el), y0 = e.clientY;
      let to = from;
      row.el.classList.add('dragging');
      const mark = () => { slots.forEach(x => x.classList.remove('drop-before', 'drop-after')); if(to !== from) slots[to].classList.add(to < from ? 'drop-before' : 'drop-after'); };
      const move = ev => {
        const dy = ev.clientY - y0, y = mids[from] + dy;
        row.el.style.transform = `translateY(${dy}px)`;
        to = mids.filter((m, k) => k !== from && m < y).length;        /* quantos ficam acima: é a nova posição */
        mark();
      };
      const end = () => {
        h.removeEventListener('pointermove', move); h.removeEventListener('pointerup', end); h.removeEventListener('pointercancel', end);
        row.el.classList.remove('dragging'); row.el.style.transform = '';
        slots.forEach(x => x.classList.remove('drop-before', 'drop-after'));
        if(to !== from) reorder(from, to);
      };
      h.addEventListener('pointermove', move); h.addEventListener('pointerup', end); h.addEventListener('pointercancel', end);
    });
  }
  function reorder(a, b){
    const C = [{pick: S.pick.from, text: els.from.value}].concat(rows.map(r => ({pick: r.pick, text: r.input.value})), [{pick: S.pick.to, text: els.to.value}]);
    C.splice(b, 0, C.splice(a, 1)[0]);
    S.pick.from = C[0].pick; els.from.value = C[0].text;
    rows.forEach((r, k) => { r.pick = C[k + 1].pick; r.input.value = C[k + 1].text; });
    S.pick.to = C[C.length - 1].pick; els.to.value = C[C.length - 1].text;
    changed();
  }
  function add(place, focus, at){
    if(rows.length >= MAX) return null;
    const id = 'via' + (++seq), el = document.createElement('div');
    el.className = 'field via-row';
    el.innerHTML = `<label for="${id}"></label><div class="inwrap">` +
      `<button type="button" class="inbtn grab" aria-label="Arrastar para mudar a ordem" title="Arrastar para mudar a ordem">${icon('grab')}</button>` +
      `<input id="${id}" class="input" type="text" autocomplete="off" autocapitalize="words" spellcheck="false" placeholder="Cidade, endereço ou lugar" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="${id}-list">` +
      `<button type="button" class="inbtn via-del" aria-label="Remover esta parada" title="Remover esta parada">${icon('close')}</button></div>` +
      `<ul id="${id}-list" class="options" role="listbox" aria-label="Sugestões para a parada" hidden></ul>`;
    const pos = at == null ? rows.length : clamp(at, 0, rows.length);
    $('#vias').insertBefore(el, pos < rows.length ? rows[pos].el : null);
    const row = {el, input: el.querySelector('input'), list: el.querySelector('ul'), pick: place || null};
    if(place) row.input.value = text(place);
    rows.splice(pos, 0, row); wire(row); relabel();
    if(focus) row.input.focus();
    return row;
  }
  function remove(row){ row.close(); rows = rows.filter(r => r !== row); row.el.remove(); relabel(); }
  function set(places){ rows.forEach(r => {r.close();r.el.remove();}); rows = []; (places || []).slice(0, MAX).forEach(p => add(p)); relabel(); }
  /* devolve as paradas preenchidas, na ordem, já com coordenadas; campos vazios são ignorados */
  async function resolve(){
    const out = [];
    for(const r of rows){
      const q = r.input.value.trim();
      if(r.pick && r.pick.here){ const f = await locateNow(); r.pick = Object.assign(hereObj(), {lat: f.lat, lon: f.lon, at: f.at}); out.push(r.pick); continue; }
      if(r.pick){ out.push(r.pick); continue; }
      if(!q) continue;
      const point=typedPoint(q,true);
      const place=point ? {label:'Ponto de parada',detail:'',...point} : await Places.resolve(q,'via');
      if(r.input.value.trim()!==q || r.pick) throw new AppError('A parada mudou durante a busca. Confira e trace a rota novamente.');
      if(!place) throw new AppError('Não encontrei essa parada. Confira o número e inclua a cidade ou o bairro.');
      r.pick=place; r.input.value=text(place); out.push(place);
    }
    return out;
  }
  function reverse(){ const C = rows.map(r => ({pick: r.pick, text: r.input.value})).reverse(); rows.forEach((r, k) => { r.pick = C[k].pick; r.input.value = C[k].text; }); }
  function lock(on){ rows.forEach(r => { r.input.disabled = on; }); relabel(); }
  /* dá nome a um ponto marcado no mapa, quando o serviço de lugares responde */
  function rename(place, label){ const r = rows.find(x => x.pick === place); if(r){ place.label = label; r.input.value = label; } }
  /* os lugares já escolhidos, na ordem; e a retirada de um ponto pelo próprio lugar (o ponto branco no mapa) */
  const places = () => rows.filter(r => r.pick && isFinite(r.pick.lat)).map(r => r.pick);
  function drop(place){ const r = rows.find(x => x.pick === place); if(r){ remove(r); changed(); } }
  const matches = vias => {
    const filled=rows.filter(r=>r.input.value.trim());
    return filled.length===vias.length && filled.every((r,i)=>r.pick===vias[i]);
  };
  return {add, set, resolve, reverse, lock, relabel, rename, places, drop, matches, MAX};
})();

/* Uma lista por campo. Resultados locais já aparecem enquanto o serviço
   responde. Uma opção apontada pelo teclado ou pelo toque mantém a posição. */
function placeCombo(input,list,role,{reset,select,selected,extras=()=>[],submit,chosen}){
  let items=[], active=-1, timer, blurTimer, ctl, seq=0, touching=false;
  const notice=document.createElement('div');
  notice.hidden=true;
  notice.className='options place-help';
  notice.setAttribute('role','status');
  list.after(notice);
  function hint(message){
    if(items.length) return;
    notice.textContent=message;
    notice.hidden=false;
  }
  const cancel=()=>{clearTimeout(timer);ctl?.abort();++seq;};
  function close(){
    cancel();
    items=[];active=-1;touching=false;
    notice.hidden=true;list.hidden=true;list.replaceChildren();
    input.setAttribute('aria-expanded','false');
    input.removeAttribute('aria-activedescendant');
  }
  function highlight(){
    for(const li of list.children) li.setAttribute('aria-selected',String(+li.dataset.i===active));
    if(active<0){input.removeAttribute('aria-activedescendant');return;}
    const option=list.children[active];
    input.setAttribute('aria-activedescendant',option.id);
    if(option.offsetTop<list.scrollTop) list.scrollTop=option.offsetTop;
    else if(option.offsetTop+option.offsetHeight>list.scrollTop+list.clientHeight)
      list.scrollTop=option.offsetTop+option.offsetHeight-list.clientHeight;
  }
  function render(next){
    items=next;
    active=-1;
    list.innerHTML=items.map(({place:p,badge},i)=>{
      const same=items.some((x,j)=>i!==j && x.place.label===p.label && x.place.detail===p.detail);
      const extra=same && Number.isFinite(p.lat) ? p.lat.toFixed(4)+', '+p.lon.toFixed(4) : '';
      const sub=[p.kind && cap(p.kind),p.detail,extra].filter(Boolean).join(' · ');
      return '<li role="option" id="'+input.id+'-opt-'+i+'" data-i="'+i+'"'+(p.here ? ' class="o-here"' : '')+'>'+
        '<span class="o-title"><span class="o-main">'+esc(p.label)+'</span>'+
        (badge ? '<span class="o-badge">'+esc(badge)+'</span>' : '')+'</span>'+
        (sub ? '<span class="o-sub">'+esc(sub)+'</span>' : '')+'</li>';
    }).join('');
    list.scrollTop=0; list.hidden=!items.length;
    input.setAttribute('aria-expanded',String(!!items.length));
    highlight();
  }
  function suggest(){
    close();
    if(S.demo || S.busy) return;
    const q=input.value.trim();
    if(!q || (role!=='via' && q===HERE_LABEL)){
      render(extras().map(place=>({place})).concat(Places.rank('',role)));
      return;
    }
    if(typedPoint(q) || coordinateText(q)) return;
    if(q.length>=2) render(Places.rank(q,role));
    if(q.length<3) return;
    const me=seq;
    timer=setTimeout(async()=>{
      ctl=new AbortController();
      try{
        const results=await Places.search(q,role,ctl.signal);
        if(me!==seq || document.activeElement!==input || input.value.trim()!==q ||
            active>=0 || touching || S.busy) return;
        render(results);
        if(!results.length) hint('Nenhum lugar encontrado. Confira o número ou inclua o bairro e a cidade.');
      }catch(_){
        if(me===seq && document.activeElement===input && input.value.trim()===q)
          hint('Busca online indisponível. Tente de novo ou escolha um ponto no mapa.');
      }
    },320);
  }
  function pick(option,enter){
    if(!option || S.busy) return;
    const p=option.place;
    close();
    if(!p.here && !p.mapPick) Places.stage(p);
    select(p);
    if(enter && chosen && !p.mapPick) chosen();
  }
  input.addEventListener('focus',()=>{
    clearTimeout(blurTimer);
    if(!input.value.trim() || input.value.trim()===HERE_LABEL || !selected()) suggest();
  });
  input.addEventListener('input',()=>{reset();suggest();});
  input.addEventListener('keydown',e=>{
    if(e.isComposing) return;
    if(e.key==='ArrowDown' || e.key==='ArrowUp'){
      if(list.hidden) suggest();
      if(!items.length) return;
      e.preventDefault();
      const down=e.key==='ArrowDown';
      active=active<0 ? (down ? 0 : items.length-1) : (active+(down?1:-1)+items.length)%items.length;
      highlight();
    }else if(e.key==='Enter'){
      e.preventDefault();
      if(!list.hidden && items.length && (active>=0 || (input.value.trim() && !items[0].approx))) pick(items[Math.max(0,active)],true);
      else {close();submit();}
    }else if(e.key==='Escape'){e.preventDefault();close();}
  });
  list.addEventListener('pointerdown',()=>{touching=true;});
  list.addEventListener('mousedown',e=>e.preventDefault());
  list.addEventListener('click',e=>{
    const li=e.target.closest('li');if(li) pick(items[+li.dataset.i]);
  });
  input.addEventListener('blur',()=>{cancel();blurTimer=setTimeout(close,160);});
  return close;
}
const placeText=p=>p.detail ? p.label+', '+p.detail : p.label;
const coordinateText=q=>/^[\d\s.,;−+-]+$/.test(q) && /[.,;]/.test(q);
function typedPoint(q,strict=false){
  // Duas vírgulas decimais, ou a vírgula separando o par dos links de mapas.
  const m=q.replaceAll('−','-').trim().match(/^([+-]?\d{1,2}(?:[.,]\d+)?)(?:\s*[;,]\s*|\s+)([+-]?\d{1,3}(?:[.,]\d+)?)$/);
  if(m){
    const lat=+m[1].replace(',','.'),lon=+m[2].replace(',','.');
    if(Math.abs(lat)<=90 && Math.abs(lon)<=180) return {lat,lon};
  }
  if(strict && (m || coordinateText(q))) throw new AppError('Confira a latitude e a longitude. Exemplo: −22,95; −43,19.');
}
function combo(which){
  const input=els[which];
  placeCombo(input,$('#'+which+'-list'),which,{
    selected:()=>S.pick[which],
    reset(){S.pick[which]=null;showPending();},
    extras(){
      const other=S.pick[which==='from' ? 'to' : 'from'], out=[];
      if(!other?.here && 'geolocation' in navigator) out.push(hereObj());
      if(MapCtl.canPick()) out.push({mapPick:true,label:'Escolher no mapa',kind:'toque no ponto desejado'});
      return out;
    },
    select(p){
      if(p.mapPick){input.blur();startPick(which);return;}
      if(p.here) setHere(which);
      else{S.pick[which]=p;input.value=placeText(p);showPending();}
      if(which==='from' && !els.to.value.trim()) els.to.focus();
    },
    chosen(){if(which==='to') plan();},
    submit(){if(which==='from') els.to.focus();else plan();}
  });
}

async function resolvePlace(which){
  const typed = els[which].value.trim();
  if(!S.pick[which] && /^(minha localiza[çc][ãa]o|aqui|onde estou)$/i.test(typed)) S.pick[which] = hereObj();
  if(S.pick[which] && S.pick[which].here){
    const other = S.pick[which === 'from' ? 'to' : 'from'];
    if(which === 'to' && other && other.here) throw new AppError('A partida e a chegada não podem ser, as duas, a sua localização.');
    const fix = await locateNow();
    els[which].value = HERE_LABEL;
    return (S.pick[which] = Object.assign(hereObj(), {lat: fix.lat, lon: fix.lon, at: fix.at}));
  }
  if(S.pick[which]) return S.pick[which];
  const input = els[which], q = input.value.trim();
  if(!q) throw new AppError(which === 'from' ? 'Diga de onde você sai.' : 'Diga para onde você vai.');
  const point=typedPoint(q,true);
  if(point) return (S.pick[which]={label:which==='from' ? 'Ponto de partida' : 'Ponto de chegada', detail:'',...point});
  const place=await Places.resolve(q,which);
  if(input.value.trim()!==q || S.pick[which]) throw new AppError('O local mudou durante a busca. Confira e trace a rota novamente.');
  if(!place) throw new AppError('Não encontrei esse lugar. Confira o número e inclua a cidade ou o bairro.');
  input.value=placeText(place);
  return (S.pick[which]=place);
}

function dataAge(){
  const now = Date.now();
  // O planejamento pode ficar aberto durante horas. Ao voltar à tela,
  // retirar só as fontes vencidas, sem iniciar nova consulta meteorológica.
  if(S.trip && !S.demo && !S.draft && !S.editing && !S.busy && !document.hidden &&
     !Live.on() && Live.expireModels(now)) return; // recompute já atualizou este aviso
  const box = $('#data-age');
  const wx = S.gOnly ? S.wx?.fog : S.wx, stamp = wx?.fetchedAt;
  if(!S.demo && S.trip && !Live.on() && !stamp && S.wx?.modelsExpired){
    box.hidden = false;
    box.textContent = S.gOnly ? 'Venceram os dados de riscos complementares. Consulte a rota novamente.' :
      'A previsão dos modelos abertos venceu. Consulte a rota novamente.';
    return;
  }
  const age = now - stamp;
  box.hidden = S.demo || !S.trip || !stamp || (!wx.cached && age < 3 * HOUR && age >= 0);
  if(!box.hidden){
    const kind = S.gOnly ? 'Riscos complementares' : 'Modelos';
    box.textContent = kind + (wx.cached ? ' em cache' : ' com atualização pendente') +
      ' · última consulta ' + new Date(stamp).toLocaleString('pt-BR') + '. A situação pode ter mudado.';
  }
}
setInterval(dataAge, MIN);
document.addEventListener('visibilitychange', dataAge);
function recompute(opts = {}){
  if(S.draft && S.trip) return;
  Calib.touch();
  S.departMs = readDepart();
  if(Number.isFinite(S.liveDepart) && !S.pendingWhen) writeWhen(S.departMs);
  S.trip = computeTrip(S.departMs);
  S.trip.settings = {mode:S.mode, slack:S.slack, now:S.nowMode};
  Journey.plan(S.trip);
  S.slots = exploreDay(startOfDay(S.departMs));
  if(opts.focusWorst){
    const eps = S.trip.episodes.slice().sort((a, b) => b.k - a.k || b.cat - a.cat || (b.b - b.a) - (a.b - a.a));
    S.scrub = eps.length ? eps[0].peak : 0;
  }
  S.scrub = clamp(S.scrub, S.trip.first || 0, S.samples.length - 1);
  WNChart.sync();
  renderAll();
  dataAge();
  Radar.sync();
}

function refineUrban(){
  const known = S.places.filter(Boolean), cities = new Set(known.map(p => p.city).filter(Boolean));
  S.urban = cities.size <= 1 && (S.route.dist < 60000 || known.length >= 4);
}
async function namePlaces(routeId){
  const n = S.samples.length, order = [], step = Math.max(1, Math.round((n - 1) / 8));
  for(let i = step; i < n - 1; i += step) order.push(i);
  /* com trechos mais curtos, basta nomear um a cada dois ou três: poupa o serviço gratuito de lugares */
  const stride = Math.max(1, Math.ceil(n / 20));
  for(let i = 1; i < n - 1; i++) if(i % stride === 0 && !order.includes(i)) order.push(i);
  let timer = null;
  const flush = () => { timer = null; if(routeId === S.routeId && S.trip){ refineUrban(); renderTexts(); MapCtl.paint(); } };
  for(const i of order){
    if(routeId !== S.routeId) return;
    try{
      const s = S.samples[i], p = await reversePlace(s.lat, s.lon);
      if(routeId !== S.routeId) return;
      S.places[i] = p;
      if(p && !timer) timer = setTimeout(flush, 450);
    }catch(e){
      if(e && (e.status === 429 || e.status === 403)) break;
    }
    await sleep(140);
  }
}

/* depois de uma consulta: no celular, recolhe o formulário e mostra o resumo sobre o mapa */
function showResult(){
  if(isMobile()){ setSheet('peek'); minPlan(true); }
  else { minPlan(true); setTab('resumo'); window.scrollTo({top: 0, behavior: reduceMotion() ? 'auto' : 'smooth'}); }
}

/* O trajeto fica no endereço da página (depois do #). Salvar nos favoritos guarda a viagem. */
function writeHash(){
  try{
    // Uma consulta iniciada antes de abrir o Ponto pode terminar enquanto ele está na tela.
    if(location.hash === '#ponto'){
      window.addEventListener('tnc-route', writeHash, {once:true});
      return;
    }
    const enc = p => p.here ? 'aqui' : `${p.lat.toFixed(5)},${p.lon.toFixed(5)},${p.pass ? '~' : ''}${p.label}`;
    const q = new URLSearchParams({de: enc(S.from), para: enc(S.to), modo: S.mode, folga: String(S.slack)});
    (S.vias || []).forEach(p => q.append('via', enc(p)));
    history.replaceState(null, '', '#' + q.toString());
  }catch(_){ /* sem acesso ao histórico: segue sem favorito */ }
}
function readHash(){
  try{
    const h = (location.hash || '').replace(/^#/, '');
    if(!h) return false;
    const q = new URLSearchParams(h);
    const dec = v => {
      if(v === 'aqui') return hereObj();
      const m = (v || '').match(/^(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?),(.*)$/);
      if(!m || Math.abs(+m[1]) > 90 || Math.abs(+m[2]) > 180) return null;
      const pass = m[3].charAt(0) === '~', lab = (pass ? m[3].slice(1) : m[3]).slice(0, 80) || 'Ponto no mapa';
      return Object.assign({lat: +m[1], lon: +m[2], label: lab, detail: ''}, pass ? {pass: true} : {});
    };
    const a = dec(q.get('de')), b = dec(q.get('para'));
    if(!a || !b) return false;
    S.pick.from = a; S.pick.to = b;
    els.from.value = a.label; els.to.value = b.label;
    Vias.set(q.getAll('via').map(dec).filter(p => p && !p.here));
    setMode(q.get('modo'), q.get('folga'));
    return true;
  }catch(_){ return false; }
}

/* se a pessoa mexeu no formulário enquanto os dados chegavam, alinha o resultado com o que está na tela */
function settle(ok){
  if(!ok || !S.route || S.demo || S.busy || S.draft) return;
  if(S.routeMode !== MODES[S.mode].profile) plan();
  else if(!wxOk()) applyWhen();
  else if(readDepart() !== S.departMs) recompute();
}

async function plan(opts = {}){
  if(S.busy) return;
  if(Live.on() && !opts.live) Live.stop();
  hideError();
  const staged = S.pendingWhen;
  if(!opts.live){
    if(staged && staged.when.date === els.date.value && staged.when.time === els.time.value && els.time.validity.valid){
      S.when=staged.when; S.nowMode=staged.now;
    } else if(!els.time.validity.valid || S.when.date !== els.date.value || S.when.time !== els.time.value){
      if(!commitWhen()) return;
      S.nowMode = false;
    }
    S.pendingWhen=null;
    if(locationsEdited() || S.editing) setMode($('input[name="mode"]:checked').value,$('input[name="slack"]:checked').value);
  }
  if(S.demo){ applyWhen(); showResult(); return; }
  if(!opts.live){ if(S.nowMode) syncNow(); else clampWhen(); }       /* "agora" é o momento da consulta, não o de quando a página abriu */
  let ok = false;
  setBusy(true, 'Procurando os lugares…');
  try{
    // O desvio já tem posição recente e destino confirmado. Não pedir outro
    // GPS nem resolver novamente o texto do formulário em movimento.
    const from = opts.live ? opts.from : await resolvePlace('from');
    const to = opts.live ? S.to : await resolvePlace('to');
    const vias = opts.live ? opts.vias : await Vias.resolve();
    if(!vias.length && hav([from.lon, from.lat], [to.lon, to.lat]) < (opts.live ? 15 : 200)) throw new AppError('A partida e a chegada são praticamente o mesmo lugar.');
    setBusy(true, 'Traçando a rota…');
    const profile = MODES[S.mode].profile;
    if(opts.valid && !opts.valid()) return false;
    if(!opts.live) Pins.check(from, to);
    const pins = opts.live ? opts.pins : Pins.list.slice();
    const inter = interOrder(vias, pins, opts.live ? S.route : Pins.ref);
    const dep = opts.live ? opts.departure : readDepart();
    let list = null, gErr = '';
    if(Traf.mode()){
      try{ list = await Traf.routes(from, to, profile, dep, {inter, alts: !opts.live, live: opts.live, signal: opts.signal}); }
      catch(e){ gErr = (e && e.message) || 'sem resposta'; Stats.once('falha: rota do Google'); }
    }
    if(opts.valid && !opts.valid()) return false;
    if(!list){ list = await fetchRoute(from, to, profile, inter, !opts.live, opts); if(gErr) list[0].gErr = gErr; }
    if(opts.live && !opts.valid(list[0])) return false;
    list.forEach(r => { if(!r.desc) r.desc = routeDesc(r); });
    if(list.some(r => r.google) && !Goog.allowed()) throw new AppError('O mapa mudou. Refaça a consulta.');
    const alts = list.map(r => ({route: r, id: 0, bundle: null, stat: null}));
    const i0 = opts.preferDist ? list.reduce((b, r, k) => Math.abs(r.dist - opts.preferDist) < Math.abs(list[b].dist - opts.preferDist) ? k : b, 0) : 0;
    /* viagem salva, link, rota refeita no acompanhamento ou pelo horário: o caminho já está decidido, e a previsão vem direto.
       Nos outros casos o app mostra o caminho e espera a confirmação antes de gastar uma consulta de previsão. */
    if(opts.auto || opts.live || opts.preferDist != null){
      if(opts.valid && !opts.valid()) return false;
      if(await adopt(alts, i0, {valid: opts.valid, dep, from, to, vias, pins, profile, keep: opts.keep, live: opts.live, why: opts.live ? 'refeita no acompanhamento' : opts.auto ? 'aberta por link ou viagem salva' : 'refeita para outro horário'}) === false) return false;
      writeHash();
    } else showDraft({from, to, vias, pins, profile, alts, i: i0}, opts.keep);
    ok = true;
  }catch(e){
    if(!opts.live && (S.draft || S.trip)){
      const previous = S.draft || S.trip, cfg = previous.settings;
      if(cfg){
        // A busca falhou. Preserva o caminho confirmado, inclusive o meio de transporte.
        const attemptedNow=S.nowMode;
        setMode(cfg.mode,cfg.slack);
        S.nowMode=cfg.now;
        if(locationsEdited()){
          S.pendingWhen={when:S.when,now:attemptedNow};
          S.when={ms:previous.dep,date:isoLocal(previous.dep),time:hhmm(previous.dep)};
        } else writeWhen(previous.dep);
        markNow(); showPending(); updatePill();
      }
    }
    if(!opts.live && (!opts.valid || opts.valid())) showError(e);
  }
  finally{ setBusy(false); if(!opts.live) settle(ok); }
  return ok;
}

/* um número novo para cada rota mostrada: as respostas que chegam atrasadas, de outra rota, são descartadas por ele */
function newRouteId(){ S.routeSeq = Math.max(S.routeSeq || 0, S.routeId || 0) + 1; return (S.routeId = S.routeSeq); }

/* carrega a previsão para uma das rotas possíveis e passa a mostrá-la. Só troca o que está na tela se tudo der certo. */
async function adopt(alts, i, ctx){
  const alt = alts[i], route = alt.route;
  const samples = sampleRoute(route);
  if(route.google) route.scat = Traf.sampleCats(route, samples);
  const dep = ctx.live ? ctx.dep : readDepart(), kk = 1 + S.slack;
  /* com o Google como fonte, a previsão vem toda dele; os modelos só são consultados se ele não cobrir a viagem
     (sem chave, além de 7 dias ou fora do ar) */
  let G = null, gErr = '', gOnly = false, wx;
  if(ctx.live){
    // A nova geometria já pode ser apresentada. Nenhuma amostra prévia
    // pertence a este novo trajeto, nem mesmo quando o índice coincide.
    wx = emptyWx();
  } else if(primGoogle()){
    setBusy(true, 'Buscando a previsão do Google…');
    try{ G = await Goog.build({samples, dep, arr: dep + route.dur * 1000 * kk, rid: 0}); }
    catch(e){ gErr = (e && e.message) || 'sem resposta'; Stats.once('falha: previsão do Google'); }
    gOnly = Goog.covers(G, samples, dep, kk);
  }
  if(gOnly) wx = emptyWx();
  else if(!ctx.live){
    setBusy(true, 'Buscando os modelos disponíveis…');
    try{ wx = await loadWeather(samples, dep, route.dur); }
    catch(e){
      if(!G?.pop || !Goog.allowed() || !Goog.fresh(G)) throw e;
      wx = emptyWx(); gOnly = true;
    }
  }
  if(ctx.valid && !ctx.valid()) return false;
  if(route.google && !Goog.allowed()) throw new AppError('O mapa mudou. Refaça a consulta.');
  if(G?.pop && (!Goog.allowed() || !Goog.fresh(G))){
    G = null;
    if(gOnly) throw new AppError('A fonte mudou durante o cálculo. Consulte a rota de novo.');
  }
  S.liveWeatherPending=!!ctx.live;
  if(ctx.live){
    S.liveDepart=dep;
    if(!S.editing){
      S.pick.from=ctx.from; els.from.value=HERE_LABEL;
      Vias.set(ctx.vias);
    }
    Pins.clear(); Pins.check(ctx.from,ctx.to);
  }
  S.goog = null; S.fogAt = null; S.liveFrom = 0;
  Object.assign(S, {from: ctx.from, to: ctx.to, vias: ctx.vias || [], routeMode: ctx.profile, alts, alt: i, gOnly,
    route, samples, wx, wxAt: ctx.live || gOnly ? null : wx.fetchedAt || Date.now(), wxDay: startOfDay(dep), places: [], urban: route.dist < 40000});
  S.extra = {relief: null, road: false};
  /* onde fica cada parada ao longo do caminho; e, numa rota que não é a recomendada, dois pontos de passagem
     que mantêm o Google nela quando o trânsito é refeito */
  S.viaDist = S.vias.map(v => snapDist(route, v));
  S.pins = (ctx.pins || []).map(p => Object.assign({}, p, {d: snapDist(route, p)}));
  route.anchors = i > 0 && !S.vias.length && !S.pins.length && route.google ? [1 / 3, 2 / 3].map(f => { const p = pointAtDist(route, route.dist * f); return {lat: p.lat, lon: p.lon, d: route.dist * f}; }) : [];
  if(ctx.live){
    Pins.list=S.pins.slice(); Pins.ref=route;
  }
  const id = alt.id = newRouteId();
  if(G){ G.routeId = id; S.goog = G; } else if(gErr) S.goog = {routeId: id, error: gErr};
  /* a viagem que estava na tela foi calculada para os trechos do caminho antigo: ela sai de cena antes de o mapa ser
     redesenhado (senão os avisos antigos apontariam para trechos que o caminho novo não tem), e a nova é calculada logo abaixo */
  S.trip = null; S.scrub = 0;
  if(!ctx.live && !S.openedDuringLoad) setEditing(false);
  endDraft(); showPending();
  if(ctx.live) Live.rebase();
  recompute({focusWorst: !ctx.live});
  MapCtl.setTrip(!(ctx.keep || ctx.hold));
  if(!S.editing){
    if(!ctx.keep) showResult(); else minPlan(true);      /* consulta refeita a partir dos ajustes: a tela fica onde está */
  }
  namePlaces(id);
  loadExtras(id);
  if(gOnly) fogRefresh();
  if(!ctx.live) Conf.record(S.trip);
  // Não repetir a consulta recém-concluída por lacunas nas páginas do Google.
  if(!ctx.live && !primGoogle()) googRefresh();
  Stats.search({mode: S.mode, dist: route.dist, dep, gOnly, gSide: !gOnly && !!G, routeGoogle: !!route.google, stops: S.vias.length + S.pins.length, why: ctx.why,
    from: S.from, to: S.to, desc: route.desc || ''});
}

/* ---------- caminho traçado, à espera da confirmação ---------- */
function endDraft(){
  S.draft = null;
  els.layout.classList.remove('drafting'); document.body.classList.remove('drafting');
  $('#draft').hidden = true;
  MapCtl.setDraft(null);
}
/* as paradas e os pontos de passagem, em palavras */
function viaText(vias){
  const stops = (vias || []).filter(v => !v.pass), pass = (vias || []).filter(v => v.pass);
  return (stops.length ? ` ${stops.length === 1 ? 'Parada' : 'Paradas'}: ${stops.map(v => v.label).join(', ')}.` : '') +
    (pass.length ? ` Passando ${pass.map(v => v.label.replace(/^Perto de /, 'perto de ')).join(' e ')}.` : '');
}
function renderDraft(){
  const d = S.draft, box = $('#draft');
  if(!d){ box.hidden = true; return; }
  const k = 1 + S.slack, best = Math.min(...d.alts.map(a => a.route.dur)), R = d.alts[d.i].route, dep = readDepart();
  box.hidden = false;
  $('#draft-alts').hidden = d.alts.length < 2; $('#draft-key').hidden = d.alts.length < 2;
  $('#draft-alts').innerHTML = d.alts.map((a, i) => `<button type="button" class="alt" data-i="${i}" aria-pressed="${i === d.i}"><b>${durText(a.route.dur * k)}</b>` +
    `<span>${esc(kmText(a.route.dist))}${a.route.desc ? ', ' + esc(a.route.desc) : ''}</span><span>${a.route.dur === best ? 'a mais rápida' : `${minText((a.route.dur - best) * k / 60)} a mais`}</span></button>`).join('');
  $('#draft-facts').textContent = `${kmText(R.dist)} em ${durText(R.dur * k)}${R.google && R.drive ? ', com o trânsito previsto pelo Google' : R.google ? '' : ', sem contar trânsito'}. ` +
    `Saída ${dayLabel(dep)} às ${hhmm(dep)}, chegada às ${hhmm(dep + R.dur * k * 1000)}.` +
    viaText(d.vias) +

    (R.gErr ? ` O Google não calculou a rota (${R.gErr}); este caminho é o do OpenStreetMap.` : '');
  $('#draft-cancel').hidden = !S.trip;
}
function showDraft(d, keep){
  if(!S.openedDuringLoad) setEditing(false);
  d.dep=readDepart(); d.settings={mode:S.mode,slack:S.slack,now:S.nowMode};
  d.edit = !!keep;                 /* caminho vindo de um ajuste (e não de uma consulta nova): o mapa fica onde está, também ao confirmar */
  S.draft = d; WNChart.sync(); showPending();
  els.layout.classList.add('drafting'); document.body.classList.add('drafting');
  if(isMobile()) setSheet('peek'); else setTab('resumo');
  renderDraft();
  MapCtl.setDraft(d, !keep);
  minPlan(true);
}
function selectDraft(i){
  const d = S.draft;
  if(!d || !d.alts[i] || i === d.i || S.busy) return;
  Pins.clear();
  d.i = i; renderDraft(); MapCtl.setDraft(d);
}
/* confirma o caminho: agora sim busca a previsão */
async function confirmDraft(){
  const d = S.draft;
  if(!d || S.busy) return;
  if(locationsEdited() || S.pendingWhen || d.profile!==MODES[S.mode].profile){ await plan(); return; }
  if(!els.time.validity.valid){ els.time.reportValidity(); return; }
  if(S.nowMode) syncNow(); else clampWhen();
  const route=d.alts[d.i].route;
  if(route.google && route.drive && Math.abs(readDepart()-route.dep)>20*MIN){
    await plan(); els.status.textContent='Confira o novo caminho e o trânsito antes de confirmar.'; return;
  }
  hideError();
  let ok = false;
  setBusy(true, 'Buscando a previsão…');
  try{ await adopt(d.alts, d.i, {from: d.from, to: d.to, vias: d.vias, pins: d.pins, profile: d.profile, hold: d.edit}); Places.confirm(d); writeHash(); ok = true; }
  catch(e){ showError(e); }
  finally{ setBusy(false); settle(ok); }
}
/* desiste do caminho novo e volta ao resultado que estava na tela */
function locationsEdited(){
  const p=S.draft || (S.trip && S);
  return !!p && !S.demo && (S.pick.from!==p.from || S.pick.to!==p.to || !Vias.matches(p.vias||[]));
}
// A edição da viagem confirmada não muda os parâmetros da previsão atual.
function stageChanges(){ return locationsEdited() || (S.editing && !S.draft); }
function showPending(){
  const settingsChanged = S.editing && ($('input[name="mode"]:checked')?.value !== S.mode ||
    +$('input[name="slack"]:checked')?.value !== S.slack);
  $('#unsaved-route').hidden=!(locationsEdited() || S.pendingWhen || settingsChanged);
}
function resetFields(p){
  S.pendingWhen=null;
  for(const key of ['from','to']){
    const place=S.pick[key]=p[key];
    els[key].value=place.detail?place.label+', '+place.detail:place.label;
  }
  Vias.set(p.vias||[]);
  const cfg=p.settings || p.trip?.settings;
  if(cfg && !Live.on()){
    setMode(cfg.mode,cfg.slack);
    S.nowMode=cfg.now; writeWhen(p.dep ?? p.trip.dep); markNow();
  } else if(Live.on()){
    setMode(S.mode,S.slack);
    writeWhen(readDepart()); markNow();
  }
  hideError(); showPending();
}
function setEditing(on){
  if(!!S.editing === on) return;
  S.editing = on;
  if(on) WNChart.sync();
  document.body.classList.toggle('editing-route', on);
  $('#plan-edit').hidden = !on;
  $('#plan-new-label').hidden = true;
  $('#plan-new').hidden = false;
  MapCtl.hideMenu();
  if(on) MapCtl.paint();
}
function openEditor(){
  S.openedDuringLoad=!!S.busy; S.folded=false;
  if(!S.demo && (S.trip || S.draft)) setEditing(true);
  minPlan(false);
  els.plan.scrollTop=0;
}
// Escolher um lugar no Ponto apenas prepara a edição. A consulta continua explícita.
function editPoint(which, place){
  if(S.demo || S.busy || !['from', 'to'].includes(which)) return false;
  if(document.body.classList.contains('picking')) endPick();
  openEditor();
  hideError();
  S.pick[which] = place;
  els[which].value = placeText(place);
  showPending();
  return true;
}
function newQuery(){
  if(S.busy || !S.editing) return;
  hideError();
  for(const key of ['from','to']){
    S.pick[key] = null;
    els[key].value = '';
  }
  Vias.set([]);
  Pins.clear();
  stageNow();
  $('#plan-new').hidden = true;
  $('#plan-new-label').hidden = false;
  els.from.focus();
}
function closeEditor(){
  if(S.busy) return;
  if(S.editing){
    const p = S.draft || S;
    setEditing(false);
    resetFields(p);
    Pins.check(p.from,p.to);
    Pins.list = (p.pins || []).slice();
    Pins.ref = S.draft ? p.alts[p.i].route : p.route;
    WNChart.sync();
    // O gráfico pode ter sido redimensionado ou a comparação encerrada durante a edição.
    if(S.trip && !S.draft) renderAll(); else MapCtl.paint();
  } else if((S.draft || S.trip) && !S.demo && (locationsEdited() || S.pendingWhen || !els.time.validity.valid || !els.date.validity.valid)) resetFields(S.draft || S);
  S.folded=true; minPlan(true);
}
function cancelDraft(){
  if(!S.draft || S.busy) return;
  endDraft();
  if(S.from && S.to){
    resetFields(S);
    recompute(); updatePill(); MapCtl.setTrip();
    if(S.gOnly) fogRefresh();
  }
}

/* troca para outra das rotas possíveis. A previsão de cada uma é buscada só na primeira vez. */
async function useAlt(i){
  if(S.busy || S.demo || !S.alts || !S.alts[i] || i === S.alt) return;
  Pins.clear();
  if(Live.on()) Live.stop();
  hideError();
  const cur = S.alts[S.alt];
  if(cur) cur.bundle = {gOnly: S.gOnly, fogAt: S.fogAt, pins: S.pins, samples: S.samples, wx: S.wx, wxAt: S.wxAt, wxDay: S.wxDay, places: S.places, extra: S.extra, goog: S.goog, urban: S.urban};
  const alt = S.alts[i];
  if(alt.stale){ plan({keep: true, preferDist: alt.route.dist}); return; }      /* mudou o horário: refaz as rotas e fica na mais parecida com esta */
  if(alt.bundle && ((alt.bundle.goog?.pop && (!Goog.allowed() || !Goog.fresh(alt.bundle.goog))) ||
      (alt.bundle.gOnly && (!alt.bundle.goog?.pop || !primGoogle())) ||
      (!alt.bundle.gOnly && Date.now() - alt.bundle.wxAt >= 3 * HOUR))){
    alt.bundle = null; alt.stat = null;
  }
  if(alt.bundle){
    const b = alt.bundle;
    Object.assign(S, {route: alt.route, gOnly: b.gOnly, fogAt: b.fogAt, pins: b.pins, liveFrom: 0, samples: b.samples, wx: b.wx, wxAt: b.wxAt, wxDay: b.wxDay, places: b.places, extra: b.extra, goog: b.goog, urban: b.urban, alt: i});
    S.routeId = alt.id; S.viaDist = (S.vias || []).map(v => snapDist(alt.route, v));
    if(wxOk()) recompute({focusWorst: true}); else applyWhen();
    MapCtl.setTrip();
    googRefresh();
    return;
  }
  let ok = false;
  setBusy(true, 'Buscando a previsão desta rota…');
  try{ await adopt(S.alts, i, {from: S.from, to: S.to, vias: S.vias, pins: [], profile: S.routeMode, keep: true, why: 'rota alternativa'}); ok = true; }
  catch(e){ showError(e); }
  finally{ setBusy(false); settle(ok); }
}

/* os cartões das rotas possíveis, no alto do resumo */
function renderAlts(){
  const box = $('#alts');
  if(!box) return;
  $('#alts-key').hidden = S.demo || !S.alts || S.alts.length < 2 || !S.trip;
  if(S.demo || !S.alts || S.alts.length < 2 || !S.trip){ box.hidden = true; box.innerHTML = ''; return; }
  const k = 1 + S.slack, best = Math.min(...S.alts.filter(a => !a.stale).map(a => a.route.dur));
  // Só comparar cartões calculados para o mesmo instante e a mesma folga.
  const stamp=JSON.stringify([S.departMs,S.slack,Prefs.get().prim,S.trip.first]);
  for(const a of S.alts) if(a.statStamp!==stamp) a.stat=null;
  Object.assign(S.alts[S.alt], {stat:S.pAnyNow,statLabel:S.pAnyLabel,statStamp:stamp});
  box.hidden = false;
  box.innerHTML = S.alts.map((a, i) => `<button type="button" class="alt" data-i="${i}" aria-pressed="${i === S.alt}">` + (a.stale
    ? `<b>Outro caminho</b><span>${esc(kmText(a.route.dist))}${a.route.desc ? ', ' + esc(a.route.desc) : ''}</span><span>toque para refazer com o novo horário</span></button>`
    : `<b>${durText(a.route.dur * k)}</b><span>${esc(kmText(a.route.dist))}${a.route.desc ? ', ' + esc(a.route.desc) : ''}</span>` +
      `<span>${a.route.dur === best ? 'a mais rápida' : `${minText((a.route.dur - best) * k / 60)} a mais`}${a.stat != null ? `; ${a.statLabel || 'chuva no caminho'}: ${pct(a.stat)}` : '; toque para ver a previsão'}</span></button>`)).join('');
}

/* ---------- pontos marcados no mapa ---------- */
async function pickPoint(which, lat, lon){
  if(S.demo || S.busy) return;
  hideError();
  const place = {label: 'Ponto no mapa', detail: '', lat, lon};
  if(which === 'via'){ if(!Vias.add(place)){ showError(new AppError(`O app aceita até ${Vias.MAX} paradas.`)); return; } }
  else { S.pick[which] = place; els[which].value = place.label; }
  /* tenta dar um nome ao ponto; se o serviço de lugares não responder, fica "Ponto no mapa" */
  reversePlace(lat, lon).then(n => {
    const name = n && (n.street && n.city ? `${n.street}, ${n.city}` : (n.city || n.district || n.county));
    if(!name) return;
    const label = 'Perto de ' + name;
    if(which === 'via') Vias.rename(place, label);
    else if(S.pick[which] === place){ place.label = label; els[which].value = label; }
    if(S.from === place || S.to === place || (S.vias || []).includes(place)){ updatePill(); if(S.trip) renderVerdict(); }
  }).catch(() => {});
  if(els.from.value.trim() && els.to.value.trim()) plan({keep: !!S.route});
  else { els.plan.classList.remove('is-min'); (els.from.value.trim() ? els.to : els.from).focus(); }
}
/* Faz a rota passar por um ponto, mudando só aquele trecho. o.from é de onde a rota foi puxada (quando foi arrastada). */
function passAt(lat, lon, o = {}){
  if(S.demo || S.busy) return;
  const D = S.draft, R = S.editing ? null : D ? D.alts[D.i].route : S.route;
  if(!R){ pickPoint('via', lat, lon); return; }
  hideError();
  const place = {label: 'Ponto no mapa', detail: '', lat, lon, pass: true};
  const d0 = snapDist(R, o.from || place);
  /* entra na lista antes da primeira parada que fica depois do ponto de onde a rota foi puxada */
  const dists = Vias.places().map(p => snapDist(R, p));
  let at = dists.findIndex(x => x > d0);
  if(at < 0) at = dists.length;
  if(!Vias.add(place, false, at)){ showError(new AppError(`O app aceita até ${Vias.MAX} paradas e pontos de passagem.`)); return; }
  /* o resto do caminho fica como está: três pontos da rota atual, longe do trecho mexido e dos pontos já marcados */
  const w = Math.max(15000, R.dist * 0.08);
  Pins.list = [0.2, 0.5, 0.8].map(f => R.dist * f).filter(d => Math.abs(d - d0) > w && dists.every(x => Math.abs(x - d) > w))
    .map(d => { const q = pointAtDist(R, d); return {lat: q.lat, lon: q.lon, d, pin: true}; });
  Pins.ref = R;
  reversePlace(lat, lon).then(n => {
    const name = n && (n.street && n.city ? `${n.street}, ${n.city}` : (n.city || n.district || n.county));
    if(name) Vias.rename(place, 'Perto de ' + name);
  }).catch(() => {});
  plan({keep: true});
}
function endPick(){ document.body.classList.remove('picking'); $('#pickbar').hidden = true; MapCtl.pick(null); requestAnimationFrame(syncChrome); }
function startPick(which){
  if(!MapCtl.canPick()) return;
  $('#pickbar-text').textContent = which === 'from' ? 'Toque no mapa para marcar a partida' : 'Toque no mapa para marcar a chegada';
  $('#pickbar').hidden = false;
  document.body.classList.add('picking');
  MapCtl.pick(p => { endPick(); pickPoint(which, p.lat, p.lon); });
}

/* o horário de saída mudou e a rota é do Google: refaz o tempo de viagem com o trânsito daquela hora.
   Devolve true quando foi preciso refazer a consulta inteira (o Google escolheu outro caminho). */
let departureSeq = 0;
async function retimeGoogle(dep){
  if(!S.route || !S.route.google || S.demo) return false;
  const rid = S.routeId, seq = ++departureSeq;
  const current = () => seq === departureSeq && rid === S.routeId && !!S.route && !Live.on();
  try{
    const r = await Traf.retime(dep, current);
    if(!current()) return true;
    S.route.gErr2 = '';
    /* o tempo das outras rotas possíveis era o do horário antigo: ficam marcadas para refazer */
    if(r === 'same' && S.alts) S.alts.forEach((a, j) => { if(j !== S.alt){ a.stale = true; a.bundle = null; a.stat = null; } });
    if(r === 'replan'){ plan({keep: true, auto: true}); return true; }
  }catch(e){
    if(!current()) return true;
    S.route.gErr2 = (e && e.message) || 'sem resposta';
  }
  window.dispatchEvent(new Event('tnc-goog'));
  return false;
}

/* busca a previsão do Google (quando há chave) e redesenha o que depende dela */
async function googRefresh(){
  if(!Goog.allowed() || !S.trip || S.draft) return;
  const id = S.routeId;
  try{
    const g = await Goog.load();
    if(id !== S.routeId || !g) return;
  }catch(e){
    if(id !== S.routeId) return;
    S.goog = {routeId: id, error: (e && e.message) || 'sem resposta'};
  }
  window.dispatchEvent(new Event('tnc-goog'));
  if(!S.trip) return;
  /* só o Google estava em uso e ele não alcança mais a viagem: entram os modelos */
  if(S.gOnly && !Goog.covers(S.goog && S.goog.routeId === id ? S.goog : null, S.samples, S.departMs, 1 + S.slack)){ recompute(); await needModels(); return; }
  recompute(); // Mesmo na comparação, um aviso complementar pode ter mudado.
  Conf.record(S.trip);
}

/* Só o Google em uso: a consulta de riscos ao Open-Meteo chega depois da tela, como o relevo e a pista.
   Busca de novo quando o horário escolhido sai do período consultado ou, no acompanhamento, a cada 3 horas (force). */
let fogBusy = null;
async function fogRefresh(force, valid){
  if(!S.gOnly || S.demo || !S.route || !S.wx || fogBusy === S.routeId) return false;
  const id = S.routeId, dep = readDepart(), f = S.wx.fog;
  if(!force && f && wxCovers(f, dep, S.route.dur)) return false;
  fogBusy = id;
  try{
    const fog = await loadFog(S.samples, dep, S.route.dur);
    if(id !== S.routeId || !S.gOnly || !fog || (valid && !valid())) return false;
    S.wx.fog = fog; S.fogAt = fog.fetchedAt || Date.now();
    if(S.trip) recompute();
    return true;
  }catch(e){
    // No acompanhamento, o agendador distingue indisponibilidade de cota.
    if(valid) throw e;
    return false; /* permanecem as previsões do Google */
  }
  finally{ if(fogBusy === id) fogBusy = null; }
}

/* a previsão carregada serve para o horário escolhido? (a consulta traz o dia da saída e mais dois) */
const wxOk = () => !!S.wx && (S.gOnly || startOfDay(readDepart()) === S.wxDay || (!S.demo && wxCovers(S.wx, readDepart(), S.route.dur)));

async function applyWhen(){
  if(!S.route) return;
  hideError();
  const dep = readDepart(), day = startOfDay(dep);
  if(S.demo){
    if(day !== S.wxDay){ S.wx = Demo.weather(S.samples, day); S.wxDay = day; }
    recompute(); return;
  }
  if(!Live.on() && await retimeGoogle(dep)) return;      /* no acompanhamento, o trânsito é refeito a partir da posição, não da partida */
  if(wxOk()){ recompute(); Conf.record(S.trip); googRefresh(); fogRefresh(); return; }
  if(S.busy) return;
  const id = S.routeId;
  let ok = false;
  setBusy(true, 'Buscando a previsão desse dia…');
  try{
    const wx = await loadWeather(S.samples, dep, S.route.dur);
    if(id !== S.routeId) return;
    S.wx = wx; S.wxDay = day; S.wxAt = wx.fetchedAt || Date.now();
    recompute();
    Conf.record(S.trip);
    googRefresh();
    ok = true;
  }catch(e){ showError(e); }
  finally{ setBusy(false); settle(ok); }
}

/* acompanhamento: busca de novo os modelos e as simulações para os mesmos trechos, sem mexer na tela */
/* o Google deixou de cobrir a viagem (a data mudou para além de 7 dias, por exemplo), ou a pessoa pediu a chance
   dos modelos: busca os modelos, que estavam dispensados */
async function needModels(valid){
  if(!S.gOnly || S.busy || S.demo || !S.route) return;
  const id = S.routeId, dep = readDepart();
  if(!valid) setBusy(true, 'Buscando a previsão dos modelos…');
  try{
    const wx = await loadWeather(S.samples, dep, S.route.dur, {valid,live:!!valid});
    if(id !== S.routeId || (valid && !valid())) return false;
    S.wx = wx; S.wxDay = startOfDay(dep); S.wxAt = wx.fetchedAt || Date.now(); S.gOnly = false;
    recompute(); return true;
  }catch(e){
    if(valid) throw e;
    showError(e);
    return false;
  }
  finally{ if(!valid) setBusy(false); }
}

async function refreshWeather(valid, repair = false){
  if(S.busy || S.demo || !S.route || S.gOnly) return false;
  const id = S.routeId, dep = readDepart();
  const wx = await loadWeather(S.samples, dep, S.route.dur, {valid, live:!!valid, repair});
  if(id !== S.routeId || S.gOnly || (valid && !valid())) return false;
  S.wx = wx; S.wxDay = startOfDay(dep); S.wxAt = wx.fetchedAt || Date.now();
  recompute();
  return true;
}

function enterDemo(){
  S.demo = true; S.live = false;
  $('#banner').hidden = false;
  els.from.value = Demo.from.label; els.to.value = Demo.to.label;
  [els.from, els.to, els.locate, els.swap].forEach(x => { x.disabled = true; });
  Vias.set([]); Vias.lock(true); $('#map-hint').hidden = true;
  $$('input[name="mode"]').forEach(r => { if(r.value === 'bike' || r.value === 'foot') r.disabled = true; });
  const d = new Date(nextDay(Date.now())); d.setHours(12, 30, 0, 0);
  writeWhen(d.getTime());
  S.from = Demo.from; S.to = Demo.to;
  S.route = Demo.route(); S.samples = sampleRoute(S.route); S.places = Demo.places(S.samples); S.urban = false;
  S.wxDay = startOfDay(d.getTime()); S.wx = Demo.weather(S.samples, S.wxDay);
  S.extra = {relief: null, road: false};
  try{ applyRelief(Demo.reliefDemo(S.route)); applyRoad(S.samples.map(() => ({kind: 'dupla', lanes: 2, unpaved: false}))); }catch(_){ /* exemplo sem relevo */ }
  $('#mapwrap').classList.add('has-banner');
  S.routeId++;
  renderSaved();
  MapCtl.init(false).then(() => { recompute({focusWorst: true}); showResult(); });
}
function exitDemo(){
  S.demo = false; S.live = true;
  $('#banner').hidden = true;
  [els.from, els.to, els.locate, els.swap].forEach(x => { x.disabled = false; });
  $$('input[name="mode"]').forEach(r => { r.disabled = false; });
  els.from.value = ''; els.to.value = '';
  Object.assign(S, {from: null, to: null, route: null, samples: null, wx: null, trip: null, slots: null, places: [], scrub: 0});
  S.routeId++;
  Vias.lock(false); Live.render();
  ['#verdict', '#ruler', '#depart', '#list', '#srcsel', '#layers', '#conf'].forEach(s => { $(s).hidden = true; });
  $('#empty').hidden = false;
  S.extra = {relief: null, road: false}; S.layer = 'chuva';
  $('#mapwrap').classList.remove('has-banner');
  els.layout.classList.remove('has-trip');
  els.plan.classList.remove('is-min');
  $('#plan-close').hidden = false;
  initWhen(); renderSaved();
  MapCtl.goLive().then(() => {
    if(!S.route && !S.busy && !els.from.value.trim() && !els.to.value.trim() && readHash()) plan({auto:true});
  });
}

async function probe(){
  try{
    await getJSON(API.meteo + '?latitude=-22.9&longitude=-43.2&hourly=is_day&forecast_days=1', {timeout: 7000});
    return true;
  }catch(e){
    // A falha isolada do Open-Meteo não deve bloquear a outra fonte configurada.
    return !!e?.status || (navigator.onLine !== false && GMap.configured());
  }
}

function initWhen(){
  S.nowMode = true;
  syncNow();
}

function initUI(){
  Vehicle.init();
  Object.assign(els, {
    from: $('#from'), to: $('#to'), date: $('#date'), time: $('#time'), go: $('#go'), status: $('#status'), error: $('#error'),
    locate: $('#locate'), swap: $('#swap'), head: $('#head'), layout: $('#layout'), plan: $('#plan')
  });
  initWhen();
  window.addEventListener('pageshow', checkDeviceClock);
  window.addEventListener('focus', checkDeviceClock);
  document.addEventListener('visibilitychange', checkDeviceClock);
  setInterval(checkDeviceClock, MIN);
  Places.init(); combo('from'); combo('to');
  applyMode();
  renderSaved();

  els.go.addEventListener('click', () => plan());
  $('#vias').addEventListener('input', showPending);
  /* mexer no dia ou na hora sai do "agora"; um horário que já passou volta para agora */
  const whenEdited = e => {
    if(!canEditDeparture()) return;
    if(stageChanges()){
      const old=S.when;
      const valid=commitWhen(e.target.id==='occurrence');
      S.pendingWhen=valid ? {when:S.when,now:false} : null;
      S.when=old;
      markNow(); showPending(); return;
    }
    S.pendingWhen=null;
    if(!commitWhen(e.target.id === 'occurrence')) return;
    if(!S.demo && !Live.on()){
      S.nowMode = false;
      if(clampWhen()) els.status.textContent = 'O horário de saída não pode ficar no passado: usei o horário de agora.';
      markNow();
      if(S.draft){ plan(); return; }       /* caminho ainda não confirmado: refaz só a rota, para o novo horário */
    }
    applyWhen();
  };
  els.date.addEventListener('change', whenEdited);
  els.time.addEventListener('change', whenEdited);
  $('#occurrence').addEventListener('change', whenEdited);
  $('#now-btn').addEventListener('click', () => {
    if(S.demo || !canEditDeparture()) return;
    hideError();
    if(stageChanges()){ stageNow(); return; }
    S.pendingWhen=null; S.nowMode = true; syncNow();
    if(S.draft) plan(); else if(S.route) applyWhen();
  });

  $$('input[name="mode"]').forEach(r => r.addEventListener('change', () => {
    if(stageChanges()){ showPending(); return; }
    const prev = MODES[S.mode].profile;
    S.mode = r.value;
    if(S.draft && !S.demo){ plan(); return; }
    if(!S.route) return;
    if(S.demo || MODES[S.mode].profile === prev){ recompute(); if(!S.demo) writeHash(); } else plan();
  }));
  $$('input[name="slack"]').forEach(r => r.addEventListener('change', () => { if(stageChanges()){ showPending(); return; } S.slack = +r.value; if(S.draft){ S.draft.settings.slack=S.slack; renderDraft(); return; } if(S.route){ recompute(); if(!S.demo) writeHash(); } }));

  els.swap.addEventListener('click', () => {
    const v = els.from.value; els.from.value = els.to.value; els.to.value = v;
    const p = S.pick.from; S.pick.from = S.pick.to; S.pick.to = p;
    Vias.reverse(); Pins.clear();
    if(S.route && !S.demo && els.from.value.trim() && els.to.value.trim()) plan();
  });
  els.locate.addEventListener('click', () => { hideError(); setHere('from'); if(!els.to.value.trim()) els.to.focus(); });

  /* barra de viagem e painel (celular) */
  $('#pill').addEventListener('click', openEditor);
  $('#plan-new').addEventListener('click', newQuery);
  $('#plan-back').addEventListener('click', closeEditor);
  $('#plan-close').addEventListener('click', closeEditor);
  $('#plan-fold').addEventListener('click', () => { S.folded=true; minPlan(true); });
  /* painel em três níveis: os botões dizem o que há em cada um; deslizar para cima ou para baixo também funciona */
  const bar = $('#sheetbar'); let gy = null, swiped = false;
  bar.addEventListener('pointerdown', e => { gy = e.clientY; swiped = false; });
  bar.addEventListener('pointerup', e => {
    if(gy == null) return;
    const dy = e.clientY - gy; gy = null;
    if(Math.abs(dy) >= 28){ swiped = true; setSheet(SHEETS[clamp(SHEETS.indexOf(S.sheet) + (dy < 0 ? 1 : -1), 0, SHEETS.length - 1)]); }
  });
  bar.addEventListener('pointercancel', () => { gy = null; });
  bar.addEventListener('click', e => {
    const b = e.target.closest('button[data-sheet]'); if(!b) return;
    if(swiped){ swiped = false; return; }
    setSheet(b.dataset.sheet);
  });
  $('#v-alerts').addEventListener('click', e => { const b = e.target.closest('.alert'); if(b){ e.stopPropagation(); focusPoint(+b.dataset.i); } });
  els.head.addEventListener('click', e => { if(isMobile() && S.sheet === 'peek' && !e.target.closest('button, a, details')) setSheet('half'); });
  $('#banner').addEventListener('click', e => { if(isMobile() && !e.target.closest('button')) $('#banner').classList.toggle('is-open'); });

  $('#save-trip').addEventListener('click', toggleSave);
  $('#saved-list').addEventListener('click', e => {
    const del = e.target.closest('.saved-del'), go = e.target.closest('.saved-go');
    if(del){ const list = savedTrips(); list.splice(+del.dataset.i, 1); writeSaved(list); renderSaved(); updateSaveBtn(); }
    else if(go) openSaved(+go.dataset.i);
  });

  $('#layer-chips').addEventListener('click', e => {
    const b = e.target.closest('button[data-layer]'); if(!b || !S.trip) return;
    S.layer = b.dataset.layer;
    Stats.once('função: camada ' + b.textContent.trim().toLowerCase());
    renderLayers(); MapCtl.paint();
    requestAnimationFrame(() => MapCtl.refit(false));
  });
  $('#srcsel').addEventListener('click', e => {
    const b = e.target.closest('button[data-src]'); if(!b || !S.trip) return;
    S.source = b.dataset.src;
    renderSources(); renderModels();
  });
  $('#models').addEventListener('toggle', renderModels);
  $('#live-btn').addEventListener('click', () => Live.toggle());
  $('#via-add').addEventListener('click', () => Vias.add(null, true));
  $('#alts').addEventListener('click', e => { const b = e.target.closest('.alt'); if(b) useAlt(+b.dataset.i); });
  $('#mapmenu').addEventListener('click', e => { const b = e.target.closest('button[data-act]'), m = $('#mapmenu'); if(!b) return; m.hidden = true; if(b.dataset.act === 'via') passAt(+m.dataset.lat, +m.dataset.lon); else if(b.dataset.act !== 'close') pickPoint(b.dataset.act, +m.dataset.lat, +m.dataset.lon); });
  $('#pick-cancel').addEventListener('click', endPick);
  $('#fitall').addEventListener('click', () => MapCtl.fitAll());
  /* com o painel recolhido, o acompanhamento pode ser encerrado ali mesmo */
  $('#live-mini').addEventListener('click', e => { if(e.target.closest('#lm-stop')) Live.stop(); });
  /* o menu do mapa some com um toque fora dele (na página ou no mapa) e com a tecla Esc */
  document.addEventListener('pointerdown', e => { if(!e.target.closest('#mapmenu') && !e.target.closest('#map')) MapCtl.hideMenu(); });
  document.addEventListener('keydown', e => { if(e.key === 'Escape') MapCtl.hideMenu(); });
  /* versão e atualização */
  $('#upd-ver').textContent = APP_VERSION || '?';
  $('#upd-btn').addEventListener('click', async e => {
    const st = $('#upd-status'), b = e.currentTarget;
    if(b.dataset.ready){ st.textContent = 'Atualizando…'; Updater.apply(); return; }
    b.disabled = true; st.textContent = 'Procurando…';
    try{
      const r = await Updater.check();
      if(r.has){ st.textContent = `Há uma versão nova (${r.latest}). Atualizando…`; Updater.apply(); }
      else st.textContent = `Este aparelho já está na versão mais recente (${APP_VERSION}).`;
    }catch(err){ st.textContent = `Não consegui conferir agora (${(err && err.message) || 'sem resposta'}).`; }
    b.disabled = false;
  });
  setTimeout(() => Updater.auto(), 5000);
  document.addEventListener('visibilitychange', () => { if(document.visibilityState === 'visible') Updater.auto(); });
  /* botão de mira: volta o mapa para a posição da pessoa (e, no acompanhamento, retoma o seguir) */
  $('#recenter').addEventListener('click', async () => {
    if(MapCtl.follow()) return;
    if(Live.on()){ MapCtl.say("Aguardando uma nova posição do GPS."); return; }
    try{ const f = await locateNow(0); MapCtl.me(f.lon, f.lat, true); }
    catch(e){ MapCtl.say((e && e.message) || 'Não consegui obter a sua localização agora.'); }
  });
  $('#draft-go').addEventListener('click', confirmDraft);
  $('#draft-cancel').addEventListener('click', cancelDraft);
  $('#draft-alts').addEventListener('click', e => { const b = e.target.closest('.alt'); if(b) selectDraft(+b.dataset.i); });
  $('#swap-btn').addEventListener('click', () => els.swap.click());
  $('#dtabs').addEventListener('click', e => { const b = e.target.closest('button[data-tab]'); if(b){ setTab(b.dataset.tab); Stats.once('função: aba ' + b.textContent.trim().toLowerCase()); } });
  setTab('resumo');
  /* chave pessoal do Google */
  const gkRefresh = () => {
    const has = !!Goog.getKey();
    $('#gkey-clear').hidden = !has; $('#gkey').placeholder = has ? 'Chave guardada neste aparelho' : 'Cole aqui a chave';
    $('#gkey-usage').textContent = has ? `Neste mês, este aparelho fez ${nf(Goog.usage())} chamadas ao Google. O limite local é de ${nf(Goog.stop())} chamadas horárias. Confira as cotas e a cobrança de cada serviço no Google Cloud.` : '';
    costRefresh();
  };
  /* quanto a consulta atual gastou em cada serviço */
  const costRefresh = () => {
    const el = $('#pref-cost');
    if(!S.trip || S.demo || !S.wx){ el.textContent = ''; return; }
    const g = S.goog && S.goog.calls != null && S.goog.routeId === S.routeId ? ` Google: ${nf(S.goog.calls)} chamadas em ${S.goog.idx.length} pontos.` : '';
    /* a altitude só pesa no limite do Open-Meteo quando os mapas de terreno falham */
    const RL = S.extra && S.extra.relief, relief = RL && RL.src === 'om' ? RL.pts.length : 0;
    const alt = !RL ? '' : RL.src === 'terreno' ? ` Altitude: mapas de terreno abertos (${nf(RL.fine.tiles)} imagens, um ponto a cada ${nf(RL.fine.step)} m), sem limite de uso.`
      : RL.src === 'om' && S.extra.reliefErr ? ` Mapas de terreno fora desta consulta (${S.extra.reliefErr}); a altitude veio do Open-Meteo, em ${nf(relief)} pontos.` : '';
    if(S.gOnly){
      const fp = S.wx.fog ? S.wx.fog.pts : 0, om = [fp ? `os riscos complementares em ${nf(fp)} pontos` : '', relief ? 'a altitude do caminho' : ''].filter(Boolean);
      el.textContent = `Esta consulta tem ${S.samples.length} trechos. Fonte horária principal · Google${S.goog && S.goog.calls != null && S.goog.routeId === S.routeId ? `: ${nf(S.goog.calls)} chamadas em ${S.goog.idx.length} pontos` : ''}. ` +
        (om.length ? `Do Open-Meteo, só ${om.join(' e ')} (cerca de ${nf(relief + fp)} no limite gratuito de 10.000 por dia).` : 'Nada do Open-Meteo nesta consulta.') + alt;
      return;
    }
    el.textContent = `Esta consulta tem ${S.samples.length} trechos. Open-Meteo · estimativa de ${nf((S.wx.cost || 0) + relief)} no limite gratuito de 10.000 por dia (os modelos detalhados em ${S.wx.detPts || S.samples.length} pontos, as simulações em ${S.wx.cells} células${relief ? `, a altitude em ${nf(relief)} pontos` : ''}).${g}${alt}`;
  };
  $('#pref-step').value = String(Prefs.get().step);
  $('#pref-guse').value = Prefs.get().guse;
  $('#pref-step').addEventListener('change', e => { Prefs.set({step: +e.target.value}); if(S.route && !S.demo) plan({keep: true, auto: !S.draft}); });
  $('#pref-guse').addEventListener('change', e => { Prefs.set({guse: e.target.value}); Goog.expire(true); gkRefresh(); googRefresh(); });
  $('#pref-prim').value = Prefs.get().prim === 'app' ? 'app' : 'g';
  $('#pref-prim').addEventListener('change', e => { Prefs.set({prim: e.target.value}); if(!S.trip || S.demo) return; if(e.target.value === 'app' && S.gOnly) needModels(); else { recompute(); googRefresh(); } });
  { const t = Prefs.get().traf; $('#pref-traf').value = String((t === 0 || t === '0' || t === false) ? 0 : (t === 1 || t === '1' || t === true) ? 1 : 2); }
  async function changeMap(){
    const hadRoute = S.route && !S.demo;
    const hadDraft = !!S.draft;
    if(Live.on()) Live.stop();
    if(!GMap.want() && !S.demo){
      Goog.expire(true); Short.stop();
      if(S.route?.google || S.draft?.alts.some(a => a.route.google)){
        newRouteId();
        Object.assign(S, {route:null, samples:null, alts:null, trip:null, slots:null, places:[], goog:null, gOnly:false, wx:null, scrub:0});
        S.extra = {relief:null, road:false};
        setEditing(false);
        endDraft();
        ['#verdict','#ruler','#depart','#list','#srcsel','#layers','#conf'].forEach(k => $(k).hidden = true);
        $('#empty').hidden = false;
        els.layout.classList.remove('has-trip');
        els.plan.classList.remove('is-min');
      }
    }
    await MapCtl.restyle();
    if((hadRoute || hadDraft) && !S.demo) await plan({keep:true, auto:!!hadRoute && !hadDraft && !GMap.want()});
    window.dispatchEvent(new Event('tnc-goog'));
  }
  $('#pref-traf').addEventListener('change', e => { Prefs.set({traf: +e.target.value}); changeMap(); });
  /* estado do trânsito, logo abaixo da escolha */
  window.addEventListener('tnc-goog', () => {
    const el = $('#gtraf-status'), R = S.route, md = Traf.mode();
    if(Goog.getKey() && GMap.failed()){ el.textContent = `O mapa do Google não abriu (${GMap.err()}). O Google exige que a rota dele apareça sobre o mapa dele; por isso, por enquanto, o app usa o mapa e a rota do OpenStreetMap, sem trânsito. Para liberar: no Google Cloud, ative a “Map Tiles API” no mesmo projeto e inclua essa API nas restrições da chave.`; return; }
    if(!Goog.getKey()){ el.textContent = 'Sem chave do Google neste navegador: a rota é a do OpenStreetMap, sem trânsito.'; return; }
    if(!md){ el.textContent = 'Modo aberto em uso. A previsão do Google depende do mapa Google ativo.'; return; }
    const sku = R && R.google ? R.sku : md, nUso = Traf.usage(sku);
    const uso = nUso == null ? ' Contador local indisponível. As consultas de rota do Google estão suspensas.' : ` Neste mês: ${nf(nUso)} ${nUso === 1 ? 'chamada' : 'chamadas'} de rota nessa categoria por este aparelho; o app interrompe ao chegar a ${nf(Traf.STOP[sku])}.`;
    el.textContent = !R || S.demo ? 'A rota do Google entra na próxima consulta.'
      : R.gErr ? `O Google recusou o pedido de rota: ${R.gErr}. O caminho mostrado é o do OpenStreetMap.` + uso
      : R.google && R.drive && (R.trafficUnavailable || R.gErr2) ? 'Trânsito sem confirmação para este horário. A estimativa usa a duração da última rota disponível.' + uso
      : R.google && R.drive && R.liveAt ? `O Google atualizou o trânsito à frente às ${hhmm(R.liveAt)}.` + uso
      : R.google && R.drive ? `Rota do Google em uso: ${kmText(R.dist)}; saindo às ${hhmm(R.dep)}, ${durText(R.dur)} com trânsito e ${durText(R.stat)} sem.${md === 2 ? (R.scat ? ' A intensidade por trecho veio junto.' : ' A intensidade por trecho não veio.') : ''}` + uso
      : R.google ? `Rota do Google em uso: ${kmText(R.dist)} em ${durText(R.dur)}. A pé e de bicicleta não há trânsito.` + uso
      : 'A rota mostrada é a do OpenStreetMap. Refaça a consulta para usar a do Google.';
  });
  window.addEventListener('tnc-goog', gkRefresh);
  gkRefresh();
  $('#gkey-save').addEventListener('click', async () => {
    const k = $('#gkey').value.trim(), st = $('#gkey-status');
    if(!k && !Goog.getKey()){ st.textContent = 'Cole a chave no campo.'; return; }
    if(k && !Goog.setKey(k)){
      st.textContent = 'Não foi possível salvar a chave. Confira o armazenamento deste navegador.';
      return;
    }
    const tested = Goog.getKey();
    $('#gkey').value = ''; gkRefresh();
    st.textContent = 'Testando a chave…';
    try{
      await Goog.test();
      if(tested !== Goog.getKey()) return;
      Stats.each('função: chave do Google aceita');
      st.textContent = `A chave respondeu à consulta de teste. A previsão horária requer o mapa Google ativo e está sujeita à cobertura de até ${Goog.DAYS} dias.`;
      S.goog = null;
      await MapCtl.restyle();
      if(S.route && !S.demo && Traf.mode() && !S.route.google) plan({keep: true}); else await googRefresh();
    }catch(e){ if(tested !== Goog.getKey()) return; st.textContent = `O Google recusou ou não respondeu (${(e && e.message) || 'sem resposta'}). Confira se a chave foi copiada inteira.`; }
  });
  /* estatísticas de uso: a escolha da pessoa, e o que está valendo neste aparelho */
  const stRefresh = () => {
    const st = Stats.state(), sel = $('#stats-pref');
    sel.disabled = st === 'none' || st === 'off-site';
    sel.value = st === 'on' ? 'all' : st === 'counts' ? 'counts' : 'off';
    $('#stats-status').textContent = {
      none: 'Nesta versão, o app ainda não envia contagens.',
      'off-site': 'Esta cópia do app não envia contagens: só o site publicado envia.',
      asked: 'O seu navegador pede para não ser rastreado, então nada é enviado deste aparelho. Se quiser ajudar mesmo assim, escolha uma das opções de envio.',
      on: 'Este aparelho envia as contagens e as cidades de origem e destino das buscas.',
      counts: 'Este aparelho envia só as contagens, sem as cidades.',
      off: 'Nada é enviado deste aparelho.'
    }[st];
  };
  $('#stats-pref').addEventListener('change', e => { Stats.set(e.target.value); stRefresh(); });
  stRefresh();
  $('#gkey-clear').addEventListener('click', () => {
    if(!Goog.setKey('')){
      $('#gkey-status').textContent = 'Não foi possível remover a chave. Confira o armazenamento deste navegador.';
      return;
    }
    S.goog = null; gkRefresh();
    $('#gkey-status').textContent = 'Chave removida deste aparelho.';
    /* sem a chave, o mapa e a rota voltam a ser os do OpenStreetMap */
    changeMap();
  });
  window.addEventListener('storage', e => {
    if(e.key !== 'tnc-gkey' && e.key !== null) return;
    gkRefresh();
    $('#gkey-status').textContent = 'A chave do Google foi alterada em outra aba.';
    // Descartar o estilo do mapa que ainda contém a chave anterior nas URLs das imagens.
    if(!S.demo) changeMap();
  });
  $('#conf-opt').addEventListener('change', e => Conf.opt(e.target.checked));
  $('#conf-run').addEventListener('click', Conf.showRows);
  $('#conf-clear').addEventListener('click', () => {
    if(confirm('Apagar o diário deste aparelho e a comparação desta aba?')){ Conf.clear(); TripCheck.clear(); }
  });
  $('#conf-copy').addEventListener('click', async () => {
    const txt = Conf.report(), ta = $('#conf-report');
    let ok = false;
    try{ if(navigator.clipboard && window.isSecureContext){ await navigator.clipboard.writeText(txt); ok = true; } }catch(_){ ok = false; }
    ta.value = txt; ta.hidden = false;
    if(!ok){ try{ ta.focus(); ta.select(); ok = document.execCommand('copy'); }catch(_){ ok = false; } }
    $('#conf-status').textContent = ok ? 'Relatório copiado. Cole onde quiser.' : 'Não consegui copiar sozinho. Segure o dedo no texto abaixo, escolha selecionar tudo e copie.';
  });
  $('#v-notes').addEventListener('click', e => { const b = e.target.closest('.act'); if(b) setDeparture(+b.dataset.dep); });
  $('#rows').addEventListener('click', e => {
    const b = e.target.closest('.row'); if(!b) return;
    focusPoint(+b.dataset.i);
  });

  /* régua: arrastar, tocar ou usar as setas */
  // Com pan-y, o navegador pode cancelar o toque depois de pointerdown.
  // Só mover o marcador ao soltar ou quando o gesto já for horizontal.
  function chartGesture(chart,move,hover,commit,cancel){
    let touch=null;
    const clear=()=>{
      if(!touch) return;
      touch=null;
      cancel?.();
    };
    const track=e=>{
      if(!touch || touch.id!==e.pointerId) return;
      if(!touch.drag){
        const dx=Math.abs(e.clientX-touch.x),dy=Math.abs(e.clientY-touch.y);
        if(Math.max(dx,dy)<8 && e.type!=='pointerup') return;
        if(dy>=8 && dy>=dx){ clear(); return; }
        touch.drag=true;
      }
      move(e);
    };
    chart.addEventListener('pointerdown',e=>{
      if(e.button!==0) return;
      if(touch){ clear(); return; }
      touch={id:e.pointerId,x:e.clientX,y:e.clientY,drag:e.pointerType==='mouse'};
      try{ chart.setPointerCapture(e.pointerId); }catch(_){ /* sem captura */ }
      if(touch.drag) move(e);
    });
    chart.addEventListener('pointermove',e=>{
      if(touch) track(e);
      else if(e.pointerType==='mouse') hover(e);
    });
    chart.addEventListener('pointerup',e=>{
      if(touch?.id!==e.pointerId) return;
      track(e);
      if(!touch) return;
      touch=null;
      commit?.();
    });
    for(const type of ['pointercancel','lostpointercapture','pointerleave'])
      chart.addEventListener(type,e=>{if(touch?.id===e.pointerId) clear();});
  }
  const rc = $('#ruler-chart');
  const seek = e => {
    if(!RG) return;
    const r = rc.getBoundingClientRect();
    const x=e.clientX-r.left;
    let i=S.trip.first || 0;
    const pts=S.trip.pts;
    while(i<pts.length-1 && RG.X((pts[i].t+pts[i+1].t)/2)<x) i++;
    setScrub(i, {pan:true});
  };
  chartGesture(rc,seek,seek);
  rc.addEventListener('keydown', e => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
    if(e.key === 'Home'){ e.preventDefault(); setScrub(0, {pan: true}); }
    else if(e.key === 'End'){ e.preventDefault(); setScrub(S.samples.length - 1, {pan: true}); }
    else if(d){ e.preventDefault(); setScrub(S.scrub + d, {pan: true}); }
  });

  /* horários de saída: arrastar o marcador (ou tocar numa barra) escolhe o horário; ao soltar, tudo é recalculado */
  const dc = $('#depart-chart'); let dDrag = false, dHit = null;
  const preview = e => {
    const hit = slotAt(e.clientX), hl = $('#dep-hover');
    if(!hit || !hl){ if(hl) hl.setAttribute('visibility', 'hidden'); return null; }
    const x = f1(DG.L + hit.k * DG.bw);
    hl.setAttribute('x', x); hl.setAttribute('visibility', 'visible');
    if(dDrag){
      const xc = f1(x + DG.bw / 2), ln = $('#dep-line'), dt = $('#dep-dot');
      if(ln){ ln.setAttribute('x1', xc); ln.setAttribute('x2', xc); dt.setAttribute('cx', xc); }
    }
    $('#depart-cap').textContent = slotText(hit.s) + (hit.s.past ? ' Esse horário já passou.' : '');
    return hit;
  };
  dc.addEventListener('keydown',e=>{
    const steps={ArrowRight:1,ArrowLeft:-1,ArrowUp:1,ArrowDown:-1,Home:0,End:0};
    if(!Object.hasOwn(steps,e.key) || !S.slots?.length || S.busy || !canEditDeparture()) return;
    e.preventDefault();
    const slots=S.slots.filter(s=>!s.past && (S.demo || s.dep>=Date.now()));
    const target=e.key==='Home'?slots[0]:e.key==='End'?slots.at(-1):
      steps[e.key]>0?slots.find(s=>s.dep>S.departMs):slots.reverse().find(s=>s.dep<S.departMs);
    if(target) setDeparture(target.dep);
  });
  chartGesture(dc,e=>{ dDrag=true; dHit=preview(e) || dHit; },preview,()=>{
    if(!dDrag) return;
    dDrag = false;
    const h = dHit; dHit = null;
    if(h && !h.s.past && h.s.dep !== S.departMs) setDeparture(h.s.dep); else if(S.trip) renderDepart();
  },()=>{ dDrag=false; dHit=null; if(S.trip) renderDepart(); });
  dc.addEventListener('pointerleave', () => { if(dDrag) return; const hl = $('#dep-hover'); if(hl) hl.setAttribute('visibility', 'hidden'); if(S.trip) renderDepart(); });

  if('ResizeObserver' in window){
    let w1 = 0, w2 = 0;
    new ResizeObserver(en => { const w = Math.round(en[0].contentRect.width); if(w && w !== w1){ w1 = w; if(S.trip){ renderRuler(); renderModels(); } } }).observe(rc);
    new ResizeObserver(en => { const w = Math.round(en[0].contentRect.width); if(w && w !== w2){ w2 = w; if(S.trip) renderDepart(); } }).observe(dc);
  }
  const mq = matchMedia('(prefers-color-scheme: dark)');
  const onTheme = () => { MapCtl.theme(); if(S.trip) renderAll(); };
  if(mq.addEventListener){ mq.addEventListener('change', onTheme); mqMobile.addEventListener('change', applyMode); }
  else if(mq.addListener){ mq.addListener(onTheme); mqMobile.addListener(applyMode); }
  let rz = null;
  window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(syncChrome, 180); });

  $('#retry').addEventListener('click', async () => {
    const b = $('#retry'); b.disabled = true; b.textContent = 'Tentando…';
    const ok = await probe();
    b.disabled = false; b.textContent = 'Tentar conectar de novo';
    if(ok) exitDemo();
  });

  /* instalar como app e funcionar sem conexão (só quando publicado em https) */
  let installEvt = null;
  /* menu: instalação, Google, ajustes e explicações ficam sempre à mão, mesmo antes de haver viagem */
  const drawer = $('#drawer');
  $('#drawer-slots').append($('#gsrc'), $('#prefs'), $('#conf'), $('#about'));
  $('#gsrc').hidden = false; $('#prefs').hidden = false;
  const installInfo = () => {
    const standalone = (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true;
    const can = !!installEvt && !standalone;
    $('#install-text').textContent = standalone ? 'O app já está instalado e aberto como aplicativo neste aparelho.'
      : location.protocol !== 'https:' ? 'Para instalar, abra o app pelo endereço https do site. Aberto como arquivo, ele não pode ser instalado.'
      : can ? 'Este site pode ser instalado como aplicativo: ganha um ícone, abre em tela cheia e pode reutilizar uma consulta aberta recente para uso sem conexão.'
      : 'No Chrome do Android, abra o menu de três pontos e escolha “Instalar app” ou “Adicionar à tela inicial”. No iPhone, use “Compartilhar” e “Adicionar à Tela de Início”. No computador, use o ícone de instalar na barra de endereço. Depois de instalar, abra o Tempo no Caminho pelo ícone na tela inicial.';
    $('#install').hidden = !can; $('#install-hint').hidden = !can;
  };
  let opener;
  const openMenu = () => { opener = document.activeElement; drawer.hidden = false; placeDiary(); $('#drawer-close').focus({preventScroll:true}); installInfo(); window.dispatchEvent(new Event('tnc-goog')); };
  const closeMenu = () => {
    if(drawer.hidden) return;
    drawer.hidden = true; placeDiary(); opener?.focus({preventScroll:true});
  };
  drawer.addEventListener('keydown',e=>{
    if(e.key!=='Tab') return;
    const items=[...drawer.querySelectorAll('a[href],button,input,textarea,select,summary,[tabindex="0"]')].filter(x=>!x.disabled && x.getClientRects().length);
    const first=items[0], last=items.at(-1);
    if(e.shiftKey && document.activeElement===first){e.preventDefault();last.focus();}
    if(!e.shiftKey && document.activeElement===last){e.preventDefault();first.focus();}
  });
  $$('[data-menu]').forEach(b => b.addEventListener('click', openMenu));
  $('#drawer-close').addEventListener('click', closeMenu);
  drawer.addEventListener('click', e => { if(e.target === drawer) closeMenu(); });
  document.addEventListener('keydown', e => { if(e.key === 'Escape' && !drawer.hidden) closeMenu(); });
  $('#install-hint').addEventListener('click', openMenu);
  installInfo();
  window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); installEvt = e; installInfo(); });
  window.addEventListener('appinstalled', () => { installEvt = null; installInfo(); Stats.each('função: app instalado'); });
  $('#install').addEventListener('click', async () => {
    if(!installEvt) return;
    installEvt.prompt();
    try{ await installEvt.userChoice; }catch(_){ /* dispensado */ }
    installEvt = null; installInfo();
  });
  try{
    if('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) navigator.serviceWorker.register('sw.js').catch(() => { /* sem service worker: o app segue normal */ });
  }catch(_){ /* ambiente sem suporte */ }
}

async function boot(){
  initUI();
  Stats.open();
  window.addEventListener('error', () => Stats.once('falha: erro de programa'));
  const live = await probe();
  if(live){
    S.live = true; await MapCtl.init(true);        /* espera o mapa: é ele que diz se o fundo do Google abriu */
    if(!S.route && !S.busy && readHash()) plan({auto: true});        /* abriu por um favorito: já mostra a viagem */
    else if(!S.route && !S.busy && !els.from.value.trim() && location.protocol === 'https:' && 'geolocation' in navigator){
      /* como nos apps de mapa, a partida começa como a sua localização; a posição só é pedida ao consultar,
         a menos que a permissão já tenha sido dada antes */
      S.pick.from = hereObj(); els.from.value = HERE_LABEL;
      try{ navigator.permissions.query({name: 'geolocation'}).then(st => { if(st.state === 'granted') locateNow().catch(() => {}); }).catch(() => {}); }catch(_){ /* sem a consulta de permissões */ }
    }
  }
  else if(!S.route && !S.busy) enterDemo();
}
/* ================= atualização do app =================
   O app instalado é esta mesma página: quando sai uma versão nova, basta recarregar, sem instalar de novo.
   O app confere sozinho ao abrir e ao voltar para a tela. Sem viagem na tela, já recarrega; com viagem, avisa no menu. */
const APP_VERSION = ((document.querySelector('meta[name="app-version"]') || {}).content || '').trim();
const Updater = (() => {
  let last = 0;
  const num = v => String(v).split('.').map(x => parseInt(x, 10) || 0);
  const newer = (a, b) => { const A = num(a), B = num(b); for(let i = 0; i < Math.max(A.length, B.length); i++){ if((A[i] || 0) !== (B[i] || 0)) return (A[i] || 0) > (B[i] || 0); } return false; };
  const page = () => location.href.split('#')[0];
  /* lê a página publicada, sem passar por cópia guardada, e compara o número da versão */
  async function check(){
    if(!/^https?:$/.test(location.protocol)) throw new Error('o app está aberto como arquivo');
    const res = await fetch(page(), {cache: 'no-store'});
    if(!res.ok) throw new Error('HTTP ' + res.status);
    const m = /<meta name="app-version" content="([^"]+)"/.exec(await res.text());
    last = Date.now();
    const latest = m ? m[1].trim() : '';
    return {latest, has: !!latest && !!APP_VERSION && newer(latest, APP_VERSION)};
  }
  async function apply(){
    try{ if('serviceWorker' in navigator){ const reg = await navigator.serviceWorker.getRegistration(); if(reg) await reg.update(); } }catch(_){ /* segue */ }
    try{ await fetch(page(), {cache: 'reload'}); }catch(_){ /* segue */ }
    location.reload();
  }
  function mark(v){
    document.body.classList.add('has-upd');
    const st = $('#upd-status'), b = $('#upd-btn');
    if(st) st.textContent = `Há uma versão nova (${v}). Toque em “Atualizar agora”; a viagem na tela será consultada de novo.`;
    if(b){ b.textContent = 'Atualizar agora'; b.dataset.ready = '1'; }
  }
  async function auto(){
    if(Date.now() - last < 20 * MIN || navigator.onLine === false) return;
    try{
      const r = await check();
      if(!r.has) return;
      const idle = !S.route && !S.draft && !S.busy && !Live.on() && !els.to.value.trim() && !document.querySelector('input:focus, textarea:focus');
      if(idle && location.hash !== '#ponto') apply(); else mark(r.latest);
    }catch(_){ /* sem rede agora: confere na próxima */ }
  }
  return {check, apply, auto, mark, newer};
})();

/* ================= acompanhamento: onde estou e o que vem pela frente =================
   Usa o GPS do aparelho, com a tela ligada. A posição é levada ao ponto mais próximo do caminho traçado;
   a hora de cada trecho à frente passa a contar a partir de agora, e não do horário planejado.
   A atualização de cada fonte segue seu próprio relógio. */
const Live = (() => {
  /* Cada viagem e cada retorno à tela têm uma geração. Uma resposta anterior não pode
     atualizar a nova viagem, nem manter o aparelho acordado depois de Parar. */
  const EVERY = {tick: 5000, traf: 5 * MIN, goog: 15 * MIN, wx: 3 * HOUR, retry: 20 * MIN,
    age: MIN, accuracy: 100};
  const deviation=createDeviation();
  let routeRequest=null, retryCount=0, meteoTask=null, weatherFailures=0, lastOpenRequest=0;
  const abortRoute=()=>{ routeRequest?.abort(); routeRequest=null; };
  function clearDeviation(){
    deviation.reset();
    abortRoute();
    retryCount=0;
    delete notes.failed;
  }
  let watch = null, timer = null, lock = null, generation = 0, positionEpoch = 0, routeEpoch = 0, working = false, polling = false;
  let last = null, vi = 0, lastShift = 0, msg = '', since = 0, resumedAt = 0;
  let due = {}, notes = {}, audio = null, sounded = new Map(), pendingProduct = null;
  // Uma reconexão só adianta produtos que falharam. Registrar a geração
  // ao iniciar o pedido cobre também o sinal recebido antes da resposta.
  let network = 0;
  const failedNetwork = new Map();
  function recordAttempt(product, started, failed, error){
    const limited = error?.retryAfterMs || [401,403,429].includes(error?.status) ||
      /HTTP (401|403|429)|limite mensal|contador indisponível|sem chave/i.test(error?.message || '');
    if(failed && !limited) failedNetwork.set(product,started);
    else failedNetwork.delete(product);
  }
  function retryConnected(){
    for(const [product,started] of failedNetwork){
      if(started===network) continue;
      due[product]=0;
      failedNetwork.delete(product);
    }
  }
  const on = () => timer !== null;
  // Longe da rota, o relógio do plano pode estar até em outro dia. Aguardar a
  // sincronização do horário de passagem antes de retomar os avisos relativos.
  let resumeClock = false;
  const tooFar = () => deviation.away();
  const etaPaused = () => on() && (!reliable() || tooFar() || resumeClock);
  const reliable = (now = Date.now()) => on() && !msg && last && last.at <= now + 5000 && now - last.at < EVERY.age &&
    last.routeId === S.routeId && document.visibilityState === 'visible';
  function setMini(html){
    const m = $('#live-mini');
    if(!m) return;
    m.hidden = !html;
    if(m.innerHTML === html) return;
    /* Uma leitura de GPS não deve tirar o foco de quem vai tocar em Parar. */
    const button = m.querySelector('#lm-stop');
    if(button && html.startsWith(stopButton)){
      while(button.nextSibling) button.nextSibling.remove();
      button.insertAdjacentHTML('afterend', html.slice(stopButton.length));
    } else m.innerHTML = html || '';
  }
  const stopButton = '<button type="button" class="lm-stop" id="lm-stop">Parar</button>';

  const soundPref = $('#prefs');
  soundPref.insertAdjacentHTML('beforeend', '<label class="pref">Sinal sonoro para riscos próximos (até 30 min)<input id="pref-sound" type="checkbox"></label>');
  const soundBox = $('#pref-sound');
  soundBox.checked = !!Prefs.get().sound;
  soundBox.addEventListener('change', () => {
    Prefs.set({sound: soundBox.checked});
    if(!soundBox.checked) silence(); else if(on()) enableSound();
  });
  function enableSound(){
    if(!soundBox.checked || audio) return;
    try{
      const Audio = window.AudioContext || window.webkitAudioContext;
      audio = new Audio();
      audio.resume().catch(() => { notes.audio = 'Som indisponível. Confira os avisos visuais.'; });
    }catch(_){ notes.audio = 'Som indisponível. Confira os avisos visuais.'; }
  }
  function silence(){
    if(audio){ audio.close().catch(() => {}); audio = null; }
    sounded.clear(); delete notes.audio;
  }
  function signal(events, now){
    if(!audio || audio.state !== 'running') return;
    // Um toque para o conjunto novo. O primeiro risco pode já ter tocado
    // e continuar no topo quando surgir outro, inclusive no mesmo trecho.
    let play = false;
    for(const [key, old] of sounded) if(old.at < now - 10 * MIN) sounded.delete(key);
    const previous = [...sounded.values()];
    for(const event of events){
      // Um código isolado, sem volume corroborado, fica visível sem gerar um novo som.
      if(event.indirect || event.at - now > 30 * MIN || (event.to != null && event.to <= now)) continue;
      // A previsão por minuto pode chegar antes da horária, que cobre
      // vários pontos. Verificar a sobreposição nos dois sentidos.
      const prior = previous.find(old => event.kind === old.kind &&
        event.end >= old.i && event.i <= old.end + 1 && event.level <= old.level &&
        (event.i !== old.i || Math.abs(event.at - old.at) < 10 * MIN));
      if(!prior) play = true;
      // Uma fonte mais fraca não deve apagar o nível mais alto já anunciado.
      sounded.set(event.kind + ':' + event.i + ':' + event.level, {kind:event.kind, i:event.i, end:event.end,
        at:prior && event.i === prior.i ? prior.at : event.at, level:event.level});
    }
    if(!play) return;
    try{
      const tone = audio.createOscillator(), gain = audio.createGain(), t = audio.currentTime;
      gain.gain.setValueAtTime(0.09, t); gain.gain.exponentialRampToValueAtTime(0.001, t + 0.42);
      tone.frequency.value = 720; tone.connect(gain); gain.connect(audio.destination); tone.start(); tone.stop(t + 0.43);
    }catch(_){ notes.audio = 'Falha no som. Confira os avisos visuais.'; }
  }
  function snap(lon, lat, R=S.route){
    const c = R.coords, n = c.length, kx = Math.cos(lat * Math.PI / 180) * 111320, ky = 110540;
    let best = null;
    const scan = (a, b) => {
      for(let j = Math.max(0, a); j < Math.min(n - 1, b); j++){
        const ax = wrapLon(c[j][0] - lon) * kx, ay = (c[j][1] - lat) * ky, dx = wrapLon(c[j + 1][0] - c[j][0]) * kx, dy = (c[j + 1][1] - c[j][1]) * ky;
        const L2 = dx * dx + dy * dy, t = L2 ? clamp(-(ax * dx + ay * dy) / L2, 0, 1) : 0, d = Math.hypot(ax + dx * t, ay + dy * t);
        if(!best || d < best.off) best = {off: d, j, t};
      }
    };
    // Verificar uma resposta sem alterar o índice de busca da viagem ativa.
    if(R!==S.route){ scan(0,n-1); return best; }
    scan(vi - 60, vi + 500);                              /* primeiro perto de onde estava */
    if(!best || best.off > 45){ best = null; scan(0, n - 1); }   /* ficou longe: olha o caminho inteiro */
    vi = best.j;
    const d = R.cumDist[best.j] + (R.cumDist[best.j + 1] - R.cumDist[best.j]) * best.t;
    const t = R.liveTiming ? Traf.tAtDist(R, d) :
      R.cumDur[best.j] + (R.cumDur[best.j + 1] - R.cumDur[best.j]) * best.t;
    const a=c[best.j], b=c[best.j+1];
    const bearing=Math.atan2(wrapLon(b[0]-a[0])*kx,(b[1]-a[1])*ky)*180/Math.PI;
    return {off: best.off, d, t, bearing};
  }
  const here = () => { let i = 0; S.samples.forEach((s, q) => { if(Math.abs(s.dist - last.sp.d) < Math.abs(S.samples[i].dist - last.sp.d)) i = q; }); return i; };
  function flags(j){
    const p = S.trip.pts[j], s = S.samples[j], out = (p.risks || []).map(r => r.label);
    if(s.pista === 'simples') out.push('pista simples');
    if(s.unpaved) out.push('sem pavimento');
    if(s.rcls === 2) out.push('serra');
    const tc = Traf.at(j);
    if(tc === 2) out.push('trânsito congestionado'); else if(tc === 1) out.push('trânsito lento');
    if(p.night || p.twilight) out.push(Journey.phase(p.solar).toLowerCase());
    if(p.local?.delta) out.push(Journey.formatLocal(p.local,true)+' no local');
    return out;
  }

  /* Examina também os trechos entre os horizontes do painel. Uma sequência contígua
     vira um único aviso por fenômeno, com novo aviso ao aumentar a gravidade. */
  function warnings(pts, first, now, panel=false){
    const active = new Map(), events = [];
    for(let i = first; i < pts.length; i++){
      const p = pts[i], road = S.samples[i], risks = (p.risks || []).slice();
      if(Traf.at(i) === 2) risks.push({kind: 'traffic', level: 2, label: 'Trânsito congestionado'});
      if(road.pista === 'simples' && !p.solid && p.klass >= 2 && !risks.some(r => r.kind === 'rain'))
        risks.push({kind: 'rain', level: 2, label: 'Chuva possível em pista simples'});
      for(const r of risks){
        const old = active.get(r.kind);
        if(r.to && r.to <= now) continue;
        if(old && old.end === i - 1 && old.level === r.level && !!old.indirect === !!r.indirect &&
           !!old.nearbyOnly === !!r.nearbyOnly){ old.end = i; continue; }
        const e = {...r, i, end: i, at: p.t};
        active.set(r.kind, e); events.push(e);
      }
    }
    const windowOf = e => e.at <= now + 30 * MIN ? 0 : e.at <= now + HOUR ? 1 : 2;
    events.sort((a, b) => windowOf(a) - windowOf(b) || b.level - a.level || a.at - b.at);
    const {alerts:short, events:minutes} = Short.report?.(now) ?? {alerts:Short.alerts(), events:[]};
    signal(minutes.concat(events), now);
    const groups = new Map();
    for(const e of events){
      if(!groups.has(e.i)) groups.set(e.i, {i:e.i, at:e.at, labels:[]});
      groups.get(e.i).labels.push(e.label);
    }
    const lines = [...groups.values()].map(e => {
      const when = e.at - now < MIN ? 'agora' : 'em ' + minText((e.at - now) / MIN);
      return e.labels.join(' · ') + ' ' + when + ', ' + perto(pts, e.i) + '.';
    });
    const info = /pendente|indisponív|sem cobertura|cobertura parcial|sem previsão/i;
    const priority = short.filter(a => !info.test(a));
    const alerts = priority.concat(lines, short.filter(a => info.test(a)));
    if(!panel) return alerts;
    const imminent = [...groups.values()].filter(e => windowOf(e) === 0).length;
    return {alerts, visible:Math.min(2, Math.max(1, priority.length + imminent))};
  }
  function offPlan(now){
    if(routeRequest) return 'Recalculando a rota…';
    if(notes.failed && now<due.replan) return 'Nova tentativa automática em '+Math.ceil((due.replan-now)/1000)+' s.';
    if(deviation.kind()==='uncertain') return 'Aguardando GPS mais preciso.';
    if(deviation.kind()==='reverse') return 'Conferindo a mudança de direção.';
    const dist=last.sp.off<1000 ? nf(Math.round(last.sp.off))+' m' : kmText(last.sp.off);
    return 'A '+dist+' da rota. Conferindo o desvio…';
  }
  function freshness(now){
    const ups = [];
    function add(name, when, age, cached){
      if(!when) return;
      const state = cached ? 'cópia guardada' : 'consulta';
      ups.push(name + ' · ' + state + ' às ' + hhmm(when) + (now < when || now - when > age ? ' (desatualizada)' : ''));
    }
    if(S.route.google && S.route.drive) add('Trânsito', S.route.liveAt || S.route.fetchedAt, EVERY.traf);
    if(S.goog && S.goog.routeId === S.routeId && S.goog.pop) add('Google', S.goog.when, EVERY.goog);
    if(!S.gOnly) add('Modelos', S.wxAt, EVERY.wx, S.wx && S.wx.cached);
    if(S.gOnly && S.wx && S.wx.fog) add('Riscos dos modelos', S.fogAt, EVERY.wx, S.wx.fog.cached);
    return ups.join(' • ');
  }
  // Na partida pelo GPS, a rota pode ter sido planejada para outro dia.
  // A duração ainda é uma estimativa útil. A intensidade por trecho deixa
  // de representar o trânsito atual e não deve gerar alertas ou sons.
  function expireTraffic(now, failed = false){
    const r = S.route;
    if(!r?.google || !r.drive || r.trafficUnavailable) return false;
    const when = r.liveAt || r.fetchedAt;
    if(!failed && !r.gErr2 && Number.isFinite(when) && now >= when && now - when < EVERY.traf &&
      (r.liveAt || Math.abs(r.dep - now) < EVERY.traf)) return false;
    r.trafficUnavailable = true;
    return true;
  }
  // Mesmo limite de seis horas do cache offline. Uma consulta combina
  // respostas independentes. Remover só as vencidas antes de gerar avisos.
  function expireModels(now){
    const fog = S.gOnly, wx = fog ? S.wx?.fog : S.wx;
    const stamp = wx?.fetchedAt ?? (fog ? S.fogAt : S.wxAt);
    const expired = at => Number.isFinite(at) && (at > now || now-at >= 6*HOUR);
    if(!wx || !expired(stamp)) return;
    const keep = group => Object.fromEntries(Object.entries(group || {}).filter(
      ([,d]) => d && !expired(d.fetchedAt ?? stamp)));
    const models = keep(wx.models), extra = keep(wx.extra?.data);
    const lag = keep(wx.lag?.data), ens = keep(wx.ens?.data);
    const age = weatherAge([models,extra,lag,ens]);
    const list = (wx.list || []).filter(m => models[m.id]);
    if(fog){
      S.wx.fog = list.length ? {...wx,models,list,...age} : null;
      S.fogAt = age.fetchedAt;
    }else{
      S.wx = age.fetchedAt ? {...wx,models,list,...age,det:null,
        extra:{data:extra,list:wx.extra.list.filter(m=>extra[m.id])},
        lag:{data:lag,n:Object.keys(lag).length},
        ens:{data:ens,list:wx.ens.list.filter(m=>ens[m.id]),
          total:Object.values(ens).reduce((n,d)=>n+d.m,0)}
      } : emptyWx();
      S.wxAt = age.fetchedAt;
      if(!S.wxAt) S.wxDay = null;
    }
    if(!age.fetchedAt) S.wx.modelsExpired = true;
    if(on()) notes.expired = 'Os dados vencidos dos modelos foram removidos.';
    // A próxima leitura de dataAge encontra apenas fontes ainda válidas ou
    // o conjunto vazio, cuja data também foi retirada.
    recompute();
    return true;
  }
  function render(){
    const box = $('#live'), btn = $('#live-btn'), now = Date.now();
    if(on() && S.trip && !S.demo && !S.draft) expireModels(now);
    btn.hidden = !S.trip || !!S.demo;
    $('#swap-btn').hidden = btn.hidden;
    btn.setAttribute('aria-pressed', String(on()));
    btn.querySelector('b').textContent = on() ? 'Parar o acompanhamento' : 'Iniciar acompanhamento';
    btn.querySelector('small').textContent = on() ? 'Mantenha o app aberto e a tela ligada' : 'Ao vivo, pelo GPS: onde você está e o que vem pela frente';
    const muted=on() && tooFar();
    if(document.body && document.body.classList.contains('live-deviation')!==muted){
      document.body.classList.toggle('live-deviation',muted);
      if(S.trip) MapCtl.paint?.();
    }
    document.body?.classList.toggle('live-pending',on() && !!S.liveWeatherPending);
    Short.render();
    if(typeof Vehicle!=='undefined') Vehicle.render();
    if(typeof Visibility !== 'undefined') Visibility.sync();
    if(typeof Lightning !== 'undefined') Lightning.sync();
    if(typeof WNChart !== 'undefined') WNChart.sync();
    const airfield = typeof Visibility !== 'undefined' && Visibility.mini?.();
    const electrical = typeof Lightning !== 'undefined' && Lightning.mini();
    box.hidden = !on() && !msg;
    if(!on()){
      box.innerHTML = msg ? '<p class="live-warn">' + esc(msg) + '</p>' : '';
      setMini(msg ? '<span class="lm-off">' + esc(msg) + '</span>' : S.trip ? '<b>' + esc($('#v-head').textContent) + '</b>' : '');
      return;
    }
    if(!reliable(now) || !S.trip){
      const age = last ? ' Última posição válida há ' + Math.max(0, Math.floor((now - last.at) / 1000)) + ' s.' : '';
      const state = msg || (!last && now - since < EVERY.age ? 'Procurando a sua posição…' : 'GPS sem sinal.');
      const line = esc(state + age + ' Estimativas em pausa.');
      box.innerHTML = '<p class="live-warn">' + line + '</p>';
      setMini(stopButton + '<span class="lm-off">' + line + '</span>');
      return;
    }
    const trip = S.trip, pts = trip.pts, first = Math.min(S.liveFrom || 0, pts.length - 1);
    const arrival = typeof Journey==='undefined' ? hhmm(trip.arr) : Journey.arrival(trip.arr,now,pts.at(-1)?.local);
    const eta = trip.arr > now ? 'Chegada prevista às ' + arrival + ', em ' + durText((trip.arr - now) / 1000) + '.' : 'Perto da chegada prevista.';
    // O ponto da previsão pode estar vários quilômetros antes ou depois
    // do GPS. Só a distância projetada na rota indica o progresso atual.
    const closest = here(), metres = last.sp.d, total = S.route.dist;
    const place = Math.abs(S.samples[closest].dist - metres) <= 5000 ? nearName(closest) : '';
    const progressText = total < 1000
      ? nf(Math.round(metres)) + ' m de ' + nf(Math.round(total)) + ' m'
      : 'km ' + nf(metres / 1000, total < 10000 ? 1 : 0) + ' de ' + nf(total / 1000, total < 10000 ? 1 : 0);
    const position = '<strong>Agora:</strong> ' +
      (place ? 'perto de ' + esc(place) + ', ' : '') + progressText + '.';
    if(etaPaused()){
      const message = tooFar() ? offPlan(now)+' Horários e previsões em pausa.' : 'Atualizando os horários da viagem.';
      const line = esc([message,notes.failed].filter(Boolean).join(' '));
      box.innerHTML = '<p class="live-warn">' + line + '</p>';
      setMini(stopButton + '<span class="lm-off">' + line + '</span>');
      return;
    }
    const hereText = position + ' ' + eta;
    let h = '<p class="live-now">' + hereText + '</p>';
    if(S.liveWeatherPending){
      const line = esc(notes.forecast || 'Rota atualizada. Buscando a previsão do novo caminho…');
      box.innerHTML = h+'<p class="live-warn">'+line+'</p>';
      setMini(stopButton + hereText + '<span class="lm-off">'+line+'</span>');
      return;
    }
    if(S.mode === 'moto') h += '<p class="live-calm">Moto com rota e tempo de carro.</p>';
    const {alerts, visible} = warnings(pts, first, now, true);
    const old = (stamp, maxAge) => stamp != null && (now < stamp || now - stamp > maxAge);
    const stale = S.wx && (S.wx.cached || S.wx.fog?.cached || old(S.gOnly ? S.fogAt : S.wxAt, EVERY.wx)) ||
      (S.goog?.pop && S.goog.routeId === S.routeId && old(S.goog.when, EVERY.goog));
    const partial = pts.slice(first).some(p => p.partial || p.pop == null);
    const caution = [(S.wx?.progressive || S.goog?.progressive) && 'Previsão inicial. Completando a consulta.',
      S.wx?.coreOnly && 'Previsão dos modelos principais. Consulta reduzida para poupar a cota.',
      typeof Availability !== 'undefined' ? Availability.live(trip, now) : partial && 'Cobertura parcial.', stale && 'Dados antigos. Confira os horários.',
      S.route.trafficUnavailable && 'Chegada estimada sem trânsito atualizado.'].filter(Boolean).join(' ');
    if(alerts.length){
      h += alerts.slice(0, visible).map(a => '<p class="live-alert">' + Short.formatAlert(a) + '</p>').join('');
      if(alerts.length > visible) h += '<details><summary>Mais avisos (' + (alerts.length - visible) + ')</summary>' +
        alerts.slice(visible).map(a => '<p>' + Short.formatAlert(a) + '</p>').join('') + '</details>';
    } else if(!caution && !electrical && !airfield && !notes.expired && !notes.wx && !notes.goog && !notes.reserve && !notes.traf)
      h += '<p class="live-calm">Nenhum risco detectado nos dados disponíveis.</p>';
    if(caution) h += '<p class="live-warn">' + esc(caution) + '</p>';
    if(typeof Availability !== 'undefined' && partial){
      const availability = Availability.summary(trip, now);
      if(availability) h += '<p class="live-calm">' + esc(availability) + '</p>';
    }
    const rows = [];
    function row(label, j){
      const p = pts[j], fl = flags(j);
      rows.push('<li><span>' + esc(label) + '</span><div><b>' + esc(rainSummary(p)) + '</b><small>' +
        esc(cap(perto(pts, j))) + (fl.length ? ' • ' + esc(fl.join(' • ')) : '') + '</small></div></li>');
    }
    for(const m of (S.routeMode === 'car' ? [10, 30, 60] : [5, 15, 30])){
      const target = now + m * MIN;
      if(target > trip.arr) break;
      let j = first;
      for(let q = first + 1; q < pts.length; q++) if(Math.abs(pts[q].t - target) < Math.abs(pts[j].t - target)) j = q;
      row('em ' + m + ' min', j);
    }
    if(!rows.length) row('chegada', pts.length - 1);
    h += '<ul>' + rows.join('') + '</ul>';
    const ups = freshness(now);
    if(ups) h += '<p class="live-calm">' + esc(ups) + '</p>';
    if(notes.route && now - due.replan >= 3 * MIN) delete notes.route;
    const status = Object.values(notes).filter(Boolean).join(' ');
    if(status) h += '<p class="live-calm">' + esc(status) + '</p>';
    const rest = alerts.length > visible ? ' (+' + (alerts.length - visible) + ')' : '';
    setMini(stopButton + hereText +
      (airfield ? '<span class="lm-off">' + esc(airfield) + '</span>' : '') +
      (electrical ? '<span class="lm-off">' + esc(electrical) + '</span>' : '') +
      (alerts.length ? '<span class="lm-alert">' + alerts.slice(0, visible).map(a => Short.formatAlert(a)).join(' ') + esc(rest) + '</span>' : '') +
      [caution, status].filter(Boolean).map(s => '<span class="lm-off">' + esc(s) + '</span>').join(''));
    if(box.innerHTML !== h){
      const details = box.querySelector('details'), expanded = details && details.open;
      box.innerHTML = h;
      if(expanded && box.querySelector('details')) box.querySelector('details').open = true;
    }
  }
  /* O índice inicial só inclui o ponto atual (dentro do erro de arredondamento) e o
     futuro. O índice de leitura no mapa continua sendo o ponto mais próximo. */
  function progress(){
    const d = last.sp.d, old = S.liveFrom || 0;
    let i = here();
    if(S.samples[i].dist < d - 1 && i < S.samples.length - 1) i++;
    S.liveFrom = i;
    S.liveDistance = d;
    return old !== i;
  }
  /* Interromper a validade dos pedidos, sem desativar o watchPosition.
     A volta do sinal não pode tornar válida uma resposta da posição anterior. */
  function interruptPosition(){
    positionEpoch++;
    cancelForecast();
    if(pendingProduct){ due[pendingProduct] = 0; pendingProduct = null; }
    working = polling = false;
  }
  function unavailable(message){
    interruptPosition();
    // Um erro transitório e a posição seguinte podem chegar na mesma fila
    // de eventos. Tolera até 1,5 s de entrega, sem aceitar leituras anteriores
    // ao início da escuta, nem repetir o ponto que precedeu a perda do sinal.
    if(!msg) resumedAt = Math.max(resumedAt, Date.now()-1500);
    msg = message;
    clearDeviation();
    MapCtl.meOff();
    render();
  }
  function setClock(ms){
    const d = new Date(ms);
    S.liveDepart = ms;
    if(S.pendingWhen) return;
    els.date.value = isoLocal(ms); els.time.value = pad2(d.getHours()) + ':' + pad2(d.getMinutes());
    S.when = {ms, date:els.date.value, time:els.time.value};
  }
  function align(force){
    if(!reliable() || tooFar() || !S.route || !S.trip || S.busy) return;
    const now = Date.now(), moved = progress();
    const departure = now - last.sp.t * 1000 * (1 + S.slack);
    const gap = Math.abs(departure - S.departMs);
    const offset = S.samples[S.liveFrom].t * 1000 * (1 + S.slack);
    const newHour = Math.floor((departure + offset) / HOUR) !== Math.floor((S.departMs + offset) / HOUR);
    const shift = resumeClock || force || newHour || (gap > 90000 && (now - lastShift >= MIN || gap > 5 * MIN));
    if(shift){
      setClock(departure); lastShift = now; resumeClock = false;
      // tick verifica a cobertura e respeita o prazo de nova tentativa
      // mesmo quando o GPS precisa ajustar o relógio várias vezes.
    }
    if(moved || shift || S.trip.first !== S.liveFrom) recompute();
    const i = here();
    if(i !== S.scrub) setScrub(i, {pan: false});
  }
  function fix(pos){
    if(!S.route || !S.trip || !on() || document.visibilityState !== 'visible') return;
    const {longitude: lon, latitude: lat, accuracy: acc} = pos.coords;
    const at = pos.timestamp, now = Date.now();
    if(resumedAt > now + 5000) resumedAt = now;
    if(!Number.isFinite(at) || at < resumedAt || now - at >= EVERY.age || at > now + 5000){
      if(!reliable(now)) unavailable('GPS sem sinal.');
      return;
    }
    if(last && last.at <= now + 5000 && (at < last.at || (at===last.at && !msg))) return;
    if(msg && last && at === last.at && lon === last.lon && lat === last.lat) return;
    if(![lon, lat, acc].every(Number.isFinite) || Math.abs(lon) > 180 || Math.abs(lat) > 90 || acc < 0 || acc > EVERY.accuracy){
      unavailable('GPS impreciso. Aguarde uma leitura com até ' + EVERY.accuracy + ' m de incerteza.');
      return;
    }
    const first = !reliable(now), sp = snap(lon, lat);
    if(last && last.at > now + 5000){
      // O relógio foi atrasado. Uma coleta ou tentativa agora no futuro
      // não pode adiar por horas a próxima consulta da viagem.
      due = {traf:0, goog:0, wx:0, reserve:0, replan:0};
      clearDeviation();
    }
    const wasAway=tooFar();
    if(first) deviation.reset();
    last = {lon, lat, acc, sp, at, received: now, routeId: S.routeId, heading:pos.coords.heading, speed:pos.coords.speed};
    deviation.update(last);
    if(wasAway!==tooFar() || first && !msg){
      routeEpoch++;
      interruptPosition();
      if(!tooFar()){
        abortRoute();
        retryCount=0; delete notes.failed;
      }else Short.stop();
    }
    lastFix = {lon, lat, acc, at}; msg = '';
    const returning = resumeClock && !tooFar();
    if(tooFar() || (first && S.busy)) resumeClock = true;
    MapCtl.me(lon, lat, first, last);
    const expired = expireTraffic(now);
    align(first || expired); render();
    // Um fix confiável dispara a consulta. O timer serve também para
    // recuperar a rede, sem transformar uma leitura isolada em desvio.
    if(first || returning || deviation.confirmed() || S.liveWeatherPending && !meteoTask) tick();
  }
  async function replanFromHere(valid){
    if(!valid() || S.busy || routeRequest) return;
    const oldId=S.routeId, departure=Date.now();
    // Fora da rota a projeção do GPS pode saltar para uma rua adiante.
    // Só remover passagens já alcançadas no último avanço sobre o traçado.
    const dist=S.liveDistance ?? 0, ahead=d=>d==null || d>dist;
    const vias=(S.vias||[]).filter((p,k)=>ahead(S.viaDist?.[k]));
    const pins=(S.pins||[]).filter(p=>ahead(p.d));
    const task=new AbortController(), started=network;
    routeRequest=task;
    // A pessoa pode ter entrado em outra rua enquanto o serviço respondia.
    const current=route=>!task.signal.aborted && valid() && (!route ||
      (Date.now()-last.at<10000 && snap(last.lon,last.lat,route)?.off<Math.max(50,last.acc*2)));
    delete notes.route; delete notes.failed;
    render();
    try{
      await plan({keep:true, live:true, pins, vias, departure, signal:task.signal, valid:current,
        from:Object.assign(hereObj(),lastFix)});
    }finally{
      if(routeRequest===task) routeRequest=null;
      if(S.routeId===oldId && current()){
        recordAttempt('replan',started,true);
        // Só falhas consecutivas entram em recuo, sem teto de tentativas.
        due.replan=Date.now()+Math.min(60000,5000*2**Math.min(4,retryCount++));
        notes.failed='Recálculo sem sucesso. O mapa mantém a rota anterior.';
      }
      if(on() && !tooFar() && resumeClock) align(true);
      render();
    }
  }

  // Uma nova rota passa a valer antes da meteorologia. Cada resposta
  // só pode preencher as amostras que deram origem à consulta.
  function cancelForecast(){
    meteoTask?.abort();
    meteoTask=null;
    if(S.wx?.progressive || S.goog?.progressive) S.liveWeatherPending=true;
  }
  async function startForecast(enrich=false){
    if(meteoTask || !on() || etaPaused() || (!enrich && !S.liveWeatherPending)) return;
    const rid=S.routeId, samples=S.samples, route=S.route, dep=readDepart(), k=1+S.slack;
    const task=meteoTask=new AbortController(), signal=task.signal, started=network;
    const current=()=>meteoTask===task && !signal.aborted && on() && !etaPaused() &&
      S.routeId===rid && S.samples===samples;
    const usable=g=>g?.pop && Goog.allowed() && Goog.fresh(g);
    function apply(g,wx,only){
      if(!current() || (only && !usable(g))) return;
      S.goog=usable(g) ? g : null;
      S.wx=wx; S.wxAt=only ? null : wx.fetchedAt || Date.now();
      S.gOnly=only; S.wxDay=startOfDay(dep);
      S.liveWeatherPending=false;
      delete notes.forecast;
      delete notes.expired;
      recompute();
    }
    let G=enrich ? S.goog : null;
    try{
      if(!enrich && primGoogle()){
        try{
          G=await Goog.build({rid,samples,dep,arr:dep+route.dur*k*1000},
            {from:0,signal,valid:current,onPartial:g=>apply(g,emptyWx(),true)});
        }catch(_){ if(current()) notes.goog='Previsão do Google indisponível. Consultando os outros modelos.'; }
      }
      if(!current()) return;
      if(!enrich && usable(G) && Goog.covers(G,samples,dep,k)){
        apply(G,emptyWx(),true);
        fogRefresh();
      }else{
        const now=Date.now(), quick=!enrich && lastOpenRequest>0 && now-lastOpenRequest<MIN;
        lastOpenRequest=now;
        const wx=await loadWeather(samples,dep,route.dur,{live:true,quick,signal,valid:current,
          onPartial:enrich ? undefined : part=>apply(G,part,false)});
        if(!current() || !wx) return;
        apply(G,wx,false);
        // Uma só tentativa de completar a consulta após estabilizar a rota.
        due.enrich=wx.coreOnly && !enrich ? Date.now()+MIN : 0;
        if(!enrich && !primGoogle()) googRefresh();
      }
      weatherFailures=0;
      failedNetwork.delete('forecast');
      Conf.record(S.trip);
    }catch(e){
      if(!current() || enrich) return;
      if(usable(G)){
        apply(G,emptyWx(),true);
        notes.reserve='Previsão disponível em parte da viagem. Tentaremos completar os trechos em falta.';
        recordAttempt('reserve',started,true,e);
        due.reserve=Date.now()+Math.max(MIN,e?.retryAfterMs||0);
      }else{
        S.liveWeatherPending=true;
        recordAttempt('forecast',started,true,e);
        due.forecast=Date.now()+Math.max(e?.retryAfterMs||0,Math.min(120000,15000*2**Math.min(3,weatherFailures++)));
        notes.forecast='Nova rota sem previsão. Tentaremos novamente de forma automática.';
      }
    }finally{
      if(meteoTask===task){
        meteoTask=null;
        if(S.wx?.progressive || S.goog?.progressive) S.liveWeatherPending=true;
        render();
      }
    }
  }

  /* Um relógio para as tentativas, outro para a idade verdadeira de cada produto.
     Falhas de rede, resposta em cache e recusa por cota não avançam a data dos dados. */
  async function tick(){
    if(!on() || document.visibilityState !== 'visible') return;
    const now = Date.now(), token = generation, rid = S.routeId;
    if(last && !msg && (now - last.at >= EVERY.age || last.at > now + 5000)) unavailable('GPS sem sinal.');
    const epoch = positionEpoch;
    const samePositionSession = () => generation === token && positionEpoch === epoch;
    const current = () => on() && samePositionSession() && S.routeId === rid;
    const positioned = () => current() && reliable();
    const valid = () => positioned() && !etaPaused();
    // Uma resposta descartada por perda do GPS não conta como atualização.
    // Uma falha real do provedor preserva o intervalo de novas tentativas.
    async function update(product, delay, run){
      const started = network;
      pendingProduct = product;
      due[product] = Date.now() + delay;
      try{
        const result = await run();
        if(valid()){
          const models = product === 'wx' || product === 'reserve';
          const cached = S.gOnly ? S.wx?.fog?.cached : S.wx?.cached;
          recordAttempt(product,started,models && (!result || cached));
        }
        return result;
      }catch(e){
        if(valid()) recordAttempt(product,started,true,e);
        throw e;
      }
      finally{
        if(samePositionSession()){
          pendingProduct = null;
          if(!valid()) due[product] = 0;
        }
      }
    }
    const probeAge = EVERY.age * 2 / 3;
    if(!polling && (now - (last?.at ?? since) >= probeAge || (last?.at ?? since) > now + 5000) && navigator.geolocation?.getCurrentPosition){
      /* watchPosition pode ficar silencioso em uma parada. Exigir nova leitura. */
      polling = true;
      const previous = last;
      try{
        navigator.geolocation.getCurrentPosition(p => {
          if(current()){ polling = false; fix(p); }
        }, e => {
          if(current()){ polling = false; if(last === previous) fail(e); }
        }, {enableHighAccuracy: true, maximumAge: 0, timeout: 15000});
      }catch(e){ polling = false; fail(e); }
    }
    if(positioned() && !etaPaused() && !S.busy && S.trip && expireTraffic(now)) recompute();
    render();
    if(!positioned() || working || S.busy || !S.trip) return;
    working = true;
    try{
      retryConnected();
      align(false);
      /* Duração no relógio da aplicação. O relógio do GPS confirma que recebemos
         posições distintas e recentes. Nunca deduzir movimento de um único ponto. */
      const road = routeEpoch;
      if(deviation.confirmed() && now>=due.replan && now-last.at<10000){
        await replanFromHere(() => positioned() && routeEpoch===road && deviation.confirmed());
        return;
      }
      if(!valid()) return;
      if(S.liveWeatherPending){
        if(!meteoTask && now>=(due.forecast||0)) startForecast();
        return;
      }
      Short.refresh(S.liveFrom || 0, valid);
      if(meteoTask) return;
      if(due.enrich && now>=due.enrich && S.wx?.coreOnly){
        due.enrich=0;
        startForecast(true);
        return;
      }
      if(S.route.google && S.route.drive && now >= due.traf){
        try{
          const sameRoad = () => valid() && routeEpoch === road;
          const r = await update('traf', EVERY.traf, () => Traf.live({lat: last.lat, lon: last.lon}, last.sp.d, sameRoad));
          if(!sameRoad()){ if(current()) due.traf = 0; return; }
          if(r === 'replan'){
            notes.traf = 'O trânsito consultado corresponde a outro caminho. Mantida a rota escolhida.';
            if(expireTraffic(Date.now(), true)) recompute();
          }
          if(r === 'same'){ last.sp = snap(last.lon, last.lat); delete notes.traf; align(true); }
        }catch(_){
          if(valid()){
            notes.traf = 'Falha ao consultar o trânsito às ' + hhmm(now) + '.';
            if(expireTraffic(Date.now(), true)) recompute();
          }
        }
      }
      if(!valid()) return;
      if(Goog.getKey() && Goog.allowed() && now >= due.goog){
        try{
          const g = await update('goog', EVERY.goog, () => Goog.load({from: S.liveFrom || 0, force: true, valid}));
          if(!valid()) return;
          if(g?.pop) delete notes.goog;
          else notes.goog = 'Previsão do Google sem cobertura para o horário consultado.';
          // O Google também pode ter substituído os dados por uma indicação
          // de falta de cobertura. Não mantenha no painel os valores anteriores.
          if(g && S.trip) recompute();
        }catch(_){ if(valid()) notes.goog = 'Falha ao consultar a previsão do Google às ' + hhmm(now) + '.'; }
      }
      if(!valid()) return;
      const coverage = S.goog && {...S.goog, from: Math.max(S.goog.from || 0, S.liveFrom || 0)};
      if(!S.gOnly || Goog.covers(coverage, S.samples, S.departMs, 1 + S.slack)) delete notes.reserve;
      else if(now >= (due.reserve || 0)){
        let loaded = false;
        try{ loaded = await update('reserve', EVERY.retry, () => needModels(valid)); }
        catch(_){ /* a previsão do Google continua disponível nos trechos cobertos */ }
        if(!valid()) return;
        if(loaded){
          delete notes.reserve;
          if(!S.wx?.cached){ delete notes.wx; delete notes.expired; }
        }
        else notes.reserve = 'O Google não cobre toda a viagem e a previsão de reserva está indisponível. Nova tentativa em 20 min.';
      }
      const fog = S.gOnly, when = fog ? (S.wx && S.wx.fog && S.fogAt) : S.wxAt;
      /* Uma consulta inicial de neblina ainda pendente não é falha de atualização. */
      const repair = !fog && now >= due.wx && typeof Availability !== 'undefined' && Availability.needsRefresh(S.trip, now);
      const uncovered = fog ? !wxCovers(S.wx?.fog, S.departMs, S.route.dur) : !wxOk() || repair;
      const cached = fog ? S.wx?.fog?.cached : S.wx?.cached;
      if(now >= due.wx && (!fog || !fogBusy) && (cached || notes.expired || !when || now < when || now - when >= EVERY.wx || uncovered)){
        let updated = false;
        try{ updated = await update('wx', EVERY.retry, () => fog ? fogRefresh(true, valid) : refreshWeather(valid, repair)); }catch(_){ /* preserva a hora da última coleta */ }
        if(!valid()) return;
        const data = fog ? S.wx.fog : S.wx;
        if(updated && data && !data.cached){ delete notes.wx; delete notes.expired; }
        else notes.wx = 'Sem novos dados dos modelos na tentativa das ' + hhmm(now) + '. Nova tentativa em 20 min.';
      }
    } finally {
      if(samePositionSession()){
        working = false;
        if(resumeClock && !tooFar()) align(true);
        render();
      }
    }
  }
  function fail(e){
    if(e && e.code === 1){
      lastFix = null;
      msg = 'GPS sem permissão. Libere a localização nas configurações do navegador.';
      stop(true);
    } else unavailable('GPS sem sinal.');
  }
  async function keepAwake(token){
    if(!navigator.wakeLock || document.visibilityState !== 'visible') return;
    try{
      const candidate = await navigator.wakeLock.request('screen');
      if(token !== generation || !on() || document.visibilityState !== 'visible') await candidate.release();
      else lock = candidate;
    }catch(_){ /* a tela pode apagar */ }
  }
  function suspend(){
    interruptPosition();
    generation++;
    clearDeviation();
    if(watch != null){ navigator.geolocation.clearWatch(watch); watch = null; }
    if(lock){ lock.release().catch(() => {}); lock = null; }
    MapCtl.meOff();
  }
  function listen(){
    const token = generation;
    resumedAt = since = Date.now();
    try{
      watch = navigator.geolocation.watchPosition(p => {
        if(token === generation) fix(p);
      }, e => { if(token === generation) fail(e); }, {enableHighAccuracy: true, maximumAge: 0, timeout: 30000});
    }catch(e){
      msg = 'GPS indisponível. Confira a permissão de localização do navegador.';
      stop(true);
      return;
    }
    keepAwake(token);
  }
  function start(){
    if(on() || !S.trip || S.demo) return;
    if(typeof WNChart!=='undefined') WNChart.show(false);
    if(!navigator.geolocation || window.isSecureContext === false){
      msg = 'O GPS exige um navegador compatível e uma conexão segura (https).'; render(); return;
    }
    msg = ''; notes = {}; last = null; vi = lastShift = 0; clearDeviation();
    failedNetwork.clear();
    S.liveFrom = 0; S.liveDistance = null;
    Stats.each('função: acompanhamento');
    const weather = S.goog && S.goog.routeId === S.routeId && S.goog.pop && S.goog.when;
    due = {traf: 0, goog: weather && weather <= Date.now() ? weather + EVERY.goog : 0, wx: 0, replan: 0};
    timer = setInterval(tick, EVERY.tick);
    MapCtl.camera?.(true);
    enableSound(); listen();
    if(isMobile()) setSheet('mini');
    render();
  }
  function stop(keepMsg){
    suspend(); MapCtl.camera?.(false);
    if(timer != null){ clearInterval(timer); timer = null; }
    Short.stop(); silence();
    if(!keepMsg) msg = '';
    last = null; resumeClock = false; S.liveFrom = 0; S.liveDistance = null; S.liveDepart = null;
    if(S.trip && S.trip.first && !S.busy) recompute();
    render();
  }
  window.addEventListener?.('online', () => {
    if(!on()) return;
    network++;
    if(reliable() && !working && !S.busy) tick();
  });
  document.addEventListener('visibilitychange', () => {
    if(!on()) return;
    suspend();
    msg = 'GPS sem sinal. Aguardando nova posição.';
    if(document.visibilityState === 'visible') listen();
    render();
  });
  function rebase(){
    vi = lastShift = 0;
    cancelForecast();
    clearDeviation();
    failedNetwork.clear();
    due.replan=Date.now()+8000;
    due.enrich=due.forecast=weatherFailures=0;
    due.traf = Date.now() + EVERY.traf; due.goog = Date.now() + EVERY.goog; due.wx = due.reserve = 0;
    notes = {route: 'Rota refeita a partir da sua posição às ' + hhmm(Date.now()) + '.'};
    sounded.clear(); polling = false;
    S.liveFrom = 0; S.liveDistance = null;
    if(last && S.route){
      last.routeId = S.routeId;
      last.sp = snap(last.lon, last.lat);
      deviation.update(last);
      resumeClock = tooFar() || !reliable();
      if(!resumeClock){
        progress();
        // O carro pode ter avançado enquanto a rota e a previsão eram carregadas.
        lastShift = Date.now();
        setClock(lastShift - last.sp.t * 1000 * (1 + S.slack));
      }
    }
    if(S.trip) recompute();
    if(S.liveWeatherPending && !etaPaused()) startForecast();
  }
  const _every = o => {
    Object.assign(EVERY, o);
    if(on()){
      clearInterval(timer); timer = setInterval(tick, EVERY.tick);
      if(o.traf) due.traf = Math.min(due.traf, Date.now() + EVERY.traf);
      if(o.goog) due.goog = Math.min(due.goog, Date.now() + EVERY.goog);
    }
  };
  return {on, hasFix: () => !!reliable(), etaPaused, start, stop, render, rebase, expireModels, _every, toggle: () => (on() ? stop() : start())};
})();

/* acesso para testes e diagnóstico */
window.__tempoNoCaminho = {get S(){ return S; }, editPoint, Solar, Journey, TripCheck, Conf, Calib, Goog, Traf, Live, Short, WeatherNext, WNChart, Radar, Lightning, Nearby, Budget, detMembers, MapCtl, Pins, Updater, GMap, Relevo, Terrain, Stats};

if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();

})();
