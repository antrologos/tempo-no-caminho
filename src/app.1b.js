
/* ================= previsão combinada: simulações + modelos detalhados =================
   A chance e a força da chuva saem de um conjunto só, com dois tipos de previsão:
   - simulações (ensembles) de três centros, com malha de uns 25 km: medem bem a incerteza;
   - modelos detalhados de até nove centros, com malha de 9 a 25 km: enxergam melhor pancadas e picos.
   Perto da viagem, cada modelo detalhado pesa como várias simulações; com mais antecedência, pesa menos.
   Cada modelo detalhado entra com a hora de passagem e também com a hora vizinha e o trecho vizinho,
   porque pancada de chuva costuma errar um pouco de lugar e de hora (método de vizinhança). */
const ENS = [
  {id: 'ecmwf_ifs025', short: 'ECMWF'},
  {id: 'gfs_seamless', short: 'GFS'},
  {id: 'icon_seamless', short: 'ICON'}
];
/* outros modelos globais: entram só com a chuva, para engrossar o conjunto de modelos detalhados */
const EXTRA = [
  {id: 'kma_seamless', short: 'KMA', org: 'coreano'},
  {id: 'gem_seamless', short: 'GEM', org: 'canadense'},
  {id: 'bom_access_global', short: 'ACCESS', org: 'australiano'},
  {id: 'cma_grapes_global', short: 'CMA', org: 'chinês'},
  {id: 'meteofrance_arpege_world', short: 'ARPEGE', org: 'francês'}
];
API.ens = 'https://ensemble-api.open-meteo.com/v1/ensemble';
API.prev = 'https://previous-runs-api.open-meteo.com/v1/forecast';
const W_EXTRA = 0.6, W_LAG = 0.5;                       /* peso dos modelos extras e da rodada da véspera, em relação aos quatro principais */
/* quantas simulações vale um modelo detalhado, conforme a antecedência em horas */
const detWorth = lead => lead <= 24 ? 6 : lead <= 72 ? 6 - (lead - 24) / 48 * 4 : lead <= 120 ? 2 - (lead - 72) / 48 : 1;
/* vizinhança de cada modelo detalhado: [trecho vizinho, hora vizinha, peso] */
const NB = [[0, 0, 0.4], [0, -1, 0.15], [0, 1, 0.15], [-1, 0, 0.15], [1, 0, 0.15]];

const qtl = (sorted, p) => {
  if(!sorted.length) return null;
  const x = (sorted.length - 1) * p, a = Math.floor(x), b = Math.min(sorted.length - 1, a + 1);
  return sorted[a] + (sorted[b] - sorted[a]) * (x - a);
};
/* quantil com pesos; recebe pares [valor, peso] e os ordena no lugar */
function wqtl(pairs, p){
  if(!pairs.length) return null;
  pairs.sort((a, b) => a[0] - b[0]);
  let tot = 0;
  for(const q of pairs) tot += q[1];
  // Uma igualdade exata no corte (ex. 6 de 12) não deve pular para o
  // próximo volume só porque os pesos decimais somaram 12,000000000000002.
  const target = tot * p - Number.EPSILON * pairs.length * tot;
  let acc = 0;
  for(const q of pairs){ acc += q[1]; if(acc >= target) return q[0]; }
  return pairs[pairs.length - 1][0];
}
// Evitar comparar 0,29999999999999993 com o limiar de 30% como se fosse menor.
const weightedShare = (sum, total) => Math.round(sum / total * 1e12) / 1e12;
const pct = f => f == null ? '' : f > 0 && f < 0.01 ? '<1%' : f < 1 && f > 0.99 ? '>99%' : Math.round(f * 100) + '%';
/* classes de chance: 3 provável, 2 possível, 1 pouco provável, 0 seco */
const klassOf = pop => pop == null ? 0 : pop >= 0.6 ? 3 : pop >= 0.3 ? 2 : pop >= 0.1 ? 1 : 0;
const KLASS = ['', 'pouco provável', 'possível', 'provável'];

/* As simulações têm malha de 0,25°: amostras vizinhas caem na mesma célula e receberiam a mesma série.
   Pedimos uma vez por célula (no máximo 22), o que corta o gasto do limite gratuito pela metade. */
function ensCells(samples){
  let cells = [], idx = [];
  const seen = new Map();
  samples.forEach(s => {
    const k = Math.round(s.lat * 4) + ':' + Math.round(s.lon * 4);
    if(!seen.has(k)){ seen.set(k, cells.length); cells.push({lat: Math.round(s.lat * 4) / 4, lon: Math.round(s.lon * 4) / 4}); }
    idx.push(seen.get(k));
  });
  const MAXC = 22;
  if(cells.length > MAXC){
    // Preservar os dois extremos, inclusive quando há só uma célula a mais.
    const stride = (cells.length - 1) / (MAXC - 1);
    const selected = Array.from({length:MAXC}, (_, j) => Math.round(j * stride));
    // Em trajetos de volta a chegada pode ser uma célula já visitada.
    const end = idx.at(-1);
    if(!selected.includes(end)) selected[clamp(Math.round(end / stride),1,MAXC-2)] = end;
    const kept = selected.map(k => cells[k]);
    const remap = cells.map(c => {
      let nearest=0, distance=Infinity;
      kept.forEach((p,j) => {
        const d=hav([c.lon,c.lat],[p.lon,p.lat]);
        if(d < distance){ nearest=j; distance=d; }
      });
      return nearest;
    });
    idx = idx.map(k => remap[k]);
    cells = kept;
  }
  return {cells, idx};
}

/* Preservar o horário da resposta mais antiga ao reunir consultas. */
function weatherMeta(j){ return {cached: !!j.__cached, fetchedAt: j.__fetchedAt || Date.now()}; }
function weatherAge(groups){
  const sources = groups.flatMap(group => Object.values(group)).filter(Boolean);
  const times = sources.map(d => d.fetchedAt).filter(Number.isFinite);
  return {cached: sources.some(d => d.cached), fetchedAt: times.length ? Math.min(...times) : null};
}

/* O Open-Meteo omite o identificador zero. Respostas sem identificadores
   conservam a ordem da consulta. Nunca atribuir um local duplicado a outro. */
function locationsOf(body, count){
  const rows = Array.isArray(body) ? body : [body];
  if(rows.length !== count) throw new Error('Resposta fora do formato esperado');
  if(!rows.some(loc => loc?.location_id != null)) return rows;
  const ordered = [];
  for(const loc of rows){
    const index = loc?.location_id ?? 0;
    if(!Number.isInteger(index) || index < 0 || index >= count || index in ordered)
      throw new Error('Localidades inconsistentes na previsão');
    ordered[index] = loc;
  }
  return ordered;
}

