
/* ================= nomes e frases ================= */
function sampleName(i){
  const last = S.samples.length - 1;
  if(i === 0 && S.from) return S.from.label;
  if(i === last && S.to) return S.to.label;
  const p = S.places[i];
  if(!p) return '';
  return S.urban ? (p.district || p.street || p.city || p.county || '') : (p.city || p.district || p.county || p.street || '');
}
function nearName(i){
  const last = S.samples.length - 1;
  for(const d of [0, 1, -1, 2, -2, 3, -3]){
    const j = i + d;
    if(j <= 0 || j >= last) continue;
    // Não deslocar o alerta para uma cidade dezenas de quilômetros à frente.
    if(d && Math.abs(S.samples[j].dist-S.samples[i].dist)>5000) continue;
    const n=sampleName(j); if(n) return n;
  }
  return '';
}
const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
const joinNames = a => a.length <= 1 ? (a[0] || '') : a.slice(0, -1).join(', ') + ' e ' + a[a.length - 1];
/* abaixo de 0,5 mm/h é garoa: mal molha a pista */
const rainPhrase = (c, amt) => (c <= 1 && amt != null && amt < 0.5) ? 'garoa' : CATS[Math.max(1, c)].phrase;

function perto(pts, i){
  if(i === 0) return 'na saída';
  if(i === pts.length - 1) return 'na chegada';
  const n = nearName(i);
  return n ? `perto de ${n}` : `perto do km ${kmRound(pts[i].km)}`;
}
function entre(pts, i, j){
  const a = nearName(i), b = nearName(j);
  if(a && b && a !== b) return `entre ${a} e ${b}`;
  if(a && b) return `perto de ${a}`;
  return `entre o km ${kmRound(pts[i].km)} e o km ${kmRound(pts[j].km)}`;
}
function spanText(pts, e){
  const last = pts.length - 1, A = pts[e.a], B = pts[e.b];
  if(e.a === 0 && e.b === last) return 'do começo ao fim';
  if(e.a === e.b || B.t - A.t < 12 * MIN) return `${perto(pts, e.peak)}, ${porVolta(pts[e.peak].t)}`;
  if(e.a === 0) return `nos primeiros ${kmRound(B.km)} km, ${ateAs(B.t)}`;
  if(e.b === last) return `nos últimos ${kmRound(pts[last].km - A.km)} km, ${aPartir(A.t)}`;
  return `${entre(pts, e.a, e.b)}, ${dasAs(A.t, B.t)}`;
}

// Horários dos volumes correspondem à janela da própria fonte.
// Não arredondar, por exemplo, 1,99 mm de chuva fraca para 2,0 mm (moderada).
function amountText(v,short=false){
  const limit = v>0 && v<.05 ? .1 : [.2,2,6,15].find(t=>v<t && v>=t-.05);
  if(limit) return (short?'< ':'menos de ')+nf(limit,limit<1?1:0);
  return nf(v,1);
}
const rainConflict = p => !p.wn && (p.internalConflict ||
  (p.pop === 0 && p.risks?.some(r => r.kind === 'rain')));
function rainIntensity(p,v=p.amt){
  if(v==null) return 'Sem dados';
  if(p.solid) return 'Equivalente em água';
  if(v===0 && rainConflict(p)) return 'Sinais divergentes';
  if(v===0 && p.wn) return 'Média zero';
  if(v===0 && (p.pop===null || p.pop>0)) return 'Volume zero';
  if(typeof RainGuide!=='undefined') return RainGuide.label(v);
  return v>0 && v<WET ? 'Traços de chuva' : cap(CATS[catOf(v)].phrase);
}
function volumePeriod(p){
  const from=p.amtSource==='Google'?p.googleFrom:passStart(p.t);
  return intervalText(from,p.amtSource==='Google'?p.googleTo:from+HOUR);
}
const noWetCase = p => !p.wn && p.src==='app' && p.pop===0 && p.amt==null && (p.ens ? p.ens.popRaw===0 : p.n>0);
const passClock = ms => hhmm(ms).replace(':','h');
const passageText = ms => 'por volta '+(new Date(ms).getHours()<=1?'da ':'das ')+passClock(ms);
const intervalText = (a,b) => {
  const changed = new Date(a).getTimezoneOffset() !== new Date(b).getTimezoneOffset();
  const part = t => passClock(t)+(changed || localInstants(isoLocal(t),hhmm(t)).length>1 ? ' ('+utcLabel(t)+')' : '');
  return (new Date(a).getHours()<=1?'da ':'das ')+part(a)+(new Date(b).getHours()<=1?' à ':' às ')+part(b);
};
const precipName = p => p?.solid ? 'precipitação' : 'chuva';
// A chance de uma chuva forte é uma estimativa do conjunto, não um teto físico.
function heavyReading(p){
  if(p.past || p.solid || p.googleRain) return '';
  if(p.wn){
    const range = p.data?.ranges?.[2];
    return range ? range.join('–') + '% de chance de pelo menos 6 mm em uma hora.' : '';
  }
  const e = p.ens;
  if(!e || !validPop(e.p6)){
    if(p.singleModel) return 'Só uma previsão disponível. Não há como estimar a incerteza.';
    return '';
  }
  const hour = p.src === 'g' ? ' dos modelos abertos' : '';
  if(e.p6 === 0) return 'Nenhum cenário' + hour + ' atingiu 6 mm em uma hora. Isso não descarta uma pancada forte.';
  const direct = e.heavyD + e.heavyE;
  return (p.src === 'g' ? 'Modelos abertos · ' : '') + pct(e.p6) + ' de chance de pelo menos 6 mm em uma hora.' +
    (direct === 0 ? ' O sinal vem de horários ou pontos próximos ou de uma rodada anterior.' :
    e.heavyD > 0 && e.heavyE === 0 ? ' Só modelos detalhados indicam esse volume no ponto e horário.' : '');
}

const loneOpen = p => !p.ens && p.n === 1;
function openChanceText(p){
  if(loneOpen(p)) return (p.popApp ? 'Um modelo indica ' : 'Um modelo sem ') + precipName(p);
  return pct(p.popApp) + ' de chance de ' + precipName(p);
}
function rainComparison(p,gg,expanded){
  if(p.past || p.wn || S.demo || !Number.isFinite(p.t)) return '';
  const from = passStart(p.t), to = from+HOUR;
  const wn = typeof WNChart !== 'undefined' ? WNChart.forPassage?.(p) : null;
  const open = validPop(p.popApp) && Number.isFinite(p.modelsAt) &&
    p.modelsAt <= Date.now() && Date.now()-p.modelsAt < 6*HOUR;
  const lines=[];
  if(open) lines.push(['Open-Meteo',openChanceText(p), p.med,
      loneOpen(p) ? 'um modelo' : 'mediana dos modelos principais']);
  const same = gg && gg.start === from && gg.end === to && gg.index === p.i;
  if(same && (validPop(gg.pop) || Number.isFinite(gg.qpf)))
    lines.push(['Google Weather', validPop(gg.pop) ? pct(gg.pop)+' de chance' : 'Chance indisponível', gg.qpf,'volume previsto']);
  if(wn && wn.start === from && (wn.ranges?.[0] || Number.isFinite(wn.mm?.[2])))
    lines.push(['WeatherNext 3',wn.ranges?.[0] ? wn.ranges[0].join('–')+'% de chance' : 'Chance indisponível', wn.mm?.[2],'mediana']);
  if(lines.length<2) return '';
  const item=([label,chance,mm,type]) => '<div><dt>'+esc(label)+'</dt><dd>'+esc(chance)+
    (Number.isFinite(mm) ? ' · '+esc(amountText(mm))+' mm ('+type+')':' · volume indisponível')+'</dd></div>';
  return '<details class="why compare-hour" '+(expanded?'open':'')+'><summary>Comparar previsões para esta hora</summary>'+
    '<p>'+esc(intervalText(from,to))+'. Os volumes incluem cenários sem chuva. Cada fonte usa sua própria área de previsão e definição de chuva.</p>'+
    '<dl class="ro-facts">'+lines.map(item).join('')+'</dl>'+
    (gg && !same ? '<p>O Google usou outro ponto ou intervalo. Ficou fora desta comparação.</p>':'')+
    (same ? '<p>Source: Includes weather data from Google.</p>':'')+'</details>';
}

function rainSummary(p){
  if(p.past) return 'Trecho percorrido';
  if(rainConflict(p)) return 'Sinais divergentes. ' + (p.risks?.find(r=>r.kind==='rain')?.label || 'Há indicação de chuva.');
  const chance = p.singleModel ? (p.pop ? 'Um modelo indica ' : 'Um modelo sem ') + precipName(p) :
    p.pop == null ? 'Sem previsão de chance' : pct(p.pop) + ' de chance de ' + precipName(p);
  if(p.amt==null) return chance;
  const condition = p.amtSource==='Google'?'':p.solid?' se houver precipitação':' se chover';
  return chance+' · '+amountText(p.amt)+' mm em uma hora'+condition+' ('+rainIntensity(p).toLowerCase()+')';
}

