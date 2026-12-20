# Qualidade da previsão e dos avisos de chuva

> **Atualização de 20/12/2026.** A prova de 84 dias foi suspensa antes do início. A [comparação direta de Google Weather API e WeatherNext 3](PRODUTOS.md) passou a ser o único ensaio de previsão agendado. As conclusões abaixo se referem ao piloto anterior.

## Os avisos já estão melhores?

**Ainda não demonstramos ganho conjunto de segurança e precisão nos aplicativos.** A investigação encontrou sinais úteis para pesquisa e também alternativas que deixariam passar mais chuvas fortes. A regra pública continua a mesma. As simulações a seguir não usam dados pessoais nem representam todas as notificações reais.

### Chuva em 24 trajetos às 20h44 UTC de 20/12/2026

Reexecutamos o cálculo aberto do Caminho 5.16.2 com previsões que existiam antes de cada saída. Das 592 viagens simuladas, 367 tinham medições em todas as paradas e 494 tinham todas as previsões. A interseção foi de 317 viagens, ou 53,5%. As outras 275 continuam sem classificação. Só uma fotografia completa tinha a assinatura exata da versão atual. A reexecução e a série arquivada deram os mesmos totais. São os mesmos casos.

| Decisão antes da saída | Choveu | Não choveu | Total | Risco observado |
|---|---:|---:|---:|---:|
| Com aviso | 24 | 88 | 112 | 21,4% |
| Sem aviso | 12 | 193 | 205 | 5,9% |
| Total | 36 | 281 | 317 | 11,4% |

Em **78,6% dos avisos** não choveu nas paradas medidas. O aviso identificou 24 das 36 viagens com chuva. Em duas delas a parada sinalizada não coincidiu com a que recebeu chuva. Na prova específica de chuva forte, o corte de 30% para pelo menos 6 mm na hora não detectou nenhuma das quatro viagens com esse volume. Não se pode inferir segurança da ausência de alerta.

### O aviso ajuda a decidir?

A diferença entre 21,4% e 5,9% mostra separação de risco nesse recorte curto. Se uma ação protege a viagem inteira e custa 10% do prejuízo de pegar chuva, agir só quando houve aviso teria custado 26,8% menos que agir sempre, a melhor das duas políticas fixas. Com custo de 30%, teria custado 26,7% mais que nunca agir. São hipóteses ilustrativas. Não medimos custos pessoais ou proteção real.

### Atualização das 22h53 UTC

