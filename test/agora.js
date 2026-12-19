/* Navegador móvel. GitHub, XML do S3 e um .nc sintético em memória. */
'use strict';
const {chromium} = require('playwright');
const assert=require('node:assert/strict'), path=require('node:path'), fs=require('node:fs');
const read=file=>fs.readFileSync(path.resolve(__dirname,'..',file),'utf8');
const file=require('node:zlib').gunzipSync(fs.readFileSync(path.join(__dirname,'fixtures','glm.nc.gz')));
const instant=Date.parse('2027-01-01T00:05:45Z'), min=60000;
const prefix='GLM-L2-LCFA/2027/001/00/';
const key=prefix+'OR_GLM-L2-LCFA_G19_s20270010004400_e20270010005000_c20270010005030.nc';
const entry=k=>'<Contents><Key>'+k+'</Key><Size>'+file.length+'</Size></Contents>';
const xml='<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/"><Name>noaa-goes19</Name><Prefix>'+prefix+
  '</Prefix><IsTruncated>false</IsTruncated>'+entry(key.replace('05030.nc','05010.nc'))+entry(key)+
  entry(key.replace('05030.nc','05550.nc'))+entry(key.replace('05000_e','05500_e'))+
  entry(key.replace('G19','G18'))+'</ListBucketResult>';
const headers={'access-control-allow-origin':'*'};
const origin='https://antrologos.github.io/tempo-no-caminho/';
const source='https://noaa-goes19.s3.amazonaws.com/';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH ||
   (!fs.existsSync(chromium.executablePath()) && fs.existsSync('/usr/bin/chromium') ? '/usr/bin/chromium' : undefined)});
 try{
   const ctx=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
   const p=await ctx.newPage(), errors=[], calls=[];
   p.on('pageerror',e=>errors.push(e.message));
   let time=instant, feed='ok', delay;
   await ctx.route('**/*',async r=>{
     const url=r.request().url();
     if(url===origin) return r.fulfill({contentType:'text/html',body:'<meta charset=utf-8><input id=pref-lightning type=checkbox><input id=pref-glm-expanded type=checkbox><p id=lightning></p><p id=lightning-detail></p>'});
     if(url===origin+'glm-worker.js') return r.fulfill({contentType:'text/javascript',body:'Date.now=()=>'+instant+';\n'+read('docs/glm-worker.js')});
     calls.push([url,r.request().headers().referer]);
     if(url.startsWith('https://raw.githubusercontent.com/')){
       if(feed==='wait') await new Promise(resolve=>{delay=resolve;});
       if(feed==='error') return r.abort();
       const iso=m=>new Date(time-m*min).toISOString();
       const old=feed==='old' ? 15 : 1;
       return r.fulfill({headers,json:{source:'NOAA GOES-19 GLM-L2-LCFA',schema:1,expected:30,received:30,coverage:'complete',
          domain:'goes19-americas-v1',bounds:[-130.2,-50,-31,50],flashes:[],generated_at:iso(0),latest_at:iso(old),
          window_start:iso(old+10),window_end:iso(old)}});
     }
     if(url===source+'?list-type=2&prefix='+prefix) return r.fulfill({headers,contentType:'application/xml',body:xml});
     if(url===source+key) return r.fulfill({headers,contentType:'application/octet-stream',body:file});
     return r.abort();
   });
   await p.goto(origin);
   const code=read('docs/index.html');
   const extract=(a,b)=>{const start=code.indexOf(a),end=code.indexOf(b,start);assert.ok(start>0&&end>start);return code.slice(start,end);};
   await p.addScriptTag({content:[
     'const MIN=60000,HOUR=MIN*60,$=s=>document.querySelector(s),Prefs={get:()=>({}),set:()=>{}};',
     'const live={on:false,fix:true}, Live={on:()=>live.on,hasFix:()=>live.fix,render:()=>Lightning.sync(),etaPaused:()=>false};',
     'const here={lat:-23.5,lon:-42.25},pointAt=()=>here,hav=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])*110000;',
     'let clock='+instant+';Date.now=()=>clock;const S={samples:[{t:0}],trip:{dep:clock,arr:clock+HOUR,k:1},route:{dur:3600}};',
     extract('const Snapshots =','const Nearby ='),extract('const DirectGLM =','const Lightning ='),read('src/lightning.js')
    ].join('\n')});
   const evaluate=async()=>p.evaluate(now=>{clock=now;Lightning.sync();},time);
   const waitText=pattern=>p.waitForFunction(s=>new RegExp(s).test(document.querySelector('#lightning-detail').textContent),pattern,{timeout:6000});
   await evaluate();
   await waitText('Sem detecção');
   assert.equal(calls.length,1,'não baixar arquivos com cache válido');
   const checks=await p.evaluate(xml=>{
     const end=clock-45000, list=Array.from({length:15},(_,i)=>({size:330000,start:end-20000*(i+1)}));
     const path=DirectGLM.prefix(end-20000), slots=new Map([[DirectGLM.label(end-20000),end-20000]]);
     const selected=DirectGLM.inventory(xml,path,slots,clock);
     for(const invalid of [xml.replace('false','true'),xml.replace('noaa-goes19','outro'),'<!DOCTYPE x>'+xml]){
       try{DirectGLM.inventory(invalid,path,slots,clock);return false;}catch(_){}
     }
     return [selected.map(f=>f.key),DirectGLM.prefix(Date.parse('2024-12-31T23:59:40Z')),
       ...[1,3,15].map(n=>DirectGLM.select(list,end,n).length),
       DirectGLM.select(list.map(f=>({...f,size:700000})),end,3).length];
   },xml);
   assert.deepEqual(checks,[[key],'GLM-L2-LCFA/2024/366/23/',1,3,15,2]);
   feed='old';
   await p.locator('#pref-glm-expanded').check();
   await waitText('Consulta direta à NOAA');
   assert.match(await p.locator('#lightning').textContent(),/Relâmpagos.*parcial/);
   assert.equal(calls.filter(([url])=>url===source+key).length,1);
   assert.ok(calls.every(([u,ref])=>!ref&&!/42\.25|23\.5|AIza/.test(u)));
   // Um instantâneo sem novos sinais não deve apagar o registro anterior.
   time+=6*min;feed='ok';await evaluate();await waitText('Último boletim há 1 min');
   assert.match(await p.locator('#lightning').textContent(),/Relâmpagos.*6 min/);
   await p.evaluate(()=>{live.on=true;live.fix=false;Lightning.sync();});
   assert.equal(await p.locator('#lightning').textContent(),'');
   assert.equal(await p.evaluate(()=>Lightning.mini()),'');
   await p.evaluate(()=>{live.fix=true;Lightning.sync();});
   assert.match(await p.locator('#lightning').textContent(),/Relâmpagos/);
   time+=15*min;feed='error';await evaluate();
   await waitText('Falha ao atualizar');
   assert.doesNotMatch(await p.locator('#lightning').textContent(),/Relâmpagos a até/);
   time+=6*min;await evaluate();await waitText('sem dados recentes');
   feed='ok';await p.evaluate(()=>window.dispatchEvent(new Event('online')));await waitText('Sem detecção');
   feed='wait';time+=6*min;await evaluate();
   for(let i=0;i<100&&!delay;i++)await p.waitForTimeout(20);
   assert.ok(delay);await p.locator('#pref-lightning').uncheck();
   delay();await p.waitForTimeout(100);
   assert.equal(await p.locator('#lightning').textContent(),'');
   assert.deepEqual(errors,[]);
   console.log('OK · contingência móvel GOES-19, revisão, limites de dados, posição, falhas, vencimento e cancelamento.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
