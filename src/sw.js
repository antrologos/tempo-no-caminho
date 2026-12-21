/* Tempo no caminho: service worker.
   Guarda as duas telas para abrir sem conexão. As consultas à Weather API
   e ao WeatherNext ficam fora do cache do aplicativo. */
const V = 'tnc-v43';
const SHELL = [
  './', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './icon-maskable-512.png',
  './local/index.html', './local/icon.svg', './local/maplibre-gl.css', './local/maplibre-gl.js'
];
const API_HOSTS = ['api.open-meteo.com', 'ensemble-api.open-meteo.com', 'previous-runs-api.open-meteo.com', 'routing.openstreetmap.de', 'router.project-osrm.org'];
const PLACE_HOSTS = ['photon.komoot.io'];
const LIB_HOSTS = ['cdn.jsdelivr.net', 'unpkg.com'];
const MAP_HOSTS = ['tiles.openfreemap.org'];
/* imagens de altitude: não mudam, então ficam guardadas de uma versão do app para a outra */
const TERRAIN = 'tnc-terreno';
const isTerrain = u => (u.hostname === 's3.amazonaws.com' && u.pathname.startsWith('/elevation-tiles-prod/')) || u.hostname === 'elevation-tiles-prod.s3.amazonaws.com';

self.addEventListener('install', e => {
  e.waitUntil(caches.open(V + '-app').then(c => c.addAll(SHELL.map(path => new Request(path, {cache: "reload"})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => /^tnc-v[0-9]+-/.test(k) && !k.startsWith(V + '-')).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

async function trim(name, max){
  const c = await caches.open(name), keys = await c.keys();
  for(let i = 0; i < keys.length - max; i++) await c.delete(keys[i]);
}
async function put(name, req, res, max){
  if(!res || !(res.ok || res.type === 'opaque')) return;
  const c = await caches.open(name);
  await c.put(req, res);
  if(max) await trim(name, max);
}
/* rede primeiro; se falhar ou demorar demais, a última resposta guardada */
async function netFirst(req, name, max, waitMs, weather = false){
  const cached = await caches.match(req, {cacheName: name, ignoreSearch: req.mode === 'navigate'});
  const net = fetch(req, weather ? {cache: 'no-store'} : undefined).then(async res => {
    if(!res.ok || req.cache === 'no-store') return res;
    try{
      let copy = res.clone();
      if(weather){
        const headers = new Headers(copy.headers);
        headers.set('X-Tnc-Fetched-At', String(Date.now()));
        headers.set('X-Tnc-Cached', '1');
        headers.delete('Content-Encoding'); headers.delete('Content-Length');
        copy = new Response(copy.body, {headers});
      }
      await put(name, req, copy, max);
    }catch(_){ /* cota de armazenamento cheia não impede a navegação */ }
    return res;
  });
  if(!cached || req.cache === 'no-store') return net;
  // O retorno de uma cópia preserva a hora original inclusive com navigator.onLine.
  if(weather){
    const stamp = Number(cached.headers.get('X-Tnc-Fetched-At')), age = Date.now() - stamp;
    if(!stamp || !Number.isFinite(age) || age < 0 || age >= 6 * 3600000) return net;
  }
  let timer;
  try{
    const res = await Promise.race([net.catch(() => null), new Promise(r => { timer = setTimeout(() => r(null), waitMs || 12000); })]);
    if(weather && res && (res.status >= 500 || res.status === 429)) return cached;
    return res || cached;
  }finally{ clearTimeout(timer); }
}
async function cacheFirst(req, name, max){
  const cached = await caches.match(req);
  if(cached) return cached;
  const res = await fetch(req);
  put(name, req, res.clone(), max);
  return res;
}
/* mapa: entrega o que tem e atualiza por trás */
async function staleWhile(req, name, max){
  const cached = await caches.match(req);
  const net = fetch(req).then(res => { put(name, req, res.clone(), max); return res; }).catch(() => cached);
  return cached || net;
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if(req.method !== 'GET') return;
  const u = new URL(req.url);
  if(u.hostname === 'weather.googleapis.com'){
    e.respondWith(fetch(req, {cache: 'no-store'}));
    return;
  }
  if(u.origin === self.location.origin && u.pathname.startsWith(new URL(self.registration.scope).pathname)){
    const path = u.pathname.slice(new URL(self.registration.scope).pathname.length);
    // A instalação antiga gerencia a própria desativação.
    if(path.startsWith('ponto/')) return;
    // Uma cópia para os dois endereços, sem gravar parâmetros de navegação.
    const page = path === 'local/' || path === 'local/index.html'
      ? new Request(new URL('local/index.html', self.registration.scope)) : req;
    e.respondWith(netFirst(page, V + '-app', 0, 6000));
    return;
  }
  // Consulta experimental do WeatherNext fica só em memória, fora do cache compartilhado.
  if(u.hostname === 'ensemble-api.open-meteo.com' && (u.pathname.includes('weathernext') || u.searchParams.get('models')?.includes('weathernext'))) return;
  if(API_HOSTS.includes(u.hostname)){ e.respondWith(netFirst(req, V + '-dados', 32, 18000, u.hostname.endsWith('.open-meteo.com'))); return; }
  if(PLACE_HOSTS.includes(u.hostname)){
    // Só os nomes dos trechos ficam disponíveis offline. A busca digitada
    // vai direto à rede, inclusive para abas da versão anterior.
    const reverse = /^\/reverse\/?$/.test(u.pathname) && !u.searchParams.has('q');
    e.respondWith(reverse ? netFirst(req, V + '-lugares', 150, 8000) : fetch(req, {cache: 'no-store'}));
    return;
  }
  if(LIB_HOSTS.includes(u.hostname)){ e.respondWith(cacheFirst(req, V + '-lib')); return; }
  if(MAP_HOSTS.includes(u.hostname)){ e.respondWith(staleWhile(req, V + '-mapa', 700)); return; }
  if(isTerrain(u)){ e.respondWith(cacheFirst(req, TERRAIN, 150)); return; }
});
