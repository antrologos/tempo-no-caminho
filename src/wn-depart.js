/* Desloca todos os horários de passagem juntos, sem repetir consultas.
   A faixa do máximo usa os dois máximos, mesmo se vierem de pontos
   distintos. Não estima a probabilidade de chuva na viagem inteira. */
const WNDepart = (() => {
  let previous, selected=3, timer;
  function compare(all,k,threshold){
    const dep=all[0].point.t+(k-3)*HOUR;
    let low=0, high=0, bands=0, means=0, peak=null;
    for(const {point,hours} of all){
      const row=hours?.[k], range=row?.data?.ranges?.[threshold], mm=row?.data?.mm?.[0];
      if(range){
        low=Math.max(low,range[0]);
        high=Math.max(high,range[1]);
        bands++;
      }
      if(Number.isFinite(mm)){
        if(!peak || mm>peak.mm) peak={mm,km:point.km,time:row.time};
        means++;
      }
    }
    const chance=bands ? low+'–'+high+'%' : 'Sem faixa';
    const amount=!peak ? 'Sem estimativa de volume.' : peak.mm===0 ? 'Média de 0 mm em todos os pontos com dados.' :
      'A maior média horária de precipitação é de '+(peak.mm<.1?'menos de 0,1':nf(peak.mm,1))+' mm no km '+nf(peak.km,1)+
      ' (passagem em '+dayLabel(peak.time)+' às '+hhmm(peak.time)+').';
    const partial=bands<all.length || means<all.length;
    const coverage=partial ? ' Dados parciais. Chance em '+bands+' de '+all.length+' pontos e volume em '+means+' de '+all.length+'.' : '';
    const label=dayLabel(dep)+' · '+hhmm(dep)+' '+utcLabel(dep)+(k===3?' · saída planejada':'');
    return {dep,low,high,bands,means,chance,partial,label,detail:amount+coverage};
  }
  function render(all,threshold=0){
    clearTimeout(timer);
    const el=$('#wn-depart');
    if(previous!==all) selected=3;
    previous=all;
    if(!all?.length){
      el.hidden=true;
      el.replaceChildren();
      return;
    }
    const slots=Array.from({length:7},(_,k)=>compare(all,k,threshold));
    const now=Date.now(), differentDays=isoLocal(slots[0].dep)!==isoLocal(slots[6].dep);
    const changeZone=utcLabel(slots[0].dep)!==utcLabel(slots[6].dep);
    const isPast=k=>k!==3 && slots[k].dep<now;
    if(isPast(selected)) selected=3;
    const rows=slots.map((s,k)=>{
      const past=isPast(k), disabled=past || (!s.bands && !s.means && k!==3);
      const date=differentDays ? isoLocal(s.dep).slice(5).split('-').reverse().join('/')+' ' : '';
      const zone=changeZone ? '<small>'+utcLabel(s.dep)+'</small>' : '';
      const value=past?'Passou':!s.bands && !s.means?'Sem dados':s.chance+(s.partial?' *':'');
      const aria=s.label+'. '+(past?'Horário passado.':s.chance+'. '+s.detail);
      return '<button type="button" data-slot="'+k+'" aria-pressed="'+(k===selected)+'" aria-label="'+esc(aria)+'"'+(disabled?' disabled':'')+'>'+
        '<span>'+date+hhmm(s.dep)+zone+'</span><span class="wnd-track">'+
        (!past && s.bands?'<i style="left:'+s.low+'%;width:'+(s.high-s.low)+'%"></i>':'')+
        '</span><span>'+value+'</span></button>';
    }).join('');
    el.innerHTML='<h3>E se eu sair em outro horário?</h3>'+
      '<p class="lede">WeatherNext 3 · Em cada saída, veja a maior chance de chuva entre os pontos da rota. As barras mostram as faixas estimadas, de 0 a 100%.</p>'+
      '<div class="wnd-rows">'+rows+'</div><p class="wnd-detail" aria-live="polite"></p>'+
      '<p class="cap">'+(slots.some((s,k)=>!isPast(k) && s.partial && (s.bands || s.means))?'* Dados parciais. ':'')+
      'Toque para comparar sem mudar a saída. A duração dos trechos é a mesma, sem recalcular o trânsito.</p>';
    const buttons=el.querySelectorAll('button'), detail=el.querySelector('.wnd-detail');
    function show(k){
      selected=k;
      buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===k)));
      const s=slots[k];
      detail.textContent=s.label+' · '+s.chance+'. '+s.detail;
    }
    buttons.forEach((b,k)=>b.onclick=()=>{
      if(k!==3 && slots[k].dep<Date.now()) render(all,threshold);
      else show(k);
    });
    show(selected);
    el.hidden=false;
    const next=slots.find((s,k)=>k!==3 && !isPast(k));
    if(next) timer=setTimeout(()=>render(all,threshold),Math.min(DAY,next.dep-now+1));
  }
  return {render};
})();