function buildVerdict(trip){
  const pts = trip.pts, firstIdx = trip.first || 0, ahead = pts.slice(firstIdx), et = trip.et;
  const notes = [], chips = [], alerts = [], {known, total, partial} = trip.coverage;
  const precip = precipName(trip);
  S.pAnyNow = null;
  S.pAnyLabel = '';
  const prefix = firstIdx ? 'No restante do caminho, ' : '';
  const max = ahead.reduce((b,p) => p.pop != null && (!b || p.pop > b.pop) ? p : b, null);
  let head, sub = '';
  if(!max){
    head = 'Não há estimativa da chance de ' + precip + '.';
    sub = 'Faltam dados para este horário.';
  } else {
    const local = 'a maior chance de ' + precip + ' em um trecho é de ' + pct(max.pop) + ', ' + perto(pts, max.i) + ', ' + passageText(max.t) + '.';
    if(known < total){
      head = 'Previsão parcial de ' + precip + '.';
      sub = 'Nos trechos disponíveis, ' + local;
    } else if(et && max.pop < 0.3 && et.pAny >= 0.3){
      head = pct(et.pAny) + ' de chance de ' + precip + ' em algum trecho' + (firstIdx ? ' adiante.' : '.');
      sub = 'Em cada ponto o risco é menor. ' + cap(local);
    } else {
      head = cap(prefix + (max.pop < 0.1 ? 'a chance de ' + precip + ' é baixa em cada trecho.' :
        'há ' + pct(max.pop) + ' de chance de ' + precip + ' ' + perto(pts,max.i) + ', ' + passageText(max.t) + '.'));
      sub = max.pop < 0.1 ? cap(local) : '';
    }
    if(max.singleModel && known === total && !et){
      head = max.pop ? 'Um modelo indica ' + precip + ' ' + perto(pts,max.i) + '.' :
        'Previsão de ' + precip + ' limitada.';
      sub = 'Há trechos com apenas um modelo. A chance é incerta.';
    }
    if(max.amt!=null && (max.amtSource==='Google' || max.klass>=1)){
      const lead=max.amtSource==='Google'?'Nesse ponto, a previsão é de ':'Se houver '+precip+' nesse ponto, a estimativa é de ';
      sub+=' '+lead+amountText(max.amt)+' mm '+volumePeriod(max)+' ('+rainIntensity(max).toLowerCase()+').';
    }
    if(max.klass > 0 && max.amt == null) sub += ' Volume indisponível.';
  }
  if(partial || firstIdx || trip.prim === 'mix'){
    chips.push({v:known + '/' + total, l:'trechos com chance de ' + precip + ' disponível'});
    if(partial){
      if(ahead.some(p => p.singleModel))
        notes.push({ic:'info', warning:true, html:'Só há um modelo em parte da viagem. Os valores de 0% ou 100% nesses trechos indicam a resposta desse modelo, sem garantia de tempo seco ou de chuva.'});
      const missing = [
        [p => p.pop == null,'chance de ' + precip], [p => p.klass > 0 && p.amt == null,'volume de ' + precip],
        [p => p.gust == null,'rajadas'], [p => p.temp == null,'temperatura'],
        [p => p.vis == null,'visibilidade'], [p => !p.thunderKnown,'trovoadas']
      ].filter(([test]) => ahead.some(test)).map(([,label]) => label);
      const loading = !!(S.wx.progressive || S.goog?.progressive);
      const warning = [loading && 'Previsão inicial. Completando a consulta.',
        missing.length && 'Há trechos sem dados de ' + joinNames(missing) + '.'].filter(Boolean).join(' ');
      if(warning) notes.push({ic:'info', sign:true, warning:true, html:warning});
    }
    if(trip.prim === 'mix') notes.push({ic:'info', technical:true, html:'A fonte da chance de ' + precip + ' varia conforme o trecho. Consulte a fonte em cada ponto.'});
  }
  if(trip.gt){
    const gt = trip.gt;
    chips.push({v:pct(gt.pMax), l:'maior chance em um trecho com dados'});
    chips.push({v:kmText(gt.km30), l:'com 30% de chance ou mais'});
    S.pAnyNow = gt.pMax; S.pAnyLabel = 'maior chance em um trecho';
  } else if(et){
    chips.push({v:pct(et.pAny), l:'de chance de ' + precip + (firstIdx ? ' adiante' : ' na viagem') + ' nos cenários completos'});
    // Mesmo que o Google omita todas as chances, seus volumes podem estar disponíveis.
    const openIntensity = !ahead.some(p => p.googleRain);
    if(openIntensity) chips.push({v:pct(et.pMod), l:'de chance de '+precip+' moderada ou mais forte (a partir de 2 mm em uma hora) nos cenários completos'});
    S.pAnyNow = et.pAny; S.pAnyLabel = precip + ' nos cenários completos';
    if(max && et.pAny < max.pop && pct(et.pAny) !== pct(max.pop)){
      sub += ' A chance local pode incluir cenários parciais e horários ou trechos próximos. O cálculo da viagem usa apenas cenários completos nas horas de passagem.';
    }
    if(openIntensity && et.pHeavy >= 0.05) notes.push({ic:'rain-heavy', sign:true, html:'Há ' + pct(et.pHeavy) + ' de chance de '+precip+' forte ou muito forte (6 mm ou mais em uma hora) em algum trecho.'});
  }

  const weakTail = ahead.find(p => !p.googleRain && !p.solid && p.src === 'app' && p.pop >= .3 && p.ens?.p6 === 0 &&
    (p.regime === 'pancada' || p.thunder || p.pop >= .5));
  const strong = ahead.find(p => p.risks?.some(r => r.kind === 'rain' && r.level >= 3));
  if(strong && (!max || max.pop < .3)){
    head = 'Há sinal de ' + precipName(strong) + ' forte ' + perto(pts,strong.i) + '.';
    sub = passageText(strong.t) + (strong.pop == null ? ', falta a estimativa de chance.' :
      ', a intensidade indicada contrasta com a baixa chance prevista. O risco é incerto.');
    sub = cap(sub);
  }
  if(weakTail && !strong)
    sub += ' A chuva pode ser mais forte do que os cenários indicam.';
  if(trip.solid) sub += ' A chance inclui todas as formas de precipitação. Os volumes em mm representam água equivalente.';
  /* rota e trânsito do Google */
  if(!S.demo && S.route.gErr) notes.unshift({ic: 'info', sign: true, html: `O Google não calculou a rota (${esc(S.route.gErr)}). O caminho mostrado é o do OpenStreetMap, sem trânsito.`});
  if(S.route.gErr2) notes.push({ic: 'info', html: `Não deu para refazer o trânsito para este horário (${esc(S.route.gErr2)}). O tempo de viagem é o da saída das ${hhmm(S.route.dep)}.`});
  if(S.route.trafficUnavailable) notes.push({ic:'road',html:'O trânsito ainda não foi confirmado para este horário. A chegada usa a duração da última rota disponível.'});
  if(Traf.has() || (S.route.google && S.route.drive && S.route.sku === 2)){
    const nS = S.samples.length, spanOf = i => (S.samples[Math.min(nS - 1, i + 1)].dist - S.samples[Math.max(0, i - 1)].dist) / 2;
    let slow = 0, jam = 0, worst = -1, missing = 0;
    S.samples.forEach((sm, i) => { if(i < firstIdx) return; const c = Traf.at(i); if(c == null) missing++; else if(c === 1) slow += spanOf(i); else if(c === 2) jam += spanOf(i); if(c && (worst < 0 || c > Traf.at(worst))) worst = i; });
    if(missing) notes.push({ic: 'road', html: 'Trânsito sem informação em ' + missing + (missing === 1 ? ' trecho.' : ' trechos.')});
    if(worst < 0 && !missing) notes.push({ic: 'road', html: 'Trânsito livre em todo o caminho' + (firstIdx ? ' restante.' : '.')});
    if(worst >= 0){
      const bits = [];
      if(jam > 0) bits.push(`congestionado em cerca de ${kmText(jam)}`);
      if(slow > 0) bits.push(`lento em cerca de ${kmText(slow)}`);
      notes.push({ic: 'road', sign: jam > 0, html: `Trânsito ${bits.join(' e ')}. O pior trecho fica ${esc(perto(pts, worst))}, ${porVolta(pts[worst].t)}.`});
      if(jam > 0) alerts.push({ic: 'road', sign: true, i: worst, text: `Trânsito congestionado, ${clock(pts[worst].t)}`});
    }
  }

  if(ahead.some(p=>p.internalConflict))
    notes.push({ic:'info',sign:true,warning:true,html:'A chance e a intensidade informadas pelo Google divergem. Confira o volume e os avisos.'});
  if(ahead.some(p => p.rainFallback)) notes.push({ic:'info', warning:true, html:'O Open-Meteo completou a previsão onde o Google deixou de informar a chance ou o volume de chuva. Confira a fonte em cada trecho.'});
  const dis = ahead.find(p => p.disagreement && !p.googleRain);
  if(dis) notes.push({ic:'info', sign:true, warning:true, html:'As previsões divergem ' + esc(perto(pts,dis.i)) + ', ' + porVolta(dis.t) + '. Confira as fontes no trecho.'});
  if(S.goog?.partial && S.goog.routeId === S.routeId) notes.push({ic:'info', warning:true, html:'Faltaram horários na resposta do Google. Confira a fonte de cada trecho.'});
  if(S.goog && S.goog.routeId === S.routeId && S.goog.error) notes.push({ic:'info', html:'A consulta ao Google falhou. Consulte a cobertura e a fonte em cada trecho.'});
  if(S.goog && S.goog.routeId === S.routeId && S.goog.skip === 'longe') notes.push({ic:'info', html:'A previsão do Google só entra para viagens nos próximos ' + Goog.DAYS + ' dias.'});

  /* os modelos detalhados enxergam melhor os picos: o app avisa quando eles destoam das simulações */
  const hot = ahead.filter(p => p.hrMore && !p.solid && !p.risks.some(r=>r.kind==='rain' && r.level>=3)).sort((a, b) => (b.hrMore - a.hrMore) || ((b.max || 0) - (a.max || 0)))[0];
  if(hot){
    const cm = Math.max(1, catOf(hot.max));
    notes.push({ic: 'rain-heavy', sign: true, technical:true, html: hot.hrMore === 2
      ? `Os modelos principais, de malha mais fina, indicam pico mais forte ${esc(perto(pts, hot.i))}: até ${nf(hot.max, 1)} mm/h (${CATS[cm].label}).`
      : `${hot.wetN} dos ${hot.n} modelos detalhados indicam ${rainPhrase(cm, hot.max)} ${esc(perto(pts, hot.i))}, ${porVolta(hot.t)}, embora o conjunto dê pouca chance.`});
    const text = hot.hrMore === 2 ? 'Pode chover mais forte, até ' + nf(hot.max, 1) + ' mm em uma hora' :
      'Algumas previsões indicam ' + rainPhrase(cm, hot.max) + ', apesar da baixa probabilidade';
    if(!hot.risks.some(r => r.kind === 'rain'))
      alerts.push({ic: 'rain-heavy', sign: true, i: hot.i, text: text + ', ' + hhmm(hot.t)});
  }

  const icons = {glare:'sun', thunder:'storm', fog:'fog', visibility:'fog', heat:'sun', wind:'wind', rain:'rain-heavy'};
  const seen = new Set();
  for(const r of ahead.flatMap(p => p.risks).sort((a,b) => b.level - a.level || a.t - b.t)){
    if(seen.has(r.kind)) continue;
    seen.add(r.kind);
    const ic = icons[r.kind] || (r.kind === 'sustained' ? 'wind' : r.kind === 'snow' ? 'cloud' : 'info');
    alerts.push({ic, sign:true, i:r.i, text:r.label + ', ' + hhmm(r.t), level:r.level});
    notes.push({ic, sign:true, technical:true, html:esc(r.label + ' ' + perto(pts,r.i) + ', ' + porVolta(r.t) + ' (' + r.source + ').')});
  }
  if(trip.sun) Journey.brief(trip,notes,alerts);

  /* relevo e tipo de pista, quando já chegaram */
  const RLF = S.extra.relief, roadStart = trip.first || 0;
  if(!RLF && S.extra.reliefErr) notes.push({ic:'relief', html:'Não foi possível verificar o relevo deste caminho.'});
  if(RLF && RLF.serras.length){
    const sampleAt = t => { let b = roadStart; S.samples.forEach((sm, i) => { if(i >= roadStart && Math.abs(sm.t - t) < Math.abs(S.samples[b].t - t)) b = i; }); return b; };
    const r10 = v => nf(Math.round(v / 10) * 10);
    RLF.serras.filter(q => q.t1 >= S.samples[roadStart].t).sort((a, b) => b.gross - a.gross).slice(0, 3).sort((a, b) => a.t0 - b.t0).forEach(q => {
      const i = sampleAt((q.t0 + q.t1) / 2), t0 = trip.dep + q.t0 * 1000 * trip.k;
      const near = pts.filter((p, j) => {
        const [a, b] = routeInterval(S.samples, j, 't');
        return j >= roadStart && a < q.t1 && b > q.t0;
      });
      const rainy = near.some(p => p.klass >= 2), foggy = near.some(p => p.fog), reduced = near.some(p => p.lowVis);
      const factors = [rainy && precip + ' possível', foggy && 'neblina possível', reduced && !foggy && 'visibilidade reduzida'].filter(Boolean);
      const extra = factors.length ? ', com ' + factors.join(' e ') : '';
      notes.push({ic: 'relief', sign: rainy || foggy || reduced, html: `Serra ${esc(perto(pts, i))}: ${q.up != null ? `${q.up ? 'subida' : 'descida'} de ${r10(Math.abs(q.dh))} m em ${kmText(q.len)}` : q.gain != null ? `sobe ${r10(q.gain)} m e desce ${r10(q.loss)} m em ${kmText(q.len)}` : `sobe e desce por ${kmText(q.len)}`}, ${porVolta(t0)}${extra}.`});
      alerts.push({ic: 'relief', sign: rainy || foggy || reduced, i, text: `Serra, ${clock(t0)}`});
    });
  }
  if(S.extra.road){
    const sum = f => S.samples.reduce((total, sm, i) => {
      if(i < roadStart || !f(sm, i)) return total;
      const [a, b] = routeInterval(S.samples, i, 'dist');
      return total + Math.max(0, b - a);
    }, 0);
    const single = sum(sm => sm.pista === 'simples'), unknown = sum(sm => !sm.pista), dirt = sum(sm => sm.unpaved);
    const length = m => m < 100 ? Math.round(m) + ' m' : kmText(m);
    const types = [];
    if(single) types.push('pista simples, de mão dupla, em cerca de ' + length(single));
    const divided = sum(sm => sm.pista === 'dupla'), one = sum(sm => sm.pista === 'unica');
    if(divided) types.push('pista dupla em cerca de ' + length(divided));
    if(one) types.push('sentido único em ' + length(one) + ' (separação física não confirmada)');
    if(unknown) types.push('tipo de pista não confirmado em ' + length(unknown));
    if(types.length) notes.push({ic: 'road', technical:!unknown, html: cap(types.join(', ')) + '.'});
    if(dirt > 0) notes.push({ic: 'road', sign: true, html: `Pontos sem pavimento em trechos que somam cerca de ${length(dirt)}, segundo o OpenStreetMap.`});
    /* A hora e o botão precisam apontar para a coincidência de cada risco com a pista simples. */
    const bits = [];
    for(const [label, test, quick] of [
      [precip, p => p.klass >= 2, true],
      ['neblina', p => p.fog, true],
      ['visibilidade reduzida', p => p.lowVis && !p.fog, true],
      ['serra', (_, sm) => sm.rcls === 2, false],
      ['noite', p => p.night, false]
    ]){
      const match = (sm, i) => i >= roadStart && sm.pista === 'simples' && test(pts[i], sm);
      const first = S.samples.findIndex(match);
      if(first < 0) continue;
      const km = sum(match);
      if(!km) continue;
      bits.push(`${label} em ${length(km)} (${esc(perto(pts, first))}, ${porVolta(pts[first].t)})`);
      if(quick) alerts.push({ic: 'road', sign: true, i: first, text: `Pista simples com ${label}, ${hhmm(pts[first].t)}`});
    }
    if(bits.length) notes.unshift({ic: 'road', sign: true, html: 'Atenção redobrada em pista simples. ' + bits.join(' · ') + '.'});
  } else if(S.extra.roadErr && S.routeMode === 'car') notes.push({ic: 'road', html: `Não foi possível ler o tipo de pista agora (${esc(S.extra.roadErr)}).`});

  /* vale sair em outro horário? Só comparar chances com a mesma definição. */
  if(!firstIdx && S.slots && et && et.pAny >= 0.3){
    const best = S.slots.filter(s => !s.past && s.pAny != null && Math.abs(s.dep - trip.dep) <= 3*HOUR)
      .sort((a,b) => a.pAny - b.pAny || Math.abs(a.dep-trip.dep) - Math.abs(b.dep-trip.dep))[0];
    if(best && et.pAny - best.pAny >= 0.25) notes.push({ic:'clock',html:`<button type="button" class="act" data-dep="${best.dep}">Saindo ${asHora(best.dep)}</button>, a chance de encontrar ${precip} passa de ${pct(et.pAny)} para ${pct(best.pAny)}.`});
  }
  alerts.sort((a,b) => (b.level || 0) - (a.level || 0) || a.i-b.i);
  const lead = trip.dep - Date.now();
  if(!firstIdx && trip.dep < Date.now() - 20 * MIN) notes.push({ic: 'info', html: 'Esse horário de saída já passou.'});
  if(lead > 3 * DAY) notes.push({ic: 'info', html: `Faltam ${Math.round(lead / DAY)} dias. A essa distância, a hora e o lugar da ${precip} ainda mudam bastante; confira de novo perto da saída.`});
  const noSim = !S.demo && !S.gOnly && known && !trip.gt && !S.wx.ens?.list.length;
  if(noSim || S.wx.beyond?.length || S.wx.failed?.length){
    notes.push({ic:'info', warning:true, html:'Algumas fontes estão indisponíveis para este horário. A previsão tem mais incerteza.'});
    if(noSim) notes.push({ic:'info', technical:true, html:'Sem simulações disponíveis. A chance de ' + precip + ' vem dos modelos detalhados.'});
    if(S.wx.beyond?.length) notes.push({ic:'info', technical:true, html:'Fora do alcance da previsão de ' + esc(joinNames(S.wx.beyond.map(m => m.short))) + '.'});
    if(S.wx.failed?.length) notes.push({ic:'info', technical:true, html:'Sem resposta de ' + esc(joinNames(S.wx.failed.map(m => m.short))) + '.'});
  }
  if(!S.demo && navigator.onLine === false) notes.push({ic:'info', warning:true, html:'Sem conexão. Esta pode ser a última previsão guardada neste aparelho.'});
  return {head, sub: sub.trim(), notes, chips, alerts};
}

