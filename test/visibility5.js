/* Regressões sem rede. O perfil usa a mesma geometria e classificação da página. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const read = file => fs.readFileSync(path.join(__dirname, '../src', file), 'utf8');
const core = read('app.1.js'), screen = read('app.2.js');
const S = {};
const {applyRelief, reliefFine, Terrain, classifyProbes, alongByDist, pointAtDist, sampleRoute, hav, routeInterval} =
  new Function('S', 'API', core.slice(core.indexOf('const MIN ='), core.indexOf('const measureCtx')) +
    core.slice(core.indexOf('function pointAt('), core.indexOf('/* rodovias para a faixa')) +
    read('app.1c.js') + '\nreturn {applyRelief, reliefFine, Terrain, classifyProbes, alongByDist, pointAtDist, sampleRoute, hav, routeInterval};')(S, {});
async function check(){
  for(const sign of [1,-1]){
    const cross = {coords:[[179.99*sign,-16],[-179.99*sign,-16]],dur:600,dist:2200,
      cumDist:[0,2200],cumDur:[0,600],roads:[]};
    for(const sample of [...sampleRoute(cross), ...alongByDist(cross,11), pointAtDist(cross,1100)]){
      assert.ok(Math.abs(sample.lon)>=179.989 && Math.abs(sample.lon)<=180,'Salto no meridiano de 180°: '+sample.lon);
    }
    assert.equal(pointAtDist(cross,1100).brg,sign*90);
  }
  const route = S.route = {coords: [[0, 0], [0, 1.1]], dist: 120000, dur: 4200, cumDist: [0, 120000], cumDur: [0, 4200], roads: []};
  const pts = alongByDist(route, 2401);
  for(const start of [true, false]){
    const raw = pts.map(p => 700 + .08 * Math.min(2000, Math.max(0, (start ? p.d : route.dist - p.d) - 3900)));
    Terrain.profile = async () => ({pts, raw, z:12, tiles:10, step:50, how:'png'});
    S.samples = sampleRoute(route);
    const profile = await reliefFine(route);
    applyRelief(profile);
    assert.equal(profile.serras.length, 1);
    assert.equal(S.samples.at(start ? 0 : -1).serra?.gross, 160, 'serra na extremidade do trajeto');
    assert.equal(profile.sourceProfile.raw.length, 2401);
    assert.equal(profile.sourceProfile.coverage, 1);
  }
  const probe = [{lat:-23, lon:-46, brg:0, i:0}];
  const classify = tags => classifyProbes(probe, [{geometry:[{lat:-23.0001,lon:-46},{lat:-22.9999,lon:-46}],tags}], 1)[0];
  assert.equal(classify({highway:'primary', oneway:'yes', lanes:'1'}).kind, 'unica');
  assert.equal(classify({highway:'primary', oneway:'-1'}), null, 'ignora a pista paralela no sentido contrário');
  assert.equal(classify({highway:'motorway', oneway:'no'}).kind, 'simples');
  assert.equal(classify({highway:'trunk', dual_carriageway:'yes', oneway:'yes'}).kind, 'dupla');
  assert.equal(classify({highway:'trunk', oneway:'reversible'}).kind, null);
  const bridge = classify({highway:'primary', bridge:'yes', layer:'1', surface:'gravel', lanes:'2'});
  assert.equal(bridge.bridge, true);
  assert.equal(bridge.unpaved, true);
  assert.equal(bridge.layer, 1);
  assert.equal(bridge.lanes, 2);
  const part = screen.slice(screen.indexOf('const precipName ='), screen.indexOf('function rainSummary(')) +
    'const precip = precipName(trip);\n' + screen.slice(screen.indexOf('/* relevo e tipo de pista'), screen.indexOf('/* vale sair em outro horário?'));
  const render = new Function('S','trip','routeInterval', 'const cap = s => s.charAt(0).toUpperCase() + s.slice(1), pts = trip.pts, firstIdx = trip.first || 0, ahead = pts.slice(firstIdx), notes = [], alerts = []; const kmText = m => m/1000 + " km", esc = x => x, perto = (p,i) => String(i), porVolta = x => x, clock = x => x, hhmm = clock;\n' + part + '\nreturn {notes, alerts};');
  S.extra = {road:true};
  const trip = {pts:Array.from({length:7},(_,i)=>({i, t: i*7, night:i < 2, klass:i===6 ? 3 : 0}))};
  S.samples = trip.pts.map(p => ({dist:7000*p.i, pista:'simples'}));
  let result = render(S,trip,routeInterval);
  assert.equal(result.alerts.find(a => /chuva/.test(a.text)).i,6,'chuva na chegada e noite na partida');
  trip.solid = true;
  assert.ok(render(S,trip,routeInterval).alerts.some(a => a.i===6 && /precipitação/.test(a.text)));
  trip.solid = false;
  S.samples.forEach((s,i) => {s.dist=1600*i/6; trip.pts[i].klass=3;});
  result = render(S,trip,routeInterval);
  assert.ok(!result.notes.some(n => /dupla ou de sentido único em todo/.test(n.html)));
  assert.ok(result.notes.some(n => /1.6 km/.test(n.html)));
  trip.first = 3;
  assert.ok(render(S,trip,routeInterval).alerts.every(a => a.i >= 3));
}


/* Horários sem fuso, relatórios futuros, estações altas ou remotas não são
   usados para descrever o trajeto, mesmo que a estação tenha nevoeiro. */
