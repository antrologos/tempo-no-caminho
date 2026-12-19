/* Testa o catálogo realmente publicado, inclusive o caso sem cobertura online. */
'use strict';
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'../docs/index.html'),'utf8');
const load=new Function('S','Store','savedTrips','getJSON','navigator',[
  html.slice(html.indexOf('const MIN ='),html.indexOf('const measureCtx')),
  html.slice(html.indexOf('const UF ='),html.indexOf('const reverseCache')),
  'const API={photon:"https://example.invalid"},AppError=Error; let lastFix=null;',
  html.slice(html.indexOf('function brazilPlaces('),html.indexOf('const mqMobile =')),
  'return Places;'
].join('\n'));
function point(name,city,state,opts={}){
  return {geometry:{coordinates:[opts.lon??-43.2,opts.lat??-22.91]},
    properties:{name,city,state,countrycode:'BR',type:'district',...opts}};
}
const rio='Rio de Janeiro', sp='São Paulo', state={pick:{}}, history=new Map();
const store={getItem:k=>history.get(k),setItem:(k,v)=>history.set(k,v)};
let remote=[], extra=null, offline=false;
const places=load(state,store,()=>[],async url=>{
  const p=url.searchParams;
  assert.equal(p.get('lang'),'default');
  if(offline) throw Error('offline');
  if(!p.get('countrycode')) return {features:remote};
  if(!extra) throw Error('falhou a consulta da instituição');
  assert.equal(p.get('countrycode'),'BR');
  assert.equal(p.get('q'),'Universidade Federal do Rio de Janeiro');
  return {features:extra};
},{language:'pt-BR'});
const top=async q=>(await places.search(q,'to'))[0].place;
(async()=>{
  const key='tnc-lugares-v1';
  const old={label:'Ipanema',detail:'Divinópolis, MG',uf:'MG',city:'Divinópolis',lat:-20.15,lon:-44.88};
  history.set(key,JSON.stringify([{p:old,role:'to',uses:80,at:Date.now()}]));
  assert.deepEqual(places.rank('','to'),[]);
  remote=[point('Ipanema','Divinópolis','Minas Gerais',{lat:old.lat,lon:old.lon}),
    point('Ipanema',rio,rio,{lat:-22.984,lon:-43.203})];
  state.pick.from={lat:-22.92,lon:-43.19,uf:'RJ'};
  assert.equal((await top('Ipanema')).city,rio);
  assert.equal((await top('Ipanema Divinópolis')).city,'Divinópolis');
  places.stage(old);
  assert.equal(JSON.parse(history.get(key))[0].uses,80);
  places.confirm({to:old});
  assert.equal(JSON.parse(history.get(key))[0].uses,1,'toques antigos contam na frequência');
  state.pick.from=null;
  remote=[point('USP','Atime','Plateaux',{countrycode:'TG',country:'Togo',type:'other',lat:7,lon:1}),
    point('USP Ribeirão Preto','Ribeirão Preto',sp,{type:'other'}),
    point('USP Leste',sp,sp,{type:'other'})];
  for(const q of ['Usp','USP São Paulo','USP Butantã','USP Portaria 1','Universidade de São Paulo']){
    const p=await top(q);
    assert.match(p.detail,/Portaria 1.*Butantã.*São Paulo/);
    assert.ok(Math.abs(p.lat+23.56511)<.0002 && Math.abs(p.lon+46.71255)<.0002);
  }
  for(const q of ['USP Leste','USP Ribeirão Preto']) assert.equal((await top(q)).label,q);
  remote=[point('Iesp','Marituba','Pará',{type:'other',lat:-1.36,lon:-48.3})];
  for(const q of ['Iesp','IESP UERJ','IESP-UERJ','Instituto de Estudos Sociais e Políticos']){
    const p=await top(q);
    assert.equal(p.label,'IESP-UERJ');
    assert.equal(p.number,'82');
    assert.match(p.detail,/Rua da Matriz.*Botafogo/);
  }
  assert.equal((await top('IESP Marituba')).uf,'PA');
  remote=[point('UFRJ','Macaé',rio,{type:'other'})];
  assert.equal(await places.resolve('UFRJ','to'),undefined);
  assert.equal((await places.resolve('UFRJ Macaé','to')).city,'Macaé');
  extra=[point('Universidade Federal do Rio de Janeiro',rio,rio,
    {type:'house',osm_value:'university',lat:-22.86,lon:-43.23})];
  assert.equal((await places.resolve('UFRJ','to')).lat,-22.86);
  const france={countrycode:'FR',country:'France',lat:48.85,lon:2.35};
  remote=[point('Paris','Paris','Île-de-France',france),
    point('Paris','Paris','Île-de-France',{...france,type:'city'})];
  assert.equal((await top('Paris')).kind,'cidade');
  offline=true;
  assert.equal((await places.resolve('Boa Esperança do Norte, MT','to')).uf,'MT');
  assert.equal((await places.resolve('Nova Friburgo/RJ','to')).kind,'cidade');
  assert.equal(await places.resolve('nova frib','to'),undefined,'prefixo virou destino automático');
  assert.equal((await places.resolve('iesp','to')).city,rio);
  assert.equal((await places.resolve('USP','to')).city,sp);
  console.log('OK · municípios, siglas, unidades, ambiguidade, tradução, falha de serviço e histórico antigo.');
})().catch(e=>{console.error(e);process.exitCode=1;});
