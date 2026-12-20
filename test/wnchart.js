/* A aba WeatherNext deve trocar a leitura da viagem toda já no primeiro toque. */
const {open,planTrip}=require('./harness2');
const assert=require('node:assert/strict');
const live=process.env.TNC_WN_LIVE==='1';
(async()=>{
  const {page,browser,log}=await open({viewport:{width:390,height:844},touch:true});
  let release, pause;
  try{
    const q=id=>page.locator('#'+id), rows=page.locator('#wn-plot tbody tr');
    let mode='valid';
    const requests=[];
    const api=/ensemble-api\.open-meteo\.com.*weathernext/;
    await page.route(api,async r=>{
      const u=new URL(r.request().url()), params=u.searchParams;
      if(u.pathname.includes('meta.json')) return r.fulfill({json:{}});
      requests.push(params);
      if(live) return r.continue();
      const lats=params.get('latitude').split(','), lons=params.get('longitude').split(',');
      const hour=Date.parse(params.get('start_date')+'T00:00:00Z')/1000;
      const n=24+(Date.parse(params.get('end_date')+'T00:00:00Z')/1000-hour)/3600;
      const data=lats.map((lat,k)=>{
        // A ordem das células na rede não é a ordem da viagem. Chuva no Rio e zero em São Paulo.
        const wet=+lons[k]>-45;
        const values={temperature_2m:-2,wind_speed_10m:13,precipitation:wet?2.8:0,
          precipitation_p10:0,precipitation_p25:0,precipitation_p50:wet?1.8:0,
          precipitation_p75:wet?3.4:0,precipitation_p90:wet?5.1:0};
        const hourly_units={time:'unixtime',temperature_2m:'°C',wind_speed_10m:'km/h'};
        const hourly={time:Array.from({length:n},(_,i)=>hour+i*3600)};
        for(const [key,value] of Object.entries(values)){
          hourly_units[key]??='mm';
          hourly[key]=Array(n).fill(mode==='gap'?null:value);
        }
        return {latitude:mode==='far'?1:+lat,longitude:+lons[k],utc_offset_seconds:0,location_id:k,hourly_units,hourly};
      });
      if(mode==='wait') await pause;
      return r.fulfill({json:data.length===1?data[0]:data});
    });
    await planTrip(page);
    // O relevo e a pista chegam de forma assíncrona. Compare as duas
    // visualizações só depois de incorporar essas camadas ao gráfico.
    await page.waitForFunction(()=>{
      const {extra,busy}=window.__tempoNoCaminho.S;
      return !busy && extra?.road && extra.relief;
    });
    // O planejamento usa dados simulados. Conservar apenas o consumo da própria comparação.
    await page.evaluate(()=>localStorage.removeItem('tnc-peso-v1'));
    await page.locator('#sheetbar button[data-sheet=full]').click();
    if(!live){
      await page.evaluate(()=>{
        const {S}=window.__tempoNoCaminho;
        Object.assign(S.trip.pts[0],{per:null,n:0,med:null,max:null});
      });
      await page.locator('#models > summary').click();
      await page.waitForSelector('#models-chart svg');
      assert.match(await q('models-chart').textContent(),/Sem dado do modelo/);
      await page.locator('#models > summary').click();
    }
    await page.locator('#sheetbar button[data-sheet=half]').tap();
    await q('ruler-chart').press('Home');
    const state=()=>page.evaluate(()=>window.__tempoNoCaminho.S.trip.pts.map(p=>[p.t,p.pop,p.gqpf,p.amt,p.med,p.risks]));
    const before=await state(), count=before.length;
    assert(count>20,'a viagem precisa ultrapassar o antigo limite de vinte pontos');
    const original=await q('ruler-chart').textContent();
    assert.equal(requests.length,0);
    const openTrip=async()=>{
      await q('wn-chart-open').tap();
      await rows.nth(count-1).waitFor({state:'attached'});
      assert.equal(await rows.count(),count);
      assert(await page.locator('#layout.view-wn #chart-primary #ruler-chart svg').isVisible());
      assert(await q('readout').isVisible());
      assert(await q('wn-chart-panel').isVisible());
      assert.equal(await q('wn-chart-open').getAttribute('aria-pressed'),'true');
    };
    await openTrip();
    if(process.env.TNC_SHOTS){
      await q('ruler-chart').scrollIntoViewIfNeeded();
      await page.screenshot({path:'/tmp/tnc53/chart-mobile.png'});
    }
    assert.equal(await q('layout').getAttribute('data-sheet'),'half');
    const batches=requests.length;
    assert(batches>1);
    for(const params of requests){
      assert.equal(params.get('models'),'google_weathernext3_ensemble_mean');
      assert(!params.has('key'));
      assert(params.get('latitude').split(',').length<=10);
      const fields=params.get('hourly').split(',');
      for(const p of [10,25,50,75,90]) assert(fields.includes('precipitation_p'+p));
    }
    assert.notEqual(await q('ruler-chart').textContent(),original);
    const range=/50\s*%?\s*(?:–|-|a|e)\s*75\s*%/i;
    const bands=page.locator('#ruler-chart .wn-range title');
    if(!live){
      const graph=await q('ruler-chart').textContent();
      assert.match(graph,/mediana.*9 em 10.*média/);
      assert.doesNotMatch(graph,/Google|Open-Meteo/);
      assert.equal(await bands.count(),count);
      assert.equal(await bands.first().textContent(),'50–75%');
      assert.equal(await bands.last().textContent(),'0–10%');
      assert.match(await q('readout').innerText(),range);
      assert.match(await q('readout').innerText(),/2,8\s*mm/);
      assert.match(await page.locator('#rows .row').first().textContent(),range);
      assert.match(await rows.first().textContent(),/5,1/);
      assert.match(await rows.last().textContent(),/0,0/);
    }
    for(let i=0;i<4;i++){
      await q('wn-var-'+i).tap();
      assert.equal(await q('wn-var-'+i).getAttribute('aria-pressed'),'true');
      if(!live && i===1) assert.match(await q('wn-var-1').textContent(),/-2,0 °C/);
      if(!live && i===2) assert.match(await q('wn-var-2').textContent(),/13,0 km/);
    }
    if(!live){
      assert.match(await q('wn-var-3').textContent(),range);
      const medium=/25\s*%?\s*(?:–|-|a|e)\s*50\s*%/i;
      assert.equal(await q('wn-threshold').count(),0);
      assert.match(await q('ruler-chart').textContent(),/Chance de chuva/);
      await q('wn-level-1').tap();
      assert.match(await q('wn-var-3').textContent(),medium);
      // Os níveis mais intensos só alteram a comparação detalhada.
      assert.equal(await bands.first().textContent(),'50–75%');
      assert.match(await q('readout').innerText(),range);
      assert.match(await page.locator('#rows .row').first().textContent(),range);
      await q('wn-level-2').tap();
      assert.match(await q('wn-var-3').textContent(),/\b10\s*%/);
      await q('wn-level-0').tap();
    }
    await q('wn-chart-one').tap();
    assert.equal(await rows.count(),7);
    await q('wn-var-3').tap();
    if(!live) assert.match(await q('wn-var-3').textContent(),range);
    assert(await page.locator('#wn-plot svg').isVisible());
    await q('wn-prev').tap();
    const label=await page.locator('.wn-nav b').innerText();
    await q('wn-next').tap();
    assert.notEqual(await page.locator('.wn-nav b').innerText(),label);
    await q('wn-chart-trip').tap();
    assert.equal(await rows.count(),count);
    assert.equal(requests.length,batches,'a troca de métrica e as sete horas devem usar a consulta já realizada');

    await page.locator('#sheetbar button[data-sheet=full]').tap();
    await page.locator('#rows .row').last().tap();
    assert.equal(await q('ruler-chart').getAttribute('aria-valuenow'),String(count-1));
    assert(await page.locator('#layout.view-wn #wn-chart-panel').isVisible());
    if(!live) assert.doesNotMatch(await q('readout').innerText(),/2,8\s*mm/);
    await q('ruler-chart').press('Home');
    await q('chart-main').tap();
    assert(await q('wn-chart-panel').isHidden());
    if(!live){
      const details=page.locator('#readout .compare-hour');
      assert.equal(await details.count(),1);
      assert.match(await details.textContent(),/Open-Meteo.*WeatherNext 3/);
      assert.equal(requests.length,batches,'comparação local não deve exigir novas consultas');
    }
    assert.equal(await bands.count(),0);
    assert.equal(await q('ruler-chart').textContent(),original);
    await openTrip();
    assert.equal(requests.length,batches,'reabrir a comparação ainda válida não deve consumir cota');
    assert.deepEqual(await state(),before);
    if(process.env.TNC_SHOTS) await page.screenshot({path:'/tmp/tnc53/mobile.png'});
    await page.locator('#wn-plot .wn-table > summary').tap();
    for(const width of [320,390,768,1440]){
      await page.setViewportSize({width,height:844});
      if(width>=900) await page.locator('#dtabs [data-tab=grafico]').click();
      await page.waitForTimeout(300);
      assert(await q('wn-chart-panel').isVisible());
      assert(await q('ruler-chart').isVisible());
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'largura '+width);
      if(process.env.TNC_SHOTS) await page.screenshot({path:'/tmp/tnc53/wn-'+width+'.png'});
    }
    await page.setViewportSize({width:390,height:844});
    if(!live){
      // O lápis interrompe a comparação. Voltar à rota deve repor o gráfico
      // principal, inclusive se o painel estava aberto no WeatherNext.
      await q('pill').tap();
      assert(await q('wn-map-back').isHidden());
      assert(await q('layout').isHidden());
      await q('plan-back').tap();
      await q('ruler-chart').waitFor();
      assert.equal(await q('chart-main').getAttribute('aria-pressed'),'true');
      assert(await q('wn-chart-open').isVisible());
      assert(await q('wn-chart-panel').isHidden());
      assert.equal(await bands.count(),0);
      assert.doesNotMatch(await q('v-head').textContent(),/WeatherNext/);
      assert.equal(requests.length,batches);
      assert.deepEqual(await state(),before);
      const change=async kind=>page.evaluate(kind=>{
        const {S,Live,WNChart}=window.__tempoNoCaminho;
        if(kind==='live') Live.on=()=>true;
        else S.routeId=kind;
        WNChart.sync();
      },kind);
      await change('segunda');
      mode='far';
      await q('wn-chart-open').tap();
      await q('wn-retry').waitFor();
      assert.equal(await rows.count(),0);
      assert.match(await q('wn-chart-status').innerText(),/indisponível|local diferente/i);
      mode='gap';
      await q('wn-retry').tap();
      await page.locator('#wn-chart-status',{hasText:/sem dados/i}).waitFor();
      assert.equal(await rows.count(),0);

      // O pedido anterior termina depois da troca de rota ou do início da navegação.
      for(const kind of ['terceira','live']){
        mode='wait';
        pause=new Promise(done=>{release=done;});
        const pending=page.waitForRequest(r=>api.test(r.url()) && !r.url().includes('meta.json'));
        await q(kind==='terceira'?'wn-retry':'wn-chart-open').tap();
        await pending;
        await change(kind);
        resume();
        await page.waitForTimeout(250);
        assert(await q('wn-chart-panel').isHidden());
        assert(await q('chart-primary').isVisible());
        assert.equal(await rows.count(),0);
        if(kind==='terceira'){
          mode='valid';
          await openTrip();
          await change('quarta');
        }
      }
      assert(await q('wn-chart-open').isHidden());
      assert.deepEqual(await state(),before);
    }
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror')),[]);
    console.log('OK · WeatherNext automático no trajeto, leitura por hora, troca de fonte, erros e cancelamento.',live?'API real':'simulado');
  } finally {resume(); await browser.close();}
  function resume(){if(release){release();release=null;}}
})().catch(e=>{console.error(e);process.exitCode=1;});
