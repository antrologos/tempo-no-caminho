/* Contratos de previsão, sem chave, GPS ou rede. Roda o mesmo parser da página. */
'use strict';
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const source=id=>fs.readFileSync(path.join(__dirname,'../src/app.'+id+'.js'),'utf8');
const base=source('1'), epoch=Date.UTC(2026,6,1,12);
const run=new Function('assert','Date',[
  base.slice(base.indexOf('const MIN ='),base.indexOf('const measureCtx')),
  base.slice(base.indexOf('const MODELS'),base.indexOf('const API =')),
  base.slice(base.indexOf('function valueAt(')),
  'const API={meteo:"https://mock/"}, Budget={wait:()=>0}, Calib={active:()=>null,thr:()=>WET};',
  'const navigator={onLine:true}, Traf={has:()=>false}, GMap={failed:()=>false};',
  'let S, cachedJSON, pref="app"; const AppError=Error, Prefs={get:()=>({prim:pref})}, Goog={allowed:()=>true,at:()=>null};',
  source('1b'),source('2'),'return ('+check.toString()+')()'
].join('\n'));
run(assert,class extends Date {
  constructor(...args){super(...(args.length?args:[epoch]));}
  static now(){return epoch;}
}).catch(e=>{console.error(e);process.exitCode=1;});

