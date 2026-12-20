/* Regressões do GPS com relógio, sensores, DOM e rede controlados. Usa o Live real. */
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict'), vm = require('node:vm');
const src = fs.readFileSync(path.join(__dirname, '../src/app.3.js'), 'utf8');
const core = fs.readFileSync(path.join(__dirname,'../src/app.1.js'),'utf8');
const meteo = fs.readFileSync(path.join(__dirname,'../src/app.1b.js'),'utf8');
const live = fs.readFileSync(path.join(__dirname,'../src/deviation.js'),'utf8') + core.slice(core.indexOf('function wrapLon('),core.indexOf('const measureCtx')) +
  meteo.slice(meteo.indexOf('function weatherAge('),meteo.indexOf('function locationsOf(')) +
  meteo.slice(meteo.indexOf('const emptyWx ='),meteo.indexOf('async function loadWeather(')) +
  src.slice(src.indexOf('const Live ='), src.indexOf('/* acesso para testes'));
const t0 = Date.UTC(2026, 10, 3, 12), MIN = 60000, HOUR = 60 * MIN;
let time = t0, fix, fail, tick, visibility, plans = 0, attempts = 0, cleared = 0;
const noop = () => {}, elements = {}, $ = key => elements[key] ||= {
  querySelector: key => key === '#lm-stop' ? null : ({}), setAttribute: noop, addEventListener: noop, insertAdjacentHTML: noop, innerHTML: '', textContent: ''
};
const samples = Array.from({length: 19}, (_, i) => ({dist: i * 10000, t: i * 600}));
const pts = samples.map(({t}) => ({t: t0 + t * 1000, pop: .01, klass: 0, risks: []}));
const S = {
  mode: 'car', routeMode: 'car', slack: 0, pick: {}, departMs: t0, routeId: 7, wxAt: t0, wx: {}, samples,
  route: {coords: [[0, 0], [1.8, 0]], dist: 180000, cumDist: [0, 180000], cumDur: [0, 10800]},
  trip: {arr: t0 + 3 * HOUR, pts}
};
const ctx = {
  AbortController,
  S, $, MIN, HOUR, Date: class extends Date {static now(){ return time; }},
  setInterval(f){ tick = f; return 1; }, clearInterval(){ cleared++; }, location: {protocol:'https:'}, window: {},
  navigator: {geolocation:{watchPosition(f, e){ fix = f; fail = e; return 1; }, clearWatch(){ cleared++; }}},
  document:{visibilityState:'visible',addEventListener(name, fn){ if(name === 'visibilitychange') visibility = fn; }},
  isMobile:()=>false, Prefs:{get:()=>({})}, Stats:{each:noop}, MapCtl:{me:noop, meOff:noop}, Short:{formatAlert:s=>s,alerts:()=>[],render:noop,stop:noop,refresh:noop},
  clamp:(v,a,b)=>Math.max(a,Math.min(v,b)), kmText:String, nf:String, minText:String, durText:String, cap:String, hhmm:t=>new Date(t).toISOString().slice(11,16),
  esc:String, nearName:()=>'', perto:(_,i)=>'ponto '+i, rainSummary:p=>p.pop==null?'Sem previsão':'Chuva pouco provável', setScrub:noop, lastFix:null,
  Traf:{at:()=>null}, Goog:{getKey:()=>null}, wxOk:()=>true, recompute:()=>{ S.trip.first=S.liveFrom; },
  isoLocal:String,pad2:String,els:{date:{},time:{},from:{}},Vias:{set:noop},Pins:{},HERE_LABEL:'aqui',hereObj:()=>({}),
  plan:async options=>{ plans++;ctx.planned=options; }, refreshWeather:async()=>{ attempts++; throw Error('offline'); }
};
vm.runInNewContext(live+'\nthis.live=Live;', ctx);
const pos = (lon, lat=0, accuracy=10, timestamp=time) => fix({coords:{latitude:lat,longitude:lon,accuracy},timestamp});
const panel = () => $('#live').innerHTML;
const mini = () => $('#live-mini').innerHTML;
(async()=>{
  const L=ctx.live;
  pts[1].pop=null;
  pts[2].risks=[{kind:'thunder',level:3,label:'Trovoadas possíveis'},{kind:'wind',level:2,label:'Rajadas de 97 km/h'}];
  L.start(); assert.equal(L.etaPaused(),true); pos(0);
  assert.equal(L.etaPaused(),false);
  assert.match(panel(),/Sem previsão/); assert.match(panel(),/Trovoadas/); assert.match(panel(),/97 km/);
  assert.match(mini(),/Trovoadas/); assert.doesNotMatch(panel(),/Nenhum aviso|Sem chuva/);
  time+=1;pos(0,.01,150); assert.match(panel(),/imprecis/i); assert.doesNotMatch(mini(),/Chegada prevista/);
  assert.equal(L.etaPaused(),true);
  pos(0,.01); await tick(); fail({code:2}); time+=4*MIN; await tick();
  assert.equal(plans,0); assert.match(mini(),/GPS sem sinal/); assert.doesNotMatch(panel(),/Chegada prevista|em 10 min/);
  pos(0,.01,10,time-2*MIN); assert.match(panel(),/GPS sem sinal/);
  pos(0,.01); time+=61000; await tick(); assert.match(panel(),/GPS sem sinal/);
  S.pins = [{d: 0}, {d: 305}, {d: 90000}];
  pos(0,.01); await tick(); assert.equal(plans,0);
  for(let i=0;i<2;i++){ time+=4000; pos(0,.01); await tick(); }
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(plans,1); assert.match(panel(),/rota anterior/); assert.doesNotMatch(panel(),/Rota refeita/);
  assert.deepEqual(ctx.planned.pins.map(p=>p.d), [305,90000]);
  time+=4999;pos(0,.01);await tick();assert.equal(plans,1);
  time+=1;pos(0,.01);await new Promise(resolve=>setImmediate(resolve));assert.equal(plans,2);
  time+=1000;pos(.6); assert.equal(S.liveFrom,6); assert.ok(Math.abs(S.liveDistance-60000)<.01);
  ctx.document.visibilityState='hidden'; visibility();
  ctx.document.visibilityState='visible'; visibility();
  assert.doesNotMatch(mini(),/Chegada prevista/);
  pos(.6,0,10,time-100);
  assert.equal(L.hasFix(),false);
  assert.doesNotMatch(mini(),/Chegada prevista/);
  time+=4*HOUR; pos(.6); await tick(); await tick();
  assert.equal(S.wxAt,t0); assert.equal(attempts,1);
  time+=1000;pos(1.79); S.trip.arr=time+2*MIN; L.render(); assert.match(panel(),/chegada/i); assert.doesNotMatch(panel(),/em 10 min/);
  const oldFix=fix; L.stop(); assert.ok(cleared>=2); assert.equal(S.liveFrom,0);
  L.start(); oldFix( {coords:{longitude:1.8,latitude:0,accuracy:5}, timestamp:time} );
  assert.doesNotMatch(mini(),/Chegada prevista/); L.stop();
  // Um aviso de serviço sem cobertura não deve ocultar uma rajada iminente.
  ctx.Short.alerts=()=>['Consultas de curto prazo pendentes'];
  S.routeMode='foot'; S.trip.arr=time + 35 * MIN; S.wxAt=time;
  pts.forEach((p,i)=>{ p.t=time + i*MIN*2; });
  let resolve;
  ctx.Goog={getKey:()=>true, allowed:()=>true, load:opt=>new Promise(done=>{ resolve=()=>{ assert.equal(opt.valid(), false); done(null); }; })};
  L.start(); pos(0); assert.match(mini(),/Trovoadas/);
  assert.match(panel(),/em 5 min/); assert.match(panel(),/em 15 min/); assert.doesNotMatch(panel(),/em 60 min/);
  L.stop(); resolve(); await Promise.resolve();
  assert.equal(L.on(),false);
  assert.equal(L.etaPaused(),false);
  assert.equal($('#live').hidden,true);
  // Uma consulta em voo cancelada ao ocultar o app não adia a próxima por 15 minutos.
  let calls=0, obsolete;
  ctx.Goog.load=options=>{
    calls++;
    if(calls===1) return new Promise(done=>{ obsolete=()=>{assert.equal(options.valid(),false);done(null);}; });
    return Promise.resolve(null);
  };
  L.start(); pos(0); assert.equal(calls,1);
  ctx.document.visibilityState='hidden'; visibility();
  ctx.document.visibilityState='visible'; visibility();
  obsolete(); time+=1000; pos(0);
  assert.equal(calls,2); await tick(); L.stop();
  // Partida marcada para amanhã e GPS a 3,3 km da rota. Os horários do plano
  // não podem ser anunciados como a previsão para agora.
  ctx.Goog={getKey:()=>null};
  S.departMs=time+24*HOUR; S.trip.arr=S.departMs+3*HOUR;
  ctx.els.date.value='amanhã';
  L.start(); pos(0,.03);
  assert.match(mini(),/previsões em pausa/);
  assert.doesNotMatch(mini()+panel(),/Chegada prevista|Trovoadas|em 5 min/);
  time+=45000; pos(0);
  assert.equal(ctx.els.date.value,String(time));
  assert.equal(L.etaPaused(),false);
  assert.match(panel(),/Chegada prevista/);
  L.stop();
  // Uma saída estimada às 09:59:45 chega a uma amostra de 30 s às 10:00:15.
  // Truncar a partida para 09:59:00 consultaria a hora encerrada às 10h.
  time = t0 + 15000;
  S.departMs = t0 - MIN;
  S.routeMode = 'car';
  const read = src.slice(src.indexOf('function readDepart()'),src.indexOf('S.nowMode = true;'));
  ctx.isoLocal = ms => new Date(ms).toISOString().slice(0,10);
  ctx.pad2 = n => String(n).padStart(2,'0');
  ctx.Date = class extends Date {
    static now(){ return time; }
    constructor(...args){ super(args.length > 1 ? Date.UTC(...args) : args[0]); }
    getHours(){ return this.getUTCHours(); }
    getMinutes(){ return this.getUTCMinutes(); }
  };
  const readUTC = new Function('S','els','MIN','Date',read+';return readDepart;')(S,ctx.els,MIN,ctx.Date);
  ctx.els.date.value = ctx.isoLocal(time);
  ctx.els.time.value = '11:59';
  L.start(); pos(.005);
  assert.equal(Math.round(readUTC()), time-30000);
  assert.equal(S.liveFrom,1);
  const guarded = src.slice(src.indexOf('function canEditDeparture()'),src.indexOf('function setDeparture(ms)'));
  let restored, refused;
  const canEdit = new Function('S','Live','writeWhen','showError','AppError',guarded+';return canEditDeparture;')(
    S,L,t=>{restored=t;},e=>{refused=e;},Error);
  assert.equal(canEdit(),false); assert.equal(L.on(),true);
  assert.match(refused.message,/GPS/); assert.equal(restored,S.liveDepart);
  L.stop();
  assert.equal(canEdit(),true);
  // Um alerta em 45 minutos não deve silenciar uma ocorrência em 5 minutos.
  let sounds=0;
  ctx.Short.alerts=()=>[];
  pts.forEach((p,i)=>{ p.t=time+i*5*MIN; p.risks=[]; });
  pts[1].risks=[{kind:'fog',level:2,label:'Neblina'}];
  pts[9].risks=[{kind:'wind',level:3,label:'Vento'}];
  ctx.window.AudioContext=class {
    state='running'; currentTime=0;
    resume(){ return Promise.resolve(); } close(){ return Promise.resolve(); }
    createGain(){ return {gain:{setValueAtTime:noop,exponentialRampToValueAtTime:noop},connect:noop}; }
    createOscillator(){ return {frequency:{},connect:noop,start(){sounds++;},stop:noop}; }
  };
  $('#pref-sound').checked=true;
  S.departMs = time;
  L.start(); pos(0);
  assert.equal(sounds,1); assert.match(mini(),/Neblina/); L.stop();
  // Ao falhar a atualização, não anunciar engarrafamento da viagem de amanhã.
  pts.forEach(p=>{ p.risks=[]; });
  S.route.google=true; S.route.drive=true; S.route.dep=time+24*HOUR; S.route.fetchedAt=time;
  ctx.Traf.live=async()=>{ throw Error('sem trânsito'); };
  ctx.Traf.at=()=>S.route.trafficUnavailable ? null : 2;
  L.start(); pos(0); await tick(); await Promise.resolve();
  assert.doesNotMatch(panel(),/congestionado/);
  assert.match(mini(),/trânsito/i);
  L.stop(); S.route.google=false;
  L.start(); pos(0); fail({code:1});
  assert.equal(ctx.lastFix,null);
  assert.equal(L.on(),false);
  ctx.navigator.geolocation.watchPosition=()=>{throw Error('bloqueado');};
  L.start();
  assert.equal(L.on(),false);
  assert.match(panel(),/GPS indisponível/);
  console.log('GPS, risco, cache e reinício validados');
})().catch(e=>{ console.error(e);process.exitCode=1; });
