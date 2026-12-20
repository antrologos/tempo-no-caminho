/* Contratos meteorológicos comuns aos dois apps. As previsões principais
   podem combinar fontes diferentes. Compare a mesma entrada antes da mistura.
   PONTO_ROOT=../tempo-no-ponto node test/paridade.js (fontes e sites)
   PONTO_DOCS=../tempo-no-ponto/docs node test/paridade.js (somente sites) */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname,'..');
const point = process.env.PONTO_ROOT || ['tempo-no-ponto-repo','tempo-no-ponto']
  .map(name=>path.resolve(root,'..',name)).find(dir=>fs.existsSync(path.join(dir,'src/ponto/weather.js')));
const read = (dir,name)=>fs.readFileSync(path.join(dir,name),'utf8');
const H = 3600000, start = Date.UTC(2026,11,31,23), place = {lat:-23.55,lon:-46.65};
const wn = 'google_weathernext3_ensemble_mean';
class Clock extends Date { static now(){ return start; } }

// Execute os módulos embarcados no HTML sem iniciar o DOM, o mapa ou o GPS.
// Marcador ausente deve falhar, sem recorrer silenciosamente à outra versão.
function modules(text,route,request){
  function block(begin,end='\n})();'){
    const i=text.indexOf(begin), j=text.indexOf(end,i+begin.length);
    assert(i>=0 && j>i,'Não foi possível localizar o módulo '+begin);
    return text.slice(i,j+end.length);
  }
  const code = [block('const RainGuide =','\n};'),block('const Solar ='),
    block('const WeatherNext ='),block('function tzlookup(', '\n')];
  if(route) code.push(block('const MIN =','\n}'),block('const isoUTC =','\n'),
    block('function hav(a, b){','\n}'),block('const zoneCountries =','\n'),
    block('const Journey ='),block('const openUnits =','\n}'),
    block('function hourlyGrid(arr){','\n}'),block('function valueAt(','\n}'),block('const hourIdx =','\n'));
  else code.push(block('const HOUR ='),block('const PointWeather ='));
  const extras=route ? 'Journey,openSeries,hourlyGrid,valueAt' : 'PointTime,PointWeather';
  return vm.runInNewContext(code.join('\n')+'\n;({RainGuide,Solar,WeatherNext,tzlookup,'+extras+'})',{
    URLSearchParams, Date:Clock, AppError:class extends Error {}, AbortController, setTimeout, clearTimeout,
    Budget:{wait:()=>0,spend:()=>{}}, getJSON:request,
    fetch:async url=>({ok:true,json:()=>request(url)})
  },{timeout:3000});
}

function common(route,point){
  for(const app of [route,point]){
    for(const [mm,label] of [[null,'Sem dados'],[NaN,'Sem dados'],[-1,'Sem dados'],[0,'Sem chuva'],
      [0.1,'Traços de chuva'],[0.2,'Chuva fraca'],[2,'Chuva moderada'],[6,'Chuva forte'],[15,'Chuva muito forte']])
      assert.equal(app.RainGuide.label(mm),label,'Intensidade para '+mm+' mm');
    assert.equal(app.Solar.position(91,0,start),null);
    assert.equal(app.Solar.day(80,0,start).polar,'night');
    assert.equal(app.Solar.day(-80,0,start).polar,'day');
  }
  const epoch=Date.UTC(2026,11,19);
  for(const [lat,lon,rise,set] of [[-23.55052,-46.63331,496,1312],[27.7172,85.324,64,688]]){
    const day=app=>app.Solar.day(lat,lon,epoch+12*H);
    const a=day(route), b=day(point);
    for(const [key,minute] of [['sunrise',rise],['sunset',set]]){
      assert(Math.abs(a[key]-b[key])<1000,'Transição solar divergente em '+lat);
      assert(Math.abs((a[key]-epoch)/60000-minute)<1,'Minuto solar inesperado em '+lat);
      for(const t of [a[key]-60000,a[key]+60000]){
        const night=route.Solar.at({lat,lon},t).night;
        assert.equal(night,point.Solar.position(lat,lon,t).night);
        assert.equal(night,(key==='sunrise')===(t<a[key]));
      }
    }
  }
  for(const [lat,lon,t,offset] of [[place.lat,place.lon,start,-180],[27.7172,85.324,start,345],
    [40.71,-74,Date.UTC(2026,10,1,5),-240],[40.71,-74,Date.UTC(2026,10,1,6),-300]]){
    const local=route.Journey.local({lat,lon},t), zone=point.tzlookup(lat,lon);
    const parts=point.PointTime.at(zone).parts(t);
    assert.equal(local.zone,zone);
    assert.equal(parts.offset,offset);
    assert.equal(local.date,parts.date.slice(5).split('-').reverse().join('/'));
    assert.equal(local.clock.replace(':','h').replace(/h00$/,'h'),parts.h);
    assert.equal(local.offset,'UTC'+(offset<0?'−':'+')+new Date(Math.abs(offset)*60000).toISOString().slice(11,16));
  }
}

