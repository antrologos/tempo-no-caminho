/* Versão 4.5: a altitude vem dos mapas de terreno abertos (um ponto a cada 50 a 300 m), o app tira do perfil
   o morro sobre o túnel e o vale sob o viaduto, e a serra sai da rampa sustentada. Se os mapas falham, vale o
   método anterior (Open-Meteo, até 200 pontos).
   Na bancada, o terreno é o perfil da Dutra com ruído, um morro de 90 m a 30% do caminho e um vale de 70 m a 52%. */
const { open, planTrip, profAlt, terrainAlt, TERR, tileLonLat } = require('./harness2');
/* O tempo para gerar as imagens simuladas varia com a carga do navegador. */
const ready = p => p.waitForFunction(() => !!window.__tempoNoCaminho.S.extra.relief, null, {timeout: 30000});
const errs = o => JSON.stringify(o.log.errors.filter(e => !/Failed to load resource/.test(e)).slice(0, 5));
let fails = 0;
const check = (ok, what) => { console.log((ok ? 'ok    ' : 'FALHA ') + what); if (!ok) fails++; };

/* o que o app montou de relevo, mais os textos das telas */
const state = p => p.evaluate(() => {
  const { S } = window.__tempoNoCaminho, RL = S.extra.relief;
  if (!RL) return { src: null, err: S.extra.reliefErr || '' };
  const near = lon => { let b = 0; RL.pts.forEach((q, i) => { if (Math.abs(q.lon - lon) < Math.abs(RL.pts[b].lon - lon)) b = i; }); return RL.pts[b]; };
  return {
    src: RL.src, fine: RL.fine || null, n: RL.pts.length, min: RL.min, max: RL.max, err: S.extra.reliefErr || '',
    serras: RL.serras.map(q => ({ km0: RL.pts[q.a].d / 1000, km1: RL.pts[q.b].d / 1000, up: q.up, dh: q.dh, len: q.len })),
    runs: RL.cls.join('').replace(/(.)\1*/g, m => m[0] + 'x' + m.length + ' ').trim(), slices: RL.slices.length,
    hs: RL.pts.filter((q, i) => i % 40 === 0).map(q => +q.h.toFixed(2)),
    pts: RL.pts.map(q => [q.lon, q.h]),
    notas: [...document.querySelectorAll('#v-notes li')].map(l => l.textContent).filter(x => /Serra/.test(x)),
    legenda: (document.querySelector('#ruler-cap').textContent.match(/Relevo:.*?(?=ondulado)/) || [''])[0],
    custo: document.querySelector('#pref-cost').textContent,
    amostras: S.samples.map(s => s.rcls).join('')
  };
});
const tiles = o => o.log.requests.filter(u => /elevation-tiles-prod/.test(u));
const elev = o => o.log.requests.filter(u => /\/v1\/elevation/.test(u));
const serraOk = r => r.serras.length === 1 && r.serras[0].up === true && Math.abs(r.serras[0].dh - 400) <= 40 && r.serras[0].km0 > 70 && r.serras[0].km1 < 100;

