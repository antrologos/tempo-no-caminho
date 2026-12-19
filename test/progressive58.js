/* Prévia durante o recálculo. As promessas controlam a ordem das respostas,
   sem relógio real, chave, GPS ou rede. */
'use strict';
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const source=id=>fs.readFileSync(path.join(__dirname,'../src/app.'+id+'.js'),'utf8');
const core=source('1'), google=source('1e'), now=Date.UTC(2026,7,16,12);
const run=new Function('assert','Date',[
  core.slice(core.indexOf('const MIN ='),core.indexOf('const measureCtx')),
  core.slice(core.indexOf('const Budget ='),core.indexOf('const memo =')),
  core.slice(core.indexOf('const MODELS'),core.indexOf('const API =')),
  core.slice(core.indexOf('function valueAt(')),
  `const API={meteo:"https://mock/"}, AppError=Error, visText=String, Calib={active:()=>null,thr:()=>WET}, Prefs={get:()=>({prim:"g"})};
   const GMap={ok:()=>true}, noop=()=>{}, window={addEventListener:noop},document=window;
   const localStorage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)};
   const store=new Map([["tnc-gkey","simulada"]]), timers=[];
   const setTimeout=(fn,t)=>{timers.push(t);return t;},clearTimeout=noop;
   let S={}, cachedJSON, fetch;`,
  source('1b'),google.slice(0,google.indexOf('API.gtiles =')),google.slice(google.indexOf('API.groutes =')),
  'return ('+check.toString()+')()'
].join('\n'));
run(assert,class extends Date{
  constructor(...args){super(...(args.length?args:[now]));}
  static now(){return now;}
}).catch(e=>{console.error(e);process.exitCode=1;});

