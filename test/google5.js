/* Rede, relógio, armazenamento e painel simulados. Nunca consulta o Google. */
'use strict';
const assert = require('node:assert/strict'), vm = require('node:vm');
const fs = require('node:fs'), path = require('node:path');
const src = f => fs.readFileSync(path.join(__dirname, '../src', f + '.js'), 'utf8');
const MIN = 60000, HOUR = 60 * MIN, t0 = Date.UTC(2026,10,2,10);
let stalled=false, alternate=false, sent, cancelled=false, gps=true, malformed=false, pageFailure=false;
let regionOnly=false, newTiming=false, contradictory=false;
const events = {};
let now = t0, nextPage = true, serviceError = 0, on = true, pending = null;
const iso = ms => new Date(ms).toISOString(), interval = (a,b) => ({startTime: iso(a), endTime: iso(b)});
const noop = () => {}, elements = {}, storage = new Map([['tnc-gkey','test']]), calls = [];
const $ = k => elements[k] ||= {checked:false, addEventListener:noop};
const samples = Array.from({length:19}, (_,i)=>({lat:-22-i/100,lon:-44,dist:10000*i,t:600*i}));
const S = {routeId:1, route:{}, samples, routeMode:'car', trip:{dep:t0, arr:t0+3*HOUR,
  pts:samples.map(s=>({t:t0+s.t*1000}))}};
const source = {name:'Instituto Nacional de Meteorologia', authorityUri:'https://portal.inmet.gov.br/'};
const warning = {alertId:'abc', alertTitle:{text:'Temporal'}, areaName:'Estrada', dataSource:source,
  severity:'SEVERE', startTime:iso(t0), expirationTime:iso(t0+4*HOUR), instruction:['Procure abrigo.']};
const hour = i => ({interval:interval(t0+i*HOUR,t0+(i+1)*HOUR),
  precipitation:{probability:{percent:100}, qpf:{quantity:5,unit:'MILLIMETERS'}}, visibility:{distance:0.5,unit:'KILOMETERS'},
  wind:{gust:{value:95}}, temperature:{degrees:20}, thunderstormProbability:90, isDaytime:false});
async function fetch(url, options){
  const u = new URL(url), q = u.searchParams, token = q.get('pageToken');
  calls.push(u.pathname);
  if(u.hostname === 'weather.googleapis.com') assert.equal(options.cache, 'no-store');
  if(stalled){
    assert.ok(options.signal);
    assert.equal(options.redirect,'error');
    return new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(Error('abort'))));
  }
  if(pending) await pending;
  const ok = body => ({ok:true,json:async()=>body});
  if(u.pathname.endsWith('createSession')) return ok({session:'mock', expiry:now/1000+86400});
  if(u.hostname==='routes.googleapis.com'){
    sent = JSON.parse(options.body);
    return ok({routes:[{distanceMeters:newTiming?135000:180000,duration:newTiming?'11400s':'7600s',polyline:{encodedPolyline:'mock'}}]});
  }
  if(serviceError) return {ok:false, status:serviceError};
  if(u.pathname.endsWith('hours:lookup')){
    const hours = Array.from({length:6}, (_,i) => hour(i));
    if(+q.get('location.latitude') === -22.06){
      hours[1].precipitation.probability.percent=null;
      hours[2].precipitation.probability.percent=101;
      hours[2].wind={speed:{value:52}};
      hours[2].visibility={distance:2,unit:'MILES'};
    }
    return ok({forecastHours:hours});
  }
  if(u.pathname.endsWith('minutes:lookup')){
    if(nextPage && !token) return ok({segments:[], nextPageToken:'a&b'});
    assert.equal(token,'a&b');
    return ok({segments:[{timeFrame:interval(now,now+2*HOUR),intensity:'HEAVY',type:contradictory?'NONE':'RAIN',probability:80,
      qpf:{quantity:3,unit:'MILLIMETERS'}}]});
  }
  assert.match(u.pathname,/publicAlerts/);
  if(regionOnly) return ok({regionCode:'BR'});
  if(pageFailure && token) return {ok:false,status:503};
  if(pageFailure) return ok({weatherAlerts:[warning],nextPageToken:'next'});
  return ok({weatherAlerts:[warning, ...(cancelled ? [{...warning,status:'ACTUAL',messageType:'CANCEL'}] : []),
    ...(malformed ? [{dataSource:source}] : []), {...warning,alertId:'other',severity:'EXTREME',alertTitle:{text:'<Granizo>'}},
    {...warning,alertId:'old',expirationTime:iso(now)}, {...warning,alertId:'past',urgency:'PAST'},
    {...warning,alertId:'cancel',status:'CANCELLED'}, {...warning,alertId:'outside',polygon:
      {type:'Polygon',coordinates:[[[1,1],[1,2],[2,2],[2,1],[1,1]]]}}]});
}
const ctx = {API:{}, S, MIN, HOUR, DAY:24*HOUR, $, URLSearchParams, AbortController, fetch,
  Date:class extends Date{static now(){return now;}}, setTimeout:noop,clearTimeout:noop, recompute:noop, needModels:noop,
  Prefs:{get:()=>({})}, document:{addEventListener:(name,fn)=>{events[name]=fn;}}, window:{addEventListener:noop},
  localStorage:{getItem:k=>storage.get(k)??null,setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)},
  clamp:(x,a,b)=>Math.max(a, Math.min(b,x)),startOfDay:t=>t0-10*HOUR,primGoogle:()=>true,
  decodePolyline:()=>newTiming ? [[-44,-22.045],[-44,-22.18]] : [[-44,-22],[alternate?-44.04:-44,-22.09],[-44,-22.18]],
  Live:{on:()=>on,hasFix:()=>gps,etaPaused:()=>false,render:()=>ctx.Short.render()}, nf:String, dayLabel:iso,hhmm:t=>iso(t).slice(11,16),
  esc:s=>String(s).replaceAll('<','&lt;').replaceAll('>','&gt;')};
