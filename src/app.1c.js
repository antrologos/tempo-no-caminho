
/* ================= relevo e tipo de pista =================
   Chegam depois da previsão, sem travar a consulta. Se algum serviço falhar, o app segue sem essa informação. */
API.elev = 'https://api.open-meteo.com/v1/elevation';
S.extra = {relief: null, road: false};
S.layer = 'chuva';

/* pontos igualmente espaçados em distância ao longo da rota, com o instante (s) em que se passa por eles */
function alongByDist(route, n){
  const out = [], cd = route.cumDist, last = cd.length - 1;
  let j = 0;
  for(let k = 0; k < n; k++){
    const d = route.dist * k / (n - 1);
    while(j < last - 1 && cd[j + 1] < d) j++;
    const f = cd[j + 1] > cd[j] ? clamp((d - cd[j]) / (cd[j + 1] - cd[j]), 0, 1) : 0;
    const a = route.coords[j], b = route.coords[j + 1];
    out.push({d, t: route.cumDur[j] + (route.cumDur[j + 1] - route.cumDur[j]) * f, lon: routeLon(a[0],b[0],f), lat: a[1] + (b[1] - a[1]) * f});
  }
  return out;
}

/* Método de reserva (e o do exemplo): relevo em três classes, por intervalo entre pontos de altitude (uns 2 km).
   Entra quando os mapas de terreno não respondem; ver Relevo e Terrain, mais abaixo, para o método principal.
   2 serra: rampa média de 2,5% ou mais, ou um trecho de uns 8 km que sobe e desce somando desnível de 2,5% da distância;
   1 ondulado: rampa média de 1% a 2,5%;  0 plano ou suave.
   A altitude vem de um modelo de terreno com malha de 90 m, então pontes e túneis podem enganar. */
function relief(pts){
  const n = pts.length;
  const raw = pts.map(p => (p.h == null || !isFinite(p.h)) ? null : +p.h);
  const firstOk = raw.find(v => v != null);
  if(firstOk == null) throw new Error('sem altitude');
  for(let i = 0; i < n; i++) if(raw[i] == null) raw[i] = i ? raw[i - 1] : firstOk;
  const stepLen = n > 1 ? (pts[n - 1].d - pts[0].d) / (n - 1) : 0;
  const fine = n > 2 && stepLen <= 1500;                        /* suaviza quando os pontos estão próximos: o modelo de terreno tem ruído de uns 10 m */
  const h = fine ? raw.map((v, i) => (raw[Math.max(0, i - 1)] + v + raw[Math.min(n - 1, i + 1)]) / 3) : raw;
  pts.forEach((p, i) => { p.h = h[i]; });
  const m = n - 1, gr = [], cls = new Array(m).fill(0);
  /* a rampa de cada intervalo é medida numa base de pelo menos 2 km em volta dele */
  const kb = Math.max(0, Math.ceil((2000 / Math.max(100, stepLen) - 1) / 2));
  for(let i = 0; i < m; i++){ const a = Math.max(0, i - kb), b = Math.min(n - 1, i + 1 + kb), dd = pts[b].d - pts[a].d; gr.push(dd > 0 ? (h[b] - h[a]) / dd * 100 : 0); }
  for(let i = 0; i < m; i++){ const g = Math.abs(gr[i]); cls[i] = g >= 2.5 ? 2 : g >= 1 ? 1 : 0; }
  /* sobe e desce: numa janela de uns 8 km, a soma dos desníveis (em valor absoluto) passa de 2,5% da distância */
  const hop = Math.max(1, Math.round(2000 / Math.max(100, stepLen)));      /* passos de uns 2 km */
  for(let i = 0; i + 4 * hop <= n - 1; i++){
    let up = 0;
    for(let q = 0; q < 4; q++) up += Math.abs(h[i + (q + 1) * hop] - h[i + q * hop]);
    const len = pts[i + 4 * hop].d - pts[i].d;
    if(len > 0 && up / len * 100 >= 2.5) for(let k = i; k < i + 4 * hop; k++) if(cls[k] < 2 && Math.abs(gr[k]) >= 1) cls[k] = 2;
  }
  /* trechos de serra para os avisos: intervalos de serra seguidos, tolerando um intervalo ondulado no meio */
  const runs = [];
  let cur = null, gap = 0;
  for(let i = 0; i < m; i++){
    if(cls[i] === 2){ if(cur && gap <= 1) cur.b = i + 1; else { cur = {a: i, b: i + 1}; runs.push(cur); } gap = 0; }
    else { gap += cls[i] === 1 ? 1 : 2; }
  }
  const serras = runs.map(r => {
    let gross = 0;
    for(let k = r.a; k < r.b; k++) gross += Math.abs(h[k + 1] - h[k]);
    const dh = h[r.b] - h[r.a], len = pts[r.b].d - pts[r.a].d;
    return {a: r.a, b: r.b, up: Math.abs(dh) >= gross * 0.7 ? dh > 0 : null, dh, gross, len, grade: len > 0 ? dh / len * 100 : 0, t0: pts[r.a].t, t1: pts[r.b].t};
  }).filter(r => r.gross >= 80 && r.len >= 1500);
  pts.forEach((p, i) => { p.serra = serras.some(q => i >= q.a && i <= q.b); });
  return {pts, serras, cls, min: Math.min(...h), max: Math.max(...h)};
}

