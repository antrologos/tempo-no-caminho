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
  function choicesNow(){
    if(!available() || S.wx?.cached) return [];
    const t=S.trip, endpoints=[[0,S.from,'Partida'],[t.pts.length-1,S.to,'Chegada']];
    return endpoints.flatMap(([i,site,label])=>{
      const p=t.pts[i], a=S.samples[i];
      // Somente coordenadas indicadas na busca, nunca um vértice do Google.
      if(!site || !close(site,a) || p.past || p.from<=Date.now() || p.to>Date.now()+24*HOUR ||
        p.to-p.from!==HOUR || p.from%HOUR || p.solid || !validPop(p.pop)) return [];
      // Não reter dados da Weather API nem referências ao ponto da viagem.
      const {from,to,t:passage,med,popApp}=p;
      return [{i,p:{from,to,t:passage,med,popApp},site:{lat:site.lat,lon:site.lon},label}];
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
    const previous=selector.value;
    const choices=choicesNow().filter(c=>!session.some(r=>r.i===c.i));
    selector.replaceChildren(...choices.map(({p,i,label})=>new Option(label+' · '+fmt(p.from),String(i))));
    if(choices.some(c=>String(c.i)===previous)) selector.value=previous;
    selector.hidden=!choices.length;
    start.disabled=!!pending||!choices.length||session.length>=2;
    $('#trial-empty').hidden=choices.length>0 || session.length>0;
    panel.hidden=!!S.demo;
    render();
  }
  async function collect(){
    if(!available() || pending) return;
    const c=choicesNow().find(v=>String(v.i)===selector.value);
    if(!c) return refresh();
    const {i,site,p,label}=c;
    if(session.some(r=>r.i===i)){status.textContent='Este local já tem uma previsão em conferência.';return;}
    const task=pending=new AbortController(); task.route=S.routeId; task.dep=S.trip.dep;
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
      const wx=extra.value;
      const open=wx && !wx.cached ? ensAt(0,p.t,{wx,samples:[spot],liveFrom:0}) : null;
      const wn=experimental.value?.[0]?.data;
      const pop=validPop(p.popApp)?p.popApp:open?.pop;
      if(!validPop(pop)){
        status.textContent='Sem previsão aberta válida para conferir este horário.';return;
      }
      // Nunca usar o volume condicional do app como previsão incondicional.
      const med=wx&&!wx.cached ? wx.list.map(m=>valueAt(wx.models[m.id],'precipitation',0,p.t,'bucket')).filter(number):[];
      session.push({i,label,from:p.from,to:p.to,at:Date.now(),open:pop,
        openMedian:med.length?median(med):p.med,
        wnMedian:wn?.start===p.from ? wn.mm[2] : null,obs:null});
      status.textContent='Previsões separadas antes da hora avaliada. Volte após o intervalo para informar a medição.';
    } catch(_){
      if(task===pending) status.textContent='Não foi possível preparar a comparação.';
    } finally {
      if(task===pending){pending=null;refresh();}
    }
  }
  function score(rows){
    const ready=rows.filter(r=>r.at<r.from && r.to<=Date.now() && number(r.obs));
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
  function render(){
    const now=Date.now();
    session=session.filter(r=>now<r.at+24*HOUR);
    if(!session.length && !pending) version=null;
    $('#trial-clear').hidden=!session.length&&!pending;
    const old=new Map([...records.querySelectorAll('input')].map(e=>[e.dataset.id,e.value]));
    records.replaceChildren();
    for(const r of session){
      const line=document.createElement('div'), title=document.createElement('b'), label=document.createElement('label');
      const input=document.createElement('input');
      title.textContent=r.label+' · '+fmt(r.from)+' até '+fmt(r.to);
      const info=document.createElement('p');
      info.textContent='Conjunto aberto · '+pct(r.open)+' de chance de chuva. '+
        (number(r.wnMedian)?'WeatherNext 3 disponível para volume.':'Sem mediana do WeatherNext 3.');
      label.textContent=now<r.to?'Aguarde o fim do intervalo.':'Total medido nessa hora (mm)';
      input.type='number';input.min='0';input.max='500';input.step='any';input.inputMode='decimal';input.disabled=now<r.to;
      input.dataset.id=String(r.i);input.value=old.get(String(r.i))??r.obs??'';
      input.addEventListener('change',()=>{
        if(Date.now()<r.to || !session.includes(r)) return;
        r.obs=input.validity.valid && number(input.valueAsNumber)?input.valueAsNumber:null;
        if(input.value && r.obs==null) input.reportValidity();
        outcome.textContent=score(session);
      });
      label.append(input);line.append(title,info,label);records.append(line);
    }
    outcome.textContent=score(session);
  }
  start.addEventListener('click',collect); $('#trial-clear').addEventListener('click',clear);
  $('#conf-clear').addEventListener('click',clear);
  panel.addEventListener('toggle',()=>{if(panel.open)refresh();});
  window.addEventListener('pagehide',clear);
  window.addEventListener('storage',e=>{if(!e.key||e.key==='tnc-gkey')clear();});
  $('#gkey-clear')?.addEventListener('click',clear);
  $('#gkey-save')?.addEventListener('click',clear);
  setInterval(()=>{if(session.length||panel.open)refresh();},MIN);
  return {refresh,clear,score};
})();
