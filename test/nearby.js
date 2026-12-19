/* Regressões de horário, terreno, fonte e interface com relógio controlado. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const read = name=>fs.readFileSync(path.join(__dirname,'../src',name),'utf8');
const core = read('app.1.js');
const minute = 60000, now = Date.parse('2026-12-19T09:15:00Z');
const profile = [{d:2000,t:300,lat:-25.53,lon:-49.16,h:900,serra:false}];
const record = {id:'SBCT',kind:'METAR',lat:-25.53,lon:-49.17,alt:914,
  observed_at:'2026-12-19T09:00:00Z',metres:800,bound:'',fog:true,fog_type:'FG',mist:false};
const snapshot = {schema:1,source:'NOAA-AWC',generated_at:'2026-12-19T09:12:00Z',stations:[record]};
const tick = ()=>new Promise(resolve=>setImmediate(resolve));
function app(snapshotFn){
  const state = {now, calls:[], refresh:[], active:false, fix:true, paused:false};
  const S = {trip:{dep:now,arr:now+60*minute,k:1},samples:[{dist:0}],extra:{relief:{pts:profile}}};
  const Live = {on:()=>state.active,hasFix:()=>state.fix,etaPaused:()=>state.paused};
  const attrs = {};
  const opt = {checked:false, addEventListener:(_,fn)=>{attrs.change=fn;}};
  const output = {hidden:true,textContent:''};
  const document = {querySelector:id=>id==='#pref-visibility'?opt:output,addEventListener:()=>{}};
  const getJSON = async url=>{
    state.calls.push(url);
    return url.includes('currents') ? {features:[{properties:{
      station:'SBCT',lat:-25.53,lon:-49.17,utc_valid:record.observed_at,
      raw:'SBCT 190900Z VRB02KT 9999 VCFG BKN004 10/10 Q1010'
    }}]} : {features:[{id:'SBCT',properties:{elevation:914}}]};
  };
  const loader = {get:async(name,options)=>{
    assert.equal(name,'visibility');
    state.refresh.push(options.signal);
    return snapshotFn ? snapshotFn() : snapshot;
  }};
  const {Visibility,Nearby} = new Function('S','document','getJSON','Prefs','Date','setTimeout','clearTimeout','Live','Snapshots',
    core.slice(core.indexOf('const MIN ='),core.indexOf('const measureCtx')) +
    read('nearby.js') + read('visibility.js') + '\nreturn {Visibility,Nearby};')(S,document,getJSON,
    {get:()=>({}),set:()=>{}},class Clock extends Date { static now(){return state.now;} },
    (fn,ms)=>{state.timer = fn; state.delay = ms; return 1;},()=>{state.timer=null;},Live,loader);
  return {S, output, state, Visibility, Nearby, enable:value=>{opt.checked=value; attrs.change();}};
}

async function run(){
  const {Nearby,Visibility,state,output,enable,S} = app();
  let rows = Nearby.decode(snapshot,now);
  assert.equal(rows.length,1);
  for(const changed of [{stations:[record,record]}, {source:'other'}, {schema:2}, {generated_at:'2026-12-19T09:16:00Z'},
      {generated_at:'2026-12-19T08:12:00Z'}, {stations:[]}, {stations:null}]){
    assert.deepEqual(Nearby.decode({...snapshot,...changed},now),[]);
  }
  for(const changed of [{id:'?ABC'},{lat:90},{lon:-115},{alt:null},{observed_at:'2026-12-19T09:13:00Z'},
      {kind:'TAF'},{observed_at:'2026-12-19T09:00:00'},{metres:-1},{metres:null},{bound:'min'},{fog:0}]){
    assert.deepEqual(Nearby.decode({...snapshot,stations:[{...record,...changed}]},now),[]);
  }
  const at = (points,start=0) => Nearby.applicable(points,S.trip,start,now);
  const match = (points,age=15) => Nearby.nearby([{...rows[0],time:now-age*minute}],at(points),now);
  assert.equal(match(profile).length,1);
  assert.equal(at(profile,2001).length,0);
  assert.equal(match(profile,56).length,0,'A estação já estaria vencida na passagem');
  const point = profile[0];
  const hill = [{...point,serra:true}];
  assert.equal(match(hill,25).length,1);
  assert.equal(match(hill,26).length,0);
  assert.equal(match([{...point,h:845}]).length,1);
  assert.equal(match([{...point,h:845,serra:true}]).length,0);
  assert.equal(match([{...point,lon:-49.13}]).length,1);
  assert.equal(match([{...point,lon:-49.13,serra:true}]).length,0);
  assert.equal(match([{...point,lon:-49.10}]).length,0);
  assert.equal(match([{...point,h:null}]).length,0);
  assert.equal(match([{...point,h:804},{...point,h:910,d:3000,lon:-49.155}]).length,0,
    'Sem trocar o ponto mais próximo por outro onde o desnível é menor');
  const valley = [{...point,h:960,d:1400,t:-120},point,{...point,h:960,d:2600,t:600}];
  assert.equal(at(valley)[0].steep,true);
  assert.equal(match(valley,26).length,0);
  assert.equal(state.refresh.length,0);
  enable(true); await tick();
  assert.equal(state.refresh.length,1);
  assert.equal(state.calls.length,0,'Não duplicar a estação da fonte primária');
  assert.match(output.textContent,/NOAA\/AWC.*SBCT.*desnível de 14 m.*há 15 min.*nevoeiro.*800 m/);
  assert.equal(output.hidden,false);
  assert.match(Visibility.mini(), /SBCT.*800 m no aeroporto há 15 min.*NOAA/);
  state.active = true; state.fix = false;
  Visibility.sync();
  assert.match(output.textContent,/pausada/);
  assert.doesNotMatch(output.textContent,/800 m/);
  assert.equal(Visibility.mini(), '');
  state.fix = true; state.paused = true;
  Visibility.sync();
  assert.match(output.textContent,/pausada/);
  state.paused = false; Visibility.sync();
  assert.match(output.textContent,/SBCT/);
  S.liveDistance=2001; Visibility.sync();
  assert.doesNotMatch(output.textContent,/SBCT/);
  S.liveDistance=0; Visibility.sync();
  state.now = now+46*minute;
  state.timer();
  assert.doesNotMatch(output.textContent,/SBCT/);
  const shallow=app(()=>({...snapshot,stations:[{...record,metres:8000,fog_type:'MIFG'}]}));
  shallow.enable(true); await tick();
  assert.match(shallow.Visibility.mini(),/nevoeiro raso/);
  assert.match(shallow.output.textContent,/raso na estação.*8,0 km/);
  const alt=app(()=>{throw new Error('indisponível');});
  alt.enable(true); await tick();
  assert.equal(alt.state.calls.length,2);
  assert.ok(alt.state.calls.every(url=>!url.includes(String(point.lat))));
  assert.match(alt.output.textContent,/IEM.*pelo menos 10 km/);
  assert.doesNotMatch(alt.output.textContent,/nevoeiro observado/);

  const stamp = Date.parse(record.observed_at)/1000;
  const us = ['K1AB','US',37.6254,-120.9549,25,stamp,'SPECI',403,'below','FG',false];
  const mixed = {...snapshot,international:[us]};
  assert.deepEqual(Nearby.decode(mixed,now).map(o=>o.country),['BR','US']);
  for(const [index, invalid] of [[0,'1234'],[1,'BR'],[1,'USA'],[2,91],[3,-181],[4,9999],[5,now],
                                 [5,stamp-3600],[6,'TAF'],[7,null],[8,'min'],[9,'VCFG'],[10,1]]){
    const invalidRow = us.slice(); invalidRow[index]=invalid;
    assert.equal(Nearby.decode({...snapshot,international:[invalidRow]},now).length,1);
  }
  const routeUS = app(()=>mixed);
  routeUS.S.extra.relief.pts=[{...point,lat:us[2],lon:us[3],h:30}];
  assert.deepEqual(routeUS.Visibility.matches(),[]);
  routeUS.enable(true); await tick();
  assert.match(routeUS.output.textContent,/K1AB.*menos de 403 m/);
  assert.match(routeUS.Visibility.mini(),/menos de 403 m/);
  assert.equal(routeUS.Visibility.matches()[0].country,'US');
  routeUS.state.active=true; routeUS.state.fix=false;
  assert.deepEqual(routeUS.Visibility.matches(),[]);
  const elsewhere = app(()=>snapshot);
  elsewhere.S.extra.relief.pts=routeUS.S.extra.relief.pts;
  elsewhere.enable(true); await tick();
  assert.equal(elsewhere.state.calls.length,0,'Fora do Brasil não pedir dados IEM brasileiros');
  assert.match(elsewhere.output.textContent,/Sem observações disponíveis/);
  const clear = [...us]; clear.splice(7,3,16093,'atleast','');
  const [high] = Nearby.decode({...snapshot,stations:[],international:[clear]},now);
  assert.match(Visibility.describe({...high,distance:0,km:0,delta:0},now),/pelo menos 16.093 m/);
  const dateLine = {...rows[0],country:'FJ',lat:-17,lon:179.999};
  assert.equal(Nearby.nearby([dateLine],[{...point,lat:-17,lon:-179.999}],now).length,1);
  let complete;
  const pending=app(()=>new Promise(resolve=>{complete=resolve;}));
  pending.enable(true); pending.enable(false);
  assert.equal(pending.state.refresh[0].aborted,true);
  complete(snapshot); await tick();
  assert.equal(pending.output.hidden,true);
  assert.equal(pending.state.calls.length,0);
  console.log('OK · METAR/SPECI, idade na passagem, serra, vale, GPS, contingência e cancelamento.');
}
run().catch(e=>{console.error(e);process.exitCode=1;});
