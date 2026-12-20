/* Camadas opcionais do Tempo no Ponto. Mover o mapa só reposiciona as amostras.
   O ponto selecionado e o gráfico têm sua própria consulta e seu próprio modelo. */
const PointLayers = (() => {
  const MIN = 60000, HOUR = 60 * MIN, RAD = Math.PI / 180;
  const API = 'https://api.rainviewer.com/public/weather-maps.json';
  const HOST = 'https://tilecache.rainviewer.com', RADAR = 'ponto-radar';
  const FIELDS = {
    rain: ['precipitation', 'mm', 'Precipitação'],
    temp: ['temperature_2m', '°C', 'Temperatura'],
    wind: ['wind_speed_10m', 'km/h', 'Vento a 10 m']
  };
  const clamp = (x, min, max) => Math.min(max, Math.max(min, x));
  const wrap = lon => lon - 360 * Math.floor((lon + 180) / 360);
  const nowHour = () => Math.floor(Date.now() / HOUR) * HOUR;
  const fresh = t => t <= Date.now() && Date.now() - t < 30 * MIN;

  function stamp(t, zone, interval){
    const format = opt => new Intl.DateTimeFormat('pt-BR', {
      hour:'2-digit', minute:'2-digit', timeZone:zone || 'UTC', ...opt
    });
    try {
      return format({day:'2-digit',month:'2-digit'}).format(t) +
        (interval ? '–' + format().format(t + HOUR) : '') + (!zone ? ' UTC' : '');
    } catch (_) { return stamp(t, null, interval); }
  }

  async function get(url, task, png = false){
    const control = new AbortController(), abort = () => control.abort();
    task.signal.addEventListener('abort', abort, {once:true});
    const timer = setTimeout(abort, 12000);
    try {
      if(task.signal.aborted) throw Error('cancelado');
      const res = await fetch(url, {signal:control.signal, mode:'cors', credentials:'omit',
        redirect:'error', referrerPolicy:'no-referrer', cache:png ? 'default' : 'no-store'});
      if(!res.ok) throw Error('rede');
      if(!png) return await res.json();
      const blob = await res.blob();
      if(blob.type !== 'image/png' || blob.size > 2e6) throw Error('imagem');
      const img = new Image(), src = URL.createObjectURL(blob);
      try {
        img.src = src;
        await img.decode();
        if(img.naturalWidth !== 512 || img.naturalHeight !== 512) throw Error('dimensão');
        return img;
      } finally { URL.revokeObjectURL(src); }
    } finally { clearTimeout(timer); task.signal.removeEventListener('abort', abort); }
  }

  // Amostras regionais, espaçadas em função do enquadramento inicial. Usa as
  // coordenadas de grade devolvidas pelo modelo, sem corrigir a altitude local.
  async function grid(map, {lat, lon}, task){
    const {clientWidth:w, clientHeight:h} = map.getContainer();
    const deg = 360 / (512 * 2 ** map.getZoom()), cos = Math.cos(lat * RAD);
    const dx = clamp(w * .32 * deg * cos, .11, 1.5) / cos;
    const dy = clamp(h * .29 * deg * cos, .11, 1.5);
    const latitude = [], longitude = [];
    for(const y of [1,0,-1]) for(const x of [-1,0,1]){
      latitude.push(clamp(lat + dy * y, -85, 85).toFixed(2));
      longitude.push(wrap(lon + dx * x).toFixed(2));
    }
    const params = new URLSearchParams({
      latitude, longitude, elevation:latitude.map(() => 'nan'), cell_selection:'nearest',
      models:'best_match', hourly:'precipitation,temperature_2m,wind_speed_10m,wind_direction_10m',
      timezone:'GMT', timeformat:'unixtime', past_hours:24, forecast_hours:74
    });
    const rows = await get('https://api.open-meteo.com/v1/forecast?' + params, task);
    if(!Array.isArray(rows)) throw Error('formato');
    const points = new Map();
    for(const row of rows){
      const {latitude:y, longitude:x, hourly, hourly_units:units} = row || {};
      if(!Number.isFinite(x) || !Number.isFinite(y) || Math.abs(x) > 180 || Math.abs(y) > 85 ||
         Math.abs(wrap(x - lon)) > dx + .5 || Math.abs(y - lat) > dy + .5 ||
         !Array.isArray(hourly?.time) || units?.time !== 'unixtime' || row.utc_offset_seconds !== 0 ||
         hourly.time.some((v,i,a) => !Number.isSafeInteger(v) || v % 3600 || (i > 0 && v <= a[i-1]))) continue;
      points.set([x,y].join(','), {x, y, hourly, units});
    }
    if(!points.size) throw Error('grade');
    return [...points.values()];
  }

  function sample({hourly, units}, mode, t){
    const [field, unit] = FIELDS[mode];
    // Open-Meteo registra o acumulado na extremidade final da hora.
    const i = hourly.time.indexOf((mode === 'rain' ? t + HOUR : t) / 1000);
    const v = hourly[field]?.[i], dir = hourly.wind_direction_10m?.[i];
    if(i < 0 || units[field] !== unit || !Number.isFinite(v) || hourly[field].length !== hourly.time.length ||
       (mode === 'temp' ? v < -100 || v > 65 : v < 0) || (mode === 'wind' && v > 500)) return;
    if(mode === 'rain') return {
      label:v === 0 ? '0' : v < .1 ? '<0,1' : v.toFixed(1).replace('.', ','),
      color:v === 0 ? '#edf4fa' : v < 1 ? '#addcfd' : v < 5 ? '#2466bb' : '#44399b',
      dark:v >= 1
    };
    if(mode === 'temp') return {
      label:Math.round(v) + '°', color:v < 12 ? '#a9d8fa' : v < 22 ? '#b1eadc' :
        v < 28 ? '#ffdf82' : v < 34 ? '#ffb06e' : '#b33d35', dark:v >= 34
    };
    return {label:String(Math.round(v)), color:v < 10 ? '#b2e6ce' : v < 25 ? '#84d6e3' :
      v < 45 ? '#3861a9' : '#663a9c', dark:v >= 25,
      toward:v >= 1 && units.wind_direction_10m === '°' && Number.isFinite(dir) &&
        dir >= 0 && dir <= 360 ? dir + 180 : null};
  }

  function label(value){
    const el = document.createElement('span');
    el.style.cssText = 'position:absolute;left:0;top:0;border:2px solid #fff;border-radius:16px;' +
      'box-shadow:0 1px 4px #0b243955;padding:2px 7px;font:750 14px/18px Overpass,system-ui,sans-serif;' +
      'white-space:nowrap;background:' + value.color + ';color:' + (value.dark ? '#fff' : '#112c45');
    el.textContent = value.label;
    if(value.toward != null){
      const arrow = document.createElement('span');
      arrow.style.cssText = 'display:inline-block;margin-right:4px;font:bold 16px/16px sans-serif';
      arrow.textContent = '↑';
      el.prepend(arrow);
    }
    return el;
  }

  // https://www.rainviewer.com/api/weather-maps-api.html
  // Exibe apenas mosaicos passados, recentes e consecutivos. Um salto na
  // sequência não pode parecer uma mudança de velocidade da chuva.
  function timeline(data){
    if(data?.host !== HOST || !Number.isSafeInteger(data.generated) ||
       !fresh(data.generated * 1000) || !Array.isArray(data.radar?.past)) return [];
    const times = new Map();
    for(const item of data.radar.past){
      if(Number.isSafeInteger(item?.time) && item.time <= data.generated &&
         typeof item.path === 'string' && /^\/v2\/radar\/[0-9a-f]{8,64}$/.test(item.path))
        times.set(item.time * 1000, item.path);
    }
    const list = [...times].sort((a,b) => a[0] - b[0]).slice(-6);
    if(!fresh(list.at(-1)?.[0])) return [];
    for(let i = list.length - 1; i > 0; i--){
      if(list[i][0] - list[i-1][0] !== 10 * MIN) return list.slice(i);
    }
    return list;
  }

  // Um mosaico por quadro, centrado em coordenadas arredondadas a meio grau.
  // Cada lado ocupa 1/2^z do mundo Web Mercator, mesmo no tamanho de 512 px.
  function region(map, {lat, lon}){
    const {clientWidth:w, clientHeight:h} = map.getContainer();
    const z = clamp(Math.floor(map.getZoom() - Math.log2(Math.max(w,h) / 512) - .5), 3, 7);
    const x = clamp(Math.round(lon * 2) / 2, -179.5, 179.5), y = Math.round(lat * 2) / 2;
    const half = 180 / 2 ** z;
    const edge = d => Math.atan(Math.sinh(Math.asinh(Math.tan(y * RAD)) + d * RAD)) / RAD;
    const n = edge(half), s = edge(-half);
    return {path:'/512/' + z + '/' + y.toFixed(1) + '/' + x.toFixed(1),
      coordinates:[[x-half,n],[x+half,n],[x+half,s],[x-half,s]]};
  }

  function create(map, callback){
    let state, current, task, expiry, closed = false, last;
    const cache = {}, labels = document.createElement('div');
    labels.className = 'ponto-amostras';
    labels.style.cssText = 'position:absolute;inset:0;overflow:hidden;pointer-events:none';
    map.getCanvas().after(labels);
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 512;
    const ctx = canvas.getContext('2d');
    let markers = [], caption, ready = !!map.getStyle()?.layers;

    function publish(text, frames = []){
      const key = text + '|' + frames.join(',');
      if(key === last || closed) return;
      last = key;
      callback({text, frames});
    }

    function layout(){
      if(!markers.length) return;
      const {clientWidth:w, clientHeight:h} = map.getContainer();
      const center = map.getCenter().lng;
      const project = (x,y) => map.project([center + wrap(x-center),y]);
      const pin = project(state.lon, state.lat);
      const placed = [];
      for(const {x, y, el, toward} of markers){
        const p = project(x,y);
        el.hidden = p.x < 26 || p.x > w-26 || p.y < 14 || p.y > h-14 ||
          (Math.abs(p.x-pin.x) < 78 && p.y-pin.y > -64 && p.y-pin.y < 28) ||
          placed.some(q => Math.abs(p.x-q.x) < 62 && Math.abs(p.y-q.y) < 31);
        if(el.hidden) continue;
        placed.push(p);
        el.style.transform = 'translate(' + Math.round(p.x) + 'px,' + Math.round(p.y) + 'px) translate(-50%,-50%)';
        if(toward != null) el.firstChild.style.transform = 'rotate(' + (toward-map.getBearing()) + 'deg)';
      }
      publish(caption + (placed.length ? '' : ' · Afaste o mapa ou volte ao ponto.'));
    }

    function drawGrid(){
      markers = [];
      labels.replaceChildren();
      const {mode, t, zone} = state;
      const [,unit,name] = FIELDS[mode];
      const kind = t < nowHour() ? 'Estimativa' : 'Previsão';
      caption = 'Open-Meteo · ' + kind + ' regional · ' + stamp(t,zone,mode === 'rain') + ' · ' + name + ' (' + unit + ')';
      for(const p of current.points){
        const value = sample(p, state.mode, state.t);
        if(!value) continue;
        const el = label(value);
        labels.append(el);
        markers.push({x:p.x, y:p.y, el, toward:value.toward});
      }
      if(markers.length) layout();
      else publish('Open-Meteo · Sem amostras para esta hora.');
    }

    function drawRadar(){
      if(!ready) return;
      const {frames, mask, coordinates} = current;
      const [t,img] = frames.find(([time]) => time === state.t) || frames.at(-1);
      ctx.clearRect(0,0,512,512);
      ctx.drawImage(img,0,0);
      if(mask){
        ctx.globalAlpha = .32;
        ctx.drawImage(mask,0,0);
        ctx.globalAlpha = 1;
      }
      const source = map.getSource(RADAR);
      if(!source){
        const before = map.getStyle().layers.find(l => l.type === 'symbol')?.id;
        map.addSource(RADAR, {type:'canvas', canvas, coordinates, animate:false});
        map.addLayer({id:RADAR, type:'raster', source:RADAR,
          paint:{'raster-opacity':.8,'raster-fade-duration':0}}, before);
      } else {
        source.play();
        source.pause();
      }
      const [[w,n],,[e,s]] = coordinates, bounds = map.getBounds();
      const delta = 360 * Math.round((bounds.getCenter().lng - (e+w)/2) / 360);
      const outside = bounds.getWest() < w+delta || bounds.getEast() > e+delta ||
        bounds.getNorth() > n || bounds.getSouth() < s;
      const coverage = mask ? 'Cinza sem cobertura indicada.' : 'Cobertura desconhecida.';
      const key = outside ? 'Imagem limitada à região do ponto. Aproxime o mapa ou volte ao ponto.' :
        'dBZ azul 20–30, laranja 40, vermelho 50 · ' + coverage;
      publish('RainViewer · Mosaico ' + stamp(t,state.zone) + ' · ' + key, frames.map(f => f[0]));
    }

    function clear(){
      if(!current) return;
      const radar = !!current.frames;
      task?.abort();
      clearTimeout(expiry);
      current = null;
      markers = [];
      labels.replaceChildren();
      if(radar && map.getStyle()){
        if(map.getLayer(RADAR)) map.removeLayer(RADAR);
        if(map.getSource(RADAR)) map.removeSource(RADAR);
      }
    }

    function show(){
      if(current.points) drawGrid();
      else if(current.frames){
        clearTimeout(expiry);
        const at = current.frames.at(-1)[0];
        if(!fresh(at)){
          clear();
          publish('RainViewer · O mosaico expirou. Reabra o radar para atualizar.');
          return;
        }
        expiry = setTimeout(show, at + 30 * MIN - Date.now());
        drawRadar();
      }
    }

    async function load(entry, job){
      const radar = entry.kind === 'radar';
      publish(radar ? 'RainViewer · Buscando mosaicos recentes…' : 'Open-Meteo · Buscando amostras da região…');
      try {
        if(radar){
          const seq = timeline(await get(API,job));
          if(job.signal.aborted) return;
          if(!seq.length){ publish('RainViewer · Sem mosaicos recentes.'); return; }
          const {path, coordinates} = region(map,state);
          const tile = p => get(HOST + p + path + '/2/0_0.png', job, true);
          const [time, latest] = seq.pop();
          const [image, mask] = await Promise.all([tile(latest),
            get(HOST + '/v2/coverage/0' + path + '/0/0_0.png', job, true).catch(() => null)]);
          if(job.signal.aborted) return;
          Object.assign(entry, {coordinates, mask, frames:[[time,image]]});
          show();
          const frames = entry.frames.slice();
          while(seq.length && !job.signal.aborted){
            const [t, p] = seq.pop();
            const img = await tile(p).catch(() => null);
            if(!img) break;
            frames.unshift([t,img]);
          }
          entry.frames = frames;
        } else entry.points = await grid(map,state,job);
        if(job.signal.aborted) return;
        cache[entry.kind] = entry;
        show();
      } catch (_) {
        if(job.signal.aborted) return;
        job.abort();
        publish(radar ? 'RainViewer · Radar indisponível.' : 'Open-Meteo · Grade indisponível.');
      }
    }

    function set(next){
      if(closed) return;
      state = next;
      const {mode, t, lat, lon} = state;
      const kind = mode === 'radar' ? 'radar' : Object.hasOwn(FIELDS, mode) ? 'grid' : '';
      let message = '';
      if(!Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat) > 85 || Math.abs(lon) > 180)
        message = 'Camada indisponível nesta região.';
      else if(kind === 'radar' && Math.abs(lat) > 70)
        message = 'RainViewer · Fora da região atendida.';
      else if(kind === 'grid' && (!Number.isFinite(t) || t < nowHour()-24*HOUR || t > nowHour()+72*HOUR))
        message = 'Open-Meteo · Grade disponível de 24 h atrás até 72 h à frente.';
      if(!kind || message){
        clear();
        publish(kind ? message : '');
        return;
      }
      const key = [kind, lat, lon].join('/');
      const cached = cache[kind], ttl = (kind === 'radar' ? 5 : 30) * MIN;
      if(current?.key === key && Date.now() - current.at < ttl){ show(); return; }
      clear();
      if(cached?.key === key && Date.now() - cached.at < ttl){
        current = cached;
        show();
      } else {
        current = {kind, key, at:Date.now()};
        task = new AbortController();
        load(current, task);
      }
    }

    function styleReady(){
      ready = true;
      if(current?.frames) show();
    }
    function moved(){
      if(current?.frames) show();
    }
    map.on('style.load', styleReady);
    map.on('move', layout);
    map.on('moveend', moved);
    map.on('resize', layout);
    function destroy(){
      if(closed) return;
      closed = true;
      map.off('style.load', styleReady);
      map.off('move', layout);
      map.off('moveend', moved);
      map.off('resize', layout);
      clear();
      labels.remove();
    }
    return {set, destroy};
  }
  return {create};
})();
