"""Ensaio local da integração por minuto. Apenas situações fictícias, sem rede."""

import json
import os
from pathlib import Path
import subprocess


# Executar o código do produto num contexto vazio. Os únicos valores de entrada
# são o código do repositório e os casos sintéticos declarados abaixo.
_REPLAY = r"""
'use strict';
const {monitor}=require('./lab/live_replay.cjs');
const vm = require('node:vm'), fs = require('node:fs');
const spacing=JSON.parse(process.argv[1]);
let code=fs.readFileSync('src/short.js','utf8');
if(spacing){
  const pattern='[0,10,30,60]';
  if(code.split(pattern).length!==2) throw Error('Rever plano de amostragem');
  code=code.replace(pattern,JSON.stringify(spacing));
}
const script = new vm.Script([fs.readFileSync('src/app.1e.js','utf8'),code,
  'Object.assign(this,{Short,Goog,GMap})'].join('\n'));
const MIN = 60000, HOUR = 60*MIN, start = Date.UTC(2026,0,1,23,30);
const iso = t => new Date(t).toISOString();
const seg = (a,b,type='NONE') => ({
  timeFrame:{startTime:iso(start+a*MIN),endTime:iso(start+b*MIN)}, type,
  intensity:type==='RAIN'?'HEAVY':'NO_INTENSITY', probability:type==='NONE'?0:85
});
const dry = seg(0,360);
const storm = (a,b) => [seg(0,a),seg(a,b,'RAIN'),seg(b,360)].filter(s=>
  s.timeFrame.startTime<s.timeFrame.endTime);

async function run(segments, options={}) {
  let now=start, pages=0, invalidRequest=false;
  const noop=()=>{}, elements={}, $=id=>elements[id] ||= {addEventListener:noop};
  const store = new Map([['tnc-gkey','synthetic']]);
  if(options.capped) store.set('tnc-gminute',JSON.stringify({m:'2026-01',n:4500}));
  const samples=Array.from({length:61},(_,i)=>({lat:i/100,lon:0,dist:i*1000,t:i*60}));
  if(options.loop) samples[60].lat=samples[0].lat;
  const S={samples,routeId:1,routeMode:'car',route:{},trip:{dep:start,arr:start+HOUR,
    pts:samples.map(s=>({t:start+s.t*1000}))}};
  async function fetch(url,config) {
    const u=new URL(url), q=u.searchParams, ok=body=>({ok:true,json:async()=>body});
    if(u.pathname.endsWith('/createSession')) return ok({session:'synthetic'});
    pages++;
    if(u.origin!=='https://weather.googleapis.com' || u.pathname!=='/v1/forecast/minutes:lookup' ||
       !q.has('location.latitude') || !q.has('location.longitude') || q.get('key')!=='synthetic' ||
       config?.cache!=='no-store' || config.redirect!=='error') invalidRequest=true;
    if(q.has('pageToken')) return options.pageError?{ok:false,status:503}:ok({segments});
    if(options.pageError || options.second) return ok({segments:[seg(-10,0)],nextPageToken:'p2'});
    const local = options.originOnly && +q.get('location.latitude')!==0 ? [dry] : segments;
    return ok({segments:local,overallPredictionTimeframe:dry.timeFrame});
  }
  const ctx={S,API:{},MIN,HOUR,$,URLSearchParams,AbortController,fetch,
    Date:class extends Date{constructor(...args){super(...(args.length?args:[now]));} static now(){return now;}},
    setTimeout:noop,clearTimeout:noop,document:{addEventListener:noop,hidden:!!options.hidden},
    window:{addEventListener:noop},
    localStorage:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)},
    Prefs:{get:()=>({})},primGoogle:()=>false,clamp:(x,a,b)=>Math.min(b,Math.max(a,x)),
    Live:{on:()=>true,hasFix:()=>!options.noGps,etaPaused:()=>false,render:()=>ctx.Short.render()},
    nf:String,esc:String,dayLabel:iso,hhmm:t=>iso(t).slice(11,16)};
  script.runInNewContext(ctx);
  if(!options.noMap) await ctx.GMap.style(false);
  $('#short-rain').checked=!options.disabled;
  await ctx.Short.refresh(0);
  const html=$('#short-live').innerHTML||'', notices=ctx.Short.alerts();
  const risk=notices.filter(s=>/Chuva forte|Granizo/i.test(s));
  const result={pages, invalid_request:invalidRequest,
    warned:risk.length>0, risk_count:risk.length, dry:/Sem precipitação prevista/.test(html),
    gaps:/sem previsão|sem cobertura|parcial|indisponível/i.test(html),
    billed_counter:ctx.Goog.usage('rain')};
  if(options.trip) {
    const show=monitor(samples.length,ctx.Short);
    function panel(m){
      const view=show(S.trip.pts,m,now);
      if(view.tones) result.first_sound_min??=m;
    }
    panel(0);
    result.ever_warned=result.warned;
    for(let m=10;m<60;m+=10) {
      now=start+m*MIN;
      S.liveFrom=m;
      await ctx.Short.refresh(m);
      panel(m);
      result.total=pages;
      result.ever_warned ||= ctx.Short.alerts().some(s=>/Chuva forte|Granizo/i.test(s));
    }
  }
  if(options.clock) {
    now=start+10*MIN-1;
    await ctx.Short.refresh(10);
    result.before_due=pages;
    now++;
    await ctx.Short.refresh(10);
    result.at_due=pages;
    now+=HOUR;
    ctx.Short.render();
    result.stale=/Chuva forte|Granizo|Sem precipitação prevista/i.test($('#short-live').innerHTML);
  }
  return result;
}
(async()=>{
  const cases={
    dry:await run([dry]), at_eta:await run(storm(10,11),{clock:true}),
    before_eta:await run(storm(9,10)), between:await run(storm(15,25)),
    boundary:await run(storm(60,61)), hail:await run([seg(0,360,'HAIL')]),
    wrong_place:await run(storm(10,11),{originOnly:true}),
    loop:await run(storm(60,61),{loop:true,originOnly:true}),
    empty:await run([]), overlap:await run([dry,seg(0,360,'HAIL')]),
    bad_zone:await run([{...dry,timeFrame:{startTime:'2026-01-01T23:30:00',endTime:iso(start+HOUR)}}]),
    page_error:await run([dry],{pageError:true}), second:await run(storm(10,11),{second:true}),
    capped:await run([dry],{capped:true}), no_gps:await run([dry],{noGps:true}),
    no_map:await run([dry],{noMap:true}), disabled:await run([dry],{disabled:true}),
    hidden:await run([dry],{hidden:true})};
  // Um episódio homogêneo de cada vez. Separar primeira consulta e atualizações.
  const sweep=[];
  for(const duration of [1,5,10]) {
    const hits=[],any=[],tones=[],advanced=[],early=[],budget=new Set();
    for(let m=0;m+duration<=60;m++) {
      const sample=await run(storm(m,m+duration),{trip:true});
      budget.add(sample.total);
      if(sample.warned) hits.push(m);
      if(sample.ever_warned) any.push(m);
      if(sample.first_sound_min!=null) {
        tones.push(m);
        if(sample.first_sound_min<=m-10) early.push(m);
        if(sample.first_sound_min<m) advanced.push(m);
      }
    }
    if(budget.size!==1) throw Error('Custo variável');
    sweep.push({duration_min:duration,scenarios:61-duration,initial:hits.length,
      initial_starts_min:hits,with_refresh:any.length,audible:tones.length,advanced:advanced.length,
      ten_minutes:early.length,pages_per_trip:[...budget][0]});
  }
  process.stdout.write(JSON.stringify({cases,sweep}));
})().catch(()=>{process.exitCode=1});
"""


