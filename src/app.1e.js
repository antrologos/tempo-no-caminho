
/* Previsão por hora. A Weather API não informa qual modelo produziu cada campo. */
API.google = 'https://weather.googleapis.com/v1/forecast/hours:lookup';
const Goog = (() => {
  /* O Google entrega 24 horas por chamada e por ponto, até 10 dias. O app vai até 7 dias e usa menos pontos
     quanto mais distante a viagem, para cada consulta ficar em torno de 50 chamadas no máximo. */
  const KEY = 'tnc-gkey', MAXH = 168, DAYS = 7;
  const getKey = () => { try{ return localStorage.getItem(KEY) || ''; }catch(_){ return ''; } };
  function setKey(k){
    const changed = k !== getKey();
    try{ if(k) localStorage.setItem(KEY, k); else localStorage.removeItem(KEY); }
    catch(_){ return false; }
    if(getKey() !== k) return false;
    if(changed){
      try{ localStorage.removeItem('tnc-gmap-v1'); }catch(_){}
      Short.stop(); expire(true);
    }
    return true;
  }
  const allowed = () => !S.demo && !!getKey() && GMap.ok();
  const FREE = 10000;
  const USES = {eco: {stop: 9000, full: false}, full30: {stop: 30000, full: true}, full100: {stop: 100000, full: true}};
  const use = () => USES[Prefs.get().guse] || USES.eco;
  /* As cotas da conta são compartilhadas. Só é possível estimar o uso deste navegador.
     Horas e alertas compartilham Essentials. Minutos usam Pro. Contar cada página antes do envio. */
  const month = () => new Date().toISOString().slice(0, 7);
  const counters = {hours: 'tnc-guso', official: 'tnc-galert', rain: 'tnc-gminute'};
  const count = name => {
    const rec = JSON.parse(localStorage.getItem(counters[name]));
    if(!rec || rec.m !== month()) return 0;
    if(!Number.isSafeInteger(rec.n) || rec.n < 0) throw new Error('contador indisponível');
    return rec.n;
  };
  const usage = name => {
    try{ return name ? count(name) : count('hours') + count('official'); }
    catch(_){ return null; }
  };
  async function request(name, url, signal){
    if(signal?.aborted) throw new Error('consulta cancelada');
    if(!getKey()) throw new Error('sem chave');
    const used = usage(name === 'rain' ? 'rain' : undefined);
    if(used == null) throw new Error('contador indisponível');
    const cap = name === 'rain' ? 4500 : name === 'official' ? 9000 : use().stop;
    if(used >= cap) throw new Error('limite mensal deste aparelho atingido');
    try{ localStorage.setItem(counters[name], JSON.stringify({m: month(), n: count(name) + 1})); }
    catch(_){ throw new Error('contador indisponível'); }
    const controller = new AbortController(), cancel = () => controller.abort();
    const timer = setTimeout(cancel, 20000);
    if(signal) signal.addEventListener('abort', cancel, {once: true});
    try{
      const res = await fetch(url, {cache: 'no-store', redirect: 'error', signal: controller.signal});
      if(!res.ok) throw new Error('HTTP ' + res.status);
      return await res.json();
    } catch(e){
      /* Nunca repassar uma URL de requisição, nem mensagens do provedor contendo a chave. */
      throw new Error(/^HTTP [0-9]{3}$/.test(e.message) ? e.message : 'Google indisponível');
    } finally {
      clearTimeout(timer);
      if(signal) signal.removeEventListener('abort', cancel);
    }
  }
  let generation = 0, sourceVersion = 0;
  const fresh = g => !!g && (g.sourceVersion == null || g.sourceVersion === sourceVersion) &&
    Number.isFinite(g.when) && Date.now() >= g.when && Date.now() - g.when < HOUR;
  /* Vencimento inclusive com o app parado. Ao voltar de uma aba suspensa, revalidar antes de exibir. */
  function expire(force = false){
    if(force){ generation++; sourceVersion++; }
    let redraw = false;
    const stale = g => g && g.pop && (force || !fresh(g) || !allowed());
    for(const alt of S.alts || []){
      if(stale(alt.bundle?.goog)){ alt.bundle = null; alt.stat = null; redraw = true; }
    }
    if(stale(S.goog)){
      S.goog = null; S.pAnyNow = null; redraw = true;
      if(S.alts?.[S.alt]) S.alts[S.alt].stat = null;
    }
    if(redraw && S.trip && S.route && !S.demo){
      recompute();
    }
    if(S.gOnly && !S.goog && !force && !document.hidden && S.trip && !S.busy) needModels();
  }
  document.addEventListener('visibilitychange', () => { if(!document.hidden) expire(); });
  window.addEventListener('pageshow', () => expire());
  window.addEventListener('storage', e => { if(e.key === KEY || !e.key) expire(true); });
  // O fuso tem de vir explícito. O relógio do aparelho pode estar em outro país.
  const instant = s => typeof s === 'string' && /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)$/.test(s) ? Date.parse(s) : NaN;
  function start(h){
    const a = instant(h?.interval?.startTime);
    return instant(h?.interval?.endTime) === a + HOUR ? a : NaN;
  }
  const globalError = e => /HTTP (401|403|429)|limite mensal|contador indisponível|sem chave/.test(e.message);
  async function fetchPoint(lat, lon, hours, key, valid, signal, firstPage){
    const out = [], seen = new Set();
    let token = '', pages = 0;
    do{
      const u = `${API.google}?key=${encodeURIComponent(key)}&location.latitude=${lat.toFixed(4)}&location.longitude=${lon.toFixed(4)}&hours=${hours}&pageSize=24` +
        (token ? '&pageToken=' + encodeURIComponent(token) : '');
      if(key !== getKey() || (valid && !valid())) throw new Error('consulta cancelada');
      let j;
      try{
        j = await request('hours', u, signal);
        if(!Array.isArray(j?.forecastHours)) throw new Error('resposta fora do formato');
      }catch(e){
        if(!out.length || globalError(e)) throw e;
        break; // manter horas já obtidas, sem preencher lacunas da página perdida
      }
      out.push(...j.forecastHours);
      if(!pages && firstPage) firstPage(j.forecastHours);
      token = j.nextPageToken || ''; pages++;
      if(seen.has(token)) break;
      seen.add(token);
    }while(token && out.length < hours && pages < 8);
    return out;
  }
  /* uma consulta pequena, só para saber se a chave funciona */
  async function test(){
    const key = getKey();
    if(!key) throw new Error('sem chave');
    const s = (S.samples && S.samples[0]) || {lat: -22.9035, lon: -43.2096};
    const r = await fetchPoint(s.lat, s.lon, 1, key);
    if(key !== getKey()) throw new Error('consulta cancelada');
    if(!r.some(h => Number.isFinite(start(h)))) throw new Error('resposta sem horários');
    return true;
  }
  /* Monta a previsão horária do Google para um conjunto de trechos (ctx: samples, dep, arr, rid), de agora até
     6 horas depois da chegada, no máximo 7 dias. Em 7 a 17 pontos do trajeto, ou em todos, no uso completo.
     opt.from: no acompanhamento, só os trechos à frente; opt.reuse: uma previsão recente que ainda serve. */
  async function build(ctx, opt = {}){
    const key = getKey(), version = sourceVersion, now = Date.now(), H0 = Math.floor(now / HOUR) * HOUR, rid = ctx.rid;
    const valid = () => !opt.signal?.aborted && version === sourceVersion && (!opt.valid || opt.valid());
    if(!valid()) return null;
    if(!allowed()) return {routeId: rid, skip: 'mapa'};
    if(ctx.arr < now) return {routeId: rid, skip: 'passada'};
    const need = Math.ceil((ctx.arr - H0) / HOUR) + (opt.from != null ? 2 : 6);
    if(ctx.arr >= H0 + MAXH * HOUR) return {routeId: rid, skip: 'longe'};
    /* como fonte principal, o Google também alimenta o gráfico dos outros horários de saída: cobre até o fim do dia da partida */
    const endDay = new Date(ctx.dep).setHours(24, 0, 0, 0) + (ctx.arr - ctx.dep);
    const hours = Math.min(MAXH, opt.from == null && primGoogle() ? Math.max(need, Math.ceil((endDay - H0) / HOUR) + 1) : need);
    const R = opt.reuse;
    if(R && R.pop && !R.partial && R.routeId === rid && R.t0 + R.hours * HOUR >= H0 + hours * HOUR && (R.from || 0) <= (opt.from || 0) && fresh(R) && R.full === use().full && now - R.when < 30 * MIN) return R;
    const samples = ctx.samples, N = samples.length, i0 = clamp(opt.from || 0, 0, N - 1), M = N - i0, pages = Math.ceil(hours / 24), U = use(), u0 = usage('hours');
    const nPts = Math.min(M, U.full ? Math.max(7, Math.floor(240 / pages)) : clamp(Math.floor(48 / pages), 7, 17)), idx = [];
    for(let q = 0; q < nPts; q++){ const i = i0 + Math.round(q * (M - 1) / Math.max(1, nPts - 1)); if(idx[idx.length - 1] !== i) idx.push(i); }
    if(usage() == null) throw new Error('contador indisponível');
    if(usage() + idx.length * pages > U.stop) throw new Error('o app atingiu o limite mensal que ele mesmo adota para o Google; volta no mês que vem');
    // Preserve todos os índices previstos. Comprimir uma série incompleta
    // deslocaria os dados já recebidos para centenas de km à frente.
    const res = Array.from(idx, () => []);
    const meta = {rid, version, i0, now, hours, idx, u0, full:U.full};
    let next = 0, failed = null, previewed = false;
    const preview = (q, page) => {
      if(!valid() || failed || !allowed() || getKey() !== key) return;
      res[q] = page;
      // No máximo dois desenhos intermediários. A primeira página costuma
      // bastar para o primeiro trecho, mesmo nas viagens com vários dias.
      const ready = r => r.some(h => start(h) + HOUR > now);
      if(!ready(page) || q >= 4) return;
      const first = res.slice(0, Math.min(4, idx.length));
      if(!first.every(ready) && (previewed || q !== 0)) return;
      if(!previewed) setTimeout(() => expire(), Math.max(0, now + HOUR - Date.now()));
      previewed = true;
      opt.onPartial({...assemble(res,meta), partial:true, progressive:true});
    };
    const worker = async () => {
      for(;;){
        if(failed || !valid()) return;
        const q = next++;
        if(q >= idx.length) return;
        const sm = samples[idx[q]];
        try{
          res[q] = await fetchPoint(sm.lat, sm.lon, hours, key, () => !failed && valid(),
            opt.signal, opt.onPartial ? page => preview(q, page) : null);
        }
        catch(e){
          res[q] = [];
          if(globalError(e)) failed = e;
        }
      }
    };
    await Promise.all([worker(), worker(), worker(), worker()]);
    if(!valid() || !allowed() || getKey() !== key) return null;
    if(failed) throw failed;
    const result = assemble(res, meta);
    if(!previewed) setTimeout(() => expire(), Math.max(0, now + HOUR - Date.now()));
    return result;
  }
  function assemble(res, {rid, version, i0, now, hours, idx, u0, full}){
    // O ponto seguinte pode começar em outra hora, até com defasagem de meia hora.
    // Intervalos inválidos ou já vencidos não podem deslocar a série inteira.
    const starts = res.map(r => Math.min(...r.map(start).filter(t => t + HOUR > now)));
    const t0 = Math.min(...starts);
    if(!Number.isFinite(t0)) throw new Error('resposta sem horários');
    const series = res.map((r,q) => {
      const a = new Array(hours).fill(null);
      for(const h of r){
        const k = (start(h) - starts[q]) / HOUR;
        if(Number.isInteger(k) && k >= 0 && k < hours && !a[k]) a[k] = h;
      }
      return a;
    });
    const partial = series.some(a => a.includes(null));
    const mk = (f, any) => series.map(r => r.map(h => {
      const v = h && f(h);
      return (any || Number.isFinite(v)) ? (v ?? null) : null;
    }));
    const range = (x, max = Infinity) => Number.isFinite(x) && x >= 0 && x <= max ? x : null;
    const scaled = (x, unit, units) => {
      const f = unit == null ? 1 : units[unit];
      return range(x) != null && Number.isFinite(f) ? x * f : null;
    };
    const speed = w => scaled(w?.value, w?.unit, {KILOMETERS_PER_HOUR: 1, MILES_PER_HOUR: 1.609344, METERS_PER_SECOND: 3.6});
    const mm = {MILLIMETERS: 1, INCHES: 25.4};
    const quantity = q => scaled(q?.quantity, q?.unit, mm);
    return {routeId: rid, sourceVersion: version, from: i0, when: now, t0, starts, partial, hours, idx, calls: usage('hours') - u0, full,
      pop: mk(h => { const p = range(h.precipitation?.probability?.percent, 100); return p == null ? null : p / 100; }),
      precipType: mk(h => typeof h.precipitation?.probability?.type === 'string' ? h.precipitation.probability.type : null, true),
      // QPF é o equivalente em água de toda a precipitação. Neve e gelo são espessuras, nunca somadas ao QPF.
      qpf: mk(h => quantity(h.precipitation?.qpf)),
      snowMM: mk(h => quantity(h.precipitation?.snowQpf)),
      iceMM: mk(h => scaled(h.iceThickness?.thickness, h.iceThickness?.unit, mm)),
      th: mk(h => range(h.thunderstormProbability, 100)),
      temp: mk(h => {
        const t = h.temperature;
        if(!Number.isFinite(t?.degrees)) return null;
        if(t.unit === 'FAHRENHEIT') return (t.degrees - 32) / 1.8;
        return !t.unit || t.unit === 'CELSIUS' ? t.degrees : null;
      }),
      gust: mk(h => speed(h.wind?.gust)), speed: mk(h => speed(h.wind?.speed)),
      vis: mk(h => scaled(h.visibility?.distance, h.visibility?.unit || 'KILOMETERS', {KILOMETERS: 1000, MILES: 1609.344, METERS: 1})),
      rh: mk(h => range(h.relativeHumidity, 100)),
      day: mk(h => typeof h.isDaytime === 'boolean' ? h.isDaytime : null, true),
      type: mk(h => typeof h.weatherCondition?.type === 'string' ? h.weatherCondition.type : null, true)};
  }
  /* busca (ou reaproveita) a previsão do Google para a viagem que está na tela */
  async function load(opt = {}){
    const key = getKey();
    if(!allowed() || !S.samples || !S.trip) return null;
    const rid = S.routeId, token = ++generation;
    const valid = () => token === generation && rid === S.routeId && (!opt.valid || opt.valid()) && allowed() && key === getKey();
    if(!valid()) return null;
    const G = await build({samples: S.samples, dep: S.trip.dep, arr: S.trip.arr, rid}, {...opt, valid, reuse: opt.force ? null : S.goog});
    if(!G || !valid()) return null;
    return (S.goog = G);
  }
  /* o que o Google diz para a amostra i no instante t (o ponto consultado mais próximo no trajeto) */
  function read(G, i, t){
    if(!G?.idx?.length || i < (G.from || 0) || !fresh(G)) return null;
    let q = 0;
    for(let k = 1; k < G.idx.length; k++) if(Math.abs(G.idx[k] - i) < Math.abs(G.idx[q] - i)) q = k;
    const base = G.starts?.[q] ?? G.t0;
    const h = Math.floor((t - base) / HOUR);
    if(!Number.isFinite(h) || h < 0 || h >= G.hours) return null;
    const point = {};
    for(const name of ['pop','precipType','qpf','snowMM','iceMM','th','temp','gust','speed','vis','rh','day','type']) point[name] = G[name]?.[q]?.[h] ?? null;
    if(Object.values(point).every(x => x == null)) return null;
    const start = base + h * HOUR;
    return {...point, start, end: start + HOUR, when: G.when, index: G.idx[q]};
  }
  const at = (i,t) => S.goog?.routeId === S.routeId && GMap.ok() ? read(S.goog, i, t) : null;
  /* Dispensar a reserva só quando há cobertura de todas as variáveis essenciais. */
  function covers(G, samples, dep, k){
    return !!G?.pop && samples.length > (G.from || 0) && samples.every((sm, i) => {
      if(i < (G.from || 0)) return true;
      const pt = read(G, i, dep + sm.t * 1000 * k);
      return !!pt && ['pop','qpf','th','temp','gust','vis'].every(key => pt[key] != null);
    });
  }
  return {getKey, setKey, allowed, fetchPoint, test, load, build, covers, at, usage, request, instant, globalError, expire, fresh, FREE, DAYS, stop: () => use().stop};
})();

