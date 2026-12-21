
/* O Ponto vive na mesma janela do Caminho. Manter o mapa carregado ao alternar
   preserva a seleção, o zoom e o horário, sem recriar a viagem. */
(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const view = byId('point-view'), shortcut = byId('open-point'), plan = byId('plan');
  const {Goog, editPoint} = window.__tempoNoCaminho;
  const narrow = matchMedia('(max-width: 959px)');
  const loading = byId('point-loading'), retry = byId('point-retry');
  let frame, opener, returning = false, editing = false;
  const bridge = () => {
    try{ return frame?.contentWindow?.PointBridge; }
    catch(_){ return null; } // falha de rede ou página de erro do navegador
  };

  // Um único atalho, tanto no formulário quanto na barra recolhida da viagem.
  function placeShortcut(){
    const before = !narrow.matches ? document.querySelector('.top [data-menu]') :
      plan.classList.contains('is-min') ? byId('plan-body') : plan.querySelector('.brand-menu');
    if(shortcut.nextElementSibling !== before) before.before(shortcut);
  }
  placeShortcut();
  narrow.addEventListener('change', placeShortcut);
  new MutationObserver(placeShortcut).observe(plan, {attributes:true, attributeFilter:['class']});

  const validPoint = (lat, lon) => Number.isFinite(lat) && Math.abs(lat) <= 90 &&
    Number.isFinite(lon) && Math.abs(lon) <= 180;
  async function hours(lat, lon, hours, signal){
    if(!validPoint(lat, lon) || !Number.isInteger(hours) || hours < 1 || hours > 168)
      throw new RangeError('Confira as coordenadas e a quantidade de horas.');
    const valid = () => !view.hidden && !returning && !signal?.aborted && bridge()?.google() === true;
    if(!valid()) throw new Error('Mapa do Google indisponível');
    const key = Goog.getKey();
    if(!key) throw new Error('sem chave');
    const result = await Goog.fetchPoint(lat, lon, hours, key, valid, signal);
    if(!valid() || key !== Goog.getKey()) throw new Error('consulta cancelada');
    return result;
  }

  function mount(){
    frame?.remove();
    retry.hidden = true;
    loading.hidden = false;
    loading.querySelector('p').textContent = 'Abrindo o Tempo no ponto…';
    // Definir o endereço antes da inserção evita uma entrada de histórico do iframe.
    frame = byId('point-template').content.firstElementChild.cloneNode(true);
    frame.addEventListener('load', () => {
      if(!bridge()){
        loading.querySelector('p').textContent = 'Não foi possível abrir o Ponto. Verifique a conexão.';
        retry.hidden = false;
        return;
      }
      loading.hidden = true;
      if(view.hidden) bridge().hide();
    });
    view.append(frame);
  }
  function show(){
    if(!view.hidden) return;
    if(!byId('drawer').hidden) byId('drawer-close').click();
    opener = document.activeElement;
    byId('app').inert = byId('mapwrap').inert = true;
    document.body.classList.add('in-point');
    view.hidden = false;
    if(!frame) mount();
    else bridge()?.show();
    frame.focus({preventScroll:true});
  }
  function hide(){
    if(view.hidden) return;
    returning = false;
    view.hidden = true;
    document.body.classList.remove('in-point');
    byId('app').inert = byId('mapwrap').inert = false;
    bridge()?.hide();
    window.dispatchEvent(new Event('tnc-route'));
    if(editing){
      editing = false;
      plan.scrollIntoView({block:'nearest'});
    }else opener?.focus({preventScroll:true});
  }
  function sync(){
    if(location.hash === '#ponto') show();
    else hide();
  }
  function open(){
    if(!view.hidden || returning) return;
    if(location.hash !== '#ponto') history.pushState({tncPoint:true}, '', '#ponto');
    show();
  }
  function back(){
    if(view.hidden || returning) return;
    if(history.state?.tncPoint && history.length > 1){
      returning = true;
      history.back();
    }else{
      // Link direto, sem entrada anterior do Caminho. Não levar a pessoa a outro site.
      history.replaceState(null, '', location.pathname + location.search);
      hide();
    }
  }
  function choose(which, place){
    if(view.hidden || returning || !place || !validPoint(place.lat, place.lon)) return false;
    const {lat, lon} = place;
    const label = typeof place.label === 'string' && place.label.trim().slice(0, 100);
    if(!editPoint(which, {lat, lon, label:label || 'Ponto no mapa', detail:''})) return false;
    editing = true;
    back();
    return true;
  }

  window.PontoHost = Object.freeze({open, back, hours,
    destination:place => choose('to', place), origin:place => choose('from', place)});
  shortcut.addEventListener('click', open);
  byId('menu-point').addEventListener('click', open);
  byId('point-back').addEventListener('click', back);
  retry.addEventListener('click', mount);
  window.addEventListener('popstate', sync);
  window.addEventListener('hashchange', sync);
  sync();
})();
