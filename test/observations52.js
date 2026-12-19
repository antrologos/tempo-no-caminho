/* Sem rede. Expiração, duplicação, geografia e segurança de apresentação. */
const fs=require('node:fs'), assert=require('node:assert/strict');
const read=n=>fs.readFileSync(__dirname+'/../src/'+n+'.js','utf8');
const MIN=60000, now=Date.parse('2026-12-19T10:00:00Z');
const iso=offset=>new Date(now-offset*MIN).toISOString();
const common={source:'NOAA GOES-19 GLM-L2-LCFA',schema:1,coverage:'complete',expected:30,received:30,
  generated_at:iso(1),window_start:iso(12),window_end:iso(2),latest_at:iso(2)};
const S={samples:[{t:0},{t:60}]};
const hav=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])*110000;
const light=new Function('$','MIN','S','hav','pointAt',read('lightning')+';return Lightning;')(
  ()=>null,MIN,S,hav,(r,t)=>({lat:-24,lon:-45+t/3600}));
const flash=age=>[(now-age*MIN)/1000,-24,-45];
const pts=[{lat:-24,lon:-45.1},{lat:-24,lon:-44.95}];
const sample={...common,flashes:[flash(4),flash(9),[flash(8)[0],-9,-43]]};
const get=changes=>light.analyse({...sample,...changes},pts,now);
assert.equal(get({}).count,2);
assert.equal(get({}).last,now-4*MIN);
assert.equal(get({}).partial,false);
assert.equal(get({received:29}).partial,true);
assert.equal(get({flashes:[flash(-1),flash(1),flash(15),null]}).count,0);
assert.equal(get({coverage:'unavailable'}),null);
assert.equal(get({latest_at:iso(45)}),null);
assert.equal(light.analyse(sample,pts,now+18*MIN),null);
assert.equal(light.analyse(sample,pts,now+15*MIN).count,1);
assert.equal(get({generated_at:iso(-1)}),null);
assert.equal(get({source:'NOAA-AWC'}),null);
assert.equal(light.analyse(sample,[{lat:40,lon:25}],now),null);
assert.match(light.describe(null,now),/sem dados/);
assert.match(light.describe(get({flashes:[]}),now),/não exclui/i);
const trip={dep:now,arr:now+2*3600000,k:1,first:1};
assert.equal(light.corridor(trip,{dur:7200},now).length,59);
assert.deepEqual(light.corridor({...trip,dep:now+31*MIN},{dur:7200},now),[]);
S.liveDistance=400;
const gpsLight=new Function('$','MIN','S','hav','pointAt','pointAtDist','Traf',read('lightning')+';return Lightning;')(
  ()=>null,MIN,S,hav,(r,t)=>({dist:t*10}),(r,d)=>({dist:d}),{tAtDist:(r,d)=>d/10});
const ahead=gpsLight.corridor(trip,{dur:7200},now);
assert.equal(ahead[0].dist,400);
assert.equal(ahead.at(-1).dist,18400);
assert(ahead.every(p=>p.dist>=400));
const requests=[];
const Snap=new Function('MIN','HOUR','fetch','Date', read('snapshots')+';return Snapshots;')(
  MIN,MIN*60,async (url,opts)=>{requests.push([url,opts]);return Response.json(sample);},{now:()=>now,parse:Date.parse});
(async()=>{
  assert.equal((await Snap.get('lightning')).flashes.length,3);
  await assert.rejects(Snap.get('visibility'));
  await assert.rejects(Snap.get('../other'));
  assert.equal(requests.length,2);
  for(const [url,opts] of requests){
    assert.deepEqual([...new URL(url).searchParams.keys()],['t']);
    assert.equal(opts.credentials,'omit');assert.equal(opts.referrerPolicy,'no-referrer');
    assert.equal(opts.cache,'no-store');
  }
  console.log('OK · GLM, janela, posição, incerteza e privacidade.');
})().catch(e=>{console.error(e);process.exitCode=1;});
