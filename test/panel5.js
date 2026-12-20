/* Rota e previsão Google, WeatherNext por células da grade, em modo escuro. */
const {open,planTrip} = require('./harness2');
const assert = require('node:assert/strict');
const live=process.env.TNC_WN_LIVE==='1';
(async()=>{
  const {page,browser,log} = await open({viewport:{width:390,height:844},touch:true,dark:true});
  try{
    await page.addInitScript(()=>localStorage.setItem('tnc-gkey','AIza-x'));
    await page.reload();
    const calls=[];
    await page.route(/ensemble-api\.open-meteo\.com.*weathernext/,async r=>{
      const req=r.request(), u=new URL(req.url());
      calls.push({u,headers:req.headers(),body:req.postData(),method:req.method()});
      if(live) return r.continue();
      if(u.pathname.includes('meta.json')) return r.fulfill({json:{last_run_initialisation_time:1000,last_run_availability_time:1100}});
      const q=u.searchParams, hour=Date.parse(q.get('start_date')+'T00:00:00Z')/1000;
      const lats=q.get('latitude').split(','),lons=q.get('longitude').split(',');
      const docs=lats.map((lat,i)=>({latitude:+lat,longitude:+lons[i],location_id:i,utc_offset_seconds:0,
        hourly_units:{time:'unixtime',precipitation:'mm',precipitation_p90:'mm'},
        hourly:{time:Array.from({length:96},(_,i)=>hour+3600*i),precipitation:Array(96).fill(1.7),precipitation_p90:Array(96).fill(3.2)}}));
      return r.fulfill({json:docs.length===1?docs[0]:docs});
    });
    await planTrip(page);
    // O relevo e a pista chegam de forma assíncrona. Compare as duas
    // visualizações só depois de incorporar essas camadas ao gráfico.
    await page.waitForFunction(()=>{
      const {extra,busy}=window.__tempoNoCaminho.S;
      return !busy && extra?.road && extra.relief;
    });
    await page.waitForFunction(()=>{const s=window.__tempoNoCaminho.S;return s.gOnly && s.trip.prim==='g' && s.route.google;});
    const state=()=>page.evaluate(()=>{
      const {S}=window.__tempoNoCaminho;
      return JSON.stringify([S.trip.prim,S.trip.pts.map(p=>[p.t,p.pop,p.gqpf,p.th,p.gust,p.risks]),S.route,S.samples]);
    });
    const locations=await page.evaluate(live=>{
      const {S}=window.__tempoNoCaminho;
      // Dois horários na mesma célula devem continuar sendo duas linhas na tela.
      if(!live) Object.assign(S.samples[2],{lat:S.samples[1].lat,lon:S.samples[1].lon});
      return S.samples.map(p=>[p.lat,p.lon]);
    },live);
    const expected=[];
    for(const [lat,lon] of locations){
      const a=Math.round(lat*20)/20, b=Math.round(lon*20)/20, x=b===180?-180:b;
      if(!expected.some(([y,z])=>y===a && z===x)) expected.push([a,x]);
    }
    expected.sort(([a,x],[b,y])=>a-b || x-y);
    assert(expected.length>10);
    if(!live) assert(expected.length<locations.length);
    const q=id=>page.locator('#'+id), rows=page.locator('#wn-plot tbody tr');
    await page.locator('#sheetbar button[data-sheet=full]').tap();
    await q('ruler-chart').press('Home');
    const before=await state(), original=await q('ruler-chart').textContent();
    assert.equal(calls.length,0);
    await q('wn-chart-open').tap();
    await rows.nth(locations.length-1).waitFor({state:'attached'});
    assert.equal(await rows.count(),locations.length);
    assert(await page.locator('#layout.view-wn #ruler-chart svg').isVisible());
    assert.notEqual(await q('ruler-chart').textContent(),original);
    if(!live){
      assert(await q('wn-var-1').isDisabled());
      assert(await q('wn-var-2').isDisabled());
      assert.match(await q('readout').textContent(),/1,7\s*mm/);
      assert.match(await q('wn-plot').textContent(),/1,7\s*mm/);
      assert.match(await rows.first().textContent(),/3,2/);
      assert.doesNotMatch(await q('readout').textContent(),/°C|km\/h/,'faltam temperatura e vento do WeatherNext');
    }
    const total=calls.length;
    await q('ruler-chart').press('End');
    await q('wn-chart-one').tap();
    assert.equal(await rows.count(),7);
    await q('wn-chart-trip').tap();
    assert.equal(await rows.count(),locations.length);
    assert.equal(calls.length,total);
    const queries=calls.filter(({u})=>u.pathname==='/v1/ensemble').map(({u})=>u.searchParams);
    assert.equal(queries.length,Math.ceil(expected.length/10));
    const cells=[];
    for(const params of queries){
      const lats=params.get('latitude').split(','), lons=params.get('longitude').split(',');
      assert.deepEqual([...params.keys()].sort(),['cell_selection','end_date','hourly','latitude','longitude','models','start_date','timeformat','timezone']);
      assert.equal(params.get('cell_selection'),'nearest');
      assert.equal(params.get('timezone'),'GMT');
      assert.equal(lons.length,lats.length);
      assert(lats.length<=10);
      lats.forEach((lat,i)=>cells.push([+lat,+lons[i]]));
    }
    assert.deepEqual(cells,expected,'apenas células públicas, sem duplicatas e em ordem geográfica');
    for(const key of ['start_date','end_date']) assert.equal(new Set(queries.map(q=>q.get(key))).size,1);
    for(const call of calls){
      assert.equal(call.method,'GET');
      assert.equal(call.body,null);
      assert(!call.u.searchParams.has('key'));
      assert.doesNotMatch(JSON.stringify(call),/AIza|x-goog-api-key|polyline|waypoint/i);
    }
    if(process.env.TNC_SHOTS) await page.screenshot({path:'/tmp/tnc53/google.png'});
    await q('chart-main').tap();
    assert(await q('ruler-chart').isVisible());
    assert(await q('wn-plot').isHidden());
    assert.equal(await q('ruler-chart').textContent(),original);
    assert.equal(await state(),before);
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror')),[]);
    console.log('OK · Rota Google e WeatherNext completo em células geográficas, sem enviar chave ou traçado.',live?'WeatherNext real':'WeatherNext simulado');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
