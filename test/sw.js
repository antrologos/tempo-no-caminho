/* Versão 4.5: o service worker guarda as imagens de altitude num depósito que passa de uma versão do app para a outra.
   Roda sem navegador, com um armazenamento e uma rede de mentira. */
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../src/sw.js'), 'utf8');
let fails = 0; const check = (ok, what) => { console.log((ok ? 'ok    ' : 'FALHA ') + what); if (!ok) fails++; };
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const stores = new Map(), net = [], handlers = {};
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
  const fetch = async req => { net.push(req.url); if (/falha/.test(req.url)) throw new TypeError('Failed to fetch'); return mkRes(req.url, !/403/.test(req.url)); };
  const self = { location: { origin: 'https://antrologos.github.io' }, addEventListener: (t, f) => { handlers[t] = f; }, skipWaiting: async () => {}, clients: { claim: async () => {} } };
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
  /* 5) troca de versão: apaga os depósitos da versão anterior e mantém o de altitude */
  stores.set('tnc-v15-app', new Map([['x', 1]])); stores.set('tnc-v15-dados', new Map()); stores.set(V + '-app', new Map());
  let done; handlers.activate({ waitUntil: p => { done = p; } }); await done;
  check(!stores.has('tnc-v15-app') && !stores.has('tnc-v15-dados') && stores.has(V + '-app') && stores.has('tnc-terreno') && stores.get('tnc-terreno').size >= 140, `ativação da ${V}: depósitos antigos apagados, o de altitude mantido`);
  console.log(fails ? `FALHA: ${fails} conferência(s) fora do esperado` : 'service worker: tudo dentro do esperado');
  process.exit(fails ? 1 : 0);
})();
