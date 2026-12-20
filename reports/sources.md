# Quando a chance de chuva difere do que foi medido

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T18:15:12Z
>
> **Google Weather** · 4 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1621 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T18:14:42Z em UTC. 90 instrumentos e 26 horas inteiras no calendário.

Cada par é uma previsão do modo aberto e uma medição na mesma estação e hora. O teste marca chance de pelo menos 30% e confere se caiu pelo menos 0,2 mm. O aplicativo usa regras adicionais para avisar quem está na estrada.

Em 2340 combinações possíveis, havia 2340 previsões, 1726 medições e 1726 pares válidos. A diferença entre chance média e frequência observada foi de 10,46 pontos percentuais.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Todas | 1726 | 84 | 15,33% | 4,87% | 302 | 28 | 0,0714 |
| CEMADEN | 958 | 36 | 14,08% | 3,76% | 150 | 11 | 0,0605 |
| INMET | 768 | 48 | 16,88% | 6,25% | 152 | 17 | 0,0850 |

Das 358 previsões que atingiram o corte, 56 tiveram chuva e 302 ficaram abaixo de 0,2 mm. Estes falsos se distribuíram por 53 estações e 25 horas distintas. Agrupá-los em horas consecutivas na mesma estação dá 125 sequências. Não há registro de notificações reais neste teste.

## Frequência por faixa de chance

Os percentuais da primeira coluna vêm da previsão. A coluna de frequência usa apenas as medições disponíveis. As faixas podem reunir poucas horas independentes.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zero | 345 | 1 | 0,00% | 0,29% | 0 | 1 | 0,0029 |
| Acima de 0 e abaixo de 10% | 648 | 13 | 3,85% | 2,01% | 0 | 13 | 0,0205 |
| 10% a menos de 30% | 375 | 14 | 18,07% | 3,73% | 0 | 14 | 0,0612 |
| 30% a menos de 60% | 284 | 38 | 42,51% | 13,38% | 246 | 0 | 0,2028 |
| 60% a 100% | 74 | 18 | 69,07% | 24,32% | 56 | 0 | 0,3846 |

## Poderia haver diferença de uma hora?

Usamos 1048 previsões disponíveis antes do início da hora anterior, com as três medições válidas. O erro médio quadrático das chances (Brier) é menor quando a previsão fica mais perto da ocorrência. As frequências de chuva também mudam. Nenhum horário foi corrigido e uma chuva próxima não vira acerto.

| Hora observada | Ocorrências | Brier |
|---|---:|---:|
| Uma hora antes | 58 | 0,0712 |
| Hora prevista | 56 | 0,0682 |
| Uma hora depois | 48 | 0,0604 |

Entre os 162 falsos nessa amostra, em 137 também não houve chuva de pelo menos 0,2 mm nas duas horas vizinhas. Choveu só na anterior em 11, só na seguinte em 12 e em ambas em 2.

## Distância entre o local da consulta e o pluviômetro

A API devolve uma posição para cada consulta agrupada. A distância até essa posição não informa a resolução de cada modelo. As duas tabelas usam a mesma chance do aplicativo e agrupam os resultados por duas referências geográficas. As faixas podem ter climas e cobertura de medições diferentes. A distância sozinha não explica os erros.

### Modelos detalhados

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 1582 | 84 | 15,66% | 5,31% | 284 | 28 | 0,0731 |
| 5 a <10 km | 144 | 0 | 11,68% | 0,00% | 18 | 0 | 0,0526 |

### Conjuntos de cenários

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 203 | 2 | 10,23% | 0,99% | 23 | 1 | 0,0382 |
| 5 a <10 km | 460 | 42 | 18,63% | 9,13% | 88 | 15 | 0,0970 |
| 10 a <15 km | 721 | 22 | 13,76% | 3,05% | 118 | 5 | 0,0570 |
| 15 km ou mais | 342 | 18 | 17,23% | 5,26% | 73 | 7 | 0,0872 |

Os resultados são descritivos. Uma estação pode passar várias horas sob o mesmo episódio de chuva. Leituras do Cemaden são provisórias. A auditoria não altera horários, alertas ou pesos.

[Detalhes por estação, hora e região](sources.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/FONTES.md)