async function check(){
  const t=Date.now(), flush=()=>new Promise(resolve=>setImmediate(resolve));
  const samples=Array.from({length:7},(_,i)=>({lat:-23,lon:-46+i*.5,t:i*420,dist:i*5000,w:420}));
  S={samples,mode:'car',slack:0,routeId:5,route:{dur:2520}};
  let requests=[], release;
  const delayed=new Promise(resolve=>release=resolve);
  const ac=new AbortController();
  cachedJSON=async (raw,{signal})=>{
    assert.equal(signal,ac.signal);
    requests.push(raw);
    const q=new URL(raw).searchParams;
    if(!q.get('hourly').includes('temperature')) await delayed;
    const models=q.get('models').split(',');
    return q.get('latitude').split(',').map((_,location_id)=>{
      const hourly={time:[t/1000,t/1000+3600]};
      for(const k of q.get('hourly').split(',')) for(const m of models){
        hourly[models.length===1?k:k+'_'+m]=[1,k==='weather_code'?97:2];
      }
      return {location_id,hourly};
    });
  };
  let preview,finished=false;
  const job=loadWeather(samples,t,2520,{live:true,signal:ac.signal,onPartial:w=>preview=w})
    .then(w=>{finished=true;return w;});
  await flush();
  assert.equal(finished,false);
  assert.equal(preview.progressive,true);
  assert.equal(preview.list.length,4);
  assert.equal(preview.ens.total,0);
  S.wx=preview;
  const early=computeTrip(t);
  assert.equal(early.coverage.partial,true);
  assert.equal(early.pts[0].thunder,true);
  release();
  const full=await job;
  assert.equal(requests.length,6);
  assert.equal(new Set(requests).size,6);
  assert.equal(full.ens.total,3);
  assert.equal(preview.ens.total,0);
  assert.equal(full.progressive,undefined);
  assert.deepEqual(preview.models,full.models);

  // Uma consulta principal se a franquia do minuto estiver quase esgotada.
  Budget.spend(545);
  requests=[];
  const opts={live:true,signal:ac.signal,onPartial:()=>assert.fail('resposta duplicada')};
  const limited=await loadWeather(samples,t,2520,opts);
  assert.equal(limited.coreOnly,true);
  assert.equal(limited.list.length,4);
  assert.equal(requests.length,1);
  Budget.spend(20);
  await assert.rejects(loadWeather(samples,t,2520,opts),e=>e.retryAfterMs===MIN);
  assert.equal(requests.length,1);
  assert.equal(await loadWeather(samples,t,2520,{valid:()=>false}),null);
  assert.equal(requests.length,1);
  store.delete('tnc-peso-v1');
  for(const status of [503,429]){
    requests=[];
    cachedJSON=async raw=>{requests.push(raw);throw Object.assign(new Error('indisponível'),{status});};
    await assert.rejects(loadWeather(samples,t,2520,opts),e=>status===429 ? e.retryAfterMs===MIN : !e.retryAfterMs);
    assert.equal(requests.length,6,'não multiplicar requisições durante uma pane');
  }
  // Cancelar impede novas tentativas por modelo.
  requests=[];
  cachedJSON=async (raw,{signal})=>{
    requests.push(raw);
    return new Promise((_,reject)=>signal.addEventListener('abort',()=>reject(new Error('cancelada'))));
  };
  const cancelled=loadWeather(samples,t,2520,opts);
  ac.abort();
  assert.equal(await cancelled,null);
  assert.equal(requests.length,6);

  // O primeiro ponto do Google chega antes da segunda página. Uma página
  // faltante deve permanecer sem informação, inclusive na ponta da rota.
  const plan={samples,dep:t,arr:t+25*HOUR,rid:5};
  const group=[];
  let continueFetch;
  const slow=new Promise(resolve=>continueFetch=resolve);
  const iso=ms=>new Date(ms).toISOString();
  requests=[];
  fetch=async raw=>{
    requests.push(raw);
    const q=new URL(raw).searchParams;
    const i=Math.round((Number(q.get('location.longitude'))+46)*2);
    const second=q.has('pageToken');
    if(second || i>0) await slow;
    const forecastHours=Array.from({length:second?3:24},(_,n)=>{
      const at=t+(n+(second?24:0))*HOUR;
      return {interval:{startTime:iso(at),endTime:iso(at+HOUR)},
        precipitation:{probability:{percent:80-i}}};
    });
    return {ok:true,json:async()=>({forecastHours,nextPageToken:second?'':'page2'})};
  };
  const googleJob=Goog.build(plan,{from:0,onPartial:g=>group.push(g)});
  await flush();
  assert.equal(group.length,1);
  S.goog=group[0];
  assert.equal(S.goog.progressive,true);
  assert.equal(S.goog.partial,true);
  assert.equal(Goog.at(0,t).pop,.8);
  assert.equal(Goog.at(0,t+24*HOUR),null);
  assert.equal(Goog.at(6,t),null);
  continueFetch();
  const G=await googleJob;
  assert.equal(group.length,2);
  assert.equal(requests.length,14);
  assert.equal(new Set(requests).size,14);
  assert.equal(Goog.at(6,t),null);
  S.goog=G;
  assert.equal(G.partial,false);
  assert.equal(Goog.at(6,t+24*HOUR).pop,.74);
  assert.equal(Goog.usage(),14);

  const stop=new AbortController();
  let aborted=0;
  fetch=async (_,options)=>new Promise((_,reject)=>options.signal.addEventListener('abort',()=>{
    aborted++;reject(new Error('cancelado'));
  }));
  const delayedGoogle=Goog.build(plan,{from:0,signal:stop.signal,onPartial:()=>assert.fail()});
  stop.abort();
  assert.equal(await delayedGoogle,null);
  assert.equal(aborted,4);
  assert.equal(Goog.usage(),18);
  const route=signal=>Traf.routes(samples[0],samples.at(-1),'car',t,{live:true,signal});
  await assert.rejects(route(stop.signal),/cancelada/);
  assert.equal(Traf.usage(2),0);
  const reset=new AbortController();
  const reroute=route(reset.signal);
  assert.equal(timers.at(-1),7000);
  reset.abort();
  await assert.rejects(reroute,/cancelada/);
  assert.equal(aborted,5);
  assert.equal(Traf.usage(2),1);
  console.log('OK · previsão progressiva, limites, cancelamento e recálculo Google.');
}
