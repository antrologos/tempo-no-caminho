const { open, planTrip } = require('./harness2');
const M = { viewport: { width: 390, height: 844 }, dpr: 2, touch: true };
const errs = o => JSON.stringify(o.log.errors.filter(e => !/Failed to load resource/.test(e)).slice(0, 6));
const snap = p => p.evaluate(() => { const { S, Calib } = window.__tempoNoCaminho; const pts = S.trip.pts;
  return { head: document.querySelector('#v-head').textContent, title: (document.querySelector('#ruler-chart text.t') || {}).textContent,
    chips: [...document.querySelectorAll('#verdict .chip, #v-chips > *')].map(c => c.textContent).join(' | ').slice(0, 200),
    pops: pts.filter((_, i) => i % 6 === 0).map(p => Math.round(p.pop * 100)).join(','), raws: pts.filter((_, i) => i % 6 === 0).map(p => Math.round(p.ens.popRaw * 100)).join(','),
    wetStretches: pts.filter(p => p.klass >= 2).length + '/' + pts.length, cal: Calib.active() ? { kind: Calib.active().kind, beta: Calib.betaOf(Calib.active()).map(v => +v.toFixed(2)), lags: Calib.active().lags, cv: Calib.active().cv } : null,
    ro: document.querySelector('#readout').innerText.replace(/\n+/g, ' | ').slice(0, 330) }; });
(async () => {
  const o = await open(Object.assign({ drizzle: true, late: process.argv.includes('late') }, M));
  try {
    await planTrip(o.page); await o.page.waitForTimeout(3500);
    console.log('ANTES DO AJUSTE', JSON.stringify(await snap(o.page), null, 1));
    await o.page.locator('#sheetbar button[data-sheet=full]').click(); await o.page.waitForTimeout(500);
    console.log('À ESPERA:', await o.page.evaluate(() => document.querySelector('#conf-out').innerText.replace(/\n+/g, ' | ').slice(0, 420)));
    await o.page.locator('[data-menu]:visible').first().click();
    await o.page.locator('#conf-opt').check();
    await o.page.locator('#conf-run').click();
    await o.page.locator('#drawer-close').click();
    require('node:assert/strict').equal(await o.page.evaluate(() => window.__tempoNoCaminho.Calib.active()), null);
    require('node:assert/strict').equal(o.log.requests.filter(u => /gibs/.test(u)).length, 0);
    await o.page.locator('#sheetbar button[data-sheet=half]').click(); await o.page.waitForTimeout(700); await o.page.screenshot({ path: 'shots/v31-half.png' });
    console.log('imagens:', o.log.requests.filter(u => /gibs/.test(u)).length, '| consulta da véspera:', (o.log.requests.find(u => /past_days/.test(u)) || '').replace(/latitude=[^&]+&longitude=[^&]+/, 'lat/lon').slice(0, 260));
  } catch (e) { process.exitCode = 1; console.log('FALHA', e.message.slice(0, 300)); await o.page.screenshot({ path: 'shots/v31-fail.png' }); }
  console.log('erros:', errs(o)); await o.browser.close();
})();
