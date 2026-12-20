/* Verifica no motor real a cobertura durante uma viagem, sem rede, chave ou GPS. */
'use strict';
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const source = name => fs.readFileSync(path.join(__dirname,'../src/'+name+'.js'),'utf8');
const app = source('app.1'), google=source('app.1e'), runtime=source('app.3');
const current = Date.UTC(2026,10,1,5); // 1h duas vezes em Nova York
process.env.TZ='America/New_York';
const run=new Function('assert','Date',[
  app.slice(app.indexOf('const MIN'),app.indexOf('const measureCtx')),
  app.slice(app.indexOf('const MODELS'),app.indexOf('const API =')),
  app.slice(app.indexOf('function valueAt(')),
  `const navigator={onLine:true}, API={}, Prefs={get:()=>({prim:'g'})}, GMap={ok:()=>true};
   const Solar={at:()=>null}, Calib={active:()=>null,thr:()=>WET}, AppError=Error;
   const box={insertAdjacentHTML(){},addEventListener(){}}, document={addEventListener(){},querySelector:()=>box}, window=document, setTimeout=()=>0, clearTimeout=()=>{};
   const store=new Map([['tnc-gkey','simulada']]);
   const localStorage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)};
   let S, fetch, getJSON; const readDepart=()=>Date.now();`,
  app.slice(app.indexOf('const Budget ='),app.indexOf('const MODELS =')),
  source('app.1b'),google.slice(0,google.indexOf('API.gtiles =')),
  source('journey'),source('availability'),source('app.2'),source('deviation'),
  runtime.slice(runtime.indexOf('function dataAge()'), runtime.indexOf('setInterval(dataAge,')),
  runtime.slice(runtime.indexOf('async function refreshWeather('),runtime.indexOf('function enterDemo()')),
  runtime.slice(runtime.indexOf('const Live ='), runtime.indexOf('/* acesso para testes')),
  'let redraws=0; function recompute(){assert.ok(++redraws<8);S.trip=computeTrip(Date.now());dataAge();}',
  'return ('+check.toString()+')()'
].join('\n'));
run(assert,class extends Date{
  constructor(...args){super(...(args.length?args:[current]));}
  static now(){return current;}
}).catch(e=>{console.error(e);process.exitCode=1;});

