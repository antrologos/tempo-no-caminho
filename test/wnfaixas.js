/* Sem rede. Faixas de precipitação, grade, cota, cancelamento e perda de lote. */
'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const src=file=>fs.readFileSync(__dirname+'/../src/'+file+'.js','utf8');
const core=src('app.1'), H=3600000, now=Date.parse('2026-12-31T23:55:00Z');
const load=new Function('Date','Budget','getJSON','AppError',
  core.slice(core.indexOf('const MIN ='),core.indexOf('const measureCtx'))+src('weathernext')+';return WeatherNext;');
class Clock extends Date { static now(){return now;} }
const charts=src('app.2');
const scale=new Function(charts.slice(charts.indexOf('function rainScale('),charts.indexOf('function renderRuler('))+';return rainScale;')();
assert.deepEqual(scale([null,0],[undefined]),{step:2,ticks:3,ymax:6});
assert(scale([0,.1,null],[.2]).ymax<1,'A garoa não deve desaparecer numa escala de seis milímetros');
for(const peak of [.01,.1,.2,.4,.5,.7,.8,1.3,2,3,4,5,6,7,12,25,50,101]){
  const {step,ticks,ymax}=scale([null],[.1],[peak]);
  assert(ymax>=peak && ticks>=3 && ticks<=6 && ymax===step*ticks);
}
const names=[10,25,50,75,90].map(n=>'precipitation_p'+n);
function series(qs,mean=2.8){
  const time=[0,3600,7200], hourly={time,precipitation:[0,mean,9]}, hourly_units={time:'unixtime',precipitation:'mm'};
  names.forEach((k,i)=>{hourly[k]=[0,qs[i],9];hourly_units[k]='mm';});
  return {hourly,hourly_units};
}
const W=load(Clock), at=qs=>W.read(series(qs),0);
assert.deepEqual(at([0,0,1.8,3.4,5.1]).ranges,[[50,75],[25,50],[0,10]]);
assert.deepEqual(at([0,0,0,0,0]).ranges[0],[0,10]);
assert.deepEqual(at([7,7,7,7,7]).ranges[2],[90,100]);
assert.deepEqual(at([0,.2,.2,2,6]).ranges,[[25,90],[10,50],[0,25]]);
assert.equal(at([.2,.2,.2,.2,.2]).ranges[0],null);
assert.deepEqual(at([null,.1,null,3,null]).ranges[0],[25,75]);
assert.deepEqual(at([]).ranges,[null,null,null]);
assert.deepEqual(at([0,4,1,3,5]).ranges,[null,null,null]);
assert.deepEqual(at([0,4,1,3,5]).mm,[2.8,null,null,null]);
assert.equal(at([0,0,1,2,3]).pop,undefined);
const bad=series([0,0,1,2,3]);
bad.hourly_units.precipitation_p50='inch';
assert.deepEqual(W.read(bad,H-1).ranges[0],[25,75]);
assert.deepEqual(W.read(bad,H).ranges[0],[90,100]);
assert.equal(W.read(bad,2*H),null);
const point=i=>({i,lat:-23+i*.1+.012,lon:-46.011,t:now+i*H,km:i*7});
const pts=Array.from({length:23},(_,i)=>point(i)).reverse();
function setup(response,wait=()=>0){
  const urls=[], costs=[], progress=[], partial=[];
  const api=load(Clock,{wait,spend:w=>costs.push(w)},async(url,opts)=>{
    const params=new URL(url).searchParams;
    urls.push(params);
    assert.equal(opts.cache,'no-store');
    const lons=params.get('longitude').split(',');
    const docs=params.get('latitude').split(',').map((lat,i)=>{
      const time=Array.from({length:72},(_,k)=>(Date.parse(params.get('start_date'))+k*H)/1000);
      const values=v=>time.map(()=>v);
      return {latitude:+lat,longitude:+lons[i],location_id:i,utc_offset_seconds:0,
        hourly:{time,temperature_2m:values(+lat),precipitation:time.map((_,k)=>k),
          relative_humidity_2m:values(89),wind_direction_10m:values(188),snowfall:values(0)},
        hourly_units:{time:'unixtime',temperature_2m:'°C',precipitation:'mm',relative_humidity_2m:'%',wind_direction_10m:'°',snowfall:'cm'}};
    });
    return response ? response(docs,urls.length,opts) : docs.length===1 ? docs[0] : docs;
  },Error);
  return {urls,costs,progress,partial,run:(points=pts,controller=new AbortController())=>
    api.route(points,controller.signal,(...row)=>progress.push(row),rows=>partial.push(rows))};
}
(async()=>{
  // Célula repetida em outra hora. O serviço recebe as datas do conjunto
  // inteiro e as células em ordem geográfica, sem horário ou ordem das visitas.
  const test=setup(), locations=[...pts,{...point(0),lat:-22.999,t:now+H}];
  const rows=await test.run(locations);
  assert.equal(rows.length,locations.length);
  assert.deepEqual(test.costs,[19,19,6]);
  assert.deepEqual(test.progress,[[0,24,0],[11,24,0],[21,24,0],[24,24,0]]);
  for(const q of test.urls){
    assert.equal(q.get('cell_selection'),'nearest');
    assert.equal(q.get('start_date'),'2026-12-31');
    assert.equal(q.get('end_date'),'2027-01-02');
    assert.equal(q.get('timezone'),'GMT');
    assert.equal(q.get('models'),'google_weathernext3_ensemble_mean');
    assert.equal(q.get('hourly').split(',').length,19);
    assert(!/key|time=|apikey|address|46\.011/.test(q.toString()));
    assert.ok(q.get('longitude').split(',').every(x=>x==='-46.00'));
  }
  assert.deepEqual(test.urls.flatMap(q=>q.get('latitude').split(',').map(Number)),pts.map(p=>-23+p.i/10).reverse());
  for(const [i,row] of rows.entries()){
    assert.equal(row.point,locations[i]);
    assert.equal(row.time,locations[i].t);
    assert.equal(row.data,row.hours[3].data);
    assert.equal(row.data.series[1][0],-23+row.point.i/10);
    assert.equal(row.hours.length,7);
    assert.equal(row.data.humidity,89);assert.equal(row.data.direction,188);assert.equal(row.data.snow,0);
    row.hours.forEach((h,k)=>{
      assert.equal(h.time,row.time+(k-3)*H);assert.equal(h.passage,k===3);
      assert.equal(h.data.mm[0],Math.floor((h.time-Date.parse('2026-12-31'))/H)+1);
    });
  }
  const partial=setup((docs,batch)=>{
    if(batch===2) throw Error('rede');
    if(batch===1){docs[0].latitude+=.05; docs[1].location_id=0;docs[2].utc_offset_seconds=3600;}
    return docs;
  });
  const mix=await partial.run();
  assert.equal(mix.filter(r=>!r.data).length,13);
  assert(mix.filter(r=>!r.data).every(r=>r.hours.every(h=>h.data===null)));
  assert(mix[0].data);
  const outage=setup((docs,batch)=>{
    if(batch===2) throw Object.assign(Error('cota'),{status:429});
    return docs;
  });
  assert.equal((await outage.run()).filter(r=>r.data).length,10);
  assert.equal(outage.urls.length,2);
  const quota=setup(null,()=>70000);
  await assert.rejects(quota.run(),{status:429});assert.equal(quota.urls.length,0);
  let count=0;
  const minute=setup(null,(n,checkMinute)=>checkMinute && count++===0 ? 1 : 0);
  await minute.run([point(0)]);
  assert.deepEqual(minute.progress[1],[0,1,1]);
  let checks=0;
  const staggered=setup(null,(cost,minute)=>minute && ++checks===3?1:0);
  assert.equal((await staggered.run()).filter(r=>r.data).length,pts.length);
  assert.equal(staggered.partial.length,1);
  assert.equal(staggered.partial[0].filter(r=>r.data).length,10);
  const ctrl=new AbortController(), delay=setup(null,(n,live)=>live ? 50000 : 0);
  const pending=delay.run(pts,ctrl);ctrl.abort();
  await assert.rejects(pending,{name:'AbortError'});assert.equal(delay.urls.length,0);
  const active=new AbortController(), cancel=setup(docs=>{active.abort();return docs;});
  await assert.rejects(cancel.run(pts,active),{name:'AbortError'});assert.equal(cancel.urls.length,1);
  await assert.rejects(setup().run([{...point(0),lat:null}]),/coordenadas/);
  await assert.rejects(setup().run([{...point(0),t:now+16*24*H}]),/período/);
  console.log('OK · WeatherNext 3, faixas, virada UTC, grade, ordem, 7 horas, dados ausentes, cotas e cancelamento.');
})().catch(e=>{console.error(e);process.exitCode=1;});
