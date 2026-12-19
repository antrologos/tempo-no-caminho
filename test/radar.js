/* Consulta isolada do RainViewer com relógio, GPS e mosaicos simulados. */
const {open,planTrip} = require('./harness2');
const assert = require('node:assert/strict');
const H = 'https://tilecache.rainviewer.com';
const RV = 'https://api.rainviewer.com/public/weather-maps.json';
(async()=>{
  const {page,browser,log} = await open({viewport:{width:390,height:844},touch:true});
  try{
    const calls = [];
    let clock = 0, dark = false, stale = false, failMask = false, blockPrevious = false, skip = false;
    const pngs = await page.evaluate(() => [0,1].map(black => {
      const c = document.createElement('canvas'); c.width = c.height = 512;
      if(black) c.getContext('2d').fillRect(0,0,512,512);
      return c.toDataURL().split(',')[1];
    }));
    await page.route(/https:\/\/(api|tilecache)\.rainviewer\.com\//, async r => {
      const url = r.request().url();
      const headers = {'Access-Control-Allow-Origin':'*'};
      calls.push(url);
      if(url === RV){
        const t = Math.floor((Date.now()+clock)/1000) - 100 - (stale ? 2000 : 0);
        const past = Array.from({length:7},(_,i)=>({time:t-i*600,path:'/v2/radar/898a7b47a06'+i}));
        past.push({...past[0]}, {time:t+10000,path:'/v2/radar/f1234567'},
                  {time:t-6,path:'/v2/radar/e0?url=evil'}, {time:t-20,path:'//bad.example/image'});
        return r.fulfill({json:{generated:Math.floor((Date.now()+clock)/1000),host:H,radar:{past,nowcast:past}},headers});
      }
      if(failMask && url.includes('coverage')) return r.abort();
      if(blockPrevious && /a061\//.test(url)) return r.abort();
      if(skip) return r.abort();
      const png = pngs[dark && url.includes('coverage') ? 1 : 0];
      return r.fulfill({contentType:'image/png',body:Buffer.from(png,'base64'),headers});
    });
    await planTrip(page);
    await page.locator('[data-sheet=full]').first().click();
    const q = name => page.locator('#radar-'+name);
    const button = q('check');
    await page.locator('#radar-panel > summary').click({timeout:7000});
    const load = async () => {
      await button.click();
      await page.waitForFunction(()=>!document.querySelector('#radar-check').disabled);
    };
    const weather = () => page.evaluate(()=>JSON.stringify(window.__tempoNoCaminho.S.trip.pts.map(p=>[p.pop,p.th,p.gust])));
    const before = await weather();
    assert.equal(calls.length,0);
    await load();
    assert.equal(calls.length,8);
    assert.equal(await q('focus').inputValue(),'scrub');
    assert.equal(await q('slider').inputValue(),'5');
    assert.equal(await q('view').isVisible(),true);
    const last = await q('time').innerText();
    assert.match(await q('status').innerText(),/aproximada/);
    assert.match(await q('frame').innerText(),/mais recente/);
    assert(calls.slice(1).every(u=>u.startsWith(H+'/v2/') && /\/512\/7\/-?\d+\.[05]\/-?\d+\.[05]\/([02])\/0_0.png$/.test(u)));
    assert.equal(new Set(calls).size,8);
    assert.equal(before,await weather());
    await q('play').click();
    assert.notEqual(await q('time').innerText(),last);
    await q('play').click();
    await q('slider').press('End');
    assert.equal(await q('time').innerText(),last);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    if(process.env.RADAR_SHOT) await q('panel').screenshot({path:process.env.RADAR_SHOT});
    // A hora é a do mosaico. Um catálogo antigo ou de outro host não serve.
    const invalid = await page.evaluate(() => {
      const r = window.__tempoNoCaminho.Radar;
      const generated = Math.floor(Date.now()/1000);
      const doc = {host:'https://tilecache.rainviewer.com',generated,radar:{past:[{time:generated-600,path:'/v2/radar/80808080'}]}};
      const a = r.region({lat:-23.55,lon:-46.63});
      const gap = {past:[...doc.radar.past,{time:generated-1800,path:'/v2/radar/12345678'}]};
      return [r.timeline({...doc,radar:gap}).length,r.timeline({...doc,host:'https://tilecache.rainviewer.com.invalid'}).length,
        r.timeline({...doc,generated:generated-7200}).length,r.timeline(doc).length,
        a.center[0] < 256, a.center[1] > 256, a.scale > 1.7 && a.scale < 1.85];
    });
    assert.deepEqual(invalid,[1,0,0,1,true,true,true]);
    // O relógio avança além do prazo e o último quadro precisa sair da tela.
    stale = true; clock = 31*60000;
    await page.evaluate(()=>{
      const now = Date.now;
      Date.now = () => now()+31*60000;
      document.dispatchEvent(new Event('visibilitychange'));
    });
    await page.waitForFunction(()=>document.querySelector('#radar-status').textContent.includes('Sem mosaico'));
    assert.equal(calls.length,9);
    assert.equal(await q('view').isVisible(),false);
    stale=false; dark=true;
    await q('focus').selectOption('to');
    await load();
    assert.match(await q('status').innerText(),/fora da cobertura/);
    failMask=true; blockPrevious=true;
    await load();
    assert.match(await q('status').innerText(),/Cobertura desconhecida/);
    assert(await q('play').isDisabled());
    skip=true;
    await load();
    assert(await q('view').isHidden());
    assert.match(await q('status').innerText(),/indisponível/);
    await page.locator('#radar-panel > summary').click();
    const total = calls.length;
    await page.evaluate(()=>document.dispatchEvent(new Event('visibilitychange')));
    assert.equal(calls.length,total);
    assert.equal(await weather(),before);
    // Testa de novo com rota e mapa do Google. Sem régua, linha da rota ou chave no pedido.
    await page.evaluate(()=>{
      localStorage.setItem('tnc-gkey','chave-simulada');
      history.replaceState(null,'',location.pathname);
    });
    clock=0; calls.length=0; blockPrevious=failMask=skip=dark=false;
    await page.reload();
    await planTrip(page);
    assert(await page.evaluate(()=>window.__tempoNoCaminho.S.route.google));
    await page.locator('[data-sheet=full]').first().click();
    await page.locator('#radar-panel > summary').click();
    assert.equal(await page.locator('#radar-focus option[value=scrub]').count(),0);
    assert.equal(calls.length,0);
    await load();
    assert.equal(calls.length,8);
    assert(!calls.some(u=>u.includes('chave-simulada')));
    assert.doesNotMatch(await q('status').innerText(),/trajeto/);
    const routeLines = await page.evaluate(()=>{
      const c = document.getElementById('radar-canvas').getContext('2d');
      const raw=c.getImageData(0,0,512,512).data;
      let count=0;
      for(let i=0;i<raw.length;i+=4) if(raw[i]===21 && raw[i+1]===35 && raw[i+2]===53) count++;
      return count;
    });
    assert(routeLines < 320, 'só o marcador central é permitido no radar da rota Google');
    await q('focus').selectOption('gps');
    await page.context().grantPermissions(['geolocation']);
    await page.context().setGeolocation({latitude:-22.1234, longitude:-41.515,accuracy:42});
    await load();
    assert.match(await q('status').innerText(),/Posição obtida/);
    assert.equal(calls.length,16);
    assert(calls.slice(9).every(u=>u.includes('/-22.0/-41.5/')));
    const n=calls.length;
    await page.context().setGeolocation({latitude:-22.1234, longitude:-41.515,accuracy:2000});
    await load();
    assert.match(await q('status').innerText(),/GPS indisponível/);
    assert.equal(calls.length,n);
    await page.evaluate(()=>Object.defineProperty(navigator,'geolocation',{value:{
      getCurrentPosition:(ok,err)=>err({code:1})
    }}));
    await load();
    assert.match(await q('status').innerText(),/GPS indisponível/);
    assert(await q('view').isHidden());
    assert.equal(calls.length,n);
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror')),[]);
    console.log('OK · radar opcional, recência, local arredondado, cobertura, animação, expiração e falhas.');
  }finally{ await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