async function check(){
  const dep=Date.now(), samples=Array.from({length:7},(_,i)=>({
    lat:40,lon:-75+i*.2,dist:i*15000,t:i*1200,w:1200}));
  S={samples,routeId:42,mode:'car',route:{dur:7200},slack:0,liveFrom:0,extra:{},places:[]};
  let calls=0, repaired=false;
  // O Open-Meteo omite a hora terminada às 7h UTC em um local e não
  // informa rajadas em outro. A nova hora local não pode ocupar a anterior.
  getJSON=async url=>{
    calls++;
    const q=new URL(url).searchParams;
    return samples.map((p,i)=>{
      const ends=i===3 && !repaired ? [0,1,3] : [0,1,2,3];
      const hourly={time:ends.map(h=>(dep+h*HOUR)/1000)};
      for(const key of q.get('hourly').split(',')) for(const m of q.get('models').split(',')){
        hourly[key+'_'+m]=ends.map(h=>key==='wind_gusts_10m' && i===5 ? null :
          key==='precipitation' ? 0 : key==='visibility' ? 10000 : 0);
      }
      return {location_id:i,hourly};
    });
  };
  API.meteo='https://weather.invalid/';
  S.wx=await loadWeather(samples,dep,S.route.dur,{live:true,quick:true});
  S.wxAt=S.wx.fetchedAt;
  let trip=computeTrip(dep), a=Availability.inspect(trip);
  assert.equal(calls,1);
  assert.equal(a.total,7);
  assert.equal(a.known,6,'o zero de precipitação é válido');
  assert.equal(a.open,6);
  assert.equal(a.fullHours,2);
  assert.equal(a.hours,3,'não fundir as duas ocorrências de 1h');
  assert.equal(a.gap.km,45);
  assert.equal(a.absent.rajadas,2);
  assert.match(Availability.summary(trip),/6 de 7 pontos/);
  assert.match(Availability.live(trip,dep),/km 45.*01:00.*UTC−05:00/);
  assert.match(Availability.details(trip).join(' '),/medições/);
  assert.match(verdictSources(trip).lines.join(' '),/Open-Meteo/);
  assert.equal(Availability.needsRefresh(trip,dep+19*MIN),false);
  assert.equal(Availability.needsRefresh(trip,dep+20*MIN),true);
  const span=S.wx.span;
  S.wx.span=[dep,dep+HOUR];
  assert.equal(Availability.needsRefresh(trip,dep+20*MIN),false,'fora da janela solicitada');
  S.wx.span=span;
  for(const d of Object.values(S.wx.models)) d.n=2;
  assert.equal(Availability.needsRefresh(trip,dep+20*MIN),false,'fora das horas fornecidas');
  for(const d of Object.values(S.wx.models)) d.n=4;
  navigator.onLine=false;
  assert.equal(Availability.needsRefresh(trip,dep+30*MIN),false);
  assert.match(Availability.live(trip,dep),/Sem conexão/);
  assert.equal(Availability.inspect(trip).known,6,'consulta já recebida permanece disponível sem conexão');
  navigator.onLine=true;
  S.wx.progressive=true;
  assert.equal(Availability.needsRefresh(trip,dep+30*MIN),false);
  S.wx.progressive=false;
  S.liveFrom=4;
  trip=computeTrip(dep);
  assert.equal(Availability.inspect(trip).total,3);
  assert.equal(Availability.inspect(trip).gap,null);
  assert.equal(Availability.needsRefresh(trip,dep+30*MIN),false);
  assert.match(Availability.live(trip,dep),/rajadas/);
  S.liveFrom=0;
  // O Google preenche a hora que faltava, enquanto o Open-Meteo assume
  // apenas o ponto onde o Google falhou. Nenhuma nova consulta do indicador.
  const iso=t=>new Date(t).toISOString();
  fetch=async url=>{
    calls++;
    const q=new URL(url).searchParams;
    if(Number(q.get('location.longitude'))===-74.8) throw new TypeError('sem rede');
    return {ok:true,json:async()=>({forecastHours:[0,1,2].map(h=>({
      interval:{startTime:iso(dep+h*HOUR),endTime:iso(dep+(h+1)*HOUR)},
      precipitation:{probability:{percent:50},qpf:{quantity:1}},
      thunderstormProbability:0,wind:{gust:{value:0}},temperature:{degrees:10},visibility:{distance:10}
    }))})};
  };
  S.goog=await Goog.build({samples,rid:42,dep,arr:dep+2*HOUR},{from:0});
  trip=computeTrip(dep);
  a=Availability.inspect(trip);
  assert.equal(a.total,7);
  assert.equal(a.known,7);
  assert.equal(a.open,1);
  assert.equal(a.google,6);
  assert.equal(a.fullHours,3);
  assert.equal(a.gap,null);
  assert.equal(Availability.live(trip,dep),'');
  assert.equal(Availability.summary(trip,dep),'','a navegação não precisa de uma linha extra sem lacunas');
  assert.equal(Availability.needsRefresh(trip,dep+30*MIN),false);
  assert.equal(Availability.inspect(trip,dep+HOUR).expired,6,'limite do Google');
  assert.equal(Availability.inspect(trip,dep+6*HOUR).expired,7,'limite dos modelos abertos');
  assert.equal(Availability.inspect(trip,dep-1).expired,7,'relógio no futuro');
  trip.pts[3].googleAt=null;
  assert.equal(Availability.inspect(trip).undated,1);
  trip.pts[3].to=trip.pts[3].t;
  assert.equal(Availability.inspect(trip).time,1,'intervalo inválido');
  // Tela de planejamento. O descarte reaproveita o cálculo local, sem
  // realimentar o temporizador, antecipar consultas ou apagar dados recentes.
  S.trip=computeTrip(dep);
  const google=S.goog;
  const old=dep-6*HOUR;
  const first=S.wx.models[S.wx.list[0].id];
  first.fetchedAt=S.wx.fetchedAt=S.wxAt=old+1;
  dataAge();
  assert.equal(redraws,0);
  assert.match(box.textContent,/atualização pendente/);
  first.fetchedAt=S.wx.fetchedAt=S.wxAt=old;
  document.hidden=true;
  dataAge();
  assert.equal(redraws,0);
  document.hidden=false;
  S.busy=true;
  dataAge();
  assert.equal(redraws,0);
  S.busy=false;
  dataAge();
  assert.equal(redraws,1);
  assert.equal(S.wx.list.length,3);
  assert.equal(S.wxAt,dep);
  assert.equal(box.hidden,true);
  assert.equal(S.goog,google);
  for(const d of Object.values(S.wx.models)) d.fetchedAt=old;
  S.wx.fetchedAt=S.wxAt=old;
  dataAge();
  dataAge();
  assert.equal(redraws,2);
  assert.equal(S.wx.none,true);
  assert.equal(S.wxAt,null);
  assert.equal(S.wxDay,null);
  assert.equal(S.goog,google);
  assert.equal(Availability.inspect(S.trip).known,6);
  assert.match(box.textContent,/venceu/);
  assert.equal(box.hidden,false);
  S.gOnly=true;
  S.wx.fog={models:{a:{fetchedAt:dep+1}},list:[{id:'a'}],fetchedAt:dep+1};
  S.fogAt=dep+1;
  dataAge();
  assert.equal(redraws,3);
  assert.equal(S.wx.fog,null);
  assert.equal(S.fogAt,null);
  assert.match(box.textContent,/riscos complementares/);
  assert.equal(S.goog,google);
  S.gOnly=false;
  S.wx=emptyWx();
  S.goog=null;
  S.wxAt=null;
  trip=computeTrip(dep);
  assert.equal(Availability.inspect(trip).known,0);
  assert.equal(Availability.summary(trip,dep),'');
  assert.match(Availability.live(trip,dep),/desconhecida no restante/);
  assert.equal(Availability.needsRefresh(trip,dep),false,'priorizar a consulta normal sem previsão anterior');
  assert.equal(Availability.needsRefresh(trip,dep-2*HOUR),false,'só tentar para uma lacuna próxima');
  S.gOnly=true;
  assert.equal(Availability.needsRefresh(trip,dep),false,'o Google tem seu próprio mecanismo de reserva');
  assert.equal(calls,1+samples.length);
  // Uma resposta 200 com lacuna passa pelo cache real de 40 min. O
  // reparo por demanda só revalida os modelos principais aos 20 min.
  S.gOnly=false;
  S.wx=await loadWeather(samples,dep,S.route.dur,{live:true});
  const before=calls;
  assert.equal(memo.size,6);
  const ageBy=ms=>{for(const entry of memo.values()) entry.at=dep-ms;};
  ageBy(19*MIN);
  assert.equal(await refreshWeather(()=>true,true),true);
  assert.equal(calls,before);
  ageBy(20*MIN);
  await loadWeather(samples,dep,S.route.dur,{repair:true});
  await refreshWeather(()=>true);
  assert.equal(calls,before,'planejamento e atualização comum conservam o cache');
  repaired=true;
  assert.equal(await refreshWeather(()=>true,true),true);
  assert.equal(calls,before+1,'a consulta de reparo preserva o cache de simulações e extras');
  assert.equal(Availability.inspect(S.trip).known,7);
  assert.equal(Availability.needsRefresh(S.trip,dep+30*MIN),false);
  ageBy(20*MIN);
  store.delete('tnc-peso-v1');
  Budget.spend(589);
  await assert.rejects(refreshWeather(()=>true,true),e=>e.retryAfterMs===MIN);
  assert.equal(calls,before+1,'respeitar cota mesmo no reparo');
  console.log('Disponibilidade, reparo, cota, cache e validade de fontes no planejamento e em viagem conferidos.');
}