/* Limitar também a espera do corpo da resposta: a navegação e a previsão não podem
   ficar indefinidamente presas à inicialização do mapa ou ao recálculo do trânsito. */
async function googlePost(url, body, headers = {}, {signal, live} = {}){
  if(signal?.aborted) throw new Error('consulta cancelada');
  const controller = new AbortController(), cancel = () => controller.abort();
  const timer = setTimeout(cancel, live ? 7000 : 15000);
  signal?.addEventListener('abort', cancel, {once:true});
  try{
    const res = await fetch(url, {method:'POST', headers:{'Content-Type':'application/json', ...headers},
      body:JSON.stringify(body), cache:'no-store', redirect:'error', signal:controller.signal});
    if(!res.ok) throw new Error('HTTP ' + res.status);
    return await res.json();
  }catch(e){
    if(signal?.aborted) throw new Error('consulta cancelada');
    if(controller.signal.aborted) throw new Error('tempo de espera esgotado');
    throw new Error(/^HTTP [0-9]{3}$/.test(e.message) ? e.message : 'Google indisponível');
  }finally{
    clearTimeout(timer);
    signal?.removeEventListener('abort', cancel);
  }
}

/* ================= mapa de fundo do Google (Map Tiles API) =================
   O Google exige que a rota calculada por ele apareça sobre um mapa dele, e não sobre o de outro fornecedor.
   Com a chave e a Map Tiles API liberada, o fundo do mapa passa a ser o do Google. Se ela não abrir, o app
   fica com o mapa e a rota do OpenStreetMap, e avisa. */
