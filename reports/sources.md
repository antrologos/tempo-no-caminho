# Quando a chance de chuva difere do que foi medido

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T20:44:42Z
>
> **Google Weather** · 4 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 4 blocos de dez locais pendentes e 1621 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T20:44:22Z em UTC. 90 instrumentos e 28 horas inteiras no calendário.

Cada par é uma previsão do modo aberto e uma medição na mesma estação e hora. O teste marca chance de pelo menos 30% e confere se caiu pelo menos 0,2 mm. O aplicativo usa regras adicionais para avisar quem está na estrada.

Em 2520 combinações possíveis, havia 2520 previsões, 1818 medições e 1818 pares válidos. A diferença entre chance média e frequência observada foi de 11,35 pontos percentuais.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Todas | 1818 | 86 | 16,08% | 4,73% | 343 | 28 | 0,0761 |
| CEMADEN | 1038 | 38 | 14,90% | 3,66% | 179 | 11 | 0,0649 |
| INMET | 780 | 48 | 17,65% | 6,15% | 164 | 17 | 0,0910 |

Das 401 previsões que atingiram o corte, 58 tiveram chuva e 343 ficaram abaixo de 0,2 mm. Estes falsos se distribuíram por 54 estações e 28 horas distintas. Agrupá-los em horas consecutivas na mesma estação dá 128 sequências. Não há registro de notificações reais neste teste.

## Frequência por faixa de chance

Os percentuais da primeira coluna vêm da previsão. A coluna de frequência usa apenas as medições disponíveis. As faixas podem reunir poucas horas independentes.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zero | 355 | 1 | 0,00% | 0,28% | 0 | 1 | 0,0028 |
| Acima de 0 e abaixo de 10% | 667 | 13 | 3,83% | 1,95% | 0 | 13 | 0,0200 |
| 10% a menos de 30% | 395 | 14 | 18,06% | 3,54% | 0 | 14 | 0,0599 |
| 30% a menos de 60% | 312 | 40 | 42,67% | 12,82% | 272 | 0 | 0,2032 |
| 60% a 100% | 89 | 18 | 70,08% | 20,22% | 71 | 0 | 0,4163 |

## Poderia haver diferença de uma hora?

Usamos 1136 previsões disponíveis antes do início da hora anterior, com as três medições válidas. O erro médio quadrático das chances (Brier) é menor quando a previsão fica mais perto da ocorrência. As frequências de chuva também mudam. Nenhum horário foi corrigido e uma chuva próxima não vira acerto.

| Hora observada | Ocorrências | Brier |
|---|---:|---:|
| Uma hora antes | 61 | 0,0762 |
| Hora prevista | 59 | 0,0732 |
| Uma hora depois | 50 | 0,0660 |

Entre os 197 falsos nessa amostra, em 171 também não houve chuva de pelo menos 0,2 mm nas duas horas vizinhas. Choveu só na anterior em 12, só na seguinte em 12 e em ambas em 2.

## Distância entre o local da consulta e o pluviômetro

A API devolve uma posição para cada consulta agrupada. A distância até essa posição não informa a resolução de cada modelo. As duas tabelas usam a mesma chance do aplicativo e agrupam os resultados por duas referências geográficas. As faixas podem ter climas e cobertura de medições diferentes. A distância sozinha não explica os erros.

### Modelos detalhados

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 1666 | 86 | 16,40% | 5,16% | 323 | 28 | 0,0777 |
| 5 a <10 km | 152 | 0 | 12,57% | 0,00% | 20 | 0 | 0,0589 |

### Conjuntos de cenários

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 215 | 2 | 10,72% | 0,93% | 26 | 1 | 0,0391 |
| 5 a <10 km | 486 | 44 | 19,90% | 9,05% | 105 | 15 | 0,1047 |
| 10 a <15 km | 756 | 22 | 14,20% | 2,91% | 128 | 5 | 0,0599 |
| 15 km ou mais | 361 | 18 | 18,08% | 4,99% | 84 | 7 | 0,0938 |

Os resultados são descritivos. Uma estação pode passar várias horas sob o mesmo episódio de chuva. Leituras do Cemaden são provisórias. A auditoria não altera horários, alertas ou pesos.

[Detalhes por estação, hora e região](sources.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/FONTES.md)
