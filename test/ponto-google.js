'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path');
const source = key => fs.readFileSync(path.join(__dirname,'../src/ponto',key+'.js'),'utf8');
const hour = 3600000, base = Date.UTC(2026,3,29,16);
let now = base + 12 * 60000;
class Clock extends Date { static now(){return now;} }
let reply;
const calls = [];
const host = {async hours(lat,lon,hours,signal){
  calls.push({lat,lon,hours,signal});
  assert(hours > 0 && hours <= 168);
  return reply(signal);
}};
const api = Function('Date','window', ['time','weather','google'].map(source).join('\n') +
  '\nreturn PointGoogle;')(Clock,{parent:{PontoHost:host}});
const request = {lat:-22.9,lon:-43.2,start:base,end:base+hour};
const iso = t => new Date(t).toISOString();
const slot = (t,data) => ({interval:{startTime:iso(t),endTime:iso(t+hour)},...data});
async function run(){
  assert.equal(api.limit(),base+168*hour);
  await assert.rejects(api.load({...request,lat:NaN}),/Coordenadas/);
  await assert.rejects(api.load({...request,start:base+1}),/Período/);
  const later = api.limit();
  const [past] = await api.load({...request,start:base-hour,end:base});
  const [far] = await api.load({...request,start:later,end:later+hour});
  assert(past.issue && far.issue && !far.origin && !past.origin);
  assert.equal(calls.length,0);

  const obs = {
    precipitation:{qpf:{quantity:2,unit:'MILLIMETERS'},snowQpf:{quantity:7,unit:'MILLIMETERS'},
      probability:{percent:45,type:'RAIN'}},
    weatherCondition:{type:'HEAVY_THUNDERSTORM'},thunderstormProbability:60,
    wind:{direction:{degrees:0},speed:{value:5,unit:'METERS_PER_SECOND'},gust:{value:42,unit:'KILOMETERS_PER_HOUR'}},
    temperature:{degrees:68,unit:'FAHRENHEIT'},dewPoint:{degrees:15},feelsLikeTemperature:{degrees:19,unit:'CELSIUS'},
    visibility:{distance:900,unit:'METERS'},cloudCover:100,relativeHumidity:92,uvIndex:0,
    airPressure:{meanSeaLevelMillibars:1005}
  };
  const dry = {precipitation:{qpf:{quantity:0},probability:{percent:0}},weatherCondition:{type:'CLEAR'}};
  reply = () => [
    slot(base+3*hour, dry), slot(base,obs), slot(base-hour,obs), slot(later,obs),
    {interval:{startTime:'2026-04-29T17:00:00',endTime:'2026-04-29T18:00:00'},...obs},
    {interval:{startTime:iso(base+hour),endTime:iso(base+3*hour)},...obs},
    slot(base+2*hour,{temperature:{degrees:30,unit:'KELVIN'},relativeHumidity:-1, cloudCover:101,
      precipitation:{qpf:{quantity:-1},probability:{percent:120}}}),
    slot(later-hour,{precipitation:{qpf:{quantity:1,unit:'INCHES'},probability:{percent:null}},
      visibility:{distance:2,unit:'MILES'},weatherCondition:{type:'FOG'}})
  ];
  const rows = await api.load({...request,start:base-hour,end:later+hour});
  assert.equal(rows.length,170);
  assert.equal(calls[0].hours,168);
  const current = rows[1];
  const expected = {t:base,googleAt:now,googleFrom:base,googleTo:base+hour,origin:'Google',code:97,
    type:'HEAVY_THUNDERSTORM',precipType:'RAIN',th:60,rain:2,chance:45,snow:.7,dir:0,wind:18,gust:42,temp:20,dew:15,feel:19,
    vis:.9,cloud:100,humid:92,uv:0,pressure:1005,elevation:null,prob:null};
  for(const [k,v] of Object.entries(expected)) assert.equal(current[k],v,k);
  assert.deepEqual(current.ranges,{rain:null,temp:null,wind:null});
  for(const i of [0,2,3,169]) assert(rows[i].issue && !rows[i].origin && rows[i].rain===null);
  assert.equal(rows[4].chance,0); assert.equal(rows[4].rain,0); assert.equal(rows[4].code,0);
  assert.equal(rows[168].rain,25.4); assert.equal(rows[168].chance,null);
  assert.equal(rows[168].vis,3.218688); assert.equal(rows[168].instantCode,45);

  current.rain = 999;
  now += 60000;
  const [again] = await api.load(request);
  assert.equal(again.rain,2);
  assert.equal(again.googleAt,now-60000);
  assert.equal(calls.length,1);
  await api.load({...request,lat:0});
  assert.equal(calls.length,2);
  await api.load({...request,force:true});
  assert.equal(calls.length,3);
  now += 55 * 60000;
  await api.load({...request,start:base+hour,end:base+2*hour});
  assert.equal(calls.length,4);
  api.clear();
  now = base + 52 * 60000;
  for(const minute of [30,45]){
    const from = base + minute * 60000;
    reply = () => [slot(from-hour,obs),slot(from,dry),slot(from+2*hour,obs)];
    const [a,gap,c] = await api.load({...request,end:base+3*hour,force:true});
    assert.equal(a.googleFrom,from); assert.equal(a.googleTo,from+hour); assert.equal(a.rain,0);
    assert(gap.issue && !gap.origin);
    assert.equal(c.googleFrom,from+2*hour); assert.equal(c.rain,2);
  }
  api.clear();
  const count = calls.length;
  const abort = new AbortController();
  const first = api.load({...request,signal:abort.signal});
  const second = api.load(request);
  abort.abort();
  await assert.rejects(first,{name:'AbortError'});
  assert.equal((await second)[0].origin,'Google');
  assert.equal(calls.length,count+1);
  const stale = api.load({...request,force:true});
  await Promise.resolve();
  api.clear();
  assert(calls.at(-1).signal.aborted);
  await assert.rejects(stale,{name:'AbortError'});
  await assert.rejects(api.load({...request,signal:abort.signal}),{name:'AbortError'});
  reply = () => {throw new Error('HTTP 429 com informação privada');};
  await Promise.all([api.load(request),api.load(request)].map(p =>
    assert.rejects(p,e => e.status===429 && !e.message.includes('privada'))));
  reply = () => [];
  const [missing] = await api.load(request);
  assert(missing.issue && !missing.origin && missing.chance===null);
  console.log('OK · Ponto e Google Weather · unidades, intervalos, lacunas, cache, cancelamento e cotas');
}
run().catch(e => {console.error(e); process.exitCode=1;}).finally(api.clear);
