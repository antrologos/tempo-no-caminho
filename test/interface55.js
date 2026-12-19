/* Fluxos com toque real do Chromium e serviços simulados. */
const assert = require('node:assert/strict');
const {open, planTrip} = require('./harness2');
async function scenario(run,options={}){
  const {browser,page:p,log}=await open({viewport:{width:320,height:568},touch:true,...options});
  p.setDefaultTimeout(8000);
  try{
    await p.waitForTimeout(420);
    await run(p);
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror:')),[]);
  }catch(e){ console.error(log.errors.slice(-4)); throw e; }
  finally{ await browser.close(); }
}
(async()=>{
  await scenario(async p=>{
    const to=p.locator('#to'), from=p.locator('#from');
    assert.ok(await p.evaluate(()=>document.body.scrollWidth<=innerWidth));
    if(process.env.TNC_SHOT) await p.screenshot({path:process.env.TNC_SHOT});
    await to.tap();
    await p.locator('#to-list li',{hasText:'Escolher no mapa'}).tap();
    await p.waitForTimeout(450);
    assert.ok(await p.locator('#pick-cancel').isVisible(),'o toque no botão vazou para o mapa');
    assert.equal(await to.inputValue(),'');
    await p.locator('#pick-cancel').tap();
    await from.fill('Rio de Janeiro');
    await p.locator('#from-list li',{hasText:'Rio de Janeiro'}).first().waitFor();
    await from.fill('São Paulo');
    await from.press('Enter');
    assert.equal(await from.inputValue(),'São Paulo, SP','Enter aceitou a sugestão atrasada');
    assert.equal(await p.evaluate(()=>window.__tempoNoCaminho.S.pick.from.kind),'cidade');
  });
  await scenario(async p=>{
    await planTrip(p);
    const to=p.locator('#to'), time=p.locator('#time'), pill=p.locator('#pill');
    await pill.waitFor();
    const oldPlace=await to.inputValue(), oldTime=await time.inputValue(), oldLabel=await pill.textContent();
    assert.match(oldPlace,/São Paulo/); assert.equal(oldTime,'12:30');
    for(const draft of [false,true]){
      await pill.tap();
      await to.fill('Resende');
      if(draft) await p.locator('#to-list li',{hasText:'Resende'}).first().tap();
      await time.evaluate(t=>{ t.value='20:15'; t.dispatchEvent(new Event('change',{bubbles:true})); });
      assert.ok(await p.locator('#unsaved-route').isVisible());
      if(draft){
        await p.locator('#go').tap();
        await p.locator('#draft:not([hidden])').waitFor();
        assert.match(await p.locator('#draft-facts').textContent(),/20:15/);
        await p.locator('#draft-cancel').tap();
      }else await p.locator('#plan-close').tap();
      await pill.waitFor();
      assert.equal(await to.inputValue(),oldPlace);
      assert.equal(await time.inputValue(),oldTime);
      assert.equal(await pill.textContent(),oldLabel);
    }
    await p.setViewportSize({width:1280,height:850});
    await p.locator('#dtabs [data-tab=ajustes]').click();
    await p.locator('#conf').waitFor();
    await p.locator('#dtabs [data-tab=trechos]').click();
    await p.locator('#rows button').first().click();
    await p.locator('#ruler-chart').waitFor();
  });
  await scenario(async p=>{
    await planTrip(p,{confirm:false});
    await p.locator('#draft:not([hidden])').waitFor();
    await p.route('**/routed-bike/**',r=>r.fulfill({status:400,json:{code:'NoRoute'}}));
    await p.locator('#pill').tap();
    await p.locator('#mode-seg label',{hasText:'Bicicleta'}).tap();
    await p.locator('#error').waitFor();
    assert.ok(await p.locator('[name=mode][value=car]').isChecked());
    await p.clock.setFixedTime(new Date('2026-10-31T15:00:00Z'));
    await p.locator('#to').fill('Resende');
    await p.locator('#to-list li',{hasText:'Resende'}).first().tap();
    await p.evaluate(()=>{
      const d=document.querySelector('#date'), t=document.querySelector('#time');
      d.min='2026-10-31'; d.max='2026-11-12'; d.value='2026-11-01'; t.value='01:30';
      t.dispatchEvent(new Event('change',{bubbles:true}));
    });
    await p.locator('#occurrence').selectOption({index:1});
    await p.locator('#go').tap();
    await p.locator('#pill').waitFor();
    const dep=()=>p.evaluate(()=>window.__tempoNoCaminho.S.draft.dep);
    assert.equal(await dep(),Date.parse('2026-11-01T06:30Z'));
    await p.locator('#pill').tap();
    await p.locator('#to').fill('São Paulo');
    await p.locator('#to-list li',{hasText:'São Paulo'}).first().tap();
    await p.locator('#now-btn').tap();
    await p.clock.setFixedTime(new Date('2026-10-31T15:04:00Z'));
    await p.locator('#go').tap();
    await p.locator('#pill').waitFor();
    assert.equal(await dep(),Date.parse('2026-10-31T15:04Z'));
  },{timezoneId:'America/New_York'});
  console.log('OK • mapa por toque, pesquisa, cancelamento da edição, diário e gráfico');
})().catch(e=>{console.error(e);process.exitCode=1;});
