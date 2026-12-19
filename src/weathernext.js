/* Comparação pessoal sob demanda. Sem gravar no histórico, sem combinar com alertas.
   Um percentil de volume não determina a probabilidade de chuva. */
const WeatherNext = (() => {
  const model = 'google_weathernext3_ensemble_mean';
  const base = 'https://ensemble-api.open-meteo.com/';
  const fields = ['precipitation','precipitation_p10','precipitation_p50','precipitation_p90','temperature_2m','dew_point_2m','wind_speed_10m','cloud_cover'];
  let key = '', generation = 0, expiry;
  const panel = $('#wn-panel'), out = $('#wn-result'), button = $('#wn-check');
  const point = () => S.trip?.pts[S.scrub];
  function sync(){
    const p = point();
    panel.hidden = !p || S.demo || p.past === true || Live.on();
    const next = panel.hidden ? '' : [S.routeId, S.scrub, Math.floor(p.t / HOUR), Math.round(p.t / HOUR)].join('/');
    if(next !== key){
      clearTimeout(expiry);
      key = next; generation++; out.textContent = ''; button.disabled = false;
    }
    if(p) button.textContent = 'Consultar km ' + nf(Math.round(p.km)) + ' · ' + hhmm(p.t);
  }
  function read(j, time){
    const h = j.hourly, units = j.hourly_units;
    if(!Array.isArray(h?.time) || units?.time !== 'unixtime') return null;
    const start = Math.floor(time / HOUR) * HOUR;
    const end = h.time.indexOf((start + HOUR) / 1000), instant = h.time.indexOf(Math.round(time / HOUR) * 3600);
    const val = (name, unit, idx, lo = 0, hi = Infinity) => {
      const v = h[name]?.[idx];
      return units[name] === unit && Number.isFinite(v) && v >= lo && v <= hi ? v : null;
    };
    const mm = fields.slice(0,4).map(f => val(f, 'mm', end));
    const qs = mm.slice(1).filter(x => x !== null);
    if(qs.some((x,i) => i && x < qs[i-1])) mm.fill(null,1);
    const aux = [val(fields[4],'°C',instant,-100,65),val(fields[5],'°C',instant,-110,60),val(fields[6],'km/h',instant),val(fields[7],'%',instant,0,100)];
    if([...mm,...aux].every(x => x === null)) return null;
    return {start, mm, aux};
  }
  async function check(){
    sync();
    if(!key || button.disabled) return;
    const p = point(), sm = S.samples[S.scrub], run = ++generation;
    const days = Math.floor((p.t + HOUR) / DAY) - Math.floor(Date.now() / DAY) + 1;
    if(days > 16 || days < 1){ out.textContent = 'Fora do prazo de consulta.'; return; }
    if(Budget.wait(1)){ out.textContent = 'Limite local de consultas atingido.'; return; }
    clearTimeout(expiry);
    button.disabled = true; out.textContent = 'Consultando WeatherNext 3…';
    try{
      const params = new URLSearchParams({latitude: sm.lat.toFixed(4), longitude: sm.lon.toFixed(4),
        hourly: fields.join(','), models: model, forecast_days: days, timeformat: 'unixtime'});
      const [j, meta] = await Promise.all([getJSON(base + 'v1/ensemble?' + params),
        getJSON(base + 'data/' + model + '/static/meta.json', {timeout: 6000}).catch(() => null)]);
      Budget.spend(1);
      if(run !== generation) return;
      const r = read(j,p.t);
      if(!r){ out.textContent = 'Sem dados para essa hora.'; return; }
      const fmt = (v,u) => v == null ? 'sem dado' : nf(v,1) + u;
      const lines = ['Km ' + nf(Math.round(p.km)) + ' · ' + new Date(r.start).toLocaleDateString('pt-BR') + ' · ' + hhmm(r.start) + '–' + hhmm(r.start + HOUR),
        'Chuva na hora · média ' + fmt(r.mm[0], ' mm') + ' · mediana ' + fmt(r.mm[2], ' mm'),
        'P10 ' + fmt(r.mm[1], ' mm') + ' · P90 ' + fmt(r.mm[3], ' mm') + '. São volumes. A chance de chuva é desconhecida nesta consulta.',
        'Na hora mais próxima · temperatura ' + fmt(r.aux[0],' °C') + ' · orvalho ' + fmt(r.aux[1],' °C') +
        ' · vento médio ' + fmt(r.aux[2],' km/h') + ' · nuvens ' + fmt(r.aux[3],'%')];
      const init = meta?.last_run_initialisation_time * 1000, avail = meta?.last_run_availability_time * 1000;
      if(init > 0 && init <= avail && avail <= Date.now()){
        const date = t => new Date(t).toLocaleString('pt-BR', {dateStyle:'short',timeStyle:'short'});
        lines.push('Última rodada informada pelo serviço · ' + date(init) + ', disponível em ' + date(avail) + '. A série pode combinar rodadas.');
      } else lines.push('Rodada sem confirmação.');
      lines.push('Consulta às ' + hhmm(Date.now()) + '.');
      out.textContent = lines.join('\n');
      expiry = setTimeout(() => {
        if(run === generation) out.textContent = 'A consulta expirou. Consulte novamente.';
      }, HOUR / 2);
    }catch(_){ if(run === generation) out.textContent = 'WeatherNext 3 indisponível agora. A previsão da viagem segue independente.'; }
    finally{ if(run === generation) button.disabled = false; }
  }
  button.addEventListener('click',check);
  return {sync, read, check};
})();
