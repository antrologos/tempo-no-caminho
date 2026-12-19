const fs = require('node:fs');
const assert = require('node:assert/strict');
const src = f => fs.readFileSync(__dirname + '/../src/' + f, 'utf8');
const HOUR = 3600000;
const storage = new Map([
  ['tnc-gkey','key-test'], ['tempo-no-caminho:viagens','favorito'], ['tnc-ajuste-v1','{"on":true}'],
  ['tnc-conf-v1', JSON.stringify({recs:[{id:'trip',made:0,v:[1,0,1],rows:[
    [-23,-45,601,0.97,null,null,null,0,0.97,null],
    [-23,-45,602,0.98,0.8,null,0.65,0,0.98,0.65],
    [-23,-45,603,0.9,0.7,0.8]
  ]}]})]
]);
const localStorage = {getItem: k => storage.get(k),setItem: (k,v) => storage.set(k,v),removeItem: k => storage.delete(k)};
const {Conf,Calib} = new Function('localStorage','nf','pct',src('app.1d.js')+';return {Conf,Calib}')(localStorage,(n,d)=>n.toFixed(d),String);
assert(!storage.has('tnc-conf-v1')); assert(!storage.has('tnc-ajuste-v1')); assert(!Calib.active());
assert.equal(storage.get('tnc-gkey'),'key-test'); assert.equal(storage.get('tempo-no-caminho:viagens'),'favorito');
const clean = storage.get('tnc-conf-v2');
assert(!clean.includes('0.98') && !clean.includes('0.97'));
assert.deepEqual(JSON.parse(clean).recs[0].legacy,[0,1]); assert.equal(Conf.stats().n,0);
Conf.migrate(); assert.equal(storage.get('tnc-conf-v2'),clean);
const st = {recs:[{rows:Array.from({length:7},(_,k)=>[0,0,k,.9,k<3?.7:null]), v:[1,1,1,0,0,0,null]}]};
const scores = Conf.stats(st);
assert.equal(scores.n,6); assert.equal(scores.sim.n,3);
assert(Math.abs(scores.bsNew - .41)<1e-8); assert.match(Conf.report(scores),/todos os trechos informados · 0.410/);
const WN = new Function('$','HOUR',src('weathernext.js')+';return WeatherNext;')(()=>({addEventListener(){}}),HOUR);
const j = {hourly:{time:[0,3600,7200],precipitation:[5,7,0],precipitation_p90:[6,8,1]},hourly_units:{time:'unixtime',precipitation:'mm',precipitation_p90:'mm'}};
assert.deepEqual(WN.read(j,0).mm,[7,null,null,8]); assert.equal(WN.read(j,HOUR).mm[0],0);
assert.equal(WN.read(j,HOUR-1).mm[0],7); assert.equal(WN.read(j,2*HOUR),null);
assert.equal(WN.read(j,0).pop,undefined);
const weather={
  hourly:{...j.hourly, precipitation_p10:[0,1,0],precipitation_p50:[0,9,0],
    temperature_2m:[-1,0,1],temperature_2m_p10:[-3,-1,0],temperature_2m_p90:[0,2,5],
    wind_speed_10m:[10,20,30]},
  hourly_units:{...j.hourly_units, precipitation_p10:'mm',precipitation_p50:'mm',
    temperature_2m:'°C',temperature_2m_p10:'°C',temperature_2m_p90:'°C',wind_speed_10m:'km/h'}
};
assert.deepEqual(WN.read(weather,HOUR/2-1).series[1],[-1,-3,null,0]);
assert.deepEqual(WN.read(weather,HOUR/2).series[1],[0,-1,null,2]);
assert.equal(WN.read(weather,HOUR/2).series[2][0],20);
assert.deepEqual(WN.read(weather,HOUR-1).mm,[7,null,null,null]);
assert.equal(WN.read(weather,HOUR-1).at,HOUR);
assert.equal(WN.read(weather,HOUR).mm[0],0);
assert.equal(WN.read(weather,HOUR*2).mm[0],null);
weather.hourly_units.wind_speed_10m='mph';
assert.equal(WN.read(weather,HOUR/2).series[2][0],null);
(async()=>{
  const callbacks = {}, map = new Map(), stores = new Set(['outro-site','tnc-v15-dados','tnc-terreno']);
  const self = {location:{origin:'https://localhost'},registration:{scope:'https://localhost/tempo/'},clients:{claim(){}},addEventListener:(n,f)=>callbacks[n]=f};
  let now = Date.now(), fail = false;
  const mocks = {keys:async()=>[...stores],delete:async k=>stores.delete(k),match:async q=>map.get(q.url)?.clone(),open:async()=>({put:(q,r)=>map.set(q.url,r),keys:()=>[]})};
  const fetch = async () => { if(fail) throw Error('rede'); return Response.json({v:45}); };
  new Function('self','caches','fetch','Date',src('sw.js'))(self,mocks,fetch,{now:()=>now});
  let pending; callbacks.activate({waitUntil:p=>pending=p}); await pending;
  assert(stores.has('outro-site') && !stores.has('tnc-v15-dados'));
  const get = (url='https://api.open-meteo.com/v1/forecast') => {
    let res; callbacks.fetch({request:new Request(url),respondWith:p=>{res=p;}}); return res;
  };
  assert.equal(get('https://weather.googleapis.com/v1/forecast'),undefined);
  assert.equal(get('https://ensemble-api.open-meteo.com/v1/ensemble?models=google_weathernext3_ensemble_mean'),undefined);
  assert.equal((await get()).headers.get('X-Tnc-Cached'),null);
  const original = now; fail = true; now += 4*HOUR;
  const cached = await get();
  assert.equal(cached.headers.get('X-Tnc-Cached'),'1'); assert.equal(+cached.headers.get('X-Tnc-Fetched-At'),original);
  assert.deepEqual(await cached.json(),{v:45});
  now += 2*HOUR; await assert.rejects(get(),/rede/);
  console.log('OK · migração 4.7, Brier, WeatherNext 3, cache, validade e separação por origem.');
})().catch(e=>{console.error(e);process.exitCode=1;});
