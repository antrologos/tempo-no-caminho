// O SW inicial ignorava a query e servia o shell antigo. Não depende de um
// checkout histórico nem de uma corrida contra a atualização do navegador.
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const fs = require('node:fs'), http = require('node:http'), path = require('node:path');
const pointRoot = process.env.PONTO_DOCS || path.resolve(__dirname, '../../tempo-no-ponto/docs');
if (!fs.existsSync(path.join(pointRoot, 'index.html'))) {
  console.error('Tempo no Ponto ausente em ' + pointRoot +
    '. Indique a pasta com index.html usando PONTO_DOCS=/caminho/tempo-no-ponto/docs npm run test:integracao');
  process.exit(1);
}
const recovery = path.join(process.env.TNC_DOCS || path.join(__dirname, '../docs'), 'ponto');
const route = '/tempo-no-caminho/', previousPrefix = route + 'ponto/', prefix = '/tempo-no-ponto/';
const oldCache = 'ponto-vbdd594e4e507320b';
const legacy = {
  'index.html': '<link rel="manifest" href="manifest.webmanifest"><body id="legacy">Ponto antigo</body>',
  'manifest.webmanifest': JSON.stringify({ name: 'Tempo no Ponto', start_url: './', id: './', scope: './' }),
  // Comportamento publicado em b8d361f. Os demais recursos não mudam neste teste.
  'sw.js': `
    const name = '${oldCache}';
    const shell = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png',
      'maskable.png', 'maplibre-gl.js', 'maplibre-gl.css'];
    self.addEventListener('install', e => e.waitUntil(caches.open(name)
      .then(c => c.addAll(shell.map(f => new Request(f, {cache:'reload'}))))
      .then(() => self.skipWaiting())));
    self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
    self.addEventListener('fetch', e => {
      if (e.request.method !== 'GET') return;
      const url = new URL(e.request.url);
      const asset = shell.find(p => new URL(p, self.registration.scope).href === url.origin + url.pathname);
      if (!asset) return;
      e.respondWith(caches.open(name).then(async c => (await c.match(asset)) || fetch(e.request)));
    });`
};
const mime = {
  '.html': 'text/html; charset=utf-8', '.webmanifest': 'application/manifest+json',
  '.js': 'application/javascript', '.png': 'image/png', '.css': 'text/css'
};
let stage = 'legacy';
const requests = [];
const server = http.createServer((req, res) => {
  const { pathname } = new URL(req.url, 'http://127.0.0.1');
  // O registro do Caminho e o do Ponto novo têm de sobreviver à recuperação.
  if (pathname === route + 'sw.js')
    return res.writeHead(200, { 'Content-Type': mime['.js'] }).end('// Tempo no Caminho');
  const old = pathname.startsWith(previousPrefix);
  const file = pathname.slice((old ? previousPrefix : prefix).length) || 'index.html';
  const type = mime[path.extname(file)];
  if ((!old && !pathname.startsWith(prefix)) || file !== path.basename(file) || !type)
    return res.writeHead(404).end();
  requests.push(pathname);
  // Na segunda fase, a rede já tem o novo site, mas o SW continua preso na versão inicial.
  const previous = old && (stage === 'legacy' || (stage === 'stale' && file === 'sw.js'));
  const filename = path.join(old && !previous ? recovery : pointRoot, file);
  if (!(previous && legacy[file]) && !fs.existsSync(filename)) return res.writeHead(404).end();
  res.writeHead(200, { 'Content-Type': type, 'Cache-Control': 'no-store' });
  res.end(previous && legacy[file] ? legacy[file] : fs.readFileSync(filename));
});

