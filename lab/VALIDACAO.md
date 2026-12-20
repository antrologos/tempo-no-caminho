# Onde investir na qualidade das previsões

20 de dezembro de 2026 · [Previsões recebidas antes do evento](CONTRIBUICAO.md) · [Indicadores de superfície](PONTO.md) · [Coleta imediata](IMEDIATO.md)

**Prioridade para as próximas duas horas** — medir o atraso e cobrir as falhas de emissão, acompanhar a evolução da tempestade e só então testar a contribuição de uma previsão regional. **Para os próximos dias**, conservar o WeatherNext 3 isolado como concorrente da combinação. Os resultados abaixo são de laboratório. Os usuários continuam recebendo as regras anteriores.

## O que os testes de chuva dizem

União exploratória da [quinta às 12 UTC](retrospective/AVISOS.md) e do [sábado às 06 UTC](retrospective/REGIOES.md). Os coeficientes estavam fixos antes das duas provas. A pergunta conjunta veio depois da leitura dos resultados. Em 44 rodadas de julho a novembro, 88 horas de validade diferentes, 508 estações e oito prazos de 12 a 78 horas, havia 35.411 casos válidos entre 57.552 possíveis. Cada caso corresponde a uma estação em uma hora. Em 2.339 casos choveu pelo menos 0,2 mm.

| Referência ou candidato | Corte | Detectadas | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|
| GFS com ajuste hierárquico | 30% | 368 | 632 | 1.971 | 0,054040 |
| GFS com regressão logística | 33% | 352 | 534 | 1.987 | 0,054592 |
| WeatherNext 3 | 45% | 498 | 342 | 1.841 | 0,047379 |
| GFS + WeatherNext 3 | 46% | 539 | 337 | 1.800 | 0,047011 |

A combinação evitou 295 falsos e 171 perdas em relação ao GFS hierárquico. Contra o WeatherNext 3, os ganhos líquidos foram de cinco falsos e 41 perdas. As diferenças por mil casos tiveram intervalos de 97,5% de −1,20 a +0,85 nos falsos e −2,85 a +0,30 nas perdas. Ambos admitem piora. Usamos 4.000 reamostragens pareadas de 12 blocos de 14 dias, agrupando todos os locais e prazos do ciclo. A pequena vantagem no erro quadrático médio da probabilidade (Brier) é sensível à divisão das semanas. Ao igualar a quantidade de avisos de cada ciclo e prazo à do WeatherNext 3, sobram quatro detecções líquidas. A igualdade usa o subconjunto com medições válidas, conhecido só depois do evento.

### Onde se perdem as chuvas

* A probabilidade média da combinação foi de 6,58% e a frequência observada de 6,61%. A concordância global esconde erros. Nos 3.074 casos entre 5% e 10%, a previsão média foi de 7,0% e a frequência observada, 11,4%. Entre 80% e 90%, foram 84,5% e 71,4% em apenas 98 casos.
* A 46%, houve aviso de alguma chuva em 118 das 974 ocorrências de 0,2 a menos de 0,5 mm e em 102 das 239 de pelo menos 6 mm. Este último número não mede aviso de chuva forte. A 30% foram 881 detecções e 831 falsos no conjunto inteiro, frente a 539 e 337 no corte de 46%. O corte maior foi escolhido no primeiro semestre para aproximar a quantidade de avisos de referência.
* Das 337 horas com falso aviso, 330 tinham as duas horas vizinhas observadas. Choveu em pelo menos uma delas em 144 casos, 85 só depois, 30 só antes e 29 em ambas. Isso sugere testar erro de horário. Não prova que era a mesma tempestade. Nenhum falso foi reclassificado.
* Entre horas chuvosas com as duas vizinhas medidas, houve aviso em 18 de 464 chuvas entre horas secas e em 506 de 1.838 com chuva em pelo menos uma vizinha. Este diagnóstico usa dados posteriores para identificar o tipo de episódio. O modelo não pode usá-los como preditores.

### Como decidir se o GFS acrescenta valor

O novo [placar de cinco métodos](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/wn_skill.md) passa a aceitar decisões a partir de 21/12/2026 às 00 UTC. A mesma estação, hora e medição devem servir a todas as previsões. Cada ausência tem um motivo. A probabilidade do Ponto recebe também avaliação com seu alvo próprio. Os recibos do WeatherNext 3 precisam conferir com o primeiro histórico elegível. Uma revisão em outro local do bloco pode excluir uma medição, por isso a cobertura precisa ser publicada.

