/* Busca real no Chromium com GPS e respostas do Photon controlados.
   Os três endereços são fictícios. Nenhum dado é enviado a um servidor. */
'use strict';
const assert = require('node:assert/strict');
const {open} = require('./harness2');

function house(city, number, lat, lon){
  const sp = city === 'São Paulo';
  return {
    type:'Feature', geometry:{type:'Point',coordinates:[lon,lat]},
    properties:{
      type:'house',osm_key:'building',osm_value:'yes',countrycode:'BR',country:'Brasil',
      street:'Rua das Flores',housenumber:String(number),city,
      district:sp?'Bela Vista':'Centro',state:sp?'São Paulo':'Paraná',
      postcode:sp?'01234-560':'80020-010'
    }
  };
}
const sp=house('São Paulo',321,-23.56,-46.65);
const pr=house('Curitiba',321,-25.43,-49.27);
const other=house('São Paulo',987,-23.565,-46.654);
const list=[pr,sp,other,sp];
const gate=()=>{
  let release;
  const wait=new Promise(resolve=>release=resolve);
  return {wait,release};
};

(async()=>{
  const {browser,page:p,log}=await open({touch:true,viewport:{width:360,height:740}});
  p.setDefaultTimeout(10000);
  let down=false;
  const queries=[], delay=gate();
  const to=p.locator('#to'), from=p.locator('#from'), options=p.locator('#to-list:visible li[role=option]');
  const top=()=>options.first().innerText();
  const menu=()=>p.locator('[data-menu]:visible').first().tap();
  const close=()=>p.locator('#drawer-close').tap();
  const choices=city=>options.filter({hasText:city}).filter({hasText:'321'});
  const key='tnc-lugares-v1';
  const history=()=>p.evaluate(k=>JSON.parse(localStorage.getItem(k)||'[]'),key);
  const seed=rows=>p.evaluate(([k,data])=>localStorage.setItem(k,JSON.stringify(data)),[key,rows]);
  const draft=async()=>{
    await p.locator('#go').tap();
    await p.locator('#draft:not([hidden])').waitFor();
  };
  const confirm=async()=>{
    await p.locator('#draft-go').tap();
    await p.locator('#layout.has-trip:not(.drafting)').waitFor({state:'attached',timeout:20000});
    await p.waitForFunction(()=>!window.__tempoNoCaminho.S.busy);
  };
  const reopen=async()=>{
    // Reabertura pelo ícone, sem disparar o carregamento pelo link da viagem.
    await p.evaluate(()=>window.history.replaceState(null,'',location.pathname));
    await p.reload();
  };
  const query=async text=>{
    const reply=p.waitForResponse(r=>new URL(r.url()).searchParams.get('q')===text);
    await to.fill(text);
    await (await reply).finished();
    await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  };
  try{
    await p.route(/^https:\/\/photon\.komoot\.io\/api\/?\?/,async route=>{
      const params=new URL(route.request().url()).searchParams;
      const q=params.get('q');
      queries.push(params);
      if(q==='Busca atrasada') await delay.wait;
      await route.fulfill({
        status:down?503:200,headers:{'access-control-allow-origin':'*'},
        json:down?{}:{type:'FeatureCollection',features:q==='Busca atrasada'?[other]:list}
      });
    });
    await p.addInitScript(()=>{
      window.gpsReads=0;
      Object.defineProperty(navigator,'geolocation',{value:{
        getCurrentPosition(ok){
          window.gpsReads++;
          ok({timestamp:Date.now(),coords:{latitude:-23.56072,longitude:-46.65041,accuracy:10}});
        }
      }});
    });
    await p.reload();

    // A consulta em curso não pode desfazer a troca de campo ou de texto.
    const pending=p.waitForRequest(r=>new URL(r.url()).searchParams.get('q')==='Busca atrasada');
    await to.fill('Busca atrasada');
    await pending;
    await to.fill('Rua das Flores');
    await choices('São Paulo').first().waitFor();
    delay.release();
    assert.equal(await choices('São Paulo').count(),1,'endereço duplicado');
    assert.equal(await choices('Curitiba').count(),1,'ruas homônimas viraram uma só');
    assert.equal(await p.evaluate(()=>window.gpsReads),0,'digitar não deve solicitar a localização');
    await to.press('Escape');

    // Proximidade só quando a pessoa já pediu a localização.
    await p.locator('#locate').tap();
    await query('Rua das Flores 321');
    assert.equal(await p.evaluate(()=>window.gpsReads),1);
    assert.match(await top(),/São Paulo/);
    for(const axis of ['lat','lon']){
      const v=queries.at(-1).get(axis);
      if(v!=null) assert.match(v,/^-?\d+(?:\.\d{1,2})?$/,'viés remoto preciso demais');
    }
    await choices('São Paulo').tap();
    assert.match(await to.inputValue(),/São Paulo/);
    assert.equal(await to.getAttribute('aria-expanded'),'false');
    const stored=await p.evaluate(()=>JSON.stringify(localStorage));
    assert.doesNotMatch(stored,/Busca atrasada|-23\.56072|-46\.65041/,'gravou digitação ou GPS');
    assert.deepEqual(await history(),[],'o toque na sugestão gravou uma busca');

    // A posição simulada está a menos de 200 m do destino. A rota é recusada.
    await p.locator('#go').tap();
    await p.locator('#error').waitFor();
    assert.match(await p.locator('#error').innerText(),/mesmo lugar/i);
    assert.deepEqual(await history(),[],'uma rota recusada gravou uma busca');
    await from.fill('-22.903, -43.179');
    await draft();
    assert.deepEqual(await history(),[],'o rascunho já gravou uma busca');
    // Mesmo após o botão de confirmação, uma falha não deve gerar histórico.
    const weather=/^https:\/\/[^/]+\.open-meteo\.com\//;
    await p.route(weather,r=>r.fulfill({status:503,headers:{'access-control-allow-origin':'*'},json:{}}));
    await p.locator('#draft-go').tap();
    await p.locator('#error').waitFor();
    assert.match(await p.locator('#error').innerText(),/previsão/i);
    assert.deepEqual(await history(),[],'confirmou antes de conseguir carregar a viagem');
    await p.unroute(weather);
    await p.locator('#plan-close').tap(); // a falha reabre o formulário no celular
    await confirm();
    const first=await history();
    assert.equal(first.length,1,'somente o endereço do destino deve ser registrado');
    const [spRecord]=first;
    assert.equal(spRecord.confirmed,true);
    assert.equal(spRecord.uses,1);
    assert.equal(spRecord.role,'to');
    assert.match(spRecord.p.detail,/São Paulo/);

    // A desistência não pode registrar Curitiba nem incrementar o destino original.
    await p.locator('#pill').tap();
    await query('Rua das Flores, 321, Curitiba');
    await choices('Curitiba').tap();
    const prPlace=await p.evaluate(()=>window.__tempoNoCaminho.S.pick.to);
    await draft();
    assert.deepEqual(await history(),first);
    await p.locator('#draft-cancel').tap();
    await p.locator('#draft').waitFor({state:'hidden'});
    assert.deepEqual(await history(),first,'o cancelamento alterou o histórico');
    await reopen();
    const before=queries.length;
    await to.tap();
    assert.match(await top(),/Minha localização/);
    const local=choices('São Paulo');
    assert.match(await local.innerText(),/Recente|Frequente/i);
    assert.equal(await choices('Curitiba').count(),0,'guardou resultado que não foi escolhido');
    assert.equal(queries.length,before,'foco vazio não deve enviar as sugestões ao Photon');

    // O serviço sempre põe Curitiba antes de São Paulo.
    await query('Rua das Flores');
    assert.match(await top(),/São Paulo/);
    assert.equal(await choices('São Paulo').count(),1,'duplicação entre memória e serviço');
    await query('Rua das Flores, 321, Curitiba');
    assert.match(await top(),/Curitiba/);
    await query('Rua das Flores 987');
    assert.match(await top(),/987/);
    await query('Rua das Flores 321 Sao Paulo');
    assert.match(await top(),/São Paulo/);
    assert.doesNotMatch(await top(),/987/);

    // A frequência sobe apenas com novas confirmações, mesmo sem o Photon.
    down=true;
    for(const [index,text] of ['R. das Flor','Rua das Flores'].entries()){
      await from.fill('-22.903, -43.179');
      await to.fill(text);
      assert.match(await top(),/São Paulo/);
      await local.tap();
      await draft();
      assert.equal((await history())[0].uses,index+1,'contou o rascunho como uma viagem');
      await confirm();
      assert.equal((await history())[0].uses,index+2,'não contou exatamente uma confirmação');
      await reopen();
    }
    await query('Rua das Flores');
    assert.match(await top(),/Frequente/i);
    assert.match(await top(),/São Paulo/);
    await to.fill('01234560');
    assert.match(await top(),/São Paulo/);
    await to.fill('Rua das Flores, 987');
    assert.equal(await choices('São Paulo').count(),0,'inseriu o número antigo');
    await to.fill('Rua das Flores, Curitiba');
    assert.equal(await choices('São Paulo').count(),0,'inseriu uma cidade conflitante');
    await to.press('Escape');

    await p.locator('#via-add').tap();
    const via=p.locator('#vias input');
    await via.fill('Rua das Flo');
    await via.press('ArrowDown');
    assert.ok(await via.getAttribute('aria-activedescendant'));
    await via.press('Enter');
    assert.match(await via.inputValue(),/321.*São Paulo/);
    assert.equal(await via.getAttribute('aria-expanded'),'false');
    await from.fill('Rua das Flo');
    assert.match(await p.locator('#from-list:visible li').first().innerText(),/São Paulo/);
    await from.press('Escape');
    assert.ok(await p.evaluate(()=>document.body.scrollWidth<=innerWidth));

    // Uma viagem salva na versão anterior deve sobreviver à limpeza do histórico.
    const savedKey='tempo-no-caminho:viagens';
    await p.evaluate(k=>localStorage.setItem(k,JSON.stringify([{
      from:{label:'Curitiba',detail:'PR',lat:-25.43,lon:-49.27},
      to:{label:'Praça da Sé',detail:'São Paulo, SP',lat:-23.55,lon:-46.63},via:[]
    }])),savedKey);
    await p.reload();
    await menu();
    p.on('dialog',dialog=>dialog.accept());
    await p.locator('#places-clear').tap();
    await close();
    await p.reload();
    await to.fill('Rua das Flo');
    assert.equal(await choices('São Paulo').count(),0,'limpar não apagou os locais');
    await to.fill('praca da se');
    assert.match(await top(),/Praça da Sé/);
    assert.match(await top(),/Salv/i);
    await to.press('Escape');
    await menu();
    const remember=p.locator('#places-remember');
    assert.ok(await remember.isChecked());
    await remember.uncheck();
    await close();
    down=false;
    await to.fill('Rua das Flores');
    await choices('Curitiba').tap();
    await from.fill('-22.903, -43.179');
    await draft();
    await confirm();
    assert.deepEqual(await history(),[],'a confirmação ignorou a preferência de privacidade');
    await reopen();
    assert.equal(await remember.isChecked(),false);
    down=true;
    await to.tap();
    assert.equal(await choices('Curitiba').count(),0,'o histórico foi gravado após desativação');
    assert.equal(await p.evaluate(k=>JSON.parse(localStorage.getItem(k)).length,savedKey),1);
    await to.press('Escape');
    await menu();
    await remember.check();
    await close();
    // Mesma rua e mesmo número, com saídas planejadas para dias diferentes.
    // As datas são as do formulário, no fuso do navegador.
    const depart=async(weekday,time)=>{
      const date=await p.evaluate(weekday=>{
        const d=new Date();
        d.setDate(d.getDate()+((weekday-d.getDay()+7)%7||7));
        return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
      },weekday);
      await p.locator('#date').fill(date);
      await p.locator('#time').fill(time);
    };
    down=false;
    // Duas viagens confirmadas às 8h de segunda em SP e duas no sábado em Curitiba.
    const routine=(place,day)=>({...spRecord,p:place,uses:2,samples:Array(2).fill(7*24+day*24+8)});
    await seed([routine(prPlace,6),routine(spRecord.p,1)]);
    await p.reload();
    await depart(1,'08:45');
    await query('Rua das Flores 321');
    assert.match(await top(),/São Paulo/,'dia útil com os resultados online');
    await to.press('Escape');
    await depart(6,'08:45');
    down=true;
    await to.fill('Rua das Flo');
    assert.match(await top(),/Curitiba/,'sábado sem rede');
    await to.press('Escape');
    await menu();
    await p.locator('#places-clear').tap();
    await close();
    // O prazo é contado a partir da última confirmação. Consultar não o renova.
    const setTime=iso=>p.clock.setFixedTime(new Date(iso));
    await setTime('2028-02-29T16:25:30.123Z');
    const early={...spRecord,at:Date.parse('2027-01-01T16:25:30.123Z')};
    await seed([early]);
    await p.reload();
    await from.fill('-22.903, -43.179');
    await to.fill('Rua das Flo');
    await local.tap();
    assert.deepEqual(await history(),[early],'o toque sozinho renovou o prazo');
    await draft();
    await confirm();
    assert.equal((await history())[0].at,Date.parse('2028-02-29T16:25:30.123Z'));
    await reopen();
    // Já passou o aniversário da primeira viagem. A segunda confirmação renovou o prazo.
    await setTime('2030-02-28T16:25:30.122Z');
    await to.fill('Rua das Flo');
    assert.match(await top(),/São Paulo/);
    await setTime('2030-02-28T16:25:30.123Z');
    await to.fill('Rua das Flores');
    assert.equal(await local.count(),0,'a consulta renovou o histórico no aniversário de dois anos');
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror:')),[]);
    console.log('OK · busca, confirmação, recusa, cancelamento, retenção, paradas, teclado e privacidade.');
  }finally{
    delay.release();
    await browser.close();
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
