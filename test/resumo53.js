/* Resumo da viagem com serviços simulados. Verifica também a abertura do
   acordeão por toque sem trocar para a aba Gráfico. */
const assert = require('node:assert/strict');
const { open, planTrip } = require('./harness2');

async function check(mobile){
  const o = await open(mobile ? {viewport:{width:360,height:740},touch:true,dpr:1} :
    {viewport:{width:1280,height:800},noEns:true,dark:true});
  const p = o.page;
  try {
    if(mobile){
      await p.addInitScript(() => localStorage.setItem('tnc-gkey','AIza-x'));
      await p.reload();
    }
    await planTrip(p, { time:mobile ? '04:30' : '12:30' });
    if(mobile) await p.waitForFunction(() => window.__tempoNoCaminho.S.wx.fog?.list.length);
    const summary = p.locator('#v-method summary');
    assert.ok(await summary.isVisible());
    assert.equal(await p.locator('#v-facts').isVisible(), false);
    const lead = await p.locator('#v-head,#v-sub,#v-alerts').allTextContents();
    assert.doesNotMatch(lead.join(' '), /modelos|satélite|Google|Open-Meteo/i);
    assert.match(lead[0], /chuva/);
    const alerts = await p.locator('#v-alerts .alert').allTextContents();
    assert.ok(alerts.length && alerts.every(text => /Perto |Na (saída|chegada)/.test(text)));
    if(mobile){
      assert.match(lead.join(' '), /Neblina/);
      assert.match(await p.locator('#v-credit').innerText(), /Google/);
      await summary.tap();
      assert.equal(await p.locator('#layout').getAttribute('data-sheet'),'peek');
    } else {
      assert.ok(await p.locator('#v-warnings').isVisible());
      assert.match(await p.locator('#v-warnings').innerText(), /indisponíveis/);
      await summary.click();
    }
    await p.locator('#v-facts').waitFor({state:'visible'});
    const detail = await p.locator('#v-method').innerText();
    assert.match(detail, mobile ? /4 \(ECMWF/ : /peso 1/);
    assert.match(detail, /Open-Meteo/);
    assert.ok(await p.evaluate(() => {
      const e = document.querySelector('#verdict');
      return e.scrollWidth <= e.clientWidth + 1;
    }));
    assert.deepEqual(o.log.errors.filter(e => !/Failed to load resource/.test(e)), []);
    console.log('Resumo conferido em', mobile ? 'celular, com neblina e Google' : 'computador, sem simulações abertas');
  } finally { await o.browser.close(); }
}
(async () => { await check(true); await check(false); })().catch(e => { console.error(e); process.exitCode = 1; });
