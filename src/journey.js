/* O relógio do aparelho permanece a referência do planejamento. Os fusos
   estimados ao longo da estrada nunca são usados para deslocar os dados UTC. */
const Journey = (() => {
  const formatters = new Map();
  const regions = typeof Intl.DisplayNames === 'function' ? new Intl.DisplayNames('pt-BR',{type:'region'}) : null;
  function local(point,t){
    if(!Number.isFinite(t) || !Number.isFinite(point?.lat) || !Number.isFinite(point?.lon)) return null;
    try{
      const zone=tzlookup(point.lat,point.lon), code=zoneCountries[zone];
      if(!zone || zone.startsWith('Etc/')) return null;
      if(!formatters.has(zone)) formatters.set(zone,new Intl.DateTimeFormat('en-GB',{
        timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'
      }));
      const data=Object.fromEntries(formatters.get(zone).formatToParts(t).map(x=>[x.type,x.value]));
      const {year,month,day,hour,minute}=data;
      const east=Date.UTC(+year,+month-1,+day,+hour,+minute)/MIN-Math.floor(t/MIN);
      if(!Number.isFinite(east) || Math.abs(east)>14*60) return null;
      const delta=east+new Date(t).getTimezoneOffset();
      return {zone,code,country:code?(regions?.of(code)||code):'Região não identificada',delta,
        date:day+'/'+month,clock:hour+':'+minute,offset:utcLabel(t,east)};
    }catch(_){ return null; } // O navegador pode desconhecer uma zona mais recente que a sua base.
  }
  // Só os rótulos mudam. A previsão e as distâncias usam o instante UTC.
  // O relógio pode recuar meia hora (Lord Howe) ou uma hora (Nova York).
  function occurrence(t){
    if(new Date(t-DAY).getTimezoneOffset() === new Date(t+DAY).getTimezoneOffset()) return 0;
    const choices=localInstants(isoLocal(t),hhmm(t));
    return choices.length<2 ? 0 : choices.indexOf(Math.floor(t/MIN)*MIN)+1;
  }
  function axisTime(t){
    return hhmm(t)+(['','¹','²'][occurrence(t)] || '');
  }
  const repeatKey='Na hora repetida, ¹ indica a primeira vez e ² a segunda.';
  function deviceTime(t,reference,showOffset=false){
    const d=new Date(t);
    const day=Number.isFinite(reference) && isoLocal(reference)!==isoLocal(t)
      ? ' de '+pad2(d.getDate())+'/'+pad2(d.getMonth()+1) : '';
    return hhmm(t)+day+(showOffset || occurrence(t)?' ('+utcLabel(t)+')':'');
  }
  function arrival(t,now,destination){
    const device=deviceTime(t,now);
    if(!destination?.delta) return device+(destination?'':' no aparelho');
    return destination.clock+' de '+destination.date+' no destino ('+destination.offset+') · '+device+' no aparelho';
  }
  const rounded=t=>Math.round(t/MIN)*MIN;
  const names={sunrise:'Nascer do sol',sunset:'Pôr do sol',civilDawn:'Início da claridade',civilDusk:'Fim do crepúsculo civil'};
  const phase=sun=>sun?.phase==='day'?'Dia':sun?.phase==='civil'?(sun.rising?'Amanhecer':'Entardecer'):sun?'Noite':'Sem informação';
  function annotate(p,s,googleType){
    p.local=local(s,p.t);
    p.risks=p.risks.filter(r=>r.kind!=='glare');
    const sun=p.solar=Solar.at(s,p.t,p,googleType,S.extra?.relief,S.route);
    if(!sun) return;
    p.twilight=sun.phase==='civil';
    p.night=sun.night && !p.twilight;
    p.glare=sun.glare;
    if(sun.glare) p.risks.push({kind:'glare',level:1,label:'Sol baixo de frente, possível ofuscamento',
      source:'posição do Sol e céu previsto',i:p.i,t:p.t,from:p.t-p.w*500,to:p.t+p.w*500});
  }
  // Interpolar também o trecho que separa a posição GPS da próxima amostra.
  function plan(trip){
    const first=trip.first||0, a=trip.pts[first];
    let samples=S.samples, pts=trip.pts, shift=0;
    if(!a) return;
    const d=S.liveDistance;
    if(Number.isFinite(d) && d>=0 && d<samples[first].dist && S.route?.cumDist){
      const q=pointAtDist(S.route,d), t=Traf.tAtDist(S.route,d);
      samples=[{...q,t,dist:d},...samples.slice(first)];
      pts=[{t:trip.dep+t*1000*trip.k},...pts.slice(first)];
      shift=first-1;
    }
    const start=pts===trip.pts ? first : 0;
    const events=Solar.transitions(samples,pts,start,S.route).filter(e=>names[e.kind]);
    for(const e of events){
      e.i=clamp(e.i+shift,first,trip.pts.length-1);
      e.local=local(e,rounded(e.t));
    }
    const split=[pts[start].t,...events.map(e=>e.t),trip.arr], spans=[];
    for(let j=1;j<split.length;j++){
      const from=split[j-1], to=split[j], t=(from+to)/2;
      if(to<=from) continue;
      const q=pointAt(S.route,(t-trip.dep)/1000/trip.k);
      const sun=Solar.position(q.lat,q.lon,t);
      spans.push({from,to,key:!sun?'unknown':sun.phase==='civil'?'civil':sun.night?'night':'day'});
    }
    trip.sun={events,spans};
  }
  function mapParts(trip){
    const colors={unknown:'--none',day:'--dry',civil:'--a1',night:'--nightc'};
    const spans=trip.sun.spans.slice();
    if(!spans.length) return null;
    if(spans[0].from>trip.dep) spans.unshift({from:trip.dep,to:spans[0].from,key:'unknown'});
    const elapsed=t=>clamp((t-trip.dep)/1000/trip.k,0,S.route.dur);
    return spans.map(({from,to,key})=>({coords:sliceRoute(S.route,elapsed(from),elapsed(to)),color:cssVar(colors[key])}));
  }
  function brief(trip,notes,alerts){
    const ahead=trip.pts.slice(trip.first), last=ahead.at(-1);
    const {events,spans}=trip.sun;
    const across=ahead.find(p=>p.local?.delta);
    if(across){
      const here=last.local?.delta ? last : across;
      notes.push({ic:'clock',warning:true,html:esc('Horários do aparelho. '+(here===last?'Chegada':'Passagem no km '+nf(here.km))+' às '+deviceTime(here.t,trip.dep)+' no aparelho e às '+here.local.clock+' de '+here.local.date+' no local ('+here.local.offset+').')});
    }
    const keyEvent=events.find(e=>e.kind==='sunrise'||e.kind==='sunset')||events[0];
    if(keyEvent){
      const e=keyEvent;
      alerts.push({ic:e.kind==='sunrise'||e.kind==='civilDawn'?'sun':'moon',i:e.i,
        text:names[e.kind]+' por volta de '+deviceTime(rounded(e.t),trip.dep),location:'Perto do km '+nf(e.km,1),at:e.t});
    } else if(spans.length && spans.every(s=>s.key==='night')){
      notes.push({ic:'moon',html:'Todo o trecho à frente é à noite.'});
    } else if(spans.length && spans.every(s=>s.key==='civil')){
      notes.push({ic:'moon',html:'Trajeto durante o crepúsculo, com luz natural reduzida.'});
    }
  }
  const formatLocal=(l,showDate=false)=>l ? (showDate?l.date+' · ':'')+l.clock+' ('+l.offset+')' : 'fuso indisponível';
  function daylight(q,t){
    // Perto da meia-noite o dia solar médio pode pertencer à véspera
    // ou ao dia seguinte no calendário civil. Usar o meio do dia local.
    const today=local(q,t);
    const [h,m]=today?today.clock.split(':').map(Number):[12,0];
    const d=Solar.day(q.lat,q.lon,t+((12-h)*60-m)*MIN);
    if(!d) return '';
    if(d.polar) return d.polar==='day'?'Sol acima do horizonte o dia todo':'Sol abaixo do horizonte o dia todo';
    const labels={civilDawn:'primeira luz',sunrise:'nascer',sunset:'pôr do sol',civilDusk:'fim do crepúsculo'};
    return d.events.filter(e=>labels[e.kind]).map(e=>{
      const l=local(q,rounded(e.t));
      return labels[e.kind]+' '+(l?(today?.date===l.date?'':l.date+' ')+l.clock:hhmm(e.t)+' no aparelho');
    }).join(' · ');
  }
  function pointInfo(p,s,facts){
    if(p.past) return;
    const l=p.local;
    if(l?.delta) facts.unshift(['Hora local',formatLocal(l,true)+' · '+l.country]);
    if(p.solar){
      const sun=p.solar;
      facts.push(['Claridade',phase(sun)+' · '+daylight(s,p.t)]);
      if(sun.shade) facts.push(['Relevo','Possível sombra na direção do Sol. Só foi verificada a faixa amostrada da estrada. Ainda pode haver ofuscamento.']);
      else if(sun.aligned && !sun.glare && !s.roadInfo?.tunnel) facts.push(['Sol','Baixo na direção da via. A visibilidade do Sol depende das condições do céu.']);
    }
    if(!l?.delta) facts.push(['Hora local',l?formatLocal(l,true)+' · '+l.country:'Fuso não confirmado. Veja a hora do aparelho.']);
  }
  function render(trip){
    const box=$('#sun-times'), cover=$('#route-coverage'), pts=trip.pts.slice(trip.first);
    const blocks=[], groups=new Map();
    for(const p of pts){
      const l=p.local, code=l?.code||'?';
      if(!groups.has(code)) groups.set(code,[]);
      groups.get(code).push(p);
      if(!blocks.length || l?.zone!==blocks.at(-1).local?.zone || l?.offset!==blocks.at(-1).local?.offset) blocks.push(p);
    }
    if(pts.length>1 && blocks.at(-1)!==pts.at(-1)) blocks.push(pts.at(-1));
    const entries=blocks.map(p=>({p,i:p.i,t:p.t,name:p===pts[0]?(trip.first?'Trecho atual':'Partida'):p===pts.at(-1)?'Chegada':'Mudança de fuso estimada',km:p.km,local:p.local}));
    const lines=[...entries,...trip.sun.events].sort((a,b)=>a.t-b.t);
    box.innerHTML=lines.map(e=>{
      const l=e.local;
      const info=e.p?daylight(S.samples[e.i],e.t):'';
      return '<div class="sun-stop"><b>'+esc(e.name||names[e.kind])+' · km '+nf(e.km,1)+'</b><span>'+
        esc(deviceTime(e.p?e.t:rounded(e.t),trip.dep)+' no aparelho'+(l?.delta?' · '+formatLocal(l,true)+' no local':''))+'</span>'+
        (e.p?'<small>'+esc(l?l.country+' · '+l.zone.replace(/_/g,' ')+' · '+l.offset:'Fuso local não confirmado')+'</small>':'')+
        (info?'<small>'+esc((l?'Hora local · ':'')+info)+'</small>':'')+'</div>';
    }).join('');
    if(S.demo){cover.innerHTML='<p>O exemplo usa dados meteorológicos simulados.</p>';return;}
    const coverage=[];
    for(const group of groups.values()){
      const count=f=>group.filter(f).length;
      const how=n=>n===group.length?'todos os pontos':!n?'nenhum ponto':n+' de '+group.length+' pontos';
      const sources=[];
      const g=count(p=>p.src==='g'), m=count(p=>p.src==='app');
      if(g) sources.push('Google em '+how(g));
      if(m) sources.push('Open-Meteo em '+how(m));
      const partial=count(p=>p.partial);
      const glm=count(p=>Lightning.inBounds?.(S.samples[p.i].lat,S.samples[p.i].lon));
      const area=!glm?'fora da área monitorada':glm===group.length?'dentro da área monitorada':'cobertura geográfica parcial';
      coverage.push('<p><b>'+esc(group[0].local?.country||'Região não identificada')+'</b> · '+
        esc((sources.join(' e ')||'sem previsão de precipitação')+(partial?'. Dados parciais em '+how(partial):'')+'. Raios · '+(Prefs.get().lightning===false?'consulta desligada':area)+'.')+'</p>');
    }
    cover.innerHTML=coverage.join('')+'<p>Países estimados pelos fusos das amostras. O radar depende da região. Para raios e visibilidade, confira se há boletim recente e estação próxima. Falta de observação não indica tempo seguro.</p>';
  }
  return {local,phase,plan,annotate,brief,render,pointInfo,mapParts,formatLocal,daylight,
    occurrence,axisTime,repeatKey,deviceTime,arrival};
})();