// Unidades padrão da API. Uma divergência explícita invalida só a série
// correspondente, sem converter, por exemplo, quilômetros de visibilidade em metros.
const openUnits = {temperature_2m:'°C', wind_speed_10m:'km/h', wind_gusts_10m:'km/h',
  precipitation:'mm', showers:'mm', snowfall:'cm', visibility:'m', cape:'J/kg', weather_code:'wmo code'};
function openSeries(loc, key, variable){
  const unit = loc?.hourly_units?.[key], expected = openUnits[variable];
  if(expected && unit != null && String(unit).toLowerCase() !== expected.toLowerCase()) return null;
  return loc?.hourly?.[key];
}

/* Só usar o índice como hora depois de conferir o eixo UTC. Uma série com
   lacuna em uma localidade não deve adiantar os valores de todas as horas seguintes. */
function hourlyGrid(arr){
  const axes = arr.map(loc => loc?.hourly?.time).map(times =>
    Array.isArray(times) && times.length && times.every((v,i) =>
      Number.isSafeInteger(v) && v % 3600 === 0 && (!i || v > times[i-1])) ? times : null);
  const valid = axes.filter(Boolean);
  if(!valid.some(axis => axis.length >= 2)) throw new Error('Sem horas válidas na resposta');
  const start = Math.min(...valid.map(a => a[0])), end = Math.max(...valid.map(a => a.at(-1)));
  const n = 1 + (end - start) / 3600;
  if(n > 31 * 24) throw new Error('Intervalo de previsão inválido');
  const row = (i, values) => {
    const axis = axes[i];
    if(!axis || !Array.isArray(values) || values.length !== axis.length) return null;
    const result = Array(n).fill(null);
    axis.forEach((t,j) => {
      const k = (t - start) / 3600;
      if(k >= 0 && k < n && Number.isFinite(values[j])) result[k] = values[j];
    });
    return result;
  };
  return {t0:start * 1000,n,row};
}

async function fetchEnsemble(modelId, grid, startDate, endDate, signal){
  const u = API.ens +
    '?latitude=' + grid.cells.map(c => c.lat.toFixed(2)).join(',') +
    '&longitude=' + grid.cells.map(c => c.lon.toFixed(2)).join(',') +
    '&hourly=precipitation&models=' + modelId +
    '&timeformat=unixtime&start_date=' + startDate + '&end_date=' + endDate;
  const j = await cachedJSON(u, {signal, timeout: 45000, cost: grid.cells.length * ({ecmwf_ifs025: 5.1, gfs_seamless: 3.1, icon_seamless: 4}[modelId] || 4)});
  const arr = locationsOf(j, grid.cells.length);
  /* um vetor por membro: "precipitation" (controle) e "precipitation_member01", "…02", … */
  const keys = [...new Set(arr.flatMap(loc => Object.keys(loc?.hourly || {})))].filter(k => /^precipitation(?:_member\d+)?$/.test(k));
  if(!keys.length) throw new Error('Sem membros na resposta');
  const {t0,n,row} = hourlyGrid(arr);
  const cellRows = arr.map((loc,i) => keys.map(k => row(i,openSeries(loc,k,'precipitation')) || []));
  if(!cellRows.some(r => r.some(a => a.some(x => x != null)))){ const e = new Error('Sem dados para esse período'); e.empty = true; throw e; }
  return {...weatherMeta(j), t0, n, m: keys.length, rows: grid.idx.map(c => cellRows[c])};
}

/* vários modelos numa consulta só: menos pedidos simultâneos e menos peso no limite gratuito */
async function fetchModels(models, vars, samples, startDate, endDate, base, signal, ttl){
  const u = (base || API.meteo) +
    '?latitude=' + samples.map(s => s.lat.toFixed(4)).join(',') +
    '&longitude=' + samples.map(s => s.lon.toFixed(4)).join(',') +
    '&hourly=' + vars.join(',') +
    '&models=' + models.map(m => m.id).join(',') +
    '&timeformat=unixtime&start_date=' + startDate + '&end_date=' + endDate;
  const j = await cachedJSON(u, {signal, ttl, timeout: 40000, cost: samples.length * Math.max(1, vars.length * models.length / 10)});
  const arr = locationsOf(j, samples.length);
  const {t0,n,row} = hourlyGrid(arr), out = {};
  for(const m of models){
    const data = {};
    for(const v of vars){
      const variable = v.replace(/_previous_day\d+$/, '');
      data[variable] = arr.map((loc,i) => {
        const modelKey = `${v}_${m.id}`;
        const key = models.length === 1 && !loc?.hourly?.[modelKey] ? v : modelKey;
        return row(i, openSeries(loc,key,variable));
      });
    }
    /* Uma variável ausente não invalida as demais. */
    const pr = Object.keys(data).filter(key => key !== 'is_day').flatMap(key => data[key]);
    out[m.id] = pr.some(a => a && a.some(x => x != null)) ? {...weatherMeta(j), t0, n, data} : null;
  }
  out.elev = arr.map(loc => Number.isFinite(loc?.elevation) ? loc.elevation : null);
  return out;
}

/* Os modelos detalhados têm malha de 9 a 25 km: mais de 48 pontos num trajeto não acrescenta informação e só gasta
   o limite gratuito. Com mais trechos que isso, pedimos 48 pontos e cada trecho usa o ponto mais próximo. */
function detSubset(samples){
  const N = samples.length, M = 48;
  if(N <= M) return {pts: samples, map: null};
  const pts = [], map = [];
  for(let q = 0; q < M; q++) pts.push(samples[Math.round(q * (N - 1) / (M - 1))]);
  // As amostras da rota são equidistantes no tempo, não no espaço.
  // Em curvas ou engarrafamentos o índice mais próximo pode ficar bem longe.
  for(const s of samples){
    let nearest = 0, distance = Infinity;
    for(let j = 0; j < M; j++){
      const d = hav([s.lon,s.lat],[pts[j].lon,pts[j].lat]);
      if(d < distance){ nearest = j; distance = d; }
      if(!distance) break;
    }
    map.push(nearest);
  }
  return {pts, map};
}
function expandDet(d, map){
  if(!map || !d) return d;
  const data = {};
  for(const v in d.data){ const rows = d.data[v]; data[v] = rows ? map.map(k => rows[k]) : rows; }
  return {...d, data};
}

