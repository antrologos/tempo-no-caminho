/* Classificação real, sem rede ou relógio externo. Sintéticos, inclusive
   o conflito entre o nome e o número de um ponto na Avenida Paulista. */
'use strict';
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const read=file=>fs.readFileSync(path.join(__dirname,'../src',file),'utf8');
const core=read('app.1.js'), lib=read('places-br.js')
  .replace('/*__MUNICIPIOS__*/[]',read('data/municipios.json').trim())
  .replace('/*__UNIVERSIDADES__*/[]',read('data/universidades.json').trim())+read('places.js');
const make=new Function('S','Store','savedTrips','getJSON','navigator','Date',[
  core.slice(core.indexOf('const MIN ='),core.indexOf('const measureCtx')),
  core.slice(core.indexOf('const UF ='),core.indexOf('const reverseCache')),
  'const API={photon:"https://example.invalid"},AppError=Error;let lastFix=null;',
  lib,
  'return {...Places,fix:p=>{lastFix=p;}}'
].join('\n'));
const now=Date.UTC(2026,11,3,13), historyKey='tnc-lugares-v1';
const sp={lat:-23.56,lon:-46.65}, rj={lat:-22.9,lon:-43.18};
function build(){
  class clock extends Date { static now(){return now;} }
  const data=new Map(), S={pick:{}}, saved=[], calls=[], nav={language:'pt-BR'};
  const store={getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,v)};
  const f={S,clock,data,saved,calls,nav,store,features:[]};
  const api=async (url,opt)=>{
    calls.push({url:new URL(url),opt});
    if(f.reject) throw f.reject;
    if(url.pathname==='/structured') return {features:f.structured||[]};
    return {features:f.features};
  };
  f.P=make(S,store,()=>saved,api,nav,clock);
  // Simular o único fluxo que pode gravar uma nova amostra.
  f.P.remember=(p,role)=>{f.P.stage(p);f.P.confirm(role==='via'?{vias:[p]}:{[role]:p});};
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
  const g=build();
  g.saved.push({to:{label:'Meu consultório',detail:'Rua das Flores, 321, Belo Horizonte, MG, 30123-456',...sp}});
  for(const q of ['30123-456','30123456','30123 456','Rua das Flores, 321, minas gerais','Rua das Flores mg']){
    assert.equal(g.P.rank(q,'to')[0]?.badge,'Salvo',q);
  }
  assert.equal(g.P.rank('30123','to')[0]?.badge,'Completar');
  assert.equal(g.P.rank('30123-457','to').length,0);
  g.features=[feature('Rua RJ',sp)];
  assert.equal((await g.P.search('Rua rj','to')).length,0);
  g.features=[feature('Praça da Sé',sp)];
  assert.equal((await g.P.search('Praça da Sé','to'))[0]?.place.uf,'SP');
  g.features=[feature('Boston',{lat:42,lon:-71},{city:'Boston',countrycode:'US',state:'Massachusetts',country:'USA'})];
  assert.equal((await g.P.search('Boston, MA','to'))[0]?.approx,true);
  assert.equal(await g.P.resolve('Boston, MA','to'),undefined);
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
  assert.equal((await P.resolve('São Paulo','to')).kind,'cidade','cidade sozinha virou outro lugar');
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
  assert.ok(P.rank('Cuiabá','to').every(r=>r.place.kind==='cidade'),'cidade virou a rua de uma viagem antiga');
}
async function storage(){
  const f=build(),{P}=f;
  for(const p of [{...local,pass:true},{...local,here:true},{...local,lon:181},{...local,label:'Ponto de parada'},null]) P.remember(p,'from');
  assert.equal(f.data.size,0);
  for(let n=0;n<45;n++) P.remember({...local,label:'Café '+n},'from');
  const values=JSON.parse(f.data.get(historyKey));
  assert.equal(values.length,40);
  assert.equal(values.at(-1).p.label,'Café 5');
  f.data.set(historyKey,'{');
  P.remember(local,'to');
  assert.equal(P.rank('','to').length,1);
  f.store.getItem=()=>{throw Error('sem permissão');};
  assert.equal(P.rank('','to').length,0);
  f.features=[feature('Avenida Ipiranga')];
  assert.equal((await P.resolve('Av Ipiranga','to')).label,'Avenida Ipiranga');
}
async function retention(){
  // Datas explícitas para detectar tanto o prazo fixo de 730 dias como o
  // transbordamento de 29 de fevereiro para 1º de março no ano de expiração.
  for(const [start,end] of [
    ['2025-07-03T15:44:11.900Z','2027-07-03T15:44:11.900Z'],
    ['2027-01-31T23:59:59.999Z','2029-01-31T23:59:59.999Z'],
    ['2028-02-29T16:20:00.001Z','2030-02-28T16:20:00.001Z'],
    ['2028-03-01T01:00:00.500Z','2030-03-01T01:00:00.500Z']
  ]){
    const {P,clock,data}=build(), at=Date.parse(start), expires=Date.parse(end);
    // Registro confirmado, inclusive em dispositivos com troca de ano bissexto.
    data.set(historyKey,JSON.stringify([{p:local,at,uses:4,role:'to',confirmed:true}]));
    clock.now=()=>expires-1;
    assert.equal(P.rank('Rua das Flores','to')[0]?.badge,'Frequente',start);
    assert.equal((await P.search('Rua das Flores 321','to'))[0]?.place.number,'321');
    const [kept]=JSON.parse(data.get(historyKey));
    assert.equal(kept.at,at,'pesquisar alterou a data da escolha');
    assert.equal(kept.uses,4,'pesquisar alterou a frequência');
    clock.now=()=>expires;
    assert.deepEqual(P.rank('','to'),[],end);
    assert.deepEqual(JSON.parse(data.get(historyKey)||'[]'),[],'registro vencido no armazenamento');
  }
  const {P,clock,data}=build();
  clock.now=()=>Date.UTC(2027,1,28,15);
  P.remember(local,'from');
  clock.now=()=>Date.UTC(2028,1,29,15);
  P.remember(local,'to');
  const records=JSON.parse(data.get(historyKey));
  assert.equal(records.length,1);
  assert.equal(records[0].uses,2);
  assert.equal(records[0].at,clock.now());
  clock.now=()=>Date.UTC(2030,1,28,15)-1;
  assert.equal(P.rank('','to').length,1,'nova escolha não renovou o prazo');
  clock.now=()=>Date.UTC(2030,1,28,15);
  assert.deepEqual(P.rank('','to'),[]);
}
async function routines(){
  const {P,S,clock,data}=build();
  const town=(city,uf,pt)=>({...local,...pt,city,uf,detail:city+', '+uf});
  const office=town('São Paulo','SP',sp), park=town('Curitiba','PR',{lat:-25.43,lon:-49.27});
  const gym=town('Rio de Janeiro','RJ',rj);
  const date=(day,hour)=>new Date(2027,0,day,hour,10).getTime();
  const when=(day,hour)=>{S.when={ms:date(day,hour)};S.nowMode=false;};
  const top=(role='to')=>P.rank('Rua das Flores',role)[0].place.city;
  for(const i of [0,7]){
    when(4+i,8); P.remember(office,'to'); // segunda de manhã
    when(4+i,19); P.remember(gym,'to');
    when(9+i,8); P.remember(park,'to'); // sábado de manhã
  }
  when(18,8);
  assert.equal(top(),'São Paulo');
  assert.equal(top('from'),'Curitiba','a rotina de chegada contaminou a partida');
  assert.equal(P.rank('Rua das Flores, Curitiba','to')[0].place.city,'Curitiba');
  assert.equal(P.rank('Rua das Flores 987','to').length,0);
  when(18,20);
  assert.equal(top(),'Rio de Janeiro','uma hora de diferença');
  when(23,8);
  assert.equal(top(),'Curitiba');
  S.pendingWhen={when:{ms:date(18,8)},now:false};
  assert.equal(top(),'São Paulo','data pendente de edição da viagem');
  S.pendingWhen=null;
  S.nowMode=true;
  clock.now=()=>date(18,19);
  assert.equal(top(),'Rio de Janeiro','Agora precisa usar a hora atual');
  // Mudar a saída depois do toque corrige a amostra até na confirmação.
  const f=build();
  f.S.when={ms:date(4,8)};
  f.P.stage(office);
  assert.equal(f.data.size,0);
  f.S.when={ms:date(9,18)};
  f.P.confirm({to:office});f.P.confirm({to:office});
  const [record]=JSON.parse(f.data.get(historyKey));
  assert.equal(record.samples.length,1);
  assert.equal(record.samples[0]%168,6*24+18);
  assert.equal(record.uses,1);
  assert.ok(!JSON.stringify(record).includes(String(date(9,18))));
  for(let i=0;i<20;i++) f.P.remember(office,'to');
  assert.equal(JSON.parse(f.data.get(historyKey))[0].samples.length,16);
  f.data.delete(historyKey);
  f.P.confirm({to:office});
  assert.ok(!f.data.has(historyKey),'confirmar depois de apagar não recria o histórico');
  const before=data.get(historyKey);
  await P.search('Rua das Flores','to');
  assert.equal(data.get(historyKey),before,'consultar não ensina um hábito');
}
(async()=>{for(const suite of [address,fallback,context,storage,retention,routines]){await suite();console.log(suite.name,'OK');}})()
.catch(e=>{console.error(e);process.exitCode=1;});
