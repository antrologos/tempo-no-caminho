/* A chave, a permissão de uso do mapa e o limite de chamadas ficam no Caminho.
   O Ponto recebe apenas horas da Weather API. Não gravar essas séries em disco. */
const PointGoogle = (() => {
  const limit = (now = Date.now()) => PointTime.today(now) + 168 * HOUR;
  const cache = new Map(), ttl = 55 * 60000;
  const fields = Object.keys(PointWeather.fields);
  const instant = s => typeof s === 'string' &&
    /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)$/.test(s) ? Date.parse(s) : NaN;
  const scaled = (v, unit, factors) => {
    const factor = unit == null ? 1 : factors[unit];
    return Number.isFinite(v) && v >= 0 && Number.isFinite(factor) ? v * factor : null;
  };
  const speed = v => scaled(v?.value, v?.unit,
    {KILOMETERS_PER_HOUR:1, MILES_PER_HOUR:1.609344, METERS_PER_SECOND:3.6});
  const mm = v => scaled(v?.quantity, v?.unit, {MILLIMETERS:1, INCHES:25.4});
  const celsius = v => !Number.isFinite(v?.degrees) ? null :
    v.unit === 'FAHRENHEIT' ? (v.degrees - 32) / 1.8 :
      v.unit == null || v.unit === 'CELSIUS' ? v.degrees : null;
  // Categorias equivalentes usadas pelos avisos do Ponto. Não inferir uma
  // probabilidade, um volume ou uma trovoada a partir de um valor ausente.
  const codes = new Map(Object.entries({
    CLEAR:0, MOSTLY_CLEAR:1, PARTLY_CLOUDY:2, MOSTLY_CLOUDY:3, CLOUDY:3, FOG:45,
    LIGHT_RAIN:61, RAIN:63, HEAVY_RAIN:65, HEAVY_RAIN_TO_RAINSTORM:65,
    LIGHT_RAIN_SHOWERS:80, RAIN_SHOWERS:81, HEAVY_RAIN_SHOWERS:82,
    LIGHT_SNOW:71, SNOW:73, HEAVY_SNOW:75, LIGHT_SNOW_SHOWERS:85, HEAVY_SNOW_SHOWERS:86,
    RAIN_AND_SNOW:69, FREEZING_RAIN:66, SLEET:79, HAIL:89, HAIL_SHOWERS:89,
    THUNDERSTORM:95, THUNDERSHOWER:95, LIGHT_THUNDERSTORM_RAIN:95,
    SCATTERED_THUNDERSTORMS:95, HEAVY_THUNDERSTORM:97
  }));
  function values(h){
    const precip = h.precipitation, snow = mm(precip?.snowQpf);
    const type = typeof h.weatherCondition?.type === 'string' ? h.weatherCondition.type : null;
    const code = codes.get(type) ?? null;
    const result = {
      rain:mm(precip?.qpf), chance:precip?.probability?.percent,
      // O QPF já inclui toda a água. A espessura de neve é um indicador separado.
      snow:snow == null ? null : snow / 10,
      temp:celsius(h.temperature), feel:celsius(h.feelsLikeTemperature), dew:celsius(h.dewPoint),
      wind:speed(h.wind?.speed), gust:speed(h.wind?.gust), dir:h.wind?.direction?.degrees,
      humid:h.relativeHumidity, cloud:h.cloudCover, uv:h.uvIndex,
      pressure:h.airPressure?.meanSeaLevelMillibars,
      vis:scaled(h.visibility?.distance,h.visibility?.unit,{KILOMETERS:1, MILES:1.609344, METERS:.001}),
      type, code, instantCode:code,
      precipType:typeof precip?.probability?.type === 'string' ? precip.probability.type : null,
      th:Number.isFinite(h.thunderstormProbability) && h.thunderstormProbability >= 0 &&
        h.thunderstormProbability <= 100 ? h.thunderstormProbability : null
    };
    for(const key of fields){
      const [, , min, max] = PointWeather.fields[key], v = result[key];
      if(!Number.isFinite(v) || v < min || v > max) result[key] = null;
    }
    return result;
  }

  function discard(key, cancel=true){
    const item = cache.get(key);
    if(!item) return;
    cache.delete(key);
    clearTimeout(item.timer);
    if(cancel) item.controller.abort();
  }
  function clear(){ for(const key of cache.keys()) discard(key); }
  function check(signal){
    if(signal?.aborted) throw new DOMException('Consulta cancelada.', 'AbortError');
  }

  async function series(lat, lon, end, signal, force){
    const key = lat.toFixed(4) + ',' + lon.toFixed(4), at = Date.now();
    let item = cache.get(key);
    if(force || !item || item.until < end || at < item.at || at - item.at >= ttl){
      discard(key);
      if(cache.size >= 4) discard(cache.keys().next().value);
      // A API pagina de 24 em 24 horas, sempre a partir da hora atual.
      const base = PointTime.today(at), hours = Math.min(168, 24 * Math.ceil((end - base) / DAY));
      const controller = new AbortController();
      item = {at, until:base+hours*HOUR, controller, users:0};
      cache.set(key,item);
      item.timer = setTimeout(() => discard(key), ttl);
      item.timer.unref?.();
      item.promise = Promise.resolve().then(() => {
        check(controller.signal);
        return window.parent.PontoHost.hours(lat,lon,hours,controller.signal);
      }).then(data => {
        if(!Array.isArray(data)) throw new AppError('Resposta inválida.');
        return data;
      });
    }
    item.users++;
    let pending = true;
    const cancel = () => {
      if(pending && --item.users === 0 && cache.get(key) === item) discard(key);
      pending = false;
    };
    signal?.addEventListener('abort',cancel,{once:true});
    try{
      const data = await item.promise;
      check(signal);
      check(item.controller.signal);
      if(Date.now() - item.at >= ttl || Date.now() < item.at) throw new AppError('Previsão expirada.');
      return {data, at:item.at};
    }catch(e){
      check(signal);
      check(item.controller.signal);
      if(cache.get(key) === item) discard(key,false);
      const limited = e?.status === 429 || /HTTP 429|limite mensal/.test(e?.message);
      const error = new AppError(limited ? 'Limite de consultas ao Google atingido.' :
        /HTTP (401|403)/.test(e?.message) ? 'O Google recusou a consulta. Confira a permissão da Weather API na chave do Caminho.' :
        /contador indisponível/.test(e?.message) ? 'Não foi possível conferir a cota. Habilite o armazenamento do site.' :
        'Não foi possível obter a previsão do Google. Confira a conexão e a chave do Caminho.');
      if(limited) error.status = 429;
      throw error;
    }finally{
      if(pending) item.users--;
      signal?.removeEventListener('abort',cancel);
    }
  }

  async function load({lat,lon,start,end,signal,force=false}){
    check(signal);
    if(!Number.isFinite(lat) || Math.abs(lat)>90 || !Number.isFinite(lon) || Math.abs(lon)>180)
      throw new AppError('Coordenadas inválidas.');
    if(![start,end].every(t => Number.isSafeInteger(t) && t%HOUR===0) || start>=end || end-start>17*DAY)
      throw new AppError('Período inválido.');
    const now = Date.now(), base = PointTime.today(now), stop = limit(now);
    const rows = Array.from({length:(end-start)/HOUR},(_,i) => {
      const t = start+i*HOUR;
      return {t, ...Object.fromEntries(fields.map(k => [k,null])), instantCode:null,
        ranges:{rain:null,temp:null,wind:null}, medians:{rain:null,temp:null,wind:null},
        prob:null, elevation:null, origin:null,
        issue:t<base ? 'O Google não fornece histórico nesta consulta.' :
          t>=stop ? 'Além dos sete dias de previsão do Google.' : 'Sem previsão do Google para esta hora.'};
    });
    if(end<=base || start>=stop) return rows;
    const {data,at} = await series(lat,lon,Math.min(end,stop),signal,force);
    check(signal);
    for(const h of data){
      const from = instant(h?.interval?.startTime), to = instant(h?.interval?.endTime);
      if(to !== from + HOUR) continue;
      // A grade do Ponto tem índices UTC inteiros. Em fusos de :30 ou :45,
      // associar o intervalo que contém agora + n horas, mantendo os limites
      // exatos para exibição e sem ratear chuva entre duas horas distintas.
      const t = base + Math.ceil((from-now)/HOUR)*HOUR;
      if(t<base || t>=stop || t<start || t>=end) continue;
      const row = rows[(t-start)/HOUR], v = values(h);
      if(row.origin || !fields.some(key => v[key] !== null)) continue;
      Object.assign(row, v, {origin:'Google', googleAt:at, googleFrom:from, googleTo:to});
      delete row.issue;
    }
    return rows;
  }
  return {load, limit, clear};
})();
