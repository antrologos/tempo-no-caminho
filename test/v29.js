/* Versão 4.4: com o Google como fonte, a neblina vem também dos modelos do Open-Meteo (consulta leve: código do tempo
   e visibilidade), e a faixa de neblina fica sempre à vista no gráfico.
   Na bancada, os modelos preveem neblina perto da Serra das Araras (um quinto do caminho) por volta das 5h30-6h;
   o Google só vê visibilidade baixa antes das 6h30 na metade final do caminho. */
const { open, planTrip } = require('./harness2');
const M = { viewport: { width: 390, height: 844 }, dpr: 2, touch: true, dark: true };
const errs = o => JSON.stringify(o.log.errors.filter(e => !/Failed to load resource/.test(e)).slice(0, 5));

async function trip(time, label) {
  const o = await open(M); const p = o.page;
  await p.addInitScript(() => { try { localStorage.setItem('tnc-gkey', 'AIza-x'); } catch (e) {} }); await p.reload();
  let r = null;
  try {
    await planTrip(p, { time }); await p.waitForTimeout(4500);
    r = await p.evaluate(() => {
      const { S } = window.__tempoNoCaminho, pts = S.trip.pts;
      const fogIdx = pts.map((q, i) => q.fog ? i : -1).filter(i => i >= 0);
      const svgText = [...document.querySelectorAll('svg text')].map(t => t.textContent);
      return { gOnly: !!S.gOnly, fogModelos: S.wx.fog ? S.wx.fog.list.map(m => m.short).join(',') : null, trechos: pts.length,
        comNeblina: fogIdx.length, pelosModelos: fogIdx.filter(i => pts[i].fogBy.m > 0).length, peloGoogle: fogIdx.filter(i => pts[i].fogBy.g).length,
        primeiro: fogIdx.length ? { i: fogIdx[0], hora: new Date(pts[fogIdx[0]].t).toTimeString().slice(0, 5), km: Math.round(pts[fogIdx[0]].km), por: pts[fogIdx[0]].fogBy, vis: pts[fogIdx[0]].vis } : null,
        faixaNeblina: svgText.includes('neblina'), camadas: [...document.querySelectorAll('#layer-chips button')].map(x => x.textContent).join(' '),
        fatos: document.querySelector('#v-facts').textContent.slice(-120) };
    });
    const pedidos = o.log.requests.filter(u => /api\.open-meteo\.com.*start_date/.test(u));
    r.pedidosNeblina = pedidos.filter(u => /hourly=weather_code,visibility,wind_gusts_10m,wind_speed_10m,snowfall&/.test(u)).length;
    r.outrosPedidosPrevisao = pedidos.length - r.pedidosNeblina;
    r.simulacoes = o.log.requests.filter(u => /ensemble-api/.test(u)).length;
    console.log(label, JSON.stringify(r, null, 1));
    if (r.primeiro) {
      await p.evaluate(i => { const b = document.querySelector(`#rows .row[data-i="${i}"]`); if (b) b.click(); }, r.primeiro.i); await p.waitForTimeout(500);
      // A aba Gráfico mostra os campos principais. Conferir também os detalhes completos.
      await p.locator('#sheetbar button[data-sheet=full]').click();
      r.leitura = await p.evaluate(() => document.querySelector('#readout').innerText.replace(/\n+/g, ' | '));
      console.log('  leitura do primeiro trecho com neblina:', r.leitura);
      await p.locator('#sheetbar button[data-sheet=half]').click(); await p.waitForTimeout(900);
      await p.screenshot({ path: `shots/v52-${label.toLowerCase().replace(/\W+/g, '-')}.png` });
    } else {
      await p.locator('#sheetbar button[data-sheet=half]').click(); await p.waitForTimeout(900);
      await p.screenshot({ path: `shots/v52-${label.toLowerCase().replace(/\W+/g, '-')}.png` });
    }
  } catch (e) { console.log('FALHA', label, e.message.slice(0, 300)); await p.screenshot({ path: 'shots/v52-fail.png' }); }
  console.log('erros:', errs(o)); await o.browser.close();
  return r;
}

(async () => {
  // de madrugada: os modelos veem neblina na serra; o Google, não (lá ele dá 12 km de visibilidade)
  const a = await trip('04:30', 'MADRUGADA');
  const okA = a && a.gOnly && a.fogModelos === 'ECMWF,GFS,ICON,UKMO' && a.pelosModelos > 0 && a.primeiro && a.primeiro.por.m >= 3 && !a.primeiro.por.g
    && a.faixaNeblina && /Neblina/.test(a.camadas) && a.pedidosNeblina === 1 && a.outrosPedidosPrevisao === 0 && a.simulacoes === 0
    && /riscos complementares pelos modelos do Open-Meteo/.test(a.fatos) && /Neblina \| possível, em \d de \d modelos/.test(a.leitura || '') && /visibilidade de 400 m/.test(a.leitura || '');
  console.log('neblina dos modelos com o Google como fonte:', okA);
  if (!okA) { process.exitCode = 1; console.log('FALHA: neblina dos modelos'); }
  // meio do dia, sem neblina em fonte nenhuma: a faixa e a camada continuam à vista, vazias
  const b = await trip('12:30', 'MEIO-DIA');
  const okB = b && b.gOnly && b.comNeblina === 0 && b.faixaNeblina && /Neblina/.test(b.camadas) && b.pedidosNeblina === 1;
  console.log('faixa de neblina à vista sem neblina prevista:', okB);
  if (!okB) { process.exitCode = 1; console.log('FALHA: faixa de neblina sem neblina'); }
})();