const part = (name,a,b) => src(name).slice(src(name).indexOf(a),src(name).indexOf(b,src(name).indexOf(a)));
vm.runInNewContext(part('app.1','function hav(', 'const measureCtx') +
  part('app.1c','function pointAtDist(', 'function roadProbes(') + src('app.1e')+'\n'+src('short')+'\nObject.assign(this,{Short,Goog,GMap,Traf})',ctx);
(async()=>{
  const {Goog,Short,GMap,Traf} = ctx;
  assert.equal(Goog.allowed(),false);
  assert.equal(await Goog.load(),null);
  await GMap.style(false);
  assert.equal(Goog.allowed(),true);
  const front = await Goog.load({from:6});
  assert.equal(front.idx.length,13);
  assert.equal(Goog.at(5,t0+HOUR),null);
  const a = Goog.at(6,t0+HOUR);
  assert.equal(a.pop,null);
  assert.deepEqual([a.th,a.vis,a.gust,a.qpf,a.day],[90,500,95,5,false]);
  assert.equal(a.start,t0+HOUR);
  assert.equal(a.end,t0+2*HOUR);
  const b = Goog.at(6,t0+2*HOUR);
  assert.equal(b.pop,null);
  assert.equal(b.gust,null);
  assert.equal(b.speed,52);
  assert.equal(b.vis,3218.688);
  assert.equal(Goog.covers(front,samples,t0,1),false);
  front.pop[0][1]=1;
  front.day[0][1]=null; // A posição do Sol vem da geometria da viagem.
  assert.equal(Goog.covers(front,samples,t0,1),true);
  assert.equal(await Goog.load({from:6,force:true,valid:()=>false}),null);
  assert.equal(S.goog,front);
  const before = calls.length;
  await Short.refresh(0);
  assert.equal(calls.length,before);
  $('#short-rain').checked=$('#short-official').checked=true;
  await Promise.all([Short.refresh(0),Short.refresh(0)]);
  assert.equal(Goog.usage('rain'),8);
  assert.equal(Goog.usage('official'),4);
  assert.equal(Goog.usage(),17);
  assert.equal(Short.alerts().length,6);
  const {events:minutes}=Short.report();
  assert.equal(minutes.length,4,'os avisos oficiais ficam separados dos riscos por minuto');
  assert.deepEqual({...minutes[1]}, {kind:'rain',level:3,i:1,end:1,at:t0+10*MIN,from:t0,to:t0+2*HOUR});
  assert.match(Short.alerts()[0],/Granizo/);
  assert.match(Short.alerts()[2],/Chuva forte/);
  assert.match(Short.formatAlert(Short.alerts()[0]),/&lt;Granizo&gt;.*<a.*inmet.*Instituto Nacional de Meteorologia/);
  assert.match(Short.formatAlert(Short.alerts()[2]),/Google Maps/);
  assert.equal(Short.formatAlert('<b>'), '&lt;b&gt;');
  const view = $('#short-live');
  assert.match(view.innerHTML,/&lt;Granizo&gt;/);
  assert.match(view.innerHTML,/https:\/\/portal.inmet.gov.br/);
  assert.match(view.innerHTML,/Procure abrigo/);
  gps=false; Short.render(); assert.match(view.innerHTML,/em pausa/);
  assert.doesNotMatch(view.innerHTML,/Chuva forte/);
  gps=true; Short.render();
  assert.doesNotMatch(JSON.stringify([...storage]),/Temporal|Granizo|precipitation|forecastHours/);
  await Short.refresh(0);
  assert.equal(calls.length,before+12);
  serviceError=429; now+=11*MIN;
  await Short.refresh(0);
  assert.match(view.innerHTML,/cobertura parcial/);
  assert.match(view.innerHTML,/Procure abrigo/);
  assert.doesNotMatch(view.innerHTML,/Chuva forte/);
  S.alts=[{bundle:{goog:front},stat:1}]; S.alt=0;
  now=t0+HOUR;
  assert.equal(Goog.at(6,now),null);
  Goog.expire(); Short.render();
  assert.equal(S.goog,null); assert.equal(S.alts[0].bundle,null);
  assert.doesNotMatch(view.innerHTML,/Procure abrigo/);
  assert.doesNotMatch(view.innerHTML,/Nenhum aviso/);
  serviceError=0;
  const m = new Date().toISOString().slice(0,7);
  storage.set('tnc-gminute',JSON.stringify({n:4500,m}));
  storage.set('tnc-guso',JSON.stringify({n:8995,m}));
  const atLimit = calls.length;
  await Short.refresh(0);
  assert.equal(calls.length,atLimit);
  assert.match(view.innerHTML,/limite mensal/);
  assert.doesNotMatch(view.innerHTML,/Nenhum aviso/);
  storage.delete('tnc-gminute'); storage.delete('tnc-guso');
  now+=11*MIN; cancelled=malformed=true;
  await Short.refresh(0);
  assert.doesNotMatch(view.innerHTML,/Temporal/);
  assert.match(view.innerHTML,/Granizo/);
  assert.match(view.innerHTML,/resposta incompleta/);
  now+=11*MIN;
  let done;
  pending=new Promise(resolve=>{done=resolve;});
  Short.stop();
  const task=Short.refresh(0);
  Short.render();
  assert.match(view.innerHTML,/Consultando avisos/);
  assert.doesNotMatch(view.innerHTML,/Nenhum aviso/);
  Short.stop(); done(); await task;
  assert.equal(view.innerHTML,'');
  assert.equal(view.hidden,true);
  pending=null;
  // Voltar à página deve destravar uma consulta abortada, sem esperar dez minutos.
  pending=new Promise(resolve=>{done=resolve;});
  const interrupted=Short.refresh(0);
  ctx.document.hidden=true; events.visibilitychange();
  done(); await interrupted; pending=null;
  ctx.document.hidden=false; events.visibilitychange();
  pageFailure=true;
  await Short.refresh(0);
  assert.match(view.innerHTML,/Temporal/);
  assert.match(view.innerHTML,/cobertura parcial/);
  assert.doesNotMatch(view.innerHTML,/Nenhum aviso/);
  Short.stop(); pageFailure=false;
  // O Google pode enviar só regionCode quando falta um campo obrigatório da autoridade.
  regionOnly=contradictory=true;
  await Short.refresh(0);
  assert.match(view.innerHTML,/cobertura parcial/);
  assert.doesNotMatch(view.innerHTML,/Nenhum aviso|Sem precipitação prevista/);
  assert.doesNotMatch(Short.alerts().join(' '), /Sem precipitação prevista/);
  Short.stop(); regionOnly=contradictory=false;
  const beforeKey = await Goog.load({from:6,force:true});
  S.alts=[{bundle:{goog:beforeKey},stat:1},{bundle:{goog:beforeKey},stat:2}];
  pending=new Promise(resolve=>{done=resolve;});
  const old = Goog.load({force:true});
  Goog.setKey('other'); done();
  assert.equal(await old,null);
  assert.equal(Goog.allowed(),false);
  assert.equal(S.goog,null);
  assert.equal(Goog.fresh(beforeKey),false);
  assert.ok(S.alts.every(a => a.bundle === null && a.stat === null));
  await GMap.style(false);
  assert.equal(Goog.allowed(),true);
  const renewed = await Goog.load({force:true});
  assert.ok(Goog.fresh(renewed));
  S.from=samples[0]; S.to=samples.at(-1);
  S.route=await Traf.route(S.from,S.to,'car',now);
  S.vias=[samples[1]]; S.viaDist=[300];
  S.route.scat=Array(samples.length).fill(2);
  alternate=true;
  assert.equal(await Traf.live(S.from,0), 'replan');
  assert.equal(sent.intermediates.length,1);
  assert.equal(await Traf.retime(now+HOUR), 'replan');
  assert.equal(Traf.at(0),2);
  alternate=false;
  const beforeDep=S.route.dep;
  assert.equal(await Traf.retime(now+HOUR,()=>false),null);
  assert.equal(S.route.dep,beforeDep);
  S.route.gErr2='rede';
  assert.equal(Traf.has(),false);
  assert.equal(Traf.at(0),null);
  delete S.route.gErr2;
  S.route.trafficUnavailable=true;
  assert.equal(Traf.has(),false);
  assert.equal(Traf.at(0),null);
  const sampleTraffic=tcat=>Traf.sampleCats({cumDist:[0,100,200],dist:200,tcat},[{dist:0}])[0];
  assert.equal(sampleTraffic([null,0]),null);
  assert.equal(sampleTraffic([null,2]),2);
  assert.equal(sampleTraffic([0,0]),0);
  assert.equal(await Traf.live(S.from,0), 'same');
  assert.equal(S.route.trafficUnavailable,undefined);
  assert.equal(Traf.at(0),null);
  assert.equal(Traf.has(),false);
  // Recálculo no meio de um segmento. A duração remanescente deve ser a da resposta nova.
  newTiming=true;
  assert.equal(await Traf.live(samples[5],45000), 'same');
  assert.equal(Math.round(S.route.dur-Traf.tAtDist(S.route,45000)),11400);
  assert.equal(Math.round(S.route.dur-Traf.tAtDist(S.route,112500)),5700);
  newTiming=false;
  stalled=true;
  ctx.setTimeout=cb=>queueMicrotask(cb);
  await assert.rejects(Traf.routes(S.from,S.to,'car',now), /tempo de espera/);
  assert.equal(await GMap.style(true),null);
  assert.equal(GMap.failed(),true);
  stalled=false; ctx.setTimeout=noop;
  await GMap.style(false);
  const saved=ctx.localStorage;
  ctx.localStorage={...saved,setItem:()=>{throw Error('quota');},removeItem:()=>{throw Error('storage');}};
  const total=calls.length;
  await assert.rejects(Traf.routes(S.from,S.to,'car',now),/contador de rotas/);
  assert.equal(calls.length,total);
  assert.equal(Goog.setKey('new'),false); assert.equal(Goog.setKey(''),false);
  assert.equal(Goog.getKey(),'other');
  ctx.localStorage=saved;
  ctx.Prefs.get=()=>({traf:0});
  assert.equal(Goog.allowed(),false);
  assert.equal(Goog.at(6,now),null);
  await GMap.style(false);
  assert.equal(S.goog,null);
  assert.equal(await Goog.load(),null);
  // Duas alterações de saída concorrentes. A resposta antiga chega por último.
  const retimeBody = part('app.3','let departureSeq', 'async function googRefresh()');
  let finish, planned=0;
  const retime = new Function('S','Traf','Live','plan','window','Event',retimeBody+';return retimeGoogle;')(
    S, {retime:(dep,valid)=>dep===1?new Promise(resolve=>{finish=()=>{assert.equal(valid(),false);resolve('replan');};}):null},
    {on:()=>false},()=>planned++,{dispatchEvent:noop},function(){});
  const stale=retime(1);
  await retime(2); finish(); await stale;
  assert.equal(planned,0);
  const probeBody = part('app.3','async function probe()', 'function initWhen()');
  const probe = new Function('getJSON', 'API', 'navigator', 'GMap', probeBody+'; return probe;');
  const offline=async()=>{throw Error('rede');}, want={configured:()=>true};
  assert.equal(await probe(offline,{}, {onLine:true},want)(),true);
  assert.equal(await probe(offline,{}, {onLine:false},want)(),false);
  assert.equal(await probe(offline,{}, {onLine:true},{configured:()=>false})(),false);
  console.log('OK Google 5 · campos parciais, intervalos, cobertura, cotas, avisos, paginação, expiração e cancelamento');
})().catch(e=>{console.error(e);process.exitCode=1;});
