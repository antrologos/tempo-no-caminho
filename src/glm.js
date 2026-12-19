/* Consulta pública independente do cron. Só o horário UTC define os arquivos.
   O navegador baixa a lista do S3 e envia ao worker exclusivamente chaves
   do GOES-19. O aparelho aplica a distância à estrada após a leitura. */
const DirectGLM = (() => {
  const root = 'https://noaa-goes19.s3.amazonaws.com/';
  const step = 20000;
  const name = /^OR_GLM-L2-LCFA_G19_s(\d{14})_e(\d{14})_c(\d{14})\.nc$/;
  function label(ms){
    const d = new Date(ms), y = d.getUTCFullYear();
    const ordinal = Math.floor((ms-Date.UTC(y,0,1))/86400000)+1;
    return y + String(ordinal).padStart(3,'0') + d.toISOString().slice(11,19).replaceAll(':','') + Math.floor(d.getUTCMilliseconds()/100);
  }
  function prefix(ms){
    const stamp = label(ms);
    return 'GLM-L2-LCFA/'+stamp.slice(0,4)+'/'+stamp.slice(4,7)+'/'+stamp.slice(7,9)+'/';
  }
  function inventory(xml, path, slots, now){
    if(!xml || xml.length>1000000 || /<!DOCTYPE/i.test(xml)) throw Error('Catálogo inválido');
    const list = new DOMParser().parseFromString(xml,'application/xml').documentElement;
    const field = (element,tag) => element.getElementsByTagNameNS('*',tag)[0]?.textContent;
    if(list.localName!=='ListBucketResult' || field(list,'Name')!=='noaa-goes19' ||
       field(list,'Prefix')!==path || field(list,'IsTruncated')!=='false') throw Error('Origem desconhecida');
    const files = new Map(), until = label(now);
    for(const node of list.getElementsByTagNameNS('*','Contents')){
      const key=field(node,'Key'), size=Number(field(node,'Size'));
      if(!key?.startsWith(path) || !Number.isSafeInteger(size) || size<=0 || size>4000000) continue;
      const match = name.exec(key.slice(path.length));
      if(!match) continue;
      const [,start,end,made] = match, ms = slots.get(start);
      if(ms==null || prefix(ms)!==path || end!==label(ms+step) || made<end || made>until) continue;
      if(!files.has(ms) || files.get(ms).key<key) files.set(ms,{start:ms,key,size});
    }
    return [...files.values()];
  }
  function select(items,end,limit){
    // Uma amostra por intervalo, priorizando o arquivo mais novo em cada um.
    // Se o limite de bytes for atingido, a leitura permanece explicitamente parcial.
    let remaining=limit===15 ? 7500000 : limit===3 ? 1800000 : 600000;
    const selected = [], used = new Set();
    for(const file of items.sort((a,b)=>b.start-a.start)){
      const bin=Math.floor((end-file.start-step)/(5*MIN/limit));
      if(bin<0 || bin>=limit || used.has(bin) || file.size>remaining) continue;
      used.add(bin);
      selected.push(file);
      remaining-=file.size;
    }
    return selected;
  }
  async function collect({signal,expanded=false}){
    if(signal.aborted || typeof Worker==='undefined') throw Error('Leitura local indisponível');
    const now=Date.now(), end=Math.floor((now-40000)/step)*step;
    const slots = new Map();
    for(let t=end-step;t>=end-5*MIN;t-=step) slots.set(label(t),t);
    const indexes = new Set([...slots.values()].map(prefix)), items=[];
    const ctl = new AbortController();
    let worker;
    const stop = ()=>ctl.abort();
    const timeout=setTimeout(stop,30000);
    signal.addEventListener('abort',stop,{once:true});
    try {
      for(const path of indexes){
        try {
          const r=await fetch(root+'?list-type=2&prefix='+path,{credentials:'omit',referrerPolicy:'no-referrer',
            cache:'no-store',redirect:'error',signal:ctl.signal});
          if([401,403,429].includes(r.status)){ stop(); break; }
          if(!r.ok || Number(r.headers.get('content-length'))>1000000) continue;
          items.push(...inventory(await r.text(),path,slots,now));
        } catch(_){ if(ctl.signal.aborted) break; }
      }
      const limit=navigator.connection?.saveData ? 1 : expanded ? 15 : 3;
      const files=select(items,end,limit);
      if(!files.length || ctl.signal.aborted) throw Error('Sem arquivos recentes');
      return await new Promise((resolve,reject)=>{
        worker=new Worker('./glm-worker.js');
        const fail=()=>reject(Error('Falha na leitura do GOES-19'));
        ctl.signal.addEventListener('abort',fail,{once:true});
        worker.onerror=worker.onmessageerror=fail;
        worker.onmessage=({data})=>data?.received ? resolve(data) : fail();
        worker.postMessage({files,end});
      });
    } finally {
      clearTimeout(timeout);
      signal.removeEventListener('abort',stop);
      worker?.terminate();
    }
  }
  return {collect,select,inventory,prefix,label};
})();
