/* Observações pontuais, sem efeito nos avisos. A proximidade de uma estação
   não resolve o microclima da vertente ou a visibilidade real na pista. */
const Nearby = (() => {
  const ordinary = {radius:5000, height:100, lifetime:HOUR};
  const rugged = {radius:2000, height:50, lifetime:30*MIN};
  const timestamp = value => typeof value === 'string' && /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/.test(value)
    ? Date.parse(value) : NaN;
  const inRange = (n,lo,hi) => Number.isFinite(n) && n >= lo && n <= hi;
  const inBrazil = o => inRange(o.lat,-35,6) && inRange(o.lon,-75,-28);
  const valid = o => o && /^[A-Z]{4}$/.test(o.id) && inBrazil(o) &&
    inRange(o.alt,-50,3000) && Number.isFinite(o.time);

  function decode(snap, now){
    const generated = timestamp(snap?.generated_at);
    if(!snap || snap.schema !== 1 || snap.source !== 'NOAA-AWC' ||
      !inRange(generated, now-HOUR, now) || !Array.isArray(snap.stations) || snap.stations.length > 600) return [];
    const result = [], seen = new Set();
    for(const row of snap.stations){
      const time = timestamp(row?.observed_at);
      if(!row || !inRange(time, now-HOUR, generated) || !['SPECI','METAR'].includes(row.kind)) continue;
      const {id, lat, lon, alt, metres, bound, fog, mist} = row;
      const o = {id, name:id, lat, lon, alt, metres, bound, fog, mist, time, fogType:row.fog_type,
        low:metres < 2000, source:'NOAA/AWC', kind:row.kind};
      if(!valid(o) || !Number.isInteger(metres) || typeof fog !== 'boolean' || typeof mist !== 'boolean') continue;
      if(!(bound === 'min' && metres === 10000 || bound === 'max' && metres === 0 ||
        bound === '' && inRange(metres,1,9998))) continue;
      if(seen.has(id)) return []; // Retransmissão ou revisão ambígua.
      seen.add(id);
      result.push(o);
    }
    return result;
  }

  /* Classificar antes de recortar a janela de passagem. A variação de altitude
     local inclui o fundo de vales próximos a uma encosta ou transição de serra. */
  function terrain(points){
    let left = 0;
    return points.map((p,i) => {
      while(left < i && points[left].d < p.d - 1000) left++;
      let steep = !!p.serra;
      for(let j=left; !steep && j<points.length && points[j].d <= p.d+1000; j++){
        const q = points[j];
        steep = !!q.serra || !Number.isFinite(q.h) || Math.abs(q.h-p.h) >= 50;
      }
      return {...p,steep};
    });
  }

  function applicable(points, trip, startM, now){
    if(!Array.isArray(points) || !trip || !Number.isFinite(startM)) return [];
    return terrain(points).map(p => ({...p, eta:trip.dep + p.t*1000*trip.k}))
      .filter(p => p.d >= startM && inRange(p.eta,now-MIN,now+HOUR));
  }

  function nearby(rows, points, now){
    const found = [];
    for(const obs of rows){
      if(!valid(obs) || !inRange(obs.time,now-HOUR,now)) continue;
      // Escolher o local mais próximo ANTES de testar a cota. Assim não
      // transferimos uma medição do aeroporto para um km distante na mesma cota.
      let best, distance = Infinity;
      for(const p of points){
        if(!inBrazil(p) || !Number.isFinite(p.d) || Math.abs(p.lat-obs.lat) > .05) continue;
        const d = hav([p.lon,p.lat], [obs.lon,obs.lat]);
        if(d < distance){ best = p; distance = d; }
      }
      if(!best || !Number.isFinite(best.h)) continue;
      const steep = best.steep || best.serra;
      const policy = steep ? rugged : ordinary;
      const delta = Math.abs(best.h - obs.alt), expires = obs.time + policy.lifetime;
      if(distance > policy.radius || delta > policy.height || now > expires ||
        (best.eta != null && (!inRange(best.eta, now-MIN, expires)))) continue;
      found.push({...obs, distance, km:best.d/1000, delta, steep:!!steep, expires});
    }
    return found.sort((a,b) => Number(b.fog || b.low) - Number(a.fog || a.low) ||
      a.distance - b.distance || b.time - a.time);
  }
  return {decode, nearby, applicable};
})();
