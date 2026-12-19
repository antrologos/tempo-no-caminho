/* Observação óptica de uma região. Sem inferência sobre impacto no solo, risco ou probabilidade. */
const Lightning = (() => {
  const MAX_AGE = 20 * MIN, RANGE = 20000;
  const checkbox = $('#pref-lightning'), box = $('#lightning');
  let data = null, request = null, next = 0, timer, failed = false, mini = '';
  const utc = s => typeof s === 'string' && s.endsWith('Z') ? Date.parse(s) : NaN;
  const inBounds = (lat,lon) => Number.isFinite(lat) && Number.isFinite(lon) && lat >= -35 && lat <= 6 && lon >= -75 && lon <= -33;
  function analyse(d, points, now){
    if(!d || d.schema !== 1 || d.source !== 'NOAA GOES-19 GLM-L2-LCFA' || !Array.isArray(d.flashes) ||
       d.flashes.length > 25000 || !['complete','partial'].includes(d.coverage) ||
       d.expected !== 30 || !Number.isInteger(d.received) || d.received < 1 || d.received > d.expected) return null;
    const begin = utc(d.window_start), end = utc(d.window_end), latest = utc(d.latest_at), gen = utc(d.generated_at);
    if(!(gen <= now && end <= gen && end-begin === 10*MIN && latest <= end && latest > begin && now-latest < MAX_AGE)) return null;
    const pts = points.filter(p => inBounds(p.lat,p.lon));
    if(!pts.length) return null;
    const south = Math.min(...pts.map(p=>p.lat)) - .19, north = Math.max(...pts.map(p=>p.lat)) + .19;
    const west = Math.min(...pts.map(p=>p.lon)) - .23, east = Math.max(...pts.map(p=>p.lon)) + .23;
    let count = 0, last = 0, expire = latest + MAX_AGE, partial = d.coverage !== 'complete' ||
      d.received !== d.expected || pts.length !== points.length || now-begin >= MAX_AGE || latest !== end;
    for(const row of d.flashes){
      if(!Array.isArray(row) || row.length !== 3){ partial = true; continue; }
      const [seconds,lat,lon] = row, time = seconds * 1000;
      if(!Number.isFinite(seconds) || !inBounds(lat,lon) || time < begin || time > latest){ partial = true; continue; }
      if(now-time >= MAX_AGE || lat < south || lat > north || lon < west || lon > east) continue;
      if(!pts.some(p=> Math.abs(lat-p.lat)<.19 && Math.abs(lon-p.lon)<.23 && hav([lon,lat],[p.lon,p.lat])<=RANGE)) continue;
      count++; last=Math.max(time,last); expire=Math.min(expire,time+MAX_AGE);
    }
    return {count,last,latest,begin,expire,partial};
  }
  function describe(summary, now){
    if(!summary) return 'Atividade elétrica sem dados recentes. Não é possível excluir raios.';
    const age = ms => Math.max(0, Math.floor((now-ms)/MIN));
    const when = summary.count ? ' Sinal mais recente há ' + age(summary.last) + ' min.' : '';
    const where = ' perto do trajeto (até 20 km)';
    const observed = summary.count ? 'Atividade elétrica detectada' + where + '.' + when +
      ' Pode ocorrer entre nuvens ou atingir o solo.' :
      'Sem detecção' + where + ' nos arquivos recebidos. Isso não exclui raios.';
    return observed + ' Último boletim há ' + age(summary.latest) + ' min.' +
      (summary.partial ? ' Cobertura parcial.' : '');
  }
  function corridor(trip,route,now){
    if(!route || !trip || !Number.isFinite(trip.dep) || !(trip.k > 0)) return [];
    const gps = Number.isFinite(S.liveDistance);
    if(!gps && (trip.arr < now || trip.dep > now+30*MIN)) return [];
    // A posição atual pode estar quilômetros antes da próxima amostra.
    const elapsed = gps ? Traf.tAtDist(route,S.liveDistance) : (now-trip.dep)/(1000*trip.k);
    const start = gps ? elapsed : Math.max(0, elapsed, S.samples?.[trip.first||0]?.t || 0);
    const end = Math.min(route.dur, elapsed+1800/trip.k);
    if(start>end || !Number.isFinite(end)) return [];
    const points = [];
    if(gps) points.push(pointAtDist(route,S.liveDistance));
    let hint = 0;
    for(let t=start;t<end;t+=30){
      const p=pointAt(route,t,hint);
      hint=p.vi;
      if(!gps || p.dist>=S.liveDistance) points.push(p);
    }
    const last=pointAt(route,end,hint);
    if(!gps || last.dist>=S.liveDistance) points.push(last);
    return points;
  }
  function display(text,hit=false,brief=text){
    box.hidden = !text;
    box.classList.toggle('active-storm',hit);
    const detail = $('#lightning-detail');
    detail.hidden = !text;
    const value = text ? 'GOES-19 · NOAA. ' + text : '';
    if(value !== detail.textContent) detail.textContent = value;
    if(brief !== box.textContent) box.textContent = brief;
  }
  function cancel(){
    if(request){ request.abort(); next=0; }
    request=null;
  }
  async function refresh(){
    const current=request=new AbortController();
    next=Date.now()+5*MIN;
    try{
      const item = await Snapshots.get('lightning',{signal:current.signal});
      if(request !== current) return;
      data=item; failed=false;
    }catch(_){
      if(request !== current) return;
      failed=true;
    }finally{
      if(request === current){
        request=null;
        if(Live.on()) Live.render(); else sync();
      }
    }
  }
  function sync(){
    if(!checkbox || !box) return;
    clearTimeout(timer); mini='';
    if(!checkbox.checked || document.hidden || S.demo || !S.trip || !S.route || Live.on() && Live.etaPaused()){
      cancel(); display(''); return;
    }
    const now=Date.now(), points=corridor(S.trip,S.route,now);
    if(!points.length || !points.some(p=>inBounds(p.lat,p.lon))){ cancel(); display(''); return; }
    if(!request && now>=next) refresh();
    const result=analyse(data,points,now);
    if(result?.count) mini='Atividade elétrica perto do trajeto · GOES-19, há ' + Math.floor((now-result.last)/MIN) + ' min.';
    if(request && !data) display('Buscando atividade elétrica nos próximos 30 min de trajeto…');
    else {
      const warning = failed ? 'Falha ao atualizar. ' : '';
      const brief = !result ? 'Sem informação recente sobre raios.' :
        (result.count ? 'Relâmpagos a até 20 km do trajeto há ' + Math.floor((now-result.last)/MIN) + ' min. O sinal pode vir de dentro das nuvens.' :
        'Sem relâmpagos detectados perto do caminho. Ainda pode haver raios.') +
        (result.partial ? ' Cobertura parcial.' : '');
      display(warning + 'Trecho dos próximos 30 min. ' + describe(result,now),!!result?.count,warning + brief);
    }
    timer=setTimeout(()=>{ if(Live.on()) Live.render(); else sync(); },
        Math.max(500,Math.min(MIN,result ? result.expire-now : MIN)));
  }
  if(checkbox && box){
    checkbox.checked = Prefs.get().lightning !== false;
    checkbox.addEventListener('change',()=>{
      Prefs.set({lightning:checkbox.checked});
      if(!checkbox.checked){ data=null; next=0; failed=false; }
      if(Live.on()) Live.render(); else sync();
    });
    document.addEventListener('visibilitychange',()=>sync());
  }
  return {analyse,describe,corridor,sync,mini:()=>mini};
})();