async function metar(){
  const fields = {station:'SBCT', name:'Curitiba', lat:-25.53, lon:-49.17,
    utc_valid:'2026-06-01T08:15:00Z', raw:'SBCT 010815Z 02006KT 0800 FG BKN004 10/10 Q1010', vsby:0.5};
  const now = Date.parse('2026-06-01T05:30:00-03:00');
  const calls = [], ui = {};
  let checked = false;
  const option = {checked:false, addEventListener:(_,fn)=>{ui.change=fn;}};
  const output = {hidden:true, textContent:''};
  const points = [{lat:-25.53,lon:-49.16,h:907,d:1000,t:60}];
  const env = {trip:{dep:now, arr:now+3600e3,k:1},samples:[{t:0}],extra:{relief:{pts:points}}};
  const stations = {features:[{id:'SBCT', properties:{elevation:914}}]};
  const getJSON = async url => {
    calls.push(url);
    return url.includes('currents') ? {features:[{properties:fields}]} : stations;
  };
  const v = new Function('S','document','getJSON','Prefs','Date','setTimeout','clearTimeout',
    core.slice(core.indexOf('const MIN ='), core.indexOf('const measureCtx')) +
      read('nearby.js') + read('visibility.js') + '\nreturn Visibility;')(env,
    {querySelector:id=>id==='#pref-visibility'?option:output,addEventListener:()=>{}},getJSON,
    {get:()=>({}),set:p=>{checked=p.visibility;}}, class Clock extends Date { static now(){return now;} },
    ()=>0,()=>{});
  const heights=v.elevations(stations), decode=p=>v.decode({...fields,...p}, heights);
  const fg=decode({});
  assert.equal(fg.metres,800); assert.equal(fg.fog,true);
  assert.equal(decode({raw:'SBCT 010815Z 02006KT 0000 FZFG'}).bound,'max');
  assert.equal(decode({raw:'SBCT 010815Z 02006KT 9999 TEMPO 0800 FG'}).fog,false);
  assert.equal(decode({raw:'SBCT 010815Z 02006KT CAVOK'}).bound,'min');
  assert.equal(decode({raw:'SBCT 010815Z 02006KT 1500 BR'}).mist,true);
  assert.equal(decode({raw:'SBCT 010815Z 02006KT 0500 +RA'}).fog,false);
  assert.equal(decode({raw:'SBCT 010815Z 02006KT 0500 +RA'}).low,true);
  assert.equal(decode({raw:'SBCT 010815Z 02006KT 1/2SM'}).metres,805);
  assert.equal(decode({raw:'',vsby:null}),null);
  assert.equal(decode({utc_valid:'2026-06-01T08:15:00'}),null);
  assert.equal(decode({station:'SBGR'}),null);
  assert.equal(v.nearby([fg],points,now).length,1);
  for(const p of [{time:now+1},{time:now-3600e3-1},{alt:1008},{lon:-49.23}]){
    assert.equal(v.nearby([{...fg,...p}],points,now).length,0);
  }
  v.sync(); assert.equal(calls.length,0);
  option.checked=true; ui.change();
  await new Promise(resolve=>setImmediate(resolve));
  assert.ok(checked);
  assert.equal(calls.length,2);
  assert.ok(calls.every(url=>!url.includes(String(points[0].lat))));
  assert.match(output.textContent,/Curitiba.*08:15 UTC.*há 15 min.*nevoeiro observado na estação.*800 m/);
  assert.equal(output.hidden,false);
  v.sync(); assert.equal(calls.length,2);
  option.checked=false; ui.change();
  assert.equal(output.hidden,true);
  assert.equal(output.textContent,'');
  assert.equal(checked,false);
  console.log('OK · Relevo, tipo de pista, alertas e visibilidade experimental.');
}
check().then(metar).catch(e=>{console.error(e);process.exitCode=1;});