async function fetchElevation(route){
  /* cada ponto conta como uma consulta no limite gratuito do Open-Meteo: até 200 por viagem, um a cada 2 km ou mais */
  const n = clamp(Math.round(route.dist / 300), 12, 200);
  const pts = alongByDist(route, n), hs = [];
  for(let i = 0; i < pts.length; i += 100){
    const part = pts.slice(i, i + 100);
    const j = await cachedJSON(API.elev + '?latitude=' + part.map(p => p.lat.toFixed(5)).join(',') + '&longitude=' + part.map(p => p.lon.toFixed(5)).join(','), {timeout: 20000, cost: part.length, ttl: 6 * HOUR});
    if(!j || !Array.isArray(j.elevation) || j.elevation.length !== part.length) throw new Error('Resposta de altitude fora do formato');
    hs.push(...j.elevation.map(h => Number.isFinite(h) && h >= -450 && h <= 9000 ? h : null));
  }
  if(hs.filter(h => h == null).length > hs.length * 0.02) throw new Error('Cobertura insuficiente de altitude');
  pts.forEach((p, i) => { p.h = hs[i]; });
  const r = relief(pts);
  r.src = 'om';
  r.sourceProfile = terrainTrace(pts, hs, pts.map(p => p.h), []);
  return r;
}

/* ================= relevo detalhado =================
   Quando a altitude vem dos mapas de terreno (ver Terrain, abaixo), há um ponto a cada 50 a 300 m do caminho.
   Esse perfil passa por três etapas:
   1. Limpeza. O terreno não é a pista: o morro sobre um túnel e o vale sob um viaduto aparecem como uma parede
      que nenhuma estrada sobe. O app procura o perfil mais próximo do terreno cuja rampa nunca passa de 12% e, nos
      pedaços em que o terreno foge dele por 12 m ou mais, põe uma reta entre as duas bordas. O que sobra de picos
      e buracos estreitos sai com uma mediana móvel (janela de uns 500 m).
   2. Suavização leve (uns 200 m), para tirar o ruído do modelo de terreno.
   3. Classificação.
      Sobe-e-desce: soma das subidas e descidas de 8 m ou mais, dividida pela distância, numa janela de 4 km.
      Serra: subida ou descida sustentada (3% ou mais, medida numa base de 2 km) ou sobe-e-desce de 5% ou mais.
      Só vale como serra o trecho com pelo menos 1,5 km e 100 m de desnível somado; trechos de serra a menos de
      1,5 km um do outro contam como um só.
      Ondulado: rampa de 2,5% ou mais em 1 km, de 2% ou mais em 2 km, ou sobe-e-desce de 2% ou mais.
   Os limites vieram de um perfil real (a Fernão Dias entre São Paulo e Varginha, com a subida de Mairiporã medida
   por fora: 225 m em 4 km) e de casos montados. */
