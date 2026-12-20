/* Contratos dos horários UTC, dados ausentes e precedência de avisos. Sem rede. */
'use strict';
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const source = n => fs.readFileSync(path.join(__dirname,'../src/app.' + n + '.js'),'utf8');
const core = source('1');
const fixed = Date.UTC(2026,0,2,12);
const run = new Function('assert','Date',[
  core.slice(core.indexOf('const MIN ='),core.indexOf('const measureCtx')),
  core.slice(core.indexOf('const MODELS'),core.indexOf('const API =')),
  core.slice(core.indexOf('function valueAt(')),
  'const API={meteo:"https://mock/"}, Budget={wait:()=>0}, Calib={active:()=>null,thr:()=>WET};',
  'const Prefs={get:()=>({prim:"g"})}, Goog={allowed:()=>true,at:()=>null}, AppError=Error;',
  'let S, cachedJSON;', source('1b'), source('2'), 'return ('+check.toString()+')()'
].join('\n'));
run(assert,class extends Date{
  constructor(...args){super(...(args.length?args:[fixed]));}
  static now(){return fixed;}
}).catch(e=>{console.error(e);process.exitCode=1;});

async function check(){
  const t=Date.now(), time=[t/1000,t/1000+3600,t/1000+7200], mk=i=>({lat:-12,lon:-44+i/2,t:i*240,dist:i*1000,w:240});
  for(const n of [23,24,44,45,68,100]){
    const grid=ensCells(Array.from({length:n},(_,i)=>mk(i)));
    assert.equal(grid.cells.length,22);
    assert.equal(grid.idx[0],0);
    assert.equal(grid.idx.at(-1),21);
    assert.equal(grid.cells.at(-1).lon,mk(n-1).lon);
  }
  const loop=ensCells([...Array.from({length:45},(_,i)=>mk(i)),mk(29)]);
  assert.equal(loop.cells[loop.idx.at(-1)].lon,mk(29).lon);
  assert.equal(loop.idx[29],loop.idx.at(-1));
  assert.ok(!wxCovers({span:[t,t+HOUR]},t+HOUR,0));
  const samples=[mk(0),mk(1)];
  S={mode:'car',samples,slack:0,route:{dur:240},wx:emptyWx()};
  const raw=[{hourly:{time,precipitation:[null,0,3],visibility:[-1,10000,10000],weather_code:[1,99,0]}},
    {hourly:{time:[time[0],time[2]],precipitation:[0,7],visibility:[500]}}];
  cachedJSON=async()=>raw;
  const m=MODELS[0];
  const d=(await fetchModels([m],VARS,samples,'',''))[m.id];
  assert.deepEqual(d.data.precipitation[1],[0,null,7]);
  assert.equal(d.data.visibility[1],null);
  S.wx.list=[m]; S.wx.models[m.id]=d;
  const p=computeTrip(t+MIN).pts;
  assert.ok(p[0].thunder && p[0].hail);
  assert.equal(p[0].sky,1);
  assert.equal(p[0].vis,null);
  assert.equal(p[0].lowVis,false);
  assert.equal(p[0].risks.find(r=>r.kind==='thunder').evidence,99);
  assert.equal(p[1].pop,null);
  assert.equal(computeTrip(t+HOUR).pts[1].pop,1);
  assert.throws(()=>hourlyGrid([{hourly:{time:[time[0],time[0]]}}]));
  raw[1].hourly.precipitation_member01=[0,9];
  raw[0].hourly.precipitation_probability=[10,20,30];
  const e=await fetchEnsemble('mock',ensCells(samples),'','');
  assert.equal(e.m,2);
  assert.deepEqual(e.rows[1][1],[0,null,9]);
  assert.deepEqual(e.rows[0][1],[]);

  // Pesos decimais iguais dos dois modelos. A mediana inferior é 1, não 20.
  const trio=[mk(0),mk(1),mk(2)];
  const det=row=>({n:3,t0:t,data:{precipitation:trio.map(()=>row)}});
  const state={wx:emptyWx(),samples:trio};
  state.wx.list=MODELS.slice(0,2);
  state.wx.models[m.id]=det([1,1,1]);
  state.wx.models[MODELS[1].id]=det([20,20,20]);
  assert.equal(ensAt(1,t,state).wetMed,1);
  // As duas horas vizinhas somam 30%, o limiar exato do aviso.
  for(const d of Object.values(state.wx.models)) d.data.precipitation=trio.map(()=>[6,0,6]);
  const atCut=ensAt(1,t,state);
  assert.equal(atCut.p6,.3);
  assert.equal(klassOf(atCut.pop),2);
  assert.equal(pointRisks({ens:atCut,t})[0].level,3);

  // Rodadas da véspera sozinhas não garantem tempo seco.
  S.wx=emptyWx();
  const dry={n:3,t0:t,data:{precipitation:samples.map(()=>[0,0,0])}};
  S.wx.lag={data:{a:dry,b:dry},n:2};
  assert.equal(ensAt(0,t),null);
  assert.equal(ensTrip(t),null);
  assert.equal(computeTrip(t).coverage.known,0);

  // Queda total dos modelos detalhados. Usar os membros disponíveis, com lacunas explícitas.
  cachedJSON=async url=>{
    if(!url.startsWith(API.ens)) throw new Error('indisponível');
    const hourly={time};
    for(let i=0;i<10;i++) hourly[i?'precipitation_member0'+i:'precipitation']=[9,i<3?6:i<6?2:0,9];
    return samples.map(()=>({hourly}));
  };
  S.wx=await loadWeather(samples,t,240);
  const partial=computeTrip(t);
  assert.equal(partial.coverage.partial,true);
  assert.equal(partial.pts[0].pop,.6);
  assert.equal(partial.pts[0].ens.p6,.3);
  assert.equal(partial.pts[0].ens.p2,.6);
  assert.equal(partial.pts[0].conditional,2);
  assert.equal(partial.et.pHeavy,.3);

  // O Google prevê chuva moderada em fuso com meia hora. O alerta segue sua intensidade e seu intervalo.
  const from=t-HOUR/2, goog={pop:.6,qpf:2,start:from,end:from+HOUR,when:t,gust:88};
  Goog.at=(_,at)=>from<=at && at<from+HOUR ? goog : null;
  const mixed=computeTrip(t).pts[0], rain=mixed.risks.find(r=>r.kind==='rain');
  assert.equal(mixed.amt,2);
  assert.equal(mixed.src,'g');
  assert.equal(rain.source,'Google');
  assert.equal(rain.evidence,2);
  assert.equal(rain.level,2);
  assert.equal(rain.from,from);
  assert.equal(rain.to,from+HOUR);
  assert.equal(mixed.ens.p6,.3); // continua disponível para a comparação explícita
  goog.qpf=null;
  const fallback=computeTrip(t).pts[0].risks.find(r=>r.kind==='rain');
  assert.equal(fallback.source,'Open-Meteo');
  assert.equal(fallback.level,3);
  assert.equal(fallback.from,t);
  assert.equal(mixed.risks.find(r=>r.kind==='wind').from,from);
  assert.deepEqual(riskWindow(0,t),{from,to:from+HOUR,hours:1});
  goog.qpf=12;
  assert.equal(computeTrip(t).pts[0].risks.find(r=>r.kind==='rain').source,'Google');
  console.log('OK · previsão horária, lacunas, reserva, limiares e alertas de fontes distintas.');
}
