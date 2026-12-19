/* Dados simulados em uma rota no Québec. Exercita o parser do Google, a mesma
   consulta complementar do app, o resumo e os avisos usados pelo Live. */
'use strict';
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const read = n => fs.readFileSync(path.join(__dirname,'../src/app.' + n + '.js'),'utf8');
const part = (n,a,b) => {
  const s = read(n), i = s.indexOf(a), j = s.indexOf(b,i);
  assert.ok(i >= 0 && j > i, a);
  return s.slice(i,j);
};
const test = new Function('assert', [
  part('1','const MIN','const measureCtx'), part('1','const MODELS','const API ='),
  read('1').slice(read('1').indexOf('function valueAt(')),
  'const API = {}, Prefs = {get:()=>({prim:"g"})}, navigator = {onLine:true}, GMap = {ok:()=>true, failed:()=>false};',
  'const noop=()=>{}, document={addEventListener:noop}, window=document, setTimeout=noop, signal=noop, Short={alerts:()=>[]};',
  'const localStorage={getItem:k=>k==="tnc-gkey"?"mock":null, setItem:noop};',
  'let S, fetch, Calib, Traf;',
  read('1b'), part('1e','API.google =','/* Limitar também'), read('2'),
  part('3','function warnings(pts,','function offPlan('),
  'return (' + check.toString() + ')()'
].join('\n'));
test(assert).catch(e=>{ console.error(e); process.exitCode=1; });

