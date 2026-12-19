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

    await p.reload();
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

    // A escolha repetida funciona sem rede e por abreviatura.
    down=true;
    await to.fill('R. das Flor');
    assert.match(await top(),/São Paulo/);
    await local.tap();
    await to.fill('Rua das Flores');
    await local.tap();
    await p.reload();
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
    await p.reload();
    assert.equal(await remember.isChecked(),false);
    down=true;
    await to.tap();
    assert.equal(await choices('Curitiba').count(),0,'o histórico foi gravado após desativação');
    assert.equal(await p.evaluate(k=>JSON.parse(localStorage.getItem(k)).length,savedKey),1);
    // O prazo é contado a partir da última escolha. Consultar não o renova.
    await to.press('Escape');
    await menu();
    await remember.check();
    await close();
    // Mesma rua e mesmo número, com saídas planejadas para dias diferentes.
    // As datas são as do formulário, no fuso do navegador.
    const depart=async(weekday,time,week=0)=>{
      const date=await p.evaluate(([weekday,week])=>{
        const d=new Date();
        d.setDate(d.getDate()+((weekday-d.getDay()+7)%7||7)+week*7);
        return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
      },[weekday,week]);
      await p.locator('#date').fill(date);
      await p.locator('#time').fill(time);
    };
    down=false;
    for(const week of [0,1]){
      await depart(1,'08:10',week);
      await query('Rua das Flores 321');
      await choices('São Paulo').tap();
      await depart(6,'08:10',week);
      await query('Rua das Flores 321');
      await choices('Curitiba').tap();
    }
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
    const setTime=iso=>p.evaluate(t=>{Date.now=()=>t;},Date.parse(iso));
    await setTime('2027-01-01T16:25:30.123Z');
    down=false;
    await to.fill('Rua das Flores');
    await choices('São Paulo').tap();
    down=true;
    await setTime('2028-02-29T16:25:30.123Z');
    await to.fill('Rua das Flo');
    await local.tap();
    // Já passou o aniversário da primeira escolha. O último toque renovou o prazo.
    await setTime('2030-02-28T16:25:30.122Z');
    await to.fill('Rua das Flo');
    assert.match(await top(),/São Paulo/);
    await setTime('2030-02-28T16:25:30.123Z');
    await to.fill('Rua das Flores');
    assert.equal(await local.count(),0,'a consulta renovou o histórico no aniversário de dois anos');
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror:')),[]);
    console.log('OK · desambiguação, favoritos, histórico local, paradas, teclado, privacidade e busca sem rede.');
  }finally{
    delay.release();
    await browser.close();
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
