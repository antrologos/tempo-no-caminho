# Tempo no caminho

Previsão do tempo ao longo de um trajeto. Você informa de onde sai, para onde vai e a que horas, e o app mostra, para cada trecho, na hora em que você passa por ele: a chance e a força da chuva, neblina, trovoada, vento, noite, serra, tipo de pista e trânsito.

É um app de página única, que roda inteiro no navegador. Não tem servidor próprio nem cadastro.

[Google Weather API e WeatherNext 3 · placar de chuva](https://github.com/antrologos/tempo-no-caminho/tree/lab-google) · [Método](lab/PRODUTOS.md) · [Estudos anteriores](lab/BALANCO.md)

## [Tempo no Caminho 5.17.0](https://antrologos.github.io/tempo-no-caminho/index.html) · [Abrir o Ponto dentro do Caminho](https://antrologos.github.io/tempo-no-caminho/index.html#ponto)

Para conferir um lugar antes de decidir a viagem, toque em **Ponto** ou em **Menu → Tempo no ponto**. Toque no mapa, busque um endereço ou use o GPS. A tela conserva o horário, os indicadores, o radar, as camadas regionais, as tabelas, os gráficos e os favoritos. **Usar na viagem** preenche a origem ou o destino. **Caminho** volta ao planejamento sem mudar o trajeto.

### Previsão no marcador

- Com a chave do Caminho e o mapa Google disponível, o marcador, os gráficos, a tabela e a semana usam a **Google Weather API**. O primeiro gráfico pede 24 horas. Abrir a semana pode fazer até sete chamadas adicionais, uma por página. As consultas contam no mesmo limite do Caminho. A resposta horária do Google fica somente em memória por até 55 minutos. Uma lacuna fica indicada como indisponível.
- **Menu → Chave do Google** permite configurar a chave neste navegador. Habilite Weather API e Map Tiles API e restrinja a chave ao site e às APIs usadas. Nunca inclua uma chave no repositório. A chave do laboratório é separada.
- Sem mapa Google, a previsão inicia com **WeatherNext 3** via Open-Meteo. **Trocar fonte** permite consultar os cenários ou a previsão aberta. O radar é do RainViewer. As cores regionais vêm do WeatherNext 3 ou do Open-Meteo. O histórico usa estimativas e, quando disponíveis, observações próximas.
- Esta é uma função de planejamento de viagem dentro do Caminho. A [seção 22 dos termos do Google](https://cloud.google.com/maps-platform/terms/maps-service-terms) restringe o uso da Weather API em aplicativos dedicados principalmente a fornecer informação meteorológica. A integração técnica não substitui a autorização contratual.
- No Android, instale o Caminho pelo Chrome em **⋮ → Adicionar à tela inicial**. No iPhone, use **Compartilhar → Adicionar à Tela de Início**. Quem já tem o Caminho pode atualizar pelo menu. O antigo aplicativo separado segue disponível, com suas fontes anteriores.

### O que mudou na versão 5.16.3

Na opção Google, o volume da Weather API determina a intensidade da chuva naquela hora, inclusive quando prevê zero. A segunda fonte continua disponível para comparação. Quando algum dado falta, a tela identifica a complementação. Alertas oficiais e outros perigos continuam independentes.

### O que mudou na versão 5.16.2

Durante a navegação com som e previsão por minuto ativados, o aviso pode tocar quando o app prevê chuva moderada a forte, neve de intensidade semelhante ou granizo na passagem pelos próximos 30 minutos. O aplicativo reaproveita a consulta e evita repetir o som quando a previsão horária confirma o mesmo risco. O som depende de GPS, cobertura, conexão e permissão de áudio do navegador. A ausência de um toque não garante segurança.

### O que mudou na versão 5.16.1

Na chuva por minuto e nos avisos oficiais do Google, uma rota pode passar duas vezes pelas mesmas coordenadas. O app usa a mesma consulta para conferir separadamente os horários das duas passagens selecionadas. Uma indicação de tempo seco na ida podia ocultar chuva ou um aviso vigente só na volta. Se a previsão por minuto trouxer intervalos sobrepostos para a mesma passagem, o aplicativo informa a lacuna.

### O que mudou na versão 5.16.0

- **Cobertura na viagem.** Os detalhes mostram onde há previsão para a hora de passagem e onde faltam dados. Durante a viagem, uma lacuna na próxima hora pode antecipar uma nova consulta depois de 20 minutos, se houver conexão, GPS e cota.
- **Pancadas fortes.** Confira os sinais de chuva forte mesmo quando falta uma previsão de volume ou a chance informada é baixa. Uma indicação isolada de intensidade de um modelo aberto aparece na tela, sem novo aviso sonoro. Nenhum cenário atingir 6 mm em uma hora não exclui uma pancada.
- **Comparar fontes.** No gráfico principal, toque no ponto e abra **Comparar previsões para esta hora** quando houver duas fontes disponíveis no mesmo ponto e intervalo. Para incluir o WeatherNext 3, abra seu gráfico e volte ao principal. A comparação reaproveita a consulta por até 30 minutos.
- **Conferência.** Veja [chuvas fortes, perdas e falsos avisos](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/extremes.md) e [24 percursos simulados em diferentes horários](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/routes.md). Os resultados não alteram os pesos da previsão.

### O que mudou na versão 5.15.1

- **Giro e zoom no celular.** Se um dedo estiver sobre um aviso ou outra etiqueta do mapa, o redesenho dos marcadores aguarda o fim do toque. Assim a chegada de novos dados durante a pinça preserva o gesto.

### O que mudou na versão 5.15.0

- **Mapa.** Alterne entre a chance de chover e o volume previsto na hora. A opção **Riscos**, na previsão principal, colore o trecho pelo aviso mais grave. A ficha detalha os perigos simultâneos. Cinza indica falta de informação. No WeatherNext 3, a camada de chance usa o limite superior da faixa estimada.
- **Acompanhamento.** O recálculo conserva paradas pendentes. A volta da conexão permite retomar consultas interrompidas, respeitando os limites de cada fonte. Previsões abertas que atingem seis horas de idade saem do cálculo. Um perigo novo pode disparar um aviso sonoro mesmo durante outro alerta.
- **Horários e controles.** A chegada identifica o relógio do destino. As horas repetidas na mudança do horário de verão ganham indicação de fuso. Rolar um gráfico para cima ou para baixo preserva a escolha. A busca distingue melhor CEP, número, estado e endereço de favoritos antigos.
- **Avaliação.** Acompanhe a [cobertura por versão](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/operational.md) e os [24 percursos simulados](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/routes.md). Os estudos de pesos ficam separados do cálculo em viagem.
- **Verificação dos dois aplicativos.** A rotina diária de paridade testa as mesmas entradas de chuva, horário, luz solar e WeatherNext 3 nos dois repositórios. Para repetir com uma cópia local use `PONTO_ROOT=../tempo-no-ponto node test/paridade.js`.

### O que mudou na versão 5.14.2

- O [Ponto](https://antrologos.github.io/tempo-no-ponto/) tem endereço próprio, fora da pasta do [Caminho](https://antrologos.github.io/tempo-no-caminho/index.html). Instale pelo endereço novo. No endereço anterior, use **Voltar ao Tempo no Caminho** para recuperar a tela de rotas. Se um ícone antigo retomar uma janela que ficou aberta, feche essa janela nos aplicativos recentes.
- A interface de um app não abre o outro nem transfere coordenadas. As duas aplicações usam o mesmo domínio. A separação dos dados é feita pelo código e não funciona como uma barreira de segurança entre páginas da mesma origem.
- A opção **Chave do Google** do Ponto permite gerenciar a chave local usada pelo Caminho. Salvar ou remover a chave vale para os dois. A operação no Ponto não consulta o Google. A previsão e o mapa do Ponto continuam disponíveis sem chave. As APIs Google no Caminho podem gerar cobranças.

### O que mudou na versão 5.14.1

- Cada aplicativo tem um identificador próprio no navegador. O Caminho instalado abre em `index.html`, com escopo restrito a esse endereço. O link anterior continua funcionando. O Android pode demorar para atualizar os vínculos da instalação antiga.
- As cores no mapa do Ponto acompanham a hora e o indicador. O gráfico da previsão e o dos cenários têm o mesmo cursor e a mesma escala.

### O que mudou na versão 5.14

- **Gire o mapa** com dois dedos. Afaste os dedos para ampliar. No computador, use o botão direito ou Ctrl enquanto arrasta. Toque na bússola para voltar ao norte. Em acompanhamento, explorar o mapa pausa a câmera e mantém o GPS.
- **Dois gráficos com a mesma hora.** O primeiro mostra a chance de chover. O segundo mostra a quantidade em uma hora. A leitura do trecho informa quando se trata do volume se chover, do total previsto pelo Google ou da média do WeatherNext 3. Um milímetro é um litro por metro quadrado.
- A versão 5.14 permitia abrir o Ponto de dentro do Caminho. Esses atalhos foram retirados na 5.14.2 para manter os aplicativos independentes.

### Publicação e compatibilidade

O Caminho já contém o modo Ponto em `src/ponto/`. O aplicativo separado anterior continua publicado a partir do outro repositório. Ambos usam a pasta `docs/` da branch `main` no GitHub Pages.

| Aplicativo | Repositório | Endereço |
| --- | --- | --- |
| Tempo no Caminho | [antrologos/tempo-no-caminho](https://github.com/antrologos/tempo-no-caminho) | [/tempo-no-caminho/](https://antrologos.github.io/tempo-no-caminho/) |
| Tempo no Ponto | [antrologos/tempo-no-ponto](https://github.com/antrologos/tempo-no-ponto) | [/tempo-no-ponto/](https://antrologos.github.io/tempo-no-ponto/) |

Neste repositório, após `npm install`, `npm run build` gera o Caminho, o modo interno em `docs/local/` e os arquivos de recuperação de `docs/ponto/`. Eles orientam quem abriu o endereço antigo e desativam o cache anterior. Preserve esses arquivos ao publicar uma nova versão. O laboratório meteorológico permanece aqui.

Use `npm test` para testar o Caminho e `npm run test:ponto` para o modo Ponto com respostas simuladas. Para conferir a migração de instalações antigas e a separação dos aplicativos, rode `npm run test:integracao` com os dois repositórios em pastas vizinhas. Se a saída do Ponto estiver em outro diretório, indique a pasta que contém o `index.html` do Ponto.

```sh
PONTO_DOCS=/caminho/tempo-no-ponto/docs npm run test:integracao
```

O [guia do Tempo no Ponto](https://github.com/antrologos/tempo-no-ponto#readme) descreve indicadores, mapas, dados locais e instalação. O [relatório de acerto](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/point.md) e o [método de avaliação](lab/PONTO.md) continuam no laboratório deste projeto.

O aplicativo permanece experimental. Considere o trecho, o intervalo de validade, a fonte e a idade dos dados antes de decidir. Consulte também a Defesa Civil e o INMET. Alertas no celular dependem da tela ativa, das permissões, da rede e da cobertura dos serviços.

### O que mudou na versão 5.13

- Ao tocar no **lápis**, o mapa fica livre do traçado e dos marcadores da consulta anterior. Edite os campos, escolha **Nova consulta** para limpar os endereços ou **Voltar à rota** para recuperar o resultado anterior.
- Ao abrir **WeatherNext 3**, a consulta de todos os pontos do planejamento começa automaticamente. O mapa, o resumo, o gráfico de chance e volume e a lista de trechos passam a mostrar o mesmo cenário experimental.
- Em **Horas neste ponto**, veja as três horas antes e depois da passagem. Compare também sete horários de saída com a duração dos trechos mantida. A troca de medida, ponto e horário reutiliza os dados recebidos.

### O que mudou na versão 5.12

- **Raios.** Se o boletim atrasar, o app aberto consulta o satélite GOES-19 diretamente pela NOAA. O aparelho filtra o trecho dos próximos 30 minutos. Uma coleta parcial pode perder relâmpagos. Em **Detalhe da consulta**, você pode ampliar a amostra ou desativar a consulta de atividade elétrica.
- **Visibilidade.** Com a opção ligada, o app também pode buscar boletins de aeroportos da Iowa State University no Brasil e no exterior. A atualização continua no planejamento de uma viagem próxima. Durante o acompanhamento, a comparação pausa quando o GPS perde a posição.
- **Coleta automática.** As medições têm rotinas próprias. O celular confere a idade dos boletins e descarta dados vencidos.

### O que mudou na versão 5.11

- **Histórico de consultas concluídas.** A escolha de uma sugestão preenche o campo. O lugar só entra no histórico ao confirmar a rota e receber o resultado com sucesso. O prazo de dois anos e o limite de 40 lugares continuam. Os registros anteriores à 5.11 misturavam toques e consultas concluídas, por isso saem da classificação. Podem ser apagados no menu e continuam sujeitos à expiração. As viagens salvas são preservadas.
- **Cidades e universidades.** O app completa nomes de cidades com o [catálogo local do IBGE](src/data/ORIGEM.md). A busca online usa os nomes locais e consulta também nomes oficiais de universidades a partir de siglas da CAPES. Para distinguir bairros, campi e municípios, inclua a cidade ou a UF. Nos resultados da USP, a Portaria 1 é uma entrada do campus do Butantã. Confira as regras de acesso antes de ir.
- **Avaliação mundial.** O [relatório por país ou território](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/world.md) compara o GFS com temperatura, vento e baixa visibilidade em aeródromos. A previsão ao longo da sua viagem é consultada para a rota escolhida, independentemente dos pontos fixos de teste.

### O que mudou na versão 5.10

- **Sugestões por horário.** Com o histórico ativo, o app reconhece escolhas repetidas em horários próximos. Para desempatar endereços compatíveis, dá mais peso ao mesmo dia da semana e distingue os dias úteis do fim de semana. Usa o dia e a hora de saída no fuso do aparelho. Em **Agora**, usa o relógio atual. Se você ajustar a hora antes de confirmar a rota, a confirmação corrige o horário da escolha sem contar outra visita.
- **Dois anos de histórico.** O app mantém os 40 lugares escolhidos mais recentemente neste navegador. Cada escolha renova o prazo daquele lugar por dois anos de calendário. A busca por si só não renova o prazo. Os registros que ainda existem na versão 5.9 continuam valendo. As viagens salvas ficam separadas.
- **Privacidade.** Para reconhecer hábitos, o app guarda por lugar até 16 combinações de dia da semana, hora inteira e tipo de campo (partida, destino ou parada). Esses dados ficam no aparelho. O app não precisa acompanhar sua movimentação para aprender. Use **Menu → Sugestões de lugares** para desativar ou apagar o histórico.

### O que mudou na versão 5.9

- **Endereços conhecidos primeiro.** Toque no campo de partida, chegada ou parada para ver os lugares sugeridos. A partir de duas letras, o app filtra os lugares das viagens salvas e os que você já escolheu neste navegador. A partir de três caracteres, busca também no Photon. A ordem considera o texto, a frequência e a data das escolhas, o uso como partida, chegada ou parada e a proximidade. Se não há referência geográfica, as cidades mais usadas ajudam no desempate.
- **Ruas com nomes iguais.** Confira o bairro, a cidade e o número. Se você escrever “Rua das Flores, 321, Curitiba”, as escolhas em São Paulo não devem substituir Curitiba. Sugestões marcadas como **Completar**, **Na via** ou **Aproximado** exigem seleção explícita. A cobertura de números e CEPs depende do cadastro do serviço. Confira o ponto no mapa antes de confirmar a rota.
- **Controle do histórico.** Em **Menu → Sugestões de lugares**, apague o histórico ou desative a gravação. A opção vem ligada. O app descarta registros vencidos no próximo acesso ao histórico. As viagens salvas continuam disponíveis. No formulário de viagem, as sugestões locais continuam disponíveis se a busca online falhar. Ao abrir o app sem conexão, ele pode entrar no modo de demonstração, que desativa a busca.
- **Edição da viagem.** O formulário aberto durante um recálculo permanece disponível quando a resposta chega. O mapa reposiciona os avisos e as alternativas no próprio redesenho para reduzir sobreposições.

### O que mudou na versão 5.8

- **Mudou de caminho?** Durante o acompanhamento, o aplicativo confere o desvio pelo GPS, recalcula o trajeto e atualiza a previsão automaticamente. O mapa mostra a nova rota assim que ela chega. O GPS continua acompanhando o carro enquanto as fontes meteorológicas respondem.
- **Avisos.** O app suspende os avisos do percurso anterior quando há indícios de desvio. Se você voltar, ele cancela o recálculo. Se o serviço devolver um caminho que já ficou longe do carro, o app descarta a resposta e tenta novamente. Quando só a previsão falha, o novo trajeto permanece na tela.
- **Android Auto.** O [piloto 0.2.0](android-auto/README.md) oferece recálculo no mapa com autorização por viagem. Ele usa OSRM e Open-Meteo, sem a chave do site. Recalcula até o destino final, sem conservar paradas intermediárias. A distribuição para centrais reais ainda depende de validação e de um canal de testes aceito pelo Android Auto.

### O que mudou na versão 5.7.1

- **Distância durante a viagem.** O painel mostra o progresso com a distância da posição do GPS projetada sobre a rota. Em viagens de menos de 1 km, usa metros. Uma referência de quilômetros de uma amostra de previsão próxima podia aparecer ao lado da distância atual.

### O que mudou na versão 5.7

- **Em viagem.** A câmera mantém a visão da rota inteira ao girar a tela ou recuperar o GPS. Sem posição válida, o veículo sai do mapa. Ao encerrar, a rota volta a caber na tela. O mapa esquemático oculta controles que exigem o mapa interativo.
- **Previsão e avisos.** O aplicativo confere a ordem dos locais e as unidades das respostas. Uma temperatura ausente deixa de antecipar o calor da hora seguinte. Corrigimos a leitura de trovoadas fortes e um aviso de chuva forte com volume zero. O resumo explica quando a chance local e a estimativa da viagem usam grupos diferentes de previsões. Os pesos permanecem os mesmos.
- **Rotas internacionais.** Ao cruzar o meridiano de 180°, as amostras de previsão, o relevo, o mapa e a posição do GPS seguem o trecho curto entre os pontos.
- **Android Auto.** O piloto 0.1.1 corrige a apresentação em centrais com poucas linhas, a chegada em trajetos curtos e a retomada após perda de sinal. Quando há indicação de neve, gelo, chuva congelante ou granizo, o celular mantém os detalhes na tela e avisa que o formato do resumo ainda não comporta esses riscos.

### O que mudou na versão 5.6

- **Câmera de viagem.** Toque em **Iniciar acompanhamento** e, no celular, em **Mapa**. Escolha **De cima** para manter o norte acima ou **Carro** para ver mais da estrada à frente. O aplicativo guarda a escolha no aparelho. Arraste para explorar o mapa. A mira volta a seguir o GPS. O botão de enquadrar mostra a rota inteira até você retomar o acompanhamento pela mira. Em telas pequenas na horizontal, o painel fica ao lado do mapa.
- **Usar no carro.** Com o veículo parado, abra essa seção no resumo e encaminhe somente o destino ao Waze ou Google Maps. O outro navegador pode traçar outro caminho. Quando a página fica em segundo plano, o acompanhamento do site pausa.
- **Android Auto.** Há um [piloto nativo separado](android-auto/README.md) em desenvolvimento, sem publicação na loja. Ele oferece clima local e um plano meteorológico temporário que o usuário pode compartilhar, com traçado opcional. Instalar a página no celular não adiciona o app à central.

### O que mudou na versão 5.5

- **Planejamento.** O botão de escolher no mapa espera o toque no local. Ao digitar, as sugestões da busca anterior saem da lista. Se alterar o destino antes de mexer no horário, as alterações ficam pendentes até traçar a rota. Ao desistir do caminho novo, o app restaura o anterior. A aba **Verificação** volta a abrir o diário no computador.
- **Previsão.** Conferimos as horas de cada ponto, inclusive quando faltam valores ou a resposta do Google vem incompleta. A chance e o volume de chuva respeitam os limites numéricos mesmo em caso de empate. O app preserva simulações disponíveis na falha dos modelos detalhados e sinaliza cobertura parcial. Nas viagens longas, a seleção de até 22 células das simulações inclui partida e destino.
- **Gráficos.** Os pontos do trajeto acompanham o horário de passagem. O gráfico do WeatherNext 3 preserva o local escolhido e distingue o intervalo de chuva do instante da temperatura e do vento. Um aviso identifica cálculos com mais de 24 horas. O radar informa a data e descarta imagens que venceram durante o carregamento.
- **Acompanhamento.** O app aguarda uma leitura nova ao iniciar e ao voltar à tela. A perda de posição interrompe as estimativas ao vivo e invalida consultas pendentes. Antes de recalcular, o app verifica se o desvio continua. Acompanhar a viagem exige tela ativa e permissões.
- Os pesos dos modelos continuam os mesmos. Corrigir o cálculo, os avisos e a apresentação pode mudar a previsão em situações específicas. A precisão em viagens reais ainda precisa ser medida em diferentes regiões, épocas e condições.

### O que mudou na versão 5.4

- No **Resumo → Sol e horários locais**, confira quando o Sol nasce e se põe na partida e na chegada. Se a mudança ocorrer durante a viagem, aparece também o quilômetro estimado. A camada **Claridade** mostra no mapa onde haverá dia, amanhecer ou entardecer e noite.
- O app usa as [equações solares NOAA/Meeus](https://gml.noaa.gov/grad/solcalc/calcdetails.html) com a posição e a hora de passagem em UTC. Adota horizonte plano e refração padrão (−0,833°), com crepúsculo civil até −6°. Pode haver dia ou noite polar. O horário real em que o Sol fica visível muda com o horizonte, as nuvens e a atmosfera.
- O aviso de **possível ofuscamento** requer sol baixo, direção da via e previsão de céu aberto compatíveis. O app verifica túneis e, quando há dados, busca indícios de sombra na faixa de terreno amostrada. Pode haver obstruções fora da estrada. A altitude sozinha não determina a altura do horizonte.
- A saída usa o relógio do aparelho. Horas inexistentes são recusadas e as duas ocorrências de uma hora repetida podem ser selecionadas. O instante da viagem é preservado se o aparelho mudar de fuso. O app estima o fuso por coordenadas com [tz-lookup](https://github.com/photostructure/tz-lookup) ([CC0](src/vendor/tz-LICENSE)), identifica o país com a tabela de zonas da IANA e usa as regras de horário de verão do navegador. Confira a estimativa perto de fronteiras.
- Os avisos distinguem vento sustentado, rajadas, neve, granizo, gelo e precipitação congelante ou mista. Para vento sustentado usamos os mesmos limites experimentais das rajadas, em km/h, de 60 para carro, 45 para moto ou a pé e 35 para bicicleta. Um indício de gelo não confirma a condição do piso.
- Em **Como chegamos a esta previsão?** confira quais trechos têm dados. A visibilidade dos aeroportos passou a incluir boletins internacionais. A consulta de raios cobre parte das Américas. Veja os métodos de [visibilidade](lab/VISIBILITY.md) e [atividade elétrica](lab/LIGHTNING.md).
- O [teste em estações brasileiras](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/operational.md) reproduz o cálculo de chuva do modo aberto em pontos fixos. O [protocolo](lab/OPERATIONAL.md) separa previsões registradas antes dos eventos, reconstruções e comparação de volume com o WeatherNext 3 histórico.
- Em **Menu → Diário da viagem → Conferir uma previsão nesta viagem**, escolha uma hora futura na partida ou chegada. O Open-Meteo recebe o ponto escolhido. A aba mantém por até 24 horas a previsão aberta e a mediana do WeatherNext 3 disponível. Informe a medição de chuva da hora inteira após o intervalo. Fechar ou recarregar a aba ou trocar a rota apaga a comparação. A previsão horária da API do Google expira em até uma hora e fica fora desse teste.

### Outros recursos

- O **Resumo** destaca o que pode acontecer, onde e quando. Toque em um aviso para localizar o trecho. Em **Como chegamos a esta previsão?** você encontra a origem dos dados, as observações e as regras de cálculo.
- Em **Gráfico** e em **Detalhes** no celular, alterne entre **Previsão da viagem** e **WeatherNext 3**. A escolha muda as cores da rota, o resumo e os gráficos. Ao iniciar o acompanhamento, o app volta à previsão da viagem.
- O **Radar de chuva** mostra a evolução observada. No trecho dos próximos 30 minutos, o aplicativo também procura atividade elétrica recente a até 20 km do caminho. A comparação opcional com aeroportos ficou mais restritiva na serra.
- Durante o acompanhamento, o aplicativo corrige horários entre pontos, volta a consultar fontes interrompidas pela perda de GPS e descarta a situação do trânsito de outra hora. Um boletim incompleto de avisos oficiais fica identificado.
- O [balanço por trimestre meteorológico](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/seasonal.md) compara previsões nas mesmas horas observadas. A avaliação exige diversidade de estações e dias antes de admitir uma mudança de peso.

- Em **Menu → Cobertura das estações**, acompanhe [as medições nas cinco regiões e nas 27 UFs](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/coverage.md). O painel informa o que chegou, inclusive zeros e falhas de transmissão. A [auditoria da primeira coleta](lab/AUDITORIA.md) explica a concentração em Castanhal.
- Uma falha na consulta de avisos oficiais fica visível. O aplicativo evita declarar trânsito livre quando há trechos desconhecidos. Ele verifica o traçado antes de reaplicar tempos do Google. A comparação por amostragem ainda pode perder desvios breves ou entre vias muito próximas.
- Com o GPS a mais de 2 km do trajeto, o acompanhamento pausa os horários de passagem e avisos dependentes deles até o recálculo ou a volta ao caminho. Isso evita exibir o horário de uma viagem planejada para outro dia.
- O modo com chave do Google pode se recuperar quando o Open-Meteo está indisponível. A troca ou remoção da chave em outra aba invalida o mapa anterior.

- Uma lacuna de previsão fica identificada. O zero continua válido. Trovoadas, rajadas, calor e baixa visibilidade podem produzir avisos mesmo sem chuva.
- Um horário exato, como 10h00, pertence ao intervalo que começa às 10h00. Ao atravessar fusos, confira a hora local na ficha do ponto.
- A maior chance por ponto do Google e a probabilidade de pegar chuva em algum trecho do conjunto aberto têm significados diferentes. A segunda exige cenários completos. O gráfico de saída compara probabilidades, sem converter chances horárias em minutos de chuva.
- O volume do Google é o acumulado informado para o intervalo. O valor condicional dos modelos abertos descreve os cenários com chuva. Os dois ficam separados.
- O diário opcional permite conferir os trechos com os próprios relatos. A atualização remove registros restritos do Google e desativa o antigo ajuste por imagem de satélite. Quando é possível separar os dados abertos, a migração os mantém no aparelho. Observações legadas ficam fora do novo cálculo de Brier.
- O [placar](https://github.com/antrologos/tempo-no-caminho/tree/lab-google) compara somente Google Weather API e WeatherNext 3 com chuva medida nos mesmos cinco locais e turnos. [Como é feita a comparação](lab/PRODUTOS.md). Os ensaios anteriores de modelos abertos e calibração foram suspensos em 20/12/2026. As medições de estações e aeroportos continuam em rotinas próprias.

### Modelos e limites da avaliação

O modo aberto mantém as famílias ECMWF, GFS e ICON, com até 122 membros, quatro modelos principais (incluindo UKMO), até cinco séries adicionais e rodadas anteriores disponíveis. Os pesos herdados são heurísticos. No primeiro dia, cada modelo principal vale seis membros. O peso cai com a antecedência até um membro a partir de cinco dias. As séries extras recebem 60% do peso principal, e as da rodada anterior, 50%. Séries de um mesmo centro podem ter erros correlacionados.

O [protocolo científico](lab/science/README.md) compara referências individuais, combinações calibradas e um modelo bayesiano hierárquico. Ele mede erros, alarmes falsos, eventos perdidos e cobertura por região e antecedência. Nenhum peso treinado é aplicado ao aplicativo automaticamente. A cobertura observacional é desigual e o laboratório ainda não comprovou ganho de precisão.

### Qual previsão aparece na viagem?

Com a chave pessoal, os serviços habilitados, o mapa do Google ativo e dados disponíveis, a opção padrão prioriza a previsão horária da Weather API. O usuário pode escolher a previsão aberta. O Google [anunciou a integração do WeatherNext 3](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/introducing-weathernext-3/) à Weather API. Segundo a [documentação do serviço](https://developers.google.com/maps/documentation/weather/faq), o produto combina fontes. A resposta não informa o modelo que gerou cada número. O padrão da interface não representa uma classificação de precisão. Desde a versão 5.16.3, quando o Google é a fonte selecionada e informa o volume da hora, inclusive zero, os modelos abertos não elevam a intensidade do aviso de chuva. Dados ausentes podem receber complemento identificado. Os alertas oficiais e outros perigos, como neblina e trovoadas, continuam independentes.

A avaliação do laboratório usa estações fixas. Os modelos abertos, a previsão com a chave pessoal e o resumo experimental não foram validados lado a lado nas mesmas viagens brasileiras. Acertar temperatura em uma região é uma tarefa diferente de detectar uma pancada forte em uma serra na hora de passagem. Antes de mudar a fonte principal, seriam necessárias previsões registradas antes dos eventos, observações comparáveis e ganhos repetidos para chuva, intensidade, eventos perdidos e falsos avisos.

### WeatherNext 3 no planejamento

1. Abra **Gráfico** ou **Detalhes** e toque em **WeatherNext 3**. A consulta usa todos os pontos amostrados, inclusive quando o Google calculou a rota. As cores mostram o volume médio por hora. Cinza indica ausência de volume.
2. Arraste o marcador no gráfico ou toque no mapa. A régua mostra o ponto na hora em que você passará por ele. A parte superior mostra a faixa de chance de chuva. A referência é a mesma dos modelos abertos, 0,2 mm em uma hora. A parte inferior mostra o volume médio, a mediana e o percentil 90. A média inclui os cenários sem chuva.
3. Em **Mais detalhes da previsão**, alterne entre **Trajeto inteiro** e **Horas neste ponto**. Consulte chuva, temperatura, vento e chance. Em **Chance**, compare a chuva em geral com os casos de chuva moderada ou mais e forte ou mais. Essa escolha só muda o gráfico de detalhes. **Ver números e horários** abre a tabela. A temperatura e o vento médio a dez metros do solo correspondem à hora cheia mais próxima da passagem. A precipitação é o acumulado na hora inteira que contém a passagem. Vários pontos podem descrever a mesma hora. Evite somar os volumes.
4. Em **Detalhes**, compare saídas de três horas antes a três horas depois, em passos de uma hora. O app destaca a maior faixa de chance entre os pontos e o maior volume médio por hora. Esses máximos podem ocorrer em lugares diferentes. A duração dos trechos permanece fixa e o trânsito não é recalculado.
5. Para voltar, toque em **Previsão da viagem** ou feche o WeatherNext 3 no mapa. Os dados experimentais não alimentam avisos, pesos, diário ou navegação. Ao ativar o GPS, o aplicativo volta automaticamente à previsão da viagem. A consulta experimental não fornece rajadas, visibilidade ou trovoadas.

**Como interpretar a chance**

A consulta pessoal usa `google_weathernext3_ensemble_mean` do [Open-Meteo](https://open-meteo.com/en/docs/google-weathernext3-api). O serviço oferece cinco percentis de precipitação (10, 25, 50, 75 e 90). Se o percentil 50 ficar abaixo do volume escolhido e o 75 ficar acima, por exemplo, a faixa aproximada é de 25% a 50%. Um percentil igual ao limite após arredondamento deixa a faixa mais ampla. Sem informação suficiente, a chance fica em aberto. A faixa estima a frequência entre cenários em um ponto e uma hora. Não se pode deduzir dela a probabilidade de chover ao menos uma vez durante a viagem.

**Consulta e privacidade**

O Open-Meteo recebe as células de uma grade de 0,05° em ordem geográfica e as datas da janela consultada. Isso permite inferir áreas aproximadas do percurso. O app mantém no aparelho a chave, o traçado exato, a ordem das visitas e os horários de passagem. Os trechos que compartilham uma célula reutilizam a consulta. A resolução efetiva do modelo depende da variável e pode ser mais grosseira que a grade consultada.

O app usa lotes de até dez células, com 19 campos por célula. Na janela usual, dez células custam cerca de 19 unidades. Uma pausa pelo limite por minuto pode levar cerca de um minuto. Os pontos já recebidos aparecem durante a espera. Ao mudar o trajeto ou o horário, iniciar a edição ou o GPS, o app descarta a comparação. Os dados ficam em memória por até 30 minutos. Se a visualização continuar aberta e visível, a consulta se renova. Aplicam-se os [termos do DeepMind](https://storage.googleapis.com/weathernext-public/terms-of-use.pdf). Uso pessoal experimental, sem garantia de segurança para dirigir.

Para pesquisa com os 64 cenários do DeepMind, consulte o [adaptador histórico](lab/direct/README.md). O acesso depende da aprovação da conta Google Cloud e é separado da Weather API. O comando padrão só valida o pedido. O acesso ao armazenamento do conjunto exige projeto com faturamento e opção explícita de cobrança. O GitHub Actions não usa essa conta. As consultas históricas públicas do laboratório são separadas da avaliação prospectiva.

## Como usar

1. Abra o site e preencha partida e chegada. Qualquer uma das duas pode ser "Minha localização", lida pelo GPS do aparelho. O horário de saída começa em "agora" e não pode ficar no passado.
2. Se quiser, inclua paradas (até 8; a ordem muda arrastando) ou marque os pontos no próprio mapa, tocando nele. Sem paradas, o app mostra também as rotas alternativas, e você escolhe por qual ir. Para mudar só um trecho, puxe a linha da rota com o mouse (no computador) ou toque no mapa e escolha "Passar por aqui".
3. Toque em "Traçar a rota". O app mostra o caminho e as rotas possíveis; a previsão só é buscada quando você confirma em "Ver o tempo neste caminho".
4. Leia o resumo, o gráfico (chance de chuva em cima, volume embaixo) e a lista trecho a trecho.
5. Para usar o Google, habilite Weather API, Routes API e Map Tiles API e restrinja a chave ao site e a essas APIs. No menu, abra a seção do Google, salve a chave pessoal e escolha a rota do Google. Se o mapa não abrir, o app pode recorrer ao modo aberto. Verifique as [tarifas](https://developers.google.com/maps/billing-and-pricing/pricing) e configure cotas na conta. O contador local não controla o consumo de outros aparelhos.

## Acompanhar a viagem

Antes de dirigir, toque em **Iniciar acompanhamento**. Mantenha o app aberto e a tela ligada. O GPS corrige o horário de passagem à frente. Um desvio confirmado dispara o recálculo nas duas vistas do mapa, sem pedir confirmação. No site, o app usa a posição atual e mantém o destino e as paradas que ainda estão à frente segundo a projeção na rota. Confira o planejamento com o veículo parado. O aplicativo não dá instruções de conversão.

A distância é medida até o traçado. Com um bom sinal, o site começa a conferir por volta de 50 m. São necessárias pelo menos três posições distintas fora da rota. Uma saída clara pode ser confirmada a partir de 100 m de afastamento. Para uma via paralela, a referência é 160 m de afastamento ou 200 m de deslocamento mantendo uma separação de pelo menos 60 m ao confirmar, com GPS preciso. Um retorno pelo mesmo caminho pode ser reconhecido após recuar 110 m. Ao retomar a viagem já a 300 m ou mais da rota, o app também pode confirmar a posição parada com várias leituras precisas ao longo de seis segundos. Erros do GPS, curvas, cruzamentos, vias muito próximas e frequência das leituras alteram a detecção. Não há distância ou tempo máximo garantido.

A verificação de desvio é local. Cada recálculo pode enviar a posição, pontos de passagem e destino ao Google Routes ou ao OSRM e gerar novas consultas de previsão. Para poupar a cota, o app pede um único trajeto, evita requisições simultâneas de recálculo e pode começar apenas pelos modelos principais. Se a rota falhar, o site repete a tentativa após 5, 10, 20, 40 e depois 60 segundos, enquanto houver GPS recente e o desvio persistir. Uma rota recebida com sucesso tem uma proteção de oito segundos contra recálculos sucessivos. Cada chamada já enviada pode contar para a cota, mesmo quando cancelada. A latência depende da conexão e dos serviços.

Com cobertura e rede, o app tenta renovar o trânsito a cada 5 minutos, a previsão horária do Google a cada 15 minutos e as fontes abertas a cada 3 horas. Os relógios das tentativas e dos dados são separados. Alertas oficiais e chuva por minuto são opções independentes, desligadas inicialmente, consultadas em até quatro pontos por produto a cada 10 minutos. Cada página pode gerar custo. O sinal sonoro é opcional. O navegador ou o sistema pode suspender a execução em segundo plano. Não interaja com a tela ao dirigir.

### Observações recentes

- Em **Gráfico** no computador ou **Detalhes** no celular, abaixo da previsão da viagem, o [Radar de chuva](https://www.rainviewer.com/api.html) é opcional e destinado a uso pessoal e educacional. Mostra até seis imagens com cerca de dez minutos de intervalo. Com o painel aberto, tenta renovar a consulta a cada cinco minutos. Envia apenas a área aproximada escolhida, arredondada a 0,5°. O GPS para o radar exige uma escolha separada. A imagem expira em 30 minutos. Pode haver áreas descobertas. O radar não projeta a tempestade para a frente.
- O aplicativo baixa [boletins de visibilidade e raios](https://github.com/antrologos/tempo-no-caminho/actions/workflows/agora.yml) do GitHub e cruza a posição com as observações no aparelho. A rotina do GitHub Actions está programada a cada dez minutos e pode atrasar. A atividade elétrica é exibida por padrão e pode ser desativada em **Detalhe da consulta**. As detecções ópticas do GOES-19 expiram em 20 minutos. Podem ocorrer dentro das nuvens e não comprovam que um raio atingiu o solo. A falta de detecções não exclui tempestades.
- Se o boletim estiver indisponível, incompleto com menos de 15 arquivos ou atrasado em pelo menos dez minutos, a consulta direta usa uma amostra dos últimos cinco minutos disponíveis. Em cada rodada, o limite dos arquivos do satélite é 1,8 MB por padrão, 7,5 MB com a busca ampliada e 0,6 MB quando o navegador sinaliza economia de dados. O índice de arquivos, o código do leitor e os boletins do GitHub usam tráfego adicional. [Método e limitações da consulta direta](lab/LIGHTNING.md).
- Ative **Visibilidade em aeroportos próximos** para comparar boletins com o terreno e o horário de passagem. Observe a distância e a idade da medição. A observação do aeroporto não garante a visibilidade na estrada.

## De onde vêm os dados

| O quê | Serviço | Observações |
|---|---|---|
| Caminho e tempo de viagem | Google Routes API (com chave) ou OSRM nos servidores da FOSSGIS | sem chave, o caminho é o do OpenStreetMap, sem trânsito |
| Tempo com chave | Google Maps Weather API | Até sete dias no aplicativo. O serviço não identifica o modelo por variável. Dados compatíveis do conjunto aberto podem complementar lacunas. |
| Visibilidade | Google, Open-Meteo e boletins METAR/SPECI opcionais da NOAA/AWC com alternativa via IEM | Limites de 5 km, 100 m de desnível e 60 min na passagem. Em relevo acidentado, 2 km, 50 m e 30 min. |
| Previsão do tempo, sem chave ou além de 7 dias | Open-Meteo: simulações (ensembles) do ECMWF, GFS e ICON e modelos detalhados de até nove centros | uso gratuito não comercial, 10.000 chamadas por dia por rede |
| Tipo de pista, faixas e piso | Overpass API (dados do OpenStreetMap) | lidos em dois pontos por trecho do caminho |
| Relevo | Terrain Tiles (Mapzen, no programa de dados abertos da Amazon): dados SRTM, com malha de 30 m. Reserva: Open-Meteo Elevation (Copernicus, malha de 90 m) | altitude lida a cada 50 a 300 m do caminho, em até 32 imagens por viagem, sem chave e sem limite de uso; se as imagens não vierem, até 200 pontos no Open-Meteo |
| Nomes de lugares | Photon (Komoot) | A busca de endereços funciona sem a chave do Google. A ordenação das sugestões é feita no aparelho. |
| Mapa de fundo | Google Map Tiles API quando a rota é do Google; OpenFreeMap nos outros casos. Desenhado com MapLibre GL JS | os termos do Google exigem que a rota dele apareça sobre um mapa dele; se a Map Tiles API não estiver liberada na chave, o app usa mapa e rota do OpenStreetMap e avisa |
| Chuva observada no laboratório | INMET via WIS2, Cemaden, NOAA GHCNh e importação de arquivos horários do INMET | Somente registros horários válidos. Boletins METAR e SPECI têm outra função e não substituem o pluviômetro. |

## Privacidade e chaves

- Nada é enviado a um servidor do projeto, porque ele não existe. As consultas saem do seu navegador direto para os serviços acima.
- A busca online envia ao Photon o texto digitado e pode incluir uma referência geográfica arredondada a duas casas decimais. A referência pode vir do outro campo ou de um GPS recente já autorizado. Digitar não solicita acesso ao GPS. A busca pode fazer uma segunda consulta ao informar rua, cidade e UF separadas por vírgulas. A lista do histórico não é enviada ao Photon. A chave do Google não importa as buscas do Maps.
- Viagens salvas, preferências, chave e diário permanecem no navegador. Ative o diário se quiser guardar até 40 consultas abertas com horário e coordenadas aproximadas. O diário pode ser apagado na tela de verificação. Consulte também a seção de estatísticas de uso abaixo.
- **Nunca coloque uma chave no código nem neste repositório.** A chave é digitada na tela e fica só no navegador de quem a digitou. Quem abre o site sem chave usa apenas os serviços gratuitos.
- Depois de publicar, restrinja a sua chave no Google Cloud ao endereço do site (restrição por site) e às três APIs usadas: Weather API, Routes API e Map Tiles API.

## Termos do Google: o que cada pessoa deve conferir

Quem usa o app com uma chave própria responde pelo uso dela perante o Google. Três regras dos [termos específicos do Google Maps Platform](https://cloud.google.com/maps-platform/terms/maps-service-terms) tocam diretamente este app (isto é um resumo, não uma orientação jurídica):

- **Routes API**: o conteúdo dela não pode ser usado junto com um mapa que não seja do Google. Por isso o app só usa a rota do Google sobre o mapa do Google (Map Tiles API).
- **Weather API, finalidade**: os termos proíbem usar os dados dela para recriar um produto do Google, e dão como exemplo um aplicativo de previsão do tempo cujo objetivo principal seja informar o tempo. Se este app se enquadra nesse exemplo é uma questão em aberto, que cada pessoa deve avaliar antes de usar a previsão do Google como fonte.
- A previsão da Weather API é temporária e expira em até uma hora. O diário e o treinamento científico não recebem esses dados. As opções por minuto e de avisos têm contadores próprios. O acesso ao WeatherNext segue os [termos do DeepMind](https://storage.googleapis.com/weathernext-public/terms-of-use.pdf).

## Montar

Requer Python 3.

```
python3 build.py
```

Lê `src/` e escreve o site em `docs/`: um `index.html` com o CSS, o JavaScript e a fonte embutidos, mais o manifesto, o service worker e os ícones.

- `src/template.html`, `src/styles.css`: página e estilos.
- `build.py` define a ordem dos módulos de previsão, visibilidade, diário, Google, alertas, telas e acompanhamento. Os módulos `src/weathernext.js` e `src/wnchart.js` são independentes do cálculo da rota.
- `src/sw.js`, `src/manifest.webmanifest`: funcionamento sem conexão e instalação.

## Testar

A suíte inclui simulações controladas, testes de fronteira de horários e atualização com servidor local efêmero. Use `CHROMIUM_PATH` para selecionar um Chromium instalado. Para reproduzir a migração, indique em `TNC_OLD` a pasta `docs` da versão 5.9. Para conferir a alternativa sem mapa interativo em outros navegadores, instale os binários do Playwright e execute `TNC_ENGINE=firefox node test/compat57.js` e `TNC_ENGINE=webkit node test/compat57.js`. A simulação não mede precisão em campo. Para testar a leitura de arquivos Zarr, instale as dependências opcionais em ambiente virtual de Python 3.12.

```
npm install
npx playwright install chromium
python3 build.py
npm test
python3 -m pip install -r lab/requirements.txt -r lab/direct/requirements.txt h5py==3.16.0
python3 -m unittest discover -s lab -t .
```

## Como atualizar o site

Altere a versão no metadado de `src/template.html` e no `package.json`, incremente a versão de cache em `src/sw.js`, rode a suíte e publique os fontes e a pasta `docs/` gerada em `main`. Verifique o número da versão no site e o novo service worker.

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
- **Fora das estatísticas de uso.** O app exclui das contagens o endereço, as coordenadas, os pontos exatos de partida e chegada, as paradas, o horário marcado, o texto digitado e a chave do Google.

O serviço deduz do endereço de internet o país e o estado e não guarda o endereço. Só o site publicado envia; quem pede ao navegador para não ser rastreado (Global Privacy Control ou Do Not Track) começa com o envio desligado, e qualquer pessoa desliga no menu, em "Privacidade e estatísticas de uso". O servidor aceita uns 4 envios por segundo de cada pessoa, então o app manda um a cada 0,3 s.

No GoatCounter, em Settings → Data collection, vale deixar "Region" ligado para o Brasil (código `BR`), para ver o estado de quem usa, e manter desligada a coleta de visitas individuais: com ela ligada, o serviço guardaria cada envio com a hora, o navegador, o lugar e um código de sessão, e daria para ligar a rota de uma busca às demais informações da mesma pessoa.

## Instalar no celular

No Chrome do Android, use o menu para instalar. No Safari do iPhone, use Compartilhar e Adicionar à Tela de Início. Sem rede, a interface instalada pode abrir em modo de exemplo. Cópias das previsões abertas só podem reaparecer na mesma consulta, por até seis horas e com indicação da idade.

Não é preciso instalar de novo a cada versão: o app instalado é a própria página do site. Ele confere se há versão nova ao abrir e ao voltar para a tela; no menu, "Versão e atualização" mostra o número da versão e tem o botão "Procurar atualização". O número fica em `src/template.html`, na linha `<meta name="app-version">`, e deve subir a cada publicação.

## Limitações conhecidas

- A calibração das probabilidades depende de observações futuras. Eventos raros, como neblina, chuva extrema e rajadas fortes, precisam de amostras suficientes por região.
- O tipo de pista depende de como a estrada foi cadastrada no OpenStreetMap.
- O relevo vem do terreno, e não da pista. O app tira do perfil o morro por cima de um túnel e o vale por baixo de um viaduto quando o terreno sobe ou desce mais do que uma estrada conseguiria (rampa acima de 12%); um túnel longo sob morro de encosta suave ainda pode aparecer como subida, e uma ponte longa sobre um vale largo, como descida.
- A leitura da altitude nos mapas de terreno e as regras novas de serra (versão 4.5) foram testadas com terreno simulado e com um perfil real reconstruído (a Fernão Dias entre São Paulo e Varginha), não com as imagens reais do serviço.
- Visibilidade reduzida pode resultar de chuva, nevoeiro ou fumaça. Um aeroporto próximo pode ficar em outra vertente. A análise do terreno não resolve o microclima de uma estrada.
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
