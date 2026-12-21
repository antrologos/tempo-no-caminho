// node test/ponto-interno.js, após npm run build. Tudo, inclusive o site, é servido em memória.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const docs = path.resolve(__dirname, '../docs');
const site = 'https://antrologos.github.io/tempo-no-caminho/';
const key = 'chave-sintetica-do-teste-local';
const gps = {latitude: -19.8735123, longitude: -44.0031123, accuracy: 18};
const hour = 3600000;
const iso = t => new Date(t).toISOString().replace('.000Z', 'Z');

function google(q, now) {
  const offset = Number(q.get('pageToken'));
  const total = Math.min(+q.get('hours') || 240, 240);
  const end = Math.min(offset + Math.min(+q.get('pageSize') || 24, 24), total);
  const forecastHours = [];
  for (let i = offset; i < end; i++) {
    const t = now + i * hour;
    forecastHours.push({
      interval: { startTime: iso(t), endTime: iso(t + hour) },
      weatherCondition: {type:'RAIN_SHOWERS'},
      temperature: {degrees: 24, unit: 'CELSIUS'},
      precipitation: {
        probability: {percent: i === 0 ? 73 : 41, type:'RAIN'},
        qpf: {quantity: i === 0 ? 1.8 : 0.7, unit:'MILLIMETERS'}
      },
      relativeHumidity: 80, cloudCover: 70,
      wind: {direction:{degrees:120}, speed:{value:10, unit:'KILOMETERS_PER_HOUR'}}
    });
  }
  const body = {forecastHours, timeZone:{id:'America/Sao_Paulo'}};
  if (end < total) body.nextPageToken = String(end);
  return body;
}

function meteo(q, start) {
  const first = q.has('start_hour') ? Date.parse(q.get('start_hour') + 'Z') : start;
  const last = q.has('end_hour') ? Date.parse(q.get('end_hour') + 'Z') : first + 168 * hour;
  const time = Array.from({length: (last-first)/hour+1}, (_,i) => (first + i*hour)/1000);
  const hourly = {time}, hourly_units = {time:'unixtime'};
  for (const name of (q.get('hourly') || '').split(',')) {
    const [field, quantile] = name.split(/_p(?=\d+$)/);
    let unit = '°C', value = 24;
    if (field === 'precipitation') {
      unit = 'mm';
      value = ({10:0,25:0,50:0.5,75:2,90:4})[quantile] ?? 0.8;
    } else if (field === 'wind_speed_10m') {
      unit = 'km/h'; value = 9;
    }
    hourly_units[name] = unit;
    hourly[name] = time.map(() => value);
  }
  const lons = q.get('longitude').split(',');
  const rows = q.get('latitude').split(',').map((lat,i) => ({
    latitude:+lat, longitude:+lons[i], location_id:i, utc_offset_seconds:0, hourly, hourly_units
  }));
  return rows.length === 1 ? rows[0] : rows;
}

