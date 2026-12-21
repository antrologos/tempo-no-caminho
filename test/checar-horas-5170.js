// Diagnóstico isolado, sem gravar respostas ou chaves. Um ponto público do painel.
'use strict';
const fs = require('node:fs'), vm = require('node:vm');
const read = name => fs.readFileSync('src/' + name + '.js', 'utf8');
const secret = process.env.LAB_GOOGLE_WEATHER_KEY?.trim();
delete process.env.LAB_GOOGLE_WEATHER_KEY;
const offline = process.argv[2] === '--offline';
const at = Date.now(), hour = 3600000, start = Math.floor(at/hour)*hour;
const lat = -19.866, lon = -43.956;
const received = [], statuses = [];
const storage = new Map([['tnc-gkey','local']]);
const endpoint = 'https://weather.googleapis.com/v1/forecast/hours:lookup';
let calls = 0;
async function request(input, options) {
  const u = new URL(input), q = u.searchParams;
  if (u.origin + u.pathname !== endpoint || q.get('key') !== 'local' ||
      q.get('hours') !== '168' || q.get('pageSize') !== '24' ||
      Number(q.get('location.latitude')) !== lat || Number(q.get('location.longitude')) !== lon ||
      calls >= 7) throw new Error('Limite');
  calls++;
  if (offline) {
    const base = (calls-1)*24;
    const data = Array.from({length:24}, (_,i) => ({
      interval:{startTime:new Date(start+(base+i)*hour).toISOString(),endTime:new Date(start+(base+i+1)*hour).toISOString()},
      temperature:{degrees:24}, precipitation:{qpf:{quantity:0.5,unit:'MILLIMETERS'},probability:{percent:10}}
    }));
    received.push(...data);
    return {ok:true,json:async()=>({forecastHours:data,nextPageToken:calls<7 ? String(calls) : ''})};
  }
  if (!secret) throw new Error('Configuração');
  q.delete('key');
  const response = await fetch(endpoint + '?' + q.toString(), {
    headers:{'X-Goog-Api-Key':secret}, signal:options.signal, redirect:'error',cache:'no-store'
  });
  statuses.push(response.status);
  if (!response.ok) return {ok:false,status:response.status};
  const data = await response.json();
  if (Array.isArray(data.forecastHours)) received.push(...data.forecastHours);
  return {ok:true,json:async()=>data};
}
async function verify() {
  const parent = {};
  const ctx = vm.createContext({
    API:{}, window:{parent,addEventListener(){}},document:{addEventListener(){}},
    Prefs:{get:()=>({})}, AbortController, setTimeout,clearTimeout,fetch:request,
    localStorage:{getItem:k=>storage.get(k)??null, setItem:(k,v)=>storage.set(k,v)}
  });
  // Carregador e conversor da versão efetivamente publicada. O ambiente do app
  // recebe um identificador fictício. O transporte só aceita o destino fixo.
  const app = read('app.1e').split('/* Limitar também a espera do corpo')[0];
  const modules = [app,...['time','weather','google','week'].map(n=>read('ponto/'+n))];
  const {Goog,PointGoogle,PointWeek,PointTime} = vm.runInContext(modules.join('\n')+
    '\n;({Goog,PointGoogle,PointWeek,PointTime})',ctx);
  parent.PontoHost = {hours:(a,b,h,s)=>Goog.fetchPoint(a,b,h,'local',()=>true,s)};
  const params = {lat,lon,start,end:start+168*hour};
  const rows = await PointGoogle.load(params);
  await PointGoogle.load(params);
  PointGoogle.clear();
  const valid = rows.filter(r=>r.origin==='Google' && r.googleFrom===r.t && r.googleTo===r.t+hour);
  console.log('Horas recebidas',received.length,'de 168. Intervalos corretos',valid.length);
  console.log('Por bloco de 24h',Array.from({length:7},(_,i)=>valid.filter(r=>Math.floor((r.t-start)/(24*hour))===i).length).join(', '));
  const counts = {};
  for (const k of ['chance','rain','temp','feel','humid','wind','gust','dir','dew','uv','vis','cloud','pressure','snow','th','code']) {
    counts[k]=valid.filter(r=>Number.isFinite(r[k])).length;
  }
  console.log('Horas com valor interpretado por campo',JSON.stringify(counts));
  const civil = PointTime.at('America/Sao_Paulo'), day = civil.date(start);
  const days = Array.from({length:7},(_,i)=>civil.hours(PointTime.add(day,i)));
  const result = PointWeek.rain(days,new Map(valid.map(r=>[r.t,r])),civil,start,false,start,'chance',true);
  console.log('Dias na tabela de chuva', (result.match(/class="heat rain-day"/g)||[]).length,
    'horas futuras na semana civil', days.flat().filter(t=>t>=start).length);
  console.log('Contador do aplicativo',Goog.usage('hours'));
  if (calls!==7 || valid.length!==168 || counts.chance!==168 || counts.rain!==168 || counts.temp!==168 ||
      Goog.usage('hours')!==7 || (result.match(/class="heat rain-day"/g)||[]).length!==7) process.exitCode=1;
}
verify().catch(()=>{console.log('Não foi possível verificar todas as horas.');process.exitCode=1;})
.finally(()=>console.log('Total de consultas',calls,'HTTP',statuses.join(',')));
