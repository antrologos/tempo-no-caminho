/* Testes locais, sem chave real nem acesso à rede. */
'use strict';
const assert = require('node:assert/strict'), vm = require('node:vm');
const src = f => require('node:fs').readFileSync(require('node:path').join(__dirname,'../src',f+'.js'),'utf8');
const MIN=60000, HOUR=60*MIN, now=Date.UTC(2026,0,1,10), iso=t=>new Date(t).toISOString();
const noop=()=>{}, elements={}, $=id=>elements[id] ||= {addEventListener:noop};
const storage=new Map([['tnc-gkey','fake']]), calls=[];
let gps=true, paused=false, status=404, invalid=false, loop=false;
const samples=[0,1].map(i=>({lat:-22-i,lon:-44,dist:10000*i,t:600*i}));
const S={samples,routeId:1,routeMode:'car',route:{},trip:{dep:now,arr:now+10*MIN,pts:samples.map(s=>({t:now+s.t*1000}))}};
const hour=t=>({interval:{startTime:iso(t),endTime:iso(t+HOUR)},wind:{speed:{value:24}},thunderstormProbability:80});
const warning={alertId:'123',alertTitle:'Vendaval',dataSource:{name:'A'},startTime:iso(now),expirationTime:iso(now+HOUR)};
const bad={...hour(now),interval:{startTime:'2026-01-01T10:00:00',endTime:'2026-01-01T11:00:00'}};
async function fetch(url){
  const u=new URL(url), q=u.searchParams, first=+q.get('location.latitude')===-22;
  const ok=body=>({ok:true,json:async()=>body});
  if(u.pathname.endsWith('createSession')) return ok({session:'mock'});
  calls.push(url);
  if(loop){
    const startTime=iso(now+HOUR), endTime=iso(now+HOUR+MIN);
    if(u.pathname.endsWith('minutes:lookup')) return ok({segments:[
      {timeFrame:{startTime:iso(now),endTime:startTime},type:'NONE'},
      {timeFrame:{startTime,endTime},type:first?'HAIL':'NONE'}]});
    return ok({weatherAlerts:first?[{...warning,startTime,expirationTime:endTime}]:[]});
  }
  if(q.has('pageToken')) return {ok:false,status:q.get('pageToken')==='blocked'?429:503};
  if(u.pathname.endsWith('hours:lookup')){
    if(invalid) return ok({forecastHours:[bad]});
    return ok({forecastHours:[bad,hour(now-300*HOUR),hour(first?now:now-30*MIN)],nextPageToken:'next'});
  }
  if(u.pathname.endsWith('minutes:lookup')) return ok({segments:[{timeFrame:{startTime:iso(now),endTime:iso(now+HOUR)},type:'HAIL'}],nextPageToken:'next'});
  if(first && status===200) return ok({weatherAlerts:[warning],nextPageToken:'blocked'});
  if(first) return {ok:false,status};
  return ok({weatherAlerts:[{...warning,polygon:{type:'Polygon',coordinates:[[]]}},
    {...warning,messageType:'CANCEL',dataSource:{name:'B'}},
    {...warning,alertTitle:'Simulado',status:'EXERCISE',alertId:'456'},
    {...warning,alertTitle:'Sem fuso',startTime:'2026-01-01T09:00:00',alertId:'789'}]});
}
const ctx={API:{},S,HOUR,MIN,$,URLSearchParams,AbortController,fetch,Date:class extends Date{static now(){return now;}},
  setTimeout:noop,clearTimeout:noop,document:{addEventListener:noop},window:{addEventListener:noop},
  localStorage:{getItem:k=>storage.get(k)??null,setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)},
  Prefs:{get:()=>({})},primGoogle:()=>false,clamp:(x,a,b)=>Math.min(b,Math.max(a,x)),
  Live:{on:()=>true,hasFix:()=>gps,etaPaused:()=>paused,render:()=>ctx.Short.render()},nf:String,esc:String,dayLabel:iso,hhmm:iso};