async function check(){
  const dep=Date.UTC(2026,0,20,15);
  const realNow=Date.now;
  Date.now=()=>dep;
  try{
    const samples=[0,1,2].map(i=>({i,lat:46.1,lon:-72+i*.1,dist:i*8000,t:i*600,w:600,pista:'simples'}));
    S={samples,mode:'car',routeId:1,route:{dur:1200},slack:0,places:[],extra:{},wx:emptyWx()};
    Calib={active:()=>null,current:()=>null,thr:()=>WET};
    Traf={at:()=>null,has:()=>false};
    for(const vars of [VARS,FOG_VARS]) for(const v of ['wind_speed_10m','wind_gusts_10m','snowfall','weather_code']) assert.ok(vars.includes(v));
    const open=(code, opts={})=>{
      const fields={weather_code:code,wind_speed_10m:20,wind_gusts_10m:25,visibility:12000,
        precipitation:0.6,temperature_2m:-3,snowfall:0,...opts};
      const data=Object.fromEntries(Object.entries(fields).map(([k,v])=>[k,samples.map(()=>Array.isArray(v)?v:[v,v,v])]));
      return {list:[MODELS[0]],models:{[MODELS[0].id]:{t0:dep,n:3,data}}};
    };
    const simulate=(wx,t=dep)=>{
      S.wx=Object.assign(emptyWx(),wx);
      S.trip=computeTrip(t);
      return S.trip.pts[0];
    };
    const risk=(p,kind)=>p.risks.find(r=>r.kind===kind);
    const checkSignal=(p,kind,source)=>{
      const r=risk(p,kind);
      assert.equal(r?.source,source,kind);
      assert.equal(r.level,3);
      const verdict=buildVerdict(S.trip);
      assert.ok(verdict.alerts.some(a=>a.text.includes(r.label)&&a.ic));
      const live=warnings(S.trip.pts,0,dep);
      assert.equal(live.filter(a=>a.includes(r.label)).length,1);
      if(p.solid){
        assert.doesNotMatch(live.join(' '),/Chuva possível em pista/);
        assert.doesNotMatch(verdict.head+verdict.sub+rainSummary(p),/chuva|chover/i);
        assert.match(verdict.head,/precipitação/);
        assert.equal(p.regime,null);
      }
    };
    for(const [kind,codes] of [['ice',[48]],['freezing',[56,57,66,67]],['snow',[71,73,75,77,85,86]],['hail',[96,99]]]){
      for(const code of codes){
        const p=simulate(open(code));
        checkSignal(p,kind,'Open-Meteo');
        assert.equal(p.thunder,kind==='hail');
        assert.equal(p.fog,kind==='ice');
      }
    }
    checkSignal(simulate(open(null,{snowfall:.5})),'snow','Open-Meteo');
    assert.equal(simulate(open(61)).solid,false);
    assert.equal(simulate(open(45)).solid,false);
    assert.equal(simulate(open([0,67,0]),dep+HOUR).solid,false);
    assert.ok(simulate(open([0,67,0]),dep+HOUR-1).freezing);
    assert.equal(simulate(open([0,48,0]),dep+MIN).solid,false);
    for(const [mode,md] of Object.entries(MODES)){
      S.mode=mode;
      const wind=v=>simulate(open(0,{wind_gusts_10m:null,wind_speed_10m:v}));
      assert.equal(wind(md.gust-1).wind,false);
      const p=wind(md.gust);
      checkSignal(p,'sustained','Open-Meteo');
      assert.ok(p.partial && p.wind && !p.gustAlert);
      assert.equal(p.windPeak,md.gust);
      assert.doesNotMatch(warnings(S.trip.pts,0,dep).join(' '),/Rajadas/);
    }
    S.mode='car';
    const load=async(type,extra={})=>{
      const hour={interval:{startTime:new Date(dep).toISOString(),endTime:new Date(dep+HOUR).toISOString()},
        weatherCondition:{type:'RAIN'}, precipitation:{probability:{type,percent:80},qpf:{quantity:.5,unit:'MILLIMETERS'}},
        wind:{speed:{value:20,unit:'METERS_PER_SECOND'}},temperature:{degrees:27,unit:'FAHRENHEIT'},...extra};
      fetch=async()=>({ok:true,json:async()=>({forecastHours:[hour]})});
      S.goog=await Goog.build({samples,dep,arr:dep+20*MIN,rid:S.routeId});
      return simulate({});
    };
    for(const [type,kind] of [['SNOW','snow'],['RAIN_AND_SNOW','snow'],['FREEZING_RAIN','freezing'],['SLEET','sleet'],['PRECIPITATION_TYPE_HAIL','hail']]){
      const p=await load(type);
      checkSignal(p,kind,'Google');
      checkSignal(p,'sustained','Google');
      assert.equal(p.speed,72);
      assert.equal(p.gust,null);
      assert.equal(p.gqpf,.5);
    }
    checkSignal(await load(null,{weatherCondition:{type:'HEAVY_SNOW'}}),'snow','Google');
    checkSignal(await load(null,{weatherCondition:{type:'HAIL'}}),'hail','Google');
    const snow=await load(null,{precipitation:{snowQpf:{quantity:1,unit:'INCHES'},qpf:{quantity:2,unit:'MILLIMETERS'}}});
    assert.equal(snow.snow.evidence,25.4);
    assert.equal(snow.gqpf,2);
    const ice=await load('RAIN',{iceThickness:{thickness:1,unit:'INCHES'}});
    checkSignal(ice,'ice','Google');
    assert.equal(ice.ice.evidence,25.4);
    assert.equal((await load('RAIN',{iceThickness:{thickness:1,unit:'BAD'}})).solid,false);
    assert.equal((await load(null,{precipitation:{probability:{type:'SNOW',percent:0}}})).solid,false);
    await load('RAIN',{wind:{gust:{value:65}}});
    const mixed=simulate({fog:open(99,{wind_speed_10m:80})});
    checkSignal(mixed,'hail','Open-Meteo');
    checkSignal(mixed,'sustained','Open-Meteo');
    checkSignal(mixed,'wind','Google');
    assert.ok(mixed.thunder);
    assert.equal(mixed.pop,.8);
    assert.equal(mixed.windPeak,80);
    console.log('Inverno e vento conferidos com dados simulados do Google e do Open-Meteo.');
  } finally { Date.now=realNow; }
}
