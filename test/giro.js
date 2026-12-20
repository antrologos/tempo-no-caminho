/* Gestos reais no Chromium e MapLibre, com a rede simulada pela bancada. */
'use strict';
const assert = require('node:assert/strict');
const {open, planTrip} = require('./harness2');

async function camera(p){
  await p.waitForFunction(() => !window.__tempoNoCaminho.MapCtl._gl().isMoving());
  return p.evaluate(() => {
    const gl = window.__tempoNoCaminho.MapCtl._gl();
    return {bearing:gl.getBearing(), pitch:gl.getPitch(), zoom:gl.getZoom()};
  });
}

async function twoFingers(p, rotate){
  const cdp = await p.context().newCDPSession(p);
  const send = (type, touchPoints) => cdp.send('Input.dispatchTouchEvent', {type, touchPoints});
  // Apoie um dedo em um aviso real e force a atualização da previsão.
  const origin = rotate ? await p.evaluate(()=>{
    const pin=[...document.querySelectorAll('#map .mk-chip')].map(el=>el.getBoundingClientRect())
      .find(r=>r.top>230 && r.bottom<630 && r.width>0);
    if(!pin) return null;
    const x=pin.left+pin.width/2;
    window.gestureTarget=null;
    const observe=e=>{
      if(e.touches.length<2) return;
      document.removeEventListener('touchstart',observe,true);
      window.gestureTarget=[...e.touches].map(t=>t.target.closest('.mk-chip')).find(Boolean);
    };
    document.addEventListener('touchstart',observe,true);
    return {x:x<195?x+70:x-70,y:pin.top+pin.height/2};
  }) : {x:195,y:365};
  assert.ok(origin,'Falta o aviso de teste no mapa');
  // Gire sem variar a distância ou afaste os dedos sem girar.
  for(let i=0; i<=10; i++){
    const angle = rotate ? i*Math.PI/20 : 0, radius = rotate ? 70 : 60+i*6;
    const points = [-1,1].map((sign,id) => ({id,
      x:origin.x+sign*radius*Math.cos(angle), y:origin.y+sign*radius*Math.sin(angle)}));
    await send(i ? 'touchMove' : 'touchStart', points);
    if(i===0 && rotate){
      assert.equal(await p.evaluate(()=>{
        window.__tempoNoCaminho.MapCtl.paint();
        return window.gestureTarget?.isConnected;
      }),true,'O redesenho removeu o alvo durante o gesto');
      await p.waitForTimeout(700); // ultrapassa o tempo do toque longo
      assert.equal(await p.locator('#mapmenu').isVisible(), false);
    }
  }
  await p.waitForTimeout(200); // retire os dedos sem impulso
  await send('touchEnd', []);
  await cdp.detach();
  if(rotate) await p.waitForFunction(()=>!window.gestureTarget.isConnected);

}

async function checkRotation(p, before){
  const after = await camera(p);
  assert.ok(Math.abs(after.bearing)>20, 'O mapa não girou');
  assert.ok(Math.abs(after.zoom-before.zoom)<0.1, 'O giro mudou o zoom');
  assert.equal(after.pitch, 0);
  assert.equal(await p.locator('#mapmenu').isVisible(), false);
  return after;
}

async function check(touch){
  const {browser, page:p, log} = await open(touch ? {touch, viewport:{width:390,height:844}} : {});
  try{
    p.setDefaultTimeout(12000);
    await p.emulateMedia({reducedMotion:'reduce'});
    await planTrip(p);
    await p.waitForFunction(() => window.__tempoNoCaminho.MapCtl.canPick() && !window.__tempoNoCaminho.S.busy);
    assert.equal(await p.locator('#drawer a[href*="ponto/"], #readout a[href*="ponto/"]').count(), 0);
    if(touch) await p.locator('#sheetbar [data-sheet=mini]').tap();
    const before = await camera(p);
    if(touch){
      await twoFingers(p, true);
      const rotated = await checkRotation(p, before);
      await twoFingers(p, false);
      const pinched = await camera(p);
      assert.ok(pinched.zoom>rotated.zoom+0.5, 'A pinça não aproximou o mapa');
      assert.ok(Math.abs(pinched.bearing-rotated.bearing)<1, 'A pinça alterou o rumo');
      assert.equal(await p.locator('#mapmenu').isVisible(), false);
      await p.locator('#north').tap();
    }else{
      const box = await p.locator('.maplibregl-canvas').boundingBox();
      const x = box.x+box.width/3, y = box.y+box.height/2;
      await p.mouse.click(x,y,{button:'right'});
      await p.locator('#mapmenu').waitFor();
      assert.deepEqual(await p.locator('#mapmenu [role=menuitem]').evaluateAll(
        items => items.map(item => item.dataset.act)), ['from', 'via', 'to', 'close']);
      await p.locator('#mapmenu [data-act=close]').click();
      const rotate = async () => {
        await p.mouse.move(x,y);
        await p.mouse.down({button:'right'});
        await p.mouse.move(x+100,y+20,{steps:10});
        await p.mouse.up({button:'right'});
      };
      await rotate();
      await checkRotation(p, before);
      await p.locator('#north').click();
      assert.ok(Math.abs((await camera(p)).bearing)<0.1);

      // O gesto manual pausa o acompanhamento, mas o GPS ainda recebe posições.
      await p.evaluate(() => {
        navigator.geolocation.watchPosition = ok => {
          window.gps = i => {
            const [longitude,latitude] = window.__tempoNoCaminho.S.route.coords[i];
            ok({timestamp:Date.now(), coords:{longitude,latitude,accuracy:7}});
          };
          return 1;
        };
      });
      await p.locator('#live-btn').click();
      await p.evaluate(() => window.gps(12));
      const following = await camera(p);
      const distance = await p.evaluate(() => window.__tempoNoCaminho.S.liveDistance);
      assert.ok(distance>0);
      await rotate();
      const paused = await checkRotation(p, following);
      await p.locator('#camera-resume').waitFor();
      await p.evaluate(() => window.gps(13));
      assert.ok(await p.evaluate(d => window.__tempoNoCaminho.S.liveDistance>d, distance));
      assert.equal((await camera(p)).bearing, paused.bearing);
      await p.locator('#recenter').click();
      await p.locator('#camera-resume').waitFor({state:'hidden'});
    }
    assert.ok(Math.abs((await camera(p)).bearing)<0.1, 'O norte não voltou ao topo');
    assert.deepEqual(log.errors.filter(e => e.startsWith('pageerror:')), []);
  }finally{ await browser.close(); }
}

(async () => {
  await check(true);
  await check(false);
  console.log('Giro por toque e mouse, pinça, menu, norte e retomada do GPS OK');
})().catch(e => { console.error(e); process.exitCode = 1; });