const Relevo = (() => {
  const GMAX = 0.12, TOL = 12, HYST = 8;

  /* mediana móvel, com meia janela de w pontos */
  function median(h, w){
    const n = h.length, out = new Array(n), buf = [];
    if(w < 1) return h.slice();
    for(let i = 0; i < n; i++){
      buf.length = 0;
      for(let j = Math.max(0, i - w); j <= Math.min(n - 1, i + w); j++) buf.push(h[j]);
      buf.sort((a, b) => a - b);
      const m = buf.length;
      out[i] = m % 2 ? buf[(m - 1) / 2] : (buf[m / 2 - 1] + buf[m / 2]) / 2;
    }
    return out;
  }

  /* fila de prioridade simples; less(a, b) diz quem sai primeiro */
  function heap(less){
    const a = [];
    return {
      top: () => a[0],
      push(v){
        a.push(v);
        let i = a.length - 1;
        while(i > 0){ const p = (i - 1) >> 1; if(!less(a[i], a[p])) break; const t = a[i]; a[i] = a[p]; a[p] = t; i = p; }
      },
      pop(){
        const first = a[0], last = a.pop();
        if(a.length){
          a[0] = last;
          let i = 0;
          for(;;){
            const x = 2 * i + 1, y = x + 1; let m = i;
            if(x < a.length && less(a[x], a[m])) m = x;
            if(y < a.length && less(a[y], a[m])) m = y;
            if(m === i) break;
            const t = a[i]; a[i] = a[m]; a[m] = t; i = m;
          }
        }
        return first;
      }
    };
  }

  /* O perfil u mais próximo de h (menor soma de |u - h|) em que a diferença entre pontos vizinhos não passa de c[i].
     A função de custo de cada ponto é convexa e feita de retas; as duas filas guardam as quebras à esquerda e à
     direita do fundo dela. Andar um ponto afasta as quebras de c (a folga da rampa); somar |x - h| põe duas quebras
     em h. Na volta, cada ponto fica o mais perto possível do fundo sem romper a rampa com o seguinte. */
  function fit(h, c){
    const n = h.length, L = heap((a, b) => a > b), R = heap((a, b) => a < b), lo = new Array(n), hi = new Array(n);
    let oL = 0, oR = 0;
    L.push(h[0]); R.push(h[0]); lo[0] = hi[0] = h[0];
    for(let i = 1; i < n; i++){
      oL -= c[i - 1]; oR += c[i - 1];
      const a = h[i], l = L.top() + oL, r = R.top() + oR;
      if(a < l){ L.push(a - oL); L.push(a - oL); L.pop(); R.push(l - oR); }
      else if(a > r){ R.push(a - oR); R.push(a - oR); R.pop(); L.push(r - oL); }
      else { L.push(a - oL); R.push(a - oR); }
      lo[i] = L.top() + oL; hi[i] = R.top() + oR;
    }
    const u = new Array(n);
    u[n - 1] = Math.min(hi[n - 1], Math.max(lo[n - 1], h[n - 1]));
    for(let i = n - 2; i >= 0; i--){
      const v = u[i + 1];
      u[i] = v < lo[i] ? Math.min(lo[i], v + c[i]) : v > hi[i] ? Math.max(hi[i], v - c[i]) : v;
    }
    return u;
  }

  /* Túneis, viadutos e cortes fundos. O perfil possível (u) só difere do terreno onde a rampa do terreno é impossível;
     esses pedaços são os pontos em que u foge do terreno, mais os que ficam no meio de uma rampa no limite. Onde a
     diferença chega a TOL, vale a reta entre as duas bordas (a pista atravessa); onde não chega, vale o próprio u.
     A conta é feita com pontos a cada 50 m, no máximo (os que faltam entram por interpolação): com pontos mais
     afastados, um morro estreito vira dois ou três pontos soltos e o ajuste aceita os da encosta como se fossem pista. */
  function repair(d, h){
    const n = h.length;
    if(n < 3) return {h: h.slice(), cuts: []};
    const D = [d[0]], H = [h[0]], at = [0];                   /* at[i]: posição do ponto i no perfil fino */
    for(let i = 1; i < n; i++){
      const len = d[i] - d[i - 1], m = Math.min(12, Math.max(1, Math.ceil(len / 50)));
      for(let k = 1; k <= m; k++){ D.push(d[i - 1] + len * k / m); H.push(h[i - 1] + (h[i] - h[i - 1]) * k / m); }
      at.push(D.length - 1);
    }
    const N = D.length, c = new Array(N - 1);
    for(let i = 0; i < N - 1; i++) c[i] = GMAX * Math.max(1, D[i + 1] - D[i]);
    const u = fit(H, c), out = u.slice(), spans = [];
    const tight = e => Math.abs(u[e + 1] - u[e]) >= c[e] - 1e-6;
    const bad = i => Math.abs(H[i] - u[i]) > 0.5 || (i > 0 && i < N - 1 && tight(i - 1) && tight(i));
    let i = 0;
    while(i < N){
      if(!bad(i)){ i++; continue; }
      let j = i, top = 0;
      while(j < N && bad(j)){ const e = H[j] - u[j]; if(Math.abs(e) > Math.abs(top)) top = e; j++; }
      if(Math.abs(top) >= TOL){
        const a = i - 1, b = j;                                   /* bordas: pontos em que o terreno é possível */
        const ha = a >= 0 ? u[a] : (b < N ? u[b] : u[i]), hb = b < N ? u[b] : ha;
        const da = a >= 0 ? D[a] : D[i], db = b < N ? D[b] : D[j - 1];
        for(let k = i; k < j; k++) out[k] = db > da ? ha + (hb - ha) * (D[k] - da) / (db - da) : ha;
        spans.push({d0: D[i], d1: D[j - 1], dh: top});
      }
      i = j;
    }
    const cuts = [];
    for(const q of spans){                                        /* de volta aos pontos de entrada */
      let a = 0, b = n - 1;
      while(a < n - 1 && d[a] < q.d0) a++;
      while(b > 0 && d[b] > q.d1) b--;
      cuts.push({a: Math.min(a, b), b: Math.max(a, b), dh: q.dh, len: q.d1 - q.d0});
    }
    return {h: at.map(k => out[k]), cuts};
  }

  /* média móvel, com meia janela de m pontos */
  function smooth(h, m){
    const n = h.length, pre = new Array(n + 1);
    if(m < 1) return h.slice();
    pre[0] = 0;
    for(let i = 0; i < n; i++) pre[i + 1] = pre[i] + h[i];
    return h.map((_, i) => { const a = Math.max(0, i - m), b = Math.min(n - 1, i + m); return (pre[b + 1] - pre[a]) / (b - a + 1); });
  }

  /* pontos de virada do perfil: só conta como subida ou descida o que passa de H metros */
  function turns(h, H){
    const n = h.length, t = [0];
    let hi = 0, lo = 0, dir = 0;
    for(let i = 1; i < n; i++){
      if(dir === 0){
        if(h[i] > h[hi]) hi = i;
        if(h[i] < h[lo]) lo = i;
        if(h[hi] - h[i] >= H){ dir = -1; if(hi > 0) t.push(hi); lo = i; }
        else if(h[i] - h[lo] >= H){ dir = 1; if(lo > 0) t.push(lo); hi = i; }
      } else if(dir === 1){
        if(h[i] > h[hi]) hi = i;
        else if(h[hi] - h[i] >= H){ t.push(hi); dir = -1; lo = i; }
      } else {
        if(h[i] < h[lo]) lo = i;
        else if(h[i] - h[lo] >= H){ t.push(lo); dir = 1; hi = i; }
      }
    }
    const last = dir === 1 ? hi : dir === -1 ? lo : n - 1;
    if(last > t[t.length - 1] && last < n - 1) t.push(last);
    if(t[t.length - 1] !== n - 1) t.push(n - 1);
    return t;
  }

  /* d: distância de cada ponto ao início (m); raw: altitude do terreno (m). Devolve o perfil limpo, a classe de cada
     ponto (0 plano ou suave, 1 ondulado, 2 serra) e os trechos de serra, com índices nos pontos de entrada. */
  function analyse(d, raw){
    const n = raw.length;
    if(n < 3) throw new Error('poucos pontos de altitude');
    const ok = v => v != null && isFinite(v);
    let h = raw.slice(), prev = -1;
    for(let i = 0; i < n; i++){                              /* falhas: reta entre os vizinhos que têm dado */
      if(!ok(h[i])) continue;
      if(prev < 0) for(let k = 0; k < i; k++) h[k] = h[i];
      else for(let k = prev + 1; k < i; k++) h[k] = h[prev] + (h[i] - h[prev]) * (d[k] - d[prev]) / Math.max(1, d[i] - d[prev]);
      prev = i;
    }
    if(prev < 0) throw new Error('sem altitude');
    for(let k = prev + 1; k < n; k++) h[k] = h[prev];
    const s = Math.max(1, (d[n - 1] - d[0]) / (n - 1)), half = m => Math.max(1, Math.round(m / s));
    const rep = repair(d, h);
    h = smooth(median(rep.h, half(250)), Math.floor(100 / s));
    /* subidas e descidas somadas até cada ponto, pelo perfil de viradas */
    const tp = turns(h, HYST), up = new Array(n), dn = new Array(n);
    up[0] = dn[0] = 0;
    for(let q = 0; q < tp.length - 1; q++){
      const a = tp[q], b = tp[q + 1], dh = h[b] - h[a];
      const use = Math.abs(dh) >= HYST;                       /* pontas menores que o limite não contam */
      let m = h[a];                                           /* o ganho entra onde o perfil de fato avança */
      for(let i = a + 1; i <= b; i++){
        if(dh > 0 ? h[i] > m : h[i] < m) m = h[i];
        const adv = use ? Math.min(Math.abs(dh), Math.abs(m - h[a])) : 0;
        up[i] = up[a] + (dh > 0 ? adv : 0); dn[i] = dn[a] + (dh > 0 ? 0 : adv);
      }
    }
    const win = (i, k) => [Math.max(0, i - k), Math.min(n - 1, i + k)];
    const grade = (i, k) => { const [a, b] = win(i, k); return d[b] > d[a] ? (h[b] - h[a]) / (d[b] - d[a]) : 0; };
    const rough = (i, k) => { const [a, b] = win(i, k); return d[b] > d[a] ? (up[b] - up[a] + dn[b] - dn[a]) / (d[b] - d[a]) : 0; };
    const k1 = half(500), k2 = half(1000), k4 = half(2000), g1 = new Array(n), c = new Array(n);
    for(let i = 0; i < n; i++){
      const G2 = Math.abs(grade(i, k2)), T = rough(i, k4);
      g1[i] = grade(i, k1);
      c[i] = (G2 >= 0.03 || T >= 0.05) ? 2 : (Math.abs(g1[i]) >= 0.025 || G2 >= 0.02 || T >= 0.02) ? 1 : 0;
    }
    /* trechos de serra: pontos seguidos de classe 2, esticados até onde a rampa continua no mesmo sentido (2% ou mais
       em 1 km, no máximo 1,5 km para cada lado) e unidos quando ficam a menos de 1,5 km um do outro */
    const runs = [];
    for(let i = 0; i < n; i++){
      if(c[i] !== 2) continue;
      let j = i;
      while(j + 1 < n && c[j + 1] === 2) j++;
      let a = i, b = j;
      while(a > 0 && d[i] - d[a - 1] <= 1500 && Math.abs(g1[a - 1]) >= 0.02 && g1[a - 1] * g1[a] > 0) a--;
      while(b < n - 1 && d[b + 1] - d[j] <= 1500 && Math.abs(g1[b + 1]) >= 0.02 && g1[b + 1] * g1[b] > 0) b++;
      const last = runs[runs.length - 1];
      if(last && d[a] - d[last.b] <= 1500) last.b = Math.max(last.b, b); else runs.push({a, b});
      i = j;
    }
    const serras = runs.map(r => {
      const gain = up[r.b] - up[r.a], loss = dn[r.b] - dn[r.a], dh = h[r.b] - h[r.a], len = d[r.b] - d[r.a], gross = gain + loss;
      return {a: r.a, b: r.b, dh, gross, gain, loss, len, up: Math.abs(dh) >= gross * 0.7 ? dh > 0 : null, grade: len > 0 ? dh / len * 100 : 0};
    }).filter(r => r.gross >= 100 && r.len >= 1500);
    const cls = c.map(v => (v === 2 ? 1 : v));              /* classe 2 fora de um trecho válido de serra vira ondulado */
    serras.forEach(q => { for(let i = q.a; i <= q.b; i++) cls[i] = 2; });
    let min = Infinity, max = -Infinity;
    for(const v of h){ if(v < min) min = v; if(v > max) max = v; }
    return {h, cls, serras, cuts: rep.cuts, min, max, step: s};
  }

  return {median, fit, repair, smooth, turns, analyse, GMAX, TOL, HYST};
})();

