/* Viagens entre fusos e na hora repetida. Testa as funções reais sem rede. */
'use strict';
const assert = require('node:assert/strict');
const read = file => require('node:fs').readFileSync(__dirname+'/../src/'+file+'.js','utf8');
function part(file,from,to){
  const src=read(file), start=src.indexOf(from), end=src.indexOf(to,start);
  assert.ok(start>=0 && end>start,from);
  return src.slice(start,end);
}
const {Journey:J,radar,intervalText,wn}=new Function([
  part('app.1','const MIN =','function durText('),
  read('vendor/tz'), read('vendor/zones'), read('journey'),
  part('app.2','const passClock =','const precipName ='),
  'const radar=(()=>{',part('radar','function stamp(','const age ='),'return stamp;})();',
  'const wn=(()=>{const result={byHour:true},metric=0;',
  part('wnchart','const date=t=>','const where='),
  part('wnchart','function stamp(','function graphic('),
  'return {axisText,interval};})();',
  'return {Journey,radar,intervalText,wn};'
].join('\n'))();
const prev=process.env.TZ, H=3600000;
try{
  process.env.TZ='America/Sao_Paulo';
  const t=Date.UTC(2026,11,24,3,15);
  const manaus={lat:-3.1,lon:-60.02}, dest=J.local(manaus,t);
  assert.equal(J.arrival(t,t-H,dest),'23:15 de 23/12 no destino (UTC−04:00) · 00:15 de 24/12 no aparelho');
  assert.equal(J.arrival(t,t-H,J.local({lat:-23.5,lon:-46.6},t)),'00:15 de 24/12');
  assert.equal(J.arrival(t,t-H,null),'00:15 de 24/12 no aparelho');
  assert.equal(J.axisTime(t),'00:15');
  assert.deepEqual(radar(manaus,t),{label:'23/12 · 23:15 (UTC−04:00)',basis:'no local'});
  assert.equal(radar({lat:27.717,lon:85.324},t).label,'24/12 · 09:00 (UTC+05:45)');
  assert.equal(radar(null,t).basis,'no aparelho');
  assert.match(wn.interval(t-H),/23:15–24\/12 00:15/);

  process.env.TZ='America/New_York';
  const a=Date.UTC(2026,10,1,5), b=a+H;
  assert.equal(wn.axisText({time:a}),'01:00¹');
  assert.equal(wn.axisText({time:b}),'01:00²');
  assert.equal(wn.interval(a),'01:00 (UTC−04:00)–01:00 (UTC−05:00)');
  assert.match(wn.interval(b),/01:00 \(UTC−05:00\)/);
  assert.match(intervalText(b,b+H),/01h00 \(UTC−05:00\)/);
  const ny={lat:40.71,lon:-74};
  assert.equal(J.arrival(a,a-H,J.local(ny,a)),'01:00 (UTC−04:00)');
  assert.equal(J.arrival(b,a-H,J.local(ny,b)),'01:00 (UTC−05:00)');
  assert.equal(J.axisTime(Date.UTC(2026,2,8,7)),'03:00');

  // Uma sequência de seis imagens de radar pode atravessar o recuo de 30 min.
  const island={lat:-31.55,lon:159.08}, first=Date.UTC(2026,3,4,14,40), second=first+H/2;
  assert.equal(radar(island,first).label,'05/04 · 01:40 (UTC+11:00)');
  assert.equal(radar(island,second).label,'05/04 · 01:40 (UTC+10:30)');
  process.env.TZ='Australia/Lord_Howe';
  assert.equal(J.axisTime(first),'01:40¹');
  assert.equal(J.axisTime(second),'01:40²');
  console.log('OK · chegada, datas locais, radar, WeatherNext e mudança de fuso de uma hora, meia hora e 45 minutos.');
}finally{
  if(prev===undefined) delete process.env.TZ;
  else process.env.TZ=prev;
}