A transferência para os dois apps continua em aberto. O GFS Seamless usado ao vivo pode misturar ciclos. A coleta atual de até seis horas tem duas posições iniciais que em geral ficam sem os cinco horários futuros exigidos pela combinação. Comparar em separado a versão isolada no curtíssimo prazo. Para validar o modelo histórico, o próximo ensaio precisa registrar os ciclos de origem e a disponibilidade real em +12 a +78 h, com a mesma versão de cada fonte. O Google Weather tem protocolo próprio. As simulações abertas não representam todos os modos de navegação.

## O que limita o radar

Em Canguçu, RS, uma consulta ao [RainViewer](https://www.rainviewer.com/api/weather-maps-api.html) levou cerca de 3,1 segundos até receber o manifesto, a imagem e a máscara. O mosaico tinha 2 min 49 s. Os arquivos locais de Canguçu, São Roque, Manaus, Salvador e Jaraguari tinham idades nominais de 13 a 20 minutos em consultas próximas, interpretando os nomes como UTC. O provedor não identifica a varredura usada em cada pixel. O mosaico é uma imagem de referência.

Nos 735 arquivos do [índice de Canguçu no CPTEC](https://dataserver.cptec.inpe.br/dataserver_dissm/radar/decea/cangucu/ppi/ppicz/2026/12/), a mediana entre o horário nominal e a última modificação foi 15 minutos e o percentil 95 foi 18. A modificação pode incluir reprocessamento. A amostra não identifica a primeira publicação nem a latência de todos os radares do país.

O laboratório tinha cinco emissões em 19 janelas até 22h03 UTC e nenhuma com radar quantitativo. Nas três com o produto de chuva do GOES-19, a idade mediana no fechamento era 8,1 minutos. A nova [auditoria](https://github.com/antrologos/tempo-no-caminho/blob/lab-imediato/reports/nowcast.md) separa a idade de cada produto, as emissões perdidas e os pontos sem valor. A ausência de observação continua ausente.

### Prova com um método publicado

Em 2.895 sequências do [SPOL de Ponte Nova](https://doi.org/10.7910/DVN/ZADDNQ) de 2015–2019, uma de cada dez elegíveis por ano, testamos o fluxo óptico Lucas–Kanade e a extrapolação semilagrangiana do pySTEPS 2.1.0 [3]. O índice crítico de sucesso (CSI) divide acertos pela soma de acertos, perdas e falsos. Avaliamos os mesmos pixels com eco de pelo menos 35 dBZ, sem traduzir intensidade da imagem em milímetros de chuva no chão.

| Horizonte | Última imagem fixa | Deslocamento anterior | pySTEPS | Intervalo de 95% do ganho sobre o deslocamento |
|---|---:|---:|---:|---:|
| 15 min | 0,234 | 0,350 | 0,370 | +0,014 a +0,027 |
| 30 min | 0,118 | 0,200 | 0,218 | +0,012 a +0,024 |

Usamos 2.000 reamostragens de dias e cobertura comum de 99,86% e 99,01% dos pixels. Em 15 minutos, os falsos por pixel caíram de 8.493 para 5.387 e as perdas subiram de 8.011 para 8.643. A biblioteca emitiu avisos numéricos em 902 de 2.895 sequências. Todas permaneceram no teste. O ganho no CSI persistiu no subconjunto sem avisos. Em 30 minutos a detecção caiu de 34,2% para 32,4%. A mediana de execução local foi de cerca de 15 milissegundos para os dois prazos no pequeno recorte. A avaliação cobre um radar e mede a posição dos ecos. Ainda falta uma fonte quantitativa atual, com autorização de uso automatizado e hora de captura, e validação em instrumentos independentes.

**Ampliação para as 28.926 sequências elegíveis.** A série completa inclui a amostra acima. Mantendo os parâmetros, o CSI do deslocamento anterior e do pySTEPS foi de 0,344 e 0,367 em 15 minutos e de 0,186 e 0,204 em 30 minutos. O ganho apareceu nos cinco anos. Aos 15 minutos, a proporção de ecos previstos que se confirmaram subiu de 50,4% para 60,2%, mas a proporção de ecos observados que foram detectados caiu de 52,0% para 48,4%. Nos 19.897 casos sem avisos numéricos da biblioteca o ganho de CSI persistiu. Antes de adotar o método, cabe investigar os 9.029 casos com avisos e testar se podemos manter a detecção em chuva medida no solo.

## Testes de outras variáveis

O [relatório do Ponto](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/point.md) ganhou uma comparação com a última rodada regular elegível por estação e hora do INMET. A análise do [arquivo de 19 e 20/12](https://github.com/antrologos/tempo-no-caminho/tree/ba6c6a4/data) mostra os erros absolutos médios abaixo. O máximo é a regra para o sinal de vento no Caminho aberto. A mediana é a regra para sua temperatura. O Ponto usa a série principal do Open-Meteo. A umidade aqui é estimada pela fórmula de Magnus com temperatura e orvalho do mesmo modelo. O vento medido é uma média de dez minutos.

| Variável | Pares | Principal do Ponto | Mediana de quatro | Máximo de quatro |
|---|---:|---:|---:|---:|
| Temperatura em °C | 1.157 | 1,41 | 1,26 | — |
| Ponto de orvalho em °C | 1.118 | 1,45 | 1,33 | — |
| Umidade em pontos percentuais | 1.118 | 8,27 | 6,87 | — |
| Vento em km/h | 1.156 | 4,56 | 3,72 | 5,77 |
| Rajada em km/h | 1.107 | 8,02 | 6,01 | 10,12 |

As entradas da série principal coincidiram com o ECMWF IFS em todos os pares destas cinco linhas. Essa coincidência vale para esta amostra. Em 63 rajadas de pelo menos 35 km/h, a mediana detectou 25 e gerou 40 falsos. O máximo detectou 45 e gerou 177 falsos. Separar o valor típico mostrado ao usuário do risco de rajada é uma hipótese a testar. A mediana sozinha teria deixado passar mais eventos.

Para a temperatura, ajustamos uma variante gaussiana de EMOS [8] em 602 pares conhecidos antes das 09 UTC de 20/12/2026. Nas 11 horas seguintes de 10 a 20 UTC, com 261 pares válidos de 550, o erro da distribuição (CRPS, menor é melhor) caiu de 1,012 para 0,922 °C. Em relação a uma normal sem ajuste, de 0,973 para 0,922 °C. O intervalo central de 80% cobriu 55,9% dos casos no conjunto bruto e 78,9% após o ajuste, com largura de 2,90 e 4,14 °C. Com apenas quatro valores, os quantis empíricos brutos são os extremos. O erro absoluto médio passou de 1,271 para 1,264 °C frente à mediana e piorou ao restringir a horas com maior cobertura. O teste é exploratório, distinto da faixa GFS exibida na tela.

## O que aproveitar dos centros meteorológicos

A [NASA/GMAO](https://gmao.gsfc.nasa.gov/weather-analysis-prediction/) usa assimilação para atualizar a descrição tridimensional da atmosfera antes de prever sua evolução. O [IMERG da NASA](https://gpm.nasa.gov/data/imerg) estima precipitação a cada meia hora. A versão Early leva cerca de quatro horas para ficar disponível. Usá-la como se estivesse disponível na hora observada introduziria informação futura. O [MERGE do INPE](https://ftp.cptec.inpe.br/modelos/tempo/MERGE/GPM/MERGE_READ-ME.pdf) combina medições e estimativas de satélite. É essencial saber se uma estação usada na avaliação também alimenta a análise.

O [SOS Chuva do INPE](https://satelite.cptec.inpe.br/soschuvaapp/) reúne radar, infravermelho, raios e projeções de movimento. A proposta é testar a contribuição de cada fonte separadamente. O [WRF regional de 7 km](https://dataserver.cptec.inpe.br/dataserver_modelos/wrf/ams_07km/brutos/) permitiu extrair apenas os campos de precipitação em 39 arquivos. Os inventários e campos somaram 29,6 MB em vez de baixar 7,79 GB. Entre 18 e 20/12, a diferença de acumulados consecutivos do mesmo ciclo de 00 UTC, para prazos de 9 a 20 h, gerou 977 pares em 47 estações. Excluímos 818 oportunidades sem observação aprovada e cinco diferenças negativas. Houve 15 acertos, 89 falsos e 41 perdas a 0,2 mm. As datas, os locais e a regra de aviso diferem do teste do WeatherNext 3. É uma prova retrospectiva de acesso e de leitura dos dados.

## Plano para a próxima decisão

Ordem proposta de investimento, sem mudança automática nos aplicativos.

1. **Disponibilidade antes da chuva.** Medir captura, primeira disponibilidade confirmada, fechamento do cálculo e saída ao usuário. Publicar percentis de atraso e janelas perdidas. Registrar inclusive falhas e dias secos. Testar o coletor em paralelo com um agendador acionado pela chegada do arquivo se o cron continuar perdendo janelas. Não enviar ao aplicativo dados vencidos como atuais.
2. **15, 30, 60 e 120 minutos.** Comparar persistência, deslocamento simples, fluxo óptico e combinação por escala com previsão numérica [3, 4]. Em seguida, avaliar a contribuição de infravermelho do GOES, variação da temperatura de topo de nuvem, raios e umidade para detectar o nascimento de células [1, 2, 9]. Testar cada acréscimo nos mesmos casos e retirar um sinal por vez. Confrontar os acumulados em solo em janela compatível. Para mapas, usar também a fração de área chuvosa em vizinhanças de 5, 10 e 20 km [6]. Manter o erro no ponto exato como critério independente.
3. **Chuva em horas e dias.** Comparar probabilidades, volumes e extremos separadamente. Uma opção publicada é uma distribuição gama censurada e deslocada [5], capaz de atribuir massa à ausência de chuva. Medir Brier por limiar, CRPS para a distribuição, calibração, precisão e detecção em diferentes quantidades de avisos. Medir 0,2, 2 e 6 mm em uma hora e repetir em janelas de viagem sem somar probabilidades como se fossem independentes. Previsões probabilísticas globais [7] precisam de teste local.
4. **Temperatura, orvalho, umidade e vento.** Repetir EMOS [8] com origem móvel usando somente medições conhecidas antes de cada decisão. Comparar distribuição e valor típico. Controlar altitude, altura do instrumento, vento médio versus instantâneo e duração da rajada. Para vento, testar distribuição não negativa e avaliar perdas em 35, 45 e 60 km/h. Para visibilidade, separar boletins censurados e medir eventos abaixo de 1 e 2 km.
5. **Generalização e decisão.** Priorizar mais episódios e épocas do ano, reservando estações, corredores, dias e tempestades inteiras. Avaliar litoral, serra, interior, regiões tropicais e áreas de baixa cobertura. Reservar uma janela futura única antes de ajustar e usar resultados intermediários apenas para qualidade da coleta. Planejar tamanho por reamostragem de episódios e por diferença mínima relevante, sem contar milhares de estações atingidas pela mesma frente como milhares de tempestades. Exigir vantagem também sobre o melhor modelo isolado e as regras reais de cada app, com cobertura semelhante. Para afirmar queda simultânea, os limites superiores de ambos os intervalos pareados de 97,5% devem ficar abaixo de zero contra a referência previamente escolhida. Revisar perdas em chuva forte, alertas por viagem e eventuais pioras regionais separadamente.

O ensaio automático atual mede cobertura, idades das fontes, erros de superfície e as comparações dos recibos. Os experimentos com WRF, EMOS e pySTEPS foram executados em separado. A próxima prova confirmatória e uma infraestrutura contínua de radar quantitativo ainda precisam ser implantadas.

## Publicações e aplicações

[1] Ravuri et al. (2021), [previsão generativa com radar](https://doi.org/10.1038/s41586-021-03854-z), Nature.

[2] Zhang et al. (2023), [NowcastNet para precipitação extrema](https://doi.org/10.1038/s41586-023-06184-4), Nature.

[3] Pulkkinen et al. (2019), [pySTEPS](https://doi.org/10.5194/gmd-12-4185-2019), Geoscientific Model Development.

[4] Imhoff et al. (2023), [combinação adaptativa de radar e previsão numérica por escala](https://doi.org/10.1002/qj.4461), Quarterly Journal of the Royal Meteorological Society.

[5] Scheuerer e Hamill (2015), [pós-processamento probabilístico de precipitação](https://doi.org/10.1175/MWR-D-15-0061.1), Monthly Weather Review.

[6] Roberts e Lean (2008), [verificação em diferentes escalas espaciais](https://doi.org/10.1175/2007MWR2123.1), Monthly Weather Review.

[7] Price et al., [GenCast](https://doi.org/10.1038/s41586-024-08252-9), Nature. GenCast é um modelo distinto do WeatherNext 3 testado aqui.

[8] Gneiting et al. (2005), [EMOS e estimação por CRPS](https://doi.org/10.1175/MWR2904.1), Monthly Weather Review.

[9] Rocha et al. (2026), [previsão com radar na Amazônia Oriental](https://doi.org/10.1371/journal.pone.0342097), PLOS ONE.

Observações do INMET, previsões de Open-Meteo, CPTEC/INPE e Google WeatherNext 3 from dynamical.org © 2024–2026 Google LLC, [DOI](https://doi.org/10.5281/zenodo.18777399). NOAA NWS NCEP GFS data processed by dynamical.org from NOAA Open Data Dissemination archives. Campos históricos convertidos para mm na célula mais próxima, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