/* ================= altitude pelos mapas de terreno =================
   "Terrain Tiles" (Mapzen/Tilezen, no programa de dados abertos da Amazon): imagens de 256 x 256 pontos que guardam a
   altitude nas cores (vermelho x 256 + verde + azul / 256 - 32768, em metros). No Brasil o dado é o SRTM, com malha de
   30 m. Não pedem chave nem contam em limite de uso.
   O app escolhe o nível de detalhe mais fino em que o caminho todo cabe em poucas imagens (até 32) e lê a altitude a
   cada 50 a 300 m. Se alguma imagem não vier ou não der para ler, o chamador cai no método de reserva. */
const Terrain = (() => {
  /* o mesmo depósito de dados, por dois endereços: se um não responder, o app tenta o outro */
  const BASES = ['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/', 'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/'];
  const MAXT = 32, MAXN = 5000, KEEP = 48;
  const tiles = new Map();                                    /* 'z/x/y' -> promessa de {w, h, data} */
  let how = '';                                               /* como a última imagem foi lida: 'png' ou 'canvas' */
  let base = 0;                                               /* o endereço que respondeu por último */

  const tileXY = (lon, lat, z) => {
    const n = 2 ** z, s = Math.sin(clamp(lat, -85, 85) * Math.PI / 180);
    return [(lon + 180) / 360 * n % n, (0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * n];
  };

  /* nível de detalhe, pontos do caminho e as imagens de que eles precisam */
  function plan(route){
    const lat = route.coords[route.coords.length >> 1][1], k = 2 * Math.PI * 6378137 * Math.cos(lat * Math.PI / 180) / 256;
    for(let z = 12; z >= 9; z--){
      const res = k / 2 ** z, lim = z === 9 ? 48 : MAXT;      /* res: metros por ponto da imagem */
      const n = Math.max(12, Math.min(MAXN, Math.floor(route.dist / clamp(res, 50, 300)) + 1));
      const pts = alongByDist(route, n), need = new Set();
      for(const p of pts){
        const [x, y] = tileXY(p.lon, p.lat, z), tx = Math.floor(x), ty = Math.floor(y);
        p.key = z + '/' + tx + '/' + ty; p.fx = x - tx; p.fy = y - ty;
        need.add(p.key);
        if(need.size > lim) break;
      }
      if(need.size <= lim) return {z, pts, keys: [...need], step: route.dist / (n - 1)};
    }
    return null;
  }

  /* PNG de 8 bits, RGB ou RGBA, sem entrelaçamento, lido direto dos bytes. Não passa pelo canvas do navegador porque
     alguns embaralham de propósito o que se lê dele, e aqui um bit errado no vermelho vale 256 m. */
  async function decodePNG(buf){
    const b = new Uint8Array(buf), dv = new DataView(buf);
    if(b.length < 57 || [137, 80, 78, 71, 13, 10, 26, 10].some((v, i) => b[i] !== v)) throw new Error('a imagem não é PNG');
    let p = 8, w = 0, h = 0, ch = 0;
    const idat = [];
    while(p + 12 <= b.length){
      const len = dv.getUint32(p), type = String.fromCharCode(b[p + 4], b[p + 5], b[p + 6], b[p + 7]), at = p + 8;
      if(at + len > b.length) break;
      if(type === 'IHDR'){
        w = dv.getUint32(at); h = dv.getUint32(at + 4);
        if(b[at + 8] !== 8 || (b[at + 9] !== 2 && b[at + 9] !== 6) || b[at + 12] !== 0 || w < 2 || h < 2 || w > 1024 || h > 1024) throw new Error('PNG em formato não previsto');
        ch = b[at + 9] === 2 ? 3 : 4;
      } else if(type === 'IDAT') idat.push(b.subarray(at, at + len));
      else if(type === 'IEND') break;
      p = at + len + 4;
    }
    if(!ch || !idat.length) throw new Error('PNG incompleto');
    const raw = new Uint8Array(await new Response(new Blob(idat).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
    const stride = w * ch;
    if(raw.length < (stride + 1) * h) throw new Error('PNG truncado');
    const data = new Float32Array(w * h);
    let prev = new Uint8Array(stride), cur = new Uint8Array(stride);
    for(let y = 0; y < h; y++){
      const o = y * (stride + 1), f = raw[o];
      if(f > 4) throw new Error('PNG com filtro desconhecido');
      for(let x = 0; x < stride; x++){
        const a = x >= ch ? cur[x - ch] : 0, up = prev[x], c = x >= ch ? prev[x - ch] : 0;
        let pr = 0;
        if(f === 1) pr = a;
        else if(f === 2) pr = up;
        else if(f === 3) pr = (a + up) >> 1;
        else if(f === 4){ const q = a + up - c, pa = Math.abs(q - a), pb = Math.abs(q - up), pc = Math.abs(q - c); pr = pa <= pb && pa <= pc ? a : pb <= pc ? up : c; }
        cur[x] = (raw[o + 1 + x] + pr) & 255;
      }
      for(let x = 0; x < w; x++){ const q = x * ch; data[y * w + x] = cur[q] * 256 + cur[q + 1] + cur[q + 2] / 256 - 32768; }
      const t = prev; prev = cur; cur = t;
    }
    return {w, h, data};
  }
  /* reserva para navegador sem DecompressionStream: pelo canvas, conferindo se o resultado tem cara de terreno */
  async function decodeCanvas(buf){
    const blob = new Blob([buf], {type: 'image/png'});
    let bmp;
    try{ bmp = await createImageBitmap(blob, {colorSpaceConversion: 'none', premultiplyAlpha: 'none'}); }
    catch(_){ bmp = await createImageBitmap(blob); }             /* navegador que não aceita as opções */
    const w = bmp.width, h = bmp.height;
    const cv = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), {width: w, height: h});
    const cx = cv.getContext('2d', {willReadFrequently: true});
    cx.drawImage(bmp, 0, 0);
    const px = cx.getImageData(0, 0, w, h).data, data = new Float32Array(w * h);
    let rough = 0, n = 0;
    for(let i = 0; i < w * h; i++){
      data[i] = px[i * 4] * 256 + px[i * 4 + 1] + px[i * 4 + 2] / 256 - 32768;
      if(i % w){ rough += Math.abs(data[i] - data[i - 1]); n++; }
    }
    if(w < 2 || h < 2 || !n || rough / n > 100) throw new Error('imagem ilegível neste navegador');
    return {w, h, data};
  }
  async function decode(buf){
    if(typeof DecompressionStream !== 'undefined'){
      try{ const t = await decodePNG(buf); how = 'png'; return t; }catch(_){ /* tenta pelo canvas */ }
    }
    const t = await decodeCanvas(buf); how = 'canvas';
    return t;
  }

  async function load(url){
    const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 20000);
    try{
      let res;
      try{ res = await fetch(url, {signal: ctl.signal}); }
      catch(e){ throw new Error(e && e.name === 'AbortError' ? 'demora excessiva' : 'sem conexão com o servidor'); }
      if(!res.ok) throw new Error('o servidor respondeu ' + res.status);
      return await decode(await res.arrayBuffer());
    } finally { clearTimeout(timer); }
  }
  function tile(key){
    let p = tiles.get(key);
    if(!p){
      p = (async () => {
        let err = null;
        for(let k = 0; k < BASES.length; k++){
          const b = (base + k) % BASES.length;
          try{ const t = await load(BASES[b] + key + '.png'); base = b; return t; }catch(e){ err = e; }
        }
        throw err;
      })();
      tiles.set(key, p);
      p.catch(() => { if(tiles.get(key) === p) tiles.delete(key); });   /* falha não fica guardada */
      if(tiles.size > KEEP) tiles.delete(tiles.keys().next().value);
    }
    return p;
  }

  /* altitude num ponto da imagem (fx, fy de 0 a 1), interpolada entre os quatro pontos vizinhos, sem sair dela */
  function sample(t, fx, fy){
    const x = clamp(fx * t.w - 0.5, 0, t.w - 1), y = clamp(fy * t.h - 0.5, 0, t.h - 1);
    const x0 = Math.min(t.w - 2, Math.floor(x)), y0 = Math.min(t.h - 2, Math.floor(y)), ax = x - x0, ay = y - y0, d = t.data, o = y0 * t.w + x0;
    return (d[o] * (1 - ax) + d[o + 1] * ax) * (1 - ay) + (d[o + t.w] * (1 - ax) + d[o + t.w + 1] * ax) * ay;
  }

  /* altitude do terreno ao longo do caminho: {pts: [{d, t, lon, lat}], raw: [m], z, tiles, step, how} */
  async function profile(route){
    if(typeof DecompressionStream === 'undefined' && typeof createImageBitmap === 'undefined') throw new Error('navegador sem leitura de imagens');
    const P = plan(route);
    if(!P) throw new Error('caminho longo demais');
    const got = new Map();
    let k = 0, dead = false;
    const work = async () => {
      while(k < P.keys.length && !dead){
        const key = P.keys[k++];
        got.set(key, await tile(key));
      }
    };
    let timer;
    const limit = new Promise((_, rej) => { timer = setTimeout(() => { dead = true; rej(new Error('demora excessiva')); }, 45000); });
    try{ await Promise.race([Promise.all(Array.from({length: Math.min(6, P.keys.length)}, work)), limit]); }
    catch(e){ dead = true; throw e; }
    finally{ clearTimeout(timer); }
    const raw = P.pts.map(p => { const v = sample(got.get(p.key), p.fx, p.fy); return v > -450 && v < 9000 ? v : null; });
    if(raw.filter(v => v == null).length > raw.length * 0.02) throw new Error('altitude fora do esperado');
    return {pts: P.pts, raw, z: P.z, tiles: P.keys.length, step: P.step, how};
  }

  return {profile, plan, tile, sample, decodePNG, decodeCanvas, BASES};
})();

