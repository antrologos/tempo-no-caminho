/* Versões 4.6 e 4.7: estatísticas de uso (GoatCounter), com as cidades de origem e destino e as estradas principais.
   Confere o que sairia do aparelho: a abertura, os aparelhos por semana e por mês sem identificador, a busca descrita só por
   faixas, as funções e as falhas, a fila (no máximo uns 3 envios por segundo), a escolha de não enviar, o pedido de "não
   rastrear" do navegador e que nada sai de uma cópia que não seja o site publicado.
   A bancada finge ser o site publicado definindo window.TNC_STATS_TEST antes de o app carregar. */
const { open, planTrip } = require('./harness2');
const errs = o => JSON.stringify(o.log.errors.filter(e => !/Failed to load resource/.test(e)).slice(0, 5));
let fails = 0;
const check = (ok, what) => { console.log((ok ? 'ok    ' : 'FALHA ') + what); if (!ok) fails++; };
const FORCE = () => {
  const test = window.TNC_STATS_TEST = { site: 'teste', sent: [] };
  const beacon = navigator.sendBeacon.bind(navigator);
  navigator.sendBeacon = (url, data) => {
    if(new URL(url,location.href).hostname==='teste.goatcounter.com') test.sent.push(performance.now());
    return beacon(url,data);
  };
};
const P = 'tempo-no-caminho · ';
const hits = o => (o.log.stats || []).map(h => { const u = new URL(h.url), q = Object.fromEntries(u.searchParams); return Object.assign({ host: u.hostname, method: h.method, at: h.at, headers: h.headers }, q); });
const names = o => hits(o).map(h => h.p);
// O terreno pode concluir depois da previsão. As asserções verificam o
// conteúdo e os duplicados mesmo se a espera limitada terminar sem o evento.
const waitHit = async (o, prefix) => {
  const end = Date.now()+15000;
  while(Date.now()<end && !names(o).some(name=>name.startsWith(P+prefix))) await o.page.waitForTimeout(100);
};
const menu = async p => { await p.locator('[data-menu]:visible').first().click(); await p.waitForTimeout(400); };
const closeMenu = async p => { await p.locator('#drawer-close').click(); await p.waitForTimeout(300); };
const status = p => p.evaluate(() => ({ sel: document.querySelector('#stats-pref').value, dis: document.querySelector('#stats-pref').disabled, txt: document.querySelector('#stats-status').textContent }));
/* nada que localize a pessoa: sem coordenadas, sem hora marcada, sem chave; nomes de cidade só nos eventos de origem,
   destino e rota */
const PLACE_EV = /^tempo-no-caminho · (origem|destino|rota): /;
const versionEvent = P + 'versão ' + require('../package.json').version.replace(/\.0$/, '');
const leaks = (o, extra = []) => hits(o).filter((h,i) => {
  // A versão exata do pacote pode ter duas casas após o ponto. Validar
  // todos os outros valores, inclusive no próprio evento de versão.
  const params = new URL(o.log.stats[i].url).searchParams;
  const all = [...params].map(([k,v])=>k+'='+(k==='p' && v===versionEvent ? '' : v)).join('&');
  return /-?\d{1,3}\.\d{2,}/.test(all) || /\d\d:\d\d|aiza/i.test(all) || (!PLACE_EV.test(h.p) && /rio|janeiro|paulo|varginha/i.test(all)) || extra.some(x => all.includes(x))
    || Object.keys(h).some(k => !['host', 'method', 'at', 'headers', 'p', 't', 'e', 'ns', 'r', 's', 'rnd'].includes(k));
});

