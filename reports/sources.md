# Quando a chance de chuva difere do que foi medido

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-21T00:12:00Z
>
> **Google Weather** · 9 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 54 blocos de dez locais pendentes e 1945 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T22:52:51Z em UTC. 90 instrumentos e 30 horas inteiras no calendário.

Cada par é uma previsão do modo aberto e uma medição na mesma estação e hora. O teste marca chance de pelo menos 30% e confere se caiu pelo menos 0,2 mm. O aplicativo usa regras adicionais para avisar quem está na estrada.

Em 2700 combinações possíveis, havia 2700 previsões, 1992 medições e 1992 pares válidos. A diferença entre chance média e frequência observada foi de 11,59 pontos percentuais.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Todas | 1992 | 103 | 16,76% | 5,17% | 390 | 35 | 0,0810 |
| CEMADEN | 1118 | 44 | 15,45% | 3,94% | 201 | 13 | 0,0691 |
| INMET | 874 | 59 | 18,44% | 6,75% | 189 | 22 | 0,0962 |

Das 458 previsões que atingiram o corte, 68 tiveram chuva e 390 ficaram abaixo de 0,2 mm. Estes falsos se distribuíram por 56 estações e 30 horas distintas. Agrupá-los em horas consecutivas na mesma estação dá 145 sequências. Não há registro de notificações reais neste teste.

## Frequência por faixa de chance

Os percentuais da primeira coluna vêm da previsão. A coluna de frequência usa apenas as medições disponíveis. As faixas podem reunir poucas horas independentes.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zero | 398 | 1 | 0,00% | 0,25% | 0 | 1 | 0,0025 |
| Acima de 0 e abaixo de 10% | 696 | 14 | 3,91% | 2,01% | 0 | 14 | 0,0207 |
| 10% a menos de 30% | 440 | 20 | 18,19% | 4,55% | 0 | 20 | 0,0651 |
| 30% a menos de 60% | 348 | 45 | 42,62% | 12,93% | 303 | 0 | 0,2032 |
| 60% a 100% | 110 | 23 | 71,17% | 20,91% | 87 | 0 | 0,4243 |

## Poderia haver diferença de uma hora?

Usamos 1184 previsões disponíveis antes do início da hora anterior, com as três medições válidas. O erro médio quadrático das chances (Brier) é menor quando a previsão fica mais perto da ocorrência. As frequências de chuva também mudam. Nenhum horário foi corrigido e uma chuva próxima não vira acerto.

| Hora observada | Ocorrências | Brier |
|---|---:|---:|
| Uma hora antes | 62 | 0,0808 |
| Hora prevista | 63 | 0,0770 |
| Uma hora depois | 52 | 0,0712 |

Entre os 215 falsos nessa amostra, em 188 também não houve chuva de pelo menos 0,2 mm nas duas horas vizinhas. Choveu só na anterior em 12, só na seguinte em 13 e em ambas em 2.

## Distância entre o local da consulta e o pluviômetro

A API devolve uma posição para cada consulta agrupada. A distância até essa posição não informa a resolução de cada modelo. As duas tabelas usam a mesma chance do aplicativo e agrupam os resultados por duas referências geográficas. As faixas podem ter climas e cobertura de medições diferentes. A distância sozinha não explica os erros.

### Modelos detalhados

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 1826 | 103 | 17,05% | 5,64% | 367 | 35 | 0,0825 |
| 5 a <10 km | 166 | 0 | 13,52% | 0,00% | 23 | 0 | 0,0650 |

### Conjuntos de cenários

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 235 | 3 | 11,05% | 1,28% | 28 | 2 | 0,0416 |
| 5 a <10 km | 532 | 50 | 20,63% | 9,40% | 120 | 19 | 0,1116 |
| 10 a <15 km | 830 | 31 | 15,15% | 3,73% | 147 | 6 | 0,0660 |
| 15 km ou mais | 395 | 19 | 18,34% | 4,81% | 95 | 8 | 0,0949 |

Os resultados são descritivos. Uma estação pode passar várias horas sob o mesmo episódio de chuva. Leituras do Cemaden são provisórias. A auditoria não altera horários, alertas ou pesos.

[Detalhes por estação, hora e região](sources.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/FONTES.md)