/* quando a previsão vem toda do Google, os modelos não são consultados: fica este conjunto vazio no lugar */
const emptyWx = () => ({models: {}, list: [], failed: [], beyond: [], extra: {list: [], data: {}}, lag: {data: {}, n: 0},
  ens: {list: [], data: {}, total: 0}, cells: 0, cost: 0, detPts: 0, span: [0, 0], none: true});

async function loadWeather(samples, dep, routeDur, {valid = () => true, onPartial, signal, live = false, quick = false, repair = false} = {}){
  const current = () => !signal?.aborted && valid();
  if(!current()) return null;
  const day0 = startOfDay(dep);
  /* pede o dia da saída e mais dois: mudar a data ou a hora dentro dessa janela não gasta nova consulta */
  const need1 = day0 + 2 * DAY + routeDur * 1000 * 1.3 + HOUR;
  const now = new Date();
  const lastDay = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()) + 15 * DAY;
  if(day0 > lastDay) throw new AppError('Só existe previsão para os próximos 15 dias.');
  const startDate = isoUTC(day0), endDate = isoUTC(Math.min(need1, lastDay));
  const grid = ensCells(samples), sub = detSubset(samples), Q = sub.pts, N = Q.length, ex = d => expandDet(d, sub.map);
  // Em viagem, uma mudança de estrada pode consumir a franquia do minuto.
  // Antes de recusar tudo, tente manter a consulta com os riscos essenciais.
  const estCore = Math.round(N * Math.max(1, VARS.length * MODELS.length / 10));
  const estAll = Math.round(estCore + N * 2 + grid.cells.length * 12.2);
  const coreOnly = quick || (live && Budget.wait(estAll, live) > 0);
  const est = coreOnly ? estCore : estAll;
  const wait = Budget.wait(est, live);
  if(wait){
    const err = new AppError(`O limite gratuito de consultas deste aparelho foi atingido por agora. Tente de novo em ${minText(wait / MIN)}.`);
    err.retryAfterMs = wait;
    throw err;
  }

  // Uma página HTTP válida também pode omitir uma hora. Só na recuperação
  // de uma lacuna próxima, revalidar os modelos principais aos 20 min.
  // As demais fontes conservam os 40 min e o mesmo controle de cota.
  const ttl = live && repair ? 20*MIN : undefined;
  const single = async id => {
    if(!current()) throw new Error('consulta cancelada');
    const d = (await fetchModels([{id}], VARS, Q, startDate, endDate, undefined, signal, ttl))[id];
    if(!d) throw Object.assign(new Error('Modelo sem dados para esse período'), {empty:true});
    return d;
  };
  // Durante uma pane, separar o mesmo pedido em até cinco chamadas só
  // atrasa o aviso de indisponibilidade e pressiona ainda mais o serviço.
  const outage = e => live && (e?.status >= 500 || e?.name === 'AbortError' || e?.name === 'TypeError');
  const core = async () => {
    try{ return await fetchModels(MODELS, VARS, Q, startDate, endDate, undefined, signal, ttl); }
    catch(e){
      if(!current() || e.status === 429 || outage(e)) throw e;
      /* a consulta conjunta falhou (por exemplo, um modelo recusado): tenta um por um */
      const rs = await Promise.allSettled(MODELS.map(async m => {
        try{ return await single(m.id); }
        catch(err){ if(m.alt && !err.empty && err.status === 400) return single(m.alt); throw err; }
      }));
      if(rs.every(r => r.status === 'rejected' && !(r.reason && r.reason.empty))) throw rs[0].reason;
      const out = {};
      rs.forEach((r, k) => { out[MODELS[k].id] = r.status === 'fulfilled' ? r.value : (r.reason && r.reason.empty ? null : undefined); });
      return out;
    }
  };
  // A mesma consulta alimenta a prévia e o resultado completo. Não esperar
  // rodadas antigas para informar os primeiros riscos ao mudar de caminho.
  const primary = core();
  const others = coreOnly ? [] : [
    fetchModels(EXTRA, ['precipitation'], Q, startDate, endDate, undefined, signal),
    fetchModels(MODELS, ['precipitation_previous_day1'], Q, startDate, endDate, API.prev, signal),
    ...ENS.map(e => fetchEnsemble(e.id, grid, startDate, endDate, signal))
  ];
  const all = Promise.allSettled([primary, ...others]);
  function baseWeather(data){
    const wx = {models: {}, list: [], failed: [], beyond: [], extra: {list: [], data: {}}, lag: {data: {}, n: 0},
      ens: {list: [], data: {}, total: 0}, cells: grid.cells.length, cost: est, detPts: N,
      span: [Date.parse(startDate + 'T00:00:00Z'), Date.parse(endDate + 'T23:00:00Z')]};
    MODELS.forEach(m => {
      const d = data?.[m.id];
      if(d){ wx.models[m.id] = ex(d); wx.list.push(m); }
      else if(d === null) wx.beyond.push(m);
      else wx.failed.push(m);
    });
    const elev = data?.elev;
    wx.elev = elev && sub.map ? sub.map.map(k => elev[k]) : elev || null;
    return wx;
  }
  if(onPartial && !coreOnly){
    const data = await primary.catch(() => null);
    if(!current()) return null;
    if(data){
      const early = baseWeather(data);
      if(early.list.length) onPartial({...early, ...weatherAge([early.models]), progressive:true});
    }
  }
  const [coreR, extraR, lagR, ...eres] = await all;
  if(!current()) return null;
  const wx = baseWeather(coreR.value);
  if(coreOnly) wx.coreOnly = true;
  if(extraR?.status === 'fulfilled') EXTRA.forEach(m => { const d = extraR.value[m.id]; if(d){ wx.extra.list.push(m); wx.extra.data[m.id] = ex(d); } });
  if(lagR?.status === 'fulfilled') MODELS.forEach(m => { const d = lagR.value[m.id]; if(d){ wx.lag.data[m.id] = ex(d); wx.lag.n++; } });
  eres.forEach((r, k) => {
    if(r.status !== 'fulfilled') return;
    wx.ens.list.push(ENS[k]); wx.ens.data[ENS[k].id] = r.value; wx.ens.total += r.value.m;
  });
  if(!wx.list.length){
    try{
      if((live && coreR.reason?.status === 429) || outage(coreR.reason)) throw coreR.reason;
      wx.models[FALLBACK_MODEL.id] = ex(await single(FALLBACK_MODEL.id));
      wx.list.push(FALLBACK_MODEL); wx.failed = [];
    }catch(e){
      if(!current()) return null;
      const why = (coreR.reason && coreR.reason.status === 429) || e.status === 429 ? ' O limite gratuito de consultas foi atingido; espere um pouco.' : '';
      if(wx.ens.total < 10 && wx.extra.list.length < 2){
        const err = new AppError('O serviço de previsão não respondeu.' + why + ' Tente de novo em instantes.');
        if(why) err.retryAfterMs = MIN;
        throw err;
      }
    }
  }
  if(!current()) return null;
  return Object.assign(wx, weatherAge([wx.models, wx.extra.data, wx.lag.data, wx.ens.data]));
}
/* Sinais complementares de risco, mesmo quando toda a chance de precipitação vem do Google. */
const FOG_VARS = ['weather_code', 'visibility', 'wind_gusts_10m', 'wind_speed_10m', 'snowfall'];
async function loadFog(samples, dep, routeDur){
  const day0 = startOfDay(dep), now = new Date();
  const lastDay = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()) + 15 * DAY;
  if(day0 > lastDay) return null;
  const startDate = isoUTC(day0), endDate = isoUTC(Math.min(day0 + 2 * DAY + routeDur * 1000 * 1.3 + HOUR, lastDay));
  const sub = detSubset(samples), Q = sub.pts;
  if(Budget.wait(Q.length * Math.max(1, FOG_VARS.length * MODELS.length / 10))) return null;
  let r, list = MODELS;
  try{ r = await fetchModels(MODELS, FOG_VARS, Q, startDate, endDate); }
  catch(e){
    if(e.status === 429) throw e;
    /* a consulta conjunta foi recusada (um modelo fora do ar, por exemplo): fica a combinação automática do Open-Meteo */
    list = [FALLBACK_MODEL];
    r = await fetchModels(list, FOG_VARS, Q, startDate, endDate);
  }
  const fog = {models: {}, list: [], pts: Q.length, span: [Date.parse(startDate + 'T00:00:00Z'), Date.parse(endDate + 'T23:00:00Z')]};
  list.forEach(m => { const d = r[m.id]; if(d){ fog.models[m.id] = expandDet(d, sub.map); fog.list.push(m); } });
  return fog.list.length ? Object.assign(fog, weatherAge([fog.models])) : null;
}

