# EMOS de superfície

Corte exclusivo em 2026-12-20T22:53:37Z.
Ensaio exploratório nacional com previsões abertas e INMET. Sem alteração nos aplicativos.
A cada dia, o ajuste usa somente dados anteriores às 09h UTC. As janelas recentes ainda recebem medições.

## Previsão típica

O erro médio absoluto (MAE) mede o desvio do valor central. O CRPS mede a distribuição inteira. Nos dois casos, menor é melhor. Cada linha compara os mesmos pares.

| Variável | Pares / oportunidades com ajuste | Pares / todas as oportunidades | MAE best_match / mediana / EMOS | CRPS bruto / normal sem ajuste / EMOS | Cobertura / largura EMOS | Amostra |
|---|---:|---:|---:|---:|---:|---|
| Temperatura (°C) | 359 / 650 | 359 / 2100 | 1,666 / 1,449 / 1,422 | 1,135 / 1,090 / 1,038 | 73,8% / 4,22 | limitada |
| Ponto de orvalho (°C) | 351 / 650 | 351 / 2100 | 1,561 / 1,453 / 1,510 | 1,165 / 1,107 / 1,100 | 73,2% / 4,17 | limitada |
| Umidade (p.p.) | 351 / 650 | 351 / 2100 | 8,703 / 7,037 / 7,144 | 5,507 / 5,268 / 5,146 | 80,3% / 23,71 | limitada |
| Vento (km/h) | 359 / 650 | 359 / 2100 | 4,443 / 3,935 / 3,527 | 3,187 / 3,037 / 2,477 | 83,6% / 10,84 | limitada |
| Rajada (km/h) | 356 / 600 | 356 / 2050 | 8,103 / 6,102 / 5,703 | 4,806 / 4,506 / 4,200 | 85,4% / 19,36 | limitada |

A cobertura almejada é 80%. A faixa bruta dos quatro membros coincide com o mínimo e o máximo. Essa faixa discreta tem resolução limitada. A umidade prevista usa Magnus. O vento de grade é comparado à média observada de dez minutos, com diferença de suporte temporal.

## Extremos

Acertos / falsos avisos / perdas em simulação. A regra probabilística sinaliza a partir de 30%. Os controles pontuais usam o limiar físico. O envelope usa o mínimo para baixa umidade e o máximo para os demais eventos.

| Variável | Evento | best_match | Mediana | Envelope | EMOS | Amostra |
|---|---:|---:|---:|---:|---:|---|
| Temperatura (°C) | ≥35 | 16 / 7 / 6 | 14 / 3 / 8 | 21 / 23 / 1 | 21 / 23 / 1 | limitada |
| Ponto de orvalho (°C) | ≥24 | 30 / 19 / 16 | 27 / 19 / 19 | 42 / 36 / 4 | 17 / 9 / 29 | limitada |
| Umidade (%) | ≤30 | 13 / 8 / 3 | 12 / 5 / 4 | 15 / 17 / 1 | 16 / 12 / 0 | limitada |
| Vento (km/h) | ≥35 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | limitada |
| Rajada (km/h) | ≥35 | 6 / 52 / 11 | 2 / 18 / 15 | 7 / 81 / 10 | 2 / 9 / 15 | limitada |
| Rajada (km/h) | ≥45 | 0 / 9 / 3 | 0 / 0 / 3 | 0 / 16 / 3 | 0 / 0 / 3 | limitada |
| Rajada (km/h) | ≥60 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 2 / 0 | 0 / 0 / 0 | limitada |

## Avaliações independentes por antecedência

Cada faixa seleciona a última decisão disponível dentro dela e treina um ajuste próprio. As faixas podem repetir a mesma hora e não são somadas ao placar acima. A suficiência usa todas as oportunidades, inclusive o período inicial sem treino.

| Faixa | Variável | Pares / oportunidades com ajuste | Pares / todas | CRPS bruto / EMOS |
|---|---|---:|---:|---:|
| 0-6h | Temperatura (°C) | 359 / 650 | 359 / 1800 | 1,135 / 1,036 |
| 0-6h | Ponto de orvalho (°C) | 351 / 650 | 351 / 1800 | 1,165 / 1,095 |
| 0-6h | Umidade (p.p.) | 351 / 650 | 351 / 1800 | 5,507 / 5,143 |
| 0-6h | Vento (km/h) | 359 / 650 | 359 / 1800 | 3,187 / 2,480 |
| 0-6h | Rajada (km/h) | 356 / 600 | 356 / 1750 | 4,806 / 4,203 |
| 6-24h | Temperatura (°C) | 199 / 350 | 199 / 1800 | 1,239 / 1,142 |
| 6-24h | Ponto de orvalho (°C) | 195 / 350 | 195 / 1800 | 1,312 / 1,199 |
| 6-24h | Umidade (p.p.) | 195 / 350 | 195 / 1800 | 6,371 / 5,565 |
| 6-24h | Vento (km/h) | 199 / 350 | 199 / 1800 | 3,175 / 2,525 |
| 6-24h | Rajada (km/h) | 151 / 300 | 151 / 1700 | 5,726 / 4,907 |
| 24h+ | Temperatura (°C) | 0 / 0 | 0 / 0 | — |
| 24h+ | Ponto de orvalho (°C) | 0 / 0 | 0 / 0 | — |
| 24h+ | Umidade (p.p.) | 0 / 0 | 0 / 0 | — |
| 24h+ | Vento (km/h) | 0 / 0 | 0 / 0 | — |
| 24h+ | Rajada (km/h) | 0 / 0 | 0 / 0 | — |

Os alertas reais do aparelho dependem de outras regras. Consulte [o JSON](surface-emos.json) para denominadores, lacunas, controles e regiões. Nenhum resultado autoriza promoção automática.