O [piloto ampliado](https://github.com/antrologos/tempo-no-caminho/blob/0e7c1f7/reports/journey-skill.md) inclui as viagens anteriores. Das 640 saídas, 353 tinham dados completos. Em 133 com aviso, choveu em 28 e não choveu em 105. Das 220 sem aviso, 14 tiveram chuva. O aviso específico de chuva forte continuou perdendo as quatro ocorrências.

Em 166 saídas comparáveis, a média de ECMWF, GFS e ICON reduziu os falsos de 68 para 67 e as perdas de 6 para 4. A diferença veio de um falso evitado entre Altamira e Pacajá e duas saídas consecutivas de Campo Grande para Dourados, às 14h e 15h UTC. As chuvas de 1,8 e 0,6 mm podem pertencer ao mesmo episódio. A vantagem pode desaparecer em outro dia.

[Como avaliamos as viagens](VIAGENS.md) · [Placar por viagem](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/journey-skill.md)

## O que muda ao acrescentar o GFS?

**Cortar avisos pode custar caro.** Em 151 viagens com dados também para o GFS ajustado, os falsos caíram de 42 para 4, mas as perdas passaram de 8 para 21. Todas as 21 viagens chuvosas ficariam sem sinal do candidato. Em outras 139 viagens comparáveis, dar pesos iguais aos três conjuntos reduziu os falsos de 55 para 54 e manteve quatro perdas. Nenhuma viagem completa tinha recibos confirmados do WeatherNext 3 nesse corte.

### Diagnóstico por estação e hora

No [recorte de 19 e 20 de dezembro](https://github.com/antrologos/tempo-no-caminho/blob/ba6c6a4/reports/paired.md), de 2.520 oportunidades, 1.818 tinham previsão e medição. Em 86 choveu pelo menos 0,2 mm. Para testar o ajuste congelado do GFS, exigimos as cinco horas da previsão centrada na hora-alvo. Restaram 1.390 previsões, das quais 1.126 tinham medição, em 16 horários. Em 61 choveu e nove atingiram 6 mm. O corte é de 30% para os aplicativos e as médias, e de 33% para o GFS.

| Regra | Erro Brier | Acertos | Falsos | Perdas | Fortes sem aviso |
|---|---:|---:|---:|---:|---:|
| Caminho | 0,0783 | 43 | 218 | 18 | 1 |
| Média Caminho e GFS | 0,0533 | 33 | 107 | 28 | 3 |
| Ponto | 0,1634 | 47 | 377 | 14 | 0 |
| Média Ponto e GFS | 0,0752 | 42 | 235 | 19 | 0 |
| GFS ajustado | 0,0475 | 3 | 6 | 58 | 9 |

O Brier mede o erro médio das probabilidades ao quadrado. Quanto menor, melhor. A última coluna conta horas de chuva forte sem aviso de **qualquer chuva**. A fonte do Ponto estima mais de 0,1 mm. O teste comum usa 0,2 mm.

Na média com o Caminho, o Sudeste passou de 7 para 13 perdas entre 22 chuvas. O Norte passou de 1 para 4 entre 15. No Nordeste não houve chuvas nesse recorte. A ordenação da média com o Ponto por lote, rede e hora, mantendo o número de sinais antes de consultar os instrumentos, teve 374 falsos e 10 perdas. É um diagnóstico de ordenação entre estações. A escolha de uma pessoa em um endereço específico exige outra prova.

### Previsões registradas antes das duas próximas horas

Na [rodada das 22h52 UTC](https://github.com/antrologos/tempo-no-caminho/blob/0884723/reports/near-term.md), 226 de 450 casos encerrados tinham medição. O ajuste bayesiano em teste reduziu os falsos do Caminho de 74 para 71, mantendo 7 perdas, e do Ponto de 129 para 122, mantendo 3. Os erros Brier passaram de 0,1497 para 0,1325 e de 0,3183 para 0,2615. Cada aplicativo manteve seu próprio limite de chuva.

Foram 87 estações e só cinco horários em 20/12. Em 18 casos choveu, nenhum com 6 mm. O benefício apareceu em dois horários no Caminho e quatro no Ponto. Nenhuma das decisões alteradas perdeu chuva. Os ajustes logístico e isotônico deixaram passar mais ocorrências.

## Chuva nas próximas duas horas

**A primeira restrição é obter a observação antes de tomar a decisão.** A rotina ganhou um gatilho de reserva e tenta recuperar o GLM diretamente da NOAA quando o cache de raios falha e há tempo. Em teste local chegaram os 30 segmentos, cerca de 13 MB. Na [execução publicada](https://github.com/antrologos/tempo-no-caminho/actions/runs/50690034259) faltou tempo para recuperação. Até 22h43 UTC, 7 das 21 janelas tiveram emissão, 5 com GOES, 3 com GLM e nenhuma com radar quantitativo.

### Sinais de chuva ao nível do solo

Reconstituímos os dados disponíveis 15, 30, 60 ou 120 minutos antes do início de uma hora de chuva. Mantivemos os prazos de entrega das fontes e separamos treino e prova no tempo. Cada linha mostra acertos e falsos sinais, nessa ordem. Persistência repete a última hora do pluviômetro. Dois votos exigem concordância entre pelo menos dois de pluviômetro, precipitação estimada por satélite e raios.

| Prazo | Pares | Chuvas | Persistência | GOES | Raios | Dois votos |
|---|---:|---:|---:|---:|---:|---:|
| 15 min | 366 | 11 | 5 / 8 | 5 / 1 | 4 / 1 | 5 / 1 |
| 30 min | 283 | 10 | 5 / 6 | 5 / 2 | 3 / 1 | 4 / 1 |
| 60 min | 362 | 10 | 5 / 7 | 6 / 2 | 3 / 1 | 5 / 1 |
| 120 min | 276 | 10 | 3 / 8 | 4 / 2 | 2 / 1 | 3 / 1 |

Nos quatro prazos em conjunto, apenas 156 alvos de 47 locais e quatro horários eram comuns. Choveu em cinco. Em cada prazo, dois votos acertaram três chuvas, perderam duas e deram um falso sinal. A persistência acertou três e gerou dois ou três falsos. O modelo probabilístico não alcançou 30% em nenhum caso. A amostra não sustenta troca de método.

A rotina em tempo real compara acumulados com durações compatíveis. Ainda faltaram observações municipais para provar previsões de 15 e 30 minutos em Blumenau. Não dividimos chuva horária em frações inventadas.

[Prova com os três sinais](IMMEDIATE_SKILL.md) · [Monitor de disponibilidade](https://github.com/antrologos/tempo-no-caminho/blob/lab-imediato/reports/nowcast.md)

## O radar conseguiu localizar melhor os ecos?

**Aos 15 minutos houve um ganho pequeno na célula exata. O desempenho em áreas vizinhas piorou.** A prova usa o [radar SPOL de Ponte Nova](https://doi.org/10.7910/DVN/ZADDNQ) e um limite de 35 dBZ. Cada marcação corresponde a uma célula de 4 km em um instante. Não equivale a um alerta de celular ou a uma medição em mm.

O modelo de ordenação usa uma regressão logística com 31 atributos de movimento, refletividade e vizinhança. O treino usou 2015 e 2016, a escolha do corte usou 2017, e a prova avaliou 15.621 sequências em 455 dias de 2018 e 2019. Os parâmetros foram fixados antes de rodar essa comparação. As referências desses anos já eram conhecidas.

| Antecedência e método | Acertos | Falsos | Omissões | CSI |
|---|---:|---:|---:|---:|
| 15 min · pySTEPS | 35.152 | 22.407 | 39.610 | 0,3618 |
| 15 min · nova ordenação | 35.489 | 22.070 | 39.273 | 0,3665 |
| 30 min · pySTEPS | 22.286 | 35.569 | 52.702 | 0,2016 |
| 30 min · nova ordenação | 22.594 | 35.261 | 52.394 | 0,2049 |

Com a mesma quantidade de marcações em cada emissão, cada acerto adicional elimina um falso e uma omissão. As duas reduções resultam do mesmo ganho. O índice crítico de sucesso, CSI, divide acertos pela soma de acertos, falsos e omissões.

O ganho de CSI aos 15 minutos foi 0,0047, com intervalo de 97,5% de 0,0016 a 0,0079 por reamostragem de dias. Aos 30 minutos foi 0,0034, de −0,0004 a 0,0074. O segundo intervalo inclui zero. O resultado conjunto não passou.

A semelhança espacial das frações de área com eco, medida pelo FSS, caiu nas janelas de 12 e 20 km nos dois prazos. A piora a 20 km foi 0,0076 e 0,0250. Repetimos a análise excluindo sequências com avisos numéricos. Continua faltando validar chuva no solo em outros radares. [pySTEPS](https://doi.org/10.5194/gmd-12-4185-2019) · [Método de verificação espacial](https://doi.org/10.1175/2007MWR2123.1)

## Previsão de chuva em horas e dias

**Não encontramos uma alternativa que supere de forma conclusiva a combinação estendida.** A comparação abrange 35.411 pares de estação e hora, 508 estações, 44 rodadas e 88 horários distintos de validade. Houve 2.339 chuvas de pelo menos 0,2 mm e 239 com 6 mm ou mais. Prazos de 12 a 78 horas. Trata-se de reconstrução histórica e não se pode certificar a entrega ao usuário na época.

### Duas formas de pós-processamento

O primeiro método estima separadamente a ocorrência, a passagem para chuva mais intensa e o volume com distribuição gama. O segundo estima a distribuição inteira por [regressão isotônica](https://doi.org/10.1111/rssb.12450) a partir da média do WeatherNext 3. O CRPS avalia a distribuição prevista para todos os volumes. A coluna de cauda integra o erro a partir de 6 mm, incluindo horas secas. Menor é melhor.

| Método | CRPS (mm) | Cauda (mm) | Brier 0,2 mm | Brier 6 mm |
|---|---:|---:|---:|---:|
| GFS estendido | 0,138202 | 0,036428 | 0,054592 | 0,006483 |
| WeatherNext 3 estendido | 0,126581 | 0,035656 | 0,047379 | 0,006136 |
| Combinação estendida | 0,125857 | 0,035671 | 0,047011 | 0,006122 |
| Gama | 0,126413 | 0,035700 | 0,046814 | 0,006137 |
| Isotônica | 0,126840 | 0,036532 | 0,046988 | 0,006113 |

As referências originais só forneciam probabilidades para 0,2 e 6 mm. Mantivemos as duas probabilidades e completamos as distribuições para volume e demais limites. Outra extensão pode mudar o resultado.

A gama teve diferença de CRPS de +0,000556 mm contra a combinação, com intervalo de 95% de −0,000124 a +0,001237. O erro absoluto médio caiu 0,0148 mm, porém a chuva média ficou 15,7% abaixo da observada. A reserva geográfica com 105 estações e 7.539 pares também não decidiu a favor de nenhum dos candidatos.

No [estudo dos dois erros](VALIDACAO.md), a combinação teve cinco falsos e 41 perdas a menos que o WeatherNext 3 isolado. Em igualdade de quantidade de sinais, só quatro detecções líquidas a mais. As mesmas séries não constituem uma réplica independente.

### Quanto o GFS acrescentou ao WeatherNext 3?

No contraste exploratório adicional, a combinação reduziu o CRPS em 8,9% frente ao GFS e 0,57% frente ao WeatherNext 3. Com 12 blocos de 14 dias, a diferença contra o WeatherNext 3 foi de −0,00072 mm, com faixa de 99,5% entre −0,00157 e +0,00009. A faixa inclui zero. A vantagem sobre o GFS persistiu com blocos de 7, 14 e 28 dias e na reserva geográfica. Usamos 20 mil reamostragens pareadas, cinco medidas e duas referências por recorte. Os escores já eram conhecidos.

## Temperatura, vento, umidade e orvalho

**Os ganhos mais claros no piloto ficaram na distribuição do vento e das rajadas.** O EMOS ajusta a previsão central e sua dispersão usando erros passados. O laboratório reestima os parâmetros a cada dia às 09 UTC e aceita apenas medições que já estavam disponíveis nessa hora. Os horizontes de até 6, de 6 a 24 e de 24 a 72 horas são avaliados separadamente.

### Resultado da previsão típica

Em cada variável, os três primeiros números de erro comparam a mediana dos quatro modelos abertos com o centro ajustado e o erro probabilístico bruto. A última coluna traz o erro probabilístico após o ajuste. Menor é melhor em todas as colunas de erro. Os números estão nas unidades indicadas.

| Variável | Pares | Erro da mediana | Erro ajustado | CRPS bruto | CRPS ajustado |
|---|---:|---:|---:|---:|---:|
| Temperatura, °C | 261 | 1,271 | 1,264 | 1,012 | 0,922 |
| Orvalho, °C | 255 | 1,343 | 1,493 | 1,079 | 1,087 |
| Umidade, pontos percentuais | 255 | 6,250 | 6,596 | 4,895 | 4,765 |
| Vento, km/h | 261 | 3,875 | 3,342 | 3,132 | 2,357 |
| Rajada, km/h | 258 | 5,358 | 4,854 | 4,101 | 3,546 |

A temperatura ajustada cobriu 78,9% das observações na faixa nominal de 80%. A largura cresceu de 2,90 para 4,14 °C. Os 261 pares correspondem a 550 oportunidades com ajuste e 2.000 no calendário completo. Faltavam dados para treinar nas primeiras horas. O ensaio central cobre no máximo 11 horários de um dia.

### O que acontece nos extremos

Nas rajadas de pelo menos 35 km/h, o maior valor dos quatro modelos acertou 4 ocorrências, produziu 67 falsos avisos e perdeu 3. Com EMOS e corte de 30%, foram 0 acertos, 9 falsos e 7 perdas. Não houve rajadas medidas de 45 km/h ou mais na interseção. A comparação não permite declarar desempenho nessas intensidades.

[Calibração e cortes de treino](EMOS.md) · [EMOS e CRPS](https://doi.org/10.1175/MWR2904.1) · [Resultados atualizados](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/surface-emos.md)

Na [atualização das 22h53 UTC](https://github.com/antrologos/tempo-no-caminho/blob/0e7c1f7/reports/surface-emos.md), o erro típico do vento caiu de 3,935 para 3,527 km/h em 359 pares. A temperatura passou de 1,449 para 1,422 °C. A umidade e o ponto de orvalho continuaram piores que a mediana. Das 17 rajadas de pelo menos 35 km/h, o EMOS sinalizou 2 e perdeu 15. A atualização inclui o piloto.

## Critérios para mudar a previsão

**Alinhamento parcial às boas práticas.** Usamos o [guia de verificação do grupo WWRP/WGNE](https://jwgfvr.github.io/forecastverification/) para separar calibração, discriminação, acerto de ocorrência, qualidade espacial e utilidade. Não há certificação externa. O laboratório ainda depende da chegada dos dados, da cobertura dos instrumentos e de repetir os testes fora do verão brasileiro.

### O que está protegido

- **Temporalidade.** Os métodos recebem somente observações que podiam conhecer no corte. Para o WeatherNext 3, a prova futura exige correspondência entre o recibo antecipado e o primeiro arquivo histórico elegível. Revisões de um dos dez locais excluem o bloco. Isso pode privilegiar condições estáveis. O laboratório conta as exclusões.
- **Comparabilidade.** Previsões enfrentam a mesma medição nas mesmas estações ou viagens. As ausências permanecem no controle de cobertura. Diferentes antecipações da mesma chuva não viram tempestades independentes.
- **Incerteza.** A [prova registrada](PROVA_CONJUNTA.md) reserva 84 dias, de 21/12/2026 a 14/03/2027, e fecha em 22/03/2027 às 00 UTC. O prazo foi uma escolha de projeto. Há 181.440 posições de estação e hora no calendário completo. Os pisos de cobertura não garantem poder estatístico.
- **Decisão.** De duas a seis horas, a combinação enfrenta os dois aplicativos e o WeatherNext 3. Os seis contrastes de falsos e perdas têm correção de multiplicidade e duas reamostragens por blocos. Ganho em probabilidade, chuva forte e estabilidade por região são verificações adicionais. Até duas horas, avaliamos o WeatherNext 3 separadamente. Uma conclusão favorável exige nova validação e revisão humana.

### O que continua sem resposta

Uma estação pode perder uma pancada na estrada. Ainda é necessário validar radar quantitativo em tempo real contra instrumentos independentes, verificar cobertura em outros climas e estudar a decisão em trajetos reais. O [Google Weather](https://github.com/antrologos/tempo-no-caminho/blob/ba6c6a4/reports/external.md) teve quatro comparações por minuto, todas secas, no acervo inicial. Uma observação de aeroporto em um minuto não equivale ao acumulado horário.

Às 22h53 UTC, os [quatro primeiros blocos vencidos](https://github.com/antrologos/tempo-no-caminho/blob/0e7c1f7/reports/wn_skill.md) do WeatherNext 3 divergiram do arquivo posterior. Havia 56 pendentes. Nenhuma viagem pôde validar a combinação com essa fonte. Se a cobertura continuar baixa, a prova terminará inconclusiva.

[Dados do estudo inicial](https://github.com/antrologos/tempo-no-caminho/tree/ba6c6a4) · [Rotinas automáticas](https://github.com/antrologos/tempo-no-caminho/commit/d33a0ef) · [Protocolo original](https://github.com/antrologos/tempo-no-caminho/commit/10098eb)