/* a previsão carregada cobre uma viagem que sai em dep? */
const wxCovers = (wx, dep, dur) => !!(wx && wx.span && dep >= wx.span[0] && dep + dur * 1000 * 1.3 < wx.span[1]);

/* a hora (índice) de um conjunto de dados que cobre o instante t; -1 se estiver fora */
const hourIdx = (d, t) => { const x = (t - d.t0) / HOUR; if(x < -1) return -1; const h = Math.floor(x) + 1; return h < d.n ? h : -1; };

/* os modelos detalhados que entram no conjunto, com o peso de cada um */
function detMembers(W){
  if(W.det) return W.det;
  const out = [];
  for(const m of W.list) out.push({id: m.id, d: W.models[m.id], w: 1});
  if(W.extra) for(const m of W.extra.list) out.push({id: m.id, d: W.extra.data[m.id], w: W_EXTRA});
  if(W.lag) for(const id in W.lag.data) out.push({id, d: W.lag.data[id], w: W_LAG, lag:true});
  return (W.det = out);
}

/* o conjunto inteiro para a amostra i no instante t: chance de chuva e, se chover, a força dela.
   Com o ajuste ligado, cada previsão só conta como chuva acima do limiar aprendido para o seu modelo,
   e a fração do conjunto com chuva passa pela curva que a leva até a frequência observada. */
function ensAt(i, t, state = S){
  const W = state.wx, E = W.ens, N = state.samples.length, cal = Calib.active(), lagged = cal && Calib.needsLags();
  const K = detWorth(Math.max(0, (t - Date.now()) / HOUR));
  const pairs = [];                    /* [valor, peso, limiar de chuva] */
  // Contar membros diretos separadamente da mistura ponderada, que inclui vizinhos.
  let heavyE = 0, heavyD = 0, moderateE = 0, moderateD = 0, directD = 0;
  let nE = 0, wetE = 0, tb = 0, wb = 0, ta = 0, wa = 0, tm = 0, sm = 0;
  /* para a curva do ajuste: a chuva prevista 2 a 4 h antes e depois, e o volume na hora */
  const side = (arr, h, n, w, th) => {
    for(let dk = -4; dk <= 4; dk++){
      if(dk > -2 && dk < 2) continue;
      const hh = h + dk;
      if(hh < 0 || hh >= n) continue;
      const v = arr[hh];
      if(!Number.isFinite(v) || v < 0) continue;
      if(dk < 0){ tb += w; if(v >= th) wb += w; }
      else { ta += w; if(v >= th) wa += w; }
    }
  };
  if(E && E.list.length) for(const e of E.list){
    const d = E.data[e.id], h = hourIdx(d, t);
    if(h < 0) continue;
    const rows = d.rows[i], th = Calib.thr(e.id);
    for(let m = 0; m < rows.length; m++){
      const v = rows[m][h];
      if(!Number.isFinite(v) || v < 0) continue;
      pairs.push([v, 1, th]); nE++;
      if(v >= WET) wetE++;
      if(v >= 2) moderateE++;
      if(v >= 6) heavyE++;
      if(lagged){ tm += 1; sm += Math.cbrt(Math.min(v, 20)); side(rows[m], h, d.n, 1, th); }
    }
  }
  let nD = 0, current = nE > 0;
  for(const mem of detMembers(W)){
    const d = mem.d, h = hourIdx(d, t);
    if(h < 0) continue;
    const P = d.data.precipitation, th = Calib.thr(mem.id);
    /* Um vizinho não preenche uma lacuna na hora e no ponto avaliados. */
    if(!Number.isFinite(P?.[i]?.[h]) || P[i][h] < 0) continue;
    if(!mem.lag){
      current = true;
      directD++;
      if(P[i][h] >= 2) moderateD++;
      if(P[i][h] >= 6) heavyD++;
    }
    let got = false;
    for(const nb of NB){
      const j = i + nb[0], hh = h + nb[1];
      if(j < (state.liveFrom || 0) || j >= N || hh < 0 || hh >= d.n || !P[j]) continue;
      const v = P[j][hh];
      if(!Number.isFinite(v) || v < 0) continue;
      pairs.push([v, nb[2] * mem.w * K, th]); got = true;
    }
    if(got) nD++;
    if(lagged && P[i]){
      const w = mem.w * K, v0 = P[i][h];
      if(v0 != null){ tm += w; sm += w * Math.cbrt(Math.min(v0, 20)); }
      side(P[i], h, d.n, w, th);
    }
  }
  // Rodadas da véspera podem complementar, mas sozinhas não cobrem uma lacuna atual.
  if(!current || (nE < 10 && directD < 2)) return null;
  let tot = 0, wet = 0, wetT = 0, w2 = 0, w6 = 0, w15 = 0;
  const wetPairs = [];
  for(const q of pairs){
    tot += q[1];
    if(q[0] >= WET) wet += q[1];
    if(q[0] >= q[2]){ wetT += q[1]; wetPairs.push(q); }
    if(q[0] >= 2) w2 += q[1];
    if(q[0] >= 6) w6 += q[1];
    if(q[0] >= 15) w15 += q[1];
  }
  const popRaw = weightedShare(wet,tot), xT = weightedShare(wetT,tot);
  const pop = cal ? Calib.prob([xT, tb ? wb / tb : 0, ta ? wa / ta : 0, tm ? sm / tm : 0]) : popRaw;
  let p2 = weightedShare(w2,tot), p6 = weightedShare(w6,tot), p15 = weightedShare(w15,tot);
  if(cal){ const r = xT > 0 ? pop / xT : 0; p2 = Math.min(pop, p2 * r); p6 = Math.min(p2, p6 * r); p15 = Math.min(p6, p15 * r); }    /* as chances de chuva moderada e forte encolhem na mesma proporção */
  return {n: nE, nDet: nD, directD, heavyE, heavyD, moderateE, moderateD, pop, popRaw, cal: !!cal, p2, p6, p15,
    popSim: nE >= 10 ? wetE / nE : null,            /* só as simulações, como era antes: fica guardado para a conferência */
    wetMed: wetPairs.length ? wqtl(wetPairs.slice(), 0.5) : null, wetQ90: wetPairs.length ? wqtl(wetPairs, 0.9) : null};
}

