/* Sugestões no aparelho. O histórico não alimenta a consulta ao Photon.
   Só aprendemos após a confirmação bem-sucedida do caminho. */
const Places = (() => {
  let pending=new WeakSet();
  const KEY='tnc-lugares-v1', OFF='tnc-lugares-desativado', LIMIT=40;
  const roles=['from','to','via'], WEEK=7*24, SAMPLES=16;
  function expiresAt(at){
    const date=new Date(at);
    // Dois anos de calendário. Em ano comum o aniversário de 29/2 é 28/2.
    if(date.getUTCMonth()===1 && date.getUTCDate()===29) date.setUTCDate(28);
    return date.setUTCFullYear(date.getUTCFullYear()+2);
  }
  // O formulário usa o fuso do aparelho. Guardar só a hora na semana
  // e o tipo do campo, sem guardar datas de viagem nem trajetos.
  function slot(role){
    const now=S.pendingWhen?.now ?? S.nowMode;
    const at=S.pendingWhen?.when?.ms ?? S.when?.ms;
    const d=new Date(!now && Number.isFinite(at) ? at : Date.now());
    return roles.indexOf(role)*WEEK + d.getDay()*24 + d.getHours();
  }
  function routine(samples, current){
    if(!samples || samples.length<2) return 0;
    const day=hour=>Math.floor((hour%WEEK)/24);
    const weekend=hour=>day(hour)===0 || day(hour)===6;
    let count=0, matches=0, weight=0;
    for(const hour of samples){
      if(Math.floor(hour/WEEK)!==Math.floor(current/WEEK)) continue;
      count++;
      const diff=Math.abs(hour-current);
      const gap=Math.min(diff,WEEK-diff); // inclui a virada de sábado para domingo
      const clock=Math.min(diff%24,24-diff%24);
      if(gap<=1){matches++;weight+=gap===0 ? 1 : .85;}
      else if(weekend(hour)===weekend(current) && clock<=1){matches++;weight+=.45;}
      else if(day(hour)===day(current)) weight+=.15;
    }
    // É um desempate gradual. Uma única escolha não estabelece rotina.
    return matches>=2 ? 14*weight/Math.max(3,count) : 0;
  }
  const within=p=>p && Number.isFinite(p.lat) && Number.isFinite(p.lon) &&
    Math.abs(p.lat)<=90 && Math.abs(p.lon)<=180;
  const distance=(a,b)=>hav([a.lon,a.lat],[b.lon,b.lat]);
  const str=x=>typeof x==='string' || Number.isFinite(x) ? String(x).trim().slice(0,240) : '';
  const fold=x=>str(x).normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()
    .replace(/\b(\d{5})[- ](\d{3})\b/g,'$1$2').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const abbr={r:'rua',av:'avenida',avda:'avenida',rod:'rodovia',estr:'estrada',pca:'praca',
    tv:'travessa',trav:'travessa',dr:'doutor',dra:'doutora',prof:'professor',sta:'santa',sto:'santo'};
  const codes=new Set(Object.values(UF).map(s=>s.toLowerCase()));
  const stateNames=new Map(Object.entries(UF).map(([name,uf])=>[fold(name),uf]));
  function qualify(q){
    // São Paulo e Rio de Janeiro também são cidades. Não ampliar a busca para todo o estado.
    return q.replace(/([,/])([^,/]+)$/, (part,sep,suffix)=>{
      const uf=stateNames.get(fold(suffix));
      return uf && uf!=='SP' && uf!=='RJ' ? sep+' '+uf : part;
    });
  }
  function hasUF(q){
    // Uma sigla é diferente de uma sílaba acentuada como em "Praça da Sé".
    const last=q.trim().match(/[\s,/-]([a-z]{2})$/i)?.[1];
    return !!last && codes.has(last.toLowerCase()) && !/\bda\s+se$/i.test(q.trim());
  }
  const brIndex=brazilPlaces(fold,distance);
  const words=s=>fold(s).replace(/\b(?:numero|n|nº) (?=\d)/g,'').split(' ').filter(t=>t && !/^(da|das|de|do|dos|e|cep)$/.test(t))
    .map(t=>Object.hasOwn(abbr,t) ? abbr[t] : t);
  const roadTypes=new Set(['rua','avenida','rodovia','estrada','praca','travessa','alameda','largo']);
  const digits=t=>/^\d+$/.test(t);
  const usable=p=>within(p) && !p.here && !p.pass && str(p.label) &&
    !/^(minha localização|ponto (?:no mapa|de partida|de chegada|de parada|de passagem))$/i.test(p.label);
  function clean(p){
    if(!usable(p)) return null;
    return {label:str(p.label),detail:str(p.detail),kind:str(p.kind),street:str(p.street),
      number:str(p.number),postcode:str(p.postcode),uf:str(p.uf),city:str(p.city),
      lat:p.lat,lon:p.lon};
  }
  function fromPhoton(f){
    const p=f?.properties, c=f?.geometry?.coordinates;
    if(!p || !Array.isArray(c) || !within({lon:c[0],lat:c[1]})) return null;
    const type=p.type || '';
    if(['state','country','county'].includes(type) ||
      (p.osm_key==='boundary' && !p.city && !p.state && !type)) return null;
    const isCity=type==='city' || (p.osm_key==='place' && /^(city|town|municipality)$/.test(p.osm_value));
    const street=str(p.street), number=str(p.housenumber);
    const address=[street,number].filter(Boolean).join(', ');
    const br=str(p.countrycode).toUpperCase()==='BR', state=str(p.state);
    const uf=br ? stateNames.get(fold(state)) || state : state;
    const town=str(p.city || p.town || p.village);
    const city=br ? brIndex.localName(town,uf) : town;
    const postcode=str(p.postcode);
    let label=str(p.name) || address || city;
    if(isCity && br) label=brIndex.localName(label,uf);
    // Um nome de edifício pode repetir a rua com outro número. O endereço
    // estruturado prevalece, inclusive depois de salvo e reaberto.
    if(street && number && words(label).join(' ').startsWith(words(street).join(' ')+' ') &&
      /\d/.test(label)) label=address;
    const parts=[address, !isCity && str(p.district || p.locality),city,uf,
      !isCity && postcode,!br && p.countrycode && str(p.country)];
    const detail=[...new Set(parts.filter(x=>x && fold(x)!==fold(label)))].join(', ');
    const kind=isCity ? 'cidade' : type==='district' ? 'bairro' :
      type==='street' ? 'via' : type==='locality' ? 'localidade' : '';
    return clean({label,detail,kind,
      street,number,postcode,city:city || (isCity ? label : ''),uf:br ? uf : '',lat:c[1],lon:c[0]});
  }

  function enabled(){
    try{ return !!Store && Store.getItem(OFF)!=='1'; }catch(_){return false;}
  }
  const numberOf=p=>fold(p.number) || fold(p.label.match(/,\s*(\d+[a-z]?)$/i)?.[1] ||
    p.detail?.match(/^[^,]+,\s*(\d{1,7}[a-z]?)(?=\s*[,·]|$)/i)?.[1]);
  function same(a,b){
    if(fold(a.label)!==fold(b.label) || numberOf(a)!==numberOf(b)) return false;
    const metres=distance(a,b);
    return metres<3 || (metres<35 && fold(a.detail)===fold(b.detail));
  }
  function history(){
    if(!enabled()) return [];
    try{
      const raw=JSON.parse(Store.getItem(KEY)||'[]'), now=Date.now();
      if(!Array.isArray(raw)) return [];
      const list=[];
      for(const r of raw.slice(0,LIMIT)){
        const p=clean(r?.p);
        if(!p || !Number.isFinite(r.at) || r.at>now || !(expiresAt(r.at)>now)) continue;
        const samples=Array.isArray(r.samples) ? r.samples.slice(0,SAMPLES)
          .filter(t=>Number.isInteger(t) && t>=0 && t<roles.length*WEEK) : [];
        list.push({p,confirmed:r.confirmed===true,at:r.at,uses:Number.isSafeInteger(r.uses) ? clamp(r.uses,1,100) : 1,
          role:roles.includes(r.role) ? r.role : '',samples});
      }
      if(list.length!==raw.length) Store.setItem(KEY,JSON.stringify(list));
      return list;
    }catch(_){ return []; }
  }
  function stage(place){
    if(usable(place) && enabled()) pending.add(place);
  }
  function remember(place,role){
    const p=clean(place);
    if(!p || !enabled()) return;
    const list=history(), index=list.findIndex(r=>same(r.p,p));
    const prior=index<0 ? null : list.splice(index,1)[0];
    const previous=prior?.confirmed ? prior : null;
    const uses=Math.min(100,(previous?.uses||0)+1), at=Date.now();
    const samples=[slot(role),...(previous?.samples||[])].slice(0,SAMPLES);
    list.unshift({p,at,uses,role,samples,confirmed:true});
    try{
      Store.setItem(KEY,JSON.stringify(list.slice(0,LIMIT)));
    }catch(_){ /* segue sem gravar */ }
  }
  function init(){
    const toggle=$('#places-remember'), clear=$('#places-clear'), status=$('#places-status');
    const refresh=()=>{
      toggle.checked=enabled();
      toggle.disabled=!Store;
      clear.disabled=!history().length;
      status.textContent=!Store ? 'O navegador não permite guardar lugares.' : '';
    };
    const erase=()=>{
      pending=new WeakSet();
      Store.removeItem(KEY);
      refresh();
      status.textContent='Histórico de lugares apagado. As viagens salvas foram mantidas.';
    };
    clear.addEventListener('click',()=>{
      try{ erase(); }catch(_){ status.textContent='Não foi possível apagar o histórico neste navegador.'; }
    });
    toggle.addEventListener('change',()=>{
      try{
        if(toggle.checked){Store.removeItem(OFF);refresh();}
        else{Store.setItem(OFF,'1');erase();}
      }catch(_){ refresh();status.textContent='Não foi possível alterar esta preferência.'; }
    });
    $$('[data-menu]').forEach(b=>b.addEventListener('click',refresh));
    window.addEventListener('storage',e=>{ if(e.key===KEY || e.key===OFF || !e.key) refresh(); });
    refresh();
  }

  function anchor(role){
    const gps=typeof lastFix!=='undefined' && lastFix;
    const recent=within(gps) && gps.acc>=0 && gps.acc<=100 && Date.now()>=gps.at && Date.now()-gps.at<MIN ? gps : null;
    const other=role==='from' ? S.pick.to : S.pick.from;
    const point=p=>within(p) && !p.here ? p : null;
    if(role==='from') return recent || point(other);
    return point(other) || recent || (role==='via' ? point(S.pick.to) : null);
  }
  function candidates(role,remote,local){
    // Até 5.10 não há como distinguir um toque acidental de uma consulta
    // executada. Manter o prazo e a opção de limpar, sem usar esses registros.
    const all=history().filter(r=>r.confirmed).map(r=>({...r,preferred:r.role===role}));
    function add(place,source,preferred,meta){
      const p=clean(place);
      if(!p) return;
      let entry=all.find(r=>same(p,r.p) || (p.kind==='cidade' && r.p.kind==='cidade' &&
        p.uf && p.uf===r.p.uf && fold(p.label)===fold(r.p.label) && distance(p,r.p)<15000));
      if(!entry){ entry={p}; all.push(entry); }
      if(source==='saved'){entry.saved=true;if(preferred) entry.preferred=true;}
      else if(source==='catalogue'){
        entry.local=meta;
        if(entry.index==null) entry.p=p;
      }else if(entry.index==null){entry.index=meta;entry.p=p;}
    }
    for(const trip of savedTrips()){
      add(trip.from,'saved',role==='from');
      add(trip.to,'saved',role==='to');
      if(Array.isArray(trip.via)) trip.via.forEach(p=>add(p,'saved',role==='via'));
    }
    remote.forEach((p,i)=>add(p,'remote',false,i));
    for(const item of local) add(item.place,'catalogue',false,item);
    return all;
  }

  // Antes de contar hábitos, exigir compatibilidade com o texto digitado.
  // Os pesos são heurísticos. Só a ordem das sugestões é afetada.
  function match(p,q,terms,remote,known){
    const name=words(p.label), first=words(p.detail.split(',')[0]);
    const street=p.street ? words(p.street) : roadTypes.has(first[0]) || !roadTypes.has(name[0]) ? first : name;
    const display=[...name,...words(p.detail)];
    // Favoritos antigos têm só o texto do endereço. A UF fica no fim, antes do CEP.
    const state=fold(p.uf || p.detail.match(/(?:^|,\s*)([A-Z]{2})(?:,\s*\d{5}[- ]?\d{3})?$/i)?.[1]);
    const cep=fold(p.postcode) || words(p.detail).find(t=>/^\d{8}$/.test(t));
    const number=numberOf(p);
    const hay=display.concat(street,words(p.city),words(p.postcode),number,state);
    const last=terms.at(-1);
    const explicitUF=terms.length>1 && hasUF(q);
    if(explicitUF && state && last!==state) return null;
    const nums=terms.filter(digits);
    let completion=false;
    for(const n of nums){
      if(n.length===8){
        if(n!==cep) return null;
      }else if(!hay.includes(n) || (number && n!==number && !street.includes(n))){
        // Permitir tocar em 321 ao digitar 32, sem jamais assumir que o
        // número está incompleto durante a resolução automática da rota.
        if(n!==last || !(number.startsWith(n) || (n.length>=4 && cep?.startsWith(n)))) return null;
        completion=true;
      }
    }
    const fits=t=>digits(t) || hay.some(v=>(explicitUF && t===last) ? v===t : v.startsWith(t));
    // "Avenida Paulista" deve constar na rua. Um edifício em outra
    // avenida do bairro Planalto Paulista não atende à consulta.
    const roadQuery=roadTypes.has(terms[0]) && terms.length>1;
    const wrongRoad=roadQuery && (street[0]!==terms[0] ||
      !street.slice(1).some(t=>t.startsWith(terms[1])));
    if(!terms.length || wrongRoad || !terms.every(fits)){
      // Uma sigla também pode ser estrangeira, como em Boston, MA.
      if(remote && explicitUF && !state && !wrongRoad && !nums.length && terms.slice(0,-1).every(fits))
        return {score:-40,approx:true};
      // O provedor também entende grafias alternativas. Não oferecer uma
      // sugestão imprecisa do histórico ou usá-la ao traçar sem escolher.
      if(!remote || nums.length || explicitUF || q.includes(',')) return null;
      if(wrongRoad && (street[0]!==terms[0] || terms[1].length<3 ||
        !street.slice(1).some(t=>t.startsWith(terms[1].slice(0,3))))) return null;
      return {score:-40,approx:true};
    }
    if(completion) return {score:-15,approx:true,completion:true};
    // Um estabelecimento na avenida é uma opção para tocar, mas não
    // representa uma avenida inteira, especialmente se ela for extensa.
    if(remote && !known && roadQuery && !nums.length && p.street && !roadTypes.has(name[0]))
      return {score:-10,approx:true,onRoad:true};
    const target=terms.join(' '), main=name.join(' '), road=street.join(' ');
    const exact=main===target;
    // Uma cidade digitada sozinha não deve virar uma rua do histórico
    // só porque a cidade aparece no subtítulo desse endereço.
    const cityOnly=p.city ? fold(p.city)===fold(q) :
      p.detail.split(',').some(part=>fold(part)===fold(q));
    if(cityOnly && p.kind!=='cidade' && !exact && !roadQuery && !nums.length){
      return remote ? {score:-20,approx:true} : null;
    }
    const address=number && (road===target || main===target+' '+number);
    let score=exact ? 85 : address ? 80 : main.startsWith(target) || road.startsWith(target) ? 60 :
      name.some(t=>t.startsWith(terms[0])) || street.some(t=>t.startsWith(terms[0])) ? 48 : 12;
    if(p.kind==='cidade' && (exact || main.startsWith(target))) score+=12;
    if(nums.length) score+=20;
    return {score,approx:false};
  }
  function rank(q,role,remote=[]){
    q=qualify(q);
    const centre=anchor(role), terms=words(q), out=[], current=slot(role);
    const school=q && brIndex.university(q);
    const other=role==='from' ? S.pick.to : S.pick.from;
    const list=candidates(role,remote,q ? brIndex.local(q,centre) : []), cities=new Map();
    const brasil=centre?.uf ? codes.has(fold(centre.uf)) :
      centre ? centre.lat>=-34 && centre.lat<=6 && centre.lon>=-74 && centre.lon<=-32 :
      /^pt-BR$/i.test(navigator.language || '');
    const town=p=>p.city && p.uf ? fold(p.city)+' '+fold(p.uf) : '';
    if(!centre) for(const r of list){
      const key=town(r.p);
      if(key && r.uses) cities.set(key,(cities.get(key)||0)+r.uses);
    }
    for(const r of list){
      const p=r.p;
      if(!q && other && within(other) && !other.here && same(other,p)) continue;
      const result=r.local || (q ? match(p,q,terms,r.index!=null,r.saved || r.uses) : {score:0});
      if(!result) continue;
      let {score,approx}=result;
      if(result.completion) approx=true;
      // Reter outros campi para escolha manual. Uma falha ao localizar a
      // instituição nunca deve traçar a rota para um homônimo da sigla.
      if(school && !r.local && !r.saved && !r.uses && p.kind!=='universidade') approx=true;
      // Aproximar desempata homônimos sem impor fronteiras à busca.
      if(!approx){
        const age=r.at!=null ? Math.max(0,Date.now()-r.at)/DAY : null;
        if(r.saved) score+=27;
        if(age!=null) score+=12+14/(1+age/7)+6*Math.log2(Math.min(8,r.uses));
        if(r.preferred) score+=5;
        score+=routine(r.samples,current);
        if(q && brasil && p.uf) score+=9;
        if(q && p.kind==='bairro' && fold(p.label)===fold(q) && fold(p.city)!==fold(q))
          score+=brIndex.inLargeCity(p) ? 21 : 13;
        if(q && p.kind==='universidade' && fold(p.label).startsWith(fold(q)+' ')) score+=43;
        if(centre) score+=16/(1+distance(centre,p)/25000);
        else if((cities.get(town(p))||0)>=2) score+=6;
      }
      if(r.index!=null) score+=6/(1+r.index/3);
      const badge=result.completion ? 'Completar' : result.onRoad ? 'Na via' : approx ? 'Aproximado' : r.saved ? 'Salvo' : r.uses>=3 ? 'Frequente' : r.uses ? 'Recente' : '';
      out.push({place:p,score,badge,approx});
    }
    const confident=out.some(r=>!r.approx && r.score>=90);
    return out.filter(r=>!confident || r.score>=0 || r.badge!=='Aproximado')
      .sort((a,b)=>b.score-a.score).slice(0,q ? 12 : 5);
  }
  // Uma consulta estruturada adicional só para uma rua e cidade indicadas
  // separadamente, se a busca comum não encontrou o endereço no Brasil.
  function structured(q){
    const parts=q.split(',').map(t=>t.trim());
    const uf=fold(parts.pop());
    if(!codes.has(uf) || parts.length<2 || parts.length>3) return null;
    const [street]=parts, city=parts.at(-1), number=parts.length===3 ? parts[1] : '';
    if(!roadTypes.has(words(street)[0]) || words(street).length<2 || city.length<3 ||
       (number && !/^\d+[a-z]?$/i.test(number))) return null;
    const u=new URL(API.photon+'/structured');
    u.search=new URLSearchParams({street,city,countrycode:'BR',limit:'12',lang:'default'});
    if(number) u.searchParams.set('housenumber',number);
    return u;
  }
  async function search(q,role,signal){
    const u=new URL(API.photon+'/api/');
    u.searchParams.set('q',q);
    u.searchParams.set('lang','default');
    u.searchParams.set('limit','12');
    const ref=anchor(role);
    // Respeitar consultas qualificadas. Um viés forte em outra cidade
    // pode remover todos os candidatos antes de recebermos a resposta.
    const qualified=/[,/]\s*\p{L}/u.test(q) || words(q).length>=4 ||
      /\b\d{5}[- ]?\d{3}\b/.test(q) || hasUF(q);
    const b=qualified ? null : ref || (/^pt-BR$/i.test(navigator.language || '') ? {lat:-15.8,lon:-47.9} : null);
    if(b){
      u.searchParams.set('lat',b.lat.toFixed(2));u.searchParams.set('lon',b.lon.toFixed(2));
      u.searchParams.set('zoom',ref ? '7' : '4');u.searchParams.set('location_bias_scale','0.5');
    }
    const fetchPlaces=()=>getJSON(u,{timeout:9000,signal,cache:'no-store'});
    let j;
    try{ j=await fetchPlaces(); }
    catch(e){
      if(e.status!==400 || !b || signal?.aborted) throw e;
      for(const k of ['lat','lon','zoom','location_bias_scale']) u.searchParams.delete(k);
      j=await fetchPlaces();
    }
    if(!Array.isArray(j?.features)) throw new Error('Resposta de lugares inválida');
    const items=j.features.map(fromPhoton).filter(Boolean);
    // Certos limites administrativos vêm duplicados como cidade e bairro.
    const remote=items.filter(p=>p.kind!=='bairro' || !items.some(city=>
      city.kind==='cidade' && p.label===city.label && p.detail===city.detail && distance(p,city)<15000));
    // Para siglas a lista genérica pode conter só anexos, clínicas ou
    // homônimos. Complementar com o nome oficial sem perder as outras unidades.
    const school=brIndex.university(q);
    if(school && !signal?.aborted){
      const url=new URL(API.photon+'/api/');
      url.search=new URLSearchParams({q:school.name,lang:'default',countrycode:'BR',limit:'12',
        lat:school.lat.toFixed(2),lon:school.lon.toFixed(2),zoom:'7',location_bias_scale:'0.5'});
      try{
        const other=await getJSON(url,{signal,timeout:4500,cache:'no-store'});
        for(const f of other?.features || []){
          const p=fromPhoton(f);
          if(!p || p.uf!==school.uf || fold(p.city)!==fold(school.city) ||
            !/^(university|college|research_institute)$/.test(f.properties.osm_value)) continue;
          if(![school.name,school.abbr].some(n=>(' '+fold(p.label)+' ').startsWith(' '+fold(n)+' '))) continue;
          if(!fold(p.label).startsWith(fold(school.abbr))) p.label=school.abbr+' — '+p.label;
          p.kind='universidade';
          remote.unshift(p);
        }
      }catch(e){ if(signal?.aborted) throw e; }
    }
    const list=rank(q,role,remote);
    const retry=!signal?.aborted && !list.some(x=>!x.approx) && structured(q);
    if(retry){
      try{
        const second=await getJSON(retry,{signal,timeout:5000,cache:'no-store'});
        if(Array.isArray(second?.features)) return rank(q,role,second.features.map(fromPhoton).filter(Boolean).concat(remote));
      }catch(e){ if(signal?.aborted) throw e; }
    }
    return list;
  }
  async function resolve(q,role){
    let options;
    try{ options=await search(q,role); }
    catch(_){
      options=rank(q,role);
      if(!options.length) throw new AppError('A busca de lugares não respondeu. Tente de novo em instantes.');
    }
    const p=options.find(x=>!x.approx)?.place;
    stage(p);
    return p;
  }
  // Nem a escolha na lista nem o rascunho autorizam a gravação. Consumir
  // só os pontos ainda presentes ao confirmar, na ordem e no horário finais.
  function confirm({from,to,vias}){
    const commit=(p,role)=>{if(pending.delete(p)) remember(p,role);};
    commit(from,'from');commit(to,'to');
    for(const p of vias||[]) commit(p,'via');
  }
  return {init,stage,rank,search,resolve,confirm};
})();
