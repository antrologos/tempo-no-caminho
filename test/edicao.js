/* Lápis, nova consulta, cancelamento e confirmação em tela pequena e grande. */
const assert = require('node:assert/strict');
const {open, planTrip} = require('./harness2');

async function checkEditor({touch=false, noMapLib=false}={}){
  const viewport=touch ? {width:390,height:844} : {width:1280,height:850};
  const {browser,page:p,log}=await open({touch, noMapLib, viewport});
  p.setDefaultTimeout(12000);
  const click=sel=>touch ? p.locator(sel).tap() : p.locator(sel).click();
  const fields=()=>p.evaluate(()=>['from','to','date','time'].map(k=>document.getElementById(k).value));
  async function checkEmpty(){
    assert.ok(await p.locator('#map').isVisible());
    for(const id of ['verdict','layers','fitall','draft','ruler','depart','list','dtabs','sheetbar','live-btn']){
      assert.ok(!await p.locator('#'+id).isVisible(),id+' visível durante a edição');
    }
    assert.equal(await p.locator('#map .mk:not(.mk-me), #map .sketch').count(),0);
    if(!noMapLib){
      const counts=await p.evaluate(async()=>{
        const map=window.__tempoNoCaminho.MapCtl._gl();
        return Promise.all(['trip','alts'].map(async id=>(await map.getSource(id).getData()).features.length));
      });
      assert.deepEqual(counts,[0,0]);
    }
  }
  try{
    await planTrip(p);
    const marker=noMapLib ? '#map .sketch' : '#map .mk-you';
    await p.locator(marker).waitFor();
    const original=await fields();
    const routeId=()=>p.evaluate(()=>window.__tempoNoCaminho.S.routeId);
    const id=await routeId();
    const hash=p.url();
    await click('#pill');
    await checkEmpty();
    assert.deepEqual(await fields(),original);
    await click('#mode-seg label:has-text("Moto")');
    await click('#now-btn');
    assert.equal(await p.evaluate(()=>window.__tempoNoCaminho.S.mode),'car');
    await click('#plan-new');
    assert.deepEqual((await fields()).slice(0,2),['','']);
    await p.locator('#from').fill('Resende');
    if(touch){
      await click('#plan-fold');
      await checkEmpty();
      assert.match(await p.locator('#pill').innerText(),/Nova consulta/);
      assert.doesNotMatch(await p.locator('#pill').innerText(),/São Paulo/);
      await click('#pill');
      assert.equal(await p.locator('#from').inputValue(),'Resende');
    }else{
      await click('#go');
      await p.locator('#error').waitFor();
      await checkEmpty();
    }
    await click('#plan-back');
    await p.locator(marker).waitFor();
    await p.locator('#verdict').waitFor();
    assert.deepEqual(await fields(),original);
    assert.ok(await p.locator('[name=mode][value=car]').isChecked());
    assert.equal(await routeId(),id);
    assert.equal(p.url(),hash);
    await click('#pill');
    await p.locator('#to').fill('Resende');
    await click('#to-list li:has-text("Resende") >> nth=0');
    await click('#go');
    await p.locator('#draft').waitFor();
    if(noMapLib){
      assert.match(await p.locator('#map .sketch').textContent(),/Resende/);
      assert.doesNotMatch(await p.locator('#map .sketch').textContent(),/São Paulo/);
    }
    await click('#pill');
    await checkEmpty();
    await click('#plan-close');
    await p.locator('#draft').waitFor();
    await click('#draft-go');
    await p.locator('#verdict').waitFor();
    await p.locator(marker).waitFor();
    assert.notEqual(await routeId(),id);
    assert.match(await p.locator('#pill').innerText(),/Resende/);
    if(touch && !noMapLib){
      // Uma nova leitura do GPS atualiza a viagem de fundo, sem repor o
      // traçado antigo nem substituir os dados da consulta em andamento.
      await p.evaluate(()=>{
        Object.defineProperty(navigator,'geolocation',{configurable:true,value:{
          watchPosition(cb){window.gps=cb;return 1;}, clearWatch(){delete window.gps;}
        }});
      });
      await click('#live-btn');
      await click('#pill');
      await click('#plan-new');
      const blank=await fields();
      await p.evaluate(()=>{
        const [longitude,latitude]=window.__tempoNoCaminho.S.route.coords[12];
        window.gps({timestamp:Date.now(),coords:{longitude,latitude,accuracy:8,speed:15}});
      });
      await checkEmpty();
      assert.deepEqual(await fields(),blank);
      await click('#plan-back');
      await p.locator('#live-mini').waitFor();
      assert.ok(await p.evaluate(()=>window.__tempoNoCaminho.Live.hasFix()));
    }
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror:')),[]);
  }finally{
    await browser.close();
  }
}
(async()=>{
  await checkEditor({touch:true});
  await checkEditor();
  await checkEditor({touch:true,noMapLib:true});
  console.log('OK • edição e nova consulta no celular e computador, com mapa ou esquema');
})().catch(e=>{console.error(e);process.exitCode=1;});
