/* Câmera do acompanhamento no MapLibre real. Só a rede e o receptor GPS são simulados. */
'use strict';
const assert = require('node:assert/strict');
const {open, planTrip} = require('./harness2');
const portrait = {width:390, height:844}, landscape = {width:844, height:390};

async function installGPS(p){
  await p.evaluate(() => {
    let next = 0, step = 0;
    const watches = new Map();
    Object.defineProperty(navigator, 'geolocation', {configurable:true, value:{
      watchPosition(ok, fail){ watches.set(++next, {ok, fail}); return next; },
      clearWatch(id){ watches.delete(id); }
    }});
    window.sendGPS = heading => {
      if(watches.size !== 1) throw Error('Número de escutas GPS ativas: ' + watches.size);
      const [watch] = watches.values();
      if(heading === null) return watch.fail({code:2});
      // Avança sobre a geometria de teste, com rumo do sensor distinto do eixo da estrada.
      const [a,b] = window.__tempoNoCaminho.S.route.coords.slice(12,14);
      const k = ++step / 10;
      watch.ok({timestamp:Date.now(), coords:{accuracy:7, speed:18, heading,
        longitude:a[0]+(b[0]-a[0])*k, latitude:a[1]+(b[1]-a[1])*k}});
    };
  });
}

async function camera(p){
  // Aguarda o redimensionamento do painel e o término da animação de câmera.
  await p.waitForTimeout(350);
  await p.waitForFunction(() => !window.__tempoNoCaminho.MapCtl._gl().isMoving());
  return p.evaluate(() => {
    const gl = window.__tempoNoCaminho.MapCtl._gl(), c = gl.getCenter();
    return {zoom:gl.getZoom(), pitch:gl.getPitch(), bearing:gl.getBearing(), lng:c.lng, lat:c.lat};
  });
}
const angle = (a,b) => Math.abs(((a-b+540)%360)-180);

async function checkMode(p, mode, heading){
  const car = mode === 'car';
  await p.locator('#camera-mode').waitFor();
  await p.locator('.mk-me').waitFor();
  const state = await camera(p);
  for(const name of ['top','car']){
    const button = p.locator('#camera-mode [data-camera='+name+']');
    assert.equal(await button.getAttribute('aria-pressed'), String(name === mode), name);
  }
  assert.equal(await p.locator('.mk-me').evaluate(el => el.classList.contains('is-car')), car);
  if(!car){
    assert.ok(Math.abs(state.pitch)<0.1, 'A vista de cima ficou inclinada');
    return;
  }
  assert.ok(state.pitch >= 40, 'Inclinação no modo carro: '+state.pitch);
  assert.ok(angle(state.bearing,heading)<5, 'Mapa em '+state.bearing+'°, GPS em '+heading+'°');
  const frame = await p.evaluate(() => {
    const rect = sel => document.querySelector(sel).getBoundingClientRect();
    const me = rect('.mk-me'), x = me.left+me.width/2, y = me.top+me.height/2;
    const top = Math.max(rect('#pill').right<=x ? 0 : rect('#pill').bottom, rect('#layer-chips').bottom);
    const bottom = rect('#layout').right<=x ? innerHeight : rect('#layout').top;
    return {top,bottom,x,y,width:innerWidth,left:me.left,right:me.right,base:me.bottom,tip:me.top};
  });
  if(process.env.TNC_SHOT) await p.screenshot({path:process.env.TNC_SHOT+'-'+frame.width+'.png'});
  assert.ok(frame.tip>=frame.top && frame.base<frame.bottom && frame.left>=0 && frame.right<=frame.width,
    'Marcador encoberto ou fora da tela: '+JSON.stringify(frame));
  assert.ok(frame.y>(frame.top+frame.bottom)/2, 'Falta espaço à frente do carro: '+JSON.stringify(frame));
}