async function run(browser, hasKey) {
  const context = await browser.newContext({
    viewport:{width:390, height:844}, hasTouch:true, isMobile:true, serviceWorkers:'block',
    timezoneId:'America/Sao_Paulo', permissions:['geolocation'], geolocation:gps
  });
  const calls = {sessions:0, tiles:0, forecasts:[], wn:0, frames:0};
  const errors = [];
  let denyWeather = false;
  let start = Math.floor(Date.now() / hour) * hour;
  // Bloquear toda requisição imprevista, inclusive do iframe ou dos workers.
  await context.route('**/*', route => {
    const req = route.request();
    const u = new URL(req.url()), q = u.searchParams;
    const headers = {'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*',
      'Access-Control-Allow-Methods':'GET, POST, OPTIONS'};
    const json = data => route.fulfill({headers, json:data});
    if (req.method() === 'OPTIONS') return route.fulfill({headers, status:204});
    if (u.href.startsWith(site)) {
      const file = u.pathname.slice(new URL(site).pathname.length) || 'index.html';
      if (file === 'local/index.html') calls.frames++;
      const target = path.join(docs, file);
      if (fs.existsSync(target) && fs.statSync(target).isFile()) return route.fulfill({path:target});
      return route.fulfill({status:404});
    }
    if (u.hostname === 'tile.googleapis.com') {
      if (u.pathname.endsWith('/createSession')) {
        calls.sessions++;
        return json({session:'sessao-simulada', expiry:String(start/1000+1209600),
          tileWidth:512, tileHeight:512, imageFormat:'png'});
      }
      if (u.pathname.includes('/viewport')) return json({copyright:'Dados do mapa © Google', maxZoomRects:[]});
      calls.tiles++;
      return route.fulfill({headers, contentType:'image/png',
        body:Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==','base64')});
    }
    if (u.hostname === 'weather.googleapis.com' && u.pathname.endsWith('/forecast/hours:lookup')) {
      calls.forecasts.push({lat:+q.get('location.latitude'), lon:+q.get('location.longitude'),
        key:q.get('key') || req.headers()['x-goog-api-key']});
      if (denyWeather) return route.fulfill({headers, status:403,
        json:{error:{code:403, status:'PERMISSION_DENIED', message:'Weather API desativada'}}});
      return json(google(q, start));
    }
    if (u.hostname.endsWith('.open-meteo.com') && q.has('hourly') && q.has('latitude')) {
      if (q.get('models') === 'google_weathernext3_ensemble_mean') calls.wn++;
      return json(meteo(q, start));
    }
    if (u.hostname === 'photon.komoot.io') return json({features:[]});
    if (u.hostname === 'tiles.openfreemap.org') return json({version:8, sources:{},
      layers:[{id:'bg', type:'background', paint:{'background-color':'#f4f4f4'}}]});
    return route.abort();
  });
  const page = await context.newPage();
  page.setDefaultTimeout(35000);
  page.on('pageerror', e => errors.push(e.message));
  await page.addInitScript(k => {
    if (window.top !== window) return;
    if (k) localStorage.setItem('tnc-gkey', k);
    localStorage.setItem('tnp-gps-auto', 'off');
  }, hasKey ? key : '');
  const point = page.frameLocator('#point-frame');
  async function openPoint() {
    await page.locator('#open-point').click();
    await page.locator('#point-frame').waitFor();
    assert.equal(page.url(), site + '#ponto');
    await point.locator('#gps').waitFor();
    assert.equal(new URL(await page.locator('#point-frame').getAttribute('src'), site).href, site+'local/index.html');
  }
  const check = (selector, pattern) => point.locator(selector).filter({hasText:pattern}).waitFor();
  async function select(button, choice) {
    await point.locator(button).click();
    await point.locator('#dialog .option').filter({hasText:choice}).click();
  }
  try {
    await page.goto(site, {waitUntil:'domcontentloaded'});
    assert.equal(calls.frames, 0, 'O Ponto só carrega quando solicitado');
    await openPoint();
    // O GPS do Chromium usa o relógio real. Fixar o navegador e a previsão na
    // hora da posição evita que uma virada de hora desloque os valores simulados.
    await context.setGeolocation(gps);
    const fix = new Date();
    start = Math.floor(fix.getTime() / hour) * hour;
    await page.clock.setFixedTime(fix);
    await point.locator('#gps').click();
    await check('#place', /Minha localização/);
    await check('#coords', /-19\.8735.*-44\.0031/);
    if (hasKey) {
      await check('#source', /Google/);
      await check('#metrics', /73\s*%.*1,8\s*mm/s);
      assert(calls.forecasts.some(f => f.key === key && Math.abs(f.lat-gps.latitude) < 0.0001 &&
        Math.abs(f.lon-gps.longitude) < 0.0001), 'Consulta Google com a chave e o GPS do Caminho');
      if (process.env.PONTO_SCREENSHOT) await page.screenshot({path:process.env.PONTO_SCREENSHOT});
      const time = await point.locator('#time').textContent();
      await point.locator('#next').click();
      await check('#metrics', /41\s*%.*0,7\s*mm/s);
      const nextTime = await point.locator('#time').textContent();
      assert.notEqual(nextTime, time);
      await point.locator('#week').click();
      await check('#dialog .week-source', /Google/);
      const days = point.locator('#dialog .rain-day');
      assert.equal(await days.count(), 7);
      assert.match(await days.last().locator('.peak').textContent(), /41\s*%/);
      assert.match(await days.last().locator('.total').textContent(), /16,8\s*mm/);
      await point.locator('#close').click();
      await point.locator('#back-route').click();
      await page.locator('#point-frame').waitFor({state:'hidden'});
      assert.equal(page.url(), site);
      await page.locator('#to').waitFor();
      await openPoint();
      await check('#coords', /-19\.8735.*-44\.0031/);
      assert.equal(await point.locator('#time').textContent(), nextTime);
      assert.equal(calls.frames, 1, 'O retorno preserva o Ponto aberto');
      assert(calls.sessions && calls.tiles, 'Mapa Google usou sessão e blocos locais');
      await select('#alt', /WeatherNext 3/);
      await check('#source', /WeatherNext 3/);
      await check('#metrics', /0,8\s*mm/);
      await select('#alt', /Google Weather API/);
      await check('#source', /Google Weather API/);
      await check('#metrics', /41\s*%.*0,7\s*mm/s);
      await select('#use-route', /Ir para este ponto/);
      await page.locator('#point-frame').waitFor({state:'hidden'});
      assert.match(await page.locator('#to').inputValue(), /Minha localização/);
      const destination = await page.evaluate(() => window.__tempoNoCaminho.S.pick.to);
      assert.equal(destination.lat, gps.latitude);
      assert.equal(destination.lon, gps.longitude);
      // Uma chave válida para o mapa pode não autorizar previsões.
      denyWeather = true;
      await openPoint();
      await check('#error', /permissão da Weather API/);
      await check('#source', /Google Weather API/);
      assert.doesNotMatch(await point.locator('#metrics').textContent(), /\d/);
    } else {
      await check('#source', /WeatherNext 3/);
      await check('#metrics', /0,8\s*mm/);
      assert(calls.wn > 0);
      await select('#alt', /Google Weather API/);
      await check('#point-key-status', /Nenhuma chave salva/);
      assert.equal(calls.forecasts.length, 0);
      assert.equal(calls.sessions, 0);
    }
    assert.deepEqual(errors, []);
    console.log('OK Ponto interno', hasKey ? 'com Google' : 'sem chave, WeatherNext 3');
  } catch (err) {
    console.error('Diagnóstico', {sessions:calls.sessions, tiles:calls.tiles, google:calls.forecasts.length,
      wn:calls.wn, frames:calls.frames, errors});
    if (await page.locator('#point-frame').count()) {
      console.error(await point.locator('#source, #metrics, #place, #coords, #error, #gps-status').allTextContents());
    }
    throw err;
  } finally {
    await context.close();
  }
}

(async () => {
  const executablePath = process.env.CHROMIUM_PATH || (!fs.existsSync(chromium.executablePath()) && fs.existsSync('/usr/bin/chromium') ? '/usr/bin/chromium' : undefined);
  const browser = await chromium.launch({executablePath, args:['--enable-unsafe-swiftshader']});
  try {
    await run(browser, true);
    await run(browser, false);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
