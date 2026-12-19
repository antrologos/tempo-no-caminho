/* Regressão da busca móvel de Nova Friburgo, sem GPS ou histórico inicial.
   Reproduz um recorte das respostas do Photon (OpenStreetMap), sem rede real. */
'use strict';
const assert=require('node:assert/strict');
const {open}=require('./harness2');

const name='Nova Friburgo', en='New Fribourg', state='Rio de Janeiro';
const feature=(lon,lat,type,osm_key,osm_value,label,props={})=>({
  type:'Feature',geometry:{type:'Point',coordinates:[lon,lat]},
  properties:{countrycode:'BR',country:'Brasil',state,type,osm_key,osm_value,name:label,...props}
});
// O município e o distrito às vezes somem juntos dos primeiros resultados.
const homonyms=[
  feature(-38.60418,-3.79773,'locality','landuse','residential',name,
    {district:'Siqueira',city:'Fortaleza',state:'Ceará'}),
  feature(-42.65782,-22.20997,'street','highway','residential',name,
    {district:'Campo do Coelho',city:en}),
  feature(-42.54165,-22.29223,'other','leisure','park',name+' Country Club',
    {district:'Olaria',city:en}),
  feature(-42.47738,-22.32568,'street','highway','tertiary',name+'/RJ - Brasil',
    {district:'Bairro Vila Rica',city:en,postcode:'28614-310'}),
  feature(7.16086,46.80613,'street','highway','residential','Place de Nova-Friburgo',
    {city:'Fribourg',state:'Fribourg/Freiburg',country:'Schweiz',countrycode:'CH'}),
  feature(-42.53622,-22.35632,'locality','place','locality','Clube Parque '+name,
    {district:'Debossan',city:en})
];
const english=[
  feature(-42.53253,-22.28000,'city','place','municipality',en),
  feature(-42.53253,-22.28000,'district','place','city',en,{city:en}),
  ...homonyms
];

(async()=>{
  const {browser,page:p,log}=await open({touch:true,viewport:{width:360,height:740},noMapLib:true});
  p.setDefaultTimeout(10000);
  const to=p.locator('#to'), options=p.locator('#to-list:visible li[role=option]');
  const top=options.first();
  let features=homonyms, offline=false;
  const cityFirst=async q=>{
    const rows=await options.allInnerTexts();
    assert.ok(rows.length,`nenhuma sugestão para ${q}`);
    assert.match(await top.locator('.o-main').innerText(),/^Nova Friburgo$/i,q);
    assert.match(rows[0],/\bRJ\b/,q);
    assert.doesNotMatch(rows[0],/Campo do Coelho|New Fribourg/i,q);
  };
  const query=async q=>{
    const matches=r=>new URL(r.url()).searchParams.get('q')===q;
    const done=offline ? p.waitForEvent('requestfailed',{predicate:matches}) : p.waitForResponse(matches);
    await to.fill(q);
    const reply=await done;
    if(!offline){
      assert.equal(reply.status(),200);
      await reply.finished();
    }
    await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  };
  try{
    await p.addInitScript(()=>{delete Navigator.prototype.geolocation;});
    await p.route(/^https:\/\/photon\.komoot\.io\/api\/?\?/,route=>offline
      ? route.abort('internetdisconnected')
      : route.fulfill({status:200,headers:{'access-control-allow-origin':'*'},
        json:{type:'FeatureCollection',features}}));
    await p.reload();
    assert.equal(await p.evaluate(()=>'geolocation' in navigator),false);

    // Antes da primeira resposta, o catálogo já completa o nome no aparelho.
    await to.pressSequentially('nova frib');
    await cityFirst('nova frib');
    for(const q of [name,name+', RJ',name+'/RJ']){
      await query(q);
      await cityFirst(q);
    }
    await query(name+' Fortaleza CE');
    assert.match(await top.innerText(),/Fortaleza/);
    await query(name+' Campo do Coelho');
    assert.match(await top.innerText(),/Campo do Coelho/);
    features=[feature(-42.53,-22.28,'street','highway','residential','Rua das Flores',
      {city:en,street:'Rua das Flores'}),...homonyms];
    await query('Rua das Flores, Nova Friburgo, RJ');
    assert.match(await top.innerText(),/Rua das Flores/);
    assert.match(await top.innerText(),/Nova Friburgo/);
    await query(name+' Country Club');
    assert.match(await top.innerText(),/Country Club/);

    features=english;
    await query(name);
    await cityFirst(name);
    const rows=await options.allInnerTexts();
    assert.doesNotMatch(rows.join('\n'),/New Fribourg/i);
    const labels=await options.locator('.o-main').allInnerTexts();
    assert.equal(rows.filter((row,i)=>labels[i]===name && /\bRJ\b/.test(row) &&
      !/Campo do Coelho/i.test(row)).length,1,'município ou distrito duplicado');

    // Ainda sem uma escolha anterior que pudesse mascarar a falta do catálogo.
    offline=true;
    await query('nova friburgo');
    await cityFirst('sem rede');
    await top.tap();
    const point=await p.evaluate(()=>window.__tempoNoCaminho.S.pick.to);
    assert.ok(Math.abs(point.lon+42.53)<.02 && Math.abs(point.lat+22.28)<.02,
      'o toque deve selecionar a sede de Nova Friburgo, RJ');
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror:')),[]);
    console.log('OK · Nova Friburgo em tela móvel, sem GPS, com homônimos, tradução e falha de rede.');
  }finally{
    await browser.close();
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