/* Contar apenas cenários completos, percorrendo cada membro sem misturar pontos de cenários
   diferentes. Um acumulado horário não informa quantos minutos chove durante o trajeto. */
function ensTrip(dep, first = S.liveFrom || 0){
  const W = S.wx, E = W.ens, k = 1 + S.slack, N = S.samples.length, wetPath = [], peaks = [], ws = [];
  const K = detWorth(Math.max(0, (dep - Date.now()) / HOUR));
  const walk = (get, w, th) => {
    let wet = false, peak = 0, known = 0;
    for(let i = first; i < N; i++){
      const v = get(i);
      if(!Number.isFinite(v) || v < 0) continue;
      known++;
      if(v >= th) wet = true;
      if(v > peak) peak = v;
    }
    if(!known || known !== N - first) return 0;
    wetPath.push(wet); peaks.push(peak); ws.push(w);
    return 1;
  };
  const hs = new Int32Array(N);
  let nE = 0, nD = 0;
  if(E && E.list.length) for(const e of E.list){
    const d = E.data[e.id];
    for(let i = 0; i < N; i++) hs[i] = hourIdx(d, dep + S.samples[i].t * 1000 * k);
    const th = Calib.thr(e.id);
    for(let m = 0; m < d.m; m++) nE += walk(i => hs[i] < 0 ? null : d.rows[i][m][hs[i]], 1, th);
  }
  let current = nE > 0, directD = 0;
  for(const mem of detMembers(W)){
    const d = mem.d, P = d.data.precipitation;
    for(let i = 0; i < N; i++) hs[i] = hourIdx(d, dep + S.samples[i].t * 1000 * k);
    const complete = walk(i => (hs[i] < 0 || !P?.[i]) ? null : P[i][hs[i]], mem.w * K, Calib.thr(mem.id));
    nD += complete;
    if(complete && !mem.lag){ current = true; directD++; }
  }
  if(!current || (nE < 10 && directD < 2)) return null;
  const total = ws.reduce((a,w) => a+w, 0);
  const share = f => weightedShare(ws.reduce((a,w,q) => a + (f(q) ? w : 0), 0), total);
  return {n:nE, nDet:nD, pAny:share(q => wetPath[q]), pMod:share(q => peaks[q] >= 2),
    pHeavy:share(q => peaks[q] >= 6), pVeryHeavy:share(q => peaks[q] >= 15)};
}

const primGoogle = () => !S.demo && Prefs.get().prim !== 'app' && Goog.allowed();
const validPop = x => Number.isFinite(x) && x >= 0 && x <= 1;
const passStart = t => Math.floor(t / HOUR) * HOUR;

/* Uma informação por fenômeno e intervalo. Cada tela pode encurtar o texto, mantendo o mesmo critério. */
/* A fase não se deduz da temperatura do ar. Uma indicação de gelo é uma
   previsão atmosférica, não uma medição do estado do pavimento. */
