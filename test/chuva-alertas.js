/* Camadas de chuva e avisos concorrentes sem rede, áudio real ou chaves. */
'use strict';
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const read = name => fs.readFileSync(path.join(__dirname,'../src/app.'+name+'.js'),'utf8');
const base=read('1'), raw=read('3');
const run=new Function('assert',[
  fs.readFileSync(path.join(__dirname,'../src/rain-guide.js'),'utf8'),
  base.slice(base.indexOf('const MIN'),base.indexOf('const measureCtx')),
  base.slice(base.indexOf('const MODELS'),base.indexOf('const API =')),
  base.slice(base.indexOf('function valueAt(')),
  'const navigator={onLine:true}, API={}, Prefs={get:()=>({prim:"g"})};',
  'const MapCtl={credit(){}}, boxes={}, document={querySelector:s=>boxes[s]??={}},getComputedStyle=()=>({getPropertyValue:k=>k});',
  'let S, Calib, Goog, Traf, GMap;',read('1b'),read('2'),
  raw.slice(raw.indexOf('  const pausedMap'),raw.indexOf('  const note = t =>')),
  '('+check.toString()+')()'
].join('\n'));
run(assert);
function check(){
  const dep=Date.UTC(2026,2,2,10), g={th:0,vis:10000,gust:10,temp:20,rh:60,day:true};
  S={mode:'car',slack:0,route:{dur:180},samples:[0,1,2,3].map(i=>({i,t:i*60,dist:i*1000,w:60})),
    wx:emptyWx(),places:[],extra:{},demo:false,goog:{progressive:true}};
  Calib={active:()=>null,current:()=>null,thr:()=>WET};
  Goog={at:()=>({...g,pop:.8,qpf:0}),getKey:()=>true,allowed:()=>true};
  Traf={has:()=>false,at:()=>null}; GMap={failed:()=>false};
  S.trip=computeTrip(dep);
  const notes=buildVerdict(S.trip).notes.map(n=>n.html).join(' ');
  assert.doesNotMatch(notes,/sem dados de \./);
  assert.match(notes,/Completando/);
  Goog.at=i=>({...g,pop:[.8,.09,null,.05][i],qpf:[0,8,3,null][i]});
  S.trip=computeTrip(dep);
  function legend(layer,colors){
    S.layer=layer;
    renderLayers();
    assert.deepEqual(parts().map(p=>p.color),colors);
    assert.match(boxes['#layer-key'].innerHTML,/sem dado/);
    return boxes['#legend'].innerHTML;
  }
  assert.match(legend('chuva',['--r4','--r1','--none','--r1']),/80–100%/);
  assert.match(legend('volume',['--dry','--r3','--r2','--none']),/total previsto/);
  Object.assign(S.trip.pts[0],{fog:true,wind:true,thunder:true});
  assert.equal(hazards()[0].label,'Trovoada · Neblina +1');
  assert.ok(layerList().some(([layer])=>layer==='riscos'));
  S.layer='riscos';
  S.trip.pts[0].risks=[{level:2,kind:'fog'},{level:3,kind:'thunder'},{level:1,kind:'glare'}];
  S.trip.pts[3].partial=false;
  assert.deepEqual(parts().map(p=>p.color),['--a3','--a3','--a2','--dry']);
  S.trip.pts[3].partial=true;
  renderLayers();
  assert.equal(parts()[3].color,'--none');
  assert.match(boxes['#layer-key'].innerHTML,/dados parciais/);
  assert.ok(hazards().some(h=>h.label.includes('Chuva')));
  S.trip={wn:true,pts:[10,80,null,60].map((upper,i)=>({wn:true,amt:[0,1,18,null][i],data:{ranges:[[0,upper]]}}))};
  assert.ok(!layerList().some(([layer])=>layer==='riscos'));
  assert.match(legend('chuva',['--r1','--r4','--none','--r3']),/limite superior/);
  assert.match(legend('volume',['--dry','--r1','--r4','--none']),/médio/);
}
let beeps=0;
const warnings=new Function('audio',[
  'const MIN=60000,HOUR=60*MIN,sounded=new Map(),S={samples:[{},{},{}]},Traf={at:()=>0},Short={alerts:()=>[]},minText=String,perto=()=>"perto";',
  raw.slice(raw.indexOf('  function signal('),raw.indexOf('  function snap(lon')),
  raw.slice(raw.indexOf('  function warnings(pts'),raw.indexOf('  function offPlan(now)')),
  'return warnings;'
].join('\n'))({state:'running',createOscillator(){return {frequency:{},connect(){},start(){beeps++},stop(){}}},
  createGain(){return {gain:{setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){}}}});
const pts=[{t:60000,risks:[{kind:'thunder',label:'Trovoada',level:3}]},{t:120000,risks:[]},{t:31*60000,risks:[]}];
const panel=(now=0)=>warnings(pts,0,now,true);
panel(); panel(); assert.equal(beeps,1);
pts[1].risks.push({kind:'wind',label:'Vento',level:2});
assert.equal(panel().visible,2);
panel(); assert.equal(beeps,2);
pts[0].risks.push({kind:'fog',label:'Neblina',level:2});
pts[1].risks[0].level=3;
assert.match(panel().alerts[0],/Trovoada · Neblina/);
assert.equal(beeps,3);
pts[2].risks.push({kind:'heat',label:'Calor',level:3});
panel(); assert.equal(beeps,3);
panel(60000); assert.equal(beeps,4);
pts[1].risks.push({kind:'rain',label:'Chuva forte',level:3,indirect:true});
assert.ok(panel().alerts.some(s=>s.includes('Chuva forte')));
assert.equal(beeps,4);
pts[1].risks.at(-1).indirect=false;
panel(); assert.equal(beeps,5);
console.log('Camadas independentes de chuva e avisos simultâneos conferidos.');
