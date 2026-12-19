/* O antigo ajuste automático por imagens não distingue chuva ausente de dado
   ausente. A pesquisa e os candidatos a calibração ficam no laboratório. */
const Calib = Object.freeze({
  active: () => null, current: () => null, touch(){}, needsLags: () => false,
  thr: () => WET, prob: features => features[0], isOff: () => true
});

/* Diário local facultativo. Não guarda Google Maps, vinculação ao GPS, nomes de
   lugares ou dados WeatherNext. Não envia registros para o laboratório. */
const Conf = (() => {
  const KEY = 'tnc-conf-v2', OLD = 'tnc-conf-v1', PREF = 'tnc-diary';
  const valid = p => Number.isFinite(p) && p >= 0 && p <= 1;
  const load = () => {
    try{ const s = JSON.parse(localStorage.getItem(KEY)); if(Array.isArray(s?.recs)) return s; }catch(_){}
    return {recs: []};
  };
  const enabled = () => { try{ return localStorage.getItem(PREF) === '1'; }catch(_){ return false; } };
  const save = st => { try{ localStorage.setItem(KEY, JSON.stringify(st)); return true; }catch(_){ return false; } };
  function migrate(){
    try{
      localStorage.removeItem('tnc-ajuste-v1');
      const raw = localStorage.getItem(OLD);
      if(!raw) return;
      const old = JSON.parse(raw), st = load();
      for(const rec of (Array.isArray(old?.recs) ? old.recs : []).slice(-40)){
        if(!Array.isArray(rec?.rows) || st.recs.some(r => r.id === rec.id)) continue;
        const rows = [], legacy = [];
        rec.rows.forEach((r,k) => {
          if(!Array.isArray(r) || !r.slice(0,3).every(Number.isFinite)) return;
          // Na 4.7 a coluna 3 podia vir do Google. A coluna 9 era exclusiva do conjunto aberto.
          const p = r.length > 9 ? r[9] : r.length > 8 ? null : r[3];
          if(!valid(p)) return;
          rows.push([r[0],r[1],r[2],p,...[4,5,6].map(i => valid(r[i]) ? r[i] : null)]);
          const v = rec.v?.[k];
          legacy.push(v === 0 || v === 1 ? v : null);
        });
        // Preserva os valores legados separados. A transparência do PNG não comprova tempo seco.
        if(rows.length) st.recs.push({id:rec.id, made:rec.made, rows, legacy});
      }
      save({recs:st.recs.slice(-40)});
    }catch(_){ /* registro ilegível */ }
    finally{ try{ localStorage.removeItem(OLD); }catch(_){} }
  }
  migrate();
  const end = r => (Math.floor(r[2] / 60) + 1) * HOUR;
  function record(trip){
    if(!enabled() || S.demo || !trip || S.gOnly || S.route?.google || S.wx?.cached || S.liveFrom) return;
    const rows = [], step = Math.max(1, Math.ceil(trip.pts.length / 12)), now = Date.now();
    for(let i = 0; i < trip.pts.length; i += step){
      const p = trip.pts[i], s = S.samples[i];
      if(p.src !== 'app' || !valid(p.popApp) || p.t < now) continue;
      rows.push([+s.lat.toFixed(3), +s.lon.toFixed(3), Math.floor(p.t / MIN), p.popApp,
        p.ens?.popSim ?? null, p.n ? p.wetN / p.n : null, p.ens?.popRaw ?? null]);
    }
    if(!rows.length) return;
    const id = [Math.floor(trip.dep / MIN), ...rows.map(r => r.slice(0,2).join(','))].join(':');
    const st = load();
    if(st.recs.some(r => r.id === id)) return;
    st.recs.push({id, made: Math.floor(now / MIN), rows});
    save({recs: st.recs.slice(-40)});
  }
  function stats(st = load()){
    const bins = [[0,0,0],[0,0,0],[0,0,0]];
    let n = 0, wet = 0, score = 0, nS = 0, sim = 0, both = 0, trips = 0, pending = 0;
    for(const r of st.recs){
      let counted = false, todo = false;
      r.rows.forEach((row,k) => {
        const o = r.v?.[k], p = row[3];
        if(!valid(p)) return;
        if(o !== 1 && o !== 0){ todo = true; return; }
        counted = true; n++; wet += o; score += (p - o) ** 2;
        if(valid(row[4])){ nS++; sim += (row[4] - o) ** 2; both += (p - o) ** 2; }
        const b = bins[p < 0.3 ? 0 : p < 0.6 ? 1 : 2]; b[0]++; b[1] += p; b[2] += o;
      });
      if(counted) trips++;
      if(todo) pending++;
    }
    return {trips, pending, n, bins, base:n ? wet/n : null, bsNew:n ? score/n : null,
      sim:nS ? {n:nS, bs:sim/nS, bsNew:both/nS} : null};
  }
  function report(s = stats()){
    const lines = ['Diário local · ' + s.n + ' trechos informados em ' + s.trips + ' viagens.'];
    if(s.n){
      lines.push('Chuva observada em ' + pct(s.base) + '. Brier do conjunto aberto em todos os trechos informados · ' + nf(s.bsNew,3) + ' (quanto menor, melhor).');
      if(s.sim) lines.push('Nos ' + s.sim.n + ' trechos comparáveis · conjunto ' + nf(s.sim.bsNew,3) + ' · simulações ' + nf(s.sim.bs,3) + '.');
      s.bins.forEach(([n,p,w]) => { if(n) lines.push(n + ' trechos com previsão média de ' + pct(p/n) + ' · chuva relatada em ' + pct(w/n) + '.'); });
    }
    return lines.join('\n');
  }
  function showRows(){
    const st = load(), list = $('#conf-rows');
    list.replaceChildren();
    for(const r of st.recs.slice().reverse()){
      const group = document.createElement('details'), header = document.createElement('summary');
      header.textContent = new Date(r.rows[0][2] * MIN).toLocaleString('pt-BR') + ' · ' + r.rows.length + ' pontos' + (r.legacy ? ' · histórico antigo' : '');
      group.append(header);
      r.rows.forEach((row,k) => {
        const label = document.createElement('label'), sel = document.createElement('select');
        label.className = 'pref';
        label.textContent = row[0] + ', ' + row[1] + ' · ' + hhmm(end(row)-HOUR) + '–' + hhmm(end(row));
        sel.add(new Option('Sem observação','')); sel.add(new Option('Choveu','1')); sel.add(new Option('Seco','0'));
        sel.value = String(r.v?.[k] ?? ''); sel.disabled = Date.now() < end(row);
        sel.onchange = () => {
          const data = load(), rec = data.recs.find(q => q.id === r.id);
          if(!rec || Date.now() < end(row)) return;
          if(!rec.v) rec.v = [];
          rec.v[k] = sel.value === '' ? null : Number(sel.value);
          $('#conf-status').textContent = save(data) ? 'Diário atualizado neste aparelho.' : 'Sem espaço para gravar.';
          render();
        };
        label.append(sel); group.append(label);
      });
      list.append(group);
    }
    $('#conf-status').textContent = st.recs.length ? 'Informe o que observou só depois da hora indicada. Em caso de dúvida, deixe sem observação.' : 'Sem viagens abertas guardadas neste aparelho.';
  }
  function render(){
    const s = stats();
    $('#conf').hidden = !S.trip;
    $('#conf-opt').checked = enabled();
    $('#conf-out').textContent = report(s);
    $('#conf-copy').hidden = !s.n;
    $('#gsrc').hidden = false; $('#prefs').hidden = false;
    window.dispatchEvent(new Event('tnc-goog'));
  }
  function opt(value){
    try{ localStorage.setItem(PREF, value ? '1':'0'); }catch(_){}
    if(value) record(S.trip);
    render();
  }
  function clear(){
    try{ localStorage.removeItem(KEY); }catch(_){}
    $('#conf-report').value = ''; $('#conf-report').hidden = true;
    render(); showRows();
  }
  return {record, stats, render, report, opt, clear, migrate, showRows};
})();