function factsText(trip){
  const r = S.route;
  const dd = Math.round((startOfDay(trip.arr) - startOfDay(trip.dep)) / DAY);
  const arr = `chegada às ${hhmm(trip.arr)}` + (dd === 1 ? ' do dia seguinte' : dd > 1 ? ` de ${dayLabel(trip.arr)}` : '');
  const extra = S.slack ? ` e ${Math.round(S.slack * 100)}% de folga` : '';
  const slack = r.google && r.drive ? `, com o trânsito previsto pelo Google${extra} (${durText(r.stat)} sem trânsito)`
    : r.google ? (S.slack ? `, já com ${Math.round(S.slack * 100)}% de folga` : '')
    : S.slack ? `, já com ${Math.round(S.slack * 100)}% de folga` : ', sem contar trânsito';
  /* de onde vieram os dados desta consulta */
  const G = S.goog && S.goog.routeId === S.routeId ? S.goog : null;
  const stops = S.demo ? '' : viaText(S.vias);
  const route = r.google ? 'Google Maps' : 'OpenStreetMap';
  let src = '';
  if(!S.demo){
    if(S.gOnly && !G?.pop) src = ' Previsão principal sem cobertura. Aguardando os modelos abertos.';
    else if(trip.prim === 'g')
      src = stops + ' Rota pelo ' + route + '. Chance de ' + precipName(trip) + ' pelo Google' +
        (S.wx.fog || S.wx.list.length ? ', com riscos complementares pelos modelos do Open-Meteo.' : '.');
    else if(trip.prim === 'mix') src = stops + ' Rota pelo ' + route + '. Chance de ' + precipName(trip) + ' pelo Google ou Open-Meteo conforme o trecho.';
    else src = stops + ' Rota pelo ' + route + '. Previsão do Open-Meteo' + (G?.pop ? ', com dados complementares do Google.' : !Goog.getKey() ? '. Google desligado. Não há chave guardada neste navegador.' : !Goog.allowed() ? '. O Google requer o mapa Google ativo.' : G?.skip ? '. Google fora desta consulta.' : G?.error ? '. Google sem resposta.' : '. Aguardando o Google.');
  }
  return `${kmText(r.dist)} em ${durText(r.dur * trip.k)}${slack}. Saída ${dayLabel(trip.dep)} às ${hhmm(trip.dep)}, ${arr}. Fuso do aparelho · ${deviceZone()}.${src}`;
}

/* ================= renderização ================= */
/* "Todos" junta as duas fontes: a chance vem dos simulações e a força, dos modelos detalhados.
   Os outros botões mostram a previsão de um único modelo detalhado. */
const isAll = () => S.source === 'consenso';
const modelP = p => p.per?.[S.source]?.p ?? null;
/* A falta de volume é independente da chance. Sem cenários úmidos
   na previsão aberta, só é possível afirmar que não se atingiu o limiar. */
const srcVal = p => p.past ? null : p.amt ?? (noWetCase(p) ? 0 : null);
const srcKlass = p => p.klass;
/* para o gráfico de baixo: só o que os modelos detalhados dizem (em "Todos", a mediana deles) */
const barVal = p => isAll() ? p.med : modelP(p);
const srcModel = () => S.wx.list.find(m => m.id === S.source);
const f1 = v => Math.round(v * 10) / 10;

function runsOf(arr, test){
  const out = []; let a = -1;
  arr.forEach((x, i) => {
    if(test(x)){ if(a < 0) a = i; }
    else if(a >= 0){ out.push([a, i - 1]); a = -1; }
  });
  if(a >= 0) out.push([a, arr.length - 1]);
  return out;
}

function iconFor(p, v, k){
  if(p.solid) return p.thunder ? 'storm' : 'cloud';
  const c = catOf(v);
  if(k >= 2 && c >= 1){ if(p.thunder && c >= 2) return 'storm'; return c >= 3 ? 'rain-heavy' : 'rain'; }
  if(p.thunder) return 'storm';
  if(p.fog || p.lowVis) return 'fog';
  if(k === 1) return 'cloud';
  if(p.sky == null) return 'cloud';
  if(p.sky <= 1) return p.night ? 'moon' : 'sun';
  if(p.sky === 2) return p.night ? 'cloud' : 'partly';
  return 'cloud';
}

/* Os números da consulta podem incluir horas e locais fora da viagem. Diferencie
   o que foi recebido dos cenários completos que de fato entram no risco da rota. */
function verdictSources(trip){
  const w = S.wx, ahead = trip.pts.slice(trip.first || 0);
  const lines = [], credits = [];
  if(S.demo) return {lines:['Esta viagem é um exemplo.'], credits:[]};
  if(typeof Availability !== 'undefined') lines.push(...Availability.details(trip));
  const google = ahead.filter(p => p.src === 'g').length;
  const open = ahead.filter(p => p.src === 'app').length;
  const modelList = list => list.length + ' (' + joinNames(list.map(m => m.short)) + ')';
  if(google){
    lines.push('O Google informa que usa o WeatherNext 3 junto com outras fontes. A combinação exata de cada valor é desconhecida. Na aba Gráfico, o WeatherNext 3 é uma consulta separada para estudo.');
    lines.push(`A chance horária de ${precipName(trip)} vem do Google em ${google} de ${ahead.length} trechos. A maior chance local vale para aquele ponto e horário. Ela não mede a chance de haver ${precipName(trip)} em algum momento da viagem.`);
  }
  if(google || (S.goog?.routeId === S.routeId && S.goog?.pop)) credits.push('Source: Includes weather data from Google.');
  if(w.fog?.list.length) lines.push('Modelos adicionais para vento, visibilidade e condições do tempo recebidos do Open-Meteo — ' + modelList(w.fog.list) + '.');
  if(w.list.length || w.fog?.list.length || w.ens?.list.length) credits.push('<a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> (CC BY 4.0)');
  if(S.route.google) credits.push('Includes data from Google Maps');
  if(!S.route.google || S.extra.road) credits.push('© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">colaboradores do OpenStreetMap</a>');
  if(w.list.length){
    const parts = ['modelos principais ' + modelList(w.list)];
    if(w.extra?.list.length) parts.push('extras ' + modelList(w.extra.list));
    if(w.lag?.n) parts.push('rodadas anteriores ' + w.lag.n);
    if(w.ens?.list.length) parts.push(w.ens.total + ' simulações de ' + joinNames(w.ens.list.map(m => m.short)));
    lines.push('Dados recebidos do Open-Meteo — ' + parts.join(' · ') + '. A cobertura varia por hora e por trecho.');
  }
  if(open){
    lines.push('A previsão aberta combina modelos com pesos fixos para cada antecedência. O teste entre a Weather API e o WeatherNext 3 não altera esses pesos.');
    lines.push(`A chance de ${precipName(trip)} vem das previsões abertas em ${open} de ${ahead.length} trechos. O volume estimado é o valor central entre os cenários com ${precipName(trip)}.`);
    if(trip.et) lines.push(`A estimativa da viagem considera apenas cenários que cobrem todo o percurso, nos pontos e horas de passagem. Entraram ${trip.et.n} simulações e ${trip.et.nDet} previsões detalhadas. O peso de cada previsão detalhada depende da antecedência até a saída. Como a seleção e os pesos podem mudar por trecho no cálculo local, a estimativa da viagem pode ser menor que a maior chance local.`);
    if(ahead.some(p => p.src === 'app' && p.ens)){
      lines.push(`Cada simulação tem peso 1. Um modelo principal tem peso ${detWorth(24)} até 24 horas de antecedência. Esse peso cai até ${detWorth(72)} em 72 horas e ${detWorth(120)} em 120 horas. Os extras recebem ${pct(W_EXTRA)} do peso principal e as rodadas anteriores, ${pct(W_LAG)}. São pesos aproximados, ainda sem validação regional.`);
      lines.push(`Na estimativa de cada trecho, ${pct(NB[0][2])} do peso de cada previsão detalhada vai para o ponto e a hora da passagem. Cada vizinho disponível recebe ${pct(NB[1][2])}, considerando a hora anterior, a seguinte e os dois trechos ao lado.`);
    }
    if(ahead.some(p => p.src === 'app' && !p.ens)) lines.push('Onde faltaram cenários para a combinação, usamos a proporção dos modelos principais que indicam ' + precipName(trip) + '.');
  }
  return {lines, credits};
}

function displayTrip(){
  return (typeof WNChart!=='undefined' && WNChart.trip?.()) || S.trip;
}

function renderVerdict(){
  const trip=displayTrip();
  if(trip?.wn) return WNChart.verdict(trip);
  const v = buildVerdict(S.trip), sources = verdictSources(S.trip);
  $('#v-head').textContent = v.head;
  $('#v-chips').innerHTML = v.chips.map(c => `<div class="chipstat"><b>${c.v}</b><span>${c.l}</span></div>`).join('');
  $('#v-alerts').innerHTML = v.alerts.map(a => `<button type="button" class="alert" data-i="${a.i}">${a.sign ? `<span class="mini-sign">${icon(a.ic)}</span>` : icon(a.ic)}<span>${esc(a.text)}<small>${esc(a.location || cap(perto(S.trip.pts,a.i)))}</small></span></button>`).join('');
  $('#v-sub').textContent = v.sub;
  $('#v-facts').textContent = factsText(S.trip);
  Journey.render(S.trip);
  $('#v-credit').innerHTML = sources.credits.join(' · ');
  const withGoogle = !S.demo && (S.trip.pts.some(p=>p.src==='g') || (S.goog?.routeId===S.routeId && !!S.goog?.pop));
  $$('.google-credit').forEach(el=>{el.hidden=!withGoogle;});
  $('#v-sources').innerHTML = sources.lines.map(line => `<p>${esc(line)}</p>`).join('');
  const notes = filter => v.notes.filter(filter).map(n => `<li>${n.sign ? `<span class="mini-sign">${icon(n.ic)}</span>` : icon(n.ic)}<span>${n.html}</span></li>`).join('');
  $('#v-warnings').innerHTML = notes(n => n.warning);
  $('#v-notes').innerHTML = notes(n => !n.warning && !n.technical);
  $('#v-details').innerHTML = notes(n => n.technical);
  updateSaveBtn();
  Visibility.sync();
  if(typeof Lightning !== "undefined") Lightning.sync();
}

