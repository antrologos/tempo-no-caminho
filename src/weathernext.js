/* Consulta pessoal e temporária. Apenas o navegador pede os dados, sem chave
   ou histórico. Os percentis da hora não identificam a chance de chuva. */
const WeatherNext = (() => {
  const model = 'google_weathernext3_ensemble_mean';
  const base = 'https://ensemble-api.open-meteo.com/';
  const variables = [
    ['precipitation','mm',0,Infinity],
    ['temperature_2m','°C',-100,65],
    ['wind_speed_10m','km/h',0,500]
  ];
  const fields = [...variables.flatMap(([v]) => [v,v+'_p10',v+'_p50',v+'_p90']), 'dew_point_2m','cloud_cover'];

  function read(j, time){
    const h = j?.hourly, units = j?.hourly_units;
    if(!Number.isFinite(time) || !Array.isArray(h?.time) || units?.time !== 'unixtime' ||
       h.time.some((s,i)=>!Number.isSafeInteger(s) || s%3600 || (i && s<=h.time[i-1]))) return null;
    const start = Math.floor(time / HOUR) * HOUR, at = Math.round(time / HOUR) * HOUR;
    const end = h.time.indexOf((start + HOUR) / 1000), instant = h.time.indexOf(at / 1000);
    const val = (name, unit, idx, lo, hi) => {
      const v = h[name]?.[idx];
      return idx >= 0 && Array.isArray(h[name]) && h[name].length===h.time.length &&
        units[name] === unit && Number.isFinite(v) && v >= lo && v <= hi ? v : null;
    };
    const series = variables.map(([name, unit, lo, hi], i) => {
      const values = ['','_p10','_p50','_p90'].map(s => val(name+s,unit,i ? instant : end,lo,hi));
      const qs = values.slice(1).filter(Number.isFinite);
      if(qs.some((x,k) => k && x < qs[k-1])) values.fill(null,1);
      return values;
    });
    const dew = val('dew_point_2m','°C',instant,-110,60), clouds = val('cloud_cover','%',instant,0,100);
    if(!series.flat().some(Number.isFinite) && dew === null && clouds === null) return null;
    return {start, at, mm:series[0], series, dew, clouds};
  }

  async function query(points, byHour, signal){
    const radius = byHour ? 3 : 0;
    const first = Math.min(...points.map(p => p.t)), last = Math.max(...points.map(p => p.t));
    const limit = Math.floor(Date.now()/DAY)*DAY+15*DAY;
    if(!Number.isFinite(first) || !Number.isFinite(last) || first+HOUR >= limit || last < Date.now()-HOUR)
      throw new AppError('Este horário está fora do período disponível. Escolha outra data.');
    const start = isoUTC(first-radius*HOUR), end = isoUTC(Math.min(limit-1,last+(radius+1)*HOUR));
    const cost = n => Math.ceil(n*fields.length/10);
    if(Budget.wait(cost(points.length))) throw new AppError('Limite de consultas atingido. Tente mais tarde.');
    const values = [];
    for(let k=0;k<points.length;k+=10){
      const group=points.slice(k,k+10), coords=key=>group.map(p=>p[key].toFixed(4)).join(',');
      const q = new URLSearchParams({models:model,hourly:fields.join(','),latitude:coords('lat'),longitude:coords('lon'),
        timeformat:'unixtime',timezone:'GMT',start_date:start,end_date:end});
      Budget.spend(cost(group.length));
      const doc = await getJSON(base+'v1/ensemble?'+q,{signal});
      const list = Array.isArray(doc) ? doc : [doc];
      if(list.length !== group.length) throw Error('Locais divergentes');
      for(const [i,item] of list.entries()){
        const point=group[i];
        if(!Number.isFinite(item?.latitude) || !Number.isFinite(item?.longitude) || item.utc_offset_seconds!==0 ||
           Math.abs(item.latitude)>90 || Math.abs(item.longitude)>180 ||
           hav([item.longitude,item.latitude],[point.lon,point.lat])>25000 || (item.location_id!=null && item.location_id!==i))
          throw Error('Grade incompatível');
        for(let d=-radius;d<=radius;d++){
          const time=point.t+d*HOUR;
          values.push({point, time, passage:d===0, data:read(item,time)});
        }
      }
    }
    return values;
  }
  async function runInfo(signal){
    const meta=await getJSON(base+'data/'+model+'/static/meta.json',{signal,timeout:6000});
    const init=meta?.last_run_initialisation_time*1000, avail=meta?.last_run_availability_time*1000;
    return init>0 && init<=avail && avail<=Date.now() ? {init,avail} : null;
  }
  return {read,query,runInfo};
})();
