/* Downloads nacionais, sem coordenadas ou credenciais. Não entram no cache da viagem. */
const Snapshots = (() => {
  const base = 'https://raw.githubusercontent.com/antrologos/tempo-no-caminho/meteo-agora/';
  const channels = {visibility:'NOAA-AWC', lightning:'NOAA GOES-19 GLM-L2-LCFA'};
  async function get(name,{signal}={}){
    if(!Object.hasOwn(channels,name)) throw new Error('Fonte inválida');
    const ctl = new AbortController(), stop = () => ctl.abort();
    if(signal?.aborted) stop();
    signal?.addEventListener('abort',stop,{once:true});
    const timer = setTimeout(stop,15000);
    try{
      const res = await fetch(base + name + '.json?t=' + Math.floor(Date.now() / (5*MIN)), {
        credentials:'omit', referrerPolicy:'no-referrer', cache:'no-store', redirect:'error', signal:ctl.signal
      });
      if(!res.ok || Number(res.headers.get('Content-Length')) > 1800000) throw new Error('Boletim indisponível');
      const snapshot = await res.json();
      const when = Date.parse(snapshot?.generated_at);
      if(snapshot?.schema !== 1 || snapshot.source !== channels[name] || !Number.isFinite(when) ||
         !/Z$/.test(snapshot.generated_at) || when > Date.now() || Date.now()-when > HOUR)
        throw new Error('Boletim inválido ou expirado');
      return snapshot;
    }finally{
      clearTimeout(timer); signal?.removeEventListener('abort',stop);
    }
  }
  return {get};
})();
