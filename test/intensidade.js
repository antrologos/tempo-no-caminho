/* Chuva intensa, lacunas e diferenças de fonte. Dados artificiais sem rede ou chaves. */
'use strict';
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const source = name => fs.readFileSync(path.join(__dirname,'../src/app.'+name+'.js'),'utf8');
const base=source('1'), live=source('3');
const run=new Function('assert',[
  fs.readFileSync(path.join(__dirname,'../src/rain-guide.js'),'utf8'),
  base.slice(base.indexOf('const MIN'),base.indexOf('const measureCtx')),
  base.slice(base.indexOf('const MODELS'),base.indexOf('const API =')),
  base.slice(base.indexOf('function valueAt(')),
  'let prim="g", signals; const navigator={onLine:true}, API={}, Prefs={get:()=>({prim})};',
  'const Short={alerts:()=>["Aviso oficial"]}, signal=events=>{signals=events;};',
  live.slice(live.indexOf('  function warnings(pts'),live.indexOf('  function offPlan(now)')),
  'let S, Calib, Goog, Traf, GMap, WNChart;',source('1b'),source('2'),
  '('+check.toString()+')()'
].join('\n'));
run(assert);

function check(){
  const dep=Date.UTC(2026,11,20,6);
  Date.now=()=>dep;
  const series=(mm,code=0)=>({t0:dep,n:3,fetchedAt:dep,data:{
    precipitation:[Array.isArray(mm)?mm:[mm,mm,mm]],weather_code:[[0,code,0]],
    wind_gusts_10m:[[1,1,1]],temperature_2m:[[22,22,22]],visibility:[[9000,9000,9000]]}});
  function init(a,b){
    S={mode:'car',slack:0,samples:[{i:0,t:60,w:60,dist:0}],route:{dur:60},
      wx:emptyWx(),wxAt:dep,extra:{},places:[],demo:false};
    Calib={active:()=>null,current:()=>null,thr:()=>WET};
    Goog={at:()=>null,getKey:()=>true,allowed:()=>true};
    Traf={has:()=>false,at:()=>null}; GMap={failed:()=>false};
    S.wx.list=MODELS.slice(0,b?2:1);
    S.wx.models[MODELS[0].id]=a;
    if(b) S.wx.models[MODELS[1].id]=b;
  }
  const point=()=>(S.trip=computeTrip(dep)).pts[0];
  const rain=p=>p.risks.filter(r=>r.kind==='rain');
  init(series(.8),series(2.8));
  let p=point();
  assert.equal(p.ens.p6,0);
  assert.match(heavyReading(p),/Nenhum cenário.*não descarta/);
  assert.doesNotMatch(heavyReading(p),/0%/);
  assert.match(buildVerdict(S.trip).sub,/mais forte/);
  // Uma hora vizinha não equivale a um sinal de volume no momento de passagem.
  init(series([7,0,7]),series([8,0,8]));
  p=point();
  assert.equal(p.ens.p6,weightedShare(.30,.70));  // ponto único sem vizinhos espaciais
  assert.equal(rain(p)[0].nearbyOnly,true);
  assert.match(rain(p)[0].label,/incertos/);
  assert.match(heavyReading(p),/anterio/);
  init(series(6,65),series(.2,82));
  p=point();
  assert.equal(rain(p).length,1);
  assert.equal(rain(p)[0].level,3);
  assert.equal(p.ens.heavyD,1);
  assert.equal(p.ens.directD,2);
  assert.match(heavyReading(p),/50%/);
  init(series(0,82),series(0));
  p=point();
  assert.equal(rain(p)[0].indirect,true);
  assert.match(rain(p)[0].label,/1 modelo/);
  assert.match(buildVerdict(S.trip).head,/sinal de chuva forte/);
  assert.match(rainReading(p,S.trip),/Sinais divergentes/);
  assert.doesNotMatch(rainReading(p,S.trip),/sem chuva/i);
  assert.match(rainSummary(p),/divergentes/);
  assert.doesNotMatch(buildVerdict(S.trip).head,/baixa/);
  assert.equal(p.ens.p6,0);
  // Códigos, mesmo sem volume, precisam chegar ao aviso sem inventar mm ou porcentagem.
  init(series(null,65),series(null,82));
  p=point();
  assert.equal(p.pop,null);
  assert.equal(rain(p).length,1);
  assert.equal(rain(p)[0].indirect,undefined);
  assert.equal(heavyReading(p),'');
  init(series(0));
  S.wx.lag={data:{old:series(18)},n:1};
  p=point();
  assert.equal(p.ens,null);
  assert.equal(S.trip.et,null);
  assert.equal(p.singleModel,true);
  assert.doesNotMatch(rainSummary(p),/0%/);
  assert.equal(rain(p).length,0);
  init(series(.8),series(1));
  const gg={index:0,start:dep,end:dep+HOUR,pop:0,qpf:0,type:'HEAVY_RAIN',when:dep};
  Goog.at=()=>gg;
  p=point();
  assert.equal(p.internalConflict,true);
  assert.equal(rain(p).length,1);
  assert.equal(rain(p)[0].source,'Google');
  assert.match(rain(p)[0].label,/forte/);
  assert.equal(p.ens.p6,0);
  assert.match(buildVerdict(S.trip).head,/sinal de chuva forte/);
  assert.match(rainReading(p,S.trip),/Sinais divergentes/);
  assert.doesNotMatch(rainReading(p,S.trip),/sem chuva/i);
  assert.match(rainSummary(p),/divergentes/);
  gg.type='HEAVY_SNOW';
  p=point();
  assert.equal(rain(p).length,0);
  assert.equal(heavyReading(p),'');
  gg.type='RAIN';
  gg.pop=.75;
  p=point();
  WNChart={forPassage:()=>({start:dep,mm:[2,0,1],ranges:[[25,50]]})};
  assert.match(rainComparison(p,gg,false),/Open-Meteo.*Google Weather.*WeatherNext 3.*25–50%/);
  assert.doesNotMatch(rainComparison(p,{...gg,index:2},false),/Google Weather/);
  assert.match(rainComparison({...p,n:1,ens:null,popApp:1},gg,false),/Um modelo indica chuva/);
  assert.doesNotMatch(rainComparison({...p,n:1,ens:null,popApp:1},gg,false),/100%/);
  assert.doesNotMatch(rainComparison(p,{...gg,start:dep+30*MIN},false),/Google Weather/);
  assert.doesNotMatch(rainComparison({...p,modelsAt:dep-6*HOUR},gg,true),/Open-Meteo/);
  WNChart.forPassage=()=>({start:dep-HOUR,mm:[2,0,1],ranges:[[25,50]]});
  assert.doesNotMatch(rainComparison(p,gg,false),/WeatherNext/);
  assert.equal(rainComparison({...p,past:true},gg,false),'');
  assert.match(heavyReading({wn:true,data:{ranges:[null,null,[0,10]]}}),/0–10%/);
  assert.equal(heavyReading({wn:true,data:null}),'');
  // A consulta secundária não muda o sinal principal, mesmo com códigos fortes e pico aberto.
  init(series(18,82),series(20,65));
  Goog.at=()=>gg;
  Object.assign(gg,{qpf:0,pop:0,type:'CLEAR'});
  p=point();
  assert.ok(p.ens.p6>=.3);
  assert.equal(p.pop,0);
  assert.equal(p.amt,0);
  assert.equal(p.rainFallback,false);
  assert.deepEqual(chartVolumes(p,false),[null,null,0]);
  // O gráfico independente mantém seus percentis, mesmo se a viagem tiver dados do Google.
  const wnPoint={...p,data:{mm:[2.8,0,1.8,5.1]}};
  assert.deepEqual(chartVolumes(wnPoint,true),[1.8,5.1,2.8]);
  assert.deepEqual(chartVolumes({...wnPoint,past:true},true),[null,null,null]);
  assert.equal(rain(p).length,0);
  assert.equal(heavyReading(p),'');
  assert.match(buildVerdict(S.trip).head,/baixa/);
  assert.match(rainComparison(p,gg,true),/Open-Meteo.*Google Weather/);
  assert.deepEqual(warnings([p],0,dep),['Aviso oficial']);
  assert.deepEqual(signals,[]);
  Object.assign(gg,{qpf:.2,pop:.6,type:'RAIN_SHOWERS'});
  p=point();
  assert.equal(p.regime,'pancada');
  assert.equal(p.hrMore,0);
  assert.equal(rain(p).length,0);
  assert.equal(buildVerdict(S.trip).alerts.filter(a=>a.ic==='rain-heavy').length,0);
  gg.pop=null;
  p=point();
  assert.equal(p.src,'app');
  assert.equal(p.amt,.2);
  assert.equal(p.amtSource,'Google');
  assert.equal(rain(p).length,0);
  assert.ok(S.trip.et.pHeavy>=.3);
  assert.ok(!buildVerdict(S.trip).notes.some(x=>x.ic==='rain-heavy'));
  assert.ok(!buildVerdict(S.trip).chips.some(x=>x.l.includes('moderada')));
  gg.pop=.6;
  // Se falta o acumulado, o app usa a reserva e identifica o dado ausente.
  gg.qpf=null;
  p=point();
  assert.equal(p.src,'g');
  assert.equal(p.rainFallback,true);
  assert.equal(p.amtSource,'Open-Meteo');
  assert.equal(rain(p)[0].source,'Open-Meteo');
  assert.ok(buildVerdict(S.trip).notes.some(x=>x.html.includes('Open-Meteo completou')));
  gg.qpf=1;
  prim='app';
  p=point();
  assert.equal(p.src,'app');
  assert.equal(rain(p)[0].source,'Open-Meteo');
  // Mesmo a leitura leve de neblina pode incluir códigos 65 ou 82. Outros perigos permanecem.
  prim='g';
  const models=S.wx.models;
  S.wx=emptyWx();
  S.wx.fog={list:MODELS.slice(0,2),models};
  models[MODELS[1].id]=series(null,95);
  p=point();
  assert.equal(rain(p).length,0);
  assert.equal(p.thunder,true);
  assert.ok(warnings([p],0,dep).includes('Aviso oficial'));
  assert.deepEqual(signals.map(s=>s.kind),['thunder']);

}
console.log('OK · intensidade, zeros, divergência, hora exata e comparação local.');
