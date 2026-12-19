/* Simula falha isolada do Open-Meteo e remoção da chave em outra aba, sem serviços externos. */
'use strict';
const assert = require('node:assert/strict');
const {open, planTrip} = require('./harness2');
(async()=>{
  const {browser,page,log} = await open({viewport:{width:390,height:844},touch:true});
  try{
    const outage = /open-meteo\.com/;
    await page.route(outage,r=>r.abort());
    await page.reload();
    await page.waitForFunction(()=>window.__tempoNoCaminho?.S.demo);
    await page.unroute(outage);
    await page.locator('#banner').click();
    await page.locator('#retry').click();
    await page.waitForFunction(()=>window.__tempoNoCaminho.S.live);
    await page.locator('[data-menu]:visible').first().click();
    for(const sel of ['#coverage-sec h3 a','#coverage-sec a[href$="/seasonal.md"]',
      '#coverage-sec a[href$="/world.md"]','#prefs','#gsrc']){
      assert(await page.locator(sel).isVisible(),sel + ' deve voltar após o modo de exemplo');
    }
    await page.locator('#drawer-close').click();
    await page.evaluate(()=>localStorage.setItem('tnc-gkey','chave-simulada'));
    await page.route(outage,r=>r.abort());
    await page.reload();
    await page.waitForFunction(()=>window.__tempoNoCaminho?.GMap.ok());
    await planTrip(page);
    await page.waitForFunction(()=>{
      const {S}=window.__tempoNoCaminho;
      return !S.demo && S.route?.google && S.gOnly && S.goog?.pop && S.trip?.pts.some(p=>p.pop != null);
    });
    await page.unroute(outage);
    const second = await page.context().newPage();
    await second.route('**/*',r=>r.fulfill({contentType:'text/html',body:'<title>Outra aba</title>'}));
    await second.goto('http://localhost/segunda');
    await second.evaluate(()=>localStorage.removeItem('tnc-gkey'));
    await second.close();
    await page.waitForFunction(()=>{
      const {S,Goog,GMap}=window.__tempoNoCaminho;
      return !GMap.ok() && !Goog.getKey() && !S.goog && S.trip && S.route && !S.route.google && !S.gOnly;
    });
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror')),[]);
    console.log('OK · reconexão, disponibilidade do Google sem Open-Meteo e remoção da chave em outra aba.');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
