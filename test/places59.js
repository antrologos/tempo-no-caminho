/* Classificação real, sem rede ou relógio externo. Sintéticos, inclusive
   o conflito entre o nome e o número de um ponto na Avenida Paulista. */
'use strict';
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const read=file=>fs.readFileSync(path.join(__dirname,'../src',file),'utf8');
const core=read('app.1.js'), lib=read('places.js');
const make=new Function('S','Store','savedTrips','getJSON','navigator','Date',[
  core.slice(core.indexOf('const MIN ='),core.indexOf('const measureCtx')),
  core.slice(core.indexOf('const UF ='),core.indexOf('const reverseCache')),
  'const API={photon:"https://example.invalid"},AppError=Error;let lastFix=null;',
  lib,
  'return {...Places,fix:p=>{lastFix=p;}}'
].join('\n'));
const now=Date.UTC(2026,11,3,13), day=86400000;
const sp={lat:-23.56,lon:-46.65}, rj={lat:-22.9,lon:-43.18};
function build(){
  const data=new Map(), S={pick:{}}, saved=[], calls=[], clock={now:()=>now}, nav={language:'pt-BR'};
  const store={getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,v)};
  const f={S,clock,data,saved,calls,nav,store,features:[]};
  const api=async (url,opt)=>{
    calls.push({url:new URL(url),opt});
    if(f.reject) throw f.reject;
    if(url.pathname==='/structured') return {features:f.structured||[]};
    return {features:f.features};
  };
  f.P=make(S,store,()=>saved,api,nav,clock);
  return f;
}
function feature(name,p=sp,extra={}){
  return {geometry:{type:'Point',coordinates:[p.lon,p.lat]},
    properties:{type:'street',countrycode:'BR',country:'Brasil',city:'São Paulo',state:'São Paulo',name,...extra}};
}
const local={label:'Rua das Flores, 321',detail:'Bela Vista, São Paulo, SP, 01234-560',
  number:'321',postcode:'01234-560',street:'Rua das Flores',city:'São Paulo',uf:'SP',...sp};
