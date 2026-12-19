/* Conferência local com relógio controlado e respostas meteorológicas simuladas. */
const assert=require('node:assert/strict');
const {open}=require('./harness2');

(async()=>{
  const {browser,page:p,log}=await open({viewport:{width:390,height:844},touch:true});
  try{
    const result=await p.evaluate(async()=>{
      const {TripCheck:T,S,WeatherNext}=window.__tempoNoCaminho;
      const el=id=>document.querySelector('#'+id);
      const H=3600000, origin=Date.now(), pause=()=>new Promise(resolve=>setTimeout(resolve,0));
      let now=origin;
      const real=Date.now, confirm=window.confirm;
      Date.now=()=>now;
      const start=el('trial-start'), records=el('trial-records'), score=()=>el('trial-outcome').textContent;
      const row=()=>records.querySelector('input');
      const from=Math.floor(origin/H)*H+3*H;
      const point={t:from+1,from,to:from+H,pop:.25,popApp:.25,med:1,modelsAt:origin};
      const site={lat:-23.55,lon:-46.63};
      Object.assign(S,{demo:false,route:{},routeId:123,draft:false,from:site,to:null,
        wx:{fetchedAt:origin},trip:{dep:from,pts:[point]},samples:[site]});
      el('drawer').hidden=false; el('conf').hidden=false;
      el('trial').open=true;
      T.refresh();
      const stamp=S.wx.fetchedAt;
      const test={};
      S.wx.fetchedAt=now-3*H; T.refresh();
      test.stale=start.disabled;
      S.wx.fetchedAt=stamp; S.wx.cached=true; T.refresh(); test.cached=start.disabled;
      S.wx.cached=false; T.refresh();
      let finish;
      WeatherNext.query=()=>new Promise(resolve=>{finish=resolve;});
      start.click();
      const saved=point.popApp;
      point.popApp=.21349; finish([]); await pause();
      test.discarded=!row();
      point.popApp=saved; T.refresh();
      WeatherNext.query=async([spot])=>[{time:spot.t,point:spot,
        data:{start:Math.floor(spot.t/H)*H,mm:[0,0,2,4]}}];
      start.click(); await pause();
      const input=row();
      test.locked=input.disabled;
      now=point.to+1000; T.refresh();
      input.focus();
      const enter=value=>{input.value=value;input.dispatchEvent(new Event('input'));};
      enter('1.25');
      T.refresh(); T.refresh();
      test.focus=input===row() && document.activeElement===input && input.value==='1.25';
      test.text=score();
      enter('501');test.invalid=score();
      enter('0');test.zero=score();
      window.confirm=()=>false;el('conf-clear').click();
      test.cancel=row()===input && input.value==='0' && score()===test.zero;
      window.confirm=()=>true;el('conf-clear').click();
      test.cleared=!row()&&!score();
      window.confirm=confirm;
      const record={at:origin,from:point.from,to:point.to,open:.8,obs:0};
      test.invalidHour=T.score([{...record,from:point.from+1}]);
      test.apiOnly=T.score([{...record,open:null,main:.7,google:.9}]);
      // Expirar a partida deve preservar a digitação na chegada mais recente.
      now=origin;
      S.to={lat:-23.58,lon:-46.61};
      S.samples.push(S.to);
      S.trip.pts.push({...point,t:from+H+1,from:from+H,to:from+2*H});
      T.refresh(); start.click(); await pause();
      now+=60000; T.refresh(); start.click(); await pause();
      now=origin+6*H; T.refresh();
      const second=records.querySelectorAll('input')[1];
      second.focus(); second.value='3'; second.dispatchEvent(new Event('input'));
      now=origin+24*H; T.refresh();
      test.expired=T.score([record]);
      test.kept=row()===second && row().value==='3' && document.activeElement===second && !!score();
      now+=60000; T.refresh();
      test.expiredAll=!row()&&!score();
      Date.now=real;
      return test;
    });
    for(const k of ['stale','cached','discarded','locked','focus','cancel','cleared','kept','expiredAll'])
      assert.equal(result[k],true,k);
    for(const k of ['invalid','invalidHour','apiOnly','expired']) assert.equal(result[k],'',k);
    assert.match(result.text,/WeatherNext 3 0,75 mm/);
    assert.match(result.zero,/Brier/);
    assert.doesNotMatch(result.text,/Google/);
    assert.deepEqual(log.errors.filter(x=>x.startsWith('pageerror')),[]);
    console.log('OK · conferência preserva a digitação, rejeita dados vencidos e respeita a confirmação.');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