/* Perfil completo em memória, separado da redução para a tela. As posições
   são equidistantes. Um ponto preenchido não é uma medição. */
function terrainTrace(pts, raw, treated, cuts){
  const missing = [];
  raw.forEach((h, i) => { if(!Number.isFinite(h)) missing.push(i); });
  return {raw, treated, cuts, missing, coverage: 1 - missing.length / raw.length,
    step: (pts[pts.length - 1].d - pts[0].d) / (pts.length - 1)};
}

/* relevo pelo perfil detalhado: o mesmo formato do método de reserva, com no máximo uns 600 pontos para as telas */
async function reliefFine(route){
  const T = await Terrain.profile(route), n = T.pts.length;
  const A = Relevo.analyse(T.pts.map(p => p.d), T.raw);
  const k = Math.max(1, Math.ceil((n - 1) / 600)), idx = [];
  for(let i = 0; i < n - 1; i += k) idx.push(i);
  idx.push(n - 1);
  const pts = idx.map(i => ({d: T.pts[i].d, t: T.pts[i].t, lon: T.pts[i].lon, lat: T.pts[i].lat, h: A.h[i]}));
  const m = pts.length - 1, at = i => clamp(Math.round(i / k), 0, m);
  const serras = A.serras.map(q => {
    const a = Math.min(at(q.a), m - 1), b = Math.max(a + 1, at(q.b));
    return {a, b, up: q.up, dh: q.dh, gross: q.gross, gain: q.gain, loss: q.loss, len: q.len, grade: q.grade, t0: pts[a].t, t1: pts[b].t};
  });
  /* classe de cada intervalo: ondulado quando metade ou mais dos pontos dele é ondulada; serra, dentro dos trechos de serra */
  const cls = new Array(m).fill(0);
  for(let q = 0; q < m; q++){
    let on = 0, tot = 0;
    for(let i = idx[q]; i <= idx[q + 1]; i++){ tot++; if(A.cls[i] >= 1) on++; }
    cls[q] = on * 2 >= tot ? 1 : 0;
  }
  serras.forEach(q => { for(let i = q.a; i < q.b; i++) cls[i] = 2; });
  pts.forEach((p, i) => { p.serra = serras.some(q => i >= q.a && i <= q.b); });
  return {pts, serras, cls, min: A.min, max: A.max, src: 'terreno', sourceProfile: terrainTrace(T.pts, T.raw, A.h, A.cuts), fine: {z: T.z, tiles: T.tiles, step: Math.round(T.step), n, cuts: A.cuts.length, how: T.how}};
}

