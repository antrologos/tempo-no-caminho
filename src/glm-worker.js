/* Executado fora da interface de navegação. Nunca recebe a rota ou o GPS.
   O build inclui o leitor HDF5 e decodeGlm antes deste arquivo. */
async function glmBytes(res,size){
  const length=res.headers.get('content-length');
  if(length!=null && Number(length)!==size) throw Error('Tamanho divergente');
  if(!res.body?.getReader) return res.arrayBuffer();
  const reader=res.body.getReader(), bytes=new Uint8Array(size);
  let n=0;
  for(;;){
    const {done,value}=await reader.read();
    if(done) break;
    if(n+value.length>size){
      await reader.cancel();
      throw Error('Arquivo maior que o catálogo');
    }
    bytes.set(value,n);
    n+=value.length;
  }
  if(n!==size) throw Error('Arquivo incompleto');
  return bytes.buffer;
}
self.onmessage = async ({data:{files,end}})=>{
  const begin=end-600000, flashes=[];
  let latest=0, received=0, stopped=false, index=0;
  const rows=files.slice(0,15);
  async function load(){
    while(index<rows.length && !stopped){
      const {start,key,size}=rows[index++];
      if(!/^GLM-L2-LCFA\/\d{4}\/\d{3}\/\d{2}\/OR_GLM-L2-LCFA_G19_s\d{14}_e\d{14}_c\d{14}\.nc$/.test(key) ||
          !Number.isSafeInteger(size) || size<=0 || size>4000000 || !(start>=end-300000 && start<end)) continue;
      try{
        const res=await fetch('https://noaa-goes19.s3.amazonaws.com/'+key,
            {credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'});
        if([401,403,429].includes(res.status)){ stopped=true; return; }
        if(!res.ok) continue;
        const buffer=await glmBytes(res,size);
        if(buffer.byteLength!==size) continue;
        const decoded=decodeGlm(buffer,key,start,begin);
        for(const flash of decoded.flashes) flashes.push(flash);
        received++;
        latest=Math.max(latest,start+20000);
      }catch(_){ /* Uma leitura inválida não invalida os demais arquivos. */ }
    }
  }
  await Promise.all([load(),load(),load()]);
  const iso=t=>new Date(t).toISOString();
  // Mesmo com quinze arquivos, esta observação cobre só parte da janela de dez minutos.
  self.postMessage({schema:1,source:'NOAA GOES-19 GLM-L2-LCFA',domain:'goes19-americas-v1',
    bounds:[-130.2,-50,-31,50],window_start:iso(begin),window_end:iso(end),generated_at:iso(Date.now()),
    latest_at:latest?iso(latest):null,coverage:'partial',expected:30,received,direct:true,
    flashes:flashes.sort((a,b)=>b[0]-a[0]).slice(0,25000)});
};
