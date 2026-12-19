/* Simulação sem rede de perda/retomada do GPS entre a consulta e a resposta. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname,'../src/app.3.js'),'utf8');
const core = fs.readFileSync(path.join(__dirname,'../src/app.1.js'),'utf8');
const live = fs.readFileSync(path.join(__dirname,'../src/deviation.js'),'utf8') + core.slice(core.indexOf('function wrapLon('),core.indexOf('const measureCtx')) +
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
  const ctx={AbortController,S,$,MIN,HOUR,Date:class extends Date{static now(){return time;}},
    navigator:{geolocation:{watchPosition(f,e){fix=f;fail=e;return 1;},clearWatch:noop}},
    document:{visibilityState:'visible',addEventListener:noop},window:{},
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
  return {ctx,S,L:ctx.L,pos,lose:()=>fail({code:2}),advance:n=>{time+=n;},tick:()=>tick(),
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
(async()=>{
  for(const run of [interrupted,replay,retry,rollback,reserve,recalculate,rebase]){
    try{await run();console.log(run.name,'OK');}
    catch(e){console.error(run.name,e.message); process.exitCode=1;}
  }
})();