/* Uma única partição para os extremos, inclusive se o trânsito mudou os tempos. */
function routeInterval(samples, i, field){
  const v = samples[i][field];
  const a = i ? (samples[i - 1][field] + v) / 2 : v;
  const b = i + 1 < samples.length ? (samples[i + 1][field] + v) / 2 : v;
  return [a, b];
}

/* leva o relevo para as amostras da viagem e prepara os pedaços da rota para o mapa */
function applyRelief(r){
  const P = r.pts, m = P.length - 1, C = q => (r.cls ? r.cls[q] || 0 : 0);
  let j = 0;
  S.samples.forEach((s, i) => {
    while(j < P.length - 2 && P[j + 1].t < s.t) j++;
    const a = P[j], b = P[j + 1], f = b.t > a.t ? clamp((s.t - a.t) / (b.t - a.t), 0, 1) : 0;
    s.alt = a.h + (b.h - a.h) * f;
    /* O trecho conta como serra quando a serra ocupa um quinto dele ou mais, ou quando um terço da serra cai nele;
       como ondulado, quando ondulado e serra somam 40% dele ou mais. */
    const [t0, t1] = routeInterval(S.samples, i, 't'), span = Math.max(1, t1 - t0);
    let best = null, bo = 0;
    for(const q of r.serras){
      const o = Math.min(q.t1, t1) - Math.max(q.t0, t0);
      if(o > bo && (o >= span * 0.2 || o >= (q.t1 - q.t0) / 3)){ best = q; bo = o; }
    }
    s.serra = best;
    let on = 0;
    for(let q = 0; q < m; q++){
      if(!C(q) || P[q + 1].t <= t0 || P[q].t >= t1) continue;
      on += Math.min(P[q + 1].t, t1) - Math.max(P[q].t, t0);
    }
    s.rcls = best ? 2 : on >= span * 0.4 ? 1 : 0;
  });
  /* pedaços da rota para o mapa: um por sequência de intervalos da mesma classe */
  r.slices = [];
  for(let i = 0; i < m;){
    const c = C(i);
    let e = i + 1;
    while(e < m && C(e) === c) e++;
    r.slices.push({coords: sliceRoute(S.route, P[i].t, P[e].t), cls: c});
    i = e;
  }
  S.extra.relief = r;
}

