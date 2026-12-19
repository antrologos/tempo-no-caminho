const {open,planTrip} = require('./harness2');
const assert = require('node:assert/strict');
const fs = require('node:fs');
(async()=>{
  const {page,browser,log} = await open({viewport:{width:390,height:844},touch:true});
  try{
    const calls = [];
    await page.route(/ensemble-api\.open-meteo\.com.*weathernext/,async r=>{
      const u = new URL(r.request().url());
      calls.push(u);
      if(u.pathname.includes('meta.json')) return r.fulfill({json:{last_run_initialisation_time:1000,last_run_availability_time:1100}});
      const hour = Math.floor(Date.now()/3600000)*3600;
      return r.fulfill({json:{hourly_units:{time:'unixtime',precipitation:'mm',precipitation_p90:'mm'},
        hourly:{time:Array.from({length:96},(_,i)=>hour+3600*i),precipitation:Array(96).fill(1.7),precipitation_p90:Array(96).fill(3.2)}}});
    });
    await planTrip(page);
    await page.locator('[data-sheet=full]').first().click();
    await page.locator('#wn-panel > summary').click({timeout:7000});
    assert.equal(calls.length,0);
    const state = ()=>page.evaluate(()=>JSON.stringify(window.__tempoNoCaminho.S.trip.pts.map(p=>[p.pop,p.th,p.gust])));
    const before = await state();
    await page.locator('#wn-check').click({timeout:7000});
    await page.waitForFunction(()=>document.querySelector('#wn-result').textContent.includes('P90'),null,{timeout:7500});
    const text = await page.locator('#wn-result').innerText();
    assert.match(text,/1,7 mm/); assert.match(text,/3,2 mm/);
    assert.equal(await state(),before); assert.equal(calls.length,2);
    const q = calls.find(u=>u.pathname.includes('/ensemble')).searchParams;
    assert.equal(q.get('models'),'google_weathernext3_ensemble_mean');
    assert(!q.has('key') && !q.get('latitude').includes(','));
    for(const width of [320,390,768,1440]){
      await page.setViewportSize({width,height:844});
      await page.waitForTimeout(300);
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'largura '+width);
      if(process.env.TNC_SHOTS){
        fs.mkdirSync('shots',{recursive:true});
        await page.screenshot({path:'shots/wn-'+width+'.png'});
      }
    }
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror')),[]);
    console.log('OK · comparação independente do WeatherNext 3 e larguras 320, 390, 768 e 1440.');
  }finally{ await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
