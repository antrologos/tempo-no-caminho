const {open,planTrip}=require('./harness2');
const assert=require('node:assert/strict');
const live=process.env.TNC_WN_LIVE==='1';
(async()=>{
  const {page,browser,log}=await open({viewport:{width:390,height:844},touch:true});
  try{
    let mode='valid';
    const requests=[];
    await page.route(/ensemble-api\.open-meteo\.com.*weathernext/,async r=>{
      const q=new URL(r.request().url()).searchParams;
      requests.push(q);
      if(live) return r.continue();
      const lats=q.get('latitude').split(','), lons=q.get('longitude').split(',');
      const hour=Date.parse(q.get('start_date')+'T00:00:00Z')/1000;
      const data=lats.map((lat,k)=>({latitude:mode==='far'?1:+lat,longitude:+lons[k],utc_offset_seconds:0,location_id:k,
        hourly_units:{time:'unixtime',precipitation:'mm',precipitation_p10:'mm',precipitation_p50:'mm',precipitation_p90:'mm'},
        hourly:{time:Array.from({length:72},(_,i)=>hour+i*3600),precipitation:Array(72).fill(k?2.8:0),
          precipitation_p10:Array(72).fill(0),precipitation_p50:Array(72).fill(k?1.8:0),precipitation_p90:Array(72).fill(k?5.1:0)}}));
      return r.fulfill({json:data.length===1?data[0]:data});
    });
    await planTrip(page);
    await page.locator('#sheetbar button[data-sheet=full]').click();
    if(!live){
      await page.evaluate(()=>{
        const {S}=window.__tempoNoCaminho;
        Object.assign(S.trip.pts[0],{per:null,n:0,med:null,max:null});
      });
      await page.locator('#models > summary').click({timeout:8000});
      await page.waitForSelector('#models-chart svg',{timeout:5000});
      assert.match(await page.locator('#models-chart').textContent(),/Sem dado do modelo/);
      await page.locator('#models > summary').click();
    }
    await page.locator('#sheetbar button[data-sheet=half]').click();
    await page.locator('#wn-chart-open').click({timeout:8000});
    assert.equal(await page.locator('#layout').getAttribute('data-sheet'),'full');
    assert(await page.locator('#wn-chart-panel[open] > summary').isVisible());
    const state=()=>page.evaluate(()=>JSON.stringify(window.__tempoNoCaminho.S.trip.pts.map(p=>[p.pop,p.gqpf,p.risks])));
    const before=await state();
    assert.equal(requests.length,0);
    const click=async sel=>{
      await page.locator(sel).click({timeout:8000});
      await page.waitForFunction(()=>!document.querySelector('#wn-chart-one').disabled,null,{timeout:40000});
    };
    await click('#wn-chart-one');
    const rows=page.locator('#wn-plot tbody tr');
    assert.equal(await rows.count(),7,await page.locator('#wn-chart-status').innerText());
    assert.equal(requests.length,1);
    assert.equal(requests[0].get('latitude').split(',').length,1);
    await click('#wn-chart-trip');
    assert.equal(await rows.count(),20,await page.locator('#wn-chart-status').innerText());
    assert.equal(requests.length,3);
    assert.equal(await state(),before);
    assert(requests.every(q=>q.get('models')==='google_weathernext3_ensemble_mean' && !q.has('key')));
    await page.locator('#wn-plot .wn-table > summary').click();
    if(!live){
      assert.match(await rows.first().innerText(),/0,0/);
      assert.match(await rows.nth(1).innerText(),/5,1/);
    }
    for(const width of [320,390,768,1440]){
      await page.setViewportSize({width,height:844});
      if(width>=900) await page.locator('#dtabs [data-tab=grafico]').click();
      await page.waitForTimeout(300);
      assert(await page.locator('#wn-chart-panel').isVisible());
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'largura '+width);
      if(process.env.TNC_SHOTS) await page.locator('#wn-chart-panel').screenshot({path:'/tmp/wn52-'+width+'.png'});
    }
    await page.setViewportSize({width:390,height:844});
    if(!live){
      mode='far';await click('#wn-chart-one');
      assert.equal(await rows.count(),0);
      assert.match(await page.locator('#wn-chart-status').innerText(),/indisponível/);
    }
    await page.evaluate(()=>{
      const {S,WNChart}=window.__tempoNoCaminho;
      S.route.google=true;WNChart.sync();
    });
    assert(await page.locator('#wn-chart-trip').isHidden());
    assert.equal(await rows.count(),0);
    if(!live){
      await page.evaluate(()=>{
        const {Live}=window.__tempoNoCaminho;
        Live.on=()=>true;
        window.__tempoNoCaminho.WeatherNext.sync();
        window.__tempoNoCaminho.WNChart.sync();
      });
      assert(await page.locator('#wn-chart-panel').isHidden());
      assert(await page.locator('#wn-chart-open').isHidden());
      assert(await page.locator('#wn-panel').isHidden());
    }
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror')),[]);
    console.log('OK · gráfico WeatherNext, ponto, trajeto aberto, limites e ausência de efeito nos riscos.',live?'API real':'simulado');
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
