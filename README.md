# Tempo no caminho

Previsão do tempo ao longo de um trajeto. Você informa de onde sai, para onde vai e a que horas, e o app mostra, para cada trecho, na hora em que você passa por ele: a chance e a força da chuva, neblina, trovoada, vento, noite, serra, tipo de pista e trânsito.

É um app de página única, que roda inteiro no navegador. Não tem servidor próprio nem cadastro.

## Estado do projeto

Experimental. A previsão de chuva hora a hora, num ponto, com um dia de antecedência, é pouco confiável em boa parte do Brasil, e o app mede isso em vez de esconder: guarda o que previu e, depois da viagem, compara com a chuva observada por satélite (seção "Verificação das previsões").

## Como usar

1. Abra o site e preencha partida e chegada. Qualquer uma das duas pode ser "Minha localização", lida pelo GPS do aparelho. O horário de saída começa em "agora" e não pode ficar no passado.
2. Se quiser, inclua paradas (até 8; a ordem muda arrastando) ou marque os pontos no próprio mapa, tocando nele. Sem paradas, o app mostra também as rotas alternativas, e você escolhe por qual ir. Para mudar só um trecho, puxe a linha da rota com o mouse (no computador) ou toque no mapa e escolha "Passar por aqui".
3. Toque em "Traçar a rota". O app mostra o caminho e as rotas possíveis; a previsão só é buscada quando você confirma em "Ver o tempo neste caminho".
4. Leia o resumo, o gráfico (chance de chuva em cima, volume embaixo) e a lista trecho a trecho.
5. Opcional: no menu, em "Segunda fonte: Google", cole uma chave pessoal do Google Maps Platform com a Weather API e a Routes API liberadas. Com ela, o caminho e o tempo de viagem (com trânsito) passam a vir do Google, e a previsão do Google aparece ao lado da do app.

## Acompanhar a viagem

Com o site aberto em https ou instalado, o botão "Acompanhar a viagem" usa o GPS do aparelho, com a tela ligada. O painel mostra onde você está no caminho, a chegada prevista, o que vem em 10, 30 e 60 minutos e o próximo aviso. Durante o acompanhamento o app se atualiza sozinho: o trânsito a partir da posição, a cada 5 minutos; a chuva pelo Google nos trechos à frente, a cada 15 minutos; os modelos e as simulações do Open-Meteo (ou, com o Google como fonte, só a neblina dos modelos), a cada 3 horas. Se a pessoa ficar a mais de 800 m do caminho por mais de três minutos, a rota é refeita a partir de onde ela está (no máximo a cada 15 minutos e 8 vezes por viagem).

## De onde vêm os dados

| O quê | Serviço | Observações |
|---|---|---|
| Caminho e tempo de viagem | Google Routes API (com chave) ou OSRM nos servidores da FOSSGIS | sem chave, o caminho é o do OpenStreetMap, sem trânsito |
| Previsão do tempo, com chave | Google Weather API | viagens nos próximos 7 dias: chance de chuva, volume, trovoada, temperatura, vento, visibilidade e dia ou noite; 10.000 chamadas por mês sem cobrança. Nesse caso os modelos só entram para a neblina (abaixo) |
| Neblina, com chave | Google Weather API e Open-Meteo | o Google não dá aviso de neblina no Brasil: conta a visibilidade dele (até 1 km, ou até 2 km com o ar quase saturado) e, numa consulta leve ao Open-Meteo, o código do tempo e a visibilidade dos modelos ECMWF, GFS, ICON e UKMO (neblina ou visibilidade abaixo de 1 km). Basta uma fonte |
| Previsão do tempo, sem chave ou além de 7 dias | Open-Meteo: simulações (ensembles) do ECMWF, GFS e ICON e modelos detalhados de até nove centros | uso gratuito não comercial, 10.000 chamadas por dia por rede |
| Tipo de pista, faixas e piso | Overpass API (dados do OpenStreetMap) | lidos em dois pontos por trecho do caminho |
| Relevo | Terrain Tiles (Mapzen, no programa de dados abertos da Amazon): dados SRTM, com malha de 30 m. Reserva: Open-Meteo Elevation (Copernicus, malha de 90 m) | altitude lida a cada 50 a 300 m do caminho, em até 32 imagens por viagem, sem chave e sem limite de uso; se as imagens não vierem, até 200 pontos no Open-Meteo |
| Nomes de lugares | Photon (Komoot) | |
| Mapa de fundo | Google Map Tiles API quando a rota é do Google; OpenFreeMap nos outros casos. Desenhado com MapLibre GL JS | os termos do Google exigem que a rota dele apareça sobre um mapa dele; se a Map Tiles API não estiver liberada na chave, o app usa mapa e rota do OpenStreetMap e avisa |
| Chuva observada | NASA GIBS, produto IMERG | só na verificação; chega umas 5 horas depois |

