/* O Chromium resolve o id do manifesto pela origem e não pela pasta do app.
   Usar o caminho real do Pages e um perfil novo (anônimo impede instalar).
   Com --install, testar também instalação e abertura no Chromium de desktop Linux,
   com HOME e perfil temporários. */
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs'), os = require('node:os'), path = require('node:path'), http = require('node:http');
const pointRoot = process.env.PONTO_DOCS || path.resolve(__dirname, '../../tempo-no-ponto/docs');
if (!fs.existsSync(path.join(pointRoot, 'index.html'))) {
  console.error('Tempo no Ponto ausente em ' + pointRoot +
    '. Indique a pasta com index.html usando PONTO_DOCS=/caminho/tempo-no-ponto/docs npm run test:integracao');
  process.exit(1);
}
const sites = [
  ['/tempo-no-caminho/', process.env.TNC_DOCS || path.join(__dirname, '../docs')],
  ['/tempo-no-ponto/', pointRoot]
];
const install = process.argv.includes('--install');
const mime = {
  '.html': 'text/html; charset=utf-8', '.webmanifest': 'application/manifest+json',
  '.js': 'application/javascript', '.png': 'image/png', '.css': 'text/css', '.svg': 'image/svg+xml'
};
const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1');
  const site = sites.find(([prefix]) => url.pathname.startsWith(prefix));
  if (!site) return res.writeHead(404).end();
  const [prefix, root] = site;
  const file = url.pathname.slice(prefix.length) + (url.pathname.endsWith('/') ? 'index.html' : '');
  const filename = path.join(root, file), type = mime[path.extname(file)];
  if (!type || !fs.existsSync(filename)) return res.writeHead(404).end();
  res.writeHead(200, { 'Content-Type': type, 'Cache-Control': 'no-cache' });
  res.end(fs.readFileSync(filename));
});

async function installAndLaunch(browser, route, point) {
  const cdp = await browser.newBrowserCDPSession();
  const installed = [];
  try {
    for (const [manifestId, installUrlOrBundleUrl] of [[route.id, route.url], [point.id, point.url + 'android.html']]) {
      await cdp.send('PWA.install', { manifestId, installUrlOrBundleUrl });
      installed.push(manifestId);
    }
    const { targetId: routeId } = await cdp.send('PWA.launch', { manifestId: route.id });
    const { targetId: pointId } = await cdp.send('PWA.launch', { manifestId: point.id });
    assert.ok(routeId && pointId && routeId !== pointId);
    for (const [app, other] of [[route, point], [point, route]]) {
      await assert.rejects(cdp.send('PWA.launch', { manifestId: app.id, url: other.start }), /not in the scope/);
    }
  } finally {
    for (const manifestId of installed) await cdp.send('PWA.uninstall', { manifestId });
  }
  console.log('OK · instalação simultânea e abertura independente, sem captura de links entre os aplicativos.');
}

