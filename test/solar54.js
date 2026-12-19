/* Regressões de geometria solar, relógio UTC, percurso e condições de ofuscamento. */
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const Solar = Function(readFileSync(require.resolve('../src/solar.js'),'utf8')+'\nreturn Solar;')();
const near = (value,expected,epsilon) => assert(Number.isFinite(value) && Math.abs(value-expected)<epsilon,
  value+' fora da tolerância em torno de '+expected);
const MIN=60000, H=3600000;
// Exemplo de referência NREL SPA, 17/10/2003 às 12:30:30 UTC-7.
// Elevação geométrica sem o termo de refração atmosférica.
const nrel=Solar.position(39.742476,-105.1786,Date.UTC(2003,9,17,19,30,30));
near(nrel.azimuth,194.34024,0.02);
near(nrel.elevation,39.87205,0.02);
assert.equal(nrel.rising,false);
assert.equal(Solar.position(91,0,0),null);
assert.equal(Solar.position(0,180,Infinity),null);
assert.equal(Solar.at(null,0),null);
assert.equal(Solar.day(0,181,0),null);
assert.equal(Solar.position(90,0,0).azimuth,null);
// Auditoria de 24 percursos em 19/12/2026. Primeiro minuto UTC do dia da
// longitude local que já está do outro lado de cada limiar. São referências
// numéricas calculadas separadamente, sem observações do horizonte real.
const cases=[
  [-1.4558, -48.5039, 545, 1278], // Belém
  [-1.2973, -47.925, 543, 1275], // Castanhal
  [42.3314, -83.0458, 777, 1322], // Detroit
  [42.3174, -83.0268, 777, 1322], // Windsor
  [38.8786, -6.9703, 462, 1029], // Badajoz
  [38.881, -7.163, 463, 1030], // Elvas
  [1.29, 103.852, -59, 664], // Singapura
  [1.465, 103.757, -59, 664], // Johor Bahru
  [-26.2041, 28.0473, 192, 1019], // Joanesburgo
  [-25.7479, 28.2293, 192, 1017], // Pretória
  [-33.8688, 151.2093, -320, 545], // Sydney
  [-33.753, 150.695, -317, 547], // Penrith
  [-77.8463, 166.6682, null, null], // McMurdo
  [-77.8499, 166.7681, null, null], // Base Scott
  [-8.0476, -34.877, 479, 1235], // Recife
  [-8.008, -34.855, 479, 1235], // Olinda
  [-15.7942, -47.8822, 517, 1301], // Brasília
  [-16.252, -47.951, 516, 1302], // Luziânia
  [-23.55052, -46.63331, 496, 1312], // São Paulo
  [-23.9608, -46.3336, 494, 1312], // Santos
  [-25.429, -49.271, 503, 1327], // Curitiba
  [-25.478, -48.834, 501, 1325], // Morretes
  [-25.5478, -54.5882, 524, 1348], // Foz do Iguaçu
  [-25.516, -54.616, 524, 1348], // Ciudad del Este
  [-34.6037, -58.3816, 517, 1386], // Buenos Aires
  [-34.9215, -57.9545, 514, 1385], // La Plata
  [47.6062, -122.3321, 954, 1460], // Seattle
  [47.2529, -122.4443, 953, 1462], // Tacoma
  [20.6597, -103.3496, 805, 1458], // Guadalajara
  [20.293, -103.192, 803, 1458], // Chapala
  [48.583, 7.745, 438, 935], // Estrasburgo
  [48.573, 7.814, 438, 935], // Kehl
  [59.9139, 10.7522, 497, 852], // Oslo
  [59.744, 10.204, 498, 856], // Drammen
  [35.6812, 139.7671, -134, 451], // Tóquio
  [35.4437, 139.638, -134, 452], // Yokohama
  [27.7172, 85.324, 64, 688], // Catmandu
  [27.672, 85.429, 64, 688], // Bhaktapur
  [33.5731, -7.5898, 450, 1046], // Casablanca
  [33.686, -7.383, 450, 1045], // Mohammedia
  [-1.2864, 36.8172, 204, 936], // Nairóbi
  [-1.033, 37.069, 204, 935], // Thika
  [-36.8485, 174.7633, -422, 459], // Auckland
  [-37.065, 174.944, -424, 459], // Papakura
  [-17.776, 177.435, -388, 404], // Nadi
  [-17.617, 177.45, -388, 403], // Lautoka
  [-77.8463, 166.6682, null, null], // McMurdo
  [-89.999, 0, null, null], // Polo Sul
];
const epoch=Date.UTC(2026,11,19);
for(const [lat,lon,rise,set] of cases){
  const d=Solar.day(lat,lon,epoch+12*H-lon*4*MIN);
  if(rise===null){
    assert.equal(d.polar,'day');
    assert.equal(d.sunrise,null);
    assert.equal(d.sunset,null);
    continue;
  }
  assert.equal(d.polar,null);
  assert.equal(Math.ceil((d.sunrise-epoch)/MIN),rise);
  assert.equal(Math.ceil((d.sunset-epoch)/MIN),set);
  for(const [t,morning] of [[d.sunrise,true],[d.sunset,false]]){
    assert.equal(Solar.position(lat,lon,t-1000).night,morning);
    assert.equal(Solar.position(lat,lon,t+1000).night,!morning);
  }
}
assert.equal(Solar.day(80,0,epoch).polar,'night');
assert.equal(Solar.day(-90,30,Date.UTC(2026,5,21)).polar,'night');
assert.equal(Solar.day(89,120,Date.UTC(2026,5,21)).polar,'day');
assert(Solar.day(69.65,18.95,epoch).events.some(e=>e.kind==='civilDawn'));
const equinox=Date.UTC(2026,2,20,12);
const d=Solar.day(0,0,equinox);
assert.deepEqual(d.events.map(e=>e.kind),[
  'astronomicalDawn','nauticalDawn','civilDawn','sunrise','sunset','civilDusk','nauticalDusk','astronomicalDusk'
]);
for(const [i,phase] of ['astronomical','nautical','civil','day','civil','nautical','astronomical','night'].entries()){
  assert.equal(Solar.position(0,0,d.events[i].t+1000).phase,phase);
}
// Direção e incerteza meteorológica.
const east={lat:0,lon:0,piece:[[-0.01,0],[0.01,0]]};
const west={...east,piece:east.piece.slice().reverse()};
const fair={sky:0,vis:10000,pop:0};
const am=d.sunrise+24*MIN, pm=d.sunset-24*MIN;
assert(Solar.at(east,am,fair).glare);
assert(Solar.at(west,pm,{},'CLEAR').glare);
assert(!Solar.at(east,am).glare);
assert(!Solar.at(east,am,fair,'CLOUDY').glare);
assert(!Solar.at(east,pm,fair).aligned);
assert(!Solar.at(west,am,fair).glare);
assert(!Solar.at(east,d.sunrise+MIN,fair).glare);
assert(!Solar.at({...east,roadInfo:{tunnel:true}},am,fair).glare);
for(const change of [{sky:3},{per:{gfs:{code:61}}},{fog:true},{lowVis:true},{vis:1000},{thunder:true},{pop:0.4}]){
  assert(!Solar.at(east,am,{...fair,...change}).glare);
}
assert.equal(Solar.bearing({...east,piece:[[0,0],[0,0]]}),null);
assert.equal(Solar.bearing({...east,piece:[[-0.01,0],[0,0],[0,0.01]]}),null);
near(Solar.bearing({lat:0,lon:180,piece:[[179.98,0],[-179.98,0]]}),90,0.0001);
// A rota dobra para o norte entre amostras. Na hora da transição o veículo
// ainda está no eixo leste-oeste. Testar o instante e a distância, não só o nome.
const samples=[{lat:0,lon:0,dist:0,t:0},{lat:1,lon:1,dist:220000,t:7200}];
const pts=[{t:d.sunrise-30*MIN},{t:d.sunrise+90*MIN}];
const route={coords:[[0,0],[1,0],[1,1]],cumDist:[0,110000,220000],cumDur:[0,3600,7200]};
const sunrise=r=>Solar.transitions(samples,pts,0,r).find(e=>e.kind==='sunrise');
const event=sunrise(route);
assert.equal(event.lat,0);
near(event.km,event.lon*110,0.001);
near(event.t-pts[0].t,event.lon*H,1);
near(Solar.position(event.lat,event.lon,event.t).elevation,-0.833,0.001);
assert.equal(event.i,0);
assert.deepEqual(Solar.transitions(samples,pts,1,route),[]);
assert.deepEqual(Solar.transitions(samples,[{...pts[0],past:true},pts[1]],0,route),[]);
near(sunrise(null).lat,sunrise(null).lon,1e-8);
const liveTiming={t:300,d:10000,ratio:1.1,
  profile:{cumDist:[0,22000,110000,231000],cumDur:[0,1800,3300,6900]}};