const phaseLabels = {
  freezing: 'Chuva ou garoa congelante possível', ice: 'Risco de formação de gelo',
  sleet: 'Possível precipitação de gelo ou neve derretida',
  snow: 'Neve possível', hail: 'Granizo possível'
};
function googlePhase(g, phase){
  // A chance pode se referir a uma mistura. Não atribuir o percentual a uma fase específica.
  const kind = g.pop === 0 && !(g.qpf > 0) ? '' : g.precipType;
  const types = [kind, g.type].filter(Boolean).join(' ');
  const note = (k, detail) => { phase[k] = {source:'Google', evidence:detail}; };
  if(/FREEZING_(RAIN|DRIZZLE)/.test(types)) note('freezing', types);
  if(/SLEET|ICE_PELLETS/.test(types)) note('sleet', types);
  if(/SNOW/.test(types) || g.snowMM > 0) note('snow', g.snowMM > 0 ? g.snowMM : types);
  if(/HAIL/.test(types)) note('hail', types);
  if(g.iceMM > 0) note('ice', g.iceMM);
}
function pointRisks(p){
  const out = [];
  const add = (kind, level, label, source, evidence) => out.push({
    kind, level, label, source, evidence, from: source === 'Google' ? p.googleFrom : passStart(p.t),
    to: source === 'Google' ? p.googleTo : passStart(p.t) + HOUR, t: p.t, i: p.i,
    when: source === 'Google' ? p.googleAt : p.modelsAt, partial: p.partial
  });
  for(const kind of Object.keys(phaseLabels)){
    const signal = p[kind];
    if(signal) add(kind, 3, phaseLabels[kind], signal.source, signal.evidence);
  }
  if(p.thunder) add('thunder', 3, 'Trovoada possível' + (p.th != null && p.th >= 40 ? ' (' + nf(p.th) + '%)' : ''), p.thunderSource, p.thunderSource === 'Google' ? p.th : p.thunderCode);
  if(p.gustAlert) add('wind', 3, 'Rajadas de ' + nf(Math.round(p.gust)) + ' km/h', p.gustSource, p.gust);
  if(p.speedAlert) add('sustained', 3, 'Vento sustentado de ' + nf(Math.round(p.speed)) + ' km/h', p.speedSource, p.speed);
  if(p.lowVis) add('visibility', p.vis <= 1000 ? 3 : 2, 'Visibilidade reduzida (' + visText(p.vis) + ')', p.visSource, p.vis);
  if(p.fog) add('fog', 2, 'Neblina possível', p.fogBy.m ? 'Open-Meteo' : 'Google', p.fogBy);
  if(p.heat) add('heat', 2, 'Calor de ' + nf(Math.round(p.temp)) + ' °C', p.tempSource, p.temp);
  // Um volume válido do Google, inclusive zero, tem prioridade sobre a
  // distribuição aberta nesse período. Os outros riscos continuam independentes.
  const openLevel = p.googleRain ? 0 : p.ens ? (p.ens.p6 >= 0.3 ? 3 : p.ens.p2 >= 0.3 ? 2 : 0) :
    p.popApp >= 0.3 && p.conditional >= 2 ? (p.conditional >= 6 ? 3 : 2) : 0;
  const googleLevel = p.gqpf >= 6 ? 3 : p.gqpf >= 2 ? 2 : 0;
  if(googleLevel && googleLevel >= openLevel) add('rain', googleLevel, nf(p.gqpf, 1) + ' mm previstos em uma hora', 'Google', p.gqpf);
  else if(openLevel && p.ens){
    const strong = p.ens.p6 >= 0.3;
    const prob = strong ? p.ens.p6 : p.ens.p2;
    const nearby = (strong ? p.ens.heavyE + p.ens.heavyD : p.ens.moderateE + p.ens.moderateD) === 0;
    // A vizinhança pode sustentar o aviso, mas não confirma o ponto e a hora exatos.
    const text = nearby ? 'Sinal de ' + (strong ? 'chuva forte' : 'chuva moderada') +
        ' em previsões próximas ou anteriores. Local e hora incertos' :
      pct(prob) + ' de chance de ' + (strong ? '6' : '2') + ' mm ou mais em uma hora';
    add('rain', openLevel, text, 'Open-Meteo', prob);
    if(nearby) out.at(-1).nearbyOnly = true;
  } else if(openLevel){
    add('rain', openLevel, 'Possibilidade de ' + (p.solid ? 'precipitação' : 'chuva') + ' de ' + nf(p.conditional, 1) + ' mm em uma hora', 'Open-Meteo', p.conditional);
  }
  // Os códigos do provedor descrevem intensidade, sem um limiar numérico comum.
  // Não somar um segundo aviso de chuva nem transformá-los em probabilidade de 6 mm.
  if(!p.solid && p.heavySignal && Math.max(googleLevel,openLevel) < 3){
    const idx = out.findIndex(r => r.kind === 'rain');
    if(idx >= 0) out.splice(idx,1);
    const signal = p.heavySignal;
    const text = signal.source === 'Google' ? 'Google indica possibilidade de chuva forte' :
      'Há previsão de chuva forte em ' + signal.count + (signal.count === 1 ? ' modelo' : ' modelos');
    add('rain', 3, text, signal.source, signal.code);
    if(!openLevel && !googleLevel && signal.source !== 'Google' && signal.count === 1)
      out.at(-1).indirect = true;
  }
  return out.sort((a,b) => b.level - a.level);
}

/* Códigos publicados em https://open-meteo.com/en/docs (tab. WMO).
   Código desconhecido não confirma ausência de trovoadas. */
const openCodes = new Set([0,1,2,3,45,48,51,53,55,56,57,61,63,65,66,67,71,73,75,77,80,81,82,85,86,95,96,97,99]);

