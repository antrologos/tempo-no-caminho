// A instalação e os atalhos pertencem à única PWA do Caminho.
function installApp() {
  const link = new URL('../index.html#ponto', location.href).href;
  modal('Tempo no Caminho', '<p>O Tempo no Ponto faz parte do Caminho. Para instalar, abra o Caminho no navegador e escolha “Adicionar à tela inicial” no menu do Chrome ou em Compartilhar no Safari.</p>' +
    '<p>Para ir direto ao Ponto, salve este endereço nos favoritos.</p>' +
    '<span id="install-link">' + escapeHTML(link) + '</span><button id="copy-install" class="primary">Copiar link do Ponto</button>');
  $('copy-install').onclick = async () => {
    try { await navigator.clipboard.writeText(link); notify('Link copiado.'); }
    catch { notify('Selecione e copie o endereço acima.'); }
  };
}