(async () => {
  /* ---------- A: computador, site publicado (simulado) ---------- */
  {
    const o = await open({ viewport: { width: 1280, height: 900 } }); const p = o.page;
    await p.addInitScript(FORCE); await p.reload();
    // A fila envia um evento por vez. Sob carga a quinta requisição pode
    // chegar depois de 2,5 s. Verifique a entrega antes de ler a contagem.
    await waitHit(o,'aparelhos: ativo no mês');
    try {
      const h0 = hits(o);
      console.log('A) ABERTURA', JSON.stringify(h0.map(h => [h.p, h.t || '', h.e || '', h.ns || '', h.s || ''])));
      const pv = h0.find(h => h.p === '/tempo-no-caminho/');
      check(!!pv && pv.t === 'Tempo no caminho' && !pv.e && !pv.ns && /^\d+,\d+,\d+(\.\d+)?$/.test(pv.s) && !pv.r, 'abertura contada como a página "/tempo-no-caminho/", com o tamanho da tela e sem origem (aberto direto)');
      check(h0.some(h => h.p === P + 'versão ' + require('../package.json').version.replace(/\.0$/, '') && h.e === 'true' && !h.ns), 'versão contada como evento, uma vez por visita');
      check(['aparelhos: novo', 'aparelhos: ativo na semana', 'aparelhos: ativo no mês'].every(n => h0.some(h => h.p === P + n && h.e === 'true' && h.ns === '1')), 'aparelho novo, ativo na semana e ativo no mês');
      check(h0.every(h => h.p === '/tempo-no-caminho/' || h.p.startsWith(P)), 'tudo leva "tempo-no-caminho" no nome (o painel é o mesmo de outros sites)');
      check(h0.every(h => h.host === 'teste.goatcounter.com'), 'tudo vai para o painel do app no GoatCounter');
      // Medir a saída no navegador. Sob carga, o processo de testes pode
      // receber duas interceptações juntas mesmo com a fila espaçada.
      const sent = await p.evaluate(()=>window.TNC_STATS_TEST.sent);
      const gaps = sent.slice(1).map((t, i) => t - sent[i]);
      check(sent.length >= h0.length && gaps.length>=4 && gaps.every(g => g >= 250),
        `fila: intervalo mínimo entre envios de ${Math.min(...gaps)} ms (o servidor aceita uns 4 por segundo)`);
      const ls = await p.evaluate(() => JSON.parse(localStorage.getItem('tnc-stats')));
      console.log('   guardado no aparelho:', JSON.stringify(ls));
      check(Object.keys(ls).sort().join() === 'month,seen,week' && /^\d{4}-S\d\d$/.test(ls.week) && /^\d{4}-\d\d$/.test(ls.month), 'no aparelho, só a marca de "já contado" e a semana e o mês da última contagem');
      /* busca */
      await planTrip(p); await p.waitForTimeout(6000);
      await waitHit(o,'relevo: ');
      const bus = hits(o).filter(h => h.p.startsWith(P + 'busca: '));
      console.log('   busca:', JSON.stringify(bus.map(h => h.p)));
      check(bus.length === 1 && bus[0].p === P + 'busca: carro, mais de 400 km, para amanhã, previsão dos modelos, rota do OpenStreetMap' && bus[0].ns === '1', 'uma contagem por busca, descrita por faixas');
      const pl = hits(o).filter(h => PLACE_EV.test(h.p)).map(h => h.p);
      console.log('   cidades:', JSON.stringify(pl));
      check(pl.length === 3 && pl[0] === P + 'origem: Rio de Janeiro (RJ)' && pl[1] === P + 'destino: São Paulo (SP)' && /^tempo-no-caminho · rota: Rio de Janeiro \(RJ\) → São Paulo \(SP\)(, pela .+)?$/.test(pl[2]), 'origem, destino e rota pela cidade e o estado');
      const rev = o.log.requests.filter(u => /photon.*\/reverse/.test(u)).map(u => new URL(u).searchParams).filter(q => [q.get('lat'), q.get('lon')].every(v => Math.abs(+v * 100 - Math.round(+v * 100)) < 1e-6));
      check(rev.length === 2, `a cidade foi pedida ao serviço de lugares com o ponto arredondado (${rev.map(q => +q.get('lat') + ',' + +q.get('lon')).join(' e ')})`);
      check(names(o).includes(P + 'relevo: mapas de terreno'), 'relevo: mapas de terreno funcionando');
      /* funções, uma vez por abertura */
      for (const k of [0, 1]) { await p.locator('#layer-chips button[data-layer=vento]').click(); await p.waitForTimeout(150); await p.locator('#layer-chips button[data-layer=chuva]').click(); await p.waitForTimeout(150); }
      await p.locator('#dtabs button[data-tab=grafico]').click(); await p.waitForTimeout(1500);
      await waitHit(o,'função: aba gráfico');
      const f = names(o).filter(n => n.startsWith(P + 'função: '));
      console.log('   funções:', JSON.stringify(f));
      check(f.filter(n => n === P + 'função: camada vento').length === 1 && f.includes(P + 'função: aba gráfico'), 'camada e aba contadas uma vez por abertura');
      /* outra rota: o app refaz a busca para a rota alternativa */
      const alt = await p.locator('#alts .alt[aria-pressed=false]').count();
      if (alt) { await p.locator('#alts .alt[aria-pressed=false]').first().click(); await p.waitForTimeout(5000); }
      const bus2 = hits(o).filter(h => h.p.startsWith(P + 'busca: '));
      check(!alt || (bus2.length === 2 && /, rota alternativa$/.test(bus2[1].p)), alt ? `rota alternativa: ${bus2[1] && bus2[1].p}` : 'sem rota alternativa nesta bancada');
      const lk = leaks(o);
      check(lk.length === 0, `${hits(o).length} envios, nenhum com lugar, coordenada, horário, chave ou campo fora da lista` + (lk.length ? ': ' + JSON.stringify(lk.map(h => h.p)) : ''));
      check(hits(o).every(h => !/#/.test(h.headers.referer || '')), 'o endereço da página que vai junto não leva a viagem (a parte depois do #)');
      /* segunda abertura na mesma semana: a página conta, os aparelhos não */
      const n0 = hits(o).length; await p.reload(); await p.waitForTimeout(2500);
      const h1 = hits(o).slice(n0).map(h => h.p);
      console.log('   reabertura:', JSON.stringify(h1));
      check(h1.includes('/tempo-no-caminho/') && !h1.some(n => n.startsWith(P + 'aparelhos: ')), 'reabertura na mesma semana: conta a abertura, não o aparelho');
      /* sem as cidades */
      await menu(p);
      const s1 = await status(p); console.log('   menu:', JSON.stringify(s1));
      check(s1.sel === 'all' && !s1.dis && /contagens e as cidades/.test(s1.txt), 'menu mostra que este aparelho envia as contagens e as cidades');
      await p.selectOption('#stats-pref', 'counts'); await p.waitForTimeout(200); await closeMenu(p);
      const nc = hits(o).length;
      await p.evaluate(() => document.querySelector('#go').click()); await p.waitForTimeout(2500);
      await p.evaluate(() => { const b = document.querySelector('#draft-go'); if (b && b.offsetParent) b.click(); });
      await p.waitForTimeout(5000);
      const hc = hits(o).slice(nc).map(h => h.p);
      console.log('   sem as cidades:', JSON.stringify(hc));
      check(hc.some(n => n.startsWith(P + 'busca: ')) && !hc.some(n => PLACE_EV.test(n)), '"Enviar só as contagens": a busca conta, as cidades não saem');
      /* desligar no menu */
      await menu(p);
      await p.selectOption('#stats-pref', 'off'); await p.waitForTimeout(200);
      const s2 = await status(p); await closeMenu(p);
      const n1 = hits(o).length;
      /* nova busca (o formulário está recolhido: o clique vai direto no botão) */
      await p.evaluate(() => document.querySelector('#go').click()); await p.waitForTimeout(2500);
      await p.evaluate(() => { const b = document.querySelector('#draft-go'); if (b && b.offsetParent) b.click(); });
      await p.waitForTimeout(5000); await p.reload(); await p.waitForTimeout(2500);
      const ls2 = await p.evaluate(() => JSON.parse(localStorage.getItem('tnc-stats')));
      check(s2.sel === 'off' && /Nada é enviado/.test(s2.txt) && hits(o).length === n1 && ls2.on === false, `"Não enviar": nada sai (nem busca nem abertura depois de recarregar), e a escolha fica guardada (${hits(o).length - n1} envios)`);
      await p.screenshot({ path: 'shots/v54-menu.png' });
    } catch (e) { check(false, 'A: ' + e.message.slice(0, 300)); await p.screenshot({ path: 'shots/v54-fail.png' }); }
    console.log('erros:', errs(o)); await o.browser.close();
  }

  /* ---------- B: navegador que pede para não ser rastreado ---------- */
  {
    const o = await open({ viewport: { width: 390, height: 844 }, dpr: 2, touch: true }); const p = o.page;
    await p.addInitScript(FORCE); await p.addInitScript(() => { Object.defineProperty(Navigator.prototype, 'globalPrivacyControl', { get: () => true }); });
    await p.reload(); await p.waitForTimeout(2500);
    try {
      const n0 = hits(o).length;
      await planTrip(p); await p.waitForTimeout(4000);
      check(n0 === 0 && hits(o).length === 0, 'com o pedido de "não rastrear", nada sai: nem a abertura nem a busca');
      await menu(p);
      const s = await status(p); console.log('B) MENU', JSON.stringify(s));
      check(s.sel === 'off' && /pede para não ser rastreado/.test(s.txt), 'o menu explica por que nada é enviado');
      await p.selectOption('#stats-pref', 'all'); await p.waitForTimeout(2500);
      const s2 = await status(p);
      check(s2.sel === 'all' && names(o).includes('/tempo-no-caminho/'), 'se a pessoa escolher enviar, passa a enviar');
      await p.screenshot({ path: 'shots/v54-menu-celular.png' });
    } catch (e) { check(false, 'B: ' + e.message.slice(0, 300)); }
    console.log('erros:', errs(o)); await o.browser.close();
  }

  /* ---------- C: cópia que não é o site publicado (arquivo aberto no aparelho, ou um teste) ---------- */
  {
    const o = await open({ viewport: { width: 1280, height: 900 } }); const p = o.page;
    try {
      await p.waitForTimeout(1500); await planTrip(p); await p.waitForTimeout(4000);
      await menu(p); const s = await status(p);
      console.log('C) CÓPIA LOCAL', JSON.stringify(s));
      check(hits(o).length === 0 && s.dis && /só o site publicado envia/.test(s.txt), 'nada sai de uma cópia local, e o menu diz isso');
    } catch (e) { check(false, 'C: ' + e.message.slice(0, 300)); }
    console.log('erros:', errs(o)); await o.browser.close();
  }

  /* ---------- D: celular com a chave do Google, acompanhamento e falhas ---------- */
  {
    const o = await open({ viewport: { width: 390, height: 844 }, dpr: 2, touch: true, noTerrain: true }); const p = o.page;
    await p.addInitScript(FORCE); await p.addInitScript(() => { try { localStorage.setItem('tnc-gkey', 'AIza-x'); } catch (e) {} });
    await p.reload(); await p.waitForTimeout(2000);
    const ctx = p.context(); await ctx.grantPermissions(['geolocation']);
    try {
      await planTrip(p, { dayOffset: 0, time: '23:00' }); await p.waitForTimeout(6500);
      await waitHit(o,'relevo: ');
      const bus = hits(o).filter(h => h.p.startsWith(P + 'busca: ')).map(h => h.p);
      console.log('D) BUSCA COM O GOOGLE', JSON.stringify(bus), JSON.stringify(names(o).filter(n => PLACE_EV.test(n))));
      check(bus.length === 1 && /^tempo-no-caminho · busca: carro, mais de 400 km, para (hoje|agora), previsão do Google, rota do Google$/.test(bus[0]), 'busca com a previsão e a rota do Google');
      check(names(o).includes(P + 'relevo: Open-Meteo, porque os mapas de terreno falharam (sem conexão com o servidor)'), 'falha dos mapas de terreno contada, com o motivo');
      const at = await p.evaluate(() => { const s = window.__tempoNoCaminho.S.samples[3]; return { latitude: s.lat, longitude: s.lon, accuracy: 12 }; });
      await ctx.setGeolocation(at); await p.locator('#live-btn').click();
    // O sensor precisa emitir uma posição nova depois de iniciar a escuta.
    await ctx.setGeolocation(at); await p.waitForTimeout(2000);
      check(names(o).includes(P + 'função: acompanhamento'), 'acompanhamento contado');
      await p.locator('#lm-stop').click().catch(() => {});
      const lk = leaks(o, ['AIza-x']);
      check(lk.length === 0, `${hits(o).length} envios, nenhum com lugar, coordenada, horário ou chave`);
    } catch (e) { check(false, 'D: ' + e.message.slice(0, 300)); await p.screenshot({ path: 'shots/v54-fail-d.png' }); }
    console.log('erros:', errs(o)); await o.browser.close();
  }

  /* ---------- E: falha da previsão do Google ---------- */
  {
    const o = await open({ viewport: { width: 1280, height: 900 }, noGoogle: true }); const p = o.page;
    await p.addInitScript(FORCE); await p.addInitScript(() => { try { localStorage.setItem('tnc-gkey', 'AIza-x'); } catch (e) {} });
    await p.reload(); await p.waitForTimeout(2000);
    try {
      await planTrip(p); await p.waitForTimeout(6000);
      const n = names(o).filter(x => /^tempo-no-caminho · (falha|busca): /.test(x));
      console.log('E) GOOGLE FORA', JSON.stringify(n));
      check(n.includes(P + 'falha: previsão do Google'), 'falha da previsão do Google contada');
      check(n.some(x => /^tempo-no-caminho · busca: .*previsão dos modelos, rota do Google$/.test(x)), 'a busca diz que valeram os modelos (a rota do Google respondeu)');
    } catch (e) { check(false, 'E: ' + e.message.slice(0, 300)); }
    console.log('erros:', errs(o)); await o.browser.close();
  }
  if(fails) process.exitCode=1;
  console.log(fails ? `FALHA: ${fails} conferência(s) fora do esperado` : 'v31: tudo dentro do esperado');
})();