API.gtiles = 'https://tile.googleapis.com';
const GMap = (() => {
  const KEY = 'tnc-gmap-v1';
  let state = 'idle', err = '', cur = null, activeKey = '', revision = 0;
  /* estilo escuro (o "modo noturno" do próprio Google) */
  const C = (f, e, c) => Object.assign({}, f ? {featureType: f} : {}, e ? {elementType: e} : {}, {stylers: [{color: c}]});
  const NIGHT = [C('', 'geometry', '#242f3e'), C('', 'labels.text.stroke', '#242f3e'), C('', 'labels.text.fill', '#746855'),
    C('administrative.locality', 'labels.text.fill', '#d59563'), C('poi', 'labels.text.fill', '#d59563'), C('poi.park', 'geometry', '#263c3f'),
    C('poi.park', 'labels.text.fill', '#6b9a76'), C('road', 'geometry', '#38414e'), C('road', 'geometry.stroke', '#212a37'),
    C('road', 'labels.text.fill', '#9ca5b3'), C('road.highway', 'geometry', '#746855'), C('road.highway', 'geometry.stroke', '#1f2835'),
    C('road.highway', 'labels.text.fill', '#f3d19c'), C('transit', 'geometry', '#2f3948'), C('water', 'geometry', '#17263c'),
    C('water', 'labels.text.fill', '#515c6d'), C('water', 'labels.text.stroke', '#17263c')];
  /* só faz sentido quando há chave e a rota é pedida ao Google */
  const configured = () => { const t = Prefs.get().traf; return !!Goog.getKey() && !(t === 0 || t === '0' || t === false); };
  const want = () => !S.demo && configured();
  async function open(dark){
    const key = Goog.getKey(), tag = (dark ? 'd' : 'l') + ':' + key.slice(-8);
    let store = {};
    try{ store = JSON.parse(localStorage.getItem(KEY)) || {}; }catch(_){ /* sem armazenamento */ }
    const c = store[tag];
    if(c && c.token && c.exp > Date.now() / 1000 + 6 * 3600) return {token: c.token, exp: c.exp, dark};
    const j = await googlePost(`${API.gtiles}/v1/createSession?key=${encodeURIComponent(key)}`,
      {mapType:'roadmap', language:'pt-BR', region:'BR', scale:'scaleFactor2x', highDpi:true, ...(dark ? {styles:NIGHT} : {})});
    if(!j?.session || key !== Goog.getKey()) throw new Error('sessão indisponível');
    const exp = +j.expiry || (Date.now() / 1000 + 86400);
    store[tag] = {token: j.session, exp};
    try{ localStorage.setItem(KEY, JSON.stringify(store)); }catch(_){ /* sem armazenamento */ }
    return {token: j.session, exp, dark};
  }
  /* o estilo de mapa para o MapLibre, com as imagens do Google; null quando não deu (aí vale o OpenStreetMap) */
  async function style(dark){
    const seq = ++revision, key = Goog.getKey();
    if(!want()){ state = 'off'; cur = null; Goog.expire(true); Short.stop(); return null; }
    try{
      const next = await open(dark);
      if(seq !== revision || key !== Goog.getKey() || !want()) return null;
      cur = next; activeKey = key; state = 'ok'; err = '';
      const q = `session=${encodeURIComponent(cur.token)}&key=${encodeURIComponent(Goog.getKey())}`;
      return {version: 8, sources: {gmap: {type: 'raster', tiles: [`${API.gtiles}/v1/2dtiles/{z}/{x}/{y}?${q}`], tileSize: 256, maxzoom: 22}},
        layers: [{id: 'gmap', type: 'raster', source: 'gmap'}]};
    }catch(e){
      if(seq !== revision || key !== Goog.getKey()) return null;
      state = 'err'; err = 'sem resposta da Map Tiles API'; cur = null; Goog.expire(true); Short.stop(); return null;
    }
  }
  /* o texto de direitos autorais para a área do mapa à vista */
  async function copyright(b, zoom){
    if(state !== 'ok' || !cur) return '';
    try{
      const u = `${API.gtiles}/tile/v1/viewport?session=${encodeURIComponent(cur.token)}&key=${encodeURIComponent(Goog.getKey())}&zoom=${Math.round(zoom)}` +
        `&north=${b.getNorth().toFixed(4)}&south=${b.getSouth().toFixed(4)}&east=${b.getEast().toFixed(4)}&west=${b.getWest().toFixed(4)}`;
      const j = await getJSON(u, {timeout: 10000});
      return (j && j.copyright) || '';
    }catch(_){ return ''; }
  }
  function unavailable(){
    revision++; state = 'err'; err = 'mapa indisponível'; cur = null; activeKey = '';
    Goog.expire(true); Short.stop();
  }
  return {configured, want, style, copyright, unavailable, ok: () => state === 'ok' && activeKey === Goog.getKey() && want(), failed: () => state === 'err', err: () => err};
})();

