
/* ================= estatísticas de uso =================
   Contagens anônimas no GoatCounter (serviço de código aberto, operado na Irlanda), para saber quantas pessoas usam o
   app, de que jeito e onde ele falha. O que sai daqui:
   - a abertura do app (no navegador ou instalado), com o domínio do site que mandou para cá e o tamanho da tela;
   - eventos com nomes fixos, montados aqui mesmo: "busca: carro, 150 a 400 km, para amanhã, ...", "falha: ...";
   - a cidade de origem, a de destino e as estradas principais do caminho, se a pessoa não desligar essa parte. A cidade
     sai de uma consulta ao serviço de lugares com o ponto arredondado para uns 1 km; o ponto exato nunca sai.
   O painel é o mesmo de outros sites do autor, então tudo daqui leva "tempo-no-caminho" no nome.
   Com o pedido, o GoatCounter recebe o endereço de internet e a identificação do navegador. Deles, tira o navegador, o
   sistema, o país e o estado, e não guarda nem o endereço nem a identificação.
   Nunca sai: endereço, coordenada, ponto exato de partida ou chegada, horário marcado para a viagem, texto digitado, chave
   do Google ou identificador do aparelho. Para contar aparelhos sem identificá-los, o app guarda só neste aparelho a semana e o mês da última contagem.
   Só conta no site publicado. A pessoa desliga no menu; quem pede ao navegador para não ser rastreado já começa desligado.
   O servidor aceita uns 4 envios por segundo de cada pessoa, então os envios saem em fila, um a cada 0,3 s. */
