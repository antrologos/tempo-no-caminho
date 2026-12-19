'use strict';
/* Executar o próprio computeTrip com um único ponto fixo. O código avaliado
   vem exclusivamente do checkout. As entradas meteorológicas são só JSON. */
const fs = require('node:fs');
const path = require('node:path');
const source = id => fs.readFileSync(path.join(__dirname, '../src/app.'+id+'.js'),'utf8');
const base = source('1');
function section(from, until) {
  const a = base.indexOf(from), b = until ? base.indexOf(until,a) : base.length;
  if (a<0 || b<=a) throw Error('Código do aplicativo mudou. Rever o adaptador.');
  return base.slice(a,b);
}

const engine = new Function('Date', [
  '"use strict";',
  section('const MIN', 'const measureCtx'),
  section('const MODELS', 'const API ='),
  section('function valueAt('),
  'const API = {}; let S;',
  source('1b'), source('1d'),
  'return ('+replay.toString()+')'
].join('\n'));

function replay(spot, core, ensembles) {
  if(MODELS.map(m=>m.id).join()!==core.join() ||
     ENS.map(m=>'ensemble_'+m.id).join()!==ensembles.join())
    throw Error('Modelos de produção mudaram. Rever o painel.');
  if (WET!==.2 || Calib.active()) throw Error('Critério operacional mudou');
  const stamps=spot.map(s=>s.end), t0=Math.min(...stamps)-HOUR;
  const n=2+(Math.max(...stamps)-t0)/HOUR;
  if (!Number.isInteger(n) || n<3 || n>171 || new Set(stamps).size!==stamps.length)
    throw Error('Janela inválida');
  const wx=emptyWx();
  wx.list=MODELS;
  const series=fn=>{
    const result=Array(n).fill(null);
    for (const s of spot) result[(s.end-t0)/HOUR]=fn(s)??null;
    return result;
  };
  const known=new Set(stamps);
  for(const {id} of MODELS){
    const hourly=series(s=>s.models[id]);
    for(const s of spot){
      for(const [key,offset] of [['_previous_mm',-1],['_next_mm',1]]){
        const i=(s.end-t0)/HOUR+offset;
        if (i>=0 && i<n && !known.has(s.end+offset*HOUR))
          hourly[i]=s.models[id+key]??null;
      }
    }
    wx.models[id]={t0,n,data:{precipitation:[hourly]}};
  }
  wx.ens.list=ENS;
  for(const {id} of ENS){
    const key='ensemble_'+id, m=Math.max(...spot.map(s=>s.models[key]?.length??0));
    wx.ens.data[id]={t0,n,m,rows:[Array.from({length:m},(_,j)=>series(s=>s.models[key]?.[j]))]};
  }
  S={demo:true,mode:'car',slack:0,samples:[{t:0,dist:0,w:0}],route:{dur:0},wx};
  return spot.map(s=>{
    // Meia hora após o início, no centro do intervalo avaliado.
    const p=computeTrip(s.end-HOUR/2).pts[0];
    if(p.to!==s.end || p.src==='g') throw Error('Desalinhamento de hora ou fonte');
    return {end:s.end,pop:p.popApp,p6:p.ens?.p6??null,median:p.med,
      wet_median:p.conditional,members:p.ens?.n??0,core:p.n};
  });
}

const input=JSON.parse(fs.readFileSync(0,'utf8'));
const run=engine({now:()=>input.decision});
process.stdout.write(JSON.stringify(input.spots.map(spot=>run(spot,input.core,input.ensembles))));
