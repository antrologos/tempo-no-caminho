/* Versão 4.5: o cálculo de relevo sobre o perfil detalhado (limpeza de túneis e viadutos, classes e trechos de serra),
   conferido em perfis montados, com quatro espaçamentos entre pontos. Roda sem navegador: lê o módulo Relevo do código. */
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../src/app.1c.js'), 'utf8');
const a = src.indexOf('const Relevo = (() => {'), b = src.indexOf('/* ================= altitude pelos mapas de terreno');
const Relevo = new Function(src.slice(a, b) + '; return Relevo;')();
let seed = 777; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
const gauss = () => { let s = 0; for (let i = 0; i < 6; i++) s += rnd(); return (s - 3) * Math.SQRT2; };
let fails = 0;
/* perfil por trechos [comprimento em km, rampa em %], a partir de h0; extras: [km do centro, altura, meia base em m] */
function build(h0, segs, step, opt = {}) {
  const d = [], h = [], truth = [], total = segs.reduce((s, q) => s + q[0], 0) * 1000;
  const at = xx => { let acc = 0, yy = h0; for (const [L, g] of segs) { const len = L * 1000; if (xx <= acc + len) return yy + (xx - acc) * g / 100; yy += len * g / 100; acc += len; } return yy; };
  const noise = []; let v = 0; const n = Math.floor(total / step) + 1;
  for (let i = 0; i < n; i++) { v = v * 0.7 + gauss() * (opt.noise || 0) * 0.71; noise.push(v); }
  for (let i = 0; i < n; i++) {
    const xx = i * step, t = at(xx); let e = t;
    for (const [km, H, hb] of (opt.extras || [])) { const u = Math.abs(xx - km * 1000) / hb; if (u < 1) e += H * (1 - u); }
    d.push(xx); truth.push(t); h.push(e + noise[i]);
  }
  return { d, h, truth };
}
function run(name, h0, segs, opt, expect) {
  const out = [];
  for (const step of (opt.steps || [50, 71, 141, 200])) {
    const P = build(h0, segs, step, opt), A = Relevo.analyse(P.d, P.h);
    const n = P.d.length, share = k => Math.round(A.cls.filter(c => c === k).length / n * 100);
    let err = 0; for (let i = 0; i < n; i++) err = Math.max(err, Math.abs(A.h[i] - P.truth[i]));
    const ser = A.serras.map(q => `${(P.d[q.a] / 1000).toFixed(1)}-${(P.d[q.b] / 1000).toFixed(1)} km: ${q.up == null ? `sobe ${q.gain.toFixed(0)} e desce ${q.loss.toFixed(0)}` : (q.up ? 'subida ' : 'descida ') + Math.abs(q.dh).toFixed(0)} m`).join('; ');
    const ok = expect(A, P, { share, err });
    if (!ok) fails++;
    out.push(`  passo ${String(step).padStart(3)} m: ${ok ? 'ok   ' : 'FALHA'} | plano ${share(0)}% ondulado ${share(1)}% serra ${share(2)}% | maior diferença para a pista ${err.toFixed(0)} m | cortes ${A.cuts.length} | ${ser || 'nenhuma serra'}`);
  }
  console.log(name); out.forEach(l => console.log(l));
}
const N = { noise: 3 }, alt = (n, x, y) => Array.from({ length: n }, (_, i) => (i % 2 ? y : x));
run('a) plano com ruído de 3 m', 800, [[40, 0]], N, (A, P, m) => A.serras.length === 0 && m.share(0) >= 95);
run('b) mar de morros: rampas de 4,5% a cada 700 m', 800, alt(40, 4.5, -4.5).map(g => [0.7, g]), N, (A, P, m) => A.serras.length === 0 && m.share(1) >= 70);
run('c) descida de serra: 5% por 8 km (400 m)', 500, [[10, 0], [8, -5], [10, 0]], N, (A, P) => A.serras.length === 1 && A.serras[0].up === false && Math.abs(Math.abs(A.serras[0].dh) - 400) <= 40 && Math.abs(A.serras[0].len - 8000) <= 1200);
run('d) subida de 3,5% por 4 km (140 m)', 600, [[10, 0], [4, 3.5], [10, 0]], N, (A, P) => A.serras.length === 1 && A.serras[0].up === true && Math.abs(A.serras[0].dh - 140) <= 25);
run('e) rampa de 3% por 2,5 km (75 m): não é serra', 600, [[10, 0], [2.5, 3], [10, 0]], N, (A, P, m) => A.serras.length === 0 && m.share(1) >= 5);
run('f) plano com túnel: morro de 90 m, base de 400 m', 700, [[20, 0]], { noise: 3, extras: [[10, 90, 200]] }, (A, P, m) => A.serras.length === 0 && m.err <= 12 && m.share(0) >= 90);
run('g) passo de montanha: +6% por 5 km e -6% por 5 km', 600, [[8, 0], [5, 6], [5, -6], [8, 0]], N, (A, P) => A.serras.length >= 1 && A.serras.reduce((s, q) => s + q.len, 0) >= 8000 && A.serras.reduce((s, q) => s + q.gross, 0) >= 520);
run('h) Mairiporã: 761 m -> 986 m em 4,08 km (5,5%), túnel no alto (+45 m), descida de 3% por 7 km', 761, [[3, 0], [4.08, 5.515], [7.3, -2.96], [5, 0]], { noise: 3, extras: [[7.08, 45, 175]] }, (A, P) => { const i = P.d.findIndex(x => x >= 7080); return A.serras.length >= 1 && Math.abs(A.h[i] - 986) <= 15 && A.serras.some(q => P.d[q.a] <= 4000 && P.d[q.b] >= 6500); });
run('i) plano com viaduto: vale de 80 m, 300 m de largura', 700, [[20, 0]], { noise: 3, extras: [[10, -80, 150]] }, (A, P, m) => A.serras.length === 0 && m.err <= 12);
run('j) túnel longo: morro de 150 m, base de 1,5 km, estrada a 1%', 500, [[20, 1]], { noise: 3, extras: [[10, 150, 750]] }, (A, P, m) => A.serras.length === 0 && m.err <= 15);
run('k) rampa suave e longa: 1,5% por 20 km', 500, [[5, 0], [20, 1.5], [5, 0]], N, (A, P, m) => A.serras.length === 0 && m.share(2) === 0);
run('l) túnel e viaduto colados: +80 m (400 m) e -80 m (400 m)', 700, [[20, 0]], { noise: 3, extras: [[10, 80, 200], [10.45, -80, 200]] }, (A, P, m) => A.serras.length === 0 && m.err <= 25);
run('m) serra em zigue-zague com terreno ruidoso (8 m): 7% por 8 km', 300, [[6, 0], [8, 7], [6, 0]], { noise: 8 }, (A, P, m) => A.serras.length === 1 && A.serras[0].up === true && Math.abs(A.serras[0].dh - 560) <= 60 && m.err <= 25);
run('n) pontos a cada 250 e 300 m (viagem muito longa): descida de 5% por 8 km e túnel de 90 m', 900, [[10, 0], [8, -5], [20, 0]], { noise: 3, extras: [[30, 90, 250]], steps: [250, 300] }, (A, P, m) => A.serras.length === 1 && A.serras[0].up === false && Math.abs(Math.abs(A.serras[0].dh) - 400) <= 50 && m.err <= 20);
run('o) morro de verdade em estrada pequena: 10% por 300 m para cada lado (30 m): fica no perfil', 700, [[10, 0], [0.3, 10], [0.3, -10], [10, 0]], N, (A, P) => { const i = P.d.findIndex(x => x >= 10300); return A.serras.length === 0 && A.h[i] - 700 >= 12; });
run('p) plano com ruído forte (6 m)', 800, [[40, 0]], { noise: 6 }, (A, P, m) => A.serras.length === 0 && m.share(0) >= 90);
run('q) descida de serra por túneis e viadutos: 6% por 10 km, com morros de 80 m e vales de 60 m a cada km', 800, [[5, 0], [10, -6], [5, 0]], { noise: 3, extras: Array.from({ length: 9 }, (_, i) => [6 + i, i % 2 ? -60 : 80, i % 2 ? 250 : 300]) }, (A, P, m) => A.serras.length === 1 && A.serras[0].up === false && Math.abs(Math.abs(A.serras[0].dh) - 600) <= 70 && m.err <= 30);
run('r) degrau do terreno: 60 m em 100 m', 700, [[10, 0], [0.1, 60], [10, 0]], N, A => A.serras.length === 0);
run('s) colinas largas: 3% por 1,5 km para cada lado, repetidas (45 m)', 800, alt(20, 3, -3).map(g => [1.5, g]), N, (A, P, m) => A.serras.length === 0 && m.share(1) >= 85);
run('t) serra longa e irregular: 4% e 7% alternados por 12 km, com patamares de 500 m', 200, [[5, 0]].concat(Array.from({ length: 8 }, (_, i) => [[1, i % 2 ? 7 : 4], [0.5, 0]]).flat(), [[5, 0]]), N, (A, P) => A.serras.length === 1 && A.serras[0].up === true && Math.abs(A.serras[0].dh - 440) <= 50);
/* o ajuste de rampa limitada, contra a busca exaustiva em perfis pequenos de valores inteiros */
{
  let bad = 0, worst = 0;
  const cost = (u, h) => u.reduce((s, v, i) => s + Math.abs(v - h[i]), 0);
  for (let t = 0; t < 1500; t++) {
    const n = 3 + Math.floor(rnd() * 3), h = Array.from({ length: n }, () => Math.floor(rnd() * 7)), c = Array.from({ length: n - 1 }, () => 1 + Math.floor(rnd() * 2));
    let best = Infinity; const u = new Array(n);
    const rec = i => { if (i === n) { best = Math.min(best, cost(u, h)); return; } for (let v = 0; v <= 6; v++) { if (i && Math.abs(v - u[i - 1]) > c[i - 1]) continue; u[i] = v; rec(i + 1); } };
    rec(0);
    const f = Relevo.fit(h, c), feasible = f.every((v, i) => !i || Math.abs(v - f[i - 1]) <= c[i - 1] + 1e-9), ex = cost(f, h) - best;
    if (!feasible || ex > 1e-9) bad++; worst = Math.max(worst, ex);
  }
  console.log(`ajuste de rampa limitada: 1.500 perfis pequenos contra a busca exaustiva, ${bad} diferentes do ótimo`, bad ? 'FALHA' : 'ok'); if (bad) fails++;
}
/* entradas ruins */
{
  const d = Array.from({ length: 400 }, (_, i) => i * 100), h = d.map(x => 500 + (x > 15000 && x < 23000 ? (x - 15000) * 0.05 : x >= 23000 ? 400 : 0));
  const g = h.slice(); for (let i = 100; i < 130; i++) g[i] = null; g[0] = null; g[399] = undefined; g[250] = NaN;
  const A = Relevo.analyse(d, g), B = Relevo.analyse(d, h);
  let dif = 0; for (let i = 0; i < 400; i++) dif = Math.max(dif, Math.abs(A.h[i] - B.h[i]));
  const ok1 = dif < 3 && A.serras.length === 1 && A.h.every(isFinite);
  console.log('falhas no dado (30 pontos seguidos, as pontas e um NaN): maior diferença', dif.toFixed(1), 'm | serras', A.serras.length, ok1 ? 'ok' : 'FALHA'); if (!ok1) fails++;
  const C = Relevo.analyse([0, 60, 120, 180, 240, 300, 360, 420, 480, 540, 600, 660], [700, 701, 703, 702, 704, 705, 707, 706, 708, 709, 710, 712]);
  const ok2 = C.h.every(isFinite) && C.serras.length === 0;
  console.log('caminho curto (12 pontos, 660 m):', C.cls.join(''), ok2 ? 'ok' : 'FALHA'); if (!ok2) fails++;
  let err = null; try { Relevo.analyse([0, 100, 200, 300], [null, null, null, null]); } catch (e) { err = e.message; }
  console.log('sem nenhum dado: erro =', err, err ? 'ok' : 'FALHA'); if (!err) fails++;
  const z = Relevo.analyse([0, 0, 0, 100, 100, 200, 300, 300, 400], [700, 700, 700, 705, 705, 710, 712, 712, 715]);
  console.log('distâncias repetidas:', z.h.every(isFinite) ? 'ok' : 'FALHA'); if (!z.h.every(isFinite)) fails++;
  const big = build(600, alt(60, 4, -3).map(g => [2.5, g]), 30, { noise: 4 }), t0 = Date.now(); Relevo.analyse(big.d, big.h);
  console.log(`${big.d.length} pontos analisados em ${Date.now() - t0} ms`);
}
console.log(fails ? `FALHA: ${fails} caso(s) fora do esperado` : 'relevo: todos os casos dentro do esperado');
process.exit(fails ? 1 : 0);
