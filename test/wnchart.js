const {open,planTrip}=require('./harness2');
const assert=require('node:assert/strict');
const live=process.env.TNC_WN_LIVE==='1';
(async()=>{
  const {page,browser,log}=await open({viewport:{width:390,height:844},touch:true});
  try{
    let mode='valid', resume, started;
    const paused=new Promise(done=>{started=done;});
    const release=new Promise(done=>{resume=done;});
    const requests=[];
    await page.route(/ensemble-api\.open-meteo\.com.*weathernext/,async r=>{
      const q=new URL(r.request().url()).searchParams;
      if(r.request().url().includes('meta.json')) return r.fulfill({json:{}});
      requests.push(q);
      if(live) return r.continue();
      const lats=q.get('latitude').split(','), lons=q.get('longitude').split(',');
      const hour=Date.parse(q.get('start_date')+'T00:00:00Z')/1000;
      const data=lats.map((lat,k)=>({latitude:mode==='far'?1:+lat,longitude:+lons[k],utc_offset_seconds:0,location_id:k,
        hourly_units:{time:'unixtime',temperature_2m:'°C',wind_speed_10m:'km/h',precipitation:'mm',precipitation_p10:'mm',precipitation_p50:'mm',precipitation_p90:'mm'},
        hourly:{time:Array.from({length:72},(_,i)=>hour+i*3600),precipitation:Array(72).fill(k?2.8:0),
          temperature_2m:Array(72).fill(-2),wind_speed_10m:Array(72).fill(13),precipitation_p10:Array(72).fill(0),precipitation_p50:Array(72).fill(k?1.8:0),precipitation_p90:Array(72).fill(k?5.1:0)}}));
      if(mode==='gap'){
        for(const item of data) for(const field of Object.keys(item.hourly)) if(field!=='time') item.hourly[field].fill(null);
      }
      if(mode==='wait'){started(); await release;}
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
    assert.equal(await page.locator('#layout').getAttribute('data-sheet'),'half');
    assert(await page.locator('#wn-chart-panel').isVisible());
    assert(await page.locator('#ruler-chart').isHidden());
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
    for(let i=0;i<3;i++){
      await page.locator('#wn-var-'+i).click({timeout:9000});
      assert.equal(await page.locator('#wn-var-'+i).getAttribute('aria-pressed'),'true');
      assert(await page.locator('#wn-plot svg').isVisible());
      if(!live && i===1) assert.match(await page.locator('#wn-var-1').textContent(),/-2,0 °C/);
      if(!live && i===2) assert.match(await page.locator('#wn-var-2').textContent(),/13,0 km/);
    }
    await page.locator('#wn-prev').click();
    const label=await page.locator('.wn-nav b').innerText();
    await page.locator('#wn-next').click();
    assert.notEqual(await page.locator('.wn-nav b').innerText(),label);
    await page.locator('#chart-main').click();
    assert(await page.locator('#ruler-chart').isVisible());
    await page.locator('#wn-chart-open').click();
    assert.equal(requests.length,1);
    assert.equal(await rows.count(),7);
    await page.locator('#wn-change').click();
    await click('#wn-chart-trip');
    assert.equal(await rows.count(),20,await page.locator('#wn-chart-status').innerText());
    assert.equal(requests.length,3);
    assert.equal(await state(),before);
    assert(requests.every(q=>q.get('models')==='google_weathernext3_ensemble_mean' && !q.has('key')));
    if(process.env.TNC_SHOTS) await page.screenshot({path:'/tmp/tnc53/mobile.png'});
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
      if(process.env.TNC_SHOTS) await page.screenshot({path:'/tmp/tnc53/wn-'+width+'.png'});
    }
    await page.setViewportSize({width:390,height:844});
    if(!live){
      await page.locator('#wn-change').click();mode='far';await click('#wn-chart-one');
      assert.equal(await rows.count(),0);
      assert.match(await page.locator('#wn-chart-status').innerText(),/indisponível/);
    }
    if(!live){
      mode='gap';
      await click('#wn-chart-one');
      assert.match(await page.locator('#wn-chart-status').innerText(),/Sem dados/);
      assert.equal(await rows.count(),0);
      mode='wait';
      await page.locator('#wn-chart-one').click();
      await paused;
      await page.evaluate(()=>{
        const {S,WNChart}=window.__tempoNoCaminho;
        S.routeId='outra'; WNChart.sync();
      });
      resume();
      await page.waitForTimeout(300);
      assert(await page.locator('#ruler-chart').isVisible());
      assert.equal(await rows.count(),0);
      await page.locator('#wn-chart-open').click();
      mode='valid';
      await click('#wn-chart-one');
      assert.equal(await rows.count(),7);
    }
    await page.evaluate(()=>{
      const {S,WNChart}=window.__tempoNoCaminho;
      S.route.google=true;WNChart.sync();
    });
    assert(await page.locator('#wn-chart-panel').isHidden());
    assert.equal(await rows.count(),0);
    if(!live){
      await page.evaluate(()=>{
        const {Live}=window.__tempoNoCaminho;
        Live.on=()=>true;
        window.__tempoNoCaminho.WNChart.sync();
      });
      assert(await page.locator('#wn-chart-panel').isHidden());
      assert(await page.locator('#wn-chart-open').isHidden());
      assert(await page.locator('#chart-primary').isVisible());
    }
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror')),[]);
    console.log('OK · gráfico WeatherNext, ponto, trajeto aberto, limites e ausência de efeito nos riscos.',live?'API real':'simulado');
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