// A amostra das 2h falta. Há chuva ao virar o ano, zero explícito e dados
// no sétimo dia. Só devolvemos campos de fato pedidos pela produção.
function sample(query){
  const axis=[0,1,3,4,5,6,7,144,145];
  const hourly={time:axis.map(i=>(start+i*H)/1000)}, hourly_units={time:'unixtime'};
  const fields=query.get('hourly').split(',');
  function set(key,unit,fn){
    if(!fields.includes(key)) return;
    hourly_units[key]=unit;
    hourly[key]=axis.map(fn);
  }
  set('precipitation','mm',i=>i===1?2.8:i===3?0:i===4?null:i===145?8:1);
  set('precipitation_probability','%',i=>i===1?84:0);
  set('temperature_2m','°C',i=>20+i%10);
  set('wind_speed_10m','km/h',i=>i%10);
  set('wind_gusts_10m','km/h',i=>30+i%10);
  set('snowfall','cm',i=>i===3?0.2:0);
  set('relative_humidity_2m','%',()=>89);
  set('cloud_cover','%',()=>70);
  [10,25,50,75,90].forEach((level,k)=>set('precipitation_p'+level,'mm',i=>
    (i===1?[0,0,1.8,3.4,5.1]:i===5?[0,4,1,3,5]:i===145?[7,7,8,9,11]:[0,0,0,0,0])[k]));
  return {latitude:place.lat,longitude:place.lon,utc_offset_seconds:0,hourly,hourly_units};
}

async function verify(caminho,ponto){
  const calls=[];
  function request(url){
    const q=new URL(url).searchParams;
    calls.push(q);
    return sample(q);
  }
  const a=modules(caminho,true,request), b=modules(ponto,false,request);
  common(a,b);
  const end=start+145*H;
  const load=source=>b.PointWeather.load({...place,start,end,source});
  const main=await load('main');
  assert.equal(main.length,145);
  const doc=sample(calls.find(q=>q.get('models')==='best_match'));
  const {t0,row}=a.hourlyGrid([doc]);
  for(const [key,name,mode] of [['rain','precipitation','bucket'],['gust','wind_gusts_10m','bucket'],
    ['temp','temperature_2m','interp'],['wind','wind_speed_10m','interp'],['snow','snowfall','bucket']]){
    const data={[name]:[row(0,a.openSeries(doc,name,name))]};
    for(const p of main) assert.equal(a.valueAt({t0,data},name,0,p.t,mode),p[key],key+' em '+new Date(p.t).toISOString());
  }
  assert.equal(main[0].chance,84);
  assert.equal(main[1].rain,null);
  assert.equal(main[2].rain,0);
  assert.equal(main[2].temp,null);
  assert.equal(main[144].rain,8);

  calls.length=0;
  const pts=main.map(({t},i)=>({...place,t,i}));
  const route=await a.WeatherNext.route(pts), rows=await load('wn');
  assert.equal(calls.length,2,'Uma única célula em cada app');
  for(const q of calls){
    assert.equal(q.get('models'),wn);
    assert.equal(q.get('timezone'),'GMT');
    assert.equal(q.get('timeformat'),'unixtime');
  }
  assert.equal(calls[1].get('end_hour'),'2027-01-07T00:00');
  assert.equal(calls[0].get('end_date'),'2027-01-07');
  assert.equal(route.length,145);
  assert.equal(rows.length,145);
  for(const [i,{data:d,time}] of route.entries()){
    const p=rows[i];
    assert.equal(time,p.t);
    assert.equal(p.chance,null,'WeatherNext não fornece porcentagem exata');
    assert.deepEqual([p.rain,p.temp,p.wind,p.snow,p.humid,p.cloud,structuredClone(p.prob)],
      [d?.mm[0]??null,d?.series[1][0]??null,d?.series[2][0]??null,d?.snow??null,d?.humidity??null,
        d?.clouds??null,structuredClone(d?.ranges[0]??null)],'WeatherNext em '+new Date(time).toISOString());
  }
  assert.deepEqual(structuredClone(route[0].data.ranges),[[50,75],[25,50],[0,10]]);
  assert.equal(rows[0].rain,2.8);
  assert.equal(rows[0].medians.rain,1.8);
  assert.equal(rows[1].rain,null);
  assert.equal(rows[2].rain,0);
  assert.equal(rows[3].rain,null);
  assert.equal(rows[4].prob,null,'Percentis invertidos');
  assert.equal(rows[10].origin,null);
  assert.equal(rows[144].rain,8);
  assert.deepEqual(structuredClone(rows[144].prob),[90,100]);
  for(const app of [a,b]){
    const bad=sample(calls[0]);
    bad.hourly_units.precipitation='inch';
    assert.equal(app.WeatherNext.read(bad,start).mm[0],null);
    bad.hourly.time[1]=bad.hourly.time[0];
    assert.equal(app.WeatherNext.read(bad,start),null);
  }
}

(async()=>{
  assert(point || process.env.PONTO_DOCS,'Indique PONTO_ROOT ou PONTO_DOCS do Tempo no Ponto.');
  if(!process.env.PONTO_DOCS){
    const source=(dir,names)=>names.map(n=>read(dir,'src/'+n+'.js')).join('\n');
    assert.equal(read(root,'lab/point_guide.cjs'),read(point,'src/rain-guide.js'),
      'Rever a versão da regra de chuva do Ponto usada no laboratório');
    const shared=['rain-guide','solar','weathernext','vendor/tz'];
    await verify(source(root,[...shared,'app.1','app.1b','vendor/zones','journey']),
      source(point,[...shared,'ponto/time','ponto/weather']));
    console.log('OK · paridade das fontes dos dois aplicativos');
  }
  await verify(read(process.env.TNC_DOCS || path.join(root,'docs'),'index.html'),
    read(process.env.PONTO_DOCS || path.join(point,'docs'),'index.html'));
  console.log('OK · paridade dos sites para chuva, Sol, fusos, Open-Meteo e WeatherNext 3, incluindo lacunas e o sétimo dia');
})().catch(error=>{console.error(error);process.exitCode=1;});
