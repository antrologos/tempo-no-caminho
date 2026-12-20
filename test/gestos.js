/* Chromium, previsão simulada. Rolagem vertical não seleciona uma barra. */
'use strict';
const assert=require('node:assert/strict');
const {open,planTrip}=require('./harness2');

(async()=>{
  const {browser,page:p,log}=await open({noMapLib:true,touch:true,viewport:{width:390,height:844}});
  try{
    await planTrip(p,{from:'−22,903; −43,179',to:'-23,56 -46,65',pickList:false});
    const coords=await p.evaluate(()=>Object.values(window.__tempoNoCaminho.S.pick).map(({lat,lon})=>[lat,lon]));
    assert.deepEqual(coords.sort(),[[-22.903,-43.179],[-23.56,-46.65]].sort());
    await p.waitForFunction(()=>!!window.__tempoNoCaminho.S.slots?.length);
    await p.locator('#sheetbar [data-sheet="full"]').click();
    await p.locator('#depart-chart').waitFor({state:'visible'});
    await p.locator('#ruler-chart').waitFor({state:'visible'});
    const gesture=(id,kind)=>p.locator('#'+id).evaluate(async(el,kind)=>{
      const {S}=window.__tempoNoCaminho;
      const field=el.id==='ruler-chart'?'scrub':'departMs';
      const rect=el.getBoundingClientRect(), values=[S[field]];
      const send=(type,x,y=0)=>{
        el.dispatchEvent(new PointerEvent('pointer'+type,{pointerId:72,pointerType:'touch',
          isPrimary:true,bubbles:true,clientX:rect.x+rect.width*x,clientY:rect.y+40+y}));
        values.push(S[field]);
      };
      send('down',.8);
      if(kind==='vertical'){send('move',.79,30);send('up',.79,60);}
      if(kind==='cancel') send('cancel',.8);
      if(kind==='tap') send('up',.8);
      if(kind==='drag'){send('move',.2);send('up',.2);}
      await new Promise(resolve=>requestAnimationFrame(()=>resolve()));
      return [...values,S[field]];
    },kind);
    for(const id of ['ruler-chart','depart-chart']){
      for(const kind of ['vertical','cancel']){
        const vals=await gesture(id,kind);
        assert.equal(new Set(vals).size,1,id+' alterado durante '+kind+' '+vals);
      }
      const tap=await gesture(id,'tap');
      assert.equal(tap[0],tap[1]);
      assert.notEqual(tap[0],tap.at(-1),id+' não reagiu ao toque');
      const drag=await gesture(id,'drag');
      assert.notEqual(drag[0],drag.at(-1),id+' não reagiu ao arrasto');
    }
    assert.deepEqual(log.errors.filter(e=>e.startsWith("pageerror:")),[]);
    console.log('Coordenadas pt-BR e gestos dos dois gráficos OK');
  }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
