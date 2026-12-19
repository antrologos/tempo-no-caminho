/* Decisão local, sem consultas. A distância é até a linha da estrada, não
   até a amostra meteorológica. Um relógio sozinho nunca confirma um desvio. */
function createDeviation(){
  let edge=null, previous=null, peak=null, confirmed=false;
  const gap=(a,b)=>Math.hypot((b.lat-a.lat)*110540,
    wrapLon(b.lon-a.lon)*111320*Math.cos(a.lat*Math.PI/180));
  function reset(){ edge=previous=peak=null; confirmed=false; }
  function update(p){
    if(previous && p.at<=previous.at) return;
    // Uma lacuna longa ou um salto incompatível com um carro não completam
    // a sequência necessária. Recomeçar a coleta no novo local.
    if(previous && (p.at-previous.at>=10000 ||
        gap(previous,p)>(p.at-previous.at)*.08+p.acc+previous.acc+10)) reset();
    const prev=previous;
    previous=p;
    // Pontos de baixa qualidade podem justificar silenciar os avisos,
    // mas não enviar a posição ao roteador.
    const off=p.sp.off, uncertainty=Math.max(8,p.acc);
    const enter=Math.max(50,uncertainty*2), leave=Math.max(28,Math.min(65,uncertainty*1.25));
    if(p.acc>65){
      if(edge || off>enter) edge={kind:'uncertain',first:p};
      confirmed=false;
      peak=null;
      return;
    }
    if(edge?.kind==='uncertain') edge=null;
    const retreat=peak ? peak.sp.d-p.sp.d : 0;
    const reverse=off<enter && peak && retreat>Math.max(40,uncertainty*2) &&
      gap(peak,p)>Math.max(30,uncertainty*1.5);
    const lateral=off>=enter || (edge?.kind==='away' && off>leave);
    if(!lateral && !reverse){
      if(!peak || edge || p.sp.d>=peak.sp.d || p.at-peak.at>60000) peak=p;
      edge=null; confirmed=false;
      return;
    }
    const kind=lateral?'away':'reverse';
    if(edge?.kind!==kind){
      edge={kind,first:p,count:1,base:kind==='reverse'?peak:p};
      confirmed=false;
      return;
    }
    edge.count++;
    if(confirmed || edge.count<3) return;
    const moved=gap(edge.base,p);
    const still=Number.isFinite(p.speed) && p.speed<1.2;
    const moving=!still && moved>=Math.max(30,uncertainty*1.5,edge.base.acc*1.5);
    if(kind==='reverse'){
      // Um retorno real acumula deslocamento contrário sobre o próprio traçado.
      confirmed=moving && retreat>=110 && p.sp.d<prev.sp.d && moved>=70;
      return;
    }
    const angle=Number.isFinite(p.heading) && p.heading>=0 && p.heading<360 &&
      p.speed>=2 && Number.isFinite(p.sp.bearing) ? Math.abs(wrapLon(p.heading-p.sp.bearing)) : 0;
    const diverging=off-edge.first.sp.off>=25 || angle>=35 && angle<=145;
    const threshold=Math.max(diverging ? 100 : 160, uncertainty*3);
    // Na retomada, já longe da estrada, várias leituras precisas podem
    // localizar o veículo parado. Uma parada próxima da estrada não basta.
    const farStart=!peak && off>=300 && p.acc<=35 && edge.first.sp.off>=300 &&
      p.at-edge.first.at>=6000 && moved<35;
    // Via paralela próxima: contar o deslocamento sustentado fora da rota.
    const parallel=moved>=200 && p.acc<=25 && edge.first.acc<=25 &&
      off>=Math.max(60,uncertainty*3);
    confirmed=farStart || (moving && (off>=threshold || parallel) && off>=prev.sp.off-uncertainty);
  }
  return {reset,update,away:()=>!!edge,confirmed:()=>confirmed,kind:()=>edge?.kind};
}