(async () => {
  /* ---------- A: mapas de terreno respondendo ---------- */
  let base = null;
  {
    const o = await open({ viewport: { width: 1280, height: 900 } }); const p = o.page;
    try {
      await planTrip(p); await ready(p);
      const r = await state(p); base = r;
      console.log('A) MAPAS DE TERRENO', JSON.stringify({ src: r.src, fine: r.fine, pontosNaTela: r.n, de: Math.round(r.min), a: Math.round(r.max), serras: r.serras.map(q => `km ${q.km0.toFixed(1)}-${q.km1.toFixed(1)}: ${q.up ? 'subida' : q.up === false ? 'descida' : 'sobe e desce'} ${Math.round(q.dh)} m em ${(q.len / 1000).toFixed(1)} km`), classes: r.runs, pedacosNoMapa: r.slices }));
      console.log('   nota:', r.notas[0], '\n   legenda:', r.legenda, '\n   consumo:', r.custo);
      const tl = tiles(o);
      check(r.src === 'terreno' && r.fine.how === 'png' && r.fine.z >= 9 && r.fine.z <= 12, `altitude lida dos mapas de terreno (nível ${r.fine && r.fine.z}, ${r.fine && r.fine.n} pontos, um a cada ${r.fine && r.fine.step} m)`);
      check(tl.length === r.fine.tiles && new Set(tl).size === tl.length && tl.length <= 32, `${tl.length} imagens pedidas, uma vez cada, dentro do limite de 32`);
      check(elev(o).length === 0, 'nenhum pedido de altitude ao Open-Meteo');
      check(serraOk(r), 'uma serra, na Serra das Araras: subida de uns 400 m');
      check(/Serra perto de Piraí: subida de 400 m em 8,\d km/.test(r.notas[0] || ''), 'aviso de serra com o desnível e o comprimento');
      check(new RegExp(`com altitude lida a cada ${r.fine.step} m`).test(r.legenda), 'a legenda do gráfico diz de onde veio a altitude');
      check(/Altitude: mapas de terreno abertos \(\d+ imagens, um ponto a cada \d+ m\), sem limite de uso\./.test(r.custo) && !/altitude em/.test(r.custo), 'a conta de consumo não cobra a altitude do Open-Meteo');
      /* túnel e viaduto: o terreno tem +90 m e -70 m; o perfil do app fica perto da pista */
      const at = f => { const lon = TERR.lonAt(f); let b = r.pts[0]; for (const q of r.pts) if (Math.abs(q[0] - lon) < Math.abs(b[0] - lon)) b = q; return { h: b[1], pista: profAlt(lon), terreno: terrainAlt(lon, -22.6) }; };
      const tu = at(TERR.tunnel), vi = at(TERR.viaduct);
      console.log(`   túnel: terreno ${tu.terreno.toFixed(0)} m, pista ${tu.pista.toFixed(0)} m, app ${tu.h.toFixed(0)} m | viaduto: terreno ${vi.terreno.toFixed(0)} m, pista ${vi.pista.toFixed(0)} m, app ${vi.h.toFixed(0)} m`);
      check(r.fine.cuts === 2 && Math.abs(tu.h - tu.pista) <= 12 && Math.abs(vi.h - vi.pista) <= 12, 'morro sobre o túnel e vale sob o viaduto fora do perfil (2 cortes, diferença de até 12 m para a pista)');
      let worst = 0; for (const q of r.pts) worst = Math.max(worst, Math.abs(q[1] - profAlt(q[0])));
      check(worst <= 25, `perfil inteiro a até ${worst.toFixed(0)} m da pista`);
      /* leitura exata das imagens: os pontos que o app leu, contra os que a bancada gravou (todos os filtros de linha do PNG) */
      const key = /terrarium\/(\d+\/\d+\/\d+)\.png/.exec(tl[3])[1], [z, x, y] = key.split('/').map(Number);
      const px = [[0, 0], [255, 0], [17, 1], [100, 2], [200, 3], [3, 4], [128, 128], [77, 201], [255, 255], [0, 255]];
      const got = await p.evaluate(async ({ key, px }) => { const t = await window.__tempoNoCaminho.Terrain.tile(key); return { w: t.w, h: t.h, v: px.map(([a, b]) => t.data[b * t.w + a]) }; }, { key, px });
      const want = px.map(([a, b]) => { const [lon, lat] = tileLonLat(z, x, y, a, b), v = terrainAlt(lon, lat) + 32768; return Math.floor(v / 256) * 256 + Math.floor(v) % 256 + Math.floor((v - Math.floor(v)) * 256) / 256 - 32768; });
      const dif = Math.max(...want.map((v, i) => Math.abs(v - got.v[i])));
      check(got.w === 256 && got.h === 256 && dif < 1e-3, `imagem ${key} lida ponto a ponto (maior diferença ${dif.toExponential(1)} m)`);
      /* camada do mapa: um pedaço por sequência de mesma classe */
      await p.locator('#layer-chips button[data-layer=relevo]').click(); await p.waitForTimeout(600);
      const feats = await p.evaluate(() => { const cs = getComputedStyle(document.documentElement), v = n => cs.getPropertyValue(n).trim().toLowerCase(); const f = window.__tempoNoCaminho.MapCtl._gl().getSource('trip').serialize().data.features; return { n: f.length, serra: f.filter(q => String(q.properties.color).toLowerCase() === v('--a2')).length, pontos: f.reduce((s, q) => s + q.geometry.coordinates.length, 0) }; });
      check(feats.n === r.slices && feats.serra === 1 && feats.pontos > 300, `camada Relevo no mapa: ${feats.n} pedaços, 1 de serra`);
      await p.screenshot({ path: 'shots/v53-relevo-mapa.png' });
      /* segunda consulta do mesmo caminho: as imagens já estão na memória */
      const before = tl.length;
      const routeId = await p.evaluate(() => window.__tempoNoCaminho.S.routeId);
      if (await p.locator('#pill').isVisible()) await p.locator('#pill').click();
      await p.locator('#go').click();
      await p.locator('#draft-go').click();
      await p.waitForFunction(previous => window.__tempoNoCaminho.S.routeId !== previous, routeId);
      await ready(p);
      const r2 = await state(p);
      check(tiles(o).length === before && r2.src === 'terreno' && serraOk(r2), 'consulta repetida: nenhuma imagem pedida de novo');
    } catch (e) { check(false, 'A: ' + e.message.slice(0, 300)); await p.screenshot({ path: 'shots/v53-fail.png' }); }
    console.log('erros:', errs(o)); await o.browser.close();
  }

  /* ---------- B: celular, com a chave do Google ---------- */
  {
    const o = await open({ viewport: { width: 390, height: 844 }, dpr: 2, touch: true, dark: true }); const p = o.page;
    await p.addInitScript(() => { try { localStorage.setItem('tnc-gkey', 'AIza-x'); } catch (e) {} }); await p.reload();
    try {
      await planTrip(p); await ready(p);
      const r = await state(p);
      console.log('B) CELULAR, PREVISÃO DO GOOGLE', JSON.stringify({ src: r.src, fine: r.fine, serras: r.serras.length, amostras: r.amostras }), '\n   consumo:', r.custo);
      check(r.src === 'terreno' && serraOk(r) && elev(o).length === 0, 'relevo pelos mapas de terreno, sem pedido de altitude ao Open-Meteo');
      check(/Fonte horária principal · Google/.test(r.custo) && !/a altitude do caminho/.test(r.custo) && /Altitude: mapas de terreno abertos/.test(r.custo), 'conta de consumo: a altitude saiu do Open-Meteo');
      const i = r.amostras.indexOf('2');
      /* escolhe o trecho pela régua, com o teclado (a lista só mostra alguns trechos) */
      await p.evaluate(k => { const rc = document.querySelector('#ruler-chart'), key = q => rc.dispatchEvent(new KeyboardEvent('keydown', { key: q, bubbles: true })); key('Home'); for (let j = 0; j < k; j++) key('ArrowRight'); }, i); await p.waitForTimeout(500);
      const leitura = await p.evaluate(() => document.querySelector('#readout').innerText.replace(/\n+/g, ' | '));
      console.log('   leitura do trecho de serra:', leitura.slice(0, 330));
      check(i >= 0 && /m de altitude, subida de serra/.test(leitura), 'leitura do trecho: altitude e subida de serra');
      await p.locator('#sheetbar button[data-sheet=half]').click(); await p.waitForTimeout(900);
      await p.screenshot({ path: 'shots/v53-celular-grafico.png' });
    } catch (e) { check(false, 'B: ' + e.message.slice(0, 300)); await p.screenshot({ path: 'shots/v53-fail-b.png' }); }
    console.log('erros:', errs(o)); await o.browser.close();
  }

  /* ---------- C: mapas de terreno fora do ar ---------- */
  for (const [opt, motivo, nome] of [[{ noTerrain: true }, 'sem conexão com o servidor', 'sem resposta'], [{ terrain403: true }, 'o servidor respondeu 403', 'recusa do servidor']]) {
    const o = await open(Object.assign({ viewport: { width: 1280, height: 900 } }, opt)); const p = o.page;
    try {
      await planTrip(p); await ready(p);
      const r = await state(p);
      console.log(`C) MAPAS DE TERRENO FORA (${nome})`, JSON.stringify({ src: r.src, pontos: r.n, serras: r.serras.length, motivo: r.err }), '\n   legenda:', r.legenda, '\n   consumo:', r.custo.slice(-190));
      check(r.src === 'om' && r.n === 200 && r.err === motivo, `reserva: altitude em 200 pontos do Open-Meteo (motivo: ${r.err})`);
      check(elev(o).length === 2 && tiles(o).length >= 1 && tiles(o).length <= 12, `${elev(o).length} pedidos de altitude ao Open-Meteo, depois de ${tiles(o).length} tentativas nos mapas de terreno`);
      check(r.serras.length >= 1 && r.serras.some(q => q.up === true && Math.abs(q.dh - 400) <= 60), 'a serra continua aparecendo');
      check(/com altitude em 200 pontos/.test(r.legenda), 'a legenda diz que a altitude veio em 200 pontos');
      check(new RegExp(`a altitude em 200 pontos\\)\\..*Mapas de terreno fora desta consulta \\(${motivo}\\); a altitude veio do Open-Meteo, em 200 pontos\\.`).test(r.custo), 'a conta de consumo explica a troca');
    } catch (e) { check(false, 'C: ' + e.message.slice(0, 300)); }
    console.log('erros:', errs(o)); await o.browser.close();
  }

  /* ---------- C2: o primeiro endereço dos mapas de terreno não responde; o segundo, sim ---------- */
  {
    const o = await open({ viewport: { width: 1280, height: 900 }, terrainAltOnly: true }); const p = o.page;
    try {
      await planTrip(p); await ready(p);
      const r = await state(p), tl = tiles(o), h1 = tl.filter(u => /\/\/s3\.amazonaws\.com\//.test(u)).length, h2 = tl.filter(u => /\/\/elevation-tiles-prod\.s3\.amazonaws\.com\//.test(u)).length;
      console.log('C2) SÓ O SEGUNDO ENDEREÇO RESPONDE', JSON.stringify({ src: r.src, serras: r.serras.length, tentativasNoPrimeiro: h1, imagensDoSegundo: h2 }));
      check(r.src === 'terreno' && serraOk(r) && h1 >= 1 && h1 <= 6 && h2 === r.fine.tiles && elev(o).length === 0, `o app passa para o segundo endereço depois de ${h1} tentativas e lê as ${h2} imagens`);
    } catch (e) { check(false, 'C2: ' + e.message.slice(0, 300)); }
    console.log('erros:', errs(o)); await o.browser.close();
  }

  /* ---------- D: navegador sem DecompressionStream (lê pelo canvas) ---------- */
  {
    const o = await open({ viewport: { width: 1280, height: 900 } }); const p = o.page;
    await p.addInitScript(() => { try { delete window.DecompressionStream; } catch (e) {} }); await p.reload();
    try {
      await planTrip(p); await ready(p);
      const r = await state(p);
      const dif = base && r.hs.length === base.hs.length ? Math.max(...r.hs.map((v, i) => Math.abs(v - base.hs[i]))) : NaN;
      console.log('D) SEM DecompressionStream', JSON.stringify({ src: r.src, how: r.fine && r.fine.how, serras: r.serras.length, difParaA: dif }));
      check(await p.evaluate(() => typeof DecompressionStream === 'undefined'), 'navegador da bancada sem DecompressionStream');
      check(r.src === 'terreno' && r.fine.how === 'canvas' && serraOk(r) && dif < 0.01, `leitura pelo canvas, com o mesmo perfil (diferença ${dif} m)`);
    } catch (e) { check(false, 'D: ' + e.message.slice(0, 300)); }
    console.log('erros:', errs(o)); await o.browser.close();
  }
  console.log(fails ? `FALHA: ${fails} conferência(s) fora do esperado` : 'v30: tudo dentro do esperado');
})();
