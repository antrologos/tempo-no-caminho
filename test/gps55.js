/* Simulação sem rede de perda/retomada do GPS entre a consulta e a resposta. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname,'../src/app.3.js'),'utf8');
const core = fs.readFileSync(path.join(__dirname,'../src/app.1.js'),'utf8');
const meteo = fs.readFileSync(path.join(__dirname,'../src/app.1b.js'),'utf8');
const live = fs.readFileSync(path.join(__dirname,'../src/deviation.js'),'utf8') + core.slice(core.indexOf('function wrapLon('),core.indexOf('const measureCtx')) +
  meteo.slice(meteo.indexOf('function weatherAge('),meteo.indexOf('function locationsOf(')) +
  meteo.slice(meteo.indexOf('const emptyWx ='),meteo.indexOf('async function loadWeather(')) +
  source.slice(source.indexOf('const Live ='), source.indexOf('/* acesso para testes'));
const MIN=60000, HOUR=60*MIN, t0=Date.UTC(2026,4,5,13), noop=()=>{};
const flush=()=>new Promise(resolve=>setImmediate(resolve));
function setup(){
  let time=t0, fix, fail, tick;
  const elements={}, $=key=>elements[key] ||= {
    querySelector:()=>null, setAttribute:noop,addEventListener:noop,insertAdjacentHTML:noop
  };
  $('#live-btn').querySelector=()=>({});
  const samples=[0,1,2].map(i=>({dist:i*10000,t:i*600}));
  const S={routeId:1,mode:'car',routeMode:'car',slack:0,departMs:time,samples,
    wxAt:time,wx:{},pick:{},route:{dist:20000,dur:1200,coords:[[0,0],[.2,0]],cumDist:[0,20000],cumDur:[0,1200]},
    trip:{first:0,arr:time+20*MIN,pts:samples.map(s=>({t:time+s.t*1000,pop:0,risks:[]}))}};
  const events = {};
  const ctx={AbortController,S,$,MIN,HOUR,Date:class extends Date{static now(){return time;}},
    navigator:{geolocation:{watchPosition(f,e){fix=f;fail=e;return 1;},clearWatch:noop}},
    document:{visibilityState:'visible',addEventListener:noop},window:{addEventListener:(k,fn)=>events[k]=fn},
    setInterval(fn){tick=fn;return 1;},clearInterval:noop, isMobile:()=>false,
    Prefs:{get:()=>({})},Stats:{each:noop}, MapCtl:{me:noop,meOff:noop},Traf:{at:()=>null},
    Short:{render:noop,stop:noop,refresh:noop,alerts:()=>[],formatAlert:String},
    Goog:{getKey:()=>null},clamp:(x,a,b)=>Math.max(a,Math.min(b,x)),wxOk:()=>true,wxCovers:()=>true,
    recompute(){S.departMs=S.liveDepart??S.departMs;S.trip.first=S.liveFrom;},
    setScrub:noop, lastFix:null, hhmm:t=>new Date(t).toISOString().slice(11,16),isoLocal:String,pad2:String,
    nf:String,cap:String,kmText:String,durText:String,minText:String,esc:String,nearName:()=>'',perto:()=>'',rainSummary:()=>'',
    els:{date:{},time:{},from:{}}, Vias:{set:noop},Pins:{},hereObj:()=>({}),HERE_LABEL:'aqui',fogBusy:null};
  vm.runInNewContext(live+'\nthis.L=Live;',ctx);
  const pos=(lat=0,at=time,longitude=0)=>fix({timestamp:at,coords:{latitude:lat,longitude,accuracy:10}});
  return {ctx,S,L:ctx.L,pos,online:()=>events.online(),lose:()=>fail({code:2}),advance:n=>{time+=n;},tick:()=>tick(),
    compact:()=>$('#live-mini').innerHTML, panel:()=>$('#live').innerHTML};
}
{
  const {L,S,pos}=setup();
  S.route.coords=[[179.9,0],[-179.9,0]];
  L.start(); pos(0,t0,180);
  assert.equal(L.etaPaused(),false,'Ao cruzar 180°, o GPS ainda está sobre a rota');
  assert.ok(Math.abs(S.liveDistance-10000)<0.1,'Progresso ao cruzar 180°: '+S.liveDistance);
  L.stop();
}
{
  const {L,S,pos,ctx,compact}=setup();
  ctx.perto=()=>'perto do km 15';
  L.start(); pos(0,t0,.16);
  assert.match(compact(),/km 16 de 20/);
  assert.doesNotMatch(compact(),/perto do km/);
  L.stop();
}
{
  const {L,S,pos,compact}=setup();
  S.route.dist=400; S.route.cumDist=[0,400];
  S.route.coords=[[0,0],[.004,0]];
  L.start(); pos(0,t0,.002);
  assert.match(compact(),/200 m de 400 m/);
  L.stop();
}
async function interrupted(){
  const {ctx,L,pos,lose,advance,tick}=setup();
  const requests=[];
  ctx.Goog={getKey:()=>true,allowed:()=>true,load:({valid})=>new Promise(resolve=>requests.push({valid,resolve}))};
  L.start(); pos(); assert.equal(requests.length,1);
  lose(); assert.equal(L.etaPaused(),true);
  advance(1000); pos(); assert.equal(L.etaPaused(),false);
  assert.equal(requests[0].valid(),false,'retomar o GPS não revalida a consulta antiga');
  assert.equal(requests.length,2,'a consulta nova não deve esperar a anterior terminar');
  requests[0].resolve(null); await flush(); await tick();
  assert.equal(requests.length,2);
  requests[1].resolve({pop:[[1]]}); await flush(); L.stop();
}
async function replay(){
  const {L,pos,lose,advance}=setup();
  L.start();pos(0,t0-30000);
  assert.equal(L.etaPaused(),true,'posição anterior ao início não serve para iniciar o acompanhamento');
  pos();assert.equal(L.etaPaused(),false);
  advance(5000);lose();advance(1000);pos(0,t0);
  assert.equal(L.etaPaused(),true,'repetir o último ponto recebido não comprova a volta do sinal');
  pos();assert.equal(L.etaPaused(),false);
  advance(3000); lose(); pos(0,t0+7000);
  assert.equal(L.etaPaused(),true,'uma leitura atrasada demais não restaura o GPS');
  pos(0,t0+8900);
  assert.equal(L.etaPaused(),false,'nova posição na fila de entrega do sensor');
  L.stop();
}
async function retry(){
  const {ctx,L,pos,advance,tick,compact}=setup();
  let attempts=0;
  ctx.wxOk=()=>false;
  ctx.refreshWeather=async()=>{attempts++;throw Error('offline');};
  L.start(); pos(); await flush();
  for(let i=0;i<29;i++){ advance(40000); pos(); await tick(); }
  assert.equal(attempts,1,'acertar o relógio do GPS não deve cancelar o intervalo de 20 min');
  assert.match(compact(),/Sem novos dados/);
  advance(40000); pos(); await tick(); assert.equal(attempts,2); L.stop();
}
async function rollback(){
  const {ctx,L,pos,advance,tick,S}=setup();
  let calls=0;
  ctx.Goog={getKey:()=>true,allowed:()=>true,load:async()=>{calls++;return {pop:[[1]]};}};
  S.goog={pop:[[1]],routeId:1,when:t0};
  L.start();pos();advance(-HOUR);await tick();
  assert.equal(L.etaPaused(),true,'posição futura não serve para calcular o tempo restante');
  pos(); assert.equal(L.etaPaused(),false); assert.equal(S.departMs,t0-HOUR);
  assert.equal(calls,1,'a coleta anterior ficou no futuro e precisa ser renovada'); L.stop();
}
async function reserve(){
  const {ctx,S,L,pos,compact,panel}=setup();
  S.gOnly=true; S.fogAt=t0; S.wx.fog={}; S.goog={pop:[[1]],routeId:1,when:t0};
  ctx.Goog.covers=()=>false;ctx.needModels=async()=>false;
  L.start();pos();await flush();
  assert.match(compact(),/previsão de reserva/i);
  assert.doesNotMatch(panel(),/Nenhum risco/);L.stop();
}
async function recalculate(){
  const {ctx,S,L,pos,advance,tick}=setup();
  let request, done;
  ctx.plan=options=>new Promise(resolve=>{S.busy=true;request=options;done=()=>{S.busy=false; resolve(false);};});
  L.start(); pos(.01);
  for(let n=0;n<7;n++){advance(1000);pos(.01);}
  const replan=tick();
  assert.ok(request.valid());
  advance(1000);pos(0);assert.equal(request.valid(),false);
  advance(1000);pos(-.01);
  assert.equal(request.valid(),false,'um segundo desvio não autoriza aceitar a rota do primeiro');
  done();await replan;L.stop();
}
async function rebase(){
  const {L,S,pos,advance}=setup();
  L.start();pos();S.busy=true;
  advance(30000);pos();S.routeId++;L.rebase();
  assert.equal(S.departMs,t0+30000,'o tempo gasto no recálculo deve ser considerado na chegada');L.stop();
}
async function keepStops(){
  const {ctx,S,L,pos,advance,online}=setup();
  const attempts=[];
  S.viaDist=[25,160,300];
  S.vias=S.viaDist.map(d=>({label:'via '+d}));
  S.pins=S.viaDist.map(d=>({d}));
  ctx.plan=async options=>{ attempts.push(options); };
  L.start();pos(0,t0,.0004); // 40 m efetivamente percorridos na rota.
  for(const m of [60,120,180]){
    advance(4000);
    pos(m/110540,undefined,(m+40)/100000);
  }
  await flush();
  assert.equal(attempts.length,1);
  assert.equal(Math.round(S.liveDistance),40);
  assert.deepEqual(attempts[0].vias.map(v=>v.label),['via 160','via 300']);
  assert.deepEqual(attempts[0].pins.map(p=>p.d),[160,300]);
  advance(1000);online();await flush();
  assert.equal(attempts.length,2,'a rede volta durante o recuo de um desvio confirmado');
  assert.deepEqual(attempts[1].vias,attempts[0].vias);
  L.stop();online();await flush();
  assert.equal(attempts.length,2);
}
async function reconnect(){
  const {ctx,S,L,pos,online,tick,lose,advance}=setup();
  let calls=0,fail;
  S.wx.cached=true;
  ctx.refreshWeather=async()=>{
    calls++;
    if(calls===1) return new Promise((_,reject)=>fail=reject);
    if(calls===2) throw Error('sem conexão');
    S.wx.cached=false;
    return true;
  };
  L.start();pos();
  assert.equal(calls,1,'renova cópia em cache mesmo com menos de 3 horas');
  online();online();
  assert.equal(calls,1,'não sobrepor consultas');
  fail(Error('offline'));await flush();await tick();
  assert.equal(calls,2,'a reconexão durante a consulta não pode ser perdida');
  await tick();
  assert.equal(calls,2,'um só novo pedido por reconexão');
  lose();online();await tick();
  assert.equal(calls,2,'aguardar sinal do GPS');
  advance(1000);pos();await flush();
  assert.equal(calls,3);
  online();await tick();
  assert.equal(calls,3,'não renovar um produto atualizado');
  L.stop();
}
async function quotas(){
  const {ctx,S,L,pos,online,tick}=setup();
  let calls=0, google=0;
  S.wxAt=t0-4*HOUR;
  ctx.refreshWeather=async()=>{calls++;throw Object.assign(Error('limite'),{retryAfterMs:MIN});};
  ctx.Goog={getKey:()=>true,allowed:()=>true,load:async()=>{google++;throw Error('HTTP 429');}};
  L.start();pos();await flush();online();await flush();await tick();
  assert.equal(calls,1);assert.equal(google,1);
  L.stop();
}
async function fallbackNetwork(){
  for(const limited of [false,true]){
    const {ctx,S,L,pos,online,tick}=setup();
    S.gOnly=true;
    S.goog={pop:[[1]],routeId:1,when:t0};
    ctx.Goog.covers=()=>false;
    ctx.readDepart=()=>t0;
    let reserve=0,fog=0;
    ctx.loadWeather=async()=>{ reserve++;throw limited ? Object.assign(Error('cota'),{retryAfterMs:MIN}) : Error('offline'); };
    ctx.loadFog=async()=>{ fog++;throw limited ? Object.assign(Error('limite'),{status:429}) : Error('offline'); };
    vm.runInNewContext(source.slice(source.indexOf('async function fogRefresh('),source.indexOf('const wxOk ='))+
      source.slice(source.indexOf('async function needModels('),source.indexOf('async function refreshWeather(')),ctx);
    L.start();pos();await flush();online();await flush();await tick();
    assert.equal(reserve,limited?1:2,'a reconexão respeita a cota da reserva');
    assert.equal(fog,limited?1:2,'a reconexão respeita a cota da previsão de neblina');
    assert.ok(S.goog.pop);
    L.stop();
  }
}
async function expire(){
  const {ctx,S,L,pos,advance,tick,panel}=setup();
  const old=t0-6*HOUR+1;
  const mark=at=>({fetchedAt:at,m:10});
  S.wxAt=old;
  S.wx={fetchedAt:old, models:{a:mark(old),b:mark(t0)},list:[{id:'a'},{id:'b'}],
    det:[{id:'a'}],extra:{list:[{id:'c'}],data:{c:mark(old)}},
    lag:{data:{a:mark(old)},n:1},ens:{list:[{id:'a'},{id:'b'}],data:{a:mark(old),b:mark(t0)},total:20}};
  const google = S.goog = {pop:[[1]],routeId:1,when:t0};
  const sync = ctx.recompute;
  ctx.recompute=()=>{
    sync();
    const risks=[{kind:'wind',level:2,label:'Vento atual'}];
    if(S.wx.models.a) risks.push({kind:'thunder',level:3,label:'Trovoada antiga'});
    S.trip.pts[1].risks=risks;
  };
  ctx.refreshWeather=async()=>false;
  L.start();pos();await flush();
  assert.match(panel(),/Trovoada antiga/);
  advance(1);await tick();
  assert.doesNotMatch(panel(),/Trovoada antiga/);
  assert.match(panel(),/Vento atual/);
  assert.equal(S.goog,google);
  assert.equal(S.wxAt,t0);
  assert.deepEqual(Object.keys(S.wx.models),['b']);
  assert.equal(S.wx.extra.list.length,0);assert.equal(S.wx.lag.n,0);assert.equal(S.wx.ens.total,10);
  assert.ok(!S.wx.det,'recalcular membros detalhados sem os vencidos');
  S.wxAt=old;S.wx.fetchedAt=old;S.wx.models.b.fetchedAt=old;S.wx.ens.data.b.fetchedAt=old;
  await tick();
  assert.equal(S.wx.none,true);assert.equal(S.wxAt,null);
  assert.equal(S.goog,google);
  S.gOnly=true;S.wx.fog={fetchedAt:old,models:{a:mark(old)},list:[{id:'a'}]};S.fogAt=old;
  L.render();
  assert.ok(!S.wx.fog);assert.equal(S.fogAt,null);assert.equal(S.goog,google);
  L.stop();
}

// Live e Short reais com respostas, relógio, GPS e áudio simulados.
function withMinutes(segments){
  const test=setup(), {ctx,L,S}=test;
  const sound={calls:0,tones:0};
  ctx.window.AudioContext=class {
    state='running'; currentTime=0;
    resume(){return Promise.resolve();}
    close(){return Promise.resolve();}
    createGain(){return {gain:{setValueAtTime:noop,exponentialRampToValueAtTime:noop},connect:noop};}
    createOscillator(){return {frequency:{},connect:noop,start(){sound.tones++;},stop:noop};}
  };
  S.samples.forEach((s,i)=>Object.assign(s,{lat:0,lon:i/10}));
  S.goog={pop:[[0]],routeId:S.routeId,when:t0};
  ctx.Goog={allowed:()=>true,getKey:()=>'mock',usage:()=>0,instant:Date.parse,
    fresh:r=>ctx.Date.now()-r.when<HOUR,globalError:()=>false,
    async request(name,url){
      assert.equal(name,'rain');
      sound.calls++;
      return {segments:segments(+new URL(url).searchParams.get('location.longitude'))};
    }};
  ctx.Short=vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../src/short.js'),'utf8')+'\nShort;',
    {...ctx,Live:L,URLSearchParams,clearTimeout:noop,setTimeout:noop});
  ctx.$('#short-rain').checked=ctx.$('#pref-sound').checked=true;
  return {...test,sound};
}
function segment(a,b,type,intensity){
  const iso=m=>new Date(t0+m*MIN).toISOString();
  return {timeFrame:{startTime:iso(a),endTime:iso(b)},type,intensity};
}
async function minuteSounds(){
  const {L,S,ctx,pos,lose,sound,compact}=withMinutes(lon=>lon===.1 ? [
    segment(9,11,'RAIN','HEAVY'),segment(11,12,'NONE','HEAVY'),
    segment(12,14,'RAIN','HEAVY'),segment(13,14,'HAIL'),segment(14,15,'RAIN','LIGHT'),
    segment(15,16,'SNOW','MODERATE')
  ] : [segment(0,30,'NONE')]);
  const [a,b]=S.trip.pts;
  L.start();pos();await flush();
  assert.match(compact(),/Chuva forte no km 10/);
  assert.equal(sound.tones,1,'só há chuva na previsão por minuto');
  const rain={kind:'rain',level:2,label:'Chuva moderada'};
  b.risks=[rain];L.render();L.render();
  a.risks=[rain];L.render();L.render();
  assert.equal(sound.tones,1,'a confirmação horária cobre o mesmo ponto, mesmo começando antes');
  a.risks=[];b.risks=[];
  for(const m of [11,13,14]){
    b.t=t0+m*MIN;L.render();
    assert.equal(ctx.Short.report().events.length,0,'dados divergentes, sobrepostos ou sem risco');
  }
  assert.equal(sound.tones,1);
  b.t=t0+15*MIN;L.render();L.render();
  assert.equal(sound.tones,2,'novo fenômeno no mesmo ponto');
  b.t=t0+16*MIN;L.render();
  assert.equal(ctx.Short.report().events.length,0,'fim do intervalo é exclusivo');
  b.t=t0+10*MIN;lose();
  assert.equal(ctx.Short.report().events.length,0,'GPS em pausa');
  assert.equal(sound.calls,3,'revalidar a passagem não consulta o provedor');
  L.stop();
}
async function minuteReturn(){
  const {L,S,pos,advance,sound,ctx}=withMinutes(lon=>[
    segment(0,32,lon===0?'HAIL':'NONE')
  ]);
  S.samples[2].lon=0;
  S.trip.arr=S.trip.pts[2].t=t0+30*MIN+1;
  L.start();pos();await flush();
  assert.equal(sound.calls,2,'ida e volta compartilham uma consulta por local');
  assert.equal(sound.tones,1,'a volta está a mais de 30 minutos');
  advance(1);L.render();L.render();
  assert.equal(sound.tones,2,'granizo na volta entra na janela de 30 minutos');
  S.liveFrom=1;
  assert.equal(ctx.Short.report().events.length,1,'a ida já passou');
  L.stop();
  ctx.$('#pref-sound').checked=false;
  L.start();pos();await flush();
  assert.equal(ctx.Short.report().events.length,2);
  assert.equal(sound.tones,2,'som desativado');
  L.stop();
}
async function minuteEscalation(){
  const {L,S,pos,sound,ctx}=withMinutes(lon=>lon===.1 ? [
    segment(9,11,'RAIN','MODERATE'),segment(11,13,'RAIN','HEAVY')
  ] : [segment(0,30,'NONE')]);
  const p=S.trip.pts[1];
  p.risks=[{kind:'rain',level:2,label:'Chuva moderada'}];
  L.start();pos();
  assert.equal(sound.tones,1,'primeiro chega a previsão horária');
  await flush();L.render();
  assert.equal(sound.tones,1,'a previsão por minuto confirmou o mesmo risco');
  p.t=t0+11*MIN;L.render();L.render();
  assert.equal(sound.tones,2,'aumento de gravidade toca uma vez');
  S.routeId++;
  assert.equal(ctx.Short.report().events.length,0,'uma rota antiga não gera som');
  L.stop();
}
(async()=>{
  for(const run of [interrupted,replay,retry,rollback,reserve,recalculate,rebase,keepStops,reconnect,quotas,fallbackNetwork,expire,minuteSounds,minuteReturn,minuteEscalation]){
    try{await run();console.log(run.name,'OK');}
    catch(e){console.error(run.name,e.message); process.exitCode=1;}
  }
})();