## Privacidade e chaves

- Nada é enviado a um servidor do projeto, porque ele não existe. As consultas saem do seu navegador direto para os serviços acima.
- Viagens salvas, preferências, a chave do Google e o registro das previsões ficam no armazenamento local do navegador, em cada aparelho.
- **Nunca coloque uma chave no código nem neste repositório.** A chave é digitada na tela e fica só no navegador de quem a digitou. Quem abre o site sem chave usa apenas os serviços gratuitos.
- Depois de publicar, restrinja a sua chave no Google Cloud ao endereço do site (restrição por site) e às três APIs usadas: Weather API, Routes API e Map Tiles API.

## Termos do Google: o que cada pessoa deve conferir

Quem usa o app com uma chave própria responde pelo uso dela perante o Google. Três regras dos [termos específicos do Google Maps Platform](https://cloud.google.com/maps-platform/terms/maps-service-terms) tocam diretamente este app (isto é um resumo, não uma orientação jurídica):

- **Routes API**: o conteúdo dela não pode ser usado junto com um mapa que não seja do Google. Por isso o app só usa a rota do Google sobre o mapa do Google (Map Tiles API).
- **Weather API, finalidade**: os termos proíbem usar os dados dela para recriar um produto do Google, e dão como exemplo um aplicativo de previsão do tempo cujo objetivo principal seja informar o tempo. Se este app se enquadra nesse exemplo é uma questão em aberto, que cada pessoa deve avaliar antes de usar a previsão do Google como fonte.
- **Weather API, guarda de dados**: valores de previsão horária só podem ficar guardados por uma hora. A verificação das previsões guarda a chance do Google por mais tempo, até a chuva observada ficar disponível.

## Montar

Requer Python 3.

```
python3 build.py
```

Lê `src/` e escreve o site em `docs/`: um `index.html` com o CSS, o JavaScript e a fonte embutidos, mais o manifesto, o service worker e os ícones.

- `src/template.html`, `src/styles.css`: página e estilos.
- `src/app.1.js` a `src/app.3.js`: código, na ordem em que é juntado (dados e rota; previsão combinada; relevo e pista; verificação e ajuste; Google; telas; mapa e fluxo).
- `src/sw.js`, `src/manifest.webmanifest`: funcionamento sem conexão e instalação.

## Testar

Os testes abrem o app num navegador controlado (Playwright) com todos os serviços simulados. Eles imprimem o que encontraram; não substituem um teste com os serviços reais. Dois deles rodam sem navegador: `test/relevo.js` (o cálculo de relevo em perfis montados) e `test/sw.js` (o que o service worker guarda). O `test/v31.js` confere o que as estatísticas de uso mandariam para fora do aparelho.

```
npm install
npx playwright install chromium
python3 build.py
npm test
```

## Como atualizar o site

O site publicado é o conteúdo da pasta `docs`. Para atualizar, basta substituir, **dentro da pasta `docs`**, os arquivos `index.html` e `sw.js` pelos novos. Arquivos enviados soltos na raiz do repositório não mudam o site.

## Publicar no GitHub Pages

1. Envie o conteúdo desta pasta para um repositório público.
2. Em Settings, Pages, escolha "Deploy from a branch", ramo `main`, pasta `/docs`.
3. O site fica em `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`.

## Estatísticas de uso

O app envia contagens anônimas ao [GoatCounter](https://www.goatcounter.com/), serviço de estatísticas de código aberto, sem cookies, operado na Irlanda. O painel é o da conta `antrologos` (a constante `SITE`, em `src/app.1f.js`; com ela vazia, nada é enviado), compartilhado com outros sites do autor: por isso a página do app é `/tempo-no-caminho/` (ou `/tempo-no-caminho/instalado`) e todo evento começa com `tempo-no-caminho · `. No painel, o filtro `tempo-no-caminho` mostra só o app.

- **Abertura:** a página, com o tamanho da tela e o nome do site de origem (só o domínio).
- **Aparelhos:** `aparelhos: novo`, `aparelhos: ativo na semana` e `aparelhos: ativo no mês`. O aparelho guarda só a semana e o mês da última contagem; nenhum identificador é enviado.
- **Buscas:** um evento por busca, descrito só por faixas, por exemplo `busca: carro, 150 a 400 km, para amanhã, previsão do Google, rota do Google`. No painel, o filtro (por exemplo, "Google" ou "a pé") soma as buscas que têm aquele pedaço.
- **Cidades e estradas:** `origem: Rio de Janeiro (RJ)`, `destino: São Paulo (SP)` e `rota: Rio de Janeiro (RJ) → São Paulo (SP), pela BR-116`. A cidade vem do serviço de lugares (Photon), consultado com o ponto arredondado para uns 1 km. A rota refeita no acompanhamento não manda cidades (ela parte de onde a pessoa está na estrada). A pessoa pode escolher, no menu, enviar só as contagens, sem as cidades.
- **Funções e falhas:** `função: ...` e `falha: ...`, uma vez por abertura; `relevo: ...` diz se a altitude veio dos mapas de terreno ou da reserva.
- **Nunca sai:** endereço, coordenada, ponto exato de partida ou chegada, paradas, horário marcado, texto digitado, chave do Google.

O serviço deduz do endereço de internet o país e o estado e não guarda o endereço. Só o site publicado envia; quem pede ao navegador para não ser rastreado (Global Privacy Control ou Do Not Track) começa com o envio desligado, e qualquer pessoa desliga no menu, em "Privacidade e estatísticas de uso". O servidor aceita uns 4 envios por segundo de cada pessoa, então o app manda um a cada 0,3 s.

No GoatCounter, em Settings → Data collection, vale deixar "Region" ligado para o Brasil (código `BR`), para ver o estado de quem usa, e manter desligada a coleta de visitas individuais: com ela ligada, o serviço guardaria cada envio com a hora, o navegador, o lugar e um código de sessão, e daria para ligar a rota de uma busca às demais informações da mesma pessoa.

## Instalar no celular

Com o site aberto no Chrome do Android, use o menu e escolha "Instalar app" (ou "Adicionar à tela inicial"). O app abre em tela cheia e guarda a última consulta para uso sem conexão.

Não é preciso instalar de novo a cada versão: o app instalado é a própria página do site. Ele confere se há versão nova ao abrir e ao voltar para a tela; no menu, "Versão e atualização" mostra o número da versão e tem o botão "Procurar atualização". O número fica em `src/template.html`, na linha `<meta name="app-version">`, e deve subir a cada publicação.

## Limitações conhecidas

- A chance de chuva sem ajuste costuma ser alta demais; a verificação mostra o quanto.
- O tipo de pista depende de como a estrada foi cadastrada no OpenStreetMap.
- O relevo vem do terreno, e não da pista. O app tira do perfil o morro por cima de um túnel e o vale por baixo de um viaduto quando o terreno sobe ou desce mais do que uma estrada conseguiria (rampa acima de 12%); um túnel longo sob morro de encosta suave ainda pode aparecer como subida, e uma ponte longa sobre um vale largo, como descida.
- A leitura da altitude nos mapas de terreno e as regras novas de serra (versão 4.5) foram testadas com terreno simulado e com um perfil real reconstruído (a Fernão Dias entre São Paulo e Varginha), não com as imagens reais do serviço.
- Com a previsão do Google, o aviso de neblina depende da visibilidade prevista por ele (até 1 km, ou até 2 km com o ar quase saturado). Fora do Japão e da Coreia do Sul, a Weather API não tem um aviso próprio de neblina, e não foi medido com que frequência ela indica visibilidade baixa no Brasil.
- A altitude e o tipo de pista não vêm do Google: o serviço de altitude dele é feito para servidores (ou exige carregar a biblioteca Maps JavaScript), e a Routes API não informa pista simples ou dupla, número de faixas nem pavimento.
- Vários caminhos de dados só foram testados com serviços simulados antes de chegar ao uso real.

## Licença e créditos

Código sob a licença MIT (arquivo `LICENSE`).

- Dados de mapa e de vias: © colaboradores do OpenStreetMap, licença ODbL.
- Previsão: Open-Meteo (CC BY 4.0), com dados do ECMWF, NOAA, DWD, Met Office e outros centros.
- Mapa: OpenFreeMap e OpenMapTiles; MapLibre GL JS (BSD de 3 cláusulas).
- Fonte Overpass: SIL Open Font License 1.1 (`src/fonts/LICENSE-Overpass.txt`).
- Google Weather API, Routes API e Map Tiles API: uso sujeito aos termos do Google Maps Platform, com a chave de cada pessoa. Onde aparecem dados do Google, o app mostra o crédito "inclui dados meteorológicos do Google" e o logotipo no mapa.
- Chuva observada: NASA GIBS, produto IMERG.
- Altitude: Terrain Tiles (Mapzen), no registro de dados abertos da Amazon; dados globais GMTED2010 e SRTM, cortesia do U.S. Geological Survey, e ETOPO1, da NOAA. Reserva: Open-Meteo Elevation, com o modelo de terreno Copernicus.
