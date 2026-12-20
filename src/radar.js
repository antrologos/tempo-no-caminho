/* Mosaicos de refletividade, só para visualização. A consulta é opcional.
   https://www.rainviewer.com/api/weather-maps-api.html
   O horário pertence ao mosaico. Cada radar pode ter outra hora de varredura. */
const Radar = (() => {
  const API = 'https://api.rainviewer.com/public/weather-maps.json';
  const HOST = 'https://tilecache.rainviewer.com';
  const MIN = 60000, MAX_AGE = 30 * MIN, PERIOD = 5 * MIN;
  const panel = $('#radar-panel'), box = $('#radar-content');
  box.innerHTML = `
    <p>Use com o veículo parado. O radar mostra os últimos ecos de chuva na região. A cobertura da rota é incerta. Uma área sem ecos pode estar sem dados.</p>
    <small>A consulta envia ao RainViewer a região arredondada a 0,5° e se renova a cada 5 min com o painel visível. Se escolher GPS, a posição também será renovada. Feche o painel para parar.</small>
    <div class="radar-actions">
      <select aria-label="Região do radar" id="radar-focus"></select>
      <button type="button" class="btn-conf" id="radar-check">Ver radar</button>
    </div>
    <p id="radar-status" role="status"></p>
    <div id="radar-view" hidden>
      <div class="radar-chart">
        <canvas id="radar-canvas" width="512" height="512" role="img" aria-label="Ecos de radar ao redor do ponto marcado, com o norte acima"></canvas>
        <span id="radar-time"></span><span class="radar-north">↑ N</span>
      </div>
      <div class="radar-actions">
        <button type="button" id="radar-play" class="btn-conf">Animar</button>
        <input id="radar-slider" type="range" min="0" step="1" aria-label="Hora do mosaico"/>
      </div>
      <p id="radar-frame"></p>
      <div class="radar-key" aria-label="Refletividade de 10 a 60 dBZ">
        <span>dBZ</span><span>10</span><span>20</span><span>30</span><span>40</span><span>50</span><span>60</span>
      </div>
      <small>Ecos mais fortes em valores maiores. A escala não mede milímetros de chuva. Os anéis indicam cerca de 50 e 100 km. A hora local do aparelho indica a composição do mosaico, que pode incluir imagens mais antigas.</small>
    </div>
    <small>Dados de radar por <a href="https://www.rainviewer.com/" target="_blank" rel="noopener noreferrer">RainViewer</a> ·
      <a href="https://www.rainviewer.com/api.html" target="_blank" rel="noopener noreferrer">uso pessoal e educacional</a>.
      Somente visualização. Não altera os avisos.</small>
    <small>Radares brasileiros · <a href="https://mapainterativo.cemaden.gov.br/" target="_blank" rel="noopener noreferrer">Cemaden</a> ·
      <a href="https://redemet.decea.mil.br/old/?i=produtos&amp;p=radares-meteorologicos" target="_blank" rel="noopener noreferrer">REDEMET</a> ·
      <a href="https://www.ipmetradar.com.br/2animRadar.php" target="_blank" rel="noopener noreferrer">IPMet/Unesp</a></small>`;
  const focus = $('#radar-focus'), check = $('#radar-check'), status = $('#radar-status');
  const slider = $('#radar-slider'), play = $('#radar-play'), view = $('#radar-view');
  const ctx = $('#radar-canvas').getContext('2d');
  let key = '', route = '', frames = [], job, playing, timer, wanted = false, next = 0;
  let attempts = [];
  // Uma imagem histórica pode ter outro deslocamento UTC que a mais recente.
  // O ponto do mosaico permanece o mesmo até a próxima consulta.
  function stamp(point,t){
    const local = Journey.local(point,t);
    if(local) return {label:Journey.formatLocal(local,true),basis:'no local'};
    const d = new Date(t);
    return {label:pad2(d.getDate())+'/'+pad2(d.getMonth()+1)+' · '+Journey.deviceTime(t,null,true),basis:'no aparelho'};
  }
  const age = t => Math.floor((Date.now() - t) / MIN);
  const fresh = t => Number.isFinite(t) && Date.now() >= t && Date.now() - t <= MAX_AGE;

  function timeline(json){
    if(json?.host !== HOST || !Array.isArray(json.radar?.past) || !Number.isSafeInteger(json.generated) ||
       !fresh(json.generated * 1000)) return [];
    const valid = new Map();
    for(const item of json.radar.past){
      if(!Number.isSafeInteger(item?.time) || item.time > json.generated ||
         age(item.time * 1000) > 80 || typeof item.path !== 'string' ||
         !/^\/v2\/radar\/[a-f0-9]{8,64}$/.test(item.path)) continue;
      valid.set(item.time, {at:item.time * 1000, path:item.path});
    }
    const list = [...valid.values()].sort((a,b) => a.at - b.at).slice(-6);
    if(!fresh(list.at(-1)?.at)) return [];
    // Uma falha na sequência não deve parecer deslocamento acelerado.
    for(let i = list.length - 1; i > 0; i--){
      if(list[i].at - list[i-1].at !== 10 * MIN) return list.slice(i);
    }
    return list;
  }

  // Referência local no mesmo Web Mercator dos mosaicos 512 × 512, zoom 7.
  function region(point){
    if(!point || !Number.isFinite(point.lat) || !Number.isFinite(point.lon) ||
       Math.abs(point.lat) > 70 || Math.abs(point.lon) > 180) throw Error('posição');
    const round = v => Math.round(v * 2) / 2, lat = round(point.lat), lon = round(point.lon);
    const rad = Math.PI / 180, world = 512 * (2 ** 7);
    const y = v => Math.asinh(Math.tan(v * rad));
    const project = p => [256 + (((p.lon - lon + 540)%360)-180) * world / 360, 256 + (y(lat) - y(p.lat)) * world / (2 * Math.PI)];
    return {point, center:project(point), project, scale:world/(40075 * Math.cos(point.lat * rad)),
      path:'/512/7/' + lat.toFixed(1) + '/' + lon.toFixed(1)};
  }

  async function download(url, task, isImage){
    const control = new AbortController(), stop = () => control.abort();
    task.signal.addEventListener('abort', stop, {once:true});
    const deadline = setTimeout(stop, 9000);
    try{
      if(task.signal.aborted) throw Error('cancelado');
      const res = await fetch(url, {signal:control.signal, mode:'cors', credentials:'omit',
        referrerPolicy:'no-referrer', redirect:'error', cache:isImage ? 'default' : 'no-store'});
      if(!res.ok) throw Error('rede');
      if(!isImage) return await res.json();
      const blob = await res.blob();
      if(blob.type !== 'image/png' || blob.size > 2e6) throw Error('imagem');
      const img = new Image(), src = URL.createObjectURL(blob);
      try{
        img.src = src; await img.decode();
        if(img.naturalWidth !== 512 || img.naturalHeight !== 512) throw Error('dimensão');
        return img;
      }finally{ URL.revokeObjectURL(src); }
    }finally{ clearTimeout(deadline); task.signal.removeEventListener('abort',stop); }
  }

  // A origem e o destino são os dados informados para a viagem. Nunca enviar os
  // pontos intermediários do Google nem desenhar sua rota em outro mapa.
  function target(){
    if(focus.value === 'gps') return new Promise((resolve,reject) => {
      navigator.geolocation.getCurrentPosition(p => {
        if(!Number.isFinite(p.timestamp) || Math.abs(Date.now()-p.timestamp) > 5000 ||
           !Number.isFinite(p.coords.accuracy) || p.coords.accuracy < 0 ||
           p.coords.accuracy > 100) return reject(Error('GPS'));
        resolve({lat:p.coords.latitude, lon:p.coords.longitude, name:'Posição obtida às '+Journey.deviceTime(p.timestamp,Date.now())+' no aparelho'});
      },reject,{maximumAge:0,timeout:12000});
    });
    if(focus.value === 'scrub' && !S.route.google){
      const p = S.samples[S.scrub], name = nearName(S.scrub);
      return {lat:p.lat, lon:p.lon, name:'Km '+nf(p.dist / 1000,1)+(name ? ' · '+name : '')};
    }
    const p = focus.value === 'from' ? S.from : S.to;
    return {lat:p.lat, lon:p.lon, name:(focus.value === 'from' ? 'Partida · ' : 'Destino · ')+p.label};
  }

  function plot(frame){
    const {geo,mask,image} = frame, [x,y] = geo.center;
    ctx.fillStyle = '#e7eef4'; ctx.fillRect(0,0,512,512);
    ctx.drawImage(image,0,0);
    if(mask){ ctx.globalAlpha = 0.8; ctx.drawImage(mask,0,0); ctx.globalAlpha = 1; }
    ctx.strokeStyle = 'rgba(36,51,64,.65)'; ctx.lineWidth = 1.5; ctx.setLineDash([6,5]);
    for(const km of [50,100]){
      ctx.beginPath(); ctx.arc(x,y,km*geo.scale,0,Math.PI*2); ctx.stroke();
    }
    ctx.setLineDash([]);
    if(!S.route.google){
      ctx.beginPath();
      let previous;
      for(const xy of (S.route.coords || S.samples)){
        const p=Array.isArray(xy)?{lon:xy[0],lat:xy[1]}:xy;
        const [a,b]=geo.project(p);
        if(previous==null || Math.abs(a-previous)>32768) ctx.moveTo(a,b);
        else ctx.lineTo(a,b);
        previous=a;
      }
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 6; ctx.stroke();
      ctx.strokeStyle = '#152335'; ctx.lineWidth = 3; ctx.stroke();
    }
    ctx.beginPath(); ctx.arc(x,y,10,0,Math.PI*2);
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 8; ctx.stroke();
    ctx.strokeStyle = '#152335'; ctx.lineWidth = 4; ctx.stroke();
    const {label,basis} = stamp(geo.point,frame.at);
    $('#radar-time').textContent = label;
    $('#radar-frame').textContent = 'Quadro de '+label+' '+basis+' · há '+age(frame.at)+' min'+
      (frame === frames.at(-1) ? ' · mais recente disponível' : ' · histórico');
    slider.value = frames.indexOf(frame);
    slider.setAttribute('aria-valuetext',label+' '+basis);
  }

  function stop(){
    clearInterval(playing); playing = null; play.textContent = 'Animar';
  }
  function clear(){
    stop(); job?.abort(); job = null; frames = []; view.hidden = true;
    if(ctx) ctx.clearRect(0,0,512,512);
    check.disabled = false; check.textContent = 'Ver radar';
  }
  function cancel(){
    clear(); clearInterval(timer); wanted = false; status.textContent = '';
  }
  function show(){
    if(!frames.length || !fresh(frames.at(-1).at)){
      clear(); status.textContent = 'O radar expirou. Aguardando um mosaico mais recente.'; return;
    }
    plot(frames[Number(slider.value)]);
  }
  function relevant(){
    if(!panel.open || panel.hidden || document.hidden || !panel.getClientRects().length) return false;
    const rect = panel.getBoundingClientRect();
    return rect.bottom > 0 && rect.top < window.innerHeight;
  }
  function maintain(){
    if(!wanted) return;
    if(!relevant()){
      stop();
      if(frames.length && !fresh(frames.at(-1).at)) show();
      return;
    }
    if(frames.length && !playing) show();
    if(!job && Date.now() >= next) load();
  }
  async function load(){
    sync();
    if(!relevant() || job) return;
    clear();
    attempts = attempts.filter(t => Date.now()-t < MIN);
    if(attempts.length >= 5){ status.textContent = 'Aguarde um minuto antes de consultar o radar novamente.'; return; }
    attempts.push(Date.now());
    if(!wanted){ wanted = true; timer = setInterval(maintain,15000); }
    next = Date.now() + PERIOD;
    const task = job = new AbortController();
    check.disabled = true;
    let reason = focus.value === 'gps' ? 'GPS indisponível ou impreciso.' : 'Ponto sem posição válida.';
    status.textContent = 'Buscando mosaicos recentes…';
    try{
      const point = await target();
      if(task.signal.aborted || !relevant()) return;
      const geo = region(point);
      reason = 'Serviço de radar indisponível agora.';
      const list = timeline(await download(API,task,false));
      if(task.signal.aborted || !relevant()) return;
      if(!list.length){ reason = 'Sem mosaico de radar recente.'; throw Error('data'); }
      const tile = frame => download(HOST + frame.path + geo.path + '/2/0_0.png', task, true);
      const latest = list.pop();
      const [image,mask] = await Promise.all([tile(latest),
        download(HOST + '/v2/coverage/0' + geo.path + '/0/0_0.png',task,true).catch(() => null)]);
      if(task.signal.aborted || !relevant()) return;
      if(!fresh(latest.at)){ reason='Sem mosaico de radar recente.'; throw Error('data'); }
      let coverage = 'Máscara indisponível. Cobertura desconhecida.';
      if(mask){
        ctx.clearRect(0,0,512,512); ctx.drawImage(mask,0,0);
        const alpha = ctx.getImageData(...geo.center.map(Math.round),1,1).data[3];
        coverage = (alpha ? 'Ponto fora da cobertura indicada ou na borda. ' : '')+
          'Em cinza escuro, áreas sem cobertura indicada. A máscara é aproximada e não confirma radares ativos.';
      }
      frames = [{...latest,image,mask,geo}];
      view.hidden = false; play.disabled = slider.disabled = true;
      slider.max = 0; slider.value = 0;
      status.textContent = point.name+' · '+coverage + (S.route.google ? '' : ' Linha escura · trajeto aproximado.');
      show();
      // Nunca substituir o quadro atual pela imagem antiga de outra consulta.
      for(const frame of list.reverse()){
        if(task.signal.aborted || !relevant()) break;
        const previous = await tile(frame).catch(() => null);
        if(task.signal.aborted || !previous) break;
        frames.unshift({...frame,image:previous,mask,geo});
        slider.max = frames.length - 1; slider.value = slider.max;
      }
      if(!task.signal.aborted){
        play.disabled = slider.disabled = frames.length < 2;
        if(frames.length < 2) status.textContent += ' Sem sequência para animar.';
        check.textContent = 'Atualizar';
      }
    }catch(_){
      if(!task.signal.aborted){
        if(reason.startsWith('GPS')) cancel(); else clear();
        status.textContent = reason+' A situação de chuva no ponto é desconhecida.';
      }
    }finally{
      if(job === task){
        if(!frames.length) status.textContent = 'Consulta interrompida.';
        job = null; check.disabled = false;
      }
    }
  }

  function sync(){
    panel.hidden = !S.route || !S.trip || S.demo;
    const r = panel.hidden ? '' : S.routeId + '/' + !!S.route.google;
    if(r !== route){
      cancel(); route = r;
      if(!r) return;
      focus.replaceChildren();
      if(!S.route.google) focus.add(new Option('Trecho da régua','scrub'));
      focus.add(new Option('Destino','to')); focus.add(new Option('Partida','from'));
      if(navigator.geolocation) focus.add(new Option('GPS do aparelho','gps'));
    }
    const point=focus.value==='scrub' ? S.samples?.[S.scrub] :
      focus.value==='from' ? S.from : focus.value==='to' ? S.to : null;
    const k = [r,focus.value,focus.value === 'scrub' ? S.scrub : '',point?.lat,point?.lon,point?.label].join('/');
    if(k !== key){ cancel(); key = k; }
  }
  panel.addEventListener('toggle', () => panel.open ? sync() : cancel());
  focus.addEventListener('change',sync);
  check.addEventListener('click',load);
  play.addEventListener('click',() => {
    if(playing){ stop(); return; }
    const step = () => {
      if(!relevant() || !frames.length){ stop(); return; }
      slider.value = (Number(slider.value)+1) % frames.length;
      show();
    };
    play.textContent = 'Pausar'; playing = setInterval(step,1000); step();
  });
  slider.addEventListener('input',() => { stop(); show(); });
  document.addEventListener('visibilitychange', () => {
    if(document.hidden && job){ clear(); status.textContent = 'Consulta interrompida.'; }
    maintain();
  });
  return {sync,timeline,region};
})();