/* ================= rota e trânsito: o caminho calculado pelo Google (Routes API) =================
   Com a chave, o caminho, a distância e o tempo de viagem vêm do Google. De carro, o tempo já considera o trânsito
   previsto para o horário de saída, e o Google pode informar também onde o trânsito deve estar livre, lento ou parado.
   Cada consulta gasta uma chamada; trocar o horário de saída gasta outra, para refazer o tempo com o trânsito daquela hora. */
API.groutes = 'https://routes.googleapis.com/directions/v2:computeRoutes';
/* distância, desde a partida, do ponto da rota mais próximo de p */
function snapDist(route, p){
  const c = route.coords, kx = Math.cos(p.lat * Math.PI / 180);
  let best = 0, bd = Infinity;
  for(let j = 0; j < c.length; j++){ const dx = (c[j][0] - p.lon) * kx, dy = c[j][1] - p.lat, d = dx * dx + dy * dy; if(d < bd){ bd = d; best = j; } }
  return route.cumDist[best];
}
/* Junta, na ordem do caminho, as paradas e os pontos de passagem (vias) com os pontos que mantêm o resto da rota (pins).
   A ordem das paradas é a da lista; os pins entram entre elas pela distância ao longo da rota de referência. */
function interOrder(vias, pins, ref){
  if(!pins || !pins.length || !ref) return (vias || []).slice();
  const vd = (vias || []).map(v => snapDist(ref, v));
  for(let i = 1; i < vd.length; i++) if(vd[i] <= vd[i - 1]) vd[i] = vd[i - 1] + 1;
  return (vias || []).map((v, i) => ({p: v, d: vd[i]})).concat(pins.map(p => ({p, d: p.d}))).sort((x, y) => x.d - y.d).map(x => x.p);
}
const Traf = (() => {
  /* categorias de cobrança do Google: 0 sem trânsito (a pé e bicicleta), 1 com trânsito, 2 com trânsito e intensidade por trecho.
     O uso mensal sem cobrança é de 10.000, 5.000 e 1.000 chamadas; o app para um pouco antes. */
  const UKEY = {0: 'tnc-grota0', 1: 'tnc-gtraf', 2: 'tnc-gtraf2'}, STOP = {0: 9000, 1: 4500, 2: 900};
  const month = () => new Date().toISOString().slice(0, 7);
  const usage = m => {
    try{
      const u = JSON.parse(localStorage.getItem(UKEY[m]));
      if(!u || u.m !== month()) return 0;
      return Number.isSafeInteger(u.n) && u.n >= 0 ? u.n : null;
    }catch(_){ return null; }
  };
  function spend(m){
    const used = usage(m);
    if(used === null) throw new Error('contador de rotas indisponível');
    if(used >= STOP[m]) throw new Error('o app atingiu o limite mensal que ele mesmo adota para rotas do Google');
    try{ localStorage.setItem(UKEY[m], JSON.stringify({m: month(), n: used + 1})); }
    catch(_){ throw new Error('contador de rotas indisponível'); }
  }
  /* 2 (padrão quando há chave): rota do Google com o tempo e a intensidade do trânsito por trecho; 1: só o tempo; 0: rota do OpenStreetMap */
  /* sem o mapa do Google no fundo, a rota do Google não pode ser usada: vale a do OpenStreetMap */
  const mode = () => { if(!Goog.allowed()) return 0; const t = Prefs.get().traf; return (t === 0 || t === '0' || t === false) ? 0 : (t === 1 || t === '1' || t === true) ? 1 : 2; };
  const sec = v => parseFloat(String(v));
  const CODE = {NORMAL: 0, SLOW: 1, TRAFFIC_JAM: 2};
  /* quanto cada situação alonga o tempo do trecho em relação ao trânsito livre. É uma suposição do app para repartir
     o atraso pelo caminho; o tempo total é sempre o que o Google informou. */
  const MULT = [1, 1.7, 3.2];

  /* nome da via a partir do texto da instrução ("Continue na BR-116", "Vire à direita na Av. Brasil") */
  const RE_REF = /\b(BR|AC|AL|AM|AP|BA|CE|DF|ES|GO|MA|MG|MS|MT|PA|PB|PE|PI|PR|RJ|RN|RO|RR|RS|SC|SE|SP|TO)[- ]?(\d{2,3})\b/;
  const RE_NAME = /\b((?:Av\.|Avenida|R\.|Rua|Rod\.|Rodovia|Estr\.|Estrada|Via|Al\.|Alameda|Tv\.|Travessa|Pte\.|Ponte|Linha|Elevado|Túnel|Viaduto|Marginal|Pç\.|Praça|Lgo\.|Largo)\s+[^,\/]*?)(?=\s+(?:em direção|para|até)\b|\s*[\/,]|$)/;
  function labelOf(txt){
    if(!txt) return '';
    const m = RE_REF.exec(txt);
    if(m) return m[1] + '-' + m[2];
    const q = RE_NAME.exec(txt);
    return q ? q[1].trim().slice(0, 40) : '';
  }

  /* monta a rota no formato que o resto do app usa: pontos, distância e tempo acumulados, e as vias */
  function build(r){
    const coords = decodePolyline(r.polyline.encodedPolyline, 5), n = coords.length;
    if(n < 2) throw new Error('rota vazia');
    const raw = [0];
    for(let i = 1; i < n; i++) raw.push(raw[i - 1] + hav(coords[i - 1], coords[i]));
    const dist = r.distanceMeters || raw[n - 1], sc = raw[n - 1] > 0 ? dist / raw[n - 1] : 1, cumDist = raw.map(v => v * sc);
    const steps = [];
    for(const leg of (r.legs || [])) for(const st of (leg.steps || [])) steps.push({d: st.distanceMeters || 0, t: sec(st.staticDuration) || 0, label: labelOf(st.navigationInstruction && st.navigationInstruction.instructions)});
    const sumD = steps.reduce((x, y) => x + y.d, 0), sumT = steps.reduce((x, y) => x + y.t, 0);
    const stat = sec(r.staticDuration) || sumT || sec(r.duration), dur = sec(r.duration) || stat;
    if(!(dur > 0) || !(dist > 0)) throw new Error('rota sem distância ou tempo');
    /* tempo sem trânsito em cada ponto, pelos passos do Google */
    const cumStat = new Array(n), roads = [];
    if(steps.length && sumD > 0 && sumT > 0){
      const fd = dist / sumD, ft = stat / sumT;
      let k = 0, d0 = 0, t0 = 0, from = 0;
      const close = to => { const lab = steps[k].label, prev = roads[roads.length - 1]; if(prev && (prev.label === lab || !lab)) prev.to = to; else roads.push({label: lab, from, to}); };
      for(let j = 0; j < n; j++){
        while(k < steps.length - 1 && cumDist[j] > d0 + steps[k].d * fd + 0.5){ close(j); d0 += steps[k].d * fd; t0 += steps[k].t * ft; k++; from = j; }
        const st = steps[k], f = st.d > 0 ? clamp((cumDist[j] - d0) / (st.d * fd), 0, 1) : 1;
        cumStat[j] = t0 + st.t * ft * f;
      }
      close(n - 1);
    } else {
      for(let j = 0; j < n; j++) cumStat[j] = stat * cumDist[j] / dist;
      roads.push({label: '', from: 0, to: n - 1});
    }
    /* intensidade do trânsito em cada segmento do traçado, quando pedida */
    const ivs = r.travelAdvisory && r.travelAdvisory.speedReadingIntervals, tcat = new Array(n).fill(null);
    if(ivs) for(const iv of ivs){
      const a0 = iv.startPolylinePointIndex || 0, b0 = iv.endPolylinePointIndex != null ? iv.endPolylinePointIndex : a0 + 1, c = CODE[iv.speed];
      if(c == null) continue;
      for(let q = a0; q < Math.min(n, Math.max(b0, a0 + 1)); q++) tcat[q] = c;
    }
    /* tempo com trânsito: o atraso vai para os segmentos lentos e parados; o total é o do Google */
    const cumDur = [0];
    let tot = 0;
    for(let j = 1; j < n; j++){ tot += (cumStat[j] - cumStat[j - 1]) * (tcat[j - 1] != null ? MULT[tcat[j - 1]] : 1); cumDur.push(tot); }
    const fac = tot > 0 ? dur / tot : 1;
    for(let j = 0; j < n; j++) cumDur[j] *= fac;
    return {coords, cumDist, cumDur, dist, dur, stat, roads, tcat: ivs && ivs.length ? tcat : null, google: true};
  }

  /* Pede as rotas ao Google. opt.vias: paradas, na ordem; opt.anchors: pontos de passagem que mantêm o caminho numa
     rota alternativa já escolhida; opt.alts: pede também as alternativas (o Google só as dá quando não há paradas).
     Devolve uma lista de rotas; a primeira é a recomendada. */
  async function routes(a, b, profile, dep, opt = {}){
    const key = Goog.getKey(), md = mode();
    if(!key || !md) return null;
    const drive = profile === 'car', sku = drive ? md : 0;
    const pt = p => ({location: {latLng: {latitude: +p.lat.toFixed(6), longitude: +p.lon.toFixed(6)}}});
    const body = {origin: pt(a), destination: pt(b), travelMode: drive ? 'DRIVE' : profile === 'bike' ? 'BICYCLE' : 'WALK',
      polylineQuality: 'HIGH_QUALITY', polylineEncoding: 'ENCODED_POLYLINE', languageCode: 'pt-BR', units: 'METRIC'};
    /* inter: paradas (o carro para ali) e pontos de passagem ou de manutenção do caminho (via: true, só passa) */
    const vias = opt.inter || opt.vias || [], anchors = vias.length ? [] : (opt.anchors || []);
    if(vias.length) body.intermediates = vias.map(p => (p.pass || p.pin) ? Object.assign(pt(p), {via: true}) : pt(p));
    else if(anchors.length) body.intermediates = anchors.map(p => Object.assign(pt(p), {via: true}));
    else if(opt.alts) body.computeAlternativeRoutes = true;
    let mask = 'routes.distanceMeters,routes.duration,routes.staticDuration,routes.description,routes.polyline.encodedPolyline,' +
      'routes.legs.distanceMeters,routes.legs.steps.distanceMeters,routes.legs.steps.staticDuration,routes.legs.steps.navigationInstruction.instructions';
    const when = Math.max(dep, Date.now() + 2 * MIN);
    if(drive){
      body.routingPreference = 'TRAFFIC_AWARE'; body.departureTime = new Date(when).toISOString();
      if(md === 2){ body.extraComputations = ['TRAFFIC_ON_POLYLINE']; mask += ',routes.travelAdvisory.speedReadingIntervals'; }
    }
    if(opt.signal?.aborted) throw new Error('consulta cancelada');
    spend(sku);
    const j = await googlePost(API.groutes, body, {'X-Goog-Api-Key': key, 'X-Goog-FieldMask': mask}, opt);
    if(opt.signal?.aborted) throw new Error('consulta cancelada');
    if(key !== Goog.getKey() || md !== mode()) return null;
    const list = ((j && j.routes) || []).filter(r => r && r.polyline && r.polyline.encodedPolyline).slice(0, 3);
    if(!list.length) throw new Error('o Google não encontrou um caminho');
    return list.map(r => {
      const out = build(r);
      out.dep = when; out.fetchedAt = Date.now(); out.sku = sku; out.drive = drive;
      out.desc = r.description ? String(r.description).slice(0, 60) : '';
      /* distância, desde a partida, em que fica cada parada */
      let acc = 0;
      out.legEnds = (r.legs || []).slice(0, -1).map(l => (acc += (l.distanceMeters || 0)));
      return out;
    });
  }
  const route = async (a, b, profile, dep, opt) => { const l = await routes(a, b, profile, dep, opt); return l ? l[0] : null; };

  /* a pior situação do trânsito em cada trecho da viagem (0 livre, 1 lento, 2 parado, null sem informação) */
  function sampleCats(R, samples){
    if(!R.tcat) return null;
    const N = samples.length, cd = R.cumDist;
    let j = 0;
    return samples.map((s, i) => {
      const dA = i ? (samples[i - 1].dist + s.dist) / 2 : 0, dB = i < N - 1 ? (s.dist + samples[i + 1].dist) / 2 : R.dist;
      while(j < cd.length - 2 && cd[j + 1] <= dA) j++;
      let worst = null, gap = false;
      for(let q = j; q < cd.length - 1 && cd[q] < dB; q++){
        if(cd[q+1] <= cd[q]) continue;
        if(R.tcat[q] == null) gap = true;
        else if(worst == null || R.tcat[q] > worst) worst = R.tcat[q];
      }
      // Uma leitura livre não cobre um trecho sem informação. Preservar lentidão confirmada.
      return gap && worst === 0 ? null : worst;
    });
  }

  /* O remapeamento de tempos e tráfego usa distâncias proporcionais. Verificar se os
     pontos correspondentes continuam próximos, mesmo quando a quilometragem é idêntica. */
  function compatible(R, next, from = 0){
    const length = R.dist - from;
    const count = clamp(Math.ceil(length / 500), 4, 512);
    for(let j = 0; j <= count; j++){
      const a = pointAtDist(R, from + length * j / count), b = pointAtDist(next, next.dist * j / count);
      if(hav([a.lon, a.lat], [b.lon, b.lat]) > 800) return false;
    }
    return true;
  }
  /* o horário de saída mudou: pede de novo ao Google e, se o caminho for o mesmo, só refaz os horários de passagem,
     sem buscar a previsão do tempo outra vez. Devolve 'same', 'replan' (o Google escolheu outro caminho) ou null. */
  async function retime(dep, valid){
    const R = S.route;
    if(!R || !R.google || !R.drive || S.demo || !mode()) return null;
    if(!R.liveAt && !R.trafficUnavailable && !R.gErr2 && Math.abs(Math.max(dep, Date.now() + 2 * MIN) - R.dep) < 20 * MIN) return null;
    const rid = S.routeId, r2 = await route(S.from, S.to, S.routeMode, dep, {inter: interOrder(S.vias || [], S.pins || [], R), anchors: R.anchors || []});
    if(!r2 || rid !== S.routeId || (valid && !valid())) return null;
    if(Math.abs(r2.dist - R.dist) > R.dist * 0.03 || !compatible(R, r2)) return 'replan';
    const ratio = r2.dist / R.dist, cd = r2.cumDist;
    const tAt = d => {
      const x = d * ratio;
      let lo = 0, hi = cd.length - 1;
      while(hi - lo > 1){ const m = (lo + hi) >> 1; if(cd[m] <= x) lo = m; else hi = m; }
      const f = cd[hi] > cd[lo] ? clamp((x - cd[lo]) / (cd[hi] - cd[lo]), 0, 1) : 0;
      return r2.cumDur[lo] + (r2.cumDur[hi] - r2.cumDur[lo]) * f;
    };
    R.cumDur = R.cumDist.map(tAt); R.dur = r2.dur; R.stat = r2.stat; R.dep = r2.dep; R.fetchedAt = r2.fetchedAt;
    delete R.liveAt; delete R.liveTiming; delete R.trafficUnavailable; delete R.gErr2;
    const N = S.samples.length;
    S.samples.forEach(s => { s.t = tAt(s.dist); });
    S.samples.forEach((s, i) => { const a = i ? (S.samples[i - 1].t + s.t) / 2 : s.t, b = i < N - 1 ? (s.t + S.samples[i + 1].t) / 2 : s.t; s.w = Math.max(1, b - a); });
    R.scat = r2.tcat ? sampleCats({tcat: r2.tcat, cumDist: cd.map(v => v / ratio), dist: R.dist}, S.samples) : null;
    const RL = S.extra && S.extra.relief;
    if(RL){ RL.pts.forEach(p => { p.t = tAt(p.d); }); RL.serras.forEach(q => { q.t0 = RL.pts[q.a].t; q.t1 = RL.pts[q.b].t; }); applyRelief(RL); }
    return 'same';
  }
  /* instante (s) do perfil da rota a uma distância d do início */
  function tAtDist(R, d){
    // A posição do GPS quase sempre fica entre vértices. Interpolar os tempos
    // alterados dos dois vértices deslocaria o próprio início do recálculo.
    const live = R.liveTiming;
    if(live && d >= live.d) return live.t + tAtDist(live.profile, (d - live.d) * live.ratio);
    const cd = R.cumDist;
    let lo = 0, hi = cd.length - 1;
    while(hi - lo > 1){ const m = (lo + hi) >> 1; if(cd[m] <= d) lo = m; else hi = m; }
    const f = cd[hi] > cd[lo] ? clamp((d - cd[lo]) / (cd[hi] - cd[lo]), 0, 1) : 0;
    return R.cumDur[lo] + (R.cumDur[hi] - R.cumDur[lo]) * f;
  }
  /* depois de mexer nos tempos da rota: refaz a hora de cada trecho e do relevo */
  function resync(){
    const R = S.route, N = S.samples.length;
    S.samples.forEach(s => { s.t = tAtDist(R, s.dist); });
    S.samples.forEach((s, i) => { const a = i ? (S.samples[i - 1].t + s.t) / 2 : s.t, b = i < N - 1 ? (s.t + S.samples[i + 1].t) / 2 : s.t; s.w = Math.max(1, b - a); });
    const RL = S.extra && S.extra.relief;
    if(RL){ RL.pts.forEach(p => { p.t = tAtDist(R, p.d); }); RL.serras.forEach(q => { q.t0 = RL.pts[q.a].t; q.t1 = RL.pts[q.b].t; }); applyRelief(RL); }
  }
  /* acompanhamento: o trânsito de agora, do ponto em que a pessoa está até a chegada. Refaz os horários dos trechos
     à frente e a intensidade do trânsito neles. Devolve 'same', 'replan' (o caminho do Google daqui em diante é outro) ou null. */
  async function live(pos, dHere, valid){
    const R = S.route;
    if(!R || !R.google || !R.drive || S.demo || !mode()) return null;
    const remain = R.dist - dHere;
    if(remain < 800) return null;
    /* só as paradas e os pontos de passagem que ainda estão à frente */
    const ahead = (list, dists) => (list || []).filter((p, k) => (dists && dists[k] != null ? dists[k] : Infinity) > dHere);
    const rid = S.routeId, r2 = await route(pos, S.to, S.routeMode, Date.now(), {inter: interOrder(ahead(S.vias, S.viaDist), ahead(S.pins, (S.pins || []).map(p => p.d)), R), anchors: ahead(R.anchors, (R.anchors || []).map(p => p.d))});
    if(!r2 || rid !== S.routeId || (valid && !valid())) return null;
    if(Math.abs(r2.dist - remain) > Math.max(1500, remain * 0.06) || !compatible(R, r2, dHere)) return 'replan';
    const ratio = r2.dist / remain, tHere = tAtDist(R, dHere), tmp = {cumDist: r2.cumDist, cumDur: r2.cumDur};
    R.liveTiming = {d:dHere, t:tHere, ratio, profile:tmp};
    for(let j = 0; j < R.cumDist.length; j++) if(R.cumDist[j] > dHere) R.cumDur[j] = tHere + tAtDist(tmp, (R.cumDist[j] - dHere) * ratio);
    R.dur = R.cumDur[R.cumDur.length - 1]; R.liveAt = Date.now();
    delete R.trafficUnavailable; delete R.gErr2;
    const cats = r2.tcat && sampleCats({tcat: r2.tcat, cumDist: r2.cumDist.map(v => dHere + v / ratio), dist: R.dist}, S.samples);
    R.scat = S.samples.map((sm, i) => sm.dist >= dHere ? (cats?.[i] ?? null) : (R.scat?.[i] ?? null));
    if(R.scat.every(c => c == null)) R.scat = null;
    resync();
    return 'same';
  }
  const categories = () => {
    const R = S.route;
    return R?.google && !R.trafficUnavailable && !R.gErr2 ? R.scat : null;
  };
  const at = i => categories()?.[i] ?? null;
  const has = () => !!categories()?.some(c => c != null);
  const row = () => { const R = S.route; return !!(R && R.google && R.drive); };      /* a faixa de trânsito aparece sempre que a rota de carro é do Google */
  return {mode, route, routes, retime, live, tAtDist, sampleCats, usage, at, has, row, STOP};
})();
