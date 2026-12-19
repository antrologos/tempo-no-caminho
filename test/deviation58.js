/* O mesmo detector do navegador, sem relógio ou consultas externos. */
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const source=fs.readFileSync(path.join(__dirname,'../src/deviation.js'),'utf8');
const detector=new Function('wrapLon',source+';return createDeviation;')(d=>((d+540)%360)-180);
const d=detector();
let t=0;
function point(off,x=0,{acc=7, speed=14, heading, at=++t*1000}={}){
  d.update({at,acc,speed,heading,lon:x/111320,lat:off/110540,sp:{d:x,off:Math.abs(off),bearing:90}});
  return d.confirmed();
}
for(const speed of [10,15,20,30]){
  d.reset();
  point(0);
  let s=0;
  while(s<20 && !point(++s*speed,0,{speed,heading:0})){ /* GPS a 1 Hz */ }
  assert(s*speed>=100 && s*speed<160, 'reconhecer uma saída clara antes de 160 m');
  console.log('Saída a %d km/h, %d m em %d s',speed*3.6,s*speed,s);
  assert.equal(point(0),false);
  assert.equal(d.away(),false);
}
for(const off of [5,35,55,85,120,159,160,170]){
  d.reset();
  for(let x=0;x<500;x+=10) assert.equal(point(off,x,{heading:90}),(off>=160 && x>=40) || (off>=60 && x>200));
}
d.reset();
point(0);
assert.equal(point(330),false);
assert.equal(point(2),false);
assert.equal(d.away(),false);
for(const [off,x] of [[55,0],[68,10],[360,30]]) assert.equal(point(off,x),false,'salto de GPS');
d.reset();
for(const [off,at] of [[55,1000],[80,2000],[120,14000]]) assert.equal(point(off,0,{at}),false,'lacuna no sinal');
d.reset();
for(let n=0;n<160;n++) assert.equal(point(125,0,{speed:0}),false);
d.reset();
for(let n=0;n<100;n++) assert.equal(point(150+n*20,0,{acc:80}),false);
d.reset();
for(const off of [120,170,230,280]) assert.equal(point(off,0,{at:1000}),false);
assert.equal(point(330,0,{at:900}),false);
d.reset();
for(const off of [100,135,165,190,195]) assert.equal(point(off,0,{acc:65}),false);
assert.equal(point(235,0,{acc:65}),true);
d.reset();
for(const x of [10,80,130,160,140,115,90,60]) assert.equal(point(5,x),false);
assert.equal(point(5,35),true);
assert.equal(d.kind(),'reverse');
assert.equal(point(0,160),false);
d.reset();
for(let i=0;i<=6;i++) assert.equal(point(600,0,{speed:0}),i===6);
console.log('OK · ruído, via paralela, parada, leituras repetidas, precisão e retorno.');
