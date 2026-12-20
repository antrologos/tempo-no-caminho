/* Só o aplicativo. Locais e previsões nunca são gravados no cache offline. */
const name = 'ponto-vbdd594e4e507320b';
const shell = [
  './',
  'index.html',
  'manifest.webmanifest',
  'icon-192.png',
  'icon-512.png',
  'maskable.png',
  'maplibre-gl.js',
  'maplibre-gl.css'
];
self.addEventListener('install', (e) =>
  e.waitUntil(
    caches
      .open(name)
      .then((cache) => cache.addAll(shell.map((f) => new Request(f, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  )
);
self.addEventListener('activate', (e) =>
  e.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((k) => k.startsWith('ponto-v') && k !== name).map((k) => caches.delete(k)))
      )
      .then(() => self.clients.claim())
  )
);
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  const asset = shell.find((p) => new URL(p, self.registration.scope).href === url.origin + url.pathname);
  if (!asset) return;
  e.respondWith(
    caches.open(name).then(async (cache) => {
      const hit = await cache.match(asset);
      return hit || fetch(e.request);
    })
  );
});
