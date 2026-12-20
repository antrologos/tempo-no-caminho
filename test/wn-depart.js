/* Comparação local sem rede, com relógio controlado e fuso do aparelho. */
'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const src=file=>fs.readFileSync(__dirname+'/../src/'+file+'.js','utf8');
const core=src('app.1'), H=3600000;
process.env.TZ='America/Sao_Paulo';
let now=Date.parse('2026-12-31T23:55:00-03:00'), next;
class Clock extends Date { static now(){return now;} }
const detail={}, buttons=Array.from({length:7},()=>({setAttribute(k,v){this[k]=v;}}));
const el={
  querySelectorAll(){return buttons;}, querySelector(){return detail;},
  replaceChildren(){this.innerHTML='';}
};
const ui=new Function('Date','document','setTimeout','clearTimeout',
  core.slice(core.indexOf('const MIN ='),core.indexOf('const measureCtx'))+src('wn-depart')+';return WNDepart;'
)(Clock,{querySelector:s=>s==='#wn-depart'?el:null},(fn,delay)=>{next={fn,delay};},()=>{next=null;});

function trip(dep){
  return [0,32.5,100].map((km,i)=>{
    const point={km,t:dep+i*H,i};
    // O ponto de maior limite inferior não tem o maior limite superior.
    const ranges=[[[25,90],[10,50],[0,10]],[[50,75],[25,50],[0,25]],[[0,10],[0,10],[0,10]]][i];
    const hours=Array.from({length:7},(_,k)=>({
      time:point.t+(k-3)*H, point, data:{mm:[[1,4.3,0][i]],ranges}
    }));
    return {point,hours};
  });
}
const all=trip(now-1000), rows=()=>el.innerHTML.match(/<button.*?<\/button>/g);
all[2].hours[4].data=null;
all[1].hours[4].data={mm:[null],ranges:[[25,50],null,null]};
all.forEach(row=>row.hours[5].data=null);
all.forEach(row=>row.hours[6].data={mm:[0],ranges:[null,null,null]});
ui.render(all,0);
assert.equal(el.hidden,false);
assert.equal(rows().length,7);
assert(rows().slice(0,3).every(row=>/disabled/.test(row)));
assert.doesNotMatch(rows()[3],/disabled/);
assert.match(rows()[3],/31\/12 23:54/);
assert.match(rows()[4],/01\/01 00:54/);
assert.match(detail.textContent,/50–90%/);
assert.match(rows()[3],/left:50%;width:40%/);
assert.match(detail.textContent,/4,3 mm no km 32,5/);
assert.doesNotMatch(detail.textContent,/5,3 mm|parciais/);
assert.match(rows()[5],/disabled.*Sem dados/);
buttons[4].onclick();
assert.match(detail.textContent,/Chance em 2 de 3 pontos e volume em 1 de 3/);
assert.equal(buttons[4]['aria-pressed'],'true');
ui.render(all,2);
assert.match(detail.textContent,/0–10%/);
assert.match(detail.textContent,/Chance em 1 de 3/);
buttons[6].onclick();
assert.match(detail.textContent,/Sem faixa.*0 mm/);
assert.equal(next.delay,H-999);
buttons[4].onclick();
now+=next.delay; next.fn();
assert.match(rows()[4],/disabled/);
assert.match(detail.textContent,/saída planejada.*0–25%/);
process.env.TZ='America/New_York';
ui.render(trip(Date.parse('2027-11-07T01:30:00-04:00')),1);
assert.match(rows()[3],/01:30 UTC−04:00/);
assert.match(rows()[4],/01:30 UTC−05:00/);
ui.render();
assert(el.hidden);
assert.equal(el.innerHTML,'');
assert.equal(next,null);
console.log('WeatherNext · comparação de horários OK');
