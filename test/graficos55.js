/* Regressões de horário, ponto e invalidação, com rede simulada. */
const {open,planTrip}=require('./harness2');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const HOUR=3600000;
const WN=Function('HOUR',fs.readFileSync(require.resolve('../src/weathernext.js'),'utf8')+';return WeatherNext;')(HOUR);
(async()=>{
  const {page,browser,log}=await open({viewport:{width:320,height:700},touch:true});
  try{
    const q=name=>page.locator('#'+name), rows=page.locator('#wn-plot tbody tr');
    let mode='valid';
    await page.route(/ensemble-api\.open-meteo\.com.*weathernext/,async r=>{
      const url=new URL(r.request().url()), params=url.searchParams;
      if(url.pathname.includes('meta.json')) return r.fulfill({json:{last_run_initialisation_time:1000,last_run_availability_time:1100}});
      const lon=params.get('longitude').split(','), h=Date.parse(params.get('start_date')+'T00:00Z')/1000;
      const docs=params.get('latitude').split(',').map((lat,i)=>({
        latitude:+lat,longitude:+lon[i],location_id:i,utc_offset_seconds:0,
        hourly_units:{time:'unixtime',precipitation:'mm',temperature_2m:'°C'},
        hourly:{time:Array.from({length:96},(_,i)=>h+i*3600),precipitation:Array(96).fill(+lon[i]>-43.5?null:.02),temperature_2m:Array(96).fill(14)}
      }));
      if(mode==='duplicate') for(const row of docs) row.hourly.time.fill(h);
      return r.fulfill({json:docs.length===1?docs[0]:docs});
    });
    await planTrip(page,{time:'23:30'});
    const [start,end,count]=await page.evaluate(()=>{
      // O planejamento é simulado, descontar só as consultas em teste.
      localStorage.removeItem('tnc-peso-v1');
      const {trip}=window.__tempoNoCaminho.S;
      const ddmm=t=>new Date(t).toLocaleDateString('pt-BR',{day:'2-digit',month:'2-digit'});
      return [ddmm(trip.dep),ddmm(trip.arr),trip.pts.length];
    });
    assert.notEqual(start,end);
    await page.locator('#sheetbar button[data-sheet=full]').tap();
    await q('ruler-chart').press('End');
    const titles=page.locator('#ruler-chart text.t');
    assert.deepEqual(await titles.allTextContents(),['Chance de chuva (%)','Volume em uma hora (mm)']);
    await page.locator('.rain-guide summary').tap();
    assert.match(await q('rain-units').innerText(),/1 litro por metro quadrado.*fraca.*moderada.*forte/);
    assert.match(await q('rain-volume-key').innerText(),/cenários com chuva/);
    assert(await q('chart-primary').evaluate(e=>e.scrollWidth<=e.clientWidth+1));
    await page.locator('.rain-guide summary').tap();
    await q('wn-chart-open').tap();
    await rows.nth(count-1).waitFor({state:'attached'});
    await page.locator('#wn-chart-status',{hasText:/desatualizad/i}).waitFor();
    assert.match(await page.locator('.wn-nav b').innerText(),/Chegada/);
    assert.match(await q('wn-var-0').innerText(),/< 0,1/);
    assert.match(await q('readout').textContent(),/Chance de chuvaSem dados.*Volume médio< 0,1 mmTraços de chuva/);
    assert.match(await q('ruler-chart').getAttribute('aria-valuetext'),/Chance indisponível.*traços de chuva/);
    assert.match(await q('rain-volume-key').textContent(),/cenários com e sem chuva/);
    assert(await q('rain-gaps').isVisible());
    assert.equal(await titles.count(),2,'o gráfico de chance continua identificado mesmo sem estimativas');
    assert((await rows.first().textContent()).includes(start));
    assert((await rows.last().textContent()).includes(end));
    assert.match(await rows.first().textContent(),/—/);
    assert.match(await rows.last().textContent(),/< 0,1/);
    assert.equal(await page.locator('#ruler-chart .wn-range').count(),0);
    assert(await page.locator('#ruler-chart [fill="url(#wx-missing)"]').count()>count,'faltam todas as chances e um trecho do volume');
    assert(await q('wn-var-3').isDisabled(),'média em mm sem percentis não dá uma probabilidade');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await q('ruler-chart').press('Home');
    assert.equal(await q('ruler-chart').getAttribute('aria-valuenow'),'0');
    assert.match(await q('wn-var-0').innerText(),/sem dado/i);
    assert.doesNotMatch(await q('readout').innerText(),/seco|sem chuva|\b0\s*mm|\b0\s*%/i);
    assert.match(await q('wn-var-1').innerText(),/14,0/);
    await q('wn-chart-one').tap();
    assert.equal(await rows.count(),7);
    assert((await rows.first().textContent()).includes(start));
    assert((await rows.last().textContent()).includes(end));
    await page.evaluate(()=>{
      const {S,WNChart}=window.__tempoNoCaminho;
      S.trip.pts[1].t+=3600000;
      WNChart.sync();
    });
    assert.equal(await rows.count(),0);
    assert(await q('wn-chart-panel').isHidden());
    mode='duplicate';
    await q('wn-chart-open').tap();
    await q('wn-retry').waitFor();
    assert.equal(await rows.count(),0);
    assert.match(await q('wn-chart-status').innerText(),/sem dados|indisponível/i);
    await q('chart-main').tap();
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
  console.log('OK · WeatherNext com chuva fraca, lacunas, meia-noite, origem antiga e horários alterados ou ambíguos. Radar no antimeridiano.');
})().catch(e=>{console.error(e);process.exitCode=1;});