/* ================= pista simples ou dupla =================
   Vem dos dados da própria via no OpenStreetMap, lidos em pontos do caminho traçado (seja ele do Google ou não):
   dois pontos por trecho. Em cada ponto, o app pede as vias a até 20 m e fica com a que corre na mesma direção
   do caminho. Apenas indicação explícita de separação física sustenta "dupla".
   Uma via de mão única pode ser simplesmente uma rua. Vêm junto o número de faixas e o tipo de piso, quando o mapa informa.
   Onde não há via reconhecida, o trecho fica "sem informação": o app não supõe. */
API.overpass = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'];
const ROAD_RE = '^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|road)(_link)?$';
const ROAD_RANK = {motorway: 6, trunk: 5, primary: 4, secondary: 3, tertiary: 2, unclassified: 1, residential: 1, living_street: 0, road: 1};
const UNPAVED_RE = /^(unpaved|gravel|fine_gravel|dirt|ground|earth|compacted|sand|mud|grass|pebblestone|rock)$/;

/* ponto do caminho a uma dada distância do início, com a direção (graus) em que o caminho segue ali */
function pointAtDist(route, d){
  const cd = route.cumDist, last = cd.length - 1;
  let lo = 0, hi = last;
  while(hi - lo > 1){ const m = (lo + hi) >> 1; if(cd[m] <= d) lo = m; else hi = m; }
  const A = route.coords[lo], B = route.coords[hi], f = cd[hi] > cd[lo] ? clamp((d - cd[lo]) / (cd[hi] - cd[lo]), 0, 1) : 0;
  let j0 = lo, j1 = hi;                                    /* direção medida em pelo menos 30 m de caminho */
  while(j1 < last && cd[j1] - cd[j0] < 30) j1++;
  while(j0 > 0 && cd[j1] - cd[j0] < 30) j0--;
  const P = route.coords[j0], Q = route.coords[j1], kx = Math.cos(A[1] * Math.PI / 180);
  return {lon: routeLon(A[0],B[0],f), lat: A[1] + (B[1] - A[1]) * f, brg: Math.atan2(wrapLon(Q[0] - P[0]) * kx, Q[1] - P[1]) * 180 / Math.PI};
}
function roadProbes(route, samples){
  const out = [];
  samples.forEach((s, i) => {
    const [dA, dB] = routeInterval(samples, i, 'dist');
    const ds = dB - dA > 200 ? [dA + (dB - dA) * 0.25, dA + (dB - dA) * 0.75] : [(dA + dB) / 2];
    for(const d of ds) out.push(Object.assign({i}, pointAtDist(route, d)));
  });
  return out;
}
/* escolhe, para cada ponto, a via mais próxima que corre na direção do caminho, e resume por trecho */
function classifyProbes(probes, ways, N){
  const CELL = 0.002, grid = new Map();
  const cellKey = (x,y) => (x + 360/CELL) % (360/CELL) + ':' + y;
  ways.forEach((w, wi) => {
    const g = w.geometry || [];
    for(let k = 0; k < g.length - 1; k++){
      const a = g[k], b = g[k + 1];
      if(!a || !b) continue;
      const endLon = a.lon + wrapLon(b.lon-a.lon);
      const x0 = Math.floor(Math.min(a.lon, endLon) / CELL), x1 = Math.floor(Math.max(a.lon, endLon) / CELL);
      const y0 = Math.floor(Math.min(a.lat, b.lat) / CELL), y1 = Math.floor(Math.max(a.lat, b.lat) / CELL);
      if(x1 - x0 > 25 || y1 - y0 > 25) continue;
      for(let x = x0; x <= x1; x++) for(let y = y0; y <= y1; y++){ const key = cellKey(x,y); let arr = grid.get(key); if(!arr) grid.set(key, arr = []); arr.push([wi, k]); }
    }
  });
  const per = Array.from({length: N}, () => []), counts = new Array(N).fill(0);
  for(const p of probes){
    counts[p.i]++;
    const cx = Math.floor(p.lon / CELL), cy = Math.floor(p.lat / CELL), kx = Math.cos(p.lat * Math.PI / 180) * 111320, ky = 110540;
    let best = null, bs = Infinity;
    for(let x = cx - 1; x <= cx + 1; x++) for(let y = cy - 1; y <= cy + 1; y++){
      const arr = grid.get(cellKey(x,y));
      if(!arr) continue;
      for(const [wi, k] of arr){
        const g = ways[wi].geometry, a = g[k], b = g[k + 1];
        const ax = wrapLon(a.lon - p.lon) * kx, ay = (a.lat - p.lat) * ky, dx = wrapLon(b.lon - a.lon) * kx, dy = (b.lat - a.lat) * ky;
        const L2 = dx * dx + dy * dy, t = L2 ? clamp(-(ax * dx + ay * dy) / L2, 0, 1) : 0, d = Math.hypot(ax + dx * t, ay + dy * t);
        if(d > 22 || !L2) continue;
        const brg = Math.atan2(dx, dy) * 180 / Math.PI, diff = Math.abs((((brg - p.brg) % 180) + 270) % 180 - 90);       /* 0 = mesma direção, em qualquer sentido */
        if(diff > 30) continue;
        const tg = ways[wi].tags || {};
        const forward = Math.cos((brg - p.brg) * Math.PI / 180) > 0;
        const implicit = tg.oneway == null && (tg.highway === 'motorway' || tg.junction === 'roundabout');
        if(forward ? tg.oneway === '-1' : implicit || /^(yes|1|true)$/.test(tg.oneway)) continue;
        const rank = ROAD_RANK[String(tg.highway || '').replace(/_link$/, '')] || 0, score = d - rank * 1.5;
        if(score < bs){ bs = score; best = tg; }
      }
    }
    if(!best) continue;
    const hw = String(best.highway || '');
    const direction = String(best.oneway || '');
    const oneway = direction ? /^(yes|1|true|-1)$/.test(direction) ? true : /^(no|0|false)$/.test(direction) ? false : null
      : hw === 'motorway' || best.junction === 'roundabout' ? true : /^.+_link$/.test(hw) ? null : false;
    const divided = best.dual_carriageway === 'yes';
    const kind = oneway == null || (divided && !oneway) ? null : divided ? 'dupla' : oneway ? 'unica' : 'simples';
    const structure = tag => !!tag && tag !== 'no';
    per[p.i].push({kind, oneway, divided, bridge: structure(best.bridge), tunnel: structure(best.tunnel),
      layer: /^-?\d+$/.test(best.layer) ? Number(best.layer) : null,
      lanes: /^[1-9]\d?$/.test(best.lanes) ? Number(best.lanes) : null,
      unpaved: best.surface ? UNPAVED_RE.test(best.surface) : null});
  }
  return per.map((list, i) => {
    if(!list.length) return null;
    const covered = list.length === counts[i];
    const same = key => covered && list.every(x => x[key] === list[0][key]) ? list[0][key] : null;
    return {kind: same('kind'), oneway: same('oneway'), divided: same('divided'), lanes: same('lanes'),
      layer: same('layer'), bridge: list.some(x => x.bridge), tunnel: list.some(x => x.tunnel),
      unpaved: list.some(x => x.unpaved) ? true : same('unpaved')};
  });
}
async function fetchRoadKind(route, samples){
  const probes = roadProbes(route, samples);
  const q = '[out:json][timeout:40];(' + probes.map(p => `way(around:20,${p.lat.toFixed(5)},${p.lon.toFixed(5)})[highway~"${ROAD_RE}"];`).join('') + ');out tags geom qt;';
  let lastErr = null;
  for(const base of API.overpass){
    const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 50000);
    try{
      const res = await fetch(base, {method: 'POST', headers: {'Content-Type': 'application/x-www-form-urlencoded'}, body: 'data=' + encodeURIComponent(q), signal: ctl.signal});
      if(!res.ok) throw new Error('HTTP ' + res.status);
      const j = await res.json();
      if(j && Array.isArray(j.elements)) return classifyProbes(probes, j.elements.filter(e => e.type === 'way'), samples.length);
      throw new Error('resposta fora do formato');
    }catch(e){ lastErr = e; }
    finally{ clearTimeout(timer); }
  }
  throw lastErr || new Error('sem resposta');
}

