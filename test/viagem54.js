/* Integração da luz, do horário local e da conferência sem persistência. */
const {open,planTrip,WP}=require('./harness2');
const assert=require('node:assert/strict');
(async()=>{
 const {page:p,browser,log}=await open({viewport:{width:390,height:844},touch:true});
 try{
   await p.addInitScript(()=>localStorage.setItem('tnc-gkey','AIza-simulada'));
   await p.reload();
   const calls=[];
   await p.route(/ensemble-api\.open-meteo\.com.*weathernext/,async r=>{
     const url=new URL(r.request().url()),q=url.searchParams;
     calls.push(url);
     const t=Date.parse(q.get('start_date')+'T00:00:00Z')/1000;
     return r.fulfill({json:{latitude:Number(q.get('latitude')),longitude:Number(q.get('longitude')),utc_offset_seconds:0,
       hourly_units:{time:'unixtime',precipitation_p50:'mm'},hourly:{time:Array.from({length:72},(_,i)=>t+i*3600),precipitation_p50:Array(72).fill(2.25)}}});
   });
   const target=new Date(Date.now()+3*3600000), zone='America/Sao_Paulo', civil=d=>d.toLocaleDateString('en-CA',{timeZone:zone});
   // A rota fixa da bancada termina nas coordenadas de WP. As sedes do
   // IBGE podem ficar a quilômetros dali e o comparador exige até 250 m.
   const point=([lon,lat])=>lat+', '+lon;
   await planTrip(p,{from:point(WP[0]),to:point(WP.at(-1)),pickList:false,
     dayOffset:civil(new Date())===civil(target)?0:1,time:target.toLocaleTimeString('en-GB',{timeZone:zone,hour:'2-digit',minute:'2-digit'})});
   await p.waitForFunction(()=>window.__tempoNoCaminho.S.wx.fog?.list.length);
   const result=await p.evaluate(()=>{
     const {S,Journey}=window.__tempoNoCaminho;
     const instant=Date.parse('2026-12-19T21:32:00Z'),lat=-23.55052,lon=-46.63331;
     const sample={lat,lon,piece:[[lon,lat],[lon,lat-.001]]};
     const point={t:instant,night:true,risks:[]};
     Journey.annotate(point,sample,'CLEAR');
     const stamp=(lat,lon)=>Journey.local({lat,lon},instant);
     const selected=Number(document.querySelector('#trial-place').value), site=selected===0?S.from:S.to;
     const madrid={lat:38.8786,lon:-6.9703};
     return {dawn:Journey.daylight(madrid,Date.parse('2026-12-19T23:02:00Z')),sp:stamp(lat,lon),es:stamp(38.8786,-6.9703),pt:stamp(38.881,-7.163),
       np:stamp(27.7172,85.324),jp:stamp(35.6812,139.7671),
       cities:S.trip.pts.every(v=>v.local?.country==='Brasil'),night:point.night,
       sunlight:S.trip.sun.spans.map(s=>s.key),coords:[site.lat.toFixed(4),site.lon.toFixed(4)],
       route:S.route.google,init:S.trip.pts[0].pop,rows:document.querySelectorAll('#trial-place option').length};
   });
   assert.doesNotMatch(result.dawn,/19\/12/);assert.match(result.dawn,/nascer/);
   assert.equal(result.sp.clock,'18:32');assert.equal(result.night,false);
   assert.equal(result.es.clock,'22:32');assert.equal(result.pt.clock,'21:32');
   assert.equal(result.np.clock,'03:17');assert.equal(result.jp.date,'20/12');
   assert.ok(result.cities && result.sunlight.length && result.route);
   assert.equal(calls.length,0);assert.ok(result.rows);
   await p.locator('[data-menu]:visible').first().click();
   await p.locator('#drawer #trial summary').click();
   await p.locator('#trial-start').click();
   await p.waitForFunction(()=>document.querySelector('#trial-records input'),null,{timeout:15000});
   assert.equal(calls.length,1);assert.equal(calls[0].searchParams.get('latitude'),result.coords[0]);
   assert.equal(calls[0].searchParams.get('longitude'),result.coords[1]);
   assert.ok(!calls[0].href.includes('AIza'));
   assert.equal(await p.locator('#trial-records input').isDisabled(),true);
   assert.ok(await p.locator('.drawer-card').evaluate(e=>e.scrollWidth<=e.clientWidth+1));
   const measured=await p.evaluate(()=>{
     const {S,TripCheck}=window.__tempoNoCaminho;
     const p=S.trip.pts[0];
     const real=Date.now;
     Date.now=()=>S.trip.pts.at(-1).to+1000;
     TripCheck.refresh();
     const el=document.querySelector('#trial-records input');
     el.value='0';el.dispatchEvent(new Event('change'));
     const text=document.querySelector('#trial-outcome').textContent;
     const bad=TripCheck.score([{at:1,from:2,to:3,main:.3,obs:null}]);
     Date.now=real;
     return {text,bad,unchanged:p.pop,tags:Object.keys(localStorage).filter(k=>/trial|study|comparison/.test(k))};
   });
   assert.match(measured.text,/Brier/);assert.doesNotMatch(measured.text,/Google/);assert.match(measured.text,/WeatherNext 3 2,25 mm/);
   assert.equal(measured.bad,'');assert.equal(measured.unchanged,result.init);assert.deepEqual(measured.tags,[]);
   await p.evaluate(()=>document.querySelector('#trial-clear').click());
   assert.equal(await p.locator('#trial-records input').count(),0);
   assert.deepEqual(log.errors.filter(s=>s.startsWith('pageerror')),[]);
   console.log('OK · relógios por local, luz solar e avaliação por hora com Google simulado e previsão aberta.');
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
