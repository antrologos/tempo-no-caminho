/* O Chromium resolve o id do manifesto pela origem e não pela pasta do app.
   Usar o caminho real do Pages e um perfil novo (anônimo impede instalar).
   Com --install, testar também instalação e abertura no Chromium de desktop Linux,
   com HOME e perfil temporários. */
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs'), os = require('node:os'), path = require('node:path'), http = require('node:http');
const root = process.env.TNC_DOCS || path.join(__dirname, '../docs');
const prefix = '/tempo-no-caminho/';
const install = process.argv.includes('--install');
const mime = {
  '.html': 'text/html; charset=utf-8', '.webmanifest': 'application/manifest+json',
  '.js': 'application/javascript', '.png': 'image/png', '.css': 'text/css'
};
const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1');
  if (!url.pathname.startsWith(prefix)) return res.writeHead(404).end();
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
    for (const [manifestId, installUrlOrBundleUrl] of [[route.id, route.url], [point.id, point.url]]) {
      await cdp.send('PWA.install', { manifestId, installUrlOrBundleUrl });
      installed.push(manifestId);
    }
    const { targetId: routeId } = await cdp.send('PWA.launch', { manifestId: route.id });
    const { targetId: pointId } = await cdp.send('PWA.launch', { manifestId: point.id });
    assert.ok(routeId && pointId && routeId !== pointId);
    await assert.rejects(cdp.send('PWA.launch', { manifestId: route.id, url: point.url }), /not in the scope/);
  } finally {
    for (const manifestId of installed) await cdp.send('PWA.uninstall', { manifestId });
  }
  console.log('OK · instalação simultânea, aberturas independentes e recusa do link do Ponto pelo Caminho.');
}

(async () => {
  if (install) assert.equal(process.platform, 'linux', 'Instalação opcional com perfil Linux isolado');
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'tnc-pwa-'));
  let ctx;
  try {
    await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
    const origin = 'http://127.0.0.1:' + server.address().port;
    const url = origin + prefix;
    const route = { url, id: origin + '/', scope: url + 'index.html', start: url + 'index.html' };
    const point = { url: url + 'ponto/', id: url + 'ponto/', scope: url + 'ponto/', start: url + 'ponto/?app=ponto' };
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
    for (const [app, target] of [[route, url], [route, deepLink], [point, point.url]]) {
      await page.goto(target);
      await page.waitForFunction((sw) => navigator.serviceWorker.controller?.scriptURL === sw, app.url + 'sw.js');
      assert.equal(page.url(), target);
      const { manifest, errors } = await cdp.send('Page.getAppManifest');
      assert.deepEqual(errors, []);
      assert.equal(manifest.scope, app.scope);
      assert.equal(manifest.startUrl, app.start);
      assert.equal((await cdp.send('Page.getAppId')).appId, app.id);
      assert.deepEqual((await cdp.send('Page.getInstallabilityErrors')).installabilityErrors, []);
    }
    assert.ok(!point.url.startsWith(route.scope));
    console.log('OK · IDs, escopos, links, instalabilidade e controle dos dois aplicativos no Pages local.');
    if (install) await installAndLaunch(ctx.browser(), route, point);
  } finally {
    await ctx?.close();
    server.close();
    fs.rmSync(tmp, { recursive: true, force: true });
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
