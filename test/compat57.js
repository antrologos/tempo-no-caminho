/* Fluxo sem mapas externos e sem Web Share, também executável em Firefox/WebKit. */
'use strict';
const {open,planTrip} = require('./harness2');
const assert = require('node:assert/strict');
(async()=>{
  const engine=process.env.TNC_ENGINE||'chromium';
  const {browser,page,log}=await open({engine,viewport:{width:390,height:844},touch:true,noMapLib:true});
  try{
    page.setDefaultTimeout(12000);
    await page.evaluate(()=>Object.defineProperty(navigator,'share',{value:undefined}));
    await planTrip(page);
    await page.waitForFunction(()=>!window.__tempoNoCaminho.S.busy);
    await page.waitForSelector('#map svg.sketch',{state:'attached'});
    for(const selector of ['#fitall','#recenter','#camera-mode']) assert.equal(await page.locator(selector).isVisible(),false,selector);
    const state=await page.evaluate(()=>{
      const {S}=window.__tempoNoCaminho;
      return {n:S.trip.pts.length, t:S.trip.dep, arr:S.trip.arr, pop:S.trip.pts.some(p=>Number.isFinite(p.pop))};
    });
    assert.ok(state.n>2 && state.t<state.arr && state.pop,JSON.stringify(state));
    await page.evaluate(()=>document.querySelector('#vehicle').open=true);
    await page.waitForFunction(()=>!!document.querySelector('#vehicle-waze').href);
    assert.equal(await page.locator('#vehicle-share').evaluate(e=>e.hidden),true);
    for(const [width,height] of [[320,568],[568,320],[915,412],[1280,800],[390,844]]){
      await page.setViewportSize({width,height});
      // O WebKit pode sinalizar resize antes da mudança de matchMedia.
      await page.waitForFunction(w=>window.innerWidth===w &&
        (document.querySelector('#mapwrap').parentElement===document.body)===(w<960),width);
      const viewport=await page.evaluate(()=>({
        wide:document.documentElement.scrollWidth>innerWidth+1,
        mobile:document.querySelector('#mapwrap').parentElement===document.body,
        points:window.__tempoNoCaminho.S.trip.pts.length
      }));
      assert.deepEqual(viewport,{wide:false,mobile:width<960,points:state.n},engine+' '+width+' '+JSON.stringify(viewport));
    }
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror:')),[]);
    console.log(engine,browser.version(),'· rota, previsão, rotação, alternativa sem mapa e sem compartilhamento OK');
  }finally{ await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
