// Sessão e mapa simulados. Este teste não lê chaves reais nem acessa a rede.
'use strict';
const assert = require('node:assert/strict');
const { EventEmitter } = require('node:events');
const path = require('node:path');
const vm = require('node:vm');
const src = require('node:fs').readFileSync(path.join(__dirname, '../src/ponto/point-map.js'), 'utf8');
const OPEN = 'https://tiles.openfreemap.org/styles/liberty';
const KEY = 'chave-teste+12345678';
const EXP = Math.floor(Date.now() / 1000) + 86400;
const STORE = 'tnc-gmap-v1';

function fixture() {
  const store = new Map([['tnc-gkey', KEY]]);
  const location = {origin:'https://exemplo.local'};
  const window = Object.assign(new EventEmitter(), {location, parent:{location, PontoHost:{}}});
  window.addEventListener = window.on;
  window.removeEventListener = window.off;
  const events = [], requests = [], notices = [], timers = new Map();
  let next = 0;
  const container = {appendChild(el){ this.credit = el; }};
  const map = Object.assign(new EventEmitter(), {
    getContainer: () => container,
    getBounds: () => ({getNorth:()=>-22, getSouth:()=>-23, getWest:()=>-44, getEast:()=>-43}),
    getZoom: () => 10.6,
    setStyle(style, options) {
      assert.equal(style, OPEN);
      assert.equal(options.diff, false);
      events.push('mapa aberto');
    }
  });
  const context = {
    window, AbortController, notify: m => notices.push(m),
    localStorage:{getItem:k=>store.get(k) || null, setItem:(k,v)=>store.set(k,v)},
    document:{createElement:()=>({style:{}, remove(){ delete container.credit; }})},
    setTimeout(fn, ms) { timers.set(++next, {fn, ms}); return next; },
    clearTimeout(id) { timers.delete(id); },
    fetch(url, options) {
      const u = new URL(url);
      requests.push({u, options});
      const json = u.pathname.endsWith('/createSession') ? {session:'sessão+/&', expiry:String(EXP)} :
        {copyright:'© Dados do mapa 2026'};
      return {ok:true, json:()=>json};
    }
  };
  const base = vm.runInNewContext(src + '\nPointBase', context);
  function bind() {
    base.bind(map, () => {
      assert.equal(base.google(), false);
      events.push('previsão limpa');
    });
  }
  function move() {
    const [id, {fn}] = [...timers].find(([,t]) => t.ms < 2000);
    timers.delete(id);
    return fn();
  }
  return { base, context, window, store, requests, events, notices, timers, map, container, bind, move };
}

(async () => {
  for (const mode of ['sem chave', 'aba', 'sem host', 'origem externa']) {
    const t = fixture();
    if (mode === 'sem chave') t.store.clear();
    if (mode === 'aba') t.window.parent = t.window;
    if (mode === 'sem host') delete t.window.parent.PontoHost;
    if (mode === 'origem externa') Object.defineProperty(t.window.parent, 'location', {get(){throw Error('origem externa');}});
    assert.equal(await t.base.init(), OPEN, mode);
    t.bind();
    assert.equal(t.base.google(), false);
    assert.equal(t.requests.length + t.events.length + t.notices.length, 0);
  }
  {
    const t = fixture();
    t.store.set(STORE, JSON.stringify({'d:12345678':{token:'noite',exp:EXP}, 'l:12345678':{token:'expirou',exp:1}}));
    const style = await t.base.init();
    assert.equal(t.base.google(), true);
    const {u, options} = t.requests[0];
    assert.equal(u.origin + u.pathname, 'https://tile.googleapis.com/v1/createSession');
    assert.equal(u.searchParams.get('key'), KEY);
    assert.equal(options.method, 'POST');
    assert.equal(JSON.parse(options.body).mapType, 'roadmap');
    const tile = new URL(style.sources.gmap.tiles[0]);
    assert.equal(tile.searchParams.get('key'), KEY);
    assert.equal(tile.searchParams.get('session'), 'sessão+/&');
    assert.equal(style.layers[0].source, 'gmap');
    assert.equal(JSON.parse(t.store.get(STORE))['d:12345678'].token, 'noite');
    t.bind();
    t.map.emit('moveend');
    await t.move();
    assert.equal(t.requests.length, 2);
    const viewport = t.requests[1].u;
    assert.equal(viewport.pathname, '/tile/v1/viewport');
    assert.equal(viewport.searchParams.get('session'), 'sessão+/&');
    assert.equal(viewport.searchParams.get('zoom'), '12');
    assert.equal(viewport.searchParams.get('west'), '-44.0000');
    assert.equal(t.container.credit.textContent, 'Google Maps · © Dados do mapa 2026');
    t.map.emit('error', {sourceId:'radar'});
    assert.equal(t.base.google(), true);
    t.map.emit('error', {sourceId:'gmap'});
    assert.deepEqual(t.events, ['previsão limpa', 'mapa aberto']);
    assert.equal(t.container.credit, undefined);
    assert.equal(t.notices.length, 1);
    assert.equal(t.timers.size, 0);
    assert.equal(t.window.listenerCount('storage'), 0);
  }
  {
    const t = fixture();
    t.store.set(STORE, JSON.stringify({'l:12345678':{token:'dia',exp:EXP}}));
    const style = await t.base.init();
    assert.match(style.sources.gmap.tiles[0], /session=dia&/);
    assert.equal(t.requests.length, 0);
    t.bind();
    t.store.delete('tnc-gkey');
    assert.equal(t.base.google(), false);
    t.window.emit('storage', {key:'tnc-gkey'});
    assert.deepEqual(t.events, ['previsão limpa', 'mapa aberto']);
    assert.equal(t.requests.length, 0);
  }
  for (const mode of ['erro', 'mudança de chave', 'expirada']) {
    const t = fixture();
    t.context.fetch = () => {
      if (mode === 'erro') throw new Error(KEY);
      if (mode === 'mudança de chave') t.store.set('tnc-gkey','outra');
      return {ok:true,json:()=>({session:'inválida',expiry:mode==='expirada'?1:EXP})};
    };
    assert.equal(await t.base.init(), OPEN);
    t.bind();
    assert.equal(t.base.google(), false);
    assert.equal(t.store.has(STORE), false);
    assert.equal(t.notices.length, 1);
    assert.ok(!t.notices[0].includes(KEY));
  }
  {
    const t = fixture();
    await t.base.init();
    t.base.disable();
    assert.equal(t.base.google(), false);
    assert.equal(t.timers.size, 0);
  }
  {
    const t = fixture();
    await t.base.init();
    t.bind();
    t.context.fetch = () => ({ok:false});
    await t.move();
    assert.deepEqual(t.events, ['previsão limpa', 'mapa aberto']);
  }
  {
    const t = fixture();
    await t.base.init();
    t.bind();
    const old = t.move();
    t.map.emit('remove');
    await old;
    assert.equal(t.base.google(), false);
    assert.equal(t.container.credit, undefined);
    assert.equal(t.timers.size, 0);
    assert.deepEqual(t.events, []);
  }
  console.log('Mapa do Ponto · isolamento, sessão, atribuição e troca de mapa OK');
})().catch(e => { console.error(e); process.exitCode=1; });