async function check(){
  const t=Date.now(), time=[0,1,2].map(i=>t/1000+3600*i);
  const spot=i=>({i,t:i*180,lat:-22,lon:-44-i*.25,dist:i*10000,w:180});
  S={mode:'bike',slack:0,route:{dur:180},samples:[spot(0),spot(1)],wx:emptyWx()};
  const det=(code,temps=[18,22,20])=>({t0:t,n:3,data:{
    precipitation:[[0,1,0],[0,1,0]],weather_code:[[0,code,0],[0,code,0]],
    visibility:[[17000,16000,14000],[14000,12000,11000]],
    wind_gusts_10m:[[10,10,10],[10,10,10]],temperature_2m:[temps,temps]
  }});
  const model=MODELS[0];
  const set=d=>{
    S.wx=emptyWx(); S.wx.list=[model]; S.wx.models[model.id]=d;
  };
  // Um código de trovoada forte em uma hora não implica granizo.
  set(det(97));
  let first=computeTrip(t).pts[0];
  assert.equal(first.thunder,true);
  assert.equal(first.risks.find(r=>r.kind==='thunder').evidence,97);
  assert.equal(first.hail,undefined);
  assert.equal(computeTrip(t+HOUR).pts[0].thunder,false);
  set(det(94));
  assert.equal(computeTrip(t).pts[0].thunderKnown,false);
  assert.equal(computeTrip(t).coverage.partial,true);

  // Se só há temperatura às 13h, não antecipar um aviso de calor para 12h.
  set(det(0,[null,41,21]));
  for(const dt of [0,MIN,59*MIN,2*HOUR+1]){
    const p=computeTrip(t+dt).pts[0];
    assert.equal(p.temp,null);
    assert.equal(p.heat,false);
    assert.equal(p.partial,true);
  }
  assert.equal(computeTrip(t+HOUR).pts[0].temp,41);
  assert.equal(computeTrip(t+HOUR).pts[0].heat,true);
  assert.equal(computeTrip(t+90*MIN).pts[0].temp,31);
  assert.equal(computeTrip(t+2*HOUR).pts[0].temp,21);
  set(det(0,[25,null,10]));
  assert.equal(computeTrip(t).pts[0].temp,25);
  assert.equal(computeTrip(t+MIN).pts[0].temp,null);

  // Subamostragem em um retorno: o mesmo ponto físico deve receber a mesma série.
  const samples=Array.from({length:49},(_,i)=>spot(i));
  samples[24].lon=samples[0].lon;
  const sub=detSubset(samples);
  assert.equal(sub.pts.length,48);
  assert.equal(sub.map[24],0);
  assert.equal(sub.map.at(-1),47);

  // location_id zero pode vir omitido no JSON. A ordem de retorno não deve
  // transportar um temporal de uma cidade a outra.
  const entries=[{location_id:1,hourly:{time,precipitation:[0,7,0],weather_code:[0,97,0]}},
    {hourly:{time,precipitation:[0,0,0],weather_code:[0,0,0]}}];
  cachedJSON=async()=>entries;
  const get=async()=> (await fetchModels([model],VARS,S.samples,'',''))[model.id];
  set(await get());
  const trip=computeTrip(t);
  assert.equal(trip.pts[0].pop,0);
  assert.equal(trip.pts[0].thunder,false);
  assert.equal(trip.pts[1].pop,1);
  assert.equal(trip.pts[1].thunder,true);
  const grid=ensCells(S.samples);
  const ensemble=await fetchEnsemble('mock',grid,'','');
  assert.equal(ensemble.rows[1][0][1],7);
  assert.equal(ensemble.rows[0][0][1],0);
  cachedJSON=async()=>[entries[0],entries[0]];
  await assert.rejects(get);

  // Unidades explicitamente incompatíveis devem afetar apenas o campo respectivo.
  cachedJSON=async()=>S.samples.map(()=>({hourly_units:{temperature_2m:'°F',visibility:'km',
    precipitation:'inch',wind_gusts_10m:'km/h'},hourly:{time,temperature_2m:[90,94,92],
    visibility:[11,12,12],wind_gusts_10m:[0,50,60],precipitation:[0,0,0]}}));
  set(await get());
  first=computeTrip(t).pts[0];
  assert.equal(first.pop,null);
  assert.equal(first.temp,null);
  assert.equal(first.lowVis,false);
  assert.equal(first.wind,true);
  assert.equal(first.gust,50);

  // O marcador astronômico is_day sozinho não indica um modelo operacional.
  cachedJSON=async url=>{
    const u=new URL(url);
    if(u.searchParams.get('models')==='best_match') return entries;
    if(!u.searchParams.get('hourly').includes('is_day')) throw Error('indisponível');
    return S.samples.map(()=>({hourly:{time,is_day_ecmwf_ifs:[1,1,1]}}));
  };
  S.wx=await loadWeather(S.samples,t,180);
  assert.equal(S.wx.list[0].id,'best_match');
  assert.equal(computeTrip(t).pts[1].thunder,true);

  // Sem cobertura aberta, a janela e a comparação de horários usam a
  // fonte que efetivamente forneceu a chance, mesmo se não era a preferida.
  S.wx=emptyWx();
  Goog.at=(_,at)=>at>=t && at<t+2*HOUR?{pop:.8,qpf:2,type:'RAIN_SHOWERS'}:null;
  S.trip=computeTrip(t);
  assert.equal(S.trip.prim,'g');
  assert.deepEqual(riskWindow(0,t),{from:t,to:t+2*HOUR,hours:2});
  assert.equal(exploreDay(startOfDay(t)).find(s=>s.dep>=t).pMax,.8);

  // Diferença de exatamente 30 pontos percentuais, apesar do ponto flutuante.
  S.wx=emptyWx();
  S.wx.ens.list=[ENS[0]];
  S.wx.ens.data[ENS[0].id]={m:10,t0:t,n:3,rows:S.samples.map(()=>
    Array.from({length:10},(_,j)=>[0,j<4?1:0,0]))};
  Goog.at=()=>({pop:.7});
  first=computeTrip(t).pts[0];
  assert.equal(first.disagreement,true);
  assert.equal(pct(.9999),'>99%');
  assert.equal(pct(1),'100%');
  // 90 trajetórias chuvosas cobrem apenas a saída. As 10 completas são secas.
  // O resumo precisa dizer como se obteve o segundo número, sem trocar os pesos.
  S.places=[]; S.extra={}; Goog.at=()=>null;
  S.wx.ens.data[ENS[0].id]={m:100,t0:t,n:3,rows:S.samples.map((s,i)=>
    Array.from({length:100},(_,j)=>[0,j<90?(i?null:1):0,0]))};
  const different=computeTrip(t), verdict=buildVerdict(different);
  assert.equal(different.pts[0].pop,.9);
  assert.equal(different.et.pAny,0);
  assert.match(verdict.head,/90%/);
  assert.match(verdict.sub,/cenários parciais/);
  assert.ok(verdict.chips.some(c=>c.v==='0%' && c.l.includes('cenários completos')));
  assert.match(verdictSources(different).lines.join(' '),/menor.*local/);

  // Nenhum cenário aberto com chuva. A falta de QPF não torna zero um pico forte.
  set(det(0)); S.wx.list=MODELS.slice(0,2); S.wx.models[MODELS[1].id]=det(0);
  for(const d of Object.values(S.wx.models)) d.data.precipitation=[[0,0,0],[0,0,0]];
  pref='g'; Goog.at=()=>({pop:.7,qpf:null});
  const missing=computeTrip(t);
  assert.equal(missing.pts[0].amt,null);
  assert.equal(missing.pts[0].hrMore,0);
  assert.ok(!buildVerdict(missing).alerts.some(a=>a.text.includes('até 0,0 mm')));
  console.log('OK · clima 5.7, horas, alertas, localidade, unidades e reserva.');
}
