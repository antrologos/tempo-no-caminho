/* Servidor efêmero com o shell anterior e o build atual. Sem serviços externos. */
const {chromium} = require('playwright');
const http = require('node:http'), fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const root = process.env.TNC_DOCS || path.join(__dirname,'../docs');
let latest = false, offline = false;
const localFiles = ['local/index.html','local/maplibre-gl.css','local/maplibre-gl.js','local/icon.svg'];
const server = http.createServer((req,res) => {
  // O Chromium pode deixar o SW usar a rede mesmo com setOffline(true).
  if(offline) return res.destroy();
  const file = req.url.split('?')[0].slice(1) || 'index.html';
  if(!['index.html','sw.js','manifest.webmanifest','icon-192.png','icon-512.png','icon-maskable-512.png',...localFiles].includes(file)){res.writeHead(404);res.end();return;}
  const body = fs.readFileSync(path.join(!latest && process.env.TNC_OLD ? process.env.TNC_OLD : root,file));
  const mime = {'.html':'text/html; charset=utf-8','.js':'application/javascript','.webmanifest':'application/manifest+json','.png':'image/png','.css':'text/css','.svg':'image/svg+xml'};
  res.writeHead(200, {'Content-Type':mime[path.extname(file)],'Cache-Control':'no-cache'});
  if(!latest && !process.env.TNC_OLD && ['index.html','sw.js'].includes(file)){
    res.end(body.toString().replace(/name="app-version" content="[0-9.]+"/,'name="app-version" content="5.14"').replace(/tnc-v\d+/g,'tnc-v34'));
  }else res.end(body);
});
(async()=>{
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const browser = await chromium.launch({args:['--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'],executablePath: process.env.CHROMIUM_PATH ||
    (!fs.existsSync(chromium.executablePath()) && fs.existsSync('/usr/bin/chromium') ? '/usr/bin/chromium' : undefined)});
  try{
    const ctx = await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
    const page = await ctx.newPage(), errors = [];
    page.on('pageerror',e=>errors.push(e.message));
    const url = 'http://127.0.0.1:' + server.address().port + '/';
    const version = () => page.locator('meta[name="app-version"]').getAttribute('content');
    const previous = process.env.TNC_OLD ?
      fs.readFileSync(path.join(process.env.TNC_OLD,'index.html'),'utf8').match(/name="app-version" content="([0-9.]+)"/)[1] : '5.14';
    const oldCache = process.env.TNC_OLD ?
      fs.readFileSync(path.join(process.env.TNC_OLD,'sw.js'),'utf8').match(/tnc-v[0-9]+/)[0] : 'tnc-v34';
    await page.goto(url); assert.equal(await version(),previous);
    await page.waitForFunction(()=>!!navigator.serviceWorker.controller);
    const search='https://photon.komoot.io/api/?q=Rua+de+teste&lat=-22.9020&lon=-43.1820';
    const saved=JSON.stringify([{from:{label:'Rio de Janeiro',detail:'RJ',lat:-22.9,lon:-43.2},
      to:{label:'São Paulo',detail:'SP',lat:-23.55,lon:-46.63},via:[],mode:'car',slack:0}]);
    const cached=()=>page.evaluate(async q=>!!await caches.match(q),search);
    const places=JSON.stringify([{p:JSON.parse(saved)[0].to,at:Date.now()-86400000,uses:3,role:'to'}]);
    await page.evaluate(async ({search,saved,places,oldCache})=>{
      localStorage.setItem('tnc-lugares-v1',places);
      const old=await caches.open(oldCache+'-lugares');
      await old.put(search,new Response('{"features":[]}'));
      localStorage.setItem('tnc-gkey','key-test');
      localStorage.setItem('tempo-no-caminho:viagens',saved);
      localStorage.setItem('tnc-conf-v1',JSON.stringify({recs:[{id:'old',made:1,rows:[[1,2,3,0.97,null,null,null,0,0.97,null]]}]}));
    },{search,saved,places,oldCache});
    assert.equal(await cached(),true);
    // A atualização parte da versão em uso. Uma recarga durante as consultas de
    // inicialização pode deixar o Chromium aguardando o worker anterior.
    await page.waitForFunction(()=>window.__tempoNoCaminho?.S.demo);
    await page.waitForLoadState('networkidle');
    latest = true;
    const check = await page.evaluate(()=>window.__tempoNoCaminho.Updater.check());
    assert(check.has); assert.equal(check.latest,'5.17.0');
    await page.evaluate(()=>{ void window.__tempoNoCaminho.Updater.apply(); });
    await page.waitForFunction(v=>document.querySelector('meta[name="app-version"]')?.content===v,check.latest);
    // O documento novo pode abrir antes de o evento activate concluir a limpeza.
    const deadline=Date.now()+30000;
    let keys;
    do{
      keys=await page.evaluate(()=>caches.keys());
      if(keys.includes('tnc-v43-app') && !keys.some(k=>k.startsWith(oldCache+'-'))) break;
      await page.waitForTimeout(100);
    }while(Date.now()<deadline);
    assert.ok(keys.includes('tnc-v43-app') && !keys.some(k=>k.startsWith(oldCache+'-')),keys.join(', '));
    const localCached = await page.evaluate(async () => {
      const shell = await caches.open('tnc-v43-app');
      return (await shell.keys()).map(r=>new URL(r.url).pathname.slice(1)).filter(f=>f.startsWith('local/')).sort();
    });
    assert.deepEqual(localCached,localFiles.slice().sort());
    assert.equal(await cached(),false);
    assert.deepEqual(await page.evaluate(()=>['tnc-gkey','tempo-no-caminho:viagens','tnc-conf-v1'].map(k=>localStorage.getItem(k))),['key-test',saved,null]);
    assert.equal(await page.evaluate(()=>localStorage.getItem('tnc-lugares-v1')),places);
    assert.match(await page.locator('#places-sec').innerText(), /dois anos/);
    const link = page.locator('#coverage-sec h3 a');
    assert.equal(await link.textContent(), 'Cobertura das estações');
    assert.equal(await link.getAttribute('href'), 'https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/coverage.md');
    assert.match(await page.locator('#coverage-sec p').first().textContent(), /experimental.*disponibilidade/);
    assert.equal(await page.locator('#coverage-sec a[href$="/world.md"]').count(),1);
    assert.equal(await page.locator('#about a[href$="/tree/lab-google"]').count(),1);
    assert.match(await page.locator('#about').textContent(),/cinco locais com pluviômetros.*mesmas 12 horas/);
    offline = true;
    await ctx.setOffline(true);
    await page.reload({waitUntil:'domcontentloaded'});
    assert.equal(await version(),check.latest);
    await page.waitForFunction(()=>window.__tempoNoCaminho?.S.demo);
    assert.equal(await cached(),false);
    assert.equal(await page.evaluate(()=>localStorage.getItem('tempo-no-caminho:viagens')),saved);
    const frame = await page.evaluate(async () => {
      const response = await fetch('local/index.html');
      const doc = new DOMParser().parseFromString(await response.text(), 'text/html');
      return {ok:response.ok, map:!!doc.querySelector('#map'), manifest:!!doc.querySelector('link[rel="manifest"]')};
    });
    assert.deepEqual(frame,{ok:true,map:true,manifest:false});
    assert.deepEqual(errors,[]);
    console.log('OK · aplicação '+previous+' → ' + check.latest + ', histórico de lugares, limpeza do cache, viagem salva, chave local, migração do diário e reabertura offline.');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>server.close());
