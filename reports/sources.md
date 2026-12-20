# Quando a chance de chuva difere do que foi medido

De 2026-12-19T16:00:00Z até 2026-12-20T14:44:54Z em UTC. 90 instrumentos e 22 horas inteiras no calendário.

Cada par é uma previsão do modo aberto e uma medição na mesma estação e hora. O teste marca chance de pelo menos 30% e confere se caiu pelo menos 0,2 mm. O aplicativo usa regras adicionais para avisar quem está na estrada.

Em 1980 combinações possíveis, havia 1980 previsões, 1456 medições e 1456 pares válidos. A diferença entre chance média e frequência observada foi de 9,10 pontos percentuais.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Todas | 1456 | 75 | 14,25% | 5,15% | 221 | 26 | 0,0676 |
| CEMADEN | 799 | 30 | 13,43% | 3,75% | 114 | 10 | 0,0591 |
| INMET | 657 | 45 | 15,25% | 6,85% | 107 | 16 | 0,0780 |

Das 270 previsões que atingiram o corte, 49 tiveram chuva e 221 ficaram abaixo de 0,2 mm. Estes falsos se distribuíram por 51 estações e 21 horas distintas. Agrupá-los em horas consecutivas na mesma estação dá 91 sequências. Não há registro de notificações reais neste teste.

## Frequência por faixa de chance

Os percentuais da primeira coluna vêm da previsão. A coluna de frequência usa apenas as medições disponíveis. As faixas podem reunir poucas horas independentes.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zero | 312 | 1 | 0,00% | 0,32% | 0 | 1 | 0,0032 |
| Acima de 0 e abaixo de 10% | 566 | 11 | 3,81% | 1,94% | 0 | 11 | 0,0201 |
| 10% a menos de 30% | 308 | 14 | 18,18% | 4,55% | 0 | 14 | 0,0671 |
| 30% a menos de 60% | 208 | 32 | 42,02% | 15,38% | 176 | 0 | 0,2057 |
| 60% a 100% | 62 | 17 | 68,57% | 27,42% | 45 | 0 | 0,3644 |

## Poderia haver diferença de uma hora?

Usamos 911 previsões disponíveis antes do início da hora anterior, com as três medições válidas. O erro médio quadrático das chances (Brier) é menor quando a previsão fica mais perto da ocorrência. As frequências de chuva também mudam. Nenhum horário foi corrigido e uma chuva próxima não vira acerto.

| Hora observada | Ocorrências | Brier |
|---|---:|---:|
| Uma hora antes | 53 | 0,0721 |
| Hora prevista | 52 | 0,0695 |
| Uma hora depois | 43 | 0,0593 |

Entre os 131 falsos nessa amostra, em 109 também não houve chuva de pelo menos 0,2 mm nas duas horas vizinhas. Choveu só na anterior em 10, só na seguinte em 11 e em ambas em 1.

## Distância entre o local da consulta e o pluviômetro

A API devolve uma posição para cada consulta agrupada. A distância até essa posição não informa a resolução de cada modelo. As duas tabelas usam a mesma chance do aplicativo e agrupam os resultados por duas referências geográficas. As faixas podem ter climas e cobertura de medições diferentes. A distância sozinha não explica os erros.

### Modelos detalhados

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 1335 | 75 | 14,55% | 5,62% | 207 | 26 | 0,0692 |
| 5 a <10 km | 121 | 0 | 11,01% | 0,00% | 14 | 0 | 0,0500 |

### Conjuntos de cenários

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 173 | 2 | 9,63% | 1,16% | 18 | 1 | 0,0390 |
| 5 a <10 km | 387 | 33 | 16,90% | 8,53% | 63 | 13 | 0,0897 |
| 10 a <15 km | 608 | 22 | 12,73% | 3,62% | 87 | 5 | 0,0526 |
| 15 km ou mais | 288 | 18 | 16,68% | 6,25% | 53 | 7 | 0,0868 |

Os resultados são descritivos. Uma estação pode passar várias horas sob o mesmo episódio de chuva. Leituras do Cemaden são provisórias. A auditoria não altera horários, alertas ou pesos.

[Detalhes por estação, hora e região](sources.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/FONTES.md)
