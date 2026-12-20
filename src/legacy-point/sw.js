/* Desativar apenas o serviço que antes controlava /tempo-no-caminho/ponto/.
   Não remover dados das aplicações nem os caches tnc-v e tnp-v. */
self.addEventListener('install', event => event.waitUntil(self.skipWaiting()));
self.addEventListener('activate', event => event.waitUntil((async () => {
  const scope = new URL(self.registration.scope);
  if (scope.pathname !== '/tempo-no-caminho/ponto/') return;
  await Promise.all((await caches.keys())
    .filter(name => /^ponto-v[0-9a-f]{16}$/.test(name))
    .map(name => caches.delete(name)));
  await self.registration.unregister();
})()));
