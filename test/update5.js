/* Servidor efêmero com o shell anterior e o build atual. Sem serviços externos. */
const {chromium} = require('playwright');
const http = require('node:http'), fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const root = path.join(__dirname,'../docs');
let latest = false;
const server = http.createServer((req,res) => {
  const file = path.basename(req.url.split('?')[0]) || 'index.html';
  if(!['index.html','sw.js','manifest.webmanifest','icon-192.png','icon-512.png','icon-maskable-512.png'].includes(file)){res.writeHead(404);res.end();return;}
  const body = fs.readFileSync(path.join(!latest && process.env.TNC_OLD ? process.env.TNC_OLD : root,file));
  const mime = {'.html':'text/html; charset=utf-8','.js':'application/javascript','.webmanifest':'application/manifest+json','.png':'image/png'};
  res.writeHead(200, {'Content-Type':mime[path.extname(file)],'Cache-Control':'no-cache'});
  if(!latest && !process.env.TNC_OLD && !file.endsWith('png')){
    res.end(body.toString().replace(/name="app-version" content="[0-9.]+"/,'name="app-version" content="5.7.1"').replace(/tnc-v\d+/g,'tnc-v27'));
  }else res.end(body);
});
(async()=>{
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH ||
    (!fs.existsSync(chromium.executablePath()) && fs.existsSync('/usr/bin/chromium') ? '/usr/bin/chromium' : undefined)});
  try{
    const ctx = await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
    const page = await ctx.newPage(), errors = [];
    page.on('pageerror',e=>errors.push(e.message));
    await ctx.route('**/*',r=>new URL(r.request().url()).hostname === '127.0.0.1' ? r.continue() : r.abort());
    const url = 'http://127.0.0.1:' + server.address().port + '/';
    const version = () => page.locator('meta[name="app-version"]').getAttribute('content');
    await page.goto(url); assert.equal(await version(),'5.7.1');
    await page.waitForFunction(()=>!!navigator.serviceWorker.controller);
    await page.evaluate(()=>{
      localStorage.setItem('tnc-gkey','key-test');
      localStorage.setItem('tempo-no-caminho:viagens','[]');
      localStorage.setItem('tnc-conf-v1',JSON.stringify({recs:[{id:'old',made:1,rows:[[1,2,3,0.97,null,null,null,0,0.97,null]]}]}));
    });
    latest = true;
    const check = await page.evaluate(()=>window.__tempoNoCaminho.Updater.check());
    assert(check.has); assert.equal(check.latest,'5.8');
    await page.evaluate(()=>{ void window.__tempoNoCaminho.Updater.apply(); });
    await page.waitForFunction(v=>document.querySelector('meta[name="app-version"]')?.content===v,check.latest);
    await page.waitForFunction(async()=> (await caches.keys()).includes('tnc-v28-app') && !(await caches.keys()).includes('tnc-v27-app'));
    assert.deepEqual(await page.evaluate(()=>['tnc-gkey','tempo-no-caminho:viagens','tnc-conf-v1'].map(k=>localStorage.getItem(k))),['key-test','[]',null]);
    const link = page.locator('#coverage-sec h3 a');
    assert.equal(await link.textContent(), 'Cobertura das estações');
    assert.equal(await link.getAttribute('href'), 'https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/coverage.md');
    assert.match(await page.locator('#coverage-sec p').textContent(), /experimental.*disponibilidade/);
    await ctx.setOffline(true);
    await page.reload({waitUntil:'domcontentloaded'});
    assert.equal(await version(),check.latest);
    await page.waitForFunction(()=>window.__tempoNoCaminho?.S.demo);
    assert.deepEqual(errors,[]);
    console.log('OK · aplicação 5.7.1 → ' + check.latest + ', chave local, migração do histórico e reabertura offline.');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>server.close());
