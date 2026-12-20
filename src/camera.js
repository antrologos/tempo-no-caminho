/* A câmera só apresenta uma posição validada por Live. Não estima o progresso
   da viagem, nem escreve no relógio ou nos dados meteorológicos. */
const TripCamera = (() => {
  const key='tnc-camera-v1', RAD=Math.PI/180;
  let mode='top';
  try{ if(localStorage.getItem(key)==='car') mode='car'; }catch(_){}
  let map, marker, position, anchor, course=null, active=false, paused=false, overview=false;
  let resumeTimer, resizeFrame, fitRoute, planZoom=null;
  const shortest = (a,b) => ((b-a+540)%360+360)%360-180;
  function direction(p){
    const coords=[p.lon,p.lat];
    if(!anchor || p.at-anchor.at>30000 || p.at<anchor.at) anchor=p;
    const meters=hav([anchor.lon,anchor.lat],coords);
    const moved=meters>Math.max(8,anchor.acc,p.acc) && p.at>anchor.at;
    let value=null;
    // O rumo do receptor durante o movimento é preferível à tangente do
    // itinerário, inclusive ao retornar ou desviar para outra via.
    if(Number.isFinite(p.heading) && p.heading>=0 && p.heading<360 &&
       (p.speed==null || (Number.isFinite(p.speed) && p.speed>=1.5))) value=p.heading;
    else if(moved){
      value=Math.atan2(shortest(anchor.lon,p.lon)*Math.cos(p.lat*RAD),p.lat-anchor.lat)/RAD;
    } else if(course==null && p.sp?.off<=Math.max(35,p.acc) && S.route?.cumDist?.length>1){
      value=pointAtDist(S.route,p.sp.d).brg;
    }
    if(moved) anchor=p;
    if(!Number.isFinite(value)) return;
    const delta=course==null ? 0 : shortest(course,value);
    if(course==null || Math.abs(delta)>=3) course=course==null ? value : course+delta;
    course=(course+360)%360;
  }
  const perspective=()=>active && mode==='car' && !overview && course!=null;
  function paint(){
    const control=$('#camera-mode');
    control.hidden=!active || !map;
    for(const btn of control.querySelectorAll('[data-camera]')){
      btn.setAttribute('aria-pressed',String(btn.dataset.camera===mode));
    }
    const following=!!position && !paused;
    $('#recenter').setAttribute('aria-pressed',String(following));
    $('#camera-resume').hidden=!(active && position && paused);
    document.body.classList.toggle('driving',active);
    document.body.classList.toggle('driving-map',active && $('#layout').dataset.sheet==='mini');
    $('#mapwrap').classList.toggle('camera-car',perspective());
    if(marker){
      const el=marker.getElement();
      el.classList.toggle('is-car',perspective());
      el.setAttribute('aria-label',perspective() ? 'Sua posição na estrada' : 'Sua posição');
    }
  }
  function frame(force=false,resize=false){
    if(!map) return;
    const car=perspective(), box=map.getContainer().getBoundingClientRect();
    if(!box.width || !box.height) return;
    const small=isMobile();
    const panel=$('#layout').getBoundingClientRect();
    let top=0, bottom=box.height;
    if(small && active){
      if(panel.left<=box.left && panel.right>box.left+box.width/2) bottom=clamp(panel.top-box.top,0,box.height);
      $('#mapwrap').style.setProperty('--nav-inset',(box.height-bottom)+'px');
      top=Math.max(0,...['#plan','#layers','#glogo'].map(id=>{
        const r=$(id).getBoundingClientRect();
        return r.width && r.right>box.left && r.bottom<box.bottom ? r.bottom-box.top : 0;
      }));
      if(bottom-top<65 && !paused) return;
    }
    // A área livre muda ao girar o aparelho mesmo com o mapa em pausa.
    if(resize && overview){ fitRoute(false); return; }
    if(!position || paused) return;
    const {lon,lat}=position;
    const offset=top+Math.min((bottom-top)*(car ? .69 : .50),bottom-top-(car ? 34 : 14))-box.height/2;
    if(car && planZoom==null) planZoom=map.getZoom();
    const zoom=car ? Math.max(15.8,map.getZoom()) :
      (force ? Math.max(13,planZoom ?? map.getZoom()) : Math.max(10.5,map.getZoom()));
    if(!car) planZoom=null;
    const bearing=car ? course : active ? 0 : map.getBearing();
    const cfg={center:[lon,lat], zoom, bearing, pitch:car ? 54 : 0,
      padding:{top:0,bottom:0,left:0,right:0},offset:[0,offset],
      duration:resize || reduceMotion() ? 0 : force ? 550 : 430};
    map.easeTo(cfg);
  }
  function refresh(){
    if(!active || !map) return;
    paint();
    cancelAnimationFrame(resizeFrame);
    resizeFrame=requestAnimationFrame(()=>{ if(active && map){ map.resize(); frame(false,true); } });
  }
  function pause(all=false){
    if(!active || (!position && !all)) return;
    clearTimeout(resumeTimer);
    paused=true; overview=all || overview;
    paint();
    if(!overview) resumeTimer=setTimeout(()=>{
      if(active && Live.hasFix() && position && !map.isMoving()) follow();
    },20000);
  }
  function follow(){
    if(!map || !position || (active && !Live.hasFix())) return false;
    clearTimeout(resumeTimer); paused=overview=false;
    paint(); frame(true); return true;
  }
  function select(choice){
    if(!active || !map || !['car','top'].includes(choice)) return;
    mode=choice;
    try{ localStorage.setItem(key,mode); }catch(_){}
    if(!follow()){
      paused=overview=false;
      if(mode==='top') map.jumpTo({pitch:0,bearing:0});
      paint();
    }
  }
  function clear(){
    clearTimeout(resumeTimer); cancelAnimationFrame(resizeFrame);
    if(active && map) map.stop();
    if(marker){ marker.remove(); marker=null; }
    course=position=anchor=null;
    // Perder o sinal não encerra a viagem nem cancela o enquadramento escolhido.
    paused=overview;
    if(active && map && !overview) map.jumpTo({pitch:0,bearing:0});
    paint();
  }
  function session(on){
    if(active===on) return;
    clear();
    active=on;
    paused=overview=false; planZoom=null;
    paint();
    if(!on && map){
      map.jumpTo({pitch:0,bearing:0});
      requestAnimationFrame(()=>{ if(!active && !position) fitRoute(false); });
    }
  }
  function setPosition(lon,lat,force,p){
    if(!map || (active && !p)) return;
    position=p || {lon,lat};
    if(active) direction(position);
    if(!marker){
      const el=document.createElement('div');
      el.className='mk mk-me';
      el.setAttribute('role','img');
      el.appendChild($('#camera-vehicle').content.cloneNode(true));
      marker=new maplibregl.Marker({element:el,pitchAlignment:'viewport',rotationAlignment:'map'})
        .setLngLat([lon,lat]).addTo(map);
    } else marker.setLngLat([lon,lat]);
    // Ao explorar o mapa, o carro continua apontando no rumo da viagem.
    marker.setRotation(course ?? 0);
    paint(); frame(force);
  }
  function addCompass(gl){
    $('#fitall').insertAdjacentHTML('afterend',`
      <button id="north" type="button" class="mapbtn" aria-label="Voltar o norte para cima" title="Voltar o norte para cima" hidden>
        <svg aria-hidden="true" viewBox="0 0 28 28" width="28" height="28">
          <path fill="var(--danger)" d="M14 1 20 14 14 12 8 14Z"/>
          <path fill="var(--muted)" d="M14 27 20 15 14 17 8 15Z"/>
        </svg>
      </button>`);
    const north=$('#north'), arrow=north.querySelector('svg');
    gl.on('rotate',()=>{
      const bearing=gl.getBearing();
      north.hidden=Math.abs(bearing)<.01;
      arrow.style.transform=`rotate(${-bearing}deg)`;
    });
    north.addEventListener('click',e=>gl.resetNorth({duration:reduceMotion() ? 0 : 350},{originalEvent:e}));
  }
  function init(gl,fit){
    map=gl; fitRoute=fit;
    addCompass(gl);
    gl.on('dragstart',()=>pause());
    gl.on('dragend',()=>{if(paused) pause();});
    for(const gesture of ['zoom','rotate']){
      gl.on(gesture+'start',e=>{ if(e.originalEvent) pause(); });
      gl.on(gesture+'end',e=>{ if(e.originalEvent && paused) pause(); });
    }
    $('#camera-mode').addEventListener('click',e=>{
      const button=e.target.closest('[data-camera]');
      if(button) select(button.dataset.camera);
    });
    $('#camera-resume').addEventListener('click',follow);
    if('ResizeObserver' in window){
      const observer=new ResizeObserver(refresh);
      for(const id of ['#layout','#layers','#plan']) observer.observe($(id));
    }
    paint();
  }
  return {init,session,refresh,setPosition,clear,follow,pause,active:()=>active};
})();