(async () => {
  let ctx;
  try {
    await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
    const origin = 'http://127.0.0.1:' + server.address().port, url = origin + prefix;
    const oldUrl = origin + previousPrefix;
    ctx = await chromium.launchPersistentContext('', {
      executablePath: process.env.CHROMIUM_PATH ||
        (fs.existsSync('/usr/bin/chromium') ? '/usr/bin/chromium' : undefined),
      userAgent: 'Mozilla/5.0 (Linux; Android 14; wv) AppleWebKit/537.36 Mobile',
      viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true,
      args: ['--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']
    });
    await ctx.route('**/*', r => new URL(r.request().url()).origin === origin ? r.continue() : r.abort());
    const page = ctx.pages()[0], cdp = await ctx.newCDPSession(page);
    await page.addInitScript(() => {
      // A janela do app antigo não oferece instalação nativa nem deve
      // modificar a área de transferência do dispositivo que roda o teste.
      window.addEventListener('beforeinstallprompt', e => {
        e.preventDefault();
        e.stopImmediatePropagation();
      });
      Object.defineProperty(navigator, 'clipboard', { value: {
        async writeText(text) { window.copied = text; }
      } });
    });
    const open = async (target) => {
      const response = await page.goto(target, { waitUntil: 'domcontentloaded' });
      assert.equal(response.status(), 200);
      assert.equal(page.url(), target);
      return response;
    };
    await open(oldUrl);
    const pins = JSON.stringify([{ label: 'Favorito', lat: -22.98, lon: -43.2 }]);
    await page.evaluate(async pins => {
      localStorage.setItem('tnp-pins', pins);
      localStorage.setItem('tnc-test', 'mantido');
      await (await caches.open('tnc-v34-app')).put('../', new Response('Caminho'));
      await caches.open('ponto-v0123456789abcdef');
      await caches.open('ponto-voutros');
      await navigator.serviceWorker.register('../sw.js');
      await navigator.serviceWorker.register('./sw.js', { updateViaCache: 'none' });
    }, pins);
    await page.waitForFunction(sw => navigator.serviceWorker.controller?.scriptURL === sw, oldUrl + 'sw.js');
    stage = 'stale';
    requests.length = 0;
    for (const suffix of ['', '?app=ponto', 'index.html?app=ponto']) {
      assert.equal((await open(oldUrl + suffix)).fromServiceWorker(), true);
      assert.equal(await page.locator('#legacy').count(), 1);
      assert.equal((await cdp.send('Page.getAppId')).appId, origin + '/');
    }
    assert.ok(!requests.includes(previousPrefix) && !requests.includes(previousPrefix + 'index.html'));
    assert.equal(await page.evaluate(async () => (await (await fetch('manifest.webmanifest')).json()).id), './');
    assert.equal((await open(url + 'android.html')).fromServiceWorker(), false);
    assert.equal(await page.locator('#open-chrome').count(), 0);
    await page.tap('#copy-install');
    assert.equal(await page.evaluate(() => window.copied), url + 'android.html');
    const installer = await cdp.send('Page.getAppManifest');
    assert.deepEqual(installer.errors, []);
    assert.equal(installer.url, url + 'instalar.webmanifest');
    assert.ok(requests.includes(prefix + 'instalar.webmanifest'));
    assert.equal(installer.manifest.id, url);
    assert.equal(installer.manifest.scope, url);
    assert.equal((await cdp.send('Page.getAppId')).appId, url);
    assert.deepEqual((await cdp.send('Page.getInstallabilityErrors')).installabilityErrors, []);
    await page.waitForFunction(sw => navigator.serviceWorker.controller?.scriptURL === sw &&
      navigator.serviceWorker.controller.state === 'activated', url + 'sw.js');
    const keys = await page.evaluate(() => caches.keys());
    const newCache = keys.find(k => k.startsWith('tnp-v'));
    assert.ok(newCache && keys.includes(oldCache) && keys.includes('ponto-v0123456789abcdef'),
      'os caches novos e antigos devem coexistir antes da recuperação');

    stage = 'current';
    // Dispara a atualização antiga sem depender da cadência do Chromium.
    await page.evaluate(async oldUrl => {
      const old = await navigator.serviceWorker.getRegistration(oldUrl);
      if (old?.scope !== oldUrl) throw Error('Registro antigo não encontrado');
      await old.update();
      // update() pode resolver antes que activate apague os caches e desregistre o SW.
      const until = performance.now() + 30000;
      while ((await navigator.serviceWorker.getRegistrations()).some(r => r.scope === oldUrl) ||
             (await caches.keys()).some(k => /^ponto-v[0-9a-f]{16}$/.test(k))) {
        if (performance.now() > until) throw Error('A recuperação do Ponto antigo não terminou');
        await new Promise(resolve => setTimeout(resolve, 50));
      }
    }, oldUrl);
    assert.ok(await page.evaluate(() => caches.has('ponto-voutros')));
    for (const suffix of ['', 'index.html?app=ponto']) {
      await open(oldUrl + suffix);
      assert.equal(await page.locator('#legacy').count(), 0);
      assert.equal(await page.locator('#back-route').evaluate(a => a.href), origin + route + 'index.html');
      assert.equal(await page.locator('#open-point').evaluate(a => a.href), url);
    }
    await open(url);
    assert.equal((await cdp.send('Page.getAppId')).appId, url);
    assert.equal(await page.evaluate(async () => (await (await fetch('manifest.webmanifest')).json()).id), prefix);
    assert.deepEqual(await page.evaluate(async () =>
      (await navigator.serviceWorker.getRegistrations()).map(r => r.scope).sort()), [origin + route, url].sort());
    assert.deepEqual(await page.evaluate(async ({ route, newCache }) => [
      localStorage.getItem('tnp-pins'), localStorage.getItem('tnc-test'),
      await (await caches.match(route, { cacheName: 'tnc-v34-app' })).text(),
      !!(await caches.match('./', { cacheName: newCache }))
    ], { route, newCache }), [pins, 'mantido', 'Caminho', true]);
    console.log('OK · migração do Ponto, novo instalador Android, recuperação dos links e dados preservados.');
  } finally {
    await ctx?.close();
    server.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