const adjusted=sunrise({...route,liveTiming});
near(adjusted.km,10+(adjusted.t-pts[0].t-300000)/1800000*20,0.001);
assert(adjusted.km<event.km);
const dateline=Solar.transitions([{lat:0,lon:179,dist:0},{lat:0,lon:-179,dist:222000}],
  [{t:equinox+5*H},{t:equinox+7*H}]);
assert.equal(dateline.length,3);
assert.equal(dateline.at(-1).kind,'sunrise');
assert(dateline.every(x=>Math.abs(x.lon)>179));
console.log('OK · 48 pontos, NREL, crepúsculos, regiões polares, antimeridiano, ofuscamento e tempo da rota ao vivo.');
// Verificação de sombra com o perfil realmente amostrado a leste.
{
  const s={...east,dist:0,alt:1500};
  const route={coords:[[0,0],[2000/111195,0]],cumDist:[0,2000],dist:2000};
  const r=h=>({src:'terreno',fine:{z:12},sourceProfile:{raw:h,treated:[...h],cuts:[],step:100}});
  const terrain=f=>r(Array.from({length:21},(_,i)=>1500+f(i)));
  const ridge=terrain(i=>i*10);
  const time=d.sunrise+14*MIN;
  const sun=(relief,path=route,point=s)=>Solar.at(point,time,fair,null,relief,path);
  assert.equal(sun(terrain(()=>0)).glare,true);
  assert.equal(sun(ridge).glare,false);
  assert.equal(sun(ridge).shade.points,2);
  assert(sun(ridge).shade.angle>sun(ridge).elevation);
  assert(sun(ridge).shade.distance>=500);
  assert.equal(sun(ridge).night,sun(null).night);
  assert.equal(sun(ridge).elevation,sun(null).elevation);
  assert.equal(sun(terrain(i=>i===10 ? 300 : 0)).glare,true);
  assert.equal(sun(ridge,{...route,coords:[[0,0],[0,0.018]]}).glare,true);
  assert.equal(sun(ridge,{...route,coords:[[0,0],[-0.018,0]]}).glare,true);
  assert.equal(sun(ridge,route,{...s,roadInfo:{bridge:true}}).shade,null);
  assert.equal(sun({...ridge,fine:{z:9}}).shade,null);
  assert.equal(sun({...ridge,fine:null}).shade,null);
  assert.equal(sun({...ridge,src:'demo'}).shade,null);
  assert.equal(sun({...ridge,src:'om',fine:null}).shade.points,2);
  assert.equal(sun(ridge,{...route,dist:2005}).shade,null);
  const cut=terrain(i=>i*10);
  cut.sourceProfile.cuts.push({a:1,b:20});
  assert.equal(sun(cut).glare,true);
  const gap=terrain(i=>i*10);
  gap.sourceProfile.raw[0]=null;
  assert.equal(sun(gap).glare,true);
  const filled=terrain(i=>i*10);
  for(let i=1;i<=20;i+=2) filled.sourceProfile.raw[i]=null;
  assert.equal(sun(filled).glare,true);
  console.log('OK · sombra possível só com cotas vizinhas no rumo solar. Sem ajuste por altitude absoluta.');
}
