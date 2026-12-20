/* O cenário experimental pertence à visualização. A viagem usada para o GPS,
   o diário e os alertas permanece independente. */
const WNChart = (() => {
  const choice=$('#chart-choice'), main=$('#chart-main'), wn=$('#wn-chart-open');
  const primary=$('#chart-primary'), panel=$('#wn-chart-panel'), plot=$('#wn-plot');
  const one=$('#wn-chart-one'), route=$('#wn-chart-trip');
  const note=$('#wn-chart-status'), retry=$('#wn-retry'), run=$('#wn-run');
  const controls=$('#wn-chart-controls'), back=$('#wn-map-back');
  const vars=[
    {name:'Volume médio',unit:'mm',help:'A média inclui as previsões sem chuva. Um milímetro em uma hora equivale a um litro de água por metro quadrado nesse período.'},
    {name:'Temperatura',unit:'°C',help:'Temperatura do ar na hora cheia mais próxima da passagem. A sensação térmica pode ser diferente.'},
    {name:'Vento',unit:'km/h',help:'Velocidade do vento a 10 metros do solo, na hora cheia mais próxima. As rajadas podem ser mais fortes.'},
    {name:'Chance',unit:'%',help:'A faixa indica a probabilidade de chover naquele lugar e horário. O serviço não fornece uma porcentagem exata.'}
  ];
  let context='', points=[], active=false, cursor=-1, request, expiry, result, view, metric=0, index=0, previousLayer;
  // A mesma referência de chuva da previsão aberta. Só o gráfico
  // complementar permite examinar separadamente as intensidades.
  const levels=['Chuva','Moderada ou mais','Forte ou mais'];
  let detailLevel=0;
  const amount=(v,unit)=>unit==='mm' ? amountText(v,true) : nf(v,1);
  const unitVal=(v,unit)=>Number.isFinite(v)?amount(v,unit)+' '+unit:'sem dado';
  const date=t=>new Date(t).toLocaleDateString('pt-BR',{day:'2-digit',month:'2-digit'});
  const where=p=>p.label || 'Km '+nf(p.km,1);
  const band=(data,level=0)=>data?.ranges[level];
  const chance=(data,level=0)=>band(data,level)?band(data,level).join('–')+'%':'sem estimativa';
  function summary(p){
    const range=band(p.data);
    if(!range) return p.amt==null?'Chance e volume indisponíveis':'Chance indisponível';
    const [lo,hi]=range;
    const text=lo===0?'Até '+hi+'%':hi===100?'Pelo menos '+lo+'%':lo+'–'+hi+'%';
    return text+' de chance de '+precipName(p);
  }
  const volume=p=>p.amt==null?'sem média':'média de '+unitVal(p.amt,'mm')+' em 1 h ('+rainIntensity(p).toLowerCase()+')';
  function locations(){
    return S.trip.pts.flatMap((p,i)=>p.past?[]:[{
      lat:S.samples[i].lat,lon:S.samples[i].lon,t:p.t,km:p.km,i,
      label:i===0?'Partida':i===S.trip.pts.length-1?'Chegada':''
    }]);
  }
  function buildView(rows){
    const {dep,arr,k,first,sun}=S.trip;
    const byPoint=new Map(rows.map(r=>[r.point.i,r.data]));
    const pts=S.trip.pts.map(({i,t,km,w,past})=>{
      const data=byPoint.get(i) || null, amt=data?.mm[0]??null, speed=data?.series[2][0]??null;
      const from=passStart(t), solid=data?.snow>0;
      const p={wn:true,i,t,km,w,past,data,amt,from,to:from+HOUR,pop:null,klass:catOf(amt)>0?3:0,
        partial:amt==null || !band(data),risks:[],solid,snow:solid,
        speed,windPeak:speed,speedSource:'WeatherNext 3',temp:data?.series[1][0]??null,
        sky:data?.clouds==null?null:data.clouds<15?0:data.clouds<40?1:data.clouds<80?2:3};
      Journey.annotate(p,S.samples[i],null);
      return p;
    });
    const total=points.length, known=pts.filter(p=>!p.past && !p.partial).length;
    return {dep,arr,k,first,sun,wn:true,pts,episodes:[],solid:pts.some(p=>p.solid),coverage:{total,known,partial:known<total}};
  }
  function verdict(trip){
    const ahead=trip.pts.filter(p=>!p.past);
    const peak=ahead.reduce((a,p)=>p.amt!=null && (!a || p.amt>a.amt)?p:a,null);
    const temps=ahead.map(p=>p.temp).filter(Number.isFinite), winds=ahead.map(p=>p.speed).filter(Number.isFinite);
    const {known,total}=trip.coverage;
    // Escolher um ponto real, sem combinar os extremos de duas faixas diferentes.
    const best=ahead.reduce((a,p)=>{
      const b=band(p.data), prev=band(a?.data);
      return b && (!prev || b[0]>prev[0] || (b[0]===prev[0] && b[1]>prev[1])) ? p : a;
    },null);
    const same=best && ahead.every(p=>chance(p.data)===chance(best.data));
    $('#v-head').textContent=!result?(request?'Consultando o WeatherNext 3…':'WeatherNext 3 indisponível'):
      !best?'Chance de chuva indisponível':summary(best)+(same?' em cada trecho.':' '+perto(trip.pts,best.i)+', '+passageText(best.t)+'.');
    $('#v-sub').textContent=peak?(peak.amt===0?'O volume médio é zero nos pontos com dados. Ainda pode chover.':
      'A maior média é de '+unitVal(peak.amt,'mm')+' '+perto(trip.pts,peak.i)+', '+intervalText(peak.from,peak.to)+' ('+rainIntensity(peak).toLowerCase()+'). A média inclui os cenários sem chuva.'):note.textContent;
    const chips=[];
    if(temps.length) chips.push([Math.round(Math.min(...temps))+' a '+Math.round(Math.max(...temps))+' °C','Temperatura']);
    if(winds.length) chips.push([Math.round(Math.max(...winds))+' km/h','Maior vento médio']);
    chips.push([known+' de '+total,'Volume e chance']);
    $('#v-chips').innerHTML=chips.map(([v,l])=>'<div class="chipstat"><b>'+v+'</b><span>'+l+'</span></div>').join('');
    $('#v-alerts').replaceChildren();
    $('#v-notes').replaceChildren();
    $('#v-details').replaceChildren();
    $('#v-warnings').innerHTML='<li><span>WeatherNext 3 experimental. Para ver os avisos, volte à previsão da viagem. Ao iniciar o GPS, a troca é automática.</span></li>';
    $('#v-credit').textContent='WeatherNext 3 · Google DeepMind via Open-Meteo · © 2024-6 Google LLC';
    $('#v-facts').textContent=nf(S.route.dist/1000,1)+' km · '+date(trip.dep)+' '+Journey.deviceTime(trip.dep)+
      '–'+Journey.deviceTime(trip.arr,trip.dep)+' no aparelho.'+
      (trip.pts.at(-1)?.local?.delta?' Chegada no destino · '+Journey.formatLocal(trip.pts.at(-1).local,true)+'.':'');
    Journey.render(trip);
    $('#route-coverage').textContent=known+' de '+total+' pontos com volume e faixa de chance. Os trechos sem dados permanecem sem previsão.';
    $('#v-sources').textContent='Cada ponto usa a previsão regional para a hora de passagem. A faixa de chance é estimada a partir dos percentis de precipitação. Esta consulta não informa trovoadas, visibilidade ou rajadas.';
    $$('.google-credit').forEach(el=>{el.hidden=true;});
  }
  function reset(){
    clearTimeout(expiry);
    request?.abort(); request=null; result=null; view=null;
    plot.replaceChildren(); note.textContent=run.textContent='';
    retry.hidden=true; metric=0; index=0; detailLevel=0;
  }
  function layout(){
    main.setAttribute('aria-pressed',String(!active));
    wn.setAttribute('aria-pressed',String(active));
    primary.hidden=active && !result;
    back.hidden=panel.hidden=$('#wn-summary').hidden=!active;
    controls.hidden=!result;
    $('#layout').classList.toggle('view-wn',active);
    WNDepart.render(active?result?.all:null);
  }
  function repaint(){
    if(!S.trip || S.editing || S.draft) return;
    renderLayers(); renderLegend(); renderTexts(); renderModels(); Live.render(); MapCtl.paint();
  }
  function leave(){
    active=false;
    if(previousLayer && S.route) S.layer=previousLayer;
    previousLayer=null;
    if(request) reset();
    layout();
  }
  function show(useWN){
    sync();
    if(!useWN){
      if(active){ leave(); repaint(); }
      return;
    }
    if(choice.hidden || active) return;
    active=true; previousLayer=S.layer; S.layer='chuva';
    if(result){ select(false); layout(); repaint(); }
    else load();
  }
  function sync(){
    const trip=S.trip;
    const enabled=trip && S.route && !S.demo && !S.draft && !S.editing && !Live.on();
    const current=enabled?locations():[];
    const key=current.length?JSON.stringify([deviceZone(),S.routeId,trip.dep,trip.arr,trip.first,
      !!S.route.google,current.map(q=>[q.i,q.t,q.lat,q.lon,q.km])]):'';
    if(key!==context){
      const restore=active;
      reset(); context=key; points=current; cursor=-1;
      choice.hidden=!points.length;
      if(restore){ leave(); queueMicrotask(repaint); }
    }
    if(!key) return;
    if(result && Date.now()>=result.until){ expired(); return; }
    if(cursor!==S.scrub){
      cursor=S.scrub;
      if(active && result) select(result.byHour);
    }
  }
  function expired(){
    reset();
    if(!active){
      document.querySelector('#readout .compare-hour')?.remove();
      return;
    }
    if(!document.hidden){ load(); return; }
    view=buildView([]); layout(); repaint();
  }
  function status(){
    const {known,total,partial}=view.coverage;
    const meta=result.meta, old=meta && Date.now()-meta.init>DAY;
    const f=t=>date(t)+' às '+Journey.deviceTime(t);
    run.textContent=meta?'Último cálculo informado em '+f(meta.init)+', disponível em '+f(meta.avail)+'.':'O serviço não confirmou a hora do último cálculo.';
    note.textContent='Experimental · '+known+' de '+total+' pontos com volume e chance'+
      (old?' · cálculo desatualizado, há mais de 24 h':meta===null?' · cálculo sem horário confirmado':'');
    retry.hidden=!partial || !!request;
  }
  async function load(){
    if(!active || request || !points.length) return;
    reset();
    const task=request=new AbortController();
    view=buildView([]);
    note.textContent='Buscando o trajeto inteiro…';
    layout(); repaint();
    const meta=WeatherNext.runInfo(task.signal).catch(()=>null);
    function present(rows){
      const byHour=result?.byHour, now=Date.now();
      result={all:rows,at:now,until:now+30*MIN};
      view=buildView(rows);
      select(!!byHour);
    }
    try{
      const rows=await WeatherNext.route(points,task.signal,(n,total,wait)=>{
        if(task!==request) return;
        note.textContent='Consultando '+n+' de '+total+' pontos…'+(wait?' Pausa de '+Math.ceil(wait/1000)+' s pelo limite de consultas.':'');
      },partial=>{
        if(task!==request || !partial.some(r=>r.data)) return;
        // Se o limite por minuto exigir uma pausa, já mostrar os trechos recebidos.
        present(partial); layout(); repaint();
      });
      if(task!==request) return;
      sync();
      if(task!==request) return;
      if(!rows.some(r=>r.hours.some(h=>h.data))){
        note.textContent='Sem dados para esse período. Confira outra hora ou volte à previsão da viagem.';
        retry.hidden=false; return;
      }
      present(rows);
      const loaded=result;
      expiry=setTimeout(expired,30*MIN);
      meta.then(m=>{ if(loaded===result){ loaded.meta=m; status(); } });
    }catch(err){
      if(task!==request) return;
      note.textContent='WeatherNext 3 indisponível. '+(err instanceof AppError?err.message:'Tente novamente ou volte à previsão da viagem.');
      retry.hidden=false;
    }finally{
      if(task===request){ request=null; if(result) status(); layout(); repaint(); }
    }
  }
  function select(byHour){
    if(!result) return;
    const i=Math.max(0,result.all.findIndex(r=>r.point.i===S.scrub));
    result.rows=byHour?result.all[i].hours:result.all;
    result.byHour=byHour; index=byHour?3:i;
    one.setAttribute('aria-pressed',String(byHour)); route.setAttribute('aria-pressed',String(!byHour));
    draw();
  }
  main.addEventListener('click',()=>show(false));
  back.addEventListener('click',()=>show(false));
  wn.addEventListener('click',()=>show(true));
  retry.addEventListener('click',load);
  one.addEventListener('click',()=>select(true));
  route.addEventListener('click',()=>select(false));
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden) return;
    sync();
    if(active && !result && !request && retry.hidden) load();
  });
  function stamp(row){
    return (metric===1 || metric===2 ? Math.round : Math.floor)(row.time/HOUR)*HOUR;
  }
  function interval(t){
    const end=t+HOUR;
    const zone=new Date(t).getTimezoneOffset()!==new Date(end).getTimezoneOffset();
    return Journey.deviceTime(t,null,zone)+'–'+(date(t)!==date(end)?date(end)+' ':'')+
      Journey.deviceTime(end,null,zone);
  }
  function axisText(row){
    if(result.byHour) return Journey.axisTime(stamp(row));
    return nf(row.point.km);
  }
  function graphic(rows, values){
    const nums=values.flat().filter(Number.isFinite);
    if(!nums.length) return '<p>Sem dados para esta medida.</p>';
    const high=metric===3?100:Math.max(...nums), low=Math.min(...nums);
    const span=Math.max(metric===1?2:.2,high-(metric===1?low:0));
    const unit=10**Math.floor(Math.log10(span/3));
    const step=metric===3?25:[1,2,2.5,5,10].map(x=>x*unit).find(x=>x>=span/3) || 10*unit;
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
    const gap=Math.ceil(rows.length/5);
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
      }else if(metric!==3 || lo==null) svg+='<text x="'+cx+'" y="120" text-anchor="middle">×</text>';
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
    const hasLevel=k=>rows.some(r=>band(r.data,k));
    if(!hasLevel(detailLevel)) detailLevel=Math.max(0,levels.findIndex((_,k)=>hasLevel(k)));
    const available=i=>i===3?hasLevel(detailLevel):rows.some(r=>r.data?.series[i].some(Number.isFinite));
    if(!available(metric)){
      const next=vars.findIndex((_,i)=>available(i));
      if(next>=0) metric=next;
    }
    const chanceMode=metric===3, instant=metric===1 || metric===2;
    const values=rows.map(r=>chanceMode?[null,band(r.data,detailLevel)?.[0],null,band(r.data,detailLevel)?.[1]]:r.data?.series[metric] || [null,null,null,null]);
    const v=vars[metric], [mean,low,,high]=values[index];
    const when=stamp(row), clock=instant?Journey.deviceTime(when):interval(when);
    const count=values.filter(s=>s[chanceMode?1:0]!=null).length;
    const here=Journey.local(row.point,when);
    const at=where(row.point)+' · '+date(when)+' · '+clock+(here?.delta?(instant?' · hora local ':' · início local ')+Journey.formatLocal(here,true):'');
    const passLocal=Journey.local(row.point,row.point.t);
    const passage=date(row.point.t)+' às '+Journey.deviceTime(row.point.t)+
      (passLocal?.delta?' no aparelho · '+Journey.formatLocal(passLocal,true)+' no local':'');
    const range=chanceMode?levels[detailLevel]+' · '+chance(row.data,detailLevel):low==null || high==null ? 'Faixa indisponível.' :
      (low===high?'Os dois limites da faixa coincidem em '+unitVal(high,v.unit)+'.':'De '+amount(low,v.unit)+' a '+unitVal(high,v.unit)+' na faixa central.');
    const heading='Passagem prevista em '+passage;
    const strength=metric===0 && mean!=null?rainIntensity({amt:mean,wn:true,solid:row.data.snow>0})+' · ':'';
    const extra=byHour?'Horas no fuso do aparelho'+
      (rows.some(r=>Journey.occurrence(stamp(r)))?' · '+Journey.repeatKey:''):'Distância em km · uma coluna por ponto';
    const navLabel=byHour?'hora':'posição';
    const activeId=plot.contains(document.activeElement)?document.activeElement.id:'';
    const opened=plot.querySelector('.wn-table')?.open, help=plot.querySelector('.wn-help')?.open;
    plot.innerHTML='<div class="wn-top"><b>'+esc(heading)+'</b></div>'+
      '<div class="wn-metrics" role="group" aria-label="O que mostrar no gráfico">'+
      vars.map(({name,unit},i)=>'<button type="button" id="wn-var-'+i+'" data-metric="'+i+'" aria-pressed="'+(metric===i)+'"'+
        (available(i)?'':' disabled')+'>'+(i===3 && metric===3 && detailLevel?levels[detailLevel]:name)+'<b>'+esc(i===3?chance(row.data,metric===3?detailLevel:0):unitVal(row.data?.series[i][0],unit))+'</b>'+
        '<span>'+(i===1 || i===2?Journey.deviceTime(Math.round(row.time/HOUR)*HOUR,row.point.t):interval(Math.floor(row.time/HOUR)*HOUR))+'</span></button>').join('')+'</div>'+
      (chanceMode?'<div class="wn-intensities" role="group" aria-label="Intensidade da chuva no gráfico de detalhes">'+
        levels.map((label,k)=>'<button type="button" id="wn-level-'+k+'" data-level="'+k+'" aria-pressed="'+(detailLevel===k)+'"'+
          (hasLevel(k)?'':' disabled')+'>'+label+'</button>').join('')+'</div>':'')+
      '<div class="wn-nav"><button id="wn-prev" aria-label="Ver '+navLabel+' anterior" type="button" '+(!index?'disabled':'')+'>‹</button>'+
      '<div aria-live="polite"><b>'+esc(at)+'</b><span>'+esc(strength+range)+'</span></div>'+
      '<button id="wn-next" aria-label="Ver próxima '+navLabel+'" type="button" '+(index===rows.length-1?'disabled':'')+'>›</button></div>'+
      graphic(rows,values)+'<p class="wn-axis">'+extra+'</p>'+
      (chanceMode?'<p class="wn-key"><i></i> Faixa de chance estimada'+(count<rows.length?' · × Sem faixa':'')+'</p>':
      '<p class="wn-key"><span>●</span> Média em '+v.unit+' &nbsp; <i></i> Faixa central'+(count<rows.length?' &nbsp; × Sem média':'')+'</p>')+
      '<p class="wn-explain">'+v.help+(chanceMode?' Aqui contamos a partir de '+['0,2','2','6'][detailLevel]+' mm em uma hora.':'')+'</p>'+
      (metric===0 && mean===0?' <p class="wn-explain">Um valor arredondado para zero ainda permite chuva localizada.</p>':'')+
      (count<rows.length?'<p class="wn-gap">Dados em '+count+' de '+rows.length+(byHour?' horas.':' pontos.')+' Uma lacuna indica falta de dados.</p>':'')+
      (chanceMode?'':'<details class="wn-help" '+(help?'open':'')+'><summary>Como ler a faixa azul?</summary><p>O modelo calcula vários cenários. A faixa vai do percentil 10 ao 90 e mostra onde ficam os valores centrais. Quanto mais larga, mais os cenários diferem. Podem ocorrer valores fora dela.</p>'+
      '<p>A média considera todos os cenários disponíveis. A mediana é o valor do meio quando colocamos os cenários em ordem. A faixa mostra a variação entre cenários, sem garantir o resultado.</p>'+
      (metric===0?'<p>A quantidade vale para uma hora inteira em cada ponto. Vários trechos podem compartilhar a mesma hora. Evite somar os valores do caminho.</p>':'')+'</details>')+
      '<details class="wn-table" '+(opened?'open':'')+'><summary>Ver números e horários</summary><div><table><caption>'+(chanceMode?'Chance de chuva · '+levels[detailLevel]:v.name+' em '+v.unit)+'</caption><thead><tr><th>Local</th><th>'+(instant?'Hora':'Início')+'</th>'+(chanceMode?'':'<th>Média</th><th>P10</th><th>Mediana</th><th>P90</th>')+(instant?'':'<th>Chance</th>')+'</tr></thead><tbody>'+
      rows.map((r,i)=>'<tr'+(i===index?' class="selected"':'')+'><th>'+esc(where(r.point))+'</th><td>'+date(stamp(r))+' '+Journey.deviceTime(stamp(r))+'</td>'+
        (chanceMode?'':values[i].map(value=>'<td>'+(value==null?'—':esc(amount(value,v.unit)))+'</td>').join(''))+(instant?'':'<td>'+chance(r.data,chanceMode?detailLevel:0)+'</td>')+'</tr>').join('')+
      '</tbody></table></div>'+(chanceMode?'':'<p>O traço indica falta de dados. P10 e P90 são os limites da faixa azul.</p>')+
      (row.data?'<p>Às '+Journey.deviceTime(row.data.at,row.point.t)+', a temperatura do ponto de orvalho é '+unitVal(row.data.dew,'°C')+' e a cobertura de nuvens é '+unitVal(row.data.clouds,'%')+'. O ponto de orvalho é a temperatura em que pode começar a condensação.</p>':'')+
      '</details>'+
      '<p class="wn-when">Consulta às '+Journey.deviceTime(result.at,Date.now())+' · horários do aparelho</p>';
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
    if(b.dataset.metric!=null){ metric=+b.dataset.metric; detailLevel=0; }
    else if(b.dataset.level!=null) detailLevel=+b.dataset.level;
    else if(b.dataset.index!=null) index=+b.dataset.index;
    else if(b.id==='wn-prev' || b.id==='wn-next') index+=b.id==='wn-prev'?-1:1;
    index=clamp(index,0,result.rows.length-1);
    if(!result.byHour && result.rows[index].point.i!==S.scrub){
      setScrub(result.rows[index].point.i,{pan:true});
      return;
    }
    draw();
  });

  // Comparação somente enquanto a consulta da mesma viagem ainda é válida.
  function forPassage(p){
    if(!result || request || active || !view || view.dep !== S.trip?.dep ||
       Date.now() < result.at || Date.now() >= result.until || result.meta && Date.now()-result.meta.init > DAY) return null;
    const row=result.all.find(r=>r.point.i===p.i);
    const site=S.samples[p.i];
    return row && site && row.point.t === p.t && row.point.lat === site.lat && row.point.lon === site.lon &&
      row.data?.start === passStart(p.t) ? row.data : null;
  }
  return {sync,show,verdict,chance,summary,volume,forPassage,trip:()=>active?view:null};
})();
