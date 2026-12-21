// O iframe compartilha a chave e a sessão clara do Caminho. A instância
// MapLibre e o estado de falha pertencem somente ao mapa do Ponto.
const PointBase = (() => {
  const OPEN = 'https://tiles.openfreemap.org/styles/liberty';
  const TILES = 'https://tile.googleapis.com';
  const STORE = 'tnc-gmap-v1';
  let active = null, unavailable = false;

  function hostKey() {
    try {
      if (window.parent === window || window.parent.location.origin !== window.location.origin ||
          !window.parent.PontoHost) return '';
      const key = localStorage.getItem('tnc-gkey') || '';
      return /\s/.test(key) ? '' : key;
    } catch { return ''; }
  }

  function google() {
    return !!active && active.key === hostKey() && active.exp * 1000 > Date.now();
  }

  // Também usado se o MapLibre falhar durante a inicialização (sem WebGL).
  function disable() {
    active?.stop?.();
    active = null;
  }

  async function request(url, options = {}) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 9000);
    try {
      const r = await fetch(url, { ...options, cache: 'no-store', redirect: 'error', signal: controller.signal });
      if (!r.ok) throw new Error('Mapa indisponível');
      return await r.json();
    } finally { clearTimeout(timer); }
  }

  function sessions() {
    try { return JSON.parse(localStorage.getItem(STORE)) || {}; }
    catch { return {}; }
  }

  async function open(key) {
    const tag = 'l:' + key.slice(-8);
    const valid = s => typeof s?.token === 'string' && s.token && s.exp > Date.now() / 1000 + 6 * 3600;
    const cached = sessions()[tag];
    if (valid(cached)) return cached;
    const j = await request(TILES + '/v1/createSession?key=' + encodeURIComponent(key), {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mapType: 'roadmap', language: 'pt-BR', region: 'BR', scale: 'scaleFactor2x', highDpi: true })
    });
    const exp = Number(j.expiry);
    if (!j.session || !Number.isFinite(exp) || exp * 1000 <= Date.now() || key !== hostKey())
      throw new Error('Sessão indisponível');
    const entry = { token: j.session, exp };
    // O mapa do Caminho pode ter gravado outra sessão durante o pedido.
    const current = sessions();
    if (valid(current[tag])) return current[tag];
    try { localStorage.setItem(STORE, JSON.stringify({ ...current, [tag]: entry })); } catch {}
    return entry;
  }

  async function init() {
    disable();
    unavailable = false;
    const key = hostKey();
    if (!key) return OPEN;
    try {
      const { token, exp } = await open(key);
      if (key !== hostKey()) return OPEN;
      const query = 'session=' + encodeURIComponent(token) + '&key=' + encodeURIComponent(key);
      active = { key, exp, query };
      return {
        version: 8,
        sources: { gmap: { type: 'raster', tiles: [TILES + '/v1/2dtiles/{z}/{x}/{y}?' + query], tileSize: 256, maxzoom: 22 } },
        layers: [{ id: 'gmap', type: 'raster', source: 'gmap' }]
      };
    } catch {
      unavailable = true;
      return OPEN;
    }
  }

  function warn() {
    if (typeof notify === 'function') notify('Mapa do Google indisponível. Usando o OpenStreetMap.');
  }

  function bind(map, onFailure) {
    const session = active;
    if (!session) {
      if (unavailable) warn();
      return;
    }
    // A faixa de 32 px abaixo da legenda é estreita no celular. O nome
    // textual e os créditos da área visível ficam fora do controle recolhível.
    const credit = document.createElement('div');
    credit.style.cssText = 'position:absolute;bottom:0;left:0;max-width:calc(100% - 44px);z-index:3;' +
      'padding:2px 6px;background:white;color:#303030;font:12px/14px Arial,sans-serif;pointer-events:none';
    credit.textContent = 'Google Maps';
    map.getContainer().appendChild(credit);
    let timer, expiry, revision = 0;
    function stop() {
      revision++;
      clearTimeout(timer);
      clearTimeout(expiry);
      if (active === session) active = null;
      map.off('moveend', refresh);
      map.off('resize', refresh);
      map.off('error', onError);
      map.off('remove', stop);
      window.removeEventListener('storage', check);
      window.removeEventListener('pageshow', check);
      credit.remove();
    }
    function fallback() {
      if (active !== session) return;
      stop();
      // O Ponto limpa a previsão do Google antes de trocar de mapa.
      onFailure();
      map.setStyle(OPEN, { diff: false });
      warn();
    }
    function check() {
      if (!google()) fallback();
      return active === session;
    }
    function onError(e) {
      if (e.sourceId === 'gmap' || e.error?.url?.startsWith(TILES + '/')) fallback();
    }
    function refresh() {
      if (!check()) return;
      const seq = ++revision;
      clearTimeout(timer);
      timer = setTimeout(async () => {
        if (seq !== revision || !check()) return;
        const b = map.getBounds();
        // O MapLibre define o zoom com tiles de 512 px. Nossa fonte de
        // 256 px pede ao servidor o nível seguinte, inclusive em telas HiDPI.
        const z = Math.min(22, Math.max(0, Math.round(map.getZoom() + 1)));
        const url = TILES + '/tile/v1/viewport?' + session.query + '&zoom=' + z +
          '&north=' + b.getNorth().toFixed(4) + '&south=' + b.getSouth().toFixed(4) +
          '&east=' + b.getEast().toFixed(4) + '&west=' + b.getWest().toFixed(4);
        try {
          const j = await request(url);
          if (seq !== revision || !check()) return;
          if (!j.copyright) return fallback();
          credit.textContent = 'Google Maps · ' + j.copyright;
        } catch { if (seq === revision) fallback(); }
      }, 450);
    }
    session.stop = stop;
    map.on('moveend', refresh);
    map.on('resize', refresh);
    map.on('error', onError);
    map.on('remove', stop);
    window.addEventListener('storage', check);
    window.addEventListener('pageshow', check);
    function checkExpiry() {
      if (check()) expiry = setTimeout(checkExpiry, Math.min(2147483647, session.exp * 1000 - Date.now()));
    }
    checkExpiry();
    refresh();
  }

  return { init, google, bind, disable };
})();
