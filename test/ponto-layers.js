/* MapLibre real no Chromium, sem chamadas externas. As imagens de cores
   sólidas permitem conferir qual quadro chegou à textura do mapa. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {chromium} = require('playwright');
const H = 3600000, now = Date.UTC(2027,0,2,2);

(async()=>{
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH ||
    (!fs.existsSync(chromium.executablePath()) && fs.existsSync('/usr/bin/chromium') ? '/usr/bin/chromium' : undefined)});
  try {
    const page = await browser.newPage({viewport:{width:390,height:844}});
    const errors = [];
    page.on('pageerror', e => errors.push(String(e)));
    await page.setContent('<div id="map" style="width:320px;height:290px"></div>');
    const root = __dirname + '/../', lib = root + 'node_modules/maplibre-gl/dist/maplibre-gl';
    await page.addStyleTag({path:lib + '.css'});
    await page.addScriptTag({path:lib + '.js'});
    await page.addScriptTag({path:root + 'src/ponto/layers.js'});
    await page.evaluate(async ({now,H})=>{
      const map = window.m = new maplibregl.Map({container:'map', center:[-43,-23], zoom:9,
        canvasContextAttributes:{preserveDrawingBuffer:true},
        style:{version:8,sources:{},layers:[{id:'base',type:'background'}]}});
      window.mapErrors = [];
      map.on('error', e => mapErrors.push(String(e.error)));
      await map.once('load');
      const point = {lat:-23,lon:-43,zone:'America/Sao_Paulo',t:now};
      const layers = window.layers = PointLayers.create(map, data => window.statusLayer = data);
      window.setLayer = (mode, changes) => layers.set({...point,mode,...changes});
      let clock = now + 5*60000;
      Date.now = () => clock;
      window.advance = () => { clock += 31*60000; };
      window.calls = [];
      const png = async color => {
        const c = document.createElement('canvas');
        c.width = c.height = 512;
        const ctx = c.getContext('2d');
        ctx.fillStyle = color;
        ctx.fillRect(0,0,512,512);
        return new Promise(r => c.toBlob(r));
      };
      const [red,blue,empty] = await Promise.all(['red','blue','transparent'].map(png));
      window.fetch = async (url, opts) => {
        const u = new URL(url), q = u.searchParams;
        calls.push(url);
        if(opts.credentials !== 'omit' || opts.referrerPolicy !== 'no-referrer') throw Error('privacidade');
        if(u.hostname === 'api.open-meteo.com'){
          if(window.hold) return new Promise((_,fail) => opts.signal.addEventListener('abort',()=>{
            window.cancelled = true;
            fail(Error('cancelado'));
          }));
          const longitude = q.get('longitude').split(',').map(Number);
          const rows = q.get('latitude').split(',').map((lat,i) => ({
            latitude:+lat, longitude:longitude[i], utc_offset_seconds:0,
            hourly_units:{time:'unixtime', precipitation:'mm', temperature_2m:'°C',
              wind_speed_10m:'km/h',wind_direction_10m:'°'},
            hourly:{time:[-1,0,1,2,3].map(k=>(now+k*H)/1000), precipitation:[3,1,2.5,0,null],
              temperature_2m:[7,25,34,15,20], wind_speed_10m:[0,12,15,33,5], wind_direction_10m:[0,90,180,270,0]}
          }));
          rows[0].hourly_units.precipitation = 'in';
          rows[1].hourly.precipitation[2] = null;
          rows.push(rows[2]);
          return Response.json(rows.reverse());
        }
        if(u.hostname === 'api.rainviewer.com'){
          const generated = now/1000;
          const past = Array.from({length:8},(_,i) => ({time:generated-i*600,path:'/v2/radar/fedcba0'+i}));
          past.push(past[0],{time:generated+600,path:'/v2/radar/deadbeef'},
            {time:generated-1,path:'//bad.invalid/image'});
          if(window.gap) past.splice(2,1);
          return Response.json({generated,host:'https://tilecache.rainviewer.com',radar:{past,nowcast:past}});
        }
        if(u.hostname !== 'tilecache.rainviewer.com') throw Error('URL desconhecida');
        if(u.pathname.includes('/coverage/')) return new Response(empty);
        return new Response(u.pathname.includes('fedcba00') ? red : blue);
      };
    },{now,H});

    const set = (mode, changes) => page.evaluate(([m,o])=>setLayer(m,o),[mode,changes]);
    const text = () => page.evaluate(()=>statusLayer.text);
    const calls = () => page.evaluate(()=>calls);
    const labels = page.locator('.ponto-amostras > span:visible');
    await set('off');
    await set('rain',{t:now+73*H});
    assert.match(await text(),/72 h/);
    assert.deepEqual(await calls(),[]);

    await set('rain');
    await labels.first().waitFor();
    const q = new URL((await calls())[0]).searchParams;
    assert.equal(q.get('latitude').split(',').length,9);
    assert.equal(q.get('models'),'best_match');
    assert.equal(q.get('forecast_hours'),'74');
    assert.equal(q.get('past_hours'),'24');
    assert.match(await text(),/Open-Meteo.*01\/01.*23:00–00:00.*mm/);
    assert.deepEqual(await labels.allTextContents(),Array(6).fill('2,5'));
    await set('rain',{t:now+H});
    assert.deepEqual(await labels.allTextContents(),Array(7).fill('0'));
    await set('rain',{t:now+2*H});
    assert.equal(await labels.count(),0);
    assert.match(await text(),/Sem amostras/);
    await set('temp',{t:now-H});
    assert.match(await text(),/Estimativa.*°C/);
    assert.deepEqual(await labels.allTextContents(),Array(8).fill('7°'));
    await set('wind');
    assert.match(await text(),/km\/h/);
    assert.equal(await labels.first().textContent(),'↑12');
    assert.equal(await labels.first().evaluate(el=>el.firstChild.style.transform),'rotate(270deg)');
    await page.evaluate(()=>{ m.jumpTo({center:[-45,-21],zoom:10}); });
    assert.equal(await labels.count(),0);
    assert.match(await text(),/volte ao ponto/);
    await page.evaluate(()=>{ m.jumpTo({center:[-43,-23],zoom:9}); });
    await set('off');
    await set('temp');
    assert.equal((await calls()).length,1);

    await set('radar',{t:null});
    await page.waitForFunction(()=>statusLayer.frames.length===6);
    const frames = await page.evaluate(()=>statusLayer.frames);
    assert.deepEqual(frames, Array.from({length:6},(_,i) => now-(5-i)*600000));
    assert.equal(await labels.count(),0);
    assert.match(await text(),/RainViewer.*23:00.*dBZ.*Cinza/);
    const urls = await calls();
    assert.equal(urls.length,9);
    assert.equal(new Set(urls).size,9);
    assert(urls.slice(2).every(url=>url.includes('/512/7/-23.0/-43.0/')));
    const pixel = () => page.evaluate(async ()=>{
      m.triggerRepaint();
      await m.once('idle');
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      ctx.drawImage(m.getCanvas(),0,0);
      return [...ctx.getImageData(140,130,1,1).data];
    });
    assert((await pixel())[0]>150);
    await set('radar',{t:frames[0]});
    assert((await pixel())[2]>150);
    assert.match(await text(),/22:10/);
    await page.evaluate(()=>{ m.jumpTo({center:[-50,-23]}); });
    assert.match(await text(),/limitada à região/);
    await page.evaluate(()=>{ m.jumpTo({center:[-43,-23]}); });
    assert.match(await text(),/22:10.*dBZ/);
    assert.equal((await calls()).length,9);
    await set('off');
    assert(await page.evaluate(()=>!m.getSource('ponto-radar')));
    await page.evaluate(()=>{ window.gap = true; });
    await set('radar',{lat:-22.4});
    await page.waitForFunction(()=>statusLayer.frames.length===2);
    await page.evaluate(()=>advance());
    await set('radar');
    await page.waitForFunction(()=>statusLayer.text.includes('Sem mosaicos'));
    assert(await page.evaluate(()=>!m.getSource('ponto-radar') && !statusLayer.frames.length));

    await page.evaluate(()=>{ window.hold = true; });
    await set('temp',{lat:-24});
    await set('off');
    assert(await page.evaluate(()=>window.cancelled && !statusLayer.text));
    await page.evaluate(()=>{ layers.destroy(); setLayer('temp'); });
    assert.equal(await page.locator('.ponto-amostras').count(),0);
    assert.deepEqual(await page.evaluate(()=>mapErrors),[]);
    assert.deepEqual(errors,[]);
    console.log('OK · amostras em grade, unidades, horários, radar, animação, expiração e cancelamento.');
  } finally { await browser.close(); }
})().catch(e=>{ console.error(e); process.exitCode=1; });
