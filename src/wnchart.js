/* Gráfico de estudo. Não escreve em S, em Calib ou no armazenamento da viagem. */
const WNChart = (() => {
  const panel=$('#wn-chart-panel'), plot=$('#wn-plot'), message=$('#wn-chart-status');
  const shortcut=$('#wn-chart-open');
  const one=$('#wn-chart-one'), route=$('#wn-chart-trip'), info=$('#wn-chart-description');
  const model='google_weathernext3_ensemble_mean', endpoint='https://ensemble-api.open-meteo.com/v1/ensemble?';
  const fields=['precipitation','precipitation_p10','precipitation_p50','precipitation_p90'];
  let request=null, signature='', kind='', expiry;
  function selection(pts, first, size=20){
    const all=pts.map((p,i)=>i).filter(i=>i>=first&&!pts[i].past);
    if(all.length<=size) return all;
    return Array.from({length:size},(_,i)=>all[Math.round(i*(all.length-1)/(size-1))]);
  }
  function clear(){
    request?.abort(); request=null; signature=''; kind=''; clearTimeout(expiry);
    one.disabled=route.disabled=false; plot.replaceChildren(); message.textContent='';
  }
  function id(type){
    const t=S.trip;
    return t && [type,S.routeId,t.dep,t.arr,t.first,t.pts.length,S.wx?.fetchedAt,!!S.route?.google,type==='one'?S.scrub:''].join('|');
  }
  function sync(){
    const p=S.trip?.pts[S.scrub];
    panel.hidden=!p || !!p.past || S.demo || Live.on();
    shortcut.hidden=panel.hidden;
    if(panel.hidden || signature && signature!==id(kind)) clear();
    if(panel.hidden) return;
    one.textContent='Km '+nf(p.km)+' · '+hhmm(p.t);
    route.hidden=!!S.route?.google;
    info.textContent='Envia o ponto selecionado ao Open-Meteo para comparar as horas próximas à passagem.'+
      (route.hidden?' Com rota Google, a comparação é por ponto.':' A opção de trajeto envia até 20 pontos da rota aberta e compara os horários de passagem.');
  }
  function rowsFor(items,indices,pts,type){
    const rows=[];
    for(let k=0;k<indices.length;k++){
      const p=pts[indices[k]], stamp=Math.floor(p.t/HOUR)*HOUR;
      for(let offset=type==='one'?-3:0;offset<=(type==='one'?3:0);offset++){
        const time=stamp+offset*HOUR;
        const result=items[k] && WeatherNext.read(items[k],time);
        rows.push({time,km:p.km,selected:type==='one'&&offset===0,
          mm:result?.mm || [null,null,null,null],
          local:offset===0 && Number.isFinite(p.med) ? p.med:null});
      }
    }
    return rows;
  }
  function draw(rows,type){
    plot.replaceChildren();
    const fmt=v=>v==null?'—':nf(v,1);
    const max=Math.max(1,...rows.flatMap(r=>[...r.mm,r.local]).filter(Number.isFinite));
    const limit=Math.ceil(max*1.05), W=340, L=32, R=12, Y=v=>123-108*v/limit;
    const width=(W-L-R)/rows.length, X=i=>L+(i+.5)*width;
    let svg='<svg viewBox="0 0 340 156" role="img" aria-label="Volume de chuva em milímetros na hora. Valores na tabela abaixo.">';
    for(const v of [0,limit/2,limit]){
      svg+='<path stroke="var(--line)" d="M32 '+Y(v)+'H328"/><text x="27" y="'+(Y(v)+4)+'" text-anchor="end">'+nf(v,Number.isInteger(v)?0:1)+'</text>';
    }
    const valid=rows.filter(r=>r.mm.some(Number.isFinite)).length;
    if(!valid){ message.textContent='Sem previsão de volume para o intervalo solicitado.'; return; }
    let html='<details class="wn-table"><summary>Ver valores em mm</summary><div><table><thead><tr><th>Km</th><th>Início</th><th>Média</th><th>P10</th><th>P50</th><th>P90</th><th>Outros¹</th></tr></thead><tbody>';
    rows.forEach((r,i)=>{
      const [mean,low,median,high]=r.mm, x=X(i);
      if(r.selected) svg+='<rect x="'+(x-width/2)+'" width="'+width+'" y="8" height="123" rx="3" fill="var(--focus)" opacity=".09"/>';
      if(low!=null && high!=null) svg+='<path stroke="var(--r2)" stroke-opacity=".34" stroke-width="'+Math.min(16,width*.6)+'" d="M'+x+' '+Y(low)+'V'+Y(high)+'"/>';
      if(mean!=null) svg+='<circle cx="'+x+'" cy="'+Y(mean)+'" fill="var(--focus)" r="3.3"/>';
      if(median!=null) svg+='<path stroke="var(--ink)" stroke-width="1.6" d="M'+(x-5)+' '+Y(median)+'h10"/>';
      if(!r.mm.some(Number.isFinite)) svg+='<text x="'+x+'" y="110" text-anchor="middle">×</text>';
      if(r.local!=null) svg+='<rect x="'+(x-2.8)+'" y="'+(Y(r.local)-2.8)+'" width="5.6" height="5.6" fill="none" stroke="var(--danger)" stroke-width="1.7"/>';
      if(i===0 || i===rows.length-1 || (i%Math.ceil(rows.length/6)===0 && i<rows.length-1.5))
        svg+='<text x="'+x+'" y="145" text-anchor="middle">'+(type==='one'?hhmm(r.time):nf(r.km))+'</text>';
      const date = new Date(r.time).toLocaleDateString('pt-BR',{day:'2-digit',month:'2-digit'});
      html+='<tr><th>'+nf(r.km,1)+'</th><td>'+date+' '+hhmm(r.time)+'</td>'+[mean,low,median,high,r.local].map(v=>'<td>'+fmt(v)+'</td>').join('')+'</tr>';
    });
    plot.innerHTML=svg+'</svg><p class="wn-key"><b>●</b> Média WN3 &nbsp; ━ Mediana &nbsp; <i>▮</i> P10–P90 &nbsp; <strong>□</strong> Outros¹ &nbsp; × Sem dado WN3</p>'+
      html+'</tbody></table></div></details><p class="cap">¹ Mediana dos modelos detalhados abertos na hora da passagem, quando disponível. Cada valor corresponde a uma hora completa. Não some os trechos.</p>';
    message.textContent=(type==='one'?'Km '+nf(rows[0].km,1)+' · início de cada hora no fuso do aparelho. A coluna destacada contém a passagem.':'Distância em km · hora estimada em cada ponto.')+
      ' Dados WN3 em '+valid+' de '+rows.length+' posições do gráfico. Consulta às '+hhmm(Date.now())+'.';
  }
  async function load(type){
    sync();
    if(panel.hidden || type==='trip' && route.hidden || request) return;
    clear(); kind=type; signature=id(type);
    const trip=S.trip, pts=trip.pts, ids=type==='one'?[S.scrub]:selection(pts,trip.first||0);
    const last=pts[ids[ids.length-1]].t;
    const start=isoUTC(pts[ids[0]].t-(type==='one'?3:0)*HOUR), end=isoUTC(last+(type==='one'?4:1)*HOUR);
    if(last+HOUR>=Date.now()+16*DAY || last< Date.now()-HOUR){ message.textContent='Horário fora do alcance da consulta.'; return; }
    if(Budget.wait(ids.length)){ message.textContent='Limite local de consultas atingido.'; return; }
    const ctl=request=new AbortController(), values=[];
    one.disabled=route.disabled=true; message.textContent='Consultando o WeatherNext 3…';
    try{
      for(let base=0;base<ids.length;base+=10){
        const group=ids.slice(base,base+10), coords=key=>group.map(i=>S.samples[i][key].toFixed(4)).join(',');
        const q=new URLSearchParams({models:model,hourly:fields.join(','),latitude:coords('lat'),longitude:coords('lon'),
          timeformat:'unixtime',timezone:'GMT',start_date:start,end_date:end});
        Budget.spend(group.length);
        const doc=await getJSON(endpoint+q,{signal:ctl.signal});
        if(request!==ctl || signature!==id(type)) return;
        const list=Array.isArray(doc)?doc:[doc];
        if(list.length!==group.length) throw new Error('Locais divergentes');
        for(let j=0;j<group.length;j++){
          const item=list[j], sm=S.samples[group[j]];
          if(!Number.isFinite(item?.latitude) || !Number.isFinite(item?.longitude) || item.utc_offset_seconds!==0 ||
             hav([item.longitude,item.latitude],[sm.lon,sm.lat])>60000 || item.location_id!=null && item.location_id!==j)
            throw new Error('Grade incompatível');
          values.push(item);
        }
      }
      if(request===ctl && signature===id(type)) draw(rowsFor(values,ids,pts,type),type);
    }catch(_){
      if(request===ctl) message.textContent='WeatherNext 3 indisponível para esta comparação.';
    }finally{
      if(request===ctl){
        request=null; one.disabled=route.disabled=false;
        expiry=setTimeout(()=>{clear();message.textContent='A consulta expirou. Consulte novamente.';},30*MIN);
      }
    }
  }
  shortcut.addEventListener('click',()=>{
    if(panel.hidden) return;
    setSheet('full');
    panel.open=true;
    requestAnimationFrame(()=>{
      panel.querySelector('summary').focus({preventScroll:true});
      panel.scrollIntoView({block:'start'});
    });
  });
  one.addEventListener('click',()=>load('one')); route.addEventListener('click',()=>load('trip'));
  panel.addEventListener('toggle',()=>{if(!panel.open) clear();});
  return {sync,selection,rowsFor};
})();