(async () => {
  if (install) assert.equal(process.platform, 'linux', 'Instalação opcional com perfil Linux isolado');
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'tnc-pwa-'));
  let ctx;
  try {
    await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
    const origin = 'http://127.0.0.1:' + server.address().port;
    const url = origin + '/tempo-no-caminho/';
    const pointURL = origin + '/tempo-no-ponto/';
    const route = { url, id: origin + '/', scope: url + 'index.html', start: url + 'index.html' };
    const point = { url: pointURL, id: pointURL, scope: pointURL, start: pointURL + '?app=ponto' };
    const env = { ...process.env };
    for (const key of ['HOME', 'XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME']) {
      env[key] = path.join(tmp, key);
      fs.mkdirSync(env[key]);
    }
    ctx = await chromium.launchPersistentContext(path.join(tmp, 'profile'), {
      executablePath: process.env.CHROMIUM_PATH ||
        (fs.existsSync('/usr/bin/chromium') ? '/usr/bin/chromium' : undefined),
      viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, env,
      args: ['--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']
    });
    await ctx.route('**/*', r => new URL(r.request().url()).origin === origin ? r.continue() : r.abort());
    const page = await ctx.newPage(), cdp = await ctx.newCDPSession(page);
    const deepLink = route.start + '?via=teste#preservar';
    for (const [app, target] of [[route, url], [route, deepLink], [point, point.url + 'android.html'], [point, point.url]]) {
      assert.equal((await page.goto(target)).status(), 200, target);
      await page.waitForFunction((sw) => navigator.serviceWorker.controller?.scriptURL === sw, app.url + 'sw.js');
      assert.equal(page.url(), target);
      const { manifest, errors } = await cdp.send('Page.getAppManifest');
      assert.deepEqual(errors, []);
      assert.equal(manifest.scope, app.scope);
      assert.equal(manifest.startUrl, app.start);
      assert.equal((await cdp.send('Page.getAppId')).appId, app.id);
      assert.deepEqual((await cdp.send('Page.getInstallabilityErrors')).installabilityErrors, []);
    }
    // O escopo original do Caminho incluía toda a pasta /tempo-no-caminho/.
    assert.ok(!point.url.startsWith(route.url));
    const state = await page.evaluate(async () => ({
      scopes: (await navigator.serviceWorker.getRegistrations()).map(r => r.scope).sort(),
      stores: await Promise.all((await caches.keys()).map(async name => {
        const cache = await caches.open(name);
        return { name, urls: (await cache.keys()).map(r => r.url) };
      }))
    }));
    assert.deepEqual(state.scopes, [route.url, point.url].sort());
    for (const [app, other, prefix] of [[route, point, 'tnc-v'], [point, route, 'tnp-v']]) {
      const shell = state.stores.find(store => store.urls.includes(app.url));
      assert.ok(shell?.name.startsWith(prefix), JSON.stringify(state));
      assert.ok(shell.urls.includes(app.url + 'manifest.webmanifest'));
      assert.ok(!shell.urls.some(url => url.startsWith(other.url)));
    }
    await ctx.setOffline(true);
    for (const [app, title] of [[route, 'Tempo no caminho'], [point, 'Tempo no Ponto']]) {
      const response = await page.goto(app.start, { waitUntil: 'domcontentloaded' });
      assert.ok(response.fromServiceWorker() && response.ok());
      assert.equal(await page.title(), title);
      assert.equal(await page.evaluate(() => navigator.serviceWorker.controller?.scriptURL), app.url + 'sw.js');
    }
    // O atalho do manifesto abre o modo local no mesmo aplicativo, até sem rede.
    const manifest = JSON.parse(fs.readFileSync(path.join(sites[0][1], 'manifest.webmanifest'), 'utf8'));
    const shortcut = new URL(manifest.shortcuts.find(s => s.name === 'Tempo no Ponto').url, route.url).href;
    assert.equal(shortcut, route.start + '#ponto');
    const response = await page.goto(shortcut, {waitUntil:'domcontentloaded'});
    assert.ok(response.fromServiceWorker() && response.ok());
    await page.waitForFunction(() => !!document.querySelector('#point-frame')?.contentWindow?.PointBridge);
    const frame = page.frame({url:route.url + 'local/index.html'});
    assert.ok(frame);
    assert.equal(await frame.evaluate(() => navigator.serviceWorker.controller?.scriptURL), route.url + 'sw.js');
    assert.equal(await frame.locator('link[rel="manifest"]').count(), 0);
    assert.deepEqual(await page.evaluate(async () => (await navigator.serviceWorker.getRegistrations()).map(r=>r.scope).sort()),
      state.scopes);
    await ctx.setOffline(false);
    console.log('OK · IDs, escopos, links, instalabilidade, caches separados e aberturas offline no Pages local.');
    if (install) await installAndLaunch(ctx.browser(), route, point);
  } finally {
    await ctx?.close();
    server.close();
    fs.rmSync(tmp, { recursive: true, force: true });
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
