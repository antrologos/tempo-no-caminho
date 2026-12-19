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
  const state = {now, calls:[], refresh:[], active:false, fix:true, paused:false, batches:[], events:{}};
  const S = {trip:{dep:now,arr:now+60*minute,k:1},samples:[{dist:0}],extra:{relief:{pts:profile}}};
  const Live = {on:()=>state.active,hasFix:()=>state.fix,etaPaused:()=>state.paused};
  const attrs = {};
  const opt = {checked:false, addEventListener:(_,fn)=>{attrs.change=fn;}};
  const output = {hidden:true,textContent:''};
  const document = {querySelector:id=>id==='#pref-visibility'?opt:output,addEventListener:()=>{}};
  const window = {addEventListener:(event,fn)=>{state.events[event]=fn;}};
  const fetch = async (url,options)=>{
    state.batches.push({url,options});
    if(!state.world) throw new Error('sem rede');
    return {ok:true,headers:{get:()=>null},text:async()=>state.world};
  };
  const getJSON = async url=>{
    state.calls.push(url);
    if(state.fail) throw new Error('sem rede');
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
  const {Visibility,Nearby} = new Function('S','document','getJSON','Prefs','Date','setTimeout','clearTimeout','Live','Snapshots','fetch','window',
    core.slice(core.indexOf('const MIN ='),core.indexOf('const measureCtx')) +
    read('vendor/tz.js') + '\n' + read('vendor/zones.js') + '\n' +
    read('nearby.js') + read('visibility.js') + '\nreturn {Visibility,Nearby};')(S,document,getJSON,
    {get:()=>({}),set:()=>{}},class Clock extends Date { static now(){return state.now;} },
    (fn,ms)=>{state.timer = fn; state.delay = ms; return 1;},()=>{state.timer=null;},Live,loader,fetch,window);
  return {S, document, output, state, Visibility, Nearby, enable:value=>{opt.checked=value; attrs.change();}};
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
  assert.equal(elsewhere.state.batches.length,1);
  const file = '#DEBUG: Time Zone -> UTC\nstation\tvalid\tlon\tlat\televation\tmetar\n';
  const row = '1AB\t2026-12-19 09:08\t-120.9549\t37.6254\t25.00\tK1AB 190908Z AUTO 27005KT M1/4SM FG BKN002';
  const one = (line,at=now)=>Visibility.decodeWorld(file+line,at)[0];
  assert.equal(one(row).id,'K1AB');
  assert.equal(one(row).bound,'below');
  assert.equal(one(row).metres,403);
  assert.equal(one(row).fog,true);
  assert.equal(one(row.replace('M1/4SM FG','1 1/2SM BR')).metres,2414);
  assert.equal(one(row.replace('M1/4SM FG','P6SM')).bound,'above');
  assert.equal(one(row.replace('M1/4SM FG','P6SM')).metres,9656);
  assert.equal(one(row.replace('M1/4SM FG','10SM')).bound,'atleast');
  assert.equal(one(row.replace('M1/4SM FG','9999 VCFG RMK FG')).fog,false);
  assert.equal(one(row.replace('M1/4SM FG','0000 FZFG')).fogType,'FZFG');
  for(const bad of ['0SM','1/0SM','2/2SM','M2 1/2SM','2 3SM','72SM','1/2SMX','ABC'])
    assert.equal(one(row.replace('M1/4SM',bad)),undefined,bad);
  for(const bad of [['K1AB','P1AB'],['K1AB','K1AC'],['190908','180908'],['25.00',''],['25.00','M'],
       ['37.6254','92'],['-120.9549','-181'],['-120.9549',''],['09:08','09:80'],['FG','FG RMK VISNO']])
    assert.equal(one(row.replace(...bad)),undefined,bad.join(' '));
  assert.equal(one(row,now-8*minute),undefined);
  assert.equal(one(row,now+54*minute),undefined);
  assert.deepEqual(Visibility.decodeWorld('ERROR\n'+row,now),[]);
  assert.equal(one(row+'\n'+row.replace('M1/4SM FG','9999')),undefined);
  assert.equal(one(row+'\n'+row.replace('K1AB','COR K1AB').replace('M1/4SM FG','9999')).metres,10000);
  assert.equal(one(row+'\n'+row.replace('190908','190903').replace('09:08','09:03').replace('M1/4SM FG','9999')).metres,403);
  const relay = 'SBCT\t2026-12-19 09:00\t-49.17\t-25.53\t914\tSBCT 190900Z 02002KT 0600 BR';
  assert.equal(one(relay).mist,true);
  const neighbour = app(()=>null);
  neighbour.S.extra.relief.pts=[{...point,lat:-34.82,lon:-58.5358,h:20}];
  neighbour.state.world=file+'SAEZ\t2026-12-19 09:00\t-58.5358\t-34.8222\t20.00\tSAEZ 190900Z 12009KT CAVOK';
  neighbour.enable(true); await tick();
  assert.equal(neighbour.state.calls.length,0,'Ezeiza está no retângulo, mas não é Brasil');
  assert.match(neighbour.output.textContent,/SAEZ.*pelo menos 10 km/);

  // Retomada após falha da rede. Nem a URL nem os cabeçalhos contêm o trajeto.
  elsewhere.state.world = file+row;
  elsewhere.state.events.online(); await tick();
  const query = elsewhere.state.batches.at(-1);
  assert.equal(query.url,'https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?data=metar&hours=1&latlon=yes&elev=yes&format=tdf&tz=UTC&report_type=3&report_type=4');
  assert.equal(query.options.referrerPolicy,'no-referrer');
  assert.equal(query.options.credentials,'omit');
  assert.match(elsewhere.output.textContent,/IEM.*K1AB.*menos de 403 m/);
  // O planejador aberto, sem GPS, deve consultar novamente o cache e
  // descartar os vencidos, sem repetir a carga mundial a cada 10 minutos.
  elsewhere.S.extra.relief.pts[0].t=15*60;
  elsewhere.state.now += 10*minute;
  elsewhere.state.timer(); await tick();
  assert.equal(elsewhere.state.refresh.length,3);
  assert.equal(elsewhere.state.batches.length,2);
  assert.match(elsewhere.output.textContent,/K1AB/);
  elsewhere.S.extra.relief.pts[0].t=55*60;
  elsewhere.state.now = now+55*minute;
  elsewhere.state.timer(); await tick();
  assert.doesNotMatch(elsewhere.output.textContent,/K1AB/);
  assert.equal(elsewhere.state.batches.length,2);
  elsewhere.S.trip.arr += 30*minute;
  elsewhere.S.extra.relief.pts[0].t=65*60;
  elsewhere.state.now = now+65*minute;
  elsewhere.state.world=file+row.replace('09:08','10:08').replace('190908','191008');
  elsewhere.state.timer(); await tick();
  assert.equal(elsewhere.state.batches.length,3);
  assert.match(elsewhere.output.textContent,/K1AB.*menos de 403 m/);

  // Atrasos, revisões, empates entre as duas fontes e interrupções.
  const stale = app(()=>({...snapshot,generated_at:'2026-12-19T09:02:00Z'}));
  stale.enable(true); await tick();
  assert.equal(stale.state.calls.length,2);
  assert.equal(stale.Visibility.matches().length,1);
  assert.match(stale.output.textContent,/NOAA\/AWC.*800 m/);
  const older = app(()=>({...snapshot,generated_at:'2026-12-19T09:02:00Z',
      stations:[{...record,observed_at:'2026-12-19T08:55:00Z'}]}));
  older.enable(true); await tick();
  assert.match(older.output.textContent,/IEM.*pelo menos 10 km/);
  older.state.fail = true;
  older.state.events.online(); await tick();
  assert.match(older.output.textContent,/IEM.*pelo menos 10 km/);
  older.document.hidden=true;
  older.Visibility.sync();
  assert.equal(older.output.hidden,true);
  assert.deepEqual(older.Visibility.matches(),[]);
  const later = app();
  later.S.trip.dep = now+65*minute;
  later.enable(true); await tick();
  assert.equal(later.state.refresh.length,0);
  assert.equal(later.state.delay,5*minute);
  later.state.now += 10*minute;
  later.state.timer(); await tick();
  assert.equal(later.state.refresh.length,1);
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
