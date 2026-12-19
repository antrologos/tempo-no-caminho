/* Comparação voluntária por local e hora. A chave, a geometria da rota e o
   histórico do aparelho não fazem parte do experimento. O laboratório público
   usa somente seu próprio painel de instrumentos fixos. */
const TripCheck = (() => {
  const panel=$('#trial'), selector=$('#trial-place'), start=$('#trial-start');
  const status=$('#trial-note'), records=$('#trial-records'), outcome=$('#trial-outcome');
  let pending=null, session=[], version=null;
  const close=(a,b)=>a && b && hav([a.lon,a.lat],[b.lon,b.lat])<=250;
  const available=()=>!S.demo && !!S.trip && !!S.route && !Live.on() && !S.draft;
  const fmt=t=>new Date(t).toLocaleString('pt-BR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})+' '+utcLabel(t);
  const number=x=>Number.isFinite(x) && x>=0;
  const fresh=(stamp,now)=>Number.isFinite(stamp) && stamp>0 && stamp<=now && now-stamp<3*HOUR;
  const hour=r=>Number.isSafeInteger(r.from) && r.from%HOUR===0 && r.to===r.from+HOUR;
  const alive=(r,now)=>Number.isFinite(r.at) && r.at<r.from && r.to<r.at+24*HOUR && now<r.at+24*HOUR;
  function choicesNow(){
    if(!available() || S.wx?.cached) return [];
    const now=Date.now(), t=S.trip, endpoints=[[0,S.from,'Partida'],[t.pts.length-1,S.to,'Chegada']];
    return endpoints.flatMap(([i,site,label])=>{
      const p=t.pts[i], a=S.samples[i];
      // Somente coordenadas indicadas na busca, nunca um vértice do Google.
      if(!p || !close(site,a) || p.past || !Number.isFinite(p.t) || !hour(p) ||
        p.t<p.from || p.t>=p.to || p.from<=now || p.to>=now+24*HOUR || p.solid || !validPop(p.pop)) return [];
      // O mapa pode estar usando o Google. Só reutilizar insumos da previsão aberta.
      const {from,to,t:passage,med,popApp}=p;
      const stamp=S.wx?.fetchedAt ?? S.wxAt;
      if(validPop(popApp) && (!fresh(stamp,now) || (p.modelsAt!=null && p.modelsAt!==stamp))) return [];
      return [{i,p:{from,to,t:passage,med,popApp,stamp},site:{lat:site.lat,lon:site.lon},label}];
    });
  }
  function clear(){
    pending?.abort(); pending=null; session=[]; status.textContent=''; version=null;
    refresh();
  }
  function refresh(){
    const t=S.trip;
    if(version!==null && version!==S.routeId) return clear();
    if(pending && (!available() || pending.route!==S.routeId || pending.dep!==t.dep)){ pending.abort(); pending=null; status.textContent='A viagem mudou. Refaça a comparação.'; }
    const now=Date.now(), before=session.length;
    session=session.filter(r=>alive(r,now));
    if(session.length<before && !pending) status.textContent='Comparação expirada após 24 horas.';
    if(!session.length && !pending) version=null;
    const previous=selector.value;
    const choices=choicesNow().filter(c=>!session.some(r=>r.i===c.i));
    const options=choices.map(({p,i,label})=>[label+' · '+fmt(p.from),String(i)]);
    if(selector.options.length!==options.length || options.some(([text,id],i)=>
        selector.options[i].value!==id || selector.options[i].text!==text))
      selector.replaceChildren(...options.map(([text,id])=>new Option(text,id)));
    if(choices.some(c=>String(c.i)===previous)) selector.value=previous;
    selector.hidden=!choices.length;
    start.disabled=!!pending||!choices.length||session.length>=2;
    $('#trial-empty').hidden=choices.length>0 || session.length>0;
    panel.hidden=!!S.demo;
    render();
  }
  async function collect(){
    if(!available() || pending || session.length>=2) return;
    const c=choicesNow().find(v=>String(v.i)===selector.value);
    if(!c) return refresh();
    const {i,site,p,label}=c;
    if(session.some(r=>r.i===i)){status.textContent='Este local já tem uma previsão em conferência.';return;}
    const task=pending=new AbortController(); task.route=S.routeId; task.dep=S.trip.dep;
    const began=Date.now();
    start.disabled=true; version=S.routeId;
    status.textContent='Reunindo as previsões para a mesma hora…';
    const spot={lat:site.lat,lon:site.lon,t:p.t};
    try{
      const [extra,experimental]=await Promise.allSettled([
        validPop(p.popApp)?null:loadWeather([spot],p.t,0),
        WeatherNext.query([spot],false,task.signal)
      ]);
      if(task!==pending||task.signal.aborted||!available()||S.routeId!==task.route||S.trip.dep!==task.dep) return;
      if(Date.now()>=p.from){status.textContent='O intervalo já começou. Descartamos esta comparação.';return;}
      const current=choicesNow().find(v=>v.i===i);
      if(!current || current.site.lat!==site.lat || current.site.lon!==site.lon ||
        current.p.t!==p.t || current.p.from!==p.from || current.p.stamp!==p.stamp ||
        current.p.popApp!==p.popApp || current.p.med!==p.med || Date.now()<began){
        status.textContent='O ponto ou a previsão mudou. Refaça a comparação.';return;
      }
      const wx=extra.value;
      const open=wx && !wx.cached && fresh(wx.fetchedAt,Date.now()) ?
        ensAt(0,p.t,{wx,samples:[spot],liveFrom:0}) : null;
      const item=experimental.value?.[0], wn=item?.data;
      const wnMedian=item?.time===p.t && item.point?.lat===site.lat && item.point?.lon===site.lon &&
        wn?.start===p.from && number(wn.mm?.[2]) ? wn.mm[2] : null;
      const pop=validPop(p.popApp)?p.popApp:open?.pop;
      if(!validPop(pop)){
        status.textContent='Sem previsão aberta válida para conferir este horário.';return;
      }
      // Nunca usar o volume condicional do app como previsão incondicional.
      const med=open ? wx.list.map(m=>valueAt(wx.models[m.id],'precipitation',0,p.t,'bucket')).filter(number):[];
      session.push({i,label,from:p.from,to:p.to,at:Date.now(),open:pop,
        openMedian:open ? (med.length?median(med):null) : (number(p.med)?p.med:null),
        wnMedian,obs:null});
      status.textContent='Previsões separadas antes da hora avaliada. Volte após o intervalo para informar a medição.';
    } catch(_){
      if(task===pending) status.textContent='Não foi possível preparar a comparação.';
    } finally {
      if(task===pending){pending=null;refresh();}
    }
  }
  function score(rows){
    const now=Date.now();
    const ready=rows.filter(r=>hour(r) && alive(r,now) && r.to<=now && number(r.obs) && r.obs<=500);
    const prob=ready.filter(r=>validPop(r.open));
    const amount=ready.filter(r=>number(r.wnMedian)&&number(r.openMedian));
    const mean=(a,k,f)=>a.reduce((s,r)=>s+f(r[k],r.obs),0)/a.length;
    const bs=(a,k)=>nf(mean(a,k,(p,o)=>(p-Number(o>=WET))**2),3);
    const error=(a,k)=>nf(mean(a,k,(p,o)=>Math.abs(p-o)),2)+' mm';
    const out=[];
    if(prob.length) out.push('Conjunto aberto · erro de probabilidade (Brier) '+bs(prob,'open')+' em '+prob.length+' medição(ões). Quanto menor, melhor.');
    if(amount.length) out.push('Erro absoluto médio em '+amount.length+' medição(ões) · mediana aberta '+
      error(amount,'openMedian')+' e mediana WeatherNext 3 '+error(amount,'wnMedian')+'.');
    return out.join(' ');
  }
  // O campo pertence à fotografia, não ao índice da rota. Uma atualização de
  // relógio preserva foco, seleção e uma entrada decimal ainda incompleta.
  const controls=new Map();
  function createRow(r){
    const line=document.createElement('div'), title=document.createElement('b'), label=document.createElement('label');
    const input=document.createElement('input'), caption=document.createTextNode('');
    title.textContent=r.label+' · '+fmt(r.from)+' até '+fmt(r.to);
    const info=document.createElement('p');
    info.textContent='Conjunto aberto · '+pct(r.open)+' de chance de chuva. '+
      (number(r.wnMedian)?'WeatherNext 3 disponível para volume.':'Sem mediana do WeatherNext 3.')+
      ' Expira em '+fmt(r.at+24*HOUR)+'.';
    input.type='number';input.min='0';input.max='500';input.step='any';input.inputMode='decimal';
    input.dataset.id=String(r.i);
    const save=e=>{
      const now=Date.now();
      if(!session.includes(r) || now<r.to) return;
      if(!alive(r,now)) return refresh();
      r.obs=input.validity.valid && number(input.valueAsNumber)?input.valueAsNumber:null;
      if(e.type==='change' && !input.validity.valid) input.reportValidity();
      outcome.textContent=score(session);
    };
    input.addEventListener('input',save);
    input.addEventListener('change',save);
    label.append(caption,input);line.append(title,info,label);records.append(line);
    return {line,input,caption};
  }
  function render(){
    const now=Date.now();
    $('#trial-clear').hidden=!session.length&&!pending;
    for(const [r,row] of controls){
      if(!session.includes(r)){ row.line.remove(); controls.delete(r); }
    }
    for(const r of session){
      if(!controls.has(r)) controls.set(r,createRow(r));
      const {input,caption}=controls.get(r);
      const disabled=now<r.to;
      if(!caption.data || input.disabled!==disabled){
        input.disabled=disabled;
        caption.data=disabled?'Aguarde o fim do intervalo.':'Total medido nessa hora (mm)';
      }
    }
    const text=score(session);
    if(outcome.textContent!==text) outcome.textContent=text;
  }
  start.addEventListener('click',collect); $('#trial-clear').addEventListener('click',clear);
  panel.addEventListener('toggle',()=>{if(panel.open)refresh();});
  window.addEventListener('pagehide',clear);
  window.addEventListener('storage',e=>{if(!e.key||e.key==='tnc-gkey')clear();});
  $('#gkey-clear')?.addEventListener('click',clear);
  $('#gkey-save')?.addEventListener('click',clear);
  setInterval(()=>{if(session.length||panel.open)refresh();},MIN);
  return {refresh,clear,score};
})();
