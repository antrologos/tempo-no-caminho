// Código de navegação efetivo. A entrada do acervo é só JSON, nunca código.
// Sem navegador, GPS, chaves, rede ou informações de usuários.
'use strict';
const fs = require('node:fs'), path = require('node:path');
const read = id => fs.readFileSync(path.join(__dirname, '../src/app.' + id + '.js'), 'utf8');
const main = read('1'), live = read('3');
function code(src, start, end) {
  const i = src.indexOf(start), j = end ? src.indexOf(end, i) : src.length;
  if (i < 0 || j <= i) throw Error('Rever o adaptador de navegação em ' + start);
  return src.slice(i, j);
}
const min = 60000;
const point = require('./point_guide.cjs');
const create = new Function('Date', [
  '"use strict";', code(main,'const MIN','const measureCtx'), code(main,'const MODELS','const API ='),
  code(main,'function valueAt('), 'const API = {}; let S;',
  read('1b'), read('1d'), code(read('2'),'const visText =','\n'),
  'return '+evaluate.toString()
].join('\n'));

// Um ponto por cálculo. As estações de uma rota podem distar centenas
// de km. Não tratá-las como vizinhas imediatas na malha do modelo.
function evaluate(row) {
  const t0 = row.at, n = 3, wx = emptyWx();
  wx.list = MODELS;
  for(const {id} of MODELS){
    const x = row.core[id] || {};
    const data = {precipitation:[[x.prev, x.mm, x.next]]};
    for(const key of ['weather_code','temperature_2m','wind_gusts_10m','wind_speed_10m','visibility','cape'])
      data[key] = [[x.start?.[key] ?? null, x[key] ?? null, null]];
    wx.models[id] = {t0,n,data};
  }
  wx.ens.list = ENS;
  for(const {id} of ENS){
    const a = row.ens['ensemble_'+id] || [];
    wx.ens.data[id] = {t0,n,m:a.length, rows:[a.map(v=>[null,v,null])]};
  }
  S = {demo:true,mode:'car',slack:0,samples:[{t:0,dist:0,w:0}],route:{dur:0},wx};
  const p = computeTrip(t0).pts[0];
  if(p.from !== t0 || p.to !== t0 + HOUR || p.src === 'g' || Calib.active())
    throw Error('Fonte, relógio ou calibração divergente');
  return {risks:p.risks, chance:p.popApp, complete:p.popApp != null && p.n === MODELS.length &&
    MODELS.every(m=>openCodes.has(p.per[m.id].code))};
}

// Mesmo temporizador e mesma função de áudio do app. O oscilador aqui
// conta ativações em memória. Nunca inferir um toque a partir do texto.
const panel = new Function('S','Short','audio',[
  '"use strict"; const MIN=60000,HOUR=60*MIN, sounded=new Map(), notes={},',
  'Traf={at:()=>0}, minText=String, perto=(_,i)=>"@"+i+"@";',
  code(live,'  function signal(','  function snap(lon'),
  code(live,'  function warnings(pts','  function offPlan(now)'),
  'return (pts,first,now)=>warnings(pts,first,now,true);'
].join('\n'));

function monitor(size, short={alerts:()=>[]}) {
  let calls=0;
  const run=panel({samples:Array.from({length:size},()=>({}))},short,{
    state:'running',currentTime:0,
    createOscillator(){return {frequency:{},connect(){},start(){calls++},stop(){}};},
    createGain(){return {gain:{setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){}};}
  });
  return (...args)=>{
    const before=calls, {alerts,visible}=run(...args);
    return {tones:calls-before, lines:alerts.slice(0,visible)};
  };
}

function replay(trip, estimates) {
  // Um ponto vazio separa estações distantes. Só o painel as vê em conjunto.
  const length=2*trip.length-1, all=monitor(length);
  const stops=trip.map((stop,i)=>({...stop,i:2*i, rainOnly:monitor(1),
    result:{visual:null,audio:null,thunder:null,tones:0,withdrawn:false,changed:0,updates:0}}));
  let total=0;
  for(let now=stops[0].at; now<=stops.at(-1).at; now+=10*min){
    const active=stops.filter(stop=>stop.at>=now);
    const pts=Array.from({length},()=>({risks:[]}));
    for(const stop of active){
      const id=stop.ids.findLast(id=>estimates[id].decision<=now);
      if(id==null) continue;
      const frame=estimates[id];
      pts[stop.i]={t:stop.at, risks:frame.risks};
      if(!frame.complete) continue;
      const r=stop.result, rain=frame.risks.filter(x=>x.kind==='rain');
      const level=rain[0]?.level??0;
      if(r.last_id!==id && r.last_id!=null) {
        r.updates++;
        if(level!==r.last_level) r.changed++;
      }
      if(now===stops[0].at) r.departure=level;
      if(now===stop.at) {
        r.arrival=level;
        r.chance=frame.chance;
      }
      r.last_level=level; r.last_id=id;
      const outcome=stop.rainOnly([{t:stop.at,risks:rain}],0,now);
      if(outcome.tones) {
        r.tones+=outcome.tones;
        r.audio??=(stop.at-now)/min;
      }
    }
    const view=all(pts,active[0].i,now);
    total+=view.tones;
    for(const {at,i,result:r} of active){
      const thunder=pts[i].risks.find(x=>x.kind==='thunder');
      if(thunder && view.lines.some(s=>s.includes('@'+i+'@') && s.includes(thunder.label)))
        r.thunder??=(at-now)/min;
      const risk=pts[i].risks.find(x=>x.kind==='rain');
      if(risk && view.lines.some(s=>s.includes('@'+i+'@') && s.includes(risk.label)))
        r.visual??=(at-now)/min;
      if(now===at && r.visual!=null && r.arrival===0) r.withdrawn=true;
    }
  }
  return {total,stops:stops.map(s=>s.result)};
}

function run({frames,trips}) {
  let decision=0;
  const evaluate=create({now:()=>decision});
  const estimates=frames.map(row=>{
    decision=row.decision;
    const p=row.core.best_match;
    const heavy=p && p.mm!=null && p.weather_code!=null ?
      point.heavyRain({rain:p.mm,code:p.weather_code,snow:p.snow}) : null;
    return {...evaluate(row),decision,heavy};
  });
  return {frames:estimates.map(x=>({heavy:x.heavy,
    level:x.complete ? (x.risks.find(r=>r.kind==='rain')?.level??0):null})),
    trips:trips.map(t=>replay(t,estimates))};
}
module.exports={run,replay,monitor};
if(require.main===module) process.stdout.write(JSON.stringify(run(JSON.parse(fs.readFileSync(0,'utf8')))));