function applyRoad(kinds){
  S.samples.forEach((s, i) => {
    const k = kinds && kinds[i];
    s.roadInfo = k || null;
    s.pista = k ? k.kind : null;
    s.lanes = k ? k.lanes : null;
    s.unpaved = k ? k.unpaved : null;
  });
  S.extra.road = !!kinds && kinds.some(Boolean);
  S.extra.roadCoverage = kinds && kinds.length ? kinds.filter(k => k && k.kind).length / kinds.length : 0;
  if(!S.extra.road) S.extra.roadErr = 'tipo de pista não confirmado';
}

async function loadExtras(routeId){
  const route = S.route, profile = S.routeMode;
  await sleep(900);
  if(routeId !== S.routeId) return;
  try{
    /* primeiro os mapas de terreno (um ponto a cada 50 a 300 m); se falharem, o Open-Meteo (até 200 pontos) */
    let r = null, why = '';
    try{ r = await reliefFine(route); }catch(e){ why = (e && e.message) || 'sem resposta'; }
    if(routeId !== S.routeId) return;
    if(!r) r = await fetchElevation(route);
    if(routeId !== S.routeId) return;
    S.extra.reliefErr = why;
    Stats.once(r.src === 'terreno' ? `relevo: mapas de terreno${r.fine && r.fine.how === 'canvas' ? ', lidos pelo canvas' : ''}` : `relevo: Open-Meteo, porque os mapas de terreno falharam (${why || 'sem motivo'})`);
    applyRelief(r); refreshExtras(); window.dispatchEvent(new Event('tnc-goog'));
  }catch(e){
    if(routeId !== S.routeId) return;
    S.extra.reliefErr = (e && e.message) || 'sem resposta';
    refreshExtras();
  }
  if(profile !== 'car') return;
  try{
    const kinds = await fetchRoadKind(route, S.samples);
    if(routeId !== S.routeId) return;
    S.extra.roadErr = ''; applyRoad(kinds); refreshExtras();
  }catch(e){
    if(routeId !== S.routeId) return;
    S.extra.roadErr = (e && e.message) || 'sem resposta'; refreshExtras();
  }
}
