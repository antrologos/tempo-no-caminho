/* Regressões de horário, ponto e invalidação, com rede e relógio simulados. */
const {open,planTrip}=require('./harness2');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const HOUR=3600000;
const WN=Function('HOUR',fs.readFileSync(require.resolve('../src/weathernext.js'),'utf8')+';return WeatherNext;')(HOUR);
(async()=>{
  const {page,browser,log}=await open({viewport:{width:320,height:700},touch:true});
  try{
    const q=name=>page.locator('#'+name);
    let mode='valid';
    await page.route(/ensemble-api\.open-meteo\.com.*weathernext/,async r=>{
      const url=new URL(r.request().url()), params=url.searchParams;
      if(url.pathname.includes('meta.json')) return r.fulfill({json:{last_run_initialisation_time:1000,last_run_availability_time:1100}});
      const lon=params.get('longitude').split(','), h=Date.parse(params.get('start_date')+'T00:00Z')/1000;
      const docs=params.get('latitude').split(',').map((lat,i)=>({
        latitude:+lat,longitude:+lon[i],location_id:i,utc_offset_seconds:0,
        hourly_units:{time:'unixtime',precipitation:'mm',temperature_2m:'°C'},
        hourly:{time:Array.from({length:96},(_,i)=>h+i*3600),precipitation:Array(96).fill(.02),temperature_2m:Array(96).fill(14)}
      }));
      if(mode==='duplicate') for(const row of docs) row.hourly.time.fill(h);
      return r.fulfill({json:docs.length===1?docs[0]:docs});
    });
    await planTrip(page);
    await page.locator('#sheetbar button[data-sheet=full]').click();
    await q('wn-chart-open').click();
    await q('wn-place').selectOption({index:await page.locator('#wn-place option').count()-1});
    await q('wn-chart-trip').click();
    await page.waitForSelector('#wn-plot svg',{timeout:8000});
    assert.match(await page.locator('.wn-nav b').innerText(),/Chegada/);
    assert.match(await q('wn-var-0').innerText(),/< 0,1/);
    assert.match(await q('wn-chart-status').innerText(),/desatualizad/);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await page.evaluate(()=>{
      const {S,WNChart}=window.__tempoNoCaminho;
      S.trip.pts[1].t+=3600000;
      WNChart.sync();
    });
    assert.equal(await page.locator('#wn-plot svg').count(),0);
    await q('wn-chart-open').click();
    mode='duplicate';
    await q('wn-chart-one').click();
    await page.waitForFunction(()=>!document.querySelector('#wn-chart-one').disabled);
    assert.equal(await page.locator('#wn-plot svg').count(),0);
    await q('chart-main').click();
    const projection=await page.evaluate(()=>{
      const {Radar}=window.__tempoNoCaminho;
      const geo=Radar.region({lat:0,lon:179});
      return geo.project({lat:0,lon:-179})[0]-geo.center[0];
    });
    assert(projection>0 && projection<400);
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror')),[]);
  }finally{await browser.close();}
  const j={hourly:{time:[0,3600,3600],precipitation:[1,2,3]},hourly_units:{time:'unixtime',precipitation:'mm'}};
  assert.equal(WN.read(j,0),null);
  j.hourly.time[2]=7200;
  j.hourly.precipitation=[1,2];
  assert.equal(WN.read(j,0),null);
  console.log('OK · WeatherNext com chuva fraca, origem antiga, passagem alterada e horários ambíguos. Radar no antimeridiano.');
})().catch(e=>{console.error(e);process.exitCode=1;});