async function checkManual(p, action){
  const before = await camera(p);
  if(action==='arrastar'){
    const point = await p.evaluate(() => {
      const top = document.querySelector('#layers').getBoundingClientRect().bottom;
      const bottom = document.querySelector('#layout').getBoundingClientRect().top;
      for(let y=top+24; y<bottom-24; y+=20){
        if(document.elementFromPoint(70,y)?.matches('.maplibregl-canvas')) return {x:70,y};
      }
      throw Error('Sem espaço livre para arrastar o mapa');
    });
    await p.mouse.move(point.x,point.y);
    await p.mouse.down();
    await p.mouse.move(point.x+115,point.y+10,{steps:10});
    await p.mouse.up();
  }else await p.locator('#fitall').tap();
  const manual = await camera(p);
  if(action==='arrastar') assert.ok(Math.hypot(before.lng-manual.lng,before.lat-manual.lat)>1e-5,'O mapa não se deslocou');
  else assert.ok(manual.zoom<before.zoom-1,'Enquadrar não afastou a câmera');
  await p.evaluate(() => window.sendGPS(252));
  const after = await camera(p);
  for(const key of ['zoom','lng','lat','pitch','bearing']){
    assert.ok(Math.abs(manual[key]-after[key])<1e-5, 'O GPS alterou '+key+' após '+action);
  }
  await p.locator('#recenter').tap();
  await checkMode(p,'car',252);
}

(async()=>{
  const {browser,page:p,log} = await open({viewport:portrait,touch:true});
  p.setDefaultTimeout(9000);
  try{
    await installGPS(p);
    await planTrip(p);
    await p.waitForFunction(() => window.__tempoNoCaminho.MapCtl.canPick());
    assert.equal(await p.locator('#camera-mode').isVisible(),false);
    await p.locator('#live-btn').tap();
    await p.evaluate(() => window.sendGPS(252));
    await checkMode(p,'top');
    await p.locator('#camera-mode [data-camera=car]').tap();
    await checkMode(p,'car',252);
    await checkManual(p,'arrastar');
    await checkManual(p,'enquadrar');

    for(const viewport of [{width:568,height:320},{width:915,height:412},landscape]){
      await p.setViewportSize(viewport);
      await checkMode(p,'car',252);
    }
    await p.locator('#fitall').tap();
    const whole = await camera(p);
    assert.ok(whole.zoom>5 && whole.zoom<12,'Enquadramento em paisagem: '+whole.zoom);
    await p.evaluate(()=>window.sendGPS(null));
    await p.evaluate(()=>window.sendGPS(319));
    assert.ok(Math.abs((await camera(p)).zoom-whole.zoom)<0.1,'O retorno do GPS cancelou a visão geral');
    await p.setViewportSize(portrait);
    await camera(p);
    await p.locator('#camera-resume').tap();
    await checkMode(p,'car',319);
    await p.locator('#sheetbar [data-sheet=half]').tap();
    await camera(p);
    assert.ok(await p.evaluate(()=>document.querySelector('.mk-me').getBoundingClientRect().bottom <
      document.querySelector('#layout').getBoundingClientRect().top),'Gráfico encobriu o veículo');
    await p.locator('#sheetbar [data-sheet=mini]').tap();
    await p.setViewportSize(landscape);
    await checkMode(p,'car',319);
    await p.evaluate(() => window.sendGPS(null));
    await p.locator('.mk-me').waitFor({state:'hidden'});
    assert.match(await p.locator('#live-mini').innerText(),/GPS sem sinal/i);
    await p.locator('#camera-mode [data-camera=top]').tap();
    assert.equal((await camera(p)).pitch,0);
    await p.locator('#camera-mode [data-camera=car]').tap();
    assert.ok(await p.evaluate(() => window.__tempoNoCaminho.Live.etaPaused()));
    await p.evaluate(() => window.sendGPS(319));
    await checkMode(p,'car',319);
    assert.ok(await p.evaluate(() => window.__tempoNoCaminho.Live.hasFix()));
    await p.locator('#camera-mode [data-camera=top]').tap();
    await checkMode(p,'top');
    await p.locator('#camera-mode [data-camera=car]').tap();
    await checkMode(p,'car',319);
    await p.locator('#lm-stop').tap();
    await p.locator('#camera-mode').waitFor({state:'hidden'});
    await p.locator('.mk-me').waitFor({state:'hidden'});
    assert.ok(Math.abs((await camera(p)).pitch)<0.1,'O mapa ficou inclinado após parar');

    await p.setViewportSize(portrait);
    await p.locator('#sheetbar [data-sheet=peek]').tap();
    await p.locator('#live-btn').tap();
    await p.evaluate(() => window.sendGPS(236));
    await checkMode(p,'car',236);
    await p.locator('#lm-stop').tap();
    assert.deepEqual(log.errors.filter(e=>e.startsWith('pageerror:')),[]);
    console.log('Câmera GPS em retrato e paisagem, controle manual, perda de sinal e preferência OK');
  }finally{ await browser.close(); }
})().catch(e=>{ console.error(e); process.exitCode=1; });