const Stats = (() => {
  const SITE = 'antrologos';                         /* código do painel no GoatCounter; vazio = não envia nada */
  const HOST = 'antrologos.github.io', KEY = 'tnc-stats', GAP = 300, PFX = 'tempo-no-caminho · ', PAGE = '/tempo-no-caminho/';
  const done = new Set(), queue = [];
  let timer = null;
  const test = () => window.TNC_STATS_TEST || null;  /* só a bancada de testes define */
  const site = () => (test() && test().site) || SITE;
  const read = () => { try{ return JSON.parse(localStorage.getItem(KEY)) || {}; }catch(_){ return {}; } };
  const write = o => { try{ localStorage.setItem(KEY, JSON.stringify(Object.assign(read(), o))); }catch(_){ /* sem armazenamento */ } };
  /* "não me rastreie": o sinal novo (Global Privacy Control) e o antigo (Do Not Track) */
  const asked = () => navigator.globalPrivacyControl === true || navigator.doNotTrack === '1' || window.doNotTrack === '1';
  const ready = () => !!site() && (location.hostname === HOST || !!test()) && (!navigator.webdriver || !!test());
  const on = () => { const p = read().on; return p == null ? !asked() : !!p; };
  const places = () => read().places !== false;
  /* o estado, para o menu: 'off-site' (não é o site publicado), 'none' (sem painel), 'asked', 'on', 'counts' (sem as
     cidades) ou 'off' */
  const state = () => !site() ? 'none' : !ready() ? 'off-site' : read().on == null && asked() ? 'asked' : !on() ? 'off' : places() ? 'on' : 'counts';

  function pump(){
    const url = queue.shift();
    if(!url){ timer = null; return; }
    try{ if(!(navigator.sendBeacon && navigator.sendBeacon(url))){ const img = new Image(); img.src = url; } }catch(_){ /* fica sem essa contagem */ }
    timer = setTimeout(pump, GAP);
  }
  /* path: nome da página (começa com "/") ou do evento; each: conta todo envio, e não uma vez por visita de 8 horas */
  function send(path, o = {}){
    if(!ready() || !on() || queue.length > 30) return false;
    const q = {p: path[0] === '/' ? path : PFX + path};
    if(path[0] !== '/') q.e = 'true';
    if(o.each) q.ns = '1';
    if(o.title) q.t = o.title;
    if(o.ref) q.r = o.ref;
    if(o.screen) q.s = [screen.width, screen.height, window.devicePixelRatio || 1].join(',');
    q.rnd = Math.random().toString(36).slice(2, 7);
    queue.push(`https://${site()}.goatcounter.com/count?` + Object.keys(q).map(k => k + '=' + encodeURIComponent(q[k])).join('&'));
    if(!timer) pump();
    return true;
  }
  /* uma vez por abertura do app */
  const once = name => { if(done.has(name)) return; if(send(name, {each: true})) done.add(name); };

  const pad = n => String(n).padStart(2, '0');
  const week = d => {                                 /* semana do ano, como na norma ISO: começa na segunda-feira */
    const t = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate())), day = t.getUTCDay() || 7;
    t.setUTCDate(t.getUTCDate() + 4 - day);
    const y = t.getUTCFullYear(), w = Math.ceil(((t - Date.UTC(y, 0, 1)) / DAY + 1) / 7);
    return y + '-S' + pad(w);
  };

  /* abertura: a página, a versão e, quando é a primeira vez no período, o aparelho */
  function open(){
    if(!ready() || !on()) return;
    const inst = (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true;
    let ref = '';
    try{ const r = document.referrer ? new URL(document.referrer).hostname : ''; if(r && r !== location.hostname) ref = r; }catch(_){ /* sem origem */ }
    send(inst ? PAGE + 'instalado' : PAGE, {title: inst ? 'Tempo no caminho (app instalado)' : 'Tempo no caminho', ref, screen: true});
    if(APP_VERSION) send('versão ' + APP_VERSION);
    const st = read(), now = new Date(), wk = week(now), mo = now.getFullYear() + '-' + pad(now.getMonth() + 1), upd = {};
    if(!st.seen && send('aparelhos: novo', {each: true})) upd.seen = 1;
    if(st.week !== wk && send('aparelhos: ativo na semana', {each: true})) upd.week = wk;
    if(st.month !== mo && send('aparelhos: ativo no mês', {each: true})) upd.month = mo;
    write(upd);
  }

  /* a cidade de um ponto, com o estado (ou o país, fora do Brasil): "Varginha (MG)". O ponto vai arredondado ao
     serviço de lugares (uns 1 km), e só o nome da cidade entra na contagem. */
  async function city(p){
    if(!p || !isFinite(p.lat) || !isFinite(p.lon)) return 'lugar não identificado';
    try{
      const n = await reversePlace(Math.round(p.lat * 100) / 100, Math.round(p.lon * 100) / 100), c = n && (n.city || n.county), w = n && (n.country || n.uf);
      return c ? (w ? `${c} (${w})` : c) : w ? `lugar não identificado (${w})` : 'lugar não identificado';
    }catch(_){ return 'lugar não identificado'; }
  }

  /* uma busca de previsão, descrita por faixas, e (se a pessoa não desligou) as cidades e as estradas principais */
  async function search(i){
    if(!ready() || !on()) return;
    const km = i.dist / 1000, days = Math.round((startOfDay(i.dep) - startOfDay(Date.now())) / DAY);
    const parts = [
      (MODES[i.mode] || MODES.car).label.toLowerCase(),
      km < 50 ? 'até 50 km' : km < 150 ? '50 a 150 km' : km < 400 ? '150 a 400 km' : 'mais de 400 km',
      i.dep - Date.now() < HOUR ? 'para agora' : days <= 0 ? 'para hoje' : days === 1 ? 'para amanhã' : days <= 7 ? 'para 2 a 7 dias' : 'para mais de 7 dias',
      i.gOnly ? 'previsão do Google' : i.gSide ? 'previsão dos modelos, com o Google ao lado' : 'previsão dos modelos',
      i.routeGoogle ? 'rota do Google' : 'rota do OpenStreetMap'
    ];
    if(i.stops) parts.push('com paradas');
    if(i.why) parts.push(i.why);
    send('busca: ' + parts.join(', '), {each: true});
    /* a rota refeita no acompanhamento parte de onde a pessoa está na estrada, e a refeita para outro horário repete a
       mesma viagem: nenhuma das duas manda cidades */
    if(!places() || !i.from || !i.to || /acompanhamento|outro horário/.test(i.why || '')) return;
    const [a, b] = await Promise.all([city(i.from), city(i.to)]);
    if(i.why !== 'rota alternativa'){ send('origem: ' + a, {each: true}); send('destino: ' + b, {each: true}); }
    const via = i.desc ? (/^pela /.test(i.desc) ? i.desc : 'pela ' + i.desc) : '';
    send(`rota: ${a} → ${b}${via ? ', ' + via : ''}${i.stops ? ' (com paradas)' : ''}`, {each: true});
  }

  /* o menu: 'all' (com as cidades), 'counts' (sem as cidades) ou 'off'. Ao ligar, conta a abertura desta vez. */
  const set = v => { const was = on(); write({on: v !== 'off', places: v === 'all'}); if(v !== 'off' && !was) open(); };

  return {open, search, once, each: name => send(name, {each: true}), set, on, state, _week: week, _queue: () => queue.length};
})();
