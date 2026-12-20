/* Testes determinísticos do cálculo original, sem chave, navegador ou rede. */
'use strict';
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const source = name => fs.readFileSync(path.join(__dirname, '../src/app.' + name + '.js'), 'utf8');
const base = source('1');
const run = new Function('assert', [
  fs.readFileSync(path.join(__dirname,'../src/rain-guide.js'),'utf8'),
  base.slice(base.indexOf('const MIN'), base.indexOf('const measureCtx')),
  base.slice(base.indexOf('const MODELS'), base.indexOf('const API =')),
  base.slice(base.indexOf('function valueAt(')),
  'const navigator = {onLine:true}, API = {}, Prefs = {get: () => ({prim:"g"})};',
  'let S, Calib, Goog, Traf, GMap;', source('1b'), source('2'),
  '(' + check.toString() + ')()'
].join('\n'));
run(assert);

function check(){
  const dep = Date.UTC(2026, 2, 2, 10);
  Date.now = () => dep;
  const n = 31; S = {mode:'car', slack:0, samples:Array.from({length:n}, (_,i)=>({i,t:i*420,dist:i*10000,w:i===0 || i===30 ? 210:420})),
    route:{dur:30*420}, wx:emptyWx(), places:[], extra:{}, demo:true};
  Calib = {active:()=>null, current:()=>null, thr:()=>WET};
  Goog = {at:()=>null, getKey:()=>true, allowed:()=>!S.demo};
  Traf = {has:()=>false}, GMap={failed:()=>false};
  const m = {t0:dep, n:4, data:{precipitation:[[0, 5, 9, 0]]}};
  for(const [dt, h] of [[-1,0],[0,1],[MIN,1],[HOUR,2],[2*HOUR,3]]){
    assert.equal(hourIdx(m,dep+dt),h);
    assert.equal(valueAt(m,'precipitation',0,dep+dt,'bucket'),m.data.precipitation[0][h]);
  }
  const det = (series, extras={}) => ({t0:dep, n:10, data:{precipitation:S.samples.map(series), ...extras}});
  const setCore = d => {
    S.wx.list=MODELS;
    S.wx.models=Object.fromEntries(MODELS.map(m=>[m.id,d]));
    delete S.wx.det;
  };
  const setEnsembles = f => {
    S.wx.ens.list=ENS;
    ENS.forEach(({id},k)=>{
      const m = [51,31,40][k];
      S.wx.ens.data[id]={n:10,m,t0:dep,rows:S.samples.map((sm,i)=>Array.from({length:m},(_,j)=>Array(10).fill(f(i,j,m))))};
    });
  };
  setCore(det(()=>Array(10).fill(0)));
  setEnsembles((i,j) => j%31===i ? 8 : 0);
  let trip = computeTrip(dep), verdict = buildVerdict(trip);
  assert.equal(pct(trip.et.pAny),'84%');
  assert.ok(trip.pts.every(p=>p.pop<.1));
  assert.match(verdict.head,/84%/);
  const reading=rainReading(trip.pts[0],trip);
  assert.match(reading,/Chance de chuva.*Volume se chover.*8,0 mm.*Chuva forte/);
  assert.doesNotMatch(reading,/Sem dados/);
  for(const [mm,level] of [[0,'Sem chuva'],[.02,'Traços de chuva'],[.2,'Chuva fraca'],[2,'Chuva moderada'],[6,'Chuva forte'],[15,'Chuva muito forte']]){
    assert.equal(rainIntensity({amt:mm}),level);
  }
  for(const mm of [.2,2,6,15]){
    assert.match(amountText(mm-.001),/^menos de /,'evita arredondar para uma classe mais forte');
  }
  Traf = {has:()=>true, at:i=>i===1 ? null : 0};
  const traffic = buildVerdict(trip).notes.map(n=>n.html).join(' ');
  assert.match(traffic,/Trânsito sem informação em 1 trecho/);
  assert.doesNotMatch(traffic,/livre em todo/);
  Traf = {has:()=>false};
  assert.doesNotMatch(JSON.stringify(verdict),/seco|min de chuva/i);

  setEnsembles((i,j,m)=>i===10 && j<Math.ceil(m*.9) ? 1 : i===11 && j<Math.ceil(m*.12) ? 20 : i===12 && j<Math.ceil(m*.45) ? 1 : 0);
  trip = computeTrip(dep);
  assert.equal(pct(trip.et.pHeavy),'11%');
  assert.equal(trip.episodes.length,2);
  assert.doesNotMatch(buildVerdict(trip).head,/forte/);
  for(const {ens:e} of trip.pts) assert.ok(e.p15<=e.p6 && e.p6<=e.p2 && e.p2<=e.pop);

  S.wx=emptyWx();
  setCore(det((_,i)=>Array(10).fill(i===30?null:0)));
  trip=computeTrip(dep);
  assert.equal(trip.pts.at(-1).pop,null);
  assert.equal(trip.coverage.known,30);
  assert.equal(trip.et,null);
  assert.match(buildVerdict(trip).head,/parcial/);
  assert.match(rainSummary(trip.pts.at(-1)),/Sem previsão/);
  assert.match(rainReading(trip.pts.at(-1),trip),/Sem dados/);
  assert.doesNotMatch(rainReading(trip.pts.at(-1),trip),/0,0 mm|0%|Sem chuva/);
  assert.match(rainReading(trip.pts[0],trip),/Sem chuva nos cenários/);

  setCore(det(()=>Array(10).fill(0),{
    weather_code:S.samples.map(()=>[0,45,0]), visibility:S.samples.map(()=>[20000,500,20000])
  }));
  let p = computeTrip(dep+5*MIN).pts[0];
  assert.equal(p.fog,false); assert.equal(p.vis,20000);
  p = computeTrip(dep+HOUR).pts[0];
  assert.ok(p.fog && p.lowVis);
  S.demo=false;
  const hourly={pop:null, qpf:5, vis:500, gust:97, th:80, temp:28, rh:60, day:true};
  Goog.at=()=>hourly;
  p=computeTrip(dep).pts[0];
  assert.equal(p.pop,0); assert.equal(p.src,'app'); assert.equal(p.gqpf,5);
  assert.ok(p.disagreement && p.wind && p.thunder);
  S.wx=emptyWx();
  p=computeTrip(dep).pts[0];
  assert.equal(p.pop,null); assert.equal(p.amt,5);
  assert.match(rainReading(p,trip),/Sem dados.*Total do Google.*5,0 mm.*Chuva moderada/);
  const shifted={...p,googleFrom:dep-30*MIN,googleTo:dep+30*MIN};
  assert.ok(rainReading(shifted,trip).includes('volume '+intervalText(shifted.googleFrom,shifted.googleTo)));
  assert.deepEqual(p.risks.map(r=>r.kind),['thunder','wind','visibility','rain']);
  assert.equal(p.fog,false);
  Object.assign(hourly,{pop:.1,qpf:22,vis:850,th:39});
  p=computeTrip(dep).pts[0];
  assert.equal(p.amt,22); assert.equal(p.thunder,false);
  assert.ok(p.lowVis && !p.fog && p.risks.some(r=>r.kind==='rain'));
  Object.assign(hourly,{pop:.8, qpf:null,vis:1600,rh:98,th:40});
  p=computeTrip(dep).pts[0];
  assert.equal(p.amt,null); assert.equal(p.fog,false); assert.equal(p.thunder,true);
  assert.match(rainReading(p,trip),/80%.*Sem dados/);
  Object.assign(hourly,{qpf:1.2});
  p=computeTrip(dep).pts[0];
  assert.equal(p.amt,1.2); assert.equal(p.fog,true);

  Goog.at=(_,t)=>({pop:t>=dep && t<dep+2*HOUR?.6:0});
  for(const t of [dep,dep+MIN]) assert.deepEqual(riskWindow(0,t),{from:dep,to:dep+2*HOUR,hours:2});
  assert.equal(riskWindow(0,dep-1),null);
  assert.equal(riskWindow(0,dep+2*HOUR),null);

  S.samples=S.samples.slice(0,19); S.liveFrom=6; S.liveDistance=60000;
  S.route.dur=S.samples.at(-1).t;
  Goog.at=i=>i<6?null:{...hourly,pop:1,th:20,vis:10000,gust:10};
  S.departMs=dep; trip=S.trip=computeTrip(dep);
  assert.deepEqual(trip.coverage,{known:13,total:13,partial:false});
  assert.equal(trip.gt.pMax,1);
  assert.equal(trip.gt.km30,120000);
  assert.ok(listIndices().every(i=>i>=6));
  assert.match(buildVerdict(trip).head,/100%/);
  assert.match(slotText(currentSlot()),/100%/);
  assert.equal(exploreDay(dep)[0].pMax,1);
  assert.deepEqual(weatherAge([{a:{cached:true,fetchedAt:20},b:{cached:false,fetchedAt:40}}]),{cached:true,fetchedAt:20});
  console.log('Intervalos, alertas, lacunas, volumes, riscos e cobertura dos trechos à frente conferidos.');
}
