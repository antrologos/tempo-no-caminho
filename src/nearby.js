/* Observações pontuais, sem efeito nos avisos. A proximidade de uma estação
   não resolve o microclima da vertente ou a visibilidade real na pista. */
const Nearby = (() => {
  const ordinary = {radius:5000, height:100, lifetime:HOUR};
  const rugged = {radius:2000, height:50, lifetime:30*MIN};
  const timestamp = value => typeof value === 'string' && /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/.test(value)
    ? Date.parse(value) : NaN;
  const inRange = (n,lo,hi) => Number.isFinite(n) && n >= lo && n <= hi;
  const inBrazil = o => inRange(o.lat,-35,6) && inRange(o.lon,-75,-28);
  const valid = o => o && typeof o.id === 'string' && /^[A-Z][A-Z0-9]{3}$/.test(o.id) &&
    inRange(o.lat,-90,90) && inRange(o.lon,-180,180) && inRange(o.alt,-500,6000) &&
    (o.country !== 'BR' || inBrazil(o)) && Number.isFinite(o.time);

  function decode(snap, now){
    const generated = timestamp(snap?.generated_at);
    if(!snap || snap.schema !== 1 || snap.source !== 'NOAA-AWC' ||
      !inRange(generated, now-HOUR, now) || !Array.isArray(snap.stations) || snap.stations.length > 600) return [];
    const result = [], seen = new Set();
    function accept(row, country, time){
      if(!row || !inRange(time, now-HOUR, generated) || !['SPECI','METAR'].includes(row.kind)) return;
      const {id, lat, lon, alt, metres, bound, fog, mist} = row;
      const o = {id, name:id, country, lat, lon, alt, metres, bound, fog, mist, time, fogType:row.fog_type,
        low:metres < 2000 && !['above','atleast'].includes(bound), source:'NOAA/AWC', kind:row.kind};
      if(!valid(o) || !Number.isInteger(metres) || typeof fog !== 'boolean' || typeof mist !== 'boolean') return;
      if(!(bound === 'min' && metres === 10000 || bound === 'max' && metres === 0 ||
        ['', 'below', 'above', 'atleast'].includes(bound) && inRange(metres,1,96561))) return;
      if(seen.has(id)) return false; // Retransmissão ou revisão ambígua.
      seen.add(id);
      result.push(o);
    }
    for(const row of snap.stations){
      if(accept(row,'BR',timestamp(row?.observed_at)) === false) return [];
    }
    if(Array.isArray(snap.international) && snap.international.length <= 10000){
      for(const row of snap.international){
        if(!Array.isArray(row) || row.length !== 11) continue;
        const [id,country,lat,lon,alt,seconds,kind,metres,bound,fog_type,mist] = row;
        if(typeof country !== 'string' || !/^[A-Z]{2}$/.test(country) || country === 'BR' ||
          !Number.isSafeInteger(seconds) || !['','FG','MIFG','BCFG','PRFG','FZFG'].includes(fog_type)) continue;
        if(accept({id,lat,lon,alt,kind,metres,bound,fog_type,fog:!!fog_type,mist},country,seconds*1000) === false) return [];
      }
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
    // Eliminar faixas de latitude inteiras antes de cruzar milhares de estações
    // com o perfil. O meridiano de 180° não interrompe a busca por proximidade.
    let south = Infinity, north = -Infinity;
    for(const p of points){
      if(inRange(p.lat,-90,90) && inRange(p.lon,-180,180)){
        south = Math.min(south, p.lat); north = Math.max(north, p.lat);
      }
    }
    for(const obs of rows){
      if(!valid(obs) || !inRange(obs.lat,south-.05,north+.05) || !inRange(obs.time,now-HOUR,now)) continue;
      // Escolher o local mais próximo ANTES de testar a cota. Assim não
      // transferimos uma medição do aeroporto para um km distante na mesma cota.
      let best, distance = Infinity;
      for(const p of points){
        if(!inRange(p.lat,-90,90) || !inRange(p.lon,-180,180) || !Number.isFinite(p.d) || Math.abs(p.lat-obs.lat) > .05) continue;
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
  return {decode, nearby, applicable, inBrazil};
})();
