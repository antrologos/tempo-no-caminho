/* Exercita o código da aplicação com relógio, campos e consulta horária controlados. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path');
function part(id, from, to){
  const text = fs.readFileSync(path.join(__dirname, '../src/app.' + id + '.js'), 'utf8');
  const start = text.indexOf(from), end = to ? text.indexOf(to, start) : text.length;
  assert.ok(start >= 0 && end > start, from);
  return text.slice(start, end);
}
const src = [
  part('1','const MIN =','function durText('),
  part('1b','function exploreDay('),
  part('2','let DG = null;', 'function listIndices('),
  part('3','function readDepart()', 'function clampWhen()'),
  'const f1=x=>Math.round(x*10)/10, pct=String, catColor=()=>"", primGoogle=()=>true, validPop=()=>true;',
  'const Goog={at:()=>({pop:.2})}, hideError=()=>{}, showError=()=>{}, AppError=Error;',
  'const renderAll=()=>{},updatePill=()=>{},getComputedStyle=()=>({getPropertyValue:()=>""});',
  'const WNChart={sync(){}}, Journey={local:(_,t)=>utcLabel(t)};',
  'return {isoLocal,hhmm,utcLabel,dayLabel,clock,localInstants,startOfDay,nextDay,writeWhen,readDepart,commitWhen,checkDeviceClock,exploreDay,renderDepart,slotAt,slotText};'
].join('\n');
const original = process.env.TZ;
try {
  process.env.TZ='America/New_York';
  const S={slack:0,samples:[{t:0}],trip:{prim:'g',gt:{pMax:.2},pts:[]}};
  const els={date:{},time:{setCustomValidity(message){this.error=message;}}};
  const fields={
    '#depart-chart':{clientWidth:638,getBoundingClientRect:()=>({left:0})},
    '#now-btn':{setAttribute(){}},'#occurrence':{replaceChildren(...rows){this.rows=rows;}}
  };
  const document={querySelector:key=>fields[key] ||= {}};
  const app = new Function('Date','S','els','document','Option',src)(
    class extends Date {static now(){return Date.UTC(2026,0,1);}}, S,els,document,class {constructor(text,value){Object.assign(this,{text,value});}}
  );
  for(const [date,n,at6] of [['2026-03-08',46,10],['2026-11-01',50,14],['2026-11-02',48,12]]){
    const start=Date.parse(date+'T00:00:00');
    S.departMs=start; S.slots=app.exploreDay(start);
    assert.equal(S.slots.length,n);
    assert.ok(S.slots.every(s=>app.isoLocal(s.dep)===date));
    assert.equal(app.hhmm(S.slots.at(-1).dep),'23:30');
    assert.equal(app.hhmm(S.slots[at6].dep),'06:00');
    app.renderDepart();
    const x=Number(fields['#depart-chart'].innerHTML.match(/<text x="([\d.]+)" [^>]*>06h<\/text>/)[1]);
    assert.equal(app.slotAt(x).k,at6);
    assert.equal(app.slotAt(635).k,n-1);
  }
  app.writeWhen(Date.parse('2026-03-08T06:30:00Z'));
  els.time.value='02:30';
  assert.equal(app.commitWhen(),false);
  assert.match(els.time.error,/outra hora/);
  assert.equal(app.readDepart(),Date.parse('2026-03-08T06:30:00Z'));
  els.date.value='2026-11-01'; els.time.value='01:30';
  assert.ok(app.commitWhen());
  assert.equal(fields['#repeat-hour'].hidden,false);
  const [one,two]=fields['#occurrence'].rows;
  assert.match(one.text,/UTC−04:00/); assert.match(two.text,/UTC−05:00/);
  assert.equal(app.readDepart(),+one.value);
  fields['#occurrence'].value=two.value;
  assert.ok(app.commitWhen(true));
  assert.equal(app.readDepart(),Date.parse('2026-11-01T06:30:00Z'));
  assert.match(app.slotText({dep:app.readDepart()}),/UTC−05:00/);
  S.liveDepart=Date.parse('2026-11-01T06:30:47Z');
  assert.equal(app.readDepart(),S.liveDepart);
  assert.equal(app.clock(Date.parse('2026-11-01T05:59:00Z')),'1h00');
  S.liveDepart=null;

  process.env.TZ='Australia/Lord_Howe';
  assert.equal(app.localInstants('2026-04-05','01:45').length,2);
  assert.equal(app.localInstants('2026-10-04','02:15').length,0);
  assert.equal(app.exploreDay(Date.parse('2026-10-04T00:00:00')).length,47);
  process.env.TZ='Asia/Kathmandu';
  assert.equal(app.utcLabel(S.departMs),'UTC+05:45');

  process.env.TZ='America/Sao_Paulo';
  const t=Date.parse('2026-07-12T03:30:00Z');
  S.trip.pts=[{i:0,t}]; S.trip.sun={events:[{t}]};
  S.departMs=t; app.writeWhen(t); app.checkDeviceClock();
  assert.equal(S.trip.pts[0].local,'UTC−03:00');
  assert.equal(els.date.value,'2026-07-12'); assert.equal(els.time.value,'00:30');
  process.env.TZ='America/Santiago';
  app.checkDeviceClock();
  assert.equal(app.readDepart(),t);
  assert.equal(els.date.value,'2026-07-11'); assert.equal(els.time.value,'23:30');
  assert.equal(app.hhmm(t),'23:30'); assert.match(app.dayLabel(t),/11\/07/);
  assert.equal(app.isoLocal(S.slots[0].dep),'2026-07-11');
  assert.equal(S.trip.pts[0].local,'UTC−04:00'); assert.equal(S.trip.sun.events[0].local,'UTC−04:00');
  console.log('Relógio, GPS, fuso do aparelho, horas repetidas e ausentes, seleção e escala das barras conferidos.');
} finally {
  if(original===undefined) delete process.env.TZ; else process.env.TZ=original;
}