function renderSources(){
  const el = $('#srcsel'), list = S.wx.list;
  if(S.source !== 'consenso' && !list.some(m => m.id === S.source)) S.source = 'consenso';
  if(list.length < 2){ el.hidden = true; S.source = 'consenso'; return; }
  const items = [{id: 'consenso', short: 'Todos'}, ...list];
  el.innerHTML = items.map(x => `<button type="button" role="radio" aria-checked="${x.id === S.source}" data-src="${x.id}">${x.short}</button>`).join('');
  el.hidden = false;
}

// A cor da rota e as duas legendas compartilham os mesmos intervalos.
// O WeatherNext só fornece uma faixa de chance. Como no Tempo no Ponto,
// o mapa usa o limite superior e a leitura do trecho mostra a faixa completa.
const rainKeys = {
  chuva: ['0%', '1–29%', '30–59%', '60–79%', '80–100%'],
  volume: ['0 ou traços', ...CATS.slice(1).map(c => c.label)]
};
function rainMapClass(p,layer){
  if(!p || p.past) return -1;
  if(layer === 'volume') return catOf(srcVal(p));
  const value = p.wn ? p.data?.ranges?.[0]?.[1] :
    validPop(p.pop) ? Math.max(p.pop > 0 ? 1 : 0, Math.round(p.pop * 100)) : null;
  if(!Number.isFinite(value) || value < 0 || value > 100) return -1;
  return value === 0 ? 0 : value < 30 ? 1 : value < 60 ? 2 : value < 80 ? 3 : 4;
}
// Conserva os níveis dos avisos do próprio trecho. Nem a quantidade de
// fenômenos nem a ausência de uma variável reduzem um risco conhecido.
function riskMapClass(p){
  if(!p || p.past || p.wn) return -1;
  const level = (p.risks || []).reduce((max,r) => Math.max(max, r.level), 0);
  return level || (p.partial ? -1 : 0);
}
function renderLegend(){
  const trip = displayTrip(), layer = S.layer;
  if(trip && layer === 'riscos'){
    $('#legend').innerHTML = '<p class="lg-note">A cor indica o aviso meteorológico mais grave em cada trecho. Toque na rota para conferir os riscos simultâneos. O cinza indica dados incompletos sem aviso identificado.</p>';
    return;
  }
  const labels = rainKeys[layer];
  if(!trip || !labels){ $('#legend').innerHTML=''; return; }
  let note;
  if(layer === 'chuva') note = trip.wn
    ? 'A cor mostra o limite superior da chance de '+precipName(trip)+'. Toque no trecho para ver a faixa completa.'
    : 'A cor mostra a chance de '+precipName(trip)+' no horário de passagem. Para conhecer a quantidade, escolha Volume no mapa.';
  else if(trip.wn) note = 'O volume médio em uma hora inclui os cenários sem precipitação.';
  else {
    const google = trip.pts.some(p => !p.past && p.amtSource === 'Google');
    const open = trip.pts.some(p => !p.past && (p.amtSource === 'Open-Meteo' || noWetCase(p)));
    note = ['Volume em uma hora.', google && 'O Google informa o total previsto.',
      open && 'Os modelos abertos mostram quanto pode cair se houver '+precipName(trip)+'.'].filter(Boolean).join(' ');
  }
  $('#legend').innerHTML =
    '<div class="lg-scale">'+labels.map((label,i)=>'<span><i style="background:var('+CATS[i].v+')"></i>'+label+'</span>').join('')+'</div>'+
    '<p class="lg-note">'+note+'</p>';
}

/* histórico medido no teste dos últimos dias: com chance nessa faixa, em quantos casos choveu.
   Não muda a previsão; só informa. Some quando o ajuste experimental está ligado, porque aí a chance já vem descontada. */
function histInfo(p){
  const c = Calib.current();
  if(!c || !c.rel || Calib.active() || !p.ens || p.ens.popRaw == null || p.ens.popRaw < 0.3) return null;
  const k = p.ens.popRaw < 0.6 ? 1 : 2, b = c.rel[k];
  return (!b || b[0] < 30) ? null : {days: c.days || 10, band: k === 1 ? 'de 30% a 60%' : 'de 60% ou mais', share: pct(b[1] / b[0])};
}
function histText(p){
  const h = histInfo(p);
  return h ? `Nos últimos ${h.days} dias, com chance ${h.band}, choveu em ${h.share} dos casos.` : '';
}

/* visibilidade em metros, dita de forma simples; 0 quer dizer "abaixo do que a fonte consegue informar" */
const visText = v => v < 100 ? 'menos de 100 m' : v < 1000 ? `${nf(Math.round(v))} m` : `${nf(v / 1000, (v < 3000 && Math.round(v / 100) % 10) ? 1 : 0)} km`;

// A referência do volume pode ser diferente da fonte e da hora da probabilidade.
function rainReading(p,trip){
  if(p.past) return '<div class="ro-cond">Trecho percorrido</div>';
  const google=p.amtSource==='Google', dry=noWetCase(p), missing=p.amt==null && !dry;
  const hasChance=p.wn ? !!p.data?.ranges?.[0] : p.pop!=null;
  const chance=!hasChance?'Sem dados':p.singleModel?(p.pop?'Indicada':'Não indicada'):p.wn?WNChart.chance(p.data):pct(p.pop);
  const source=!hasChance?'Sem estimativa':p.singleModel?'Só um modelo':p.wn?'Faixa estimada':p.src==='g'?'Google':'Open-Meteo';
  const label=p.wn?'Volume médio':google?'Total do Google':missing || dry?'Volume em 1 h':p.solid?'Se precipitar':'Volume se chover';
  const volume=missing?'Sem dados':dry?'—':amountText(p.amt,true)+' mm';
  const strength=rainConflict(p) && (dry || missing) ? 'Sinais divergentes' : missing?(p.wn && p.data?.mm.some(Number.isFinite)?'Média ausente':'Sem estimativa'):
    dry?'Sem '+precipName(p)+' nos cenários':rainIntensity(p)+(p.src==='g' && !google?' · Open-Meteo':'');
  const when=intervalText(p.from,p.to), period=p.amt==null?when:volumePeriod(p);
  const times=when===period?'Previsão '+when:'Chance '+when+' · volume '+period;
  const day=isoLocal(trip.dep)===isoLocal(trip.arr)?'':dayLabel(p.t)+' · ';
  const metric=(i,name,value,hint)=>`<div><span><i>${i}</i>${name}</span><b>${esc(value)}</b><small>${esc(hint)}</small></div>`;
  return '<div class="ro-cond rain-reading">'+
    metric(1,'Chance de '+precipName(p),chance,source)+metric(2,label,volume,strength)+
    '<p>'+esc(day+times)+'</p></div>';
}

function renderReadout(){
  if(typeof WNChart !== 'undefined') WNChart.sync();
  if(typeof Radar !== 'undefined') Radar.sync();
  const i = S.scrub, trip = displayTrip(), p = trip.pts[i], s = S.samples[i], last = S.samples.length - 1;
  const k = srcKlass(p), km = nf(Math.round(p.km));
  const near = nearName(i);
  const name = sampleName(i) || (near ? `Perto de ${near}` : `Km ${km}`);
  const where = i === 0 ? 'Saída' : i === last ? `Chegada, km ${km}` : `km ${km}${s.road ? ' pela ' + s.road : ''}`;
  const facts = [], gg = !p.wn && !p.past && !S.demo ? Goog.at(i,p.t) : null;
  if(p.wn){
    const d = p.data;
    if(d){
      if(d.mm[1]!=null && d.mm[3]!=null) facts.push(['Cenários',amountText(d.mm[1])+' a '+amountText(d.mm[3])+' mm na faixa central']);
      if(d.mm[2]!=null) facts.push(['Mediana',amountText(d.mm[2])+' mm em uma hora']);
      if(d.humidity!=null) facts.push(['Umidade',nf(d.humidity)+'% às '+Journey.deviceTime(d.at,p.t)]);
      if(d.clouds!=null) facts.push(['Nuvens',nf(d.clouds)+'% do céu às '+Journey.deviceTime(d.at,p.t)]);
      if(d.direction!=null && p.speed>0) facts.push(['Vento','de '+nf(d.direction)+'° às '+Journey.deviceTime(d.at,p.t)]);
      if(p.snow) facts.push(['Neve',nf(d.snow,1)+' cm em uma hora']);
    }
  }else if(!p.past){
    if(p.partial) facts.unshift(['Cobertura','parcial']);
    if(p.gqpf != null && p.amtSource!=='Google') facts.push(['Google', amountText(p.gqpf) + ' mm ' + intervalText(p.googleFrom,p.googleTo)+' ('+rainIntensity(p,p.gqpf).toLowerCase()+')']);
    if(!p.googleRain && (p.conditional != null || p.ens) && p.from!==passStart(p.t)) facts.push(['Hora dos modelos',intervalText(passStart(p.t),passStart(p.t)+HOUR)]);
    if(!p.googleRain && p.conditional != null) facts.push(['Modelos', 'Em metade dos cenários com ' + precipName(p) + ', até ' + amountText(p.conditional) + ' mm em uma hora.' + (p.ens?.wetQ90 != null ? ' Em 9 de cada 10, até ' + amountText(p.ens.wetQ90) + ' mm.' : '')]);
    if(p.src !== 'g' && gg && gg.pop != null) facts.push(['Google',pct(gg.pop) + ' de chance de ' + precipName(p)+' '+intervalText(p.googleFrom,p.googleTo)]);
    if(p.th != null) facts.push(['Trovoada',nf(p.th) + '% pelo Google']);
    if(p.lowVis) facts.unshift(['Atenção','visibilidade de ' + visText(p.vis) + ' (' + p.visSource + ')']);
    if(p.internalConflict) facts.push(['Atenção','a chance e a intensidade do Google divergem']);
    else if(rainConflict(p)) facts.push(['Atenção','há indicação de chuva, apesar da probabilidade zero.']);
    if(p.disagreement && !p.googleRain) facts.push(['Fontes','há divergência entre as previsões']);
  }
  if(k >= 2 && p.regime === 'pancada'){
    const rw = riskWindow(i, p.t);
    facts.push(['Tipo', `chuva isolada${rw && rw.hours >= 2 ? `; neste ponto, o período de risco vai ${dasAs(rw.from, rw.to)}` : ''}`]);
  } else if(k >= 2 && p.regime === 'continua') facts.push(['Tipo', 'chuva generalizada']);
  const hi = p.src === 'app' && !p.solid ? histInfo(p) : null;
  if(hi) facts.push(['Histórico', `com chance nessa faixa, choveu em ${hi.share} dos casos nos últimos ${hi.days} dias`]);
  if(p.src === 'app' && p.ens && p.ens.cal && Math.abs(p.ens.popRaw - p.pop) >= 0.1) facts.push(['Sem ajuste', `a chance seria de ${pct(p.ens.popRaw)}`]);
  if(p.hrMore) facts.push(['Modelos', `os principais chegam a ${nf(p.max, 1)} mm/h`]);
  /* neblina: de qual fonte veio o aviso (o Google, pela visibilidade; os modelos, pelo código do tempo ou pela visibilidade) */
  if(p.fog){
    const by = p.fogBy || {}, from = [];
    if(by.g) from.push('pela visibilidade prevista pelo Google');
    if(by.m) from.push(by.of > 1 ? `em ${by.m} de ${by.of} modelos` : 'pelo Open-Meteo');
    facts.unshift(['Neblina', 'possível' + (from.length ? ', ' + from.join(' e ') : '')]);
  }
  const warn = [];
  if(p.thunder) warn.push('trovoadas possíveis (' + p.thunderSource + ')');
  for(const r of p.risks || []){
    if(phaseLabels[r.kind] || r.kind === 'wind' || r.kind === 'sustained' || r.kind === 'rain') warn.push(r.label + ' (' + r.source + ')');
  }
  if(p.solid) facts.push(['Volume', 'equivalente em água, sem indicar a espessura na pista']);
  if(p.heat) warn.push('calor');
  if(p.night || p.twilight) warn.push(Journey.phase(p.solar).toLowerCase());
  if(p.glare) warn.push('possível ofuscamento pelo Sol');
  if(warn.length) facts.unshift(['Atenção', warn.join(', ')]);
  const air = [];
  if(p.temp != null) air.push(`${Math.round(p.temp)} °C`);
  if(p.speed != null && !p.speedAlert) air.push(`vento de ${Math.round(p.speed)} km/h (${p.speedSource})`);
  if(p.gust != null && !p.gustAlert) air.push(`rajadas de ${Math.round(p.gust)} km/h (${p.gustSource})`);
  /* visibilidade prevista, quando baixa (é dela que sai o aviso de neblina com os dados do Google) */
  if(!p.lowVis && p.vis != null && p.vis < 5000) air.push('visibilidade de ' + visText(p.vis));
  if(air.length) facts.push(['Ar', air.join(', ')]);
  const road = [], tc = Traf.at(i);
  if(tc != null) road.push(tc === 2 ? 'trânsito congestionado' : tc === 1 ? 'trânsito lento' : 'trânsito livre');
  if(s.alt != null) road.push(`${nf(Math.round(s.alt / 10) * 10)} m de altitude${s.serra ? (s.serra.up == null ? ', trecho de serra' : s.serra.up ? ', subida de serra' : ', descida de serra') : s.rcls === 1 ? ', relevo ondulado' : ''}`);
  if(S.extra.road){
    const info = s.roadInfo || {};
    const type = s.pista === 'simples' ? 'pista simples, mão dupla' : s.pista === 'unica'
      ? 'sentido único, separação física não confirmada' : s.pista === 'dupla' ? 'pista dupla' : 'tipo de pista não confirmado';
    road.push(type + (s.lanes ? `, ${s.lanes} ${s.lanes > 1 ? 'faixas' : 'faixa'}` : '') + (s.unpaved ? ', ponto sem pavimento' : ''));
    if(info.tunnel || info.bridge) road.push('trecho com ' + (info.tunnel && info.bridge ? 'túnel e ponte' : info.tunnel ? 'túnel' : 'ponte') + ', a altitude da via pode diferir do terreno');
  }
  if(road.length) facts.push(['Estrada', road.join('; ')]);
  Journey.pointInfo(p,s,facts);
  const heavy = heavyReading(p);
  if(heavy) facts.push(['Chuva forte',heavy]);
  const why=$('#readout .why:not(.compare-hour)')?.open;
  const compareOpen=$('#readout .compare-hour')?.open;
  $('#readout').innerHTML =
    `<div class="ro-time">${Journey.axisTime(p.t)}</div>` +
    `<div class="ro-place">${esc(name)}</div>` +
    `<div class="ro-where">${esc(where)}</div>` +
    rainReading(p,trip) +
    `<dl class="ro-facts">${facts.map(([label,text]) => `<div${['Atenção','Neblina','Cobertura'].includes(label)?' class="ro-warning"':''}><dt>${label}</dt><dd>${esc(text)}</dd></div>`).join('')}</dl>` +
    rainComparison(p,gg,compareOpen) +
    (gg && gg.pop != null && p.popApp != null ? '<details class="why" '+(why?'open':'')+'><summary>Por que as fontes diferem?</summary><p>O Google fornece sua probabilidade e o volume previsto em uma hora. Os modelos do Open-Meteo estimam a chance pelo conjunto de cenários e a mediana dos volumes nos cenários com precipitação.</p></details>' : '');
}

