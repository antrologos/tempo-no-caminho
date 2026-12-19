/* Compartilhamento de teste. A lista de aplicativos do aparelho não é aberta. */
const {open,planTrip}=require('./harness2');
const assert=require('node:assert/strict');
(async()=>{
  const {page:p,browser,log}=await open({viewport:{width:390,height:844},touch:true});
  try{
    p.setDefaultTimeout(9000);
    await p.evaluate(()=>{
      window.calls=[];
      Object.defineProperty(navigator,'share',{value:async d=>window.calls.push(d)});
    });
    await planTrip(p,{dayOffset:0,time:new Intl.DateTimeFormat('pt-BR',{hour:'2-digit',minute:'2-digit',timeZone:'America/Sao_Paulo'}).format(Date.now()+15*60000)});
    await p.evaluate(()=>{
      const {S}=window.__tempoNoCaminho;
      // Mesmo em torno da meia-noite, exercitar um horário de saída futuro.
      const shift=Date.now()+600000-S.trip.dep;
      S.trip.dep+=shift; S.trip.arr+=shift;
      for(const point of S.trip.pts) point.t+=shift;
      document.querySelector('#vehicle').open=true;
    });
    const send=()=>p.locator('#vehicle-share').dispatchEvent('click');
    await p.waitForFunction(()=>!document.querySelector('#vehicle-share').hidden);
    const links=await p.evaluate(()=>['waze','maps'].map(k=>document.querySelector('#vehicle-'+k).href));
    assert.deepEqual(links.map(s=>new URL(s).hostname),['www.waze.com','www.google.com']);
    for(const s of links) assert.doesNotMatch(s,/Rio|AIza|googleapis|#|waypoints/);
    await send();
    await p.evaluate(()=>document.querySelector('#vehicle-path').checked=true);
    await send();
    const [one,two]=await p.evaluate(()=>window.calls);
    assert.deepEqual(Object.keys(one),['text']);
    assert.match(one.text,/^TNC1:/);
    assert.match(two.text,/^TNC2:/);
    const a=JSON.parse(one.text.slice(5)),b=JSON.parse(two.text.slice(5));
    assert.deepEqual(Object.keys(a),['at','rows']);
    assert.deepEqual(a.rows,b.rows);
    assert.ok(a.rows.length===12 && a.rows.every(row=>row.length===4 && row.every(Number.isInteger)));
    assert.ok(two.text.length<16000 && b.path.length===420);
    assert.ok(b.path.every((p,i)=>p.length===3 && p.every(Number.isInteger) && (!i || p[2]>b.path[i-1][2])));
    assert.ok(!await p.locator('#vehicle-path').isChecked());
    if(process.env.TNC_TRANSFER) require('node:fs').writeFileSync(process.env.TNC_TRANSFER,[one.text,two.text].join('\n'));
    for(const kind of ['solid','snow','freezing','ice','hail','sleet']){
      await p.evaluate(k=>window.__tempoNoCaminho.S.trip.pts.at(-1)[k]=true,kind);
      await send();
      assert.match(await p.locator('#vehicle-status').innerText(),/neve, gelo ou granizo/);
      assert.equal(await p.evaluate(()=>window.calls.length),2,kind);
      assert.equal(await p.locator('#vehicle-links').evaluate(e=>e.hidden),false);
      await p.evaluate(k=>window.__tempoNoCaminho.S.trip.pts.at(-1)[k]=false,kind);
    }
    for(const bad of ['route','weather','old','demo']){
      await p.evaluate(which=>{
        const {S}=window.__tempoNoCaminho;
        S.route.google=which==='route'; S.trip.pts.at(-1).googleAt=which==='weather'?Date.now():null;
        S.wx.fetchedAt=Date.now()-(which==='old'?4:0)*3600000;
        S.demo=which==='demo';
      },bad);
      await send();
      assert.equal(await p.evaluate(()=>window.calls.length),2,bad);
    }
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror:')),[]);
    console.log('Destino, resumo aberto, autorização do traçado e recusa de dados protegidos ou vencidos OK');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
