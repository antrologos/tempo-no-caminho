# Google Weather e WeatherNext 3

Corte em 2026-12-21T00:12:00Z (UTC). Acompanhamento separado do ajuste estatístico.

| Produto e teste | Casos pontuados | O que podemos verificar |
|---|---:|---|
| Google Weather · minutos | 9 | Comparação com boletins de aeroportos concluída. |
| WeatherNext 3 · consulta antecipada | 0 | Volume conferido após a hora. 54 blocos aguardando o fim do prazo. |
| WeatherNext 3 · histórico | 1945 | Volume recuperado depois da hora. Emissão desconhecida. |

Cada linha tem um alvo próprio. Um mesmo ponto pode aparecer nos dois ensaios de volume. Os totais não se somam. Não há vencedor declarado.

## Google Weather · precipitação no horário do boletim

Comparação com boletins de aeroportos concluída.

Este teste usa a Weather API por minuto em cinco aeroportos. O METAR indica se havia precipitação no local na hora nominal. A observação pode ser anterior em até 15 minutos. A previsão fecha pelo menos 20 minutos antes da hora nominal.

Em até 30 dias, 2 janelas reservadas, 10 consultas registradas, 10 previsões classificáveis e 9 comparações pontuadas. Só pontuamos rodadas com pelo menos dois pares. Falta de dados fica fora da conta.

Detecções 1 · falsos 0 · perdas 0 · secos corretos 8.

Este resultado não mede o volume acumulado na hora ou a previsão que aparece na tela do celular. Não há classificação conjunta com o ensaio horário.

### Disponibilidade da previsão por minuto

Cada horizonte começa no recebimento da resposta de cada aeroporto. Um segmento válido pode indicar chuva ou tempo seco. Esta tabela mede cobertura, independentemente dos boletins METAR. As tentativas sem resposta contam no total. Rodadas anteriores ao início da medição ficam de fora.

| Horizonte | Segmentos válidos / tentativas | Disponibilidade |
|---|---:|---:|
| +15 min | 5 / 5 | 100,0% |
| +30 min | 5 / 5 | 100,0% |
| +60 min | 5 / 5 | 100,0% |
| +120 min | 5 / 5 | 100,0% |

Includes data from Google Maps. NOAA/AWC, METAR.

## WeatherNext 3 · recibos de consultas antecipadas

O laboratório guarda assinaturas dos blocos futuros e confere cada uma com o histórico público posterior. O relógio do coletor registra quando a consulta foi gravada. Ele não comprova a hora de publicação pelo fornecedor nem a publicação prévia do recibo no GitHub.

Há 60 recibos de dez estações por hora, com 54 pendentes. Faltou recibo em 0 tentativas. Dos 6 recibos com prazo vencido, 0 coincidiram por inteiro, 4 divergiram, 0 tinham retorno incompleto e 2 ficaram sem histórico.

A coleta em grupos de dez locais registrou respostas recuperadas na segunda tentativa (1) e falhas finais (0, incluindo 0 após repetição). As falhas sem resposta ficam fora da contagem de recibos por hora.

Entre os blocos sem histórico, há 2 à espera de que o painel alcance a hora avaliada, 0 em horários já alcançados pelo painel e 0 fora da janela regular de 24 h. A verificação pode começar uma hora após o fim do intervalo. A coleta nacional tem rodadas de seis em seis horas, sujeitas à cota disponível.

Usamos a primeira resposta histórica recebida ao menos uma hora após o fim do intervalo. O Caminho e o Ponto usam a última rodada do mesmo painel a até 30 minutos do recibo, arquivada antes do início da hora. **Há forte risco de viés** ao reter apenas blocos inalterados. Uma mudança em qualquer estação elimina o bloco inteiro. Este ensaio fica separado da comparação retrospectiva e não seleciona o modelo do aplicativo.

Dos 60 horários de estação com prazo vencido, 16 tinham medição e 0 entraram na comparação (0,0%). Ficaram de fora 2 chuvas observadas, incluindo 0 fortes.

Ainda sem pares confirmados com medição e os dois aplicativos.

## WeatherNext 3 · comparação retrospectiva de chuva

Comparamos volumes em milímetros para os mesmos pontos e intervalos de uma hora. Os dois aplicativos usam registros abertos anteriores à hora avaliada. O WeatherNext 3 veio do histórico do Open-Meteo pelo menos uma hora após o fim do intervalo. A emissão é desconhecida. Este teste não demonstra desempenho futuro.

De 2880 combinações de estação e hora, 2880 tinham previsão arquivada a tempo e 1992 dessas tinham medição válida. Faltou o P50 em 47 dessas medições. Os volumes do Caminho, do Ponto e o P50 permitem comparar **1945** casos (67,5% do calendário) em 87 estações e 29 horas distintas. O Cemaden fornece leituras provisórias. O arquivo GHCNh pode complementar o INMET.

Nos pares comuns houve 99 ocorrências de pelo menos 0,2 mm, das quais 13 atingiram 6 mm. O P50 é o volume mediano. Aplicamos os mesmos limites aos volumes, sem converter percentis em chances. Um falso sinal excede ou iguala o limite sem ocorrência medida. Uma perda é uma ocorrência medida sem sinal no volume.

| Fonte | Erro absoluto médio (mm) | Falsos ≥ 0,2 | Perdas ≥ 0,2 | Falsos ≥ 6 | Perdas ≥ 6 |
|---|---:|---:|---:|---:|---:|
| Caminho aberto · mediana | 0,193 | 184 | 68 | 0 | 13 |
| Ponto aberto · best_match | 0,293 | 330 | 61 | 4 | 12 |
| WeatherNext 3 · mediana (P50) | 0,175 | 131 | 58 | 0 | 13 |
| WeatherNext 3 · média | 0,240 | 369 | 31 | 0 | 13 |

Prever sempre zero daria erro médio absoluto de 0,139 mm e perderia todas as 99 chuvas. Julgar apenas pelo erro médio pode favorecer uma previsão seca quando chove em poucas horas. Os sinais da tabela usam só os volumes. Os aplicativos também consideram outros dados ao emitir alertas.


[Contribuição adicional do WeatherNext 3](wn_skill.md) · [Painel e som em viagem](live_replay.md) · [Curto prazo](nowcast.md) · [Chuva intensa](storm.md) · [Calibração](calibration.md)

[Como reproduzir e ativar o Google](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/EXTERNAS.md) · [Arquivo de resultados](external.json) · [Ensaio aberto de curto prazo](near-term.md)

Cemaden e NOAA. INMET. Open-Meteo (https://open-meteo.com/), horários alinhados e erros agregados. Dados históricos sob CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Google DeepMind WeatherNext 3 via Open-Meteo. © 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.
