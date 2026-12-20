# Quando a chance de chuva difere do que foi medido

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T18:12:00Z
>
> **Google Weather** · 4 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1621 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T17:13:03Z em UTC. 90 instrumentos e 25 horas inteiras no calendário.

Cada par é uma previsão do modo aberto e uma medição na mesma estação e hora. O teste marca chance de pelo menos 30% e confere se caiu pelo menos 0,2 mm. O aplicativo usa regras adicionais para avisar quem está na estrada.

Em 2250 combinações possíveis, havia 2250 previsões, 1667 medições e 1667 pares válidos. A diferença entre chance média e frequência observada foi de 9,96 pontos percentuais.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Todas | 1667 | 82 | 14,88% | 4,92% | 276 | 28 | 0,0692 |
| CEMADEN | 918 | 34 | 13,68% | 3,70% | 137 | 11 | 0,0588 |
| INMET | 749 | 48 | 16,34% | 6,41% | 139 | 17 | 0,0819 |

Das 330 previsões que atingiram o corte, 54 tiveram chuva e 276 ficaram abaixo de 0,2 mm. Estes falsos se distribuíram por 52 estações e 24 horas distintas. Agrupá-los em horas consecutivas na mesma estação dá 118 sequências. Não há registro de notificações reais neste teste.

## Frequência por faixa de chance

Os percentuais da primeira coluna vêm da previsão. A coluna de frequência usa apenas as medições disponíveis. As faixas podem reunir poucas horas independentes.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zero | 339 | 1 | 0,00% | 0,29% | 0 | 1 | 0,0029 |
| Acima de 0 e abaixo de 10% | 634 | 13 | 3,86% | 2,05% | 0 | 13 | 0,0209 |
| 10% a menos de 30% | 364 | 14 | 18,07% | 3,85% | 0 | 14 | 0,0620 |
| 30% a menos de 60% | 261 | 36 | 42,23% | 13,79% | 225 | 0 | 0,2016 |
| 60% a 100% | 69 | 18 | 68,88% | 26,09% | 51 | 0 | 0,3747 |

## Poderia haver diferença de uma hora?

Usamos 990 previsões disponíveis antes do início da hora anterior, com as três medições válidas. O erro médio quadrático das chances (Brier) é menor quando a previsão fica mais perto da ocorrência. As frequências de chuva também mudam. Nenhum horário foi corrigido e uma chuva próxima não vira acerto.

| Hora observada | Ocorrências | Brier |
|---|---:|---:|
| Uma hora antes | 55 | 0,0699 |
| Hora prevista | 54 | 0,0666 |
| Uma hora depois | 46 | 0,0584 |

Entre os 142 falsos nessa amostra, em 119 também não houve chuva de pelo menos 0,2 mm nas duas horas vizinhas. Choveu só na anterior em 10, só na seguinte em 12 e em ambas em 1.

## Distância entre o local da consulta e o pluviômetro

A API devolve uma posição para cada consulta agrupada. A distância até essa posição não informa a resolução de cada modelo. As duas tabelas usam a mesma chance do aplicativo e agrupam os resultados por duas referências geográficas. As faixas podem ter climas e cobertura de medições diferentes. A distância sozinha não explica os erros.

### Modelos detalhados

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 1528 | 82 | 15,20% | 5,37% | 259 | 28 | 0,0709 |
| 5 a <10 km | 139 | 0 | 11,33% | 0,00% | 17 | 0 | 0,0502 |

### Conjuntos de cenários

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 197 | 2 | 10,02% | 1,02% | 21 | 1 | 0,0381 |
| 5 a <10 km | 442 | 40 | 17,83% | 9,05% | 78 | 15 | 0,0934 |
| 10 a <15 km | 698 | 22 | 13,44% | 3,15% | 110 | 5 | 0,0552 |
| 15 km ou mais | 330 | 18 | 16,87% | 5,45% | 67 | 7 | 0,0848 |

Os resultados são descritivos. Uma estação pode passar várias horas sob o mesmo episódio de chuva. Leituras do Cemaden são provisórias. A auditoria não altera horários, alertas ou pesos.

[Detalhes por estação, hora e região](sources.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/FONTES.md)
