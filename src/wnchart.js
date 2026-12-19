/* Dois modos de leitura. A seleção do gráfico nunca muda S.trip, o mapa,
   os avisos ou o histórico. As coordenadas só saem no botão de consulta. */
const WNChart = (() => {
  const choice=$('#chart-choice'), main=$('#chart-main'), wn=$('#wn-chart-open');
  const primary=$('#chart-primary'), panel=$('#wn-chart-panel'), plot=$('#wn-plot');
  const one=$('#wn-chart-one'), route=$('#wn-chart-trip'), place=$('#wn-place');
  const note=$('#wn-chart-status'), info=$('#wn-chart-description'), run=$('#wn-run');
  const controls=$('#wn-chart-controls');
  const vars=[
    {name:'Chuva', unit:'mm', help:'Chuva acumulada em uma hora. Um milímetro equivale a um litro de água por metro quadrado. A chance de chover é desconhecida nesta consulta.'},
    {name:'Temperatura', unit:'°C', help:'Temperatura do ar na hora cheia mais próxima da passagem. A sensação térmica pode ser diferente.'},
    {name:'Vento', unit:'km/h', help:'Velocidade do vento a 10 metros do solo, na hora cheia mais próxima. As rajadas podem ser mais fortes.'}
  ];
  let context='', points=[], active=false, cursor=-1, request, expiry, result, metric=0, index=0;
  const amount=(v,unit)=>unit==='mm' && v>0 && v<.05 ? '< 0,1' : nf(v,1);
  const unitVal=(v,unit)=>Number.isFinite(v)?amount(v,unit)+' '+unit:'sem dado';
  const date=t=>new Date(t).toLocaleDateString('pt-BR',{day:'2-digit',month:'2-digit'});
  const where=p=>p.label || 'Km '+nf(p.km,1);
  function selection(list, size=20){
    return list.length<=size ? list : Array.from({length:size},(_,i)=>list[Math.round(i*(list.length-1)/(size-1))]);
  }
  function locations(){
    const {trip,route:r,from,to}=S;
    if(!r.google) return trip.pts.flatMap((p,i)=>p.past?[]:[{
      lat:S.samples[i].lat,lon:S.samples[i].lon,t:p.t,km:p.km,i,local:p.med,
      label:(i===0?'Partida':i===trip.pts.length-1?'Chegada':'') || ''
    }]);
    // Rota Google: apenas locais informados pelo próprio usuário. Os horários
    // estimados ficam no navegador. Não enviar a geometria da estrada.
    const sites=[{...from,label:'Partida',t:trip.dep,km:0}];
    (S.vias||[]).forEach((v,i)=>{
      const d=S.viaDist?.[i];
      if(!v.pass && Number.isFinite(d)) sites.push({...v,label:'Parada '+sites.length,km:d/1000,t:trip.dep+1000*trip.k*Traf.tAtDist(r,d)});
    });
    sites.push({...to,label:'Chegada',t:trip.arr,km:r.dist/1000});
    return sites.filter(p=>Number.isFinite(p.lat) && Number.isFinite(p.lon) && Number.isFinite(p.t));
  }
  function reset(){
    clearTimeout(expiry);
    request?.abort(); request=null; result=null;
    controls.hidden=false; plot.replaceChildren(); note.textContent=run.textContent='';
    place.disabled=one.disabled=route.disabled=false;
  }
  function show(useWN){
    active=!!useWN && !choice.hidden;
    main.setAttribute('aria-pressed',String(!active));
    wn.setAttribute('aria-pressed',String(active));
    primary.hidden=active; panel.hidden=!active;
    $('#layout').classList.toggle('view-wn',active);
    if(!active && S.trip && primary.clientWidth){ renderRuler(); renderModels(); }
    if(active && result && Date.now()>=result.until) expired();
  }
  function sync(){
    const trip=S.trip, p=trip?.pts[S.scrub];
    const enabled=p && !p.past && !S.demo && !Live.on() && S.route;
    // O trânsito pode deslocar uma passagem sem mudar partida, chegada ou ID.
    const current=enabled ? locations().filter(q=>Number.isFinite(q.lat) && Math.abs(q.lat)<=90 &&
      Number.isFinite(q.lon) && Math.abs(q.lon)<=180 && Number.isFinite(q.t)) : [];
    const key=current.length ? JSON.stringify([deviceZone(),S.routeId,trip.dep,trip.arr,trip.first,
      !!S.route.google,S.wx?.fetchedAt,current.map(q=>[q.i,q.t,q.lat,q.lon,q.km,q.local])]):'';
    if(key!==context){
      reset(); context=key; cursor=-1;
      points=current;
      choice.hidden=!points.length;
      show(false);
      if(!key) return;
      place.replaceChildren(...points.map((point,i)=>{
        const name=point.label ? point.label + (point.i==null?'':' · km '+nf(point.km,1)) : where(point);
        return new Option(name+' · '+date(point.t)+' '+hhmm(point.t),String(i));
      }));
      route.textContent=S.route.google?'Comparar locais':'Ver trajeto';
      route.hidden=points.length<2;
      info.textContent=S.route.google
        ? 'Por hora, veja o local escolhido. Para comparar, use partida, paradas e chegada. O traçado do Google não é enviado nesta consulta.'
        : 'Por hora, veja as três horas antes e depois da passagem. No trajeto, compare até 20 pontos nos horários em que você passa.';
    }
    if(!key) return;
    if(cursor!==S.scrub){
      cursor=S.scrub;
      const next=S.route.google ? points.reduce((best,x,i)=>Math.abs(x.km-p.km)<Math.abs(points[best].km-p.km)?i:best,0) : points.findIndex(q=>q.i===cursor);
      if(next>=0 && place.selectedIndex!==next){
        place.selectedIndex=next;
        if(request || result?.byHour) reset();
        else if(result){
          index=result.rows.reduce((best,r,i)=>Math.abs(r.point.km-p.km)<Math.abs(result.rows[best].point.km-p.km)?i:best,0);
          draw();
        }
      }
    }
    if(result && Date.now()>=result.until) expired();
  }
  function expired(){
    reset(); note.textContent='A consulta expirou. Consulte novamente para ver os gráficos.';
  }
  function describeRun(meta){
    const f=t=>date(t)+' às '+hhmm(t);
    const old=meta && Date.now()-meta.init>DAY;
    run.textContent=meta?'Último cálculo informado pelo serviço em '+f(meta.init)+', disponível em '+f(meta.avail)+'.':'O serviço não confirmou a hora do último cálculo.';
    note.textContent=old?'O último cálculo informado tem mais de 24 horas. Os dados podem estar desatualizados.':
      !meta?'O serviço não confirmou a hora do último cálculo.':'';
  }
  async function load(byHour){
    sync();
    if(!active || request || !points.length || place.selectedIndex<0) return;
    const selected=points[place.selectedIndex];
    const targets=byHour?[selected]:selection(points);
    if(!targets.includes(selected)){
      // Preservar os extremos e o local escolhido mesmo no limite de 20 pontos.
      const j=clamp(Math.round(place.selectedIndex*(targets.length-1)/(points.length-1)),1,targets.length-2);
      targets[j]=selected;
    }
    reset();
    const task=request=new AbortController(), started=context;
    note.textContent='Buscando os gráficos…';
    place.disabled=one.disabled=route.disabled=true;
    const meta=WeatherNext.runInfo(task.signal).catch(()=>null);
    try{
      const rows=await WeatherNext.query(targets,byHour,task.signal);
      if(task!==request) return;
      sync();
      if(task!==request || context!==started) return;
      const firstMetric=vars.findIndex((_,i)=>rows.some(row=>row.data?.series[i].some(Number.isFinite)));
      if(firstMetric<0){note.textContent='Sem dados para esse período. Confira outra hora ou volte à previsão da viagem.'; return;}
      const now=Date.now();
      const loaded=result={rows,byHour,at:now,until:now+30*MIN};
      expiry=setTimeout(expired,30*MIN);
      meta.then(m=>{ if(loaded===result) describeRun(m); });
      index=byHour?3:targets.indexOf(selected);
      metric=firstMetric; controls.hidden=true; note.textContent='';
      draw();
    }catch(err){
      if(task!==request) return;
      reset();
      note.textContent=err instanceof AppError ? err.message : 'WeatherNext 3 indisponível agora. Tente de novo ou volte à previsão da viagem.';
    }finally{
      if(task===request){
        request=null; place.disabled=one.disabled=route.disabled=false;
      }
    }
  }
  main.addEventListener('click',()=>show(false));
  wn.addEventListener('click',()=>{sync(); show(true);});
  one.addEventListener('click',()=>load(true)); route.addEventListener('click',()=>load(false));
  document.addEventListener('visibilitychange',()=>{ if(!document.hidden && (request || result)) sync(); });
  function stamp(row){
    return (metric ? Math.round : Math.floor)(row.time/HOUR)*HOUR;
  }
  function interval(t){
    const end=t+HOUR;
    const zone=new Date(t).getTimezoneOffset()!==new Date(end).getTimezoneOffset();
    return hhmm(t)+(zone?' '+utcLabel(t):'')+'–'+(date(t)!==date(end)?date(end)+' ':'')+
      hhmm(end)+(zone?' '+utcLabel(end):'');
  }
  function axisText(row){
    if(result.byHour) return hhmm(stamp(row));
    return S.route.google ? row.point.label : nf(row.point.km);
  }
  function graphic(rows, values){
    const nums=values.flat().filter(Number.isFinite);
    if(!nums.length) return '<p>Sem dados para esta medida.</p>';
    const high=Math.max(...nums), low=Math.min(...nums);
    const span=Math.max(metric===1?2:.2,high-(metric===1?low:0));
    const unit=10**Math.floor(Math.log10(span/3));
    const step=[1,2,2.5,5,10].map(x=>x*unit).find(x=>x>=span/3) || 10*unit;
    const min=metric===1 ? Math.floor((low-.2)/step)*step : 0;
    const max=Math.max(min+2*step,Math.ceil(high/step)*step);
    const y=v=>131-111*(v-min)/(max-min);
    const w=288/rows.length, x=i=>38+w*(i+.5);
    let svg='<svg viewBox="0 0 344 167" role="img" aria-label="'+vars[metric].name+' em '+vars[metric].unit+'. Valores na tabela abaixo.">';
    const tick=step<.1?2:step<1 || step%1?1:0;
    svg+='<rect x="'+(x(index)-w*.5)+'" y="9" width="'+w+'" height="129" fill="var(--focus)" fill-opacity=".09" rx="5"/>';
    for(let k=0;k<=Math.round((max-min)/step);k++){
      const v=min+k*step, top=y(v);
      svg+='<path stroke="var(--line)" d="M37 '+top+'H328"/><text x="31" y="'+(top+4)+'" text-anchor="end">'+nf(v,tick)+'</text>';
    }
    const gap=Math.ceil(rows.length/(S.route.google&&!result.byHour?3:5));
    values.forEach(([mean,lo,med,hi],i)=>{
      const cx=x(i), color=i===index?'var(--focus)':'var(--r2)';
      const bar=Math.min(22,w*.64);
      if(lo!=null && hi!=null){
        const height=Math.max(1.5,y(lo)-y(hi));
        svg+='<rect x="'+(cx-bar/2)+'" y="'+(y(hi)-(hi===lo ? .75 : 0))+'" width="'+bar+'" height="'+height+'" rx="2" fill="'+color+'" fill-opacity=".35"/>';
      }
      if(mean!=null){
        if(!metric && mean>0) svg+='<rect x="'+(cx-2)+'" y="'+y(mean)+'" width="4" height="'+(y(0)-y(mean))+'" fill="'+color+'"/>';
        if(metric && i>0 && result.byHour && values[i-1][0]!=null)
          svg+='<path d="M'+x(i-1)+' '+y(values[i-1][0])+' L'+cx+' '+y(mean)+'" stroke="var(--focus)" stroke-width="1.8"/>';
        svg+='<circle cx="'+cx+'" cy="'+y(mean)+'" r="'+(i===index?5:3.5)+'" fill="var(--focus)" stroke="var(--surface)" stroke-width="1"/>';
      }else svg+='<text x="'+cx+'" y="120" text-anchor="middle">×</text>';
      const last=rows.length-1;
      if(i===0 || i===last || (i%gap===0 && last-i>=gap*.8)){
        const anchor=i===0?'start':i===last?'end':'middle';
        svg+='<text x="'+(i===0?Math.max(29,cx-15):i===last?Math.min(339,cx+15):cx)+'" y="155" text-anchor="'+anchor+'">'+esc(axisText(rows[i]))+'</text>';
      }
      svg+='<rect data-index="'+i+'" x="'+(cx-w/2)+'" y="4" width="'+w+'" height="158" fill="transparent"/>';
    });
    return svg+'</svg>';
  }
  function draw(){
    const {rows,byHour}=result, row=rows[index];
    const values=rows.map(r=>r.data?.series[metric] || [null,null,null,null]);
    const v=vars[metric], [mean,low,,high]=values[index];
    const when=stamp(row), clock=metric?hhmm(when):interval(when);
    const count=values.filter(s=>s[0]!=null).length;
    const here=Journey.local(row.point,when);
    const at=where(row.point)+' · '+date(when)+' · '+clock+(here?.delta?(metric?' · hora local ':' · início local ')+Journey.formatLocal(here,true):'');
    const passage=date(row.point.t)+' às '+hhmm(row.point.t);
    const range=low==null || high==null ? 'Faixa indisponível.' :
      (low===high?'Os dois limites da faixa coincidem em '+unitVal(high,v.unit)+'.':'De '+amount(low,v.unit)+' a '+unitVal(high,v.unit)+' na faixa central.');
    const heading='Passagem prevista em '+passage;
    const extra=byHour?'Horas no fuso do aparelho':S.route.google?'Na hora de cada passagem':'Distância em km · uma coluna por local';
    const navLabel=byHour?'hora':'posição';
    const activeId=plot.contains(document.activeElement)?document.activeElement.id:'';
    const opened=plot.querySelector('.wn-table')?.open, help=plot.querySelector('.wn-help')?.open;
    plot.innerHTML='<div class="wn-top"><b>'+esc(heading)+'</b><button class="link" id="wn-change" type="button">Outra consulta</button></div>'+
      '<div class="wn-metrics" role="group" aria-label="O que mostrar no gráfico">'+
      vars.map(({name,unit},i)=>'<button type="button" id="wn-var-'+i+'" data-metric="'+i+'" aria-pressed="'+(metric===i)+'"'+
        (rows.some(r=>r.data?.series[i].some(Number.isFinite))?'':' disabled')+'>'+name+'<b>'+esc(unitVal(row.data?.series[i][0],unit))+'</b>'+
        '<span>'+(i?hhmm(Math.round(row.time/HOUR)*HOUR):interval(Math.floor(row.time/HOUR)*HOUR))+'</span></button>').join('')+'</div>'+
      '<div class="wn-nav"><button id="wn-prev" aria-label="Ver '+navLabel+' anterior" type="button" '+(!index?'disabled':'')+'>‹</button>'+
      '<div aria-live="polite"><b>'+esc(at)+'</b><span>'+esc(range)+'</span></div>'+
      '<button id="wn-next" aria-label="Ver próxima '+navLabel+'" type="button" '+(index===rows.length-1?'disabled':'')+'>›</button></div>'+
      graphic(rows,values)+'<p class="wn-axis">'+extra+'</p>'+
      '<p class="wn-key"><span>●</span> Média em '+v.unit+' &nbsp; <i></i> Faixa central'+(count<rows.length?' &nbsp; × Sem média':'')+'</p>'+
      '<p class="wn-explain">'+v.help+'</p>'+
      (metric===0 && mean===0?' <p class="wn-explain">Um valor arredondado para zero ainda permite chuva localizada.</p>':'')+
      (count<rows.length?'<p class="wn-gap">Média disponível em '+count+' de '+rows.length+' pontos. Uma lacuna indica falta de dados.</p>':'')+
      '<details class="wn-help" '+(help?'open':'')+'><summary>Como ler a faixa azul?</summary><p>O modelo calcula vários cenários. A faixa vai do percentil 10 ao 90 e mostra onde ficam os valores centrais. Quanto mais larga, mais os cenários diferem. Podem ocorrer valores fora dela.</p>'+
      '<p>A média considera todos os cenários disponíveis. A mediana é o valor do meio quando colocamos os cenários em ordem. A faixa mostra a variação entre cenários, sem garantir o resultado.</p>'+
      (metric===0?'<p>A quantidade vale para uma hora inteira em cada ponto. Vários trechos podem compartilhar a mesma hora. Evite somar os valores do caminho.</p>':'')+'</details>'+
      '<details class="wn-table" '+(opened?'open':'')+'><summary>Ver números e horários</summary><div><table><caption>'+v.name+' em '+v.unit+'</caption><thead><tr><th>Local</th><th>'+(metric?'Hora':'Início')+'</th><th>Média</th><th>P10</th><th>Mediana</th><th>P90</th></tr></thead><tbody>'+
      rows.map((r,i)=>'<tr'+(i===index?' class="selected"':'')+'><th>'+esc(where(r.point))+'</th><td>'+date(stamp(r))+' '+hhmm(stamp(r))+'</td>'+
        values[i].map(value=>'<td>'+(value==null?'—':esc(amount(value,v.unit)))+'</td>').join('')+'</tr>').join('')+
      '</tbody></table></div><p>O traço indica falta de dados. P10 e P90 são os limites da faixa azul.</p>'+
      (row.data?'<p>Às '+hhmm(row.data.at)+', a temperatura do ponto de orvalho é '+unitVal(row.data.dew,'°C')+' e a cobertura de nuvens é '+unitVal(row.data.clouds,'%')+'. O ponto de orvalho é a temperatura em que pode começar a condensação.</p>':'')+
      (!metric && row.passage && Number.isFinite(row.point.local)?'<p>No ponto e na hora da passagem, a mediana das previsões abertas detalhadas foi de '+unitVal(row.point.local,'mm')+'. Esse valor é uma referência separada.</p>':'')+'</details>'+
      '<p class="wn-when">Consulta às '+hhmm(result.at)+' · horários do aparelho</p>';
    if(activeId){
      const b=$('#'+activeId,plot);
      if(b) (b.disabled ? $(activeId==='wn-prev'?'#wn-next':'#wn-prev',plot) : b).focus({preventScroll:true});
    }
  }
  plot.addEventListener('click',e=>{
    if(!result) return;
    if(Date.now()>=result.until){ expired(); return; }
    const b=e.target.closest('[data-metric],[data-index],button');
    if(!b) return;
    if(b.id==='wn-change'){ reset(); place.focus({preventScroll:true}); return; }
    if(b.dataset.metric!=null) metric=+b.dataset.metric;
    else if(b.dataset.index!=null) index=+b.dataset.index;
    else if(b.id==='wn-prev' || b.id==='wn-next') index+=b.id==='wn-prev'?-1:1;
    index=clamp(index,0,result.rows.length-1);
    draw();
  });

  return {sync,show,selection};
})();