/* ---------- A régua do trajeto mantém os dois gráficos no mesmo eixo de tempo. ---------- */
let RG = null;
/* legenda em linha, dentro do gráfico: [cor, texto, opacidade ou 'linha'] */
function legendRow(items, x, y, maxW){
  let g = '', cx = x;
  for(const it of items){
    const w = 13 + textW(it[1], 11.5, 400) + 12;
    if(cx + w - 12 > x + maxW) break;
    g += it[2] === 'linha'
      ? `<line x1="${f1(cx)}" x2="${f1(cx + 10)}" y1="${y - 4}" y2="${y - 4}" stroke="${it[0]}" stroke-width="2"/>`
      : `<rect x="${f1(cx)}" y="${y - 8.5}" width="9" height="9" rx="2" fill="${it[0]}"${it[2] ? ` opacity="${it[2]}"` : ''}/>`;
    g += `<text class="s" x="${f1(cx + 13)}" y="${y}">${it[1]}</text>`;
    cx += w;
  }
  return g;
}

// A escala antiga começava sempre em 0–6 mm. Com chuva fraca, até
// diferenças reais de 0,1 mm ficavam reduzidas a cerca de um pixel.
function rainScale(...series){
  const peak=Math.max(0,...series.flat().filter(Number.isFinite));
  const step=peak===0?2:peak<=.4 ? .1 : peak<=.8 ? .2 : peak<=2 ? .5 : peak<=4?1:peak<=6?2:peak<=12?4:peak<=25?5:peak<=50?10:Math.ceil(peak/50)*10;
  const ticks=Math.max(3,Math.ceil(peak*1.04/step));
  return {step,ticks,ymax:ticks*step};
}
// Valor central, percentil 90 e linha de referência para a vista selecionada.
function chartVolumes(p, wn){
  if(p.past) return [null, null, null];
  if(wn) return [p.data?.mm[2], p.data?.mm[3], p.data?.mm[0]];
  if(p.googleRain) return [null, null, p.gqpf];
  return [p.conditional, p.ens?.wetQ90, p.gqpf];
}
function renderRuler(){
  const trip = typeof displayTrip === 'function' ? displayTrip() : S.trip;
  const el = $('#ruler-chart'), pts = trip.pts, n = pts.length, wn = !!trip.wn;
  const ranges = wn ? pts.map(p => p.past ? null : p.data?.ranges?.[0]) : [];
  const W = Math.max(260, Math.floor(el.clientWidth || 320));
  const L = 52, R = 8, pw = W - L - R, small = W < 560;
  const hasPop = wn ? ranges.some(Boolean) : pts.some(p => !p.past && p.pop != null);
  const nEns = wn ? 0 : S.wx.ens?.total || 0, nDet = wn ? 0 : detMembers(S.wx).length;

  const LEG = 18, labelX = W < 360 ? 5 : L;
  const titleA = 41, topA = titleA + 12 + LEG, hA = small ? 56 : 68, baseA = topA + hA;
  const titleB = baseA + 31, top = titleB + 12 + LEG, ph = small ? 82 : 96, bot = top + ph;
  const rowH = 11, rowGap = 4, rows = [];
  let y = bot + 10;

  /* a faixa da neblina fica sempre à vista quando alguma fonte disse algo sobre ela: vazia, quer dizer "sem neblina prevista" */
  const CONDS = [['shower', 'isolada'], ['glare','sol baixo'], ['fog', 'neblina'], ['lowVis', 'vis. baixa'], ['heat', 'calor'], ['thunder', 'trovoada'], ['snow', 'neve'], ['ice', 'gelo'], ['freezing', 'congel.'], ['sleet', 'mista'], ['hail', 'granizo']].filter(c => pts.some(p => p[c[0]] || (c[0] === 'fog' && p.fogKnown)));
  if(rows.length) y += 5;
  if(trip.sun?.spans.some(s=>s.key==='night'||s.key==='civil')){
    rows.push({k:'light',label:'luz',y}); y+=rowH+rowGap;
  }
  for(const c of CONDS){ rows.push({k: 'cond', flag: c[0], label: c[1], y}); y += rowH + rowGap; }
  const windy = pts.some(p => p.windPeak >= 35);
  if(windy){ rows.push({k: 'wind', label: 'vento', y}); y += rowH + rowGap; }
  if(Traf.row()){ rows.push({k: 'traf', label: 'trânsito', y}); y += rowH + rowGap; }
  if(S.extra.road){ rows.push({k: 'road', label: 'pista', y}); y += rowH + rowGap; }
  const RL = S.extra.relief, relH = 26;
  if(RL){ rows.push({k: 'relief', label: 'relevo', y, h: relH}); y += relH + rowGap; }
  const stripBot = rows.length ? y - rowGap : bot;
  const placeY = stripBot + 21;
  const runs = roadRuns(S.route);
  const roadY = placeY + 8, roadH = 17;
  const H = (runs.length ? roadY + roadH : placeY + 4) + 3;

  const X = t => L + (t - trip.dep) / (trip.arr - trip.dep) * pw;
  const bw = pw / (n - 1), gap = bw > 7 ? 1 : 0;
  // Depois de atualizar o trânsito as amostras não são equidistantes no tempo.
  const xa = i => i ? f1(X((pts[i-1].t+pts[i].t)/2) + gap/2) : L;
  const xb = i => i<n-1 ? f1(X((pts[i].t+pts[i+1].t)/2) - gap/2) : L+pw;
  const bwid = i => Math.max(1, f1(xb(i) - xa(i)));

  const columns = pts.map(p => chartVolumes(p, wn));
  const vals = columns.map(c => c[0]), tops = columns.map(c => c[1]), lineVol = columns.map(c => c[2]);
  const hasVol = lineVol.some(v => v != null), hasMedian = vals.some(v => v != null);
  const hasOpen = !wn && pts.some(p => p.src === 'app'), hasGoogle = !wn && pts.some(p => p.src === 'g');
  const hasUpper = tops.some(v => v != null);
  const byStrength = !wn && !hasGoogle && !pts.some(p=>p.googleRain) && pts.some(p=>!p.past && p.ens);
  const noVolume = (p,i)=>vals[i]==null && lineVol[i]==null && tops[i]==null && !noWetCase(p);
  const {step,ticks,ymax} = rainScale(tops,vals,lineVol);
  const Y = v => f1(bot - Math.min(v, ymax) / ymax * ph);
  const none = cssVar('--none'), soft = cssVar('--soft'), r1 = cssVar('--r1'), r2 = cssVar('--r2'), r3 = cssVar('--r3');
  let g = '<defs><pattern id="wx-missing" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M0 5L5 0" stroke="' + none + '" stroke-width="1.5"/></pattern></defs>';
  const missing = (i, y, height) => `<rect x="${xa(i)}" y="${y}" width="${bwid(i)}" height="${height}" fill="${pts[i].past ? soft : 'url(#wx-missing)'}"><title>${pts[i].past ? 'Trecho percorrido' : 'Sem previsão'}</title></rect>`;
  const title = (num, y, label) => `<circle cx="11" cy="${y-5}" r="9" fill="var(--ink)"/><text class="rain-number" x="11" y="${y-1}" text-anchor="middle">${num}</text><text class="t" x="26" y="${y}">${label}</text>`;
  const empty = (text,y) => `<text class="rain-gap" x="${f1(L+pw/2)}" y="${y+4}" text-anchor="middle">${text}</text>`;

  /* O limite da faixa é o instante calculado na estrada. */
  for(const {from,to,key} of trip.sun?.spans || []){
    if(key!=='night' && key!=='civil') continue;
    const attrs='class="'+(key==='civil'?'twilight':'night')+'" x="'+f1(X(from))+'" width="'+f1(X(to)-X(from))+'"';
    g += '<rect '+attrs+' y="'+topA+'" height="'+hA+'"/>';
    g += '<rect '+attrs+' y="'+top+'" height="'+ph+'"/>';
  }

  /* Chance de precipitação. O WeatherNext permite estimar somente uma faixa por limiar. */
  {
    /* Com o Google como fonte principal, a segunda fonte fica em Comparar previsões. */
    const gMode = hasGoogle;
    const gLine = !wn && !gMode && pts.some((p, i) => !p.past && Goog.at(i, p.t)?.pop != null);
    g += title(1,titleA,'Chance de '+precipName(trip)+' (%)');
    /* a linha do Google, explicada na ponta direita do título */
    if(gLine) g += `<line x1="${L + pw - 58}" x2="${L + pw - 46}" y1="${titleA - 4}" y2="${titleA - 4}" stroke="${cssVar('--ink')}" stroke-width="2"/><text class="s" x="${L + pw}" y="${titleA}" text-anchor="end">Google</text>`;
    [0, 0.5, 1].forEach(v => {
      const yy = Math.round(baseA - v * hA) + 0.5;
      g += `<line class="${v ? 'grid' : 'base'}" x1="${L}" x2="${L + pw}" y1="${yy}" y2="${yy}"/><text x="${L - 7}" y="${yy + 4}" text-anchor="end">${v * 100}%</text>`;
    });
    const key=wn ? [[r3,'mínima'],[r1,'máxima estimada']] : gMode ? [[r2,'Google'],...(hasOpen?[[r1,'Open-Meteo']]:[])] :
      byStrength ? [[r1,cap(precipName(trip))],[r2,'Moderada ou +'],[r3,'Forte ou +']] : [[r1,'Open-Meteo']];
    if(hasPop) g += legendRow(key,labelX,titleA+LEG-1,W-labelX);
    const bar = (i, f, col) => f > 0.004 ? `<rect x="${xa(i)}" y="${f1(baseA - f * hA)}" width="${bwid(i)}" height="${f1(f * hA)}" fill="${col}"/>` : '';
    for(let i = 0; i < n; i++){
      const p = pts[i];
      if(wn){
        const bounds = ranges[i];
        if(!bounds){ g += missing(i,topA,hA); continue; }
        const [lo,hi] = bounds;
        g += '<g class="wn-range"><title>' + lo + '–' + hi + '%</title>' + bar(i,hi/100,r1) + bar(i,lo/100,r3) + '</g>';
        continue;
      }
      if(p.past || p.pop == null){ g += missing(i,topA,hA); continue; }
      /* a chance do Google é uma série só: usa o azul médio, que se destaca do fundo nos dois temas; o azul pálido fica para "qualquer chuva" do conjunto */
      g += bar(i, p.pop, p.src === 'g' ? r2 : r1);
      if(p.ens && byStrength) g += bar(i, p.ens.p2, r2) + bar(i, p.ens.p6, r3);
    }
    if(!hasPop) g+=empty('Chance indisponível',topA+hA/2);
    /* Na previsão aberta, a linha opcional do Google permanece identificada. */
    let gd = '', pen = false;
    if(gLine) pts.forEach((p, i) => {
      const lv = p.past ? null : Goog.at(i, p.t)?.pop;
      if(lv == null){ pen = false; return; }
      gd += (pen ? 'L' : 'M') + f1(clamp(X(p.t), L, L + pw)) + ' ' + f1(baseA - lv * hA);
      pen = true;
    });
    if(gd) g += `<path d="${gd}" fill="none" stroke="${cssVar('--surface')}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/><path d="${gd}" fill="none" stroke="${cssVar('--ink')}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
  }

  /* Volumes de uma hora. Barras condicionadas do conjunto e série horária do Google são distintas. */
  g += title(2,titleB,'Volume em uma hora (mm)');
  const labels = [];
  if(wn){
    if(hasMedian) labels.push([r2,'mediana']);
    if(hasUpper) labels.push([r2,'9 em 10',0.3]);
  } else {
    if(hasMedian) labels.push([r2,trip.solid?'valor central':'se chover']);
    if(hasUpper) labels.push([r2,'9 em 10',.3]);
  }
  if(hasVol) labels.push([cssVar('--ink'), wn ? 'média' : 'Google', 'linha']);
  g += legendRow(labels,labelX,titleB+LEG-1,W-labelX);
  for(let tick = 0; tick <= ticks; tick++){
    const v = tick * step;
    const yy = Math.round(bot - v / ymax * ph) + 0.5;
    g += `<line class="${v ? 'grid' : 'base'}" x1="${L}" x2="${L + pw}" y1="${yy}" y2="${yy}"/><text x="${L - 7}" y="${yy + 4}" text-anchor="end">${step<1 && tick ? nf(v,1) : v}</text>`;
  }
  for(let i = 0; i < n; i++){
    const a = xa(i), w = bwid(i), v = vals[i], hi = tops[i];
    if(hi>0 && (v==null || hi>v)) g += `<rect x="${a}" y="${Y(hi)}" width="${w}" height="${f1(bot - Y(hi))}" fill="${r2}" opacity=".3"/>`;
    if(v>0) g += `<rect x="${a}" y="${Math.min(Y(v), bot - 1.5)}" width="${w}" height="${Math.max(1.5, f1(bot - Y(v)))}" fill="${r2}"/>`;
    if(noVolume(pts[i],i)) g += missing(i,top,ph);
  }
  { let gd = '', pen = false;
    pts.forEach((p, i) => { if(lineVol[i] == null){ pen = false; return; }
      g += `<circle cx="${f1(X(p.t))}" cy="${Y(lineVol[i])}" r="1.8" fill="${cssVar('--ink')}"/>`;
      gd += (pen ? 'L' : 'M') + f1(clamp(X(p.t), L, L + pw)) + ' ' + Y(lineVol[i]); pen = true; });
    if(gd) g += `<path d="${gd}" fill="none" stroke="${cssVar('--surface')}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/><path d="${gd}" fill="none" stroke="${cssVar('--ink')}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
  }
  if(!hasVol && !hasMedian && !hasUpper){
    const dry=pts.filter(p=>!p.past).every(noWetCase);
    g+=empty(dry?'Sem '+precipName(trip)+' nos cenários':'Volume indisponível',top+ph/2);
  }

  /* eixo do tempo */
  const span = trip.arr - trip.dep, maxTicks = Math.max(2, Math.floor(pw / 64));
  const steps = [5, 10, 15, 30, 60, 120, 180, 360, 720, 1440].map(q => q * MIN);
  const st = steps.find(q => span / q <= maxTicks) || steps[steps.length - 1];
  const day0 = startOfDay(trip.dep), edge = 50;
  g += `<text class="b" x="${L}" y="10">${Journey.axisTime(trip.dep)}</text><text class="b" x="${L + pw}" y="10" text-anchor="end">${Journey.axisTime(trip.arr)}</text>`;
  for(let t = day0 + Math.ceil((trip.dep - day0) / st) * st; t < trip.arr; t += st){
    const x = f1(X(t));
    if(x < L + edge || x > L + pw - edge) continue;
    g += `<text x="${x}" y="10" text-anchor="middle">${Journey.axisTime(t)}</text><line class="tick" x1="${x}" x2="${x}" y1="14" y2="18"/>`;
  }

  /* faixas: uma por modelo detalhado e uma por condição de estrada */
  const ink = cssVar('--ink'), muted = cssVar('--muted'), yel = cssVar('--yellow');
  const condFill = {glare:[cssVar('--a1'),1], snow:[yel,1], ice:[yel,1], freezing:[yel,1], sleet:[yel,1], hail:[yel,1], shower: [cssVar('--r2'), 0.9], night: [ink, 0.55], fog: [muted, 0.95], lowVis: [yel,1], heat: [yel,1], wind: [yel, 1], thunder: [yel, 1]};
  const A = [soft, cssVar('--a1'), cssVar('--a2'), cssVar('--a3')];
  const gustK = v => v == null ? 0 : v >= 70 ? 3 : v >= 50 ? 2 : v >= 35 ? 1 : 0;
  rows.forEach(r => {
    const sel = r.k === 'model' && S.source === r.m.id, hh = r.h || rowH;
    g += `<text class="s${sel ? ' b' : ''}" x="${L - 7}" y="${r.y + hh - 1.5}" text-anchor="end">${r.k === 'model' ? r.m.short : r.label}</text>`;
    if(r.k==='light'){
      for(const {from,to,key} of trip.sun.spans){
        const color=cssVar(({day:'--dry',night:'--nightc',civil:'--a1'})[key]||'--none');
        g+='<rect x="'+f1(X(from))+'" y="'+r.y+'" width="'+f1(X(to)-X(from))+'" height="'+hh+'" fill="'+color+'"/>';
      }
      return;
    }
    if(r.k === 'relief'){
      /* perfil de altitude; os trechos de serra em laranja */
      const P = RL.pts, lo = RL.min, hi = Math.max(RL.max, lo + 150);
      const px = q => f1(clamp(X(trip.dep + q.t * 1000 * trip.k), L, L + pw)), py = q => f1(r.y + hh - 2 - (q.h - lo) / (hi - lo) * (hh - 4));
      const area = (i0, i1) => { let d = `M${px(P[i0])} ${r.y + hh}`; for(let i = i0; i <= i1; i++) d += `L${px(P[i])} ${py(P[i])}`; return d + `L${px(P[i1])} ${r.y + hh}Z`; };
      g += `<path d="${area(0, P.length - 1)}" fill="${muted}" opacity=".45"/>`;
      const C = q => (RL.cls ? RL.cls[q] || 0 : 0);
      for(let q = 0; q < P.length - 1;){ const c = C(q); let e = q + 1; while(e < P.length - 1 && C(e) === c) e++; if(c) g += `<path d="${area(q, e)}" fill="${A[c]}"/>`; q = e; }
      return;
    }
    for(let i = 0; i < n; i++){
      let fill = soft, op = '';
      if(pts[i].past && (r.k === 'cond' || r.k === 'wind')) continue;
      if((r.k === 'wind' && pts[i].windPeak == null) ||
        (r.flag === 'fog' && !pts[i].fogKnown) || (r.flag === 'lowVis' && pts[i].vis == null) ||
        (wn && r.flag === 'snow' && pts[i].data?.snow == null) ||
        (r.flag === 'thunder' && !pts[i].thunderKnown) || (r.flag === 'heat' && pts[i].temp == null)){
        g += missing(i,r.y,hh); continue;
      }
      if(r.k === 'cond'){ if(pts[i][r.flag]){ fill = condFill[r.flag][0]; op = ` opacity="${condFill[r.flag][1]}"`; } }
      else if(r.k === 'wind') fill = A[gustK(pts[i].windPeak)];
      else if(r.k === 'traf'){ const tc = Traf.at(i); if(tc === 2) fill = A[3]; else if(tc === 1) fill = A[1]; else if(tc === 0){ fill = muted; op = ' opacity=".5"'; } }
      else if(r.k === 'road'){ const pk = S.samples[i].pista; if(pk === 'simples') fill = A[2]; else if(pk){ fill = muted; op = ' opacity=".5"'; } }
      else {
        const c = catOf(pts[i].per[r.m.id].p);
        if(c < 0){ g += `<rect x="${xa(i)}" y="${r.y + rowH - 2}" width="${bwid(i)}" height="2" fill="${none}"/>`; continue; }
        fill = c === 0 ? soft : catColor(c);
      }
      g += `<rect x="${xa(i)}" y="${r.y}" width="${bwid(i)}" height="${rowH}" fill="${fill}"${op}/>`;
    }
  });

  /* lugares */
  const names = pts.map((p, i) => sampleName(i)), placed = [];
  const put = (i, anchor) => {
    let nm = names[i]; if(!nm) return false;
    if(nm.length > 19) nm = nm.slice(0, 18).trimEnd() + '…';
    const w = textW(nm, 11.5, i === 0 || i === n - 1 ? 700 : 400), x = X(pts[i].t);
    const a = anchor === 'start' ? x : anchor === 'end' ? x - w : x - w / 2;
    if(a < L - 4 || a + w > L + pw + 4) return false;
    if(placed.some(q => a < q.b + 12 && a + w > q.a - 12)) return false;
    if(placed.some(q => q.nm === nm)) return false;
    placed.push({i, nm, a, b: a + w, x, anchor});
    return true;
  };
  put(0, 'start'); put(n - 1, 'end');
  const want = Math.max(1, Math.floor(pw / 96));
  for(let k = 1; k <= want; k++){
    const target = (k / (want + 1)) * (n - 1);
    const order = [...Array(Math.max(0, n - 2)).keys()].map(j => j + 1).sort((p, q) => Math.abs(p - target) - Math.abs(q - target));
    for(const i of order.slice(0, 5)) if(put(i, 'middle')) break;
  }
  placed.forEach(q => {
    const edgeLab = q.i === 0 || q.i === n - 1;
    g += `<line class="tick" x1="${f1(q.x)}" x2="${f1(q.x)}" y1="${stripBot + 3}" y2="${stripBot + 8}"/>` +
      `<text class="${edgeLab ? 'b' : ''}" x="${f1(q.x)}" y="${placeY}" text-anchor="${q.anchor}">${esc(q.nm)}</text>`;
  });

  /* rodovias */
  runs.forEach(r => {
    const a = f1(Math.max(L, X(trip.dep + r.a * 1000 * trip.k)) + 1), b = f1(Math.min(L + pw, X(trip.dep + r.b * 1000 * trip.k)) - 1);
    if(b - a < 4) return;
    g += `<rect class="road" x="${a}" y="${roadY}" width="${f1(b - a)}" height="${roadH}" rx="4"/>`;
    let lab = r.label;
    if(textW(lab, 11, 700) + 10 > b - a && lab.length > 14) lab = lab.slice(0, 12).trimEnd() + '…';
    if(textW(lab, 11, 700) + 10 <= b - a) g += `<text class="s b" x="${f1((a + b) / 2)}" y="${roadY + 12.5}" text-anchor="middle">${esc(lab)}</text>`;
  });

  /* cursor: em pedaços, para não riscar os títulos dos gráficos */
  const segs = [[22, 27], [topA, baseA], [top, stripBot + 2]];
  g += segs.map(q => `<line class="scrubline sl" y1="${q[0]}" y2="${q[1]}"/>`).join('') + `<circle class="scrubdot" id="scrub-dot" cy="17" r="5.5"/>`;

  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${wn ? 'WeatherNext 3. Faixa de chance estimada' : 'Chance'} e volume de precipitação ao longo do trajeto, por hora e por lugar">${g}</svg>`;
  el.setAttribute('aria-valuemin',String(trip.first || 0));
  el.setAttribute('aria-valuemax', String(n - 1));
  RG = {L, pw, n, X};
  moveScrub();

  $('#rain-gaps').hidden=!pts.some((p,i)=>!p.past && (noVolume(p,i) || (wn?!ranges[i]:p.pop==null)));
  $('#rain-units').textContent=typeof RainGuide!=='undefined'?RainGuide.explanation:'Cada 1 mm equivale a um litro de água por metro quadrado.';
  const chances=wn ? 'O azul claro indica a faixa de chance estimada. Por exemplo, de 50% a 75%. O modelo não informa uma porcentagem exata.' :
    (byStrength ? 'A altura total é a chance de chover. As partes mais escuras indicam a chance de chuva pelo menos moderada (2 mm ou mais) e pelo menos forte (6 mm ou mais). Essas chances já estão incluídas no total. Mesmo que nenhum cenário mostre chuva forte, uma pancada pode superar os volumes previstos.' :
    'Cada barra indica a chance naquele ponto e horário.')+
    (!hasGoogle && pts.some((p,i)=>!p.past && Goog.at(i,p.t)?.pop!=null)?' A linha mostra a chance do Google.':'')+
    (hasOpen && nEns && Calib.active()?' A chance dos modelos abertos inclui o ajuste experimental.':'');
  $('#rain-chance-key').innerHTML='<b>1 · Chance (%)</b> '+chances+
    (wn || (hasOpen && !Calib.active())?' '+(wn?'No WeatherNext 3':'Nos modelos abertos')+', contamos '+precipName(trip)+' a partir de 0,2 mm em uma hora.':'');
  const volumes=[];
  if(wn) volumes.push('O WeatherNext 3 inclui cenários com e sem chuva.'+(hasVol?' A linha mostra a média de todos os cenários.':'')+(hasMedian?' A barra escura mostra o valor do meio (mediana).':''));
  else if(hasMedian) volumes.push('As barras só consideram os cenários com '+precipName(trip)+'. A parte escura mostra o valor do meio (mediana).');
  if(hasUpper) volumes.push('Cerca de 9 em cada 10 desses cenários ficam até o topo da barra clara.');
  if(!wn && hasVol) volumes.push('A linha mostra o total previsto pelo Google na hora indicada.');
  if(!volumes.length) volumes.push('As listras indicam dados ausentes. Se nenhum cenário prevê chuva, não há como estimar a quantidade caso chova.');
  $('#rain-volume-key').innerHTML='<b>2 · Volume (mm)</b> '+volumes.join(' ');
  const sw = (c, o) => `<i style="background:var(${c})${o ? ';opacity:' + o : ''}"></i>`;
  /* as cores das barras estão explicadas dentro do gráfico; aqui ficam só as faixas extras */
  $('#ruler-cap').innerHTML = (
    (pts.some(p=>Journey.occurrence(p.t)) ? '<span>'+Journey.repeatKey+'</span><br>' : '') +
    (wn && trip.first ? '<span>A área cinza já foi percorrida.</span>' : '') +
    (!wn && trip.first ? `<span>Trecho restante. Probabilidade disponível em ${trip.coverage.known} de ${trip.coverage.total} pontos. A área cinza já foi percorrida.</span>` : '') +
    (trip.coverage.partial ? '<br><span>Cobertura parcial.</span>' : '') +
    (hasOpen && nEns ? `<br><span>Open-Meteo, até ${nEns} simulações e ${nDet} previsões detalhadas, incluindo rodadas anteriores.</span>` : '') +
    (Traf.has() ? `<br><span>Trânsito:</span><span>${sw('--muted', 0.5)}livre</span><span>${sw('--a1')}lento</span><span>${sw('--a3')}congestionado</span>` :
      Traf.row() && (S.route.trafficUnavailable || S.route.gErr2) ? '<br><span>Trânsito sem confirmação para este horário.</span>' :
      Traf.row() ? '<br><span>O Google considerou o trânsito no tempo de viagem, sem detalhar a intensidade por trecho.</span>' : '') +
    (windy ? `<br><span>${wn ? 'Vento médio' : 'Vento ou rajadas'}:</span><span>${sw('--a1')}35 km/h ou mais</span><span>${sw('--a2')}50</span><span>${sw('--a3')}70</span>` : '') +
    (S.extra.road ? `<br><span>Pista:</span><span>${sw('--a2')}simples</span><span>${sw('--muted', 0.5)}dupla ou sentido único</span><span>${sw('--soft')}sem informação</span>` : '') +
    (RL ? `<br><span>Relevo: de ${nf(Math.round(RL.min / 10) * 10)} a ${nf(Math.round(RL.max / 10) * 10)} m${RL.src === 'terreno' ? `, com altitude lida a cada ${nf(RL.fine.step)} m` : RL.src === 'om' ? `, com altitude em ${nf(RL.pts.length)} pontos` : ''}.</span><span>${sw('--a1')}ondulado</span><span>${sw('--a2')}serra</span>` : '') +
    (pts.some(p => p.shower) ? '<br><span>Isolada: chuva que atinge alguns pontos, por pouco tempo; a hora e o lugar são menos certos.</span>' : '')
  ).replace(/^(<br>)+/, '');
}

