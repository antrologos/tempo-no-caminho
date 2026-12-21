/* Versão 4.5: o service worker guarda as imagens de altitude num depósito que passa de uma versão do app para a outra.
   Roda sem navegador, com um armazenamento e uma rede de mentira. */
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../src/sw.js'), 'utf8');
let fails = 0; const check = (ok, what) => { console.log((ok ? 'ok    ' : 'FALHA ') + what); if (!ok) fails++; };
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const stores = new Map(), net = [], handlers = {}, policies = [];
  const store = name => {
    if (!stores.has(name)) stores.set(name, new Map());
    const m = stores.get(name);
    return { put: async (req, res) => { m.set(req.url, res); }, keys: async () => [...m.keys()].map(url => ({ url })), delete: async k => m.delete(k.url), addAll: async () => {} };
  };
  const caches = {
    open: async name => store(name), keys: async () => [...stores.keys()], delete: async name => stores.delete(name),
    match: async req => { for (const m of stores.values()) if (m.has(req.url)) return m.get(req.url); return undefined; }
  };
  const mkRes = (url, ok = true) => ({ ok, type: 'cors', url, clone() { return mkRes(url, ok); } });
  let offline = false;
  const fetch = async (req, options) => {
    net.push(req.url); policies.push(options?.cache);
    if (offline || /falha/.test(req.url)) throw new TypeError('Failed to fetch');
    return mkRes(req.url, !/403/.test(req.url));
  };
  const scope = 'https://antrologos.github.io/tempo-no-caminho/';
  const self = { location: { origin: 'https://antrologos.github.io' }, registration: {scope}, addEventListener: (t, f) => { handlers[t] = f; }, skipWaiting: async () => {}, clients: { claim: async () => {} } };
  new Function('self', 'caches', 'fetch', 'URL', 'setTimeout', src)(self, caches, fetch, URL, setTimeout);
  const V = /const V = '([^']+)'/.exec(src)[1];
  const get = async url => { let out; const e = { request: { url, method: 'GET', mode: 'cors' }, respondWith: p => { out = p; } }; handlers.fetch(e); return out ? { handled: true, res: await out.then(r => r, err => ({ erro: err.message })) } : { handled: false }; };

  /* 1) imagem de altitude: primeiro pela rede, depois do depósito, pelos dois endereços */
  const A = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/11/776/1156.png', B = 'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/11/777/1156.png';
  for (const u of [A, B]) {
    const r1 = await get(u); await sleep(20); const n1 = net.length; const r2 = await get(u);
    check(r1.handled && r1.res.ok && r2.res.ok && net.length === n1 && net.filter(x => x === u).length === 1, `${new URL(u).hostname}: a segunda leitura vem do depósito, sem rede`);
  }
  check(stores.has('tnc-terreno') && stores.get('tnc-terreno').size === 2, 'as duas imagens ficaram no depósito tnc-terreno');
  /* 2) outro arquivo do mesmo servidor, fora da pasta de altitude: o service worker não se mete */
  check(!(await get('https://s3.amazonaws.com/outro-deposito/arquivo.png')).handled, 'outros endereços da Amazon passam direto');
  /* 3) falha de rede e recusa não ficam guardadas */
  const f = await get('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/11/1/falha.png'), g = await get('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/11/1/403.png'); await sleep(20);
  check(f.res.erro === 'Failed to fetch' && g.res.ok === false && stores.get('tnc-terreno').size === 2, 'falha de rede e resposta 403 não entram no depósito');
  /* 4) limite: no máximo 150 imagens */
  for (let i = 0; i < 170; i++) await get(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/${i}/7.png`);
  await sleep(200);
  check(stores.get('tnc-terreno').size <= 150 && stores.get('tnc-terreno').size >= 140, `depósito aparado: ${stores.get('tnc-terreno').size} imagens`);
  /* 5) buscas de endereço não usam cache HTTP nem Cache Storage, mesmo
     quando uma aba antiga não solicita explicitamente no-store. */
  const photon = 'https://photon.komoot.io', search = photon + '/api/?q=Rua+do+Teste&lat=-20&lon=-45';
  const reverse = photon + '/reverse?lat=-20&lon=-45';
  for (const u of [search, photon + '/api?q=Rua', photon + '/reverse?q=Rua']) {
    const r = await get(u);
    check(r.handled && r.res.ok && policies.at(-1) === 'no-store' && !await caches.match({url:u}),
      'texto digitado passa pela rede sem armazenamento em ' + new URL(u).pathname);
  }
  await get(reverse);
  check(stores.get(V + '-lugares')?.has(reverse), 'consulta reversa guardada para reabertura offline');
  // Até se já houver uma cópia, não a entregar como sugestão.
  await store('tnc-v28-lugares').put({url:search}, mkRes(search));
  offline = true;
  check((await get(search)).res.erro === 'Failed to fetch', 'busca offline não reaproveita uma consulta antiga');
  check((await get(reverse)).res.ok, 'consulta reversa preservada offline');
  offline = false;
  /* 6) a Weather API sempre exige rede e não deixa consultas no cache. */
  const weather = 'https://weather.googleapis.com/v1/forecast/hours:lookup?location.latitude=-20&location.longitude=-45';
  check((await get(weather)).res.ok && policies.at(-1) === 'no-store' && !await caches.match({url:weather}),
    'Weather API sem cache HTTP nem armazenamento local');
  await store('tnc-v15-dados').put({url:weather}, mkRes(weather));
  offline = true;
  check((await get(weather)).res.erro === 'Failed to fetch', 'sem rede, a Weather API não reaproveita respostas antigas');
  offline = false;
  const local = scope + 'local/index.html';
  await get(local + '?lat=-20&lon=-45');
  check(stores.get(V + '-app')?.has(local) && !await caches.match({url:local + '?lat=-20&lon=-45'}),
    'a tela local é armazenada sem parâmetros de navegação');
  offline = true;
  check((await get(scope + 'local/')).res.url === local, 'a pasta local/ também reabre sem conexão');
  check(!(await get(scope + 'ponto/index.html')).handled, 'o endereço antigo é independente da previsão local');
  offline = false;
  /* 7) troca de versão: apaga os depósitos da versão anterior e mantém o de altitude */
  stores.set('tnc-v15-app', new Map([['x', 1]])); stores.set('tnc-v15-dados', new Map()); stores.set(V + '-app', new Map());
  let done; handlers.activate({ waitUntil: p => { done = p; } }); await done;
  check(!stores.has('tnc-v28-lugares') && !await caches.match({url:search}) && stores.get(V + '-lugares')?.has(reverse),
    'ativação remove buscas de 5.8 e mantém nomes da versão atual');
  check(!stores.has('tnc-v15-app') && !stores.has('tnc-v15-dados') && stores.has(V + '-app') && stores.has('tnc-terreno') && stores.get('tnc-terreno').size >= 140, `ativação da ${V}: depósitos antigos apagados, o de altitude mantido`);
  console.log(fails ? `FALHA: ${fails} conferência(s) fora do esperado` : 'service worker: tudo dentro do esperado');
  process.exit(fails ? 1 : 0);
})();