/* ================= a viagem para um horário de saída ================= */
function computeTrip(dep){
  const k = 1 + S.slack, md = MODES[S.mode], models = S.wx.list, useG = primGoogle();
  const first = clamp(S.liveFrom || 0, 0, S.samples.length - 1);
  const pts = S.samples.map((s, i) => {
    const t = dep + s.t * 1000 * k;
    if(i < first) return {i, t, km: s.dist / 1000, past: true, pop: null, amt: null, klass: 0, risks: [],
      per: Object.fromEntries(models.map(m => [m.id, {p:null, code:null}]))};
    const per = {}, ps = [], temps = [], capes = [], wetHR = [];
    let gust = null, speed = null, vis = null, night = null, thunder = 0, sky = null, sumP = 0, sumS = 0;
    const phase = {};
    /* Neblina exige o código correspondente. A visibilidade tem alerta próprio. */
    let fogM = 0, fogOf = 0, fogG = false, codeKnown = false, heavySignal = null;
    const fogVote = code => {
      if(!openCodes.has(code)) return;
      fogOf++;
      if(code === 45 || code === 48) fogM++;
    };
    const openRisks = d => {
      const code = valueAt(d, 'weather_code', i, t, 'bucket');
      const near = valueAt(d, 'weather_code', i, t, 'near');
      const rawVis = valueAt(d, 'visibility', i, t, 'near');
      const v = Number.isFinite(rawVis) && rawVis >= 0 ? rawVis : null;
      const g = valueAt(d, 'wind_gusts_10m', i, t, 'bucket');
      const w = valueAt(d, 'wind_speed_10m', i, t, 'near');
      const snowCM = valueAt(d, 'snowfall', i, t, 'bucket');
      if(Number.isFinite(g) && g >= 0) gust = Math.max(gust ?? 0, g);
      if(Number.isFinite(w) && w >= 0) speed = Math.max(speed ?? 0, w);
      if(v != null) vis = vis == null ? v : Math.min(vis, v);
      fogVote(near);
      const signal = (k, evidence) => { phase[k] = {source:'Open-Meteo', evidence}; };
      if(near === 48) signal('ice', near);
      if(openCodes.has(code)){
        codeKnown = true;
        if(code === 65 || code === 82)
          heavySignal = {source:'Open-Meteo', code, count:(heavySignal?.count || 0) + 1};
        if([95,96,97,99].includes(code)) thunder = Math.max(thunder, code);
        if(code === 96 || code === 99) signal('hail', code);
        if([56,57,66,67].includes(code)) signal('freezing', code);
        if([71,73,75,77,85,86].includes(code)) signal('snow', code);
      }
      if(openCodes.has(near) && sky == null && near <= 3) sky = near;
      if(Number.isFinite(snowCM) && snowCM > 0) signal('snow', {snowCM});
      return code;
    };
    for(const m of models){
      const d = S.wx.models[m.id];
      const raw = valueAt(d, 'precipitation', i, t, 'bucket');
      const p = Number.isFinite(raw) && raw >= 0 ? raw : null;
      const sh = valueAt(d, 'showers', i, t, 'bucket');
      const cp = valueAt(d, 'cape', i, t, 'near');
      const code = openRisks(d);
      const T = valueAt(d, 'temperature_2m', i, t, 'interp');
      const dn = valueAt(d, 'is_day', i, t, 'near');
      per[m.id] = {p, code};
      if(p != null){ ps.push(p); if(p >= Calib.thr(m.id)) wetHR.push(p); }
      if(p != null && p >= WET && sh != null){ sumP += p; sumS += Math.min(p, sh); }
      if(cp != null) capes.push(cp);
      if(T != null) temps.push(T);
      if(dn != null && night == null) night = dn === 0;
    }
    /* só o Google em uso: a neblina dos modelos vem da consulta leve (loadFog), que chega logo depois da tela */
    if(!models.length && S.wx.fog) for(const m of S.wx.fog.list){
      openRisks(S.wx.fog.models[m.id]);
    }
    const n = ps.length;
    const med = n ? median(ps) : null, max = n ? Math.max(...ps) : null, min = n ? Math.min(...ps) : null;
    let temp = temps.length ? median(temps) : null;
    const cape = capes.length ? median(capes) : null;
    const ens = ensAt(i, t);

    const popApp = ens ? ens.pop : (n ? wetHR.length / n : null);
    const gq = !S.demo ? Goog.at(i, t) : null;
    const usePop = !!(useG && gq && validPop(gq.pop));
    const pop = usePop ? gq.pop : (popApp ?? (gq && validPop(gq.pop) ? gq.pop : null));
    const gqpf = gq && Number.isFinite(gq.qpf) && gq.qpf >= 0 ? gq.qpf : null;
    const googleRain = useG && gqpf != null;
    // A consulta complementar de neblina também traz códigos de chuva.
    // O código forte do próprio Google continua válido mesmo com poucos mm.
    if(googleRain) heavySignal = null;
    const th = gq && Number.isFinite(gq.th) && gq.th >= 0 && gq.th <= 100 ? gq.th : null;
    const thunderG = !!(gq && (th >= 40 || /THUNDER/.test(gq.type || '')));
    const thunderSource = thunderG ? 'Google' : 'Open-Meteo';
    const open = 'Open-Meteo';
    let tempSource = open, gustSource = open, speedSource = open, visSource = open;
    if(gq){
      googlePhase(gq, phase);
      if(/^(?:HEAVY_RAIN(?:_SHOWERS)?|HEAVY_THUNDERSTORM_RAIN)$/.test(gq.type || ''))
        heavySignal = {source:'Google', code:gq.type};
      if((useG || temp == null) && gq.temp != null){ temp = gq.temp; tempSource = 'Google'; }
      if(gq.gust != null && (gust == null || gq.gust > gust)){ gust = gq.gust; gustSource = 'Google'; }
      if(gq.speed != null && (speed == null || gq.speed > speed)){ speed = gq.speed; speedSource = 'Google'; }
      if(gq.vis != null && (vis == null || gq.vis < vis)){ vis = gq.vis; visSource = 'Google'; }
      if((useG || night == null) && gq.day != null) night = !gq.day;
      fogG = /FOG/.test(gq.type || '') || (gq.vis != null && gq.vis <= 2000 && gq.rh >= 95 && gqpf != null && gqpf < 2);
    }
    const solid = Object.keys(phase).length > 0;
    const windPeak = gust == null ? speed : speed == null ? gust : Math.max(gust, speed);
    const lowVis = vis != null && (vis <= 1000 || (vis <= 2000 && fogG));
    const klass = klassOf(pop);
    const conditional = ens ? ens.wetMed : (wetHR.length ? median(wetHR) : null);
    const googleAmount = gqpf != null && (useG || conditional == null);
    const amt = googleAmount ? gqpf : conditional;
    const hi = googleAmount ? gqpf : (ens ? ens.wetQ90 : (wetHR.length ? Math.max(...wetHR) : null));
    const amtSource = amt == null ? null : googleAmount ? 'Google' : open;
    /* os modelos principais ainda podem destoar do conjunto: 2 = pico mais forte; 1 = chuva onde o conjunto dá pouca chance */
    const hrMore = (googleRain || !ens || !n) ? 0 : (klass >= 2 && max >= WET && hi != null && catOf(max) > catOf(hi)) ? 2 : (!gq && klass < 2 && wetHR.length * 2 >= n) ? 1 : 0;
    /* tipo de chuva: pancada (convectiva, localizada) ou contínua (de frente, espalhada).
       Vem da parte da chuva que os modelos atribuem a pancadas e, na falta dela, da energia para tempestades (CAPE). */
    let regime = null;
    if(klass >= 1 && !solid){
      if(!googleRain && sumP > 0){ const fc = sumS / sumP; regime = fc >= 0.6 ? 'pancada' : fc <= 0.3 ? 'continua' : 'mista'; }
      else if(!googleRain && cape != null && cape >= 800) regime = 'pancada';
      /* No modo Google, a descrição de pancadas vem da mesma fonte do volume. */
      if(!regime && gq && gq.type) regime = /SHOWER|THUNDER/.test(gq.type) ? 'pancada' : /RAIN/.test(gq.type) ? 'continua' : null;
    }

    const googleFrom = gq?.start ?? passStart(t), googleTo = gq?.end ?? (googleFrom + HOUR);
    const googlePeriod = usePop || (popApp == null && gq != null);
    const from = googlePeriod ? googleFrom : passStart(t), to = googlePeriod ? googleTo : from + HOUR;
    const singleModel = !ens && n === 1 && !usePop;
    const partial = singleModel || !!(S.wx.progressive || S.goog?.progressive) || pop == null || gust == null || temp == null || vis == null ||
      (!codeKnown && th == null && !thunderG) || (klass > 0 && amt == null);
    const p = {
      i, t, from, to, partial, heavySignal, singleModel, km: s.dist / 1000, w: s.w * k, per, n, med, max, min, wetN: wetHR.length, cat: catOf(med),
      temp, gust, vis, night, sky, cape, th, lowVis, thunderSource, gustSource, tempSource, visSource,
      thunder: thunder > 0 || thunderG, thunderKnown: codeKnown || th != null || thunderG, fog: fogM > 0 || fogG,
      fogBy: {g: fogG, m: fogM, of: fogOf}, fogKnown: fogOf > 0 || vis != null || fogG,
      ...phase, solid, speed, speedSource, windPeak, speedAlert: speed >= md.gust, gustAlert: gust >= md.gust,
      wind: windPeak >= md.gust, heat: md.heat != null && temp != null && temp >= md.heat,
      ens, pop, popApp, src: pop == null ? null : (usePop || popApp == null) ? 'g' : 'app', gqpf, klass, amt, amtSource, conditional,
      googleRain, rainFallback: useG && ((!usePop && popApp != null) || (!googleRain && conditional != null)),
      catIf: catOf(amt), hi, hrMore, regime, shower: regime === 'pancada' && klass >= 2,
      googleFrom, googleTo, thunderCode: thunder || null,
      googleAt: gq && gq.when, modelsAt: S.wx.fetchedAt || S.wx.fog?.fetchedAt || S.wxAt,
      internalConflict: !!(gq?.pop === 0 && (gqpf >= WET || heavySignal?.source === 'Google')),
      disagreement: !!(gq && (
        (gqpf != null && gqpf < 2 && ens?.p6 >= .3) ||
        (gqpf >= 6 && ens?.p6 === 0) ||
        (thunderG && codeKnown && !thunder) || (thunder && th != null && !thunderG) ||
        (validPop(gq.pop) && popApp != null && Math.abs(gq.pop - popApp) >= 0.3 - Number.EPSILON)))
    };
    p.risks = pointRisks(p);
    if(typeof Journey !== 'undefined') Journey.annotate(p,s,gq?.type);
    return p;
  });

  /* Uma lacuna ou uma mudança de classe inicia outro episódio. Não unir máximos distintos. */
  const ahead = pts.slice(first), episodes = [];
  for(const p of ahead){
    if(p.klass < 2) continue;
    const cur = episodes.at(-1);
    if(cur && cur.b + 1 === p.i && cur.k === p.klass && cur.cat === p.catIf && cur.source === p.src){
      cur.b = p.i;
      if(p.pop > pts[cur.peak].pop) cur.peak = p.i;
    } else episodes.push({a:p.i, b:p.i, peak:p.i, cat:p.catIf, k:p.klass, source:p.src, regime:p.regime});
  }
  const known = ahead.filter(p => p.pop != null).length, total = ahead.length;
  const coverage = {known, total, partial: ahead.some(p => p.partial)};
  const peak = ahead.reduce((b,p) => p.amt != null && (!b || p.amt > b.amt) ? p : b, null);
  const nG = ahead.filter(p => p.src === 'g').length;
  const prim = nG === total ? 'g' : nG ? 'mix' : 'app';
  const et = !nG && known === total ? ensTrip(dep, first) : null;
  let gt = null;
  if(nG){
    let km30 = 0, iMax = ahead.find(p => p.pop != null).i;
    ahead.forEach(p => {
      if(p.pop > pts[iMax].pop) iMax = p.i;
      if(p.pop < 0.3) return;
      const i = p.i, left = i === first ? S.liveDistance ?? S.samples[i].dist : (S.samples[i-1].dist + S.samples[i].dist) / 2;
      const right = (S.samples[i].dist + S.samples[Math.min(i+1,pts.length-1)].dist) / 2;
      km30 += Math.max(0, right - left);
    });
    gt = {pMax: pts[iMax].pop, iMax, km30};
  }
  return {dep, arr: dep + S.route.dur * 1000 * k, k, pts, episodes, et, prim, gt, peak, first, coverage,
    solid: ahead.some(p => p.solid),
    hasData: ahead.some(p => p.pop != null || p.amt != null || p.vis != null || p.temp != null || p.windPeak != null || p.risks.length)};
}

