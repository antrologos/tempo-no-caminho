/* Gráfico experimental durante o planejamento com a Weather API como principal. */
const {open,planTrip} = require('./harness2');
const assert = require('node:assert/strict');
const live=process.env.TNC_WN_LIVE==='1';
(async()=>{
  const {page,browser,log} = await open({viewport:{width:390,height:844},touch:true,dark:true});
  try{
    await page.addInitScript(()=>localStorage.setItem('tnc-gkey','AIza-x'));
    await page.reload();
    const calls = [];
    await page.route(/ensemble-api\.open-meteo\.com.*weathernext/,async r=>{
      const u = new URL(r.request().url());
      calls.push(u);
      if(live) return r.continue();
      if(u.pathname.includes('meta.json')) return r.fulfill({json:{last_run_initialisation_time:1000,last_run_availability_time:1100}});
      const q=u.searchParams, hour=Date.parse(q.get('start_date')+'T00:00:00Z')/1000;
      const lats=q.get('latitude').split(','),lons=q.get('longitude').split(',');
      const docs=lats.map((lat,i)=>({latitude:+lat,longitude:+lons[i],utc_offset_seconds:0,
        hourly_units:{time:'unixtime',precipitation:'mm',precipitation_p90:'mm'},
        hourly:{time:Array.from({length:96},(_,i)=>hour+3600*i),precipitation:Array(96).fill(1.7),precipitation_p90:Array(96).fill(3.2)}}));
      return r.fulfill({json:docs.length===1?docs[0]:docs});
    });
    await planTrip(page);
    await page.waitForFunction(()=>{const s=window.__tempoNoCaminho.S;return s.gOnly && s.trip.prim==='g' && s.route.google;});
    const state=()=>page.evaluate(()=>JSON.stringify(window.__tempoNoCaminho.S.trip.pts.map(p=>[p.pop,p.gqpf,p.th,p.gust,p.risks])));
    const before=await state();
    const coordinates=await page.evaluate(()=>{const {S}=window.__tempoNoCaminho;return [S.from,S.to].map(p=>[p.lat.toFixed(4),p.lon.toFixed(4)]);});
    await page.locator('#sheetbar button[data-sheet=full]').click();
    await page.locator('#wn-chart-open').tap({timeout:9000});
    assert.equal(calls.length,0);
    assert.equal(await page.locator('#wn-place option').count(),2);
    await page.locator('#wn-place').selectOption('1');
    await page.locator('#wn-chart-one').click({timeout:7000});
    await page.waitForSelector('#wn-plot svg',{timeout:25000});
    assert.equal(await page.locator('#wn-plot tbody tr').count(),7);
    assert.equal(await state(),before);
    if(!live){
      assert(await page.locator('#wn-var-1').isDisabled());
      assert(await page.locator('#wn-var-2').isDisabled());
      assert.match(await page.locator('#wn-plot').textContent(),/1,7 mm/);
      assert.match(await page.locator('#wn-plot tbody').textContent(),/3,2/);
    }
    await page.locator('#wn-change').click();
    await page.locator('#wn-chart-trip').click();
    await page.waitForSelector('#wn-plot svg',{timeout:25000});
    assert.equal(await page.locator('#wn-plot tbody tr').count(),2);
    const data=calls.filter(u=>u.pathname.includes('/ensemble'));
    assert.equal(data.length,2);
    assert.deepEqual(data.map(u=>[u.searchParams.get('latitude'),u.searchParams.get('longitude')]),
      [coordinates[1], [coordinates.map(c=>c[0]).join(','),coordinates.map(c=>c[1]).join(',')]]);
    assert(calls.every(u=>!u.toString().includes('AIza')&&!u.searchParams.has('key')));
    assert.equal(await state(),before);
    if(process.env.TNC_SHOTS) await page.screenshot({path:'/tmp/tnc53/google.png'});
    await page.locator('#chart-main').click();
    assert(await page.locator('#ruler-chart').isVisible());
    assert(await page.locator('#wn-plot').isHidden());
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror')),[]);
    console.log('OK · Google simulado, comparação individual e entre locais, sem envio da rota ou da chave.',live?'WeatherNext real':'WeatherNext simulado');
  }finally{ await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
