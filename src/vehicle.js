/* Somente ações explícitas. O link para outro navegador leva exclusivamente
   o destino informado. Só incluir o traçado no resumo quando a pessoa optar por ele. */
const Vehicle = (() => {
  const panel=$('#vehicle'), status=$('#vehicle-status'), share=$('#vehicle-share');
  const eligible=()=>S.trip && !S.demo && !S.draft && S.mode==='car';
  let trip;
  function geometry(route){
    const length=Math.round(route.cumDist.at(-1));
    if(!Number.isSafeInteger(length) || length<=0 || length>50000000) return null;
    const count=Math.min(420,Math.ceil(length/80)+1);
    // Não enviar a polilinha original nem qualquer campo de identificação.
    return Array.from({length:count},(_,i)=>{
      const d=Math.round(i*length/(count-1));
      const p=pointAtDist(route,d);
      return [Math.round(p.lat*1e5),Math.round(p.lon*1e5),d];
    });
  }
  function plan(now,withPath=false){
    if(!eligible() || S.busy || Live.on()) return {reason:'Prepare a viagem antes de iniciar o acompanhamento.'};
    const pts=S.trip.pts, at=Math.floor(S.wx?.fetchedAt || S.wxAt);
    if(S.route.google || S.gOnly || pts.some(p=>p.src==='g' || p.googleAt!=null))
      return {reason:'O resumo do piloto usa apenas rotas e previsões abertas. Os dados do Google ficam no celular.'};
    if(!Number.isSafeInteger(at) || at>now || now-at>=3*HOUR || S.wx?.cached)
      return {reason:'Atualize a previsão antes de enviar um resumo.'};
    if(S.trip.arr<=now || S.trip.dep>=at+3*HOUR)
      return {reason:'Envie o resumo perto da saída. Ele vence três horas após a consulta ou na chegada, o que vier antes.'};
    const future=pts.filter(p=>!p.past && p.t>now);
    // TNC1 e TNC2 só têm um campo para chuva. Não o use para outra fase.
    if(future.some(p=>p.solid || Object.keys(phaseLabels).some(k=>p[k])))
      return {reason:'Há risco de neve, gelo ou granizo. Confira os detalhes aqui. O piloto ainda não mostra esses riscos.'};
    const rows=future.map(p=>{
      const strong=p.risks?.some(r=>r.kind==='rain' && r.level===3);
      const mask=(p.thunder?1:0)|(p.wind?2:0)|(p.fog?4:0)|(p.lowVis?8:0)|(strong?16:0);
      return [Math.round(p.t),Math.round(p.km),validPop(p.popApp)?Math.round(p.popApp*100):-1,mask];
    });
    if(!rows.length || !rows.some(r=>r[2]>=0 || r[3]))
      return {reason:'Não há previsão aberta suficiente para o trecho restante.'};
    // Até 12 instantes. Em cada intervalo, priorize riscos sobre tempo calmo.
    const score=r=>(r[3]?200:0)+r[2];
    const chosen=[];
    for(let i=0;i<Math.min(11,rows.length-1);i++){
      const bound=n=>Math.floor(n*(rows.length-1)/Math.min(11,rows.length-1));
      const section=rows.slice(bound(i),bound(i+1));
      chosen.push(section.reduce((a,b)=>score(a)>=score(b)?a:b));
    }
    chosen.push(rows.at(-1));
    if(withPath){
      const path=geometry(S.route);
      if(!path) return {reason:'Traçado inválido. Envie apenas o resumo.'};
      chosen.at(-1)[1]=Math.round(path.at(-1)[2]/1000);
      return {text:'TNC2:'+JSON.stringify({at,rows:chosen,path})};
    }
    return {text:'TNC1:'+JSON.stringify({at,rows:chosen})};
  }
  function render(){
    if(trip!==S.trip || !panel.open) $('#vehicle-path').checked=false;
    trip=S.trip;
    panel.hidden=!eligible();
    if(panel.hidden || !panel.open) return;
    const lat=S.to?.lat, lon=S.to?.lon;
    const ready=!S.busy && !Live.on() && !locationsEdited() && Number.isFinite(lat) && Number.isFinite(lon);
    $('#vehicle-links').hidden=!ready;
    $('#vehicle-stopped').hidden=ready;
    if(ready){
      const coords=encodeURIComponent(lat.toFixed(5)+','+lon.toFixed(5));
      $('#vehicle-waze').href='https://www.waze.com/ul?ll='+coords+'&navigate=yes';
      $('#vehicle-maps').href='https://www.google.com/maps/dir/?api=1&destination='+coords+'&travelmode=driving&dir_action=navigate';
    }
    const result=plan(Date.now());
    const canShare=text=>typeof navigator.share==='function' &&
      (typeof navigator.canShare!=='function' || navigator.canShare({text}));
    share.hidden=!ready || !result.text || !canShare(result.text);
    $('#vehicle-consent').hidden=share.hidden;
    if(share.hidden) $('#vehicle-path').checked=false;
    status.textContent=!ready ? '' : result.reason || (share.hidden ? 'Este navegador não oferece o compartilhamento do Android.' : '');
  }
  function init(){
    panel.addEventListener('toggle',render);
    $('#vehicle-links').addEventListener('click',e=>{
      render();
      if($('#vehicle-links').hidden) e.preventDefault();
    });
    share.addEventListener('click',async()=>{
      if(share.disabled) return;
      render();
      const data=plan(Date.now(),$('#vehicle-path').checked);
      $('#vehicle-path').checked=false;
      if(share.hidden) return;
      if(!data.text){status.textContent=data.reason;return;}
      try{
        share.disabled=true;
        await navigator.share({text:data.text});
        status.textContent='Confirme o resumo no aplicativo Android antes de conectar a central.';
      }catch(e){
        status.textContent=e.name==='AbortError' ? 'Envio cancelado.' : 'Não foi possível abrir o compartilhamento deste aparelho.';
      }finally{ share.disabled=false; }
    });
  }
  return {init,render};
})();