def verify(spacing=None):
    """Executa um teste sem chave, sem navegador e sem acesso à API."""
    if spacing is not None and spacing not in ((0,15,30,60), (0,10,25,60)):
        raise ValueError("Plano experimental desconhecido")
    result = subprocess.run(
        ["node", "-e", _REPLAY, json.dumps(spacing)], cwd=Path(__file__).resolve().parents[1],
        env={"PATH": os.environ.get("PATH", os.defpath), "TZ": "UTC"},
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=75,
    )
    if result.returncode:
        raise RuntimeError("Falha no ensaio local. Confira Node.js e os módulos do aplicativo.")
    report = json.loads(result.stdout)
    cases = report["cases"]
    findings = []
    if not cases["between"]["warned"]:
        findings.append("A primeira consulta não alertou para a chuva de +15 a +25 min.")
    if not cases["loop"]["warned"]:
        findings.append("A volta ao mesmo ponto em +60 min ficou sem alerta na primeira rodada.")
    overlap = cases["overlap"]
    if overlap["dry"] and not (overlap["gaps"] or overlap["warned"]):
        findings.append("Um intervalo seco ocultou granizo simultâneo na resposta contraditória.")
    report["findings"] = findings
    report["scope"] = "Simulação de integração em carro. Sem medição de acerto meteorológico."
    return report


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spacing", action="store_true", help="Comparar passagens simuladas, sem alterar o app")
    if parser.parse_args().spacing:
        for times in (None, (0,15,30,60), (0,10,25,60)):
            for r in verify(times)["sweep"]:
                print(times or "original", r["duration_min"], r["scenarios"], r["audible"],
                      r["advanced"], r["ten_minutes"], r["pages_per_trip"])
    else:
        print(json.dumps(verify(), ensure_ascii=False, indent=2))