vm.runInNewContext(src('app.1e')+'\n'+src('short')+'\nObject.assign(this,{Short,Goog,GMap})',ctx);
(async()=>{
  const {GMap,Goog,Short}=ctx;
  await GMap.style(false);
  await Goog.load();
  assert.equal(Goog.at(0,now).th,80);
  assert.equal(Goog.at(1,now).start,now-30*MIN);
  assert.equal(Goog.at(1,now+30*MIN),null);
  assert.equal(Goog.at(1,now).pop,null);
  assert.equal(Goog.covers(S.goog,samples,now,1),false);
  assert.equal(S.goog.partial,true);
  const ac=new AbortController(),before=calls.length;
  ac.abort();
  await assert.rejects(Goog.request('hours','x',ac.signal),/cancelada/);
  assert.equal(Goog.usage(),before);
  assert.equal(calls.length,before);
  invalid=true;
  await assert.rejects(Goog.test(),/sem horários/);
  $('#short-official').checked=$('#short-rain').checked=true;
  await Short.refresh(0);
  const view=$('#short-live');
  assert.match(view.innerHTML,/Vendaval no km 10/);
  assert.match(view.innerHTML,/Granizo/);
  assert.match(view.innerHTML,/Chuva por minuto com cobertura parcial/);
  assert.doesNotMatch(view.innerHTML,/Nenhum aviso|Sem fuso|Simulado/);
  gps=false;
  assert.equal(Short.alerts().length,0);
  gps=true; paused=true;
  assert.equal(Short.alerts().length,0);
  Short.stop(); status=403; $('#short-rain').checked=false;
  const n=calls.length;
  await Short.refresh(0);
  assert.equal(calls.length,n);
  paused=false;
  await Short.refresh(0);
  assert.equal(calls.length,n+1);
  assert.match(view.innerHTML,/acesso indisponível/);
  Short.stop(); status=200;
  await Short.refresh(0);
  assert.equal(calls.length,n+3);
  assert.match(view.innerHTML,/Vendaval no km 0/);
  assert.match(view.innerHTML,/cobertura parcial/);
  storage.set('tnc-guso','{');
  await assert.rejects(Goog.load({force:true}),/contador indisponível/);
  assert.equal(calls.length,n+3);
  // Na ida e na volta consultamos as mesmas coordenadas, com horários diferentes.
  Short.stop(); storage.delete('tnc-guso'); loop=true;
  $('#short-rain').checked=true;
  S.routeId++;
  S.samples=[0,10,30,60].map(m=>({lat:m===60?-22:-22-m/100,lon:-44,dist:m*1000,t:m*60}));
  S.trip={dep:now,arr:now+HOUR,pts:S.samples.map(s=>({t:now+s.t*1000}))};
  const firstCall=calls.length;
  await Short.refresh(0);
  assert.equal(calls.length-firstCall,6,'três locais por serviço');
  assert.match(view.innerHTML,/Granizo no km 60/);
  assert.match(view.innerHTML,/Vendaval no km 60/);
  assert.doesNotMatch(view.innerHTML,/Granizo no km 0|Vendaval no km 0/);
  assert.match(view.innerHTML,/Sem precipitação prevista no km 0/);
  S.liveFrom=1;
  Short.render();
  assert.doesNotMatch(view.innerHTML,/no km 0,/);
  assert.equal(Short.alerts().filter(s=>s.includes('no km 60')).length,2);
  S.trip.pts[3].t+=MIN; // fim exclusivo, nova estimativa de passagem
  assert.ok(!Short.alerts().some(s=>/Granizo|Vendaval/.test(s)));
  assert.equal(calls.length-firstCall,6);
  Short.stop();
  assert.equal(view.innerHTML,'');
  console.log('Google 5.5 · relógio por ponto, páginas parciais, cancelamento, GPS e avisos adiante conferidos.');
})().catch(e=>{console.error(e);process.exitCode=1;});
