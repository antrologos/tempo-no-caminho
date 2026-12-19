/* Desvio em movimento, com GPS, relógio e rede controlados. O app, o MapLibre
   e os limites de produção de detecção e nova tentativa rodam sem atalhos. */
'use strict';
const assert=require('node:assert/strict');
const {open,planTrip,encodePolyline}=require('./harness2');

function gate(){
  let release;
  const wait=new Promise(resolve=>{release=resolve;});
  return {wait,release};
}
const lat=-22.9, lon=-43.18, destination=-43.31;
const step=20, latM=110540, lonM=102000;
const from=[lon,lat], to=[destination,lat];

// Via de leste a oeste, com a bifurcação a 1 km da origem. No caminho novo,
// dobramos para o norte antes de voltar em direção ao mesmo destino.
function mockRoute(a,b,google,detour){
  // A curva precisa alcançar outra célula de 0,25° do ensemble, para que a
  // simulação de queda do serviço não seja coberta pela cópia da primeira rota.
  const coords=detour?[a,[a[0],lat+.04],[destination+.01,lat+.04],b]:[a,b];
  const distance=Math.round(coords.slice(1).reduce((d,p,i)=>d+
    Math.hypot((p[0]-coords[i][0])*lonM,(p[1]-coords[i][1])*latM),0));
  const duration=Math.round(distance/step);
  const road=detour?'RJ-102':'RJ-101';
  if(google){
    const t=duration+'s';
    return {routes:[{distanceMeters:distance, duration:t, staticDuration:t,description:road,
      polyline:{encodedPolyline:encodePolyline(coords,5)},
      legs:[{distanceMeters:distance,steps:[{distanceMeters:distance,staticDuration:t,navigationInstruction:{instructions:'Continue na '+road}}]}]}]};
  }
  const st={distance,duration,geometry:encodePolyline(coords,6),ref:road,name:road,mode:'driving'};
  return {code:'Ok',routes:[{distance,duration,legs:[{distance,duration,steps:[st]}]}]};
}
async function installGPS(p){
  await p.evaluate(({lat,lon,lonM,latM})=>{
    let current=Date.now(),reading,watch;
    Date.now=()=>current;
    Object.defineProperty(navigator,'geolocation',{configurable:true,value:{
      watchPosition(ok){ if(watch) throw Error('Escuta duplicada'); watch=ok; return 1; },
      clearWatch(){ watch=null; },
      getCurrentPosition(ok){ if(reading) ok(reading); }
    }});
    window.sendGPS=({north,west,speed,heading})=>{
      current+=1000;
      reading={timestamp:current,coords:{latitude:lat+north/latM, longitude:lon-west/lonM,accuracy:8,speed,heading}};
      watch(reading);
      const {S,Live}=window.__tempoNoCaminho;
      return {paused:Live.etaPaused(),mini:document.querySelector('#live-mini').textContent,busy:S.busy};
    };
  },{lat,lon,latM,lonM});
}
async function check(google=false){
  const options={viewport:{width:390,height:844},touch:true,storm:true,dry:true,noReverse:true};
  const {browser,page:p,log}=await open(options);
  const wx=gate(), requests=[];
  let phase='plan', weatherCalls=0, weatherAvailable=google;
  const fix=(north=0,west=1000,speed=step,heading=north?0:270)=>p.evaluate(v=>window.sendGPS(v),{north,west,speed,heading});
  const state=()=>p.evaluate(()=>{
    const {S,Live}=window.__tempoNoCaminho;
    return {id:S.routeId,start:S.route.coords[0],end:S.route.coords.at(-1),google:!!S.route.google,
      live:Live.on(),paused:Live.etaPaused(),pending:!!S.liveWeatherPending,from:S.from.label,metres:S.liveDistance,
      routeCosts:JSON.parse(localStorage.getItem('tnc-gtraf2')||'{}').n||0,
      mini:document.querySelector('#live-mini').textContent,panel:document.querySelector('#live').textContent};
  });
  try{
    p.setDefaultTimeout(15000);
    if(google){
      await p.evaluate(()=>localStorage.setItem('tnc-gkey','AIza-x'));
      await p.reload();
    }
    // A consulta de trânsito com a origem ainda na via não é recálculo.
    await p.route(/routes\.googleapis\.com|\/route\/v1\//,async route=>{
      const request=route.request(),url=new URL(request.url());
      const g=url.hostname==='routes.googleapis.com';
      if(request.method()==='OPTIONS' || url.searchParams.get('steps')==='false') return route.fallback();
      const point=o=>[o.location.latLng.longitude,o.location.latLng.latitude];
      const [a,b]=g ? [point(request.postDataJSON().origin),point(request.postDataJSON().destination)] :
        url.pathname.split('/').at(-1).split(';').map(x=>x.split(',').map(Number));
      const off=(a[1]-lat)*latM,detour=off>40;
      let fail=false, mismatch=false;
      if(detour){
        const args=g?request.postDataJSON():Object.fromEntries(url.searchParams);
        const req={a,b,off,g,phase,args,gate:gate()};
        requests.push(req);
        await req.gate.wait;
        fail=req.phase==='failure';
        mismatch=req.phase==='mismatch';
      }
      // Mesmo com HTTP 200, a geometria da estrada anterior não serve ao novo GPS.
      const result=mismatch ? mockRoute(from,b,g,false) : mockRoute(a,b,g,detour);
      await route.fulfill({status:fail?400:200,headers:{'access-control-allow-origin':'*'},
        json:fail?{code:'NoRoute',message:'Não há rota'}:result});
    });
    await p.route(/open-meteo\.com\/|weather\.googleapis\.com\//,async route=>{
      if(phase==='success' && !route.request().url().includes('/elevation')){
        weatherCalls++;
        await wx.wait;
        if(!weatherAvailable) return route.fulfill({status:503,headers:{'access-control-allow-origin':'*'},
          json:{error:true,reason:'Previsão temporariamente indisponível'}});
      }
      await route.fallback();
    });
    const time=new Intl.DateTimeFormat('pt-BR',{hour:'2-digit',minute:'2-digit',timeZone:'America/Sao_Paulo'}).format(Date.now());
    await planTrip(p,{from:from.slice().reverse().join(','),to:to.slice().reverse().join(','),pickList:false,dayOffset:0,time});
    await p.waitForFunction(()=>!window.__tempoNoCaminho.S.busy && window.__tempoNoCaminho.MapCtl.canPick());
    await installGPS(p);
    const original=await state();
    assert.equal(original.google,google);
    assert.deepEqual(original.start,from);
    assert.deepEqual(original.end,to);
    await p.locator('#live-btn').tap();

    for(const mode of (google?['success']:['cancel','mismatch','failure','success'])){
      const retry=phase==='mismatch'?5:phase==='failure'?10:0;
      const base=retry?Math.round(requests.at(-1).off):0;
      phase=mode;
      const before=requests.length;
      if(!retry){
        // Na via, depois parado no acostamento. Nenhum dos dois pede nova rota.
        for(const west of [920,940,960,980,1000]) await fix(0,west);
        if(!google) assert.match((await state()).mini,/Trovoada/i);
        for(let i=0;i<4;i++) await fix(25,1000,0,null);
        assert.equal(requests.length,before,'Recálculo indevido em uma parada');
        await fix(0);
      }
      const initialCosts=(await state()).routeCosts;
      let reading;
      for(let second=1;second<=10;second++){
        reading=await fix(base+second*step);
        if(second<(retry||3)) assert.equal(requests.length,before,'Pedido antecipado ou duplicado');
        if(second>=3){
          assert.ok(reading.paused,'Ainda exibindo tempos da via abandonada: '+reading.mini);
          assert.doesNotMatch(reading.mini,/Trovoada|Chegada prevista/i);
        }
        if(reading.busy || requests.length>before) break;
      }
      // Um breve prazo só para a mensagem sair do navegador e chegar ao Playwright.
      for(let i=0;i<60 && requests.length===before;i++) await p.waitForTimeout(25);
      assert.equal(requests.length,before+1,'O navegador não pediu uma única rota em até 10 s de GPS: '+reading.mini);
      const req=requests.at(-1);
      assert.equal(req.g,google);
      assert.deepEqual(req.b,to);
      if(retry) assert.ok(Math.abs(req.off-base-retry*step)<1,'Intervalo de nova tentativa incorreto');
      else assert.ok(req.off>=99 && req.off<=121,'Distância até o pedido: '+req.off);
      const during=await state();
      if(google){
        assert.ok(!req.args.computeAlternativeRoutes);
        assert.equal(req.args.routingPreference,'TRAFFIC_AWARE');
        assert.deepEqual(req.args.extraComputations,['TRAFFIC_ON_POLYLINE']);
        assert.equal(during.routeCosts,initialCosts+1,'Contagem de consultas Google divergente');
      }else assert.notEqual(req.args.alternatives,'true');
      assert.ok(during.live && during.paused);
      assert.match(during.mini,/Recalculando/i);
      assert.doesNotMatch(during.panel,/Trovoada|Chegada prevista/i);
      if(mode==='cancel'){
        await fix(0);
        req.gate.release();
        await p.waitForFunction(()=>!window.__tempoNoCaminho.S.busy);
        const after=await state();
        assert.equal(after.id,original.id,'Uma resposta tardia trocou a rota após o retorno');
        assert.equal(after.paused,false);
      }else if(mode==='failure' || mode==='mismatch'){
        req.gate.release();
        await p.waitForFunction(()=>!window.__tempoNoCaminho.S.busy);
        const after=await state();
        assert.equal(after.id,original.id,'A resposta inválida substituiu o trajeto anterior: '+mode);
        assert.deepEqual(after.start,from);
        assert.ok(after.paused);
        assert.doesNotMatch(after.mini,/Trovoada|Chegada prevista/i);
        assert.match(after.mini,/falh|sem sucesso|não foi possível|tentar|não consegui/i);
        assert.match(after.mini,/tentativa automática/i);
      }else{
        options.storm=false;
        req.gate.release();
        await p.waitForFunction(id=>{
          const {S}=window.__tempoNoCaminho;
          return S.routeId!==id && S.liveWeatherPending;
        },original.id);
        const pending=await state();
        assert.ok(pending.live && pending.pending && pending.google===google);
        assert.match(pending.mini,/previsão/i);
        assert.equal(pending.from,'Minha localização');
        assert.deepEqual(pending.end,to);
        assert.ok(Math.abs(req.a[1]-pending.start[1])<.00001);
        // A linha exibida já precisa mudar enquanto o provedor do clima está bloqueado.
        const drawn=await p.evaluate(async()=>{
          const {MapCtl,S}=window.__tempoNoCaminho;
          const data=await MapCtl._gl().getSource('trip').getData();
          return {start:data.features[0].geometry.coordinates[0],
            points:S.trip?.pts.filter(q=>q.pop!=null || q.thunder).length};
        });
        assert.deepEqual(drawn.start,pending.start);
        assert.equal(drawn.points,0,'A previsão antiga foi atribuída à nova geometria');
        assert.doesNotMatch(pending.mini+pending.panel,/Trovoada|Nenhum risco|Sem chuva/i);
        for(let i=0;i<80 && !weatherCalls;i++) await p.waitForTimeout(25);
        assert.ok(weatherCalls,'Não foi consultada a previsão da rota nova');
        for(let i=1;i<=3;i++) await fix(req.off+i*step);
        const moving=await state();
        assert.ok(moving.pending && !moving.paused && moving.metres>50,'A previsão bloqueou o GPS na rota nova');
        assert.doesNotMatch(moving.mini,/Trovoada/i);
        wx.release();
        if(!google){
          await p.waitForFunction(()=>!window.__tempoNoCaminho.S.liveWeatherPending ||
            /rota sem previsão/i.test(document.querySelector('#live-mini').textContent));
          const unavailable=await state(), attempts=weatherCalls;
          assert.equal(unavailable.id,pending.id);
          assert.ok(unavailable.pending && !unavailable.paused && unavailable.live,unavailable.mini);
          assert.match(unavailable.mini,/Chegada prevista/);
          assert.doesNotMatch(unavailable.mini+unavailable.panel,/Trovoada|Nenhum risco|Sem chuva/i);
          weatherAvailable=true;
          // Só uma nova consulta meteorológica, sem traçar outra vez o caminho.
          for(let i=1;i<15;i++) await fix(req.off+(3+i)*step);
          assert.equal(weatherCalls,attempts,'Nova consulta meteorológica antes do recuo de 15 s');
          await fix(req.off+18*step);
        }
        await p.waitForFunction(()=>{
          const {S}=window.__tempoNoCaminho;
          return !S.busy && !S.liveWeatherPending && S.trip?.pts.some(q=>q.pop!=null);
        });
        const after=await state();
        assert.ok(after.live && !after.paused,'Acompanhamento interrompido: '+after.mini);
        assert.equal(after.id,pending.id);
        assert.doesNotMatch(after.mini,/rota sem previsão/i);
        assert.match(after.mini,/Chegada prevista/);
        assert.match(after.mini,/Rota refeita a partir da sua posição/);
        assert.doesNotMatch(after.mini,/Trovoada/i);
        assert.equal(requests.length,before+1,'A mesma saída de rota disparou múltiplos pedidos');
      }
      console.log(google?'Google':'OSRM',mode,'· pedido após',Math.round((req.off-base)/step),'s simulados,',Math.round(req.off),'m');
    }
    await p.locator('#lm-stop').tap();
    assert.equal((await state()).live,false);
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror:')),[]);
  }finally{
    wx.release(); for(const req of requests) req.gate.release();
    await browser.close();
  }
}
module.exports={check};
if(require.main===module) check().catch(e=>{ console.error(e);process.exitCode=1; });