/* ---------- quadro recolhido: os modelos detalhados, para quem quiser conferir ---------- */
function renderModels(){
  /* previsão toda do Google: a comparação entre modelos e o teste dos modelos não têm o que mostrar */
  els.layout.classList.toggle('g-only', !!S.gOnly);
  if(S.gOnly || displayTrip()?.wn){ $('#models').hidden = true; return; }
  const box = $('#models'), el = $('#models-chart');
  if(!S.trip || !box) return;
  box.hidden = !S.wx.list.length || !S.trip.pts.some(p => !p.past && p.n);
  if(box.hidden || !box.open) return;
  const trip = S.trip, pts = trip.pts, n = pts.length, models = S.wx.list;
  const W = Math.max(260, Math.floor(el.clientWidth || 320));
  const L = 52, R = 8, pw = W - L - R, top = 22, ph = 70, bot = top + ph;
  const X = t => L + (t - trip.dep) / (trip.arr - trip.dep) * pw;
  const bw = pw / (n - 1), gap = bw > 7 ? 1 : 0;
  // Depois de atualizar o trânsito as amostras não são equidistantes no tempo.
  const xa = i => i ? f1(X((pts[i-1].t+pts[i].t)/2) + gap/2) : L;
  const xb = i => i<n-1 ? f1(X((pts[i].t+pts[i+1].t)/2) - gap/2) : L+pw;
  const bwid = i => Math.max(1, f1(xb(i) - xa(i)));
  const vals = pts.map(barVal), tops = pts.map(p => p.max);
  const {step,ticks,ymax} = rainScale(tops,vals);
  const Y = v => f1(bot - Math.min(v, ymax) / ymax * ph);
  const none = cssVar('--none'), soft = cssVar('--soft');
  let g = `<text class="b" x="${L}" y="10">${Journey.axisTime(trip.dep)}</text><text class="b" x="${L + pw}" y="10" text-anchor="end">${Journey.axisTime(trip.arr)}</text>`;
  for(let tick = 0; tick <= ticks; tick++){
    const v = tick * step;
    const yy = Math.round(bot - v / ymax * ph) + 0.5;
    g += `<line class="${v ? 'grid' : 'base'}" x1="${L}" x2="${L + pw}" y1="${yy}" y2="${yy}"/><text x="${L - 7}" y="${yy + 4}" text-anchor="end">${step<1 && tick ? nf(v,1) : v}</text>`;
  }
  for(let i = 0; i < n; i++){
    const a = xa(i), w = bwid(i), v = vals[i], hi = tops[i];
    if(isAll() && hi != null && hi >= 0.05 && (v == null || hi > v + 0.05)) g += `<rect x="${a}" y="${Y(hi)}" width="${w}" height="${f1(bot - Y(hi))}" fill="${catColor(Math.max(1, catOf(hi)))}" opacity=".24"/>`;
    if(v != null && v >= 0.05) g += `<rect x="${a}" y="${Math.min(Y(v), bot - 1.5)}" width="${w}" height="${Math.max(1.5, f1(bot - Y(v)))}" fill="${catColor(Math.max(1, catOf(v)))}"/>`;
    if(v == null) g += `<rect x="${a}" y="${top}" width="${w}" height="${ph}" fill="${pts[i].past ? soft : none}" opacity=".45"><title>${pts[i].past ? 'Trecho percorrido' : 'Sem dado do modelo'}</title></rect>`;
  }
  if(!vals.some(v => v != null && v >= 0.05) && !(isAll() && tops.some(v => v != null && v >= 0.05))){
    g += `<text x="${f1(L + pw / 2)}" y="${f1(top + ph / 2 + 4)}" text-anchor="middle">${vals.some(Number.isFinite) ? 'Volume abaixo de 0,05 mm nos dados válidos' : 'Sem previsão de volume'}</text>`;
  }
  let y = bot + 10;
  const rowH = 11;
  for(const m of models){
    g += `<text class="s${S.source === m.id ? ' b' : ''}" x="${L - 7}" y="${y + rowH - 1.5}" text-anchor="end">${m.short}</text>`;
    for(let i = 0; i < n; i++){
      const c = catOf(pts[i].per?.[m.id]?.p ?? null);
      g += c < 0 ? `<rect x="${xa(i)}" y="${y + rowH - 2}" width="${bwid(i)}" height="2" fill="${none}"/>`
        : `<rect x="${xa(i)}" y="${y}" width="${bwid(i)}" height="${rowH}" fill="${c === 0 ? soft : catColor(c)}"/>`;
    }
    y += rowH + 4;
  }
  const xs = f1(X(pts[S.scrub].t));
  g += `<line class="scrubline sl" x1="${xs}" x2="${xs}" y1="${top}" y2="${y - 2}"/>`;
  el.innerHTML = `<svg viewBox="0 0 ${W} ${y + 2}" width="${W}" height="${y + 2}" role="img" aria-label="Volume de precipitação pelos modelos detalhados ao longo do trajeto">${g}</svg>`;
}