async function address(){
  const f=build(), {P}=f;
  f.features=[
    feature('Avenida Paulista, 1578',sp,{type:'house',street:'Avenida Paulista',housenumber:'1600',postcode:'01311-200'}),
    feature('Museu de Arte de São Paulo',sp,{type:'house',street:'Av. Paulista',housenumber:'1578',postcode:'01310-200'}),
    feature('Outro prédio',sp,{type:'house',street:'Avenida Piassanguaba',housenumber:'1578'})];
  const results=await P.search('Avenida Paulista 1578 São Paulo','to');
  assert.deepEqual(results.map(r=>r.place.label),['Museu de Arte de São Paulo']);
  assert.equal(f.calls[0].url.searchParams.has('lat'),false,'consulta qualificada ganhou viés geográfico');
  assert.equal(f.calls[0].opt.cache,'no-store');
  const picked=await P.resolve('Av. Paulista, nº 1578','to');
  assert.equal(picked.number,'1578');
  assert.equal(P.rank('','to').length,0,'a consulta sozinha não é uma seleção');
  P.confirm({to:picked});
  assert.equal(P.rank('01310200','to').length,1);
  assert.equal(P.rank('01311-200','to').length,0);
  assert.equal(P.rank('av paulista 157','to')[0].badge,'Completar');
  assert.equal(await P.resolve('av paulista 157','to'),undefined);
  assert.equal(await P.resolve('avenida paulista 1600','to').then(p=>p.label),'Avenida Paulista, 1600');
  f.features=[feature('01310-201',sp,{type:'other',city:'Nazaré Paulista'})];
  assert.equal(await P.resolve('01310-201','to'),undefined,'o nome não confirma o CEP');
  f.features=[];
  P.remember(local,'to');
  assert.equal(P.rank('r. das flores 321, SP','to')[0].place.lat,sp.lat);
  for(const q of ['r das flores 223','rua das flores, PR','rua das flores Florianópolis','01234561'])
    assert.equal(P.rank(q,'to').length,0,q);
  assert.equal(await P.resolve('São Paulo','to'),undefined,'cidade sozinha virou outro lugar');
  f.features=[feature('São Paulo',sp,{type:'city',city:undefined})];
  assert.equal((await P.resolve('Sao Paulo','to')).kind,'cidade');
  f.features=[feature('Rua da Flor',rj,{state:'Rio de Janeiro',city:'Niterói'})];
  const fuzzy=await P.search('Rua Flors','from');
  assert.equal(fuzzy[0].approx,true);
  assert.equal(await P.resolve('Rua Flors','from'),undefined);
  assert.deepEqual(await P.search('Rua Dom Bosco','from'),[],'outra rua sugerida com nome incompatível');
}
async function fallback(){
  const f=build(), {P}=f;
  const q='Avenida Brasil, Rio de Janeiro, RJ';
  const base={type:'house',city:'Rio de Janeiro',state:'Rio de Janeiro'};
  f.features=[feature('Templo do Rio de Janeiro Brasil',rj,{...base,street:'Avenida das Américas'})];
  f.structured=[feature('Condomínio',rj,{...base,street:'Avenida Brasil'})];
  const results=await P.search(q,'to');
  assert.deepEqual(results.map(x=>x.place.label),['Condomínio']);
  assert.equal(results[0].badge,'Na via');
  assert.equal(f.calls.length,2);
  assert.equal(f.calls[1].url.searchParams.get('street'),'Avenida Brasil');
  assert.equal(f.calls[1].url.searchParams.get('city'),'Rio de Janeiro');
  assert.equal(f.calls[1].opt.cache,'no-store');
  assert.equal(await P.resolve(q,'to'),undefined,'destino definido sem escolha na avenida');
  assert.equal(await P.resolve('Avenida Brasil Rio de Janeiro','to'),undefined);
  f.features=[feature('Rua das Flores',sp)];
  P.remember(local,'to');
  assert.equal((await P.resolve('Rua das Flores','to')).number,'321','rua genérica escondeu o endereço recorrente');
  f.features=[feature('Rua das Flores',sp,{city:'Campinas',state:'São Paulo'})];
  assert.equal((await P.resolve('Rua das Flores, São Paulo','to')).city,'São Paulo');
  assert.equal(f.calls.length,7,'não repetir a consulta quando há resultado');
}
async function context(){
  const f=build(), {P}=f;
  const street=(pt)=>feature('Rua do Mercado',pt,pt===rj?{city:'Rio de Janeiro',state:'Rio de Janeiro'}:{});
  f.features=[street(rj),street(sp),street(sp)];
  const query=()=>P.search('Rua do Mercado','to');
  const first=async()=> (await query())[0].place.lat;
  assert.equal(await first(),rj.lat);
  P.fix({...sp,at:now-5000,acc:15});
  assert.equal(await first(),sp.lat);
  assert.equal((await query()).length,2);
  P.fix({...sp,at:now-61000,acc:15});
  assert.equal(await first(),rj.lat);
  P.fix({...sp,at:now,acc:120});
  assert.equal(await first(),rj.lat);
  f.S.pick.from=sp;
  assert.equal(await first(),sp.lat);
  assert.equal((await P.resolve('Rua do Mercado, Rio de Janeiro','to')).lat,rj.lat);
  f.S.pick.from=null;
  P.remember(local,'to');P.remember(local,'to');
  assert.equal(await first(),sp.lat,'histórico não desempatou a cidade recorrente');
  assert.equal(f.calls.at(-1).url.searchParams.get('lat'),'-15.80','histórico enviado ao provedor');
  f.nav.language='pt-PT';
  await first();
  assert.equal(f.calls.at(-1).url.searchParams.has('lat'),false);
  f.features=[street(rj),street({...sp,lat:-23.7}),street(sp),street({...sp,lat:91}),street({lat:null,lon:0})];
  assert.equal((await query()).length,3,'homônimos distantes ou coordenadas inválidas');
  f.saved.push({to:local,from:{label:'Minha localização',here:true,...rj},via:[{label:'Ponto no mapa',...rj}]});
  assert.equal(P.rank('','to').length,1);
  assert.equal(P.rank('','to')[0].badge,'Salvo');
  f.saved.push({to:{label:'Rua das Palmeiras',detail:'Cuiabá, MT',lat:-15.6,lon:-56.1}});
  assert.deepEqual(P.rank('Cuiabá','to'),[],'cidade virou a rua de uma viagem antiga');
}
async function storage(){
  const f=build(),{P}=f;
  for(const p of [{...local,pass:true},{...local,here:true},{...local,lon:181},{...local,label:'Ponto de parada'},null]) P.remember(p,'from');
  assert.equal(f.data.size,0);
  for(let n=0;n<45;n++) P.remember({...local,label:'Café '+n},'from');
  const values=JSON.parse(f.data.get('tnc-lugares-v1'));
  assert.equal(values.length,40);
  assert.equal(values.at(-1).p.label,'Café 5');
  f.clock.now=()=>now+day*90;
  assert.equal(P.rank('','from').length,0);
  f.data.set('tnc-lugares-v1','{');
  P.remember(local,'to');
  assert.equal(P.rank('','to').length,1);
  f.store.getItem=()=>{throw Error('sem permissão');};
  assert.equal(P.rank('','to').length,0);
  f.features=[feature('Avenida Ipiranga')];
  assert.equal((await P.resolve('Av Ipiranga','to')).label,'Avenida Ipiranga');
}
(async()=>{for(const suite of [address,fallback,context,storage]){await suite();console.log(suite.name,'OK');}})()
.catch(e=>{console.error(e);process.exitCode=1;});
