/* Disponibilidade da previsão no aparelho. Não consulta estações, não envia
   dados e não mede acerto. Cada amostra vale no instante em que vamos passar. */
const Availability = (() => {
  const offline = () => typeof navigator !== 'undefined' && navigator.onLine === false;
  const updating = () => !!(S.wx?.progressive || S.goog?.progressive || S.liveWeatherPending);
  const fields = {
    rajadas: p => !Number.isFinite(p.gust),
    trovoadas: p => !p.thunderKnown,
    visibilidade: p => !Number.isFinite(p.vis),
    temperatura: p => !Number.isFinite(p.temp),
    volume: p => p.klass > 0 && !Number.isFinite(p.amt)
  };
  function problem(p, now){
    if(!validPop(p.pop) || (p.src !== 'g' && p.src !== 'app')) return 'missing';
    if(!Number.isFinite(p.t) || !Number.isFinite(p.from) || p.to-p.from!==HOUR ||
        !(p.from <= p.t && p.t < p.to)) return 'time';
    const stamp = p.src === 'g' ? p.googleAt : p.modelsAt;
    if(!Number.isFinite(stamp)) return 'undated';
    if(stamp > now || now-stamp >= (p.src === 'g' ? HOUR : 6*HOUR)) return 'expired';
    return null;
  }
  function ahead(trip){
    const from = Math.max(trip?.first || 0, S.liveFrom || 0);
    return (trip?.pts || []).slice(from).filter(p => !p.past);
  }
  function inspect(trip, now=Date.now()){
    const pts = ahead(trip);
    const result = {total:pts.length, known:0, google:0, open:0, hours:0, fullHours:0,
      gap:null, missing:0, time:0, expired:0, undated:0, partial:0, absent:{}};
    // Uma hora com dez pontos e uma lacuna é parcial. Comparar instantes
    // absolutos, inclusive na hora repetida do fim do horário de verão.
    const hours = new Map();
    for(const p of pts){
      const reason = problem(p,now);
      if(reason){
        result[reason]++;
        if(!result.gap) result.gap = {reason,km:p.km,t:p.t};
      } else {
        result.known++;
        result[p.src === 'g' ? 'google' : 'open']++;
      }
      if(Number.isFinite(p.t)){
        const key = Math.floor(p.t/HOUR);
        hours.set(key,!reason && hours.get(key)!==false);
      }
      if(p.partial || reason) result.partial++;
      for(const [key,missing] of Object.entries(fields)){
        if(missing(p)) result.absent[key]=(result.absent[key] || 0)+1;
      }
    }
    result.hours=hours.size;
    result.fullHours=[...hours.values()].filter(Boolean).length;
    return result;
  }
  const count = a => a.known+' de '+a.total+(a.total===1?' ponto':' pontos');
  function summary(trip,now){
    const a=inspect(trip,now);
    if(!a.known || a.known===a.total) return '';
    return 'Chance de '+precipName(trip)+' disponível em '+count(a)+'.';
  }
  function where(gap,ref){
    const km=Number.isFinite(gap.km) ? ' no km '+nf(gap.km,gap.km<10 ? 1 : 0) : '';
    const eta=Number.isFinite(gap.t) ? ', às '+Journey.deviceTime(gap.t,ref)+' no aparelho' : '';
    return km+eta;
  }
  function live(trip, now){
    const a=inspect(trip,now);
    const warnings=[];
    if(offline()) warnings.push('Sem conexão para atualizar.');
    if(!updating()){
      if(a.gap){
        const location = a.known ? where(a.gap,now) : ' no restante da viagem';
        warnings.push('Chance de '+precipName(trip)+' desconhecida'+location+'.');
      }else if(a.partial){
        const missing=Object.keys(a.absent);
        warnings.push(missing.length ? 'Faltam dados de '+joinNames(missing)+'.' : 'Cobertura parcial.');
      }
    }
    return warnings.join(' ');
  }
  function details(trip,now){
    const a=inspect(trip,now);
    const lines=['Chance de '+precipName(trip)+' disponível em '+count(a)+' no horário de passagem. '+
      'Isso indica onde há previsão. Só é possível conferir o acerto depois, com medições.'];
    if(a.hours>1)
      lines.push('Horas com previsão de '+precipName(trip)+' em todos os pontos de passagem · '+a.fullHours+' de '+a.hours+'.');
    if(a.gap){
      if(a.known) lines.push('Primeiro ponto sem previsão válida'+where(a.gap,trip.dep)+'.');
      if(a.expired || a.undated || a.time)
        lines.push('Desconsideramos dados vencidos, sem data ou fora do horário de passagem.');
    }
    const absent=Object.entries(a.absent).map(([k,n])=>k+' ('+n+'/'+a.total+')');
    if(absent.length) lines.push('Pontos com dados faltantes de '+joinNames(absent)+'.');
    return lines;
  }
  // O mesmo dia de saída não garante que as séries tenham todas as horas.
  // Uma lacuna próxima pode adiantar a próxima tentativa dos modelos abertos.
  // O agendador continua controlando tentativas, sinal do GPS e cota.
  function needsRefresh(trip,now){
    if(!trip || S.demo || S.gOnly || updating() || offline()) return false;
    const age=now-S.wxAt;
    if(Number.isFinite(S.wxAt) && age>=0 && age<20*MIN) return false;
    // Um pedido normal já cuida de consultas ausentes ou vencidas. Aqui
    // procuramos apenas falhas dentro das horas solicitadas e fornecidas.
    const [start,end]=S.wx?.span || [];
    if(!(start<end)) return false;
    const current=Object.values(S.wx.models || {}).filter(Boolean);
    return ahead(trip).some(p => p.t>=now-MIN && p.t<=now+HOUR && p.t>=start && p.t<end &&
      problem(p,now) && (current.length ? current.some(d => hourIdx(d,p.t)>=0) : !!S.wx.failed?.length));
  }
  return {inspect,summary,details,live,needsRefresh};
})();