function moveScrub(){
  if(!RG || !S.trip) return;
  const x = f1(RG.X(S.trip.pts[S.scrub].t)), dot = $('#scrub-dot');
  if(!dot) return;
  $$('#ruler-chart .sl, #models-chart .sl').forEach(l => { l.setAttribute('x1', x); l.setAttribute('x2', x); });
  dot.setAttribute('cx', x);
  const p = displayTrip().pts[S.scrub], el = $('#ruler-chart');
  el.setAttribute('aria-valuenow', String(S.scrub));
  const reading = p.wn ? WNChart.summary(p)+(p.amt==null?'':', '+WNChart.volume(p)) : rainSummary(p);
  el.setAttribute('aria-valuetext', `${Journey.deviceTime(p.t,S.trip.dep)}, km ${Math.round(p.km)}, ${reading}${p.amt==null?'':', '+volumePeriod(p)}`);
}

/* ---------- e se eu sair em outro horário? ---------- */
let DG = null;
function slotText(s){
  const repeated = localInstants(isoLocal(s.dep), hhmm(s.dep)).length > 1;
  const when = 'Saindo ' + (new Date(s.dep).getHours() <= 1 ? 'à ' : 'às ') + hhmm(s.dep) + (repeated ? ' (' + utcLabel(s.dep) + ')' : '');
  if(s.g && s.pMax != null) return when + ', a maior chance em um trecho é de ' + pct(s.pMax) + ' pelo Google.';
  if(s.pAny != null) return when + ', há ' + pct(s.pAny) + ' de chance de precipitação em algum trecho nos cenários completos.';
  return when + ', a previsão não cobre todo o percurso.';
}
function currentSlot(){
  const t = S.trip;
  return {dep:S.departMs, g:t.prim === 'g', pMax:t.prim === 'g' ? t.gt.pMax : null, pAny:t.et?.pAny};
}
function renderDepart(){
  const el = $('#depart-chart'), slots = S.slots;
  if(!slots?.length) return;
  const W = Math.max(260, Math.floor(el.clientWidth || 320));
  const L = 30, R = 8, pw = W - L - R, top = 22, ph = 68, bot = top + ph, H = bot + 22;
  const bw = pw / slots.length, day0 = slots[0].dep;
  const ymax = 100;
  const Y = v => f1(bot - Math.min(v, ymax) / ymax * ph);
  let g = '';
  [0, ymax / 2, ymax].forEach(v => {
    const yy = Math.round(bot - v / ymax * ph) + 0.5;
    g += `<line class="${v ? 'grid' : 'base'}" x1="${L}" x2="${L + pw}" y1="${yy}" y2="${yy}"/><text x="${L - 6}" y="${yy + 4}" text-anchor="end">${v}</text>`;
  });
  g += `<text class="s" x="${L - 6}" y="9" text-anchor="end">%</text>`;
  const none = cssVar('--none'), dry = cssVar('--dry');
  slots.forEach((s, k) => {
    const x = f1(L + k * bw + (bw > 5 ? 0.5 : 0)), w = f1(Math.max(1, bw - (bw > 5 ? 1 : 0))), op = s.past ? 0.3 : 1;
    const chance = s.g ? s.pMax : s.pAny;
    if(chance == null) g += `<rect x="${x}" y="${bot - 2}" width="${w}" height="2" fill="${none}" opacity=".6"/>`;
    else if(chance === 0) g += `<rect x="${x}" y="${bot - 3}" width="${w}" height="3" fill="${dry}" opacity="${0.4 * op}"/>`;
    else g += `<rect x="${x}" y="${Y(chance*100)}" width="${w}" height="${f1(bot - Y(chance*100))}" fill="${catColor(2)}" opacity="${op}"/>`;
  });
  const every = pw < 430 ? 6 : 3;
  for(let k = 0; k < slots.length; k++){
    const d = new Date(slots[k].dep), h = d.getHours();
    if(d.getMinutes() || h % every) continue;
    const x = f1(L + k * bw + bw / 2);
    g += `<line class="tick" x1="${x}" x2="${x}" y1="${bot}" y2="${bot + 4}"/><text x="${x}" y="${bot + 17}" text-anchor="middle">${pad2(h)}h</text>`;
  }
  g += '<rect id="dep-hover" class="hl" y="' + (top - 2) + '" height="' + (ph + 2) + '" width="' + f1(bw) + '" rx="1" visibility="hidden"/>';
  const xd = f1(clamp(L + (S.departMs - day0) / (30 * MIN) * bw + bw / 2, L, L + pw));
  g += `<line class="scrubline" id="dep-line" x1="${xd}" x2="${xd}" y1="13" y2="${bot}"/><circle class="scrubdot" id="dep-dot" cx="${xd}" cy="13" r="7"/>`;
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Probabilidade de precipitação para cada horário de saída">${g}</svg>`;
  DG = {L, bw, day0};
  if(el.setAttribute){
    const current=clamp(Math.round((S.departMs-day0)/(30*MIN)),0,slots.length-1);
    const first=slots.findIndex(s=>!s.past);
    el.setAttribute('aria-valuemin',String(Math.min(current,first<0?0:first)));
    el.setAttribute('aria-valuemax',String(slots.length-1));
    el.setAttribute('aria-valuenow',String(current));
    el.setAttribute('aria-valuetext',slotText(currentSlot()));
  }
  $('#depart-cap').textContent = S.trip.first ? 'Cálculo para o trecho restante. ' + slotText(currentSlot()) :
    S.trip.prim === 'mix' ? 'Fontes mistas na viagem. As barras comparam apenas horários com cobertura completa do Google.' : slotText(currentSlot());
}
function slotAt(clientX){
  if(!DG) return null;
  const r = $('#depart-chart').getBoundingClientRect();
  const k = clamp(Math.floor((clientX - r.left - DG.L) / DG.bw), 0, S.slots.length - 1);
  return {k, s: S.slots[k]};
}