/* janela de risco num ponto fixo: as horas em volta da passagem em que a chance fica em 30% ou mais */
function riskWindow(i, t){
  const p = S.trip?.pts?.[i];
  const useFallback = p?.t === t && p.src === 'g';
  const anchor = primGoogle() || useFallback ? Goog.at(i, t) : null;
  const useGoogle = validPop(anchor?.pop);
  const at = dh => {
    if(useGoogle){
      const g = Goog.at(i, t + dh * HOUR);
      return validPop(g?.pop) ? g.pop : null;
    }
    const e = ensAt(i, t + dh * HOUR); return e ? e.pop : null;
  };
  const p0 = at(0);
  if(p0 == null || p0 < 0.3) return null;
  let a = 0, b = 0;
  while(a > -5){ const p = at(a - 1); if(p == null || p < 0.3) break; a--; }
  while(b < 5){ const p = at(b + 1); if(p == null || p < 0.3) break; b++; }
  const H = (useGoogle && anchor.start != null ? anchor.start : passStart(t)) + HOUR;
  return {from: H + (a - 1) * HOUR, to: H + b * HOUR, hours: b - a + 1};
}

/* resumo para cada horário de saída do dia (passo de 30 min) */
function exploreDay(day0){
  const k = 1 + S.slack, now = Date.now(), out = [], first = S.liveFrom || 0;
  const useG = S.trip && (S.trip.prim === 'g' || S.trip.prim === 'mix');
  const end = nextDay(day0);
  for(let dep = day0; dep < end; dep += 30 * MIN){
    const past = dep < now - 10 * MIN;
    if(useG){
      let pMax = 0;
      for(let i = first; i < S.samples.length; i++){
        const g = Goog.at(i, dep + S.samples[i].t * 1000 * k);
        if(!g || !validPop(g.pop)){ pMax = null; break; }
        pMax = Math.max(pMax, g.pop);
      }
      out.push({dep, past, pMax, g:true});
    } else {
      const et = ensTrip(dep, first);
      out.push({dep, past, pAny: et ? et.pAny : null});
    }
  }
  return out;
}