/* ---------- trecho a trecho ---------- */
function listIndices(){
  const n = S.samples.length, idx = new Set([0, n - 1]);
  const step = Math.max(1, Math.round((n - 1) / 9));
  for(let i = 0; i < n; i += step) idx.add(i);
  S.trip.episodes.forEach(e => { idx.add(e.a); idx.add(e.peak); });
  ['thunder', 'fog', 'lowVis', 'wind', 'heat', 'partial'].forEach(fl => runsOf(S.trip.pts, p => p[fl]).forEach(([a]) => idx.add(a)));
  idx.add(S.trip.first);
  S.trip.pts.forEach(p => { if(!p.past && (p.pop == null || p.risks.length)) idx.add(p.i); });
  return [...idx].filter(i => i >= S.trip.first).sort((a, b) => a - b);
}
function renderList(){
  const trip = displayTrip(), pts = trip.pts, last = pts.length - 1;
  const indices=trip.wn ? pts.filter(p=>!p.past).map(p=>p.i) : listIndices();
  $('#list h3').textContent=trip.wn?'Trecho a trecho · WeatherNext 3':'Trecho a trecho';
  $('#rows').innerHTML = indices.map(i => {
    const p = pts[i], s = S.samples[i], v = srcVal(p), k = srcKlass(p), c = catOf(v), km = nf(Math.round(p.km));
    const near = nearName(i);
    const name = sampleName(i) || (near ? `Perto de ${near}` : `Km ${km}`);
    const where = i === 0 ? 'saída' : i === last ? `chegada, km ${km}` : `km ${km}${s.road ? ' pela ' + s.road : ''}`;
    let main; const sub = [];
    main = p.singleModel ? openChanceText(p) : p.pop == null ? 'sem previsão de chance' : pct(p.pop) + ' de chance';
    if(p.wn){
      main=p.data?.ranges?.[0]?WNChart.chance(p.data)+' de chance':p.data?'chance indisponível':'sem dados';
      if(p.amt!=null) sub.push(WNChart.volume(p));
      if(p.speed!=null) sub.push('vento de '+nf(p.speed)+' km/h');
    }
    if(p.src) sub.push(p.src === 'g' ? 'Google' : 'Open-Meteo');
    if(rainConflict(p)) sub.push('sinais divergentes');
    if(!p.wn && p.amt != null) sub.push(amountText(p.amt) + ' mm em 1 h' + (p.amtSource === 'Google' ? ' pelo Google' : ' se houver ' + precipName(p))+' ('+rainIntensity(p).toLowerCase()+')');
    if(p.partial) sub.push('dados parciais');
    for(const r of p.risks) sub.push(r.label);
    if(p.temp != null && !p.heat) sub.push(Math.round(p.temp) + ' °C');
    if(p.night || p.twilight) sub.push(Journey.phase(p.solar).toLowerCase());
    if(p.local?.delta) sub.unshift(Journey.formatLocal(p.local,true)+' no local');
    if(isoLocal(p.t)!==isoLocal(trip.dep) || Journey.occurrence(p.t))
      sub.unshift(Journey.deviceTime(p.t,trip.dep)+' no aparelho');
    return `<li><button type="button" class="row" data-i="${i}" aria-current="${i === S.scrub}">` +
      `<span class="r-time">${Journey.axisTime(p.t)}</span>` +
      `<span class="r-place"><b>${esc(name)}</b><small>${esc(where)}</small></span>` +
      `<span class="r-wx"><b style="color:${c > 0 && k >= 2 ? `var(${CATS[c].v})` : 'inherit'}">${icon(iconFor(p, v, k))}<span style="color:var(--ink)">${main}</span></b><small>${sub.join(', ')}</small></span>` +
      `</button></li>`;
  }).join('');
}

/* ---------- o que a linha do mapa mostra ---------- */
function layerList(){
  const trip = displayTrip(), pts = trip ? trip.pts : [], out = [['chuva', 'Chance de '+precipName(trip)], ['volume', 'Volume (mm)']];
  if(trip && !trip.wn) out.push(['riscos','Riscos']);
  out.push(['vento', 'Vento']);
  if(pts.some(p => p.solar)) out.push(['noite', 'Claridade']);
  if(pts.some(p => p.fog || p.fogKnown)) out.push(['neblina', 'Neblina e visibilidade']);
  if(pts.some(p => p.thunder)) out.push(['trovoada', 'Trovoada']);
  if(S.extra.relief) out.push(['relevo', 'Relevo']);
  if(S.extra.road) out.push(['pista', 'Pista']);
  if(Traf.has()) out.push(['transito', 'Trânsito']);
  return out;
}
function renderLayers(){
  const box = $('#layers'), list = layerList();
  if(!S.trip){ box.hidden = true; return; }
  if(!list.some(x => x[0] === S.layer)) S.layer = 'chuva';
  $('#layer-chips').innerHTML = list.map(x => `<button type="button" role="radio" aria-checked="${x[0] === S.layer}" data-layer="${x[0]}">${x[1]}</button>`).join('');
  const k = (v, t) => `<span><i style="background:var(${v})"></i>${t}</span>`;
  const KEY = {
    riscos: k('--dry','sem aviso') + k('--a1','sol baixo') + k('--a2','atenção') + k('--a3','risco alto'),
    vento: k('--dry', 'vento ou rajadas abaixo de 35 km/h') + k('--a1', '35 a 50') + k('--a2', '50 a 70') + k('--a3', '70 ou mais'),
    noite: k('--dry', 'dia') + k('--a1', 'amanhecer ou entardecer') + k('--nightc', 'noite'),
    neblina: k('--dry', 'sem indicação') + k('--a2', 'neblina ou visibilidade reduzida'),
    trovoada: k('--dry', 'sem indicação') + k('--a2', 'trovoada possível'),
    relevo: k('--dry', 'plano ou suave') + k('--a1', 'ondulado') + k('--a2', 'serra'),
    pista: k('--dry', 'dupla ou sentido único') + k('--a2', 'simples, mão dupla') + k('--none', 'tipo não confirmado'),
    transito: k('--dry', 'livre') + k('--a1', 'lento') + k('--a3', 'congestionado') + k('--none', 'sem informação')
  };
  const trip=displayTrip(), labels=rainKeys[S.layer];
  if(trip.wn) KEY.vento=KEY.vento.replace('vento ou rajadas','vento médio');
  if(labels){
    KEY[S.layer] = labels.map((label,i)=>k(CATS[i].v,label)).join('');
    if(S.layer==='chuva' && trip.wn) KEY.chuva += '<span class="lk-note">Limite superior da faixa</span>';
    if(S.layer==='volume'){
      const note = trip.wn ? 'Média em 1 h' :
        trip.pts.some(p=>!p.past && p.amtSource==='Google') ?
          trip.pts.some(p=>!p.past && p.amtSource==='Open-Meteo') ? 'Em 1 h · veja a fonte no trecho' : 'Previsão em 1 h' :
          'Em 1 h se houver '+precipName(trip);
      KEY.volume += '<span class="lk-note">'+note+'</span>';
    }
  }
  const missing = labels ? trip.pts.some(p=>!p.past && rainMapClass(p,S.layer)<0) :
    S.layer === 'riscos' ? trip.pts.some(p=>!p.past && riskMapClass(p)<0) :
    trip.wn ? S.layer==='vento' && trip.pts.some(p=>!p.past && p.speed==null) : trip.coverage.partial;
  $('#layer-key').innerHTML = (KEY[S.layer] || '') +
    (missing ? k('--none', labels || trip.wn ? 'sem dado' : 'dados parciais') : '') + (trip.first ? '<span>Trecho restante</span>' : '');
  renderLegend();
  box.hidden = false;
  MapCtl.credit();
}
function refreshExtras(){
  if(!S.trip) return;
  // A identificação tardia de um túnel ou uma encosta pode mudar o aviso de ofuscamento.
  for(const p of S.trip.pts) if(p.solar?.aligned) Journey.annotate(p,S.samples[p.i],S.demo?null:Goog.at(p.i,p.t)?.type);
  renderLayers(); renderVerdict(); renderReadout(); renderRuler(); renderList(); MapCtl.paint();
}

function setScrub(i, opts = {}){
  if(!S.trip) return;
  i = clamp(i, S.trip.first || 0, S.samples.length - 1);
  if(i === S.scrub && !opts.force) return;
  S.scrub = i;
  renderReadout(); moveScrub();
  $$('#rows .row').forEach(b => b.setAttribute('aria-current', String(+b.dataset.i === i)));
  MapCtl.scrub(opts.pan);
}

function renderTexts(){
  if(!S.trip) return;
  renderVerdict(); renderReadout(); renderRuler(); renderList();
}
function renderAll(){
  ['#verdict', '#ruler', '#depart', '#list'].forEach(s => { $(s).hidden = false; });
  $('#empty').hidden = true;
  $('#layout').classList.add('has-trip');
  renderSources(); renderLayers(); renderVerdict(); renderReadout(); renderRuler(); renderModels(); renderDepart(); renderList(); Conf.render(); TripCheck.refresh(); Live.render(); renderAlts();
  MapCtl.paint();
  updatePill();
}
