# Quando a chance de chuva difere do que foi medido

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T16:48:39Z
>
> **Google Weather** · 0 pares no teste de minutos. Sem chave disponível no GitHub Actions. Nenhuma consulta nesta rodada.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1581 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T16:48:22Z em UTC. 90 instrumentos e 24 horas inteiras no calendário.

Cada par é uma previsão do modo aberto e uma medição na mesma estação e hora. O teste marca chance de pelo menos 30% e confere se caiu pelo menos 0,2 mm. O aplicativo usa regras adicionais para avisar quem está na estrada.

Em 2160 combinações possíveis, havia 2160 previsões, 1581 medições e 1581 pares válidos. A diferença entre chance média e frequência observada foi de 9,37 pontos percentuais.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Todas | 1581 | 80 | 14,43% | 5,06% | 247 | 28 | 0,0675 |
| CEMADEN | 878 | 33 | 13,54% | 3,76% | 128 | 11 | 0,0587 |
| INMET | 703 | 47 | 15,54% | 6,69% | 119 | 17 | 0,0786 |

Das 299 previsões que atingiram o corte, 52 tiveram chuva e 247 ficaram abaixo de 0,2 mm. Estes falsos se distribuíram por 51 estações e 23 horas distintas. Agrupá-los em horas consecutivas na mesma estação dá 107 sequências. Não há registro de notificações reais neste teste.

## Frequência por faixa de chance

Os percentuais da primeira coluna vêm da previsão. A coluna de frequência usa apenas as medições disponíveis. As faixas podem reunir poucas horas independentes.

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zero | 329 | 1 | 0,00% | 0,30% | 0 | 1 | 0,0030 |
| Acima de 0 e abaixo de 10% | 611 | 13 | 3,84% | 2,13% | 0 | 13 | 0,0216 |
| 10% a menos de 30% | 342 | 14 | 18,08% | 4,09% | 0 | 14 | 0,0637 |
| 30% a menos de 60% | 234 | 34 | 42,03% | 14,53% | 200 | 0 | 0,2022 |
| 60% a 100% | 65 | 18 | 68,41% | 27,69% | 47 | 0 | 0,3615 |

## Poderia haver diferença de uma hora?

Usamos 951 previsões disponíveis antes do início da hora anterior, com as três medições válidas. O erro médio quadrático das chances (Brier) é menor quando a previsão fica mais perto da ocorrência. As frequências de chuva também mudam. Nenhum horário foi corrigido e uma chuva próxima não vira acerto.

| Hora observada | Ocorrências | Brier |
|---|---:|---:|
| Uma hora antes | 53 | 0,0702 |
| Hora prevista | 53 | 0,0675 |
| Uma hora depois | 45 | 0,0586 |

Entre os 135 falsos nessa amostra, em 113 também não houve chuva de pelo menos 0,2 mm nas duas horas vizinhas. Choveu só na anterior em 10, só na seguinte em 11 e em ambas em 1.

## Distância entre o local da consulta e o pluviômetro

A API devolve uma posição para cada consulta agrupada. A distância até essa posição não informa a resolução de cada modelo. As duas tabelas usam a mesma chance do aplicativo e agrupam os resultados por duas referências geográficas. As faixas podem ter climas e cobertura de medições diferentes. A distância sozinha não explica os erros.

### Modelos detalhados

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 1449 | 80 | 14,72% | 5,52% | 231 | 28 | 0,0691 |
| 5 a <10 km | 132 | 0 | 11,21% | 0,00% | 16 | 0 | 0,0502 |

### Conjuntos de cenários

| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Menos de 5 km | 188 | 2 | 9,76% | 1,06% | 19 | 1 | 0,0380 |
| 5 a <10 km | 419 | 38 | 17,30% | 9,07% | 70 | 15 | 0,0923 |
| 10 a <15 km | 661 | 22 | 12,87% | 3,33% | 97 | 5 | 0,0523 |
| 15 km ou mais | 313 | 18 | 16,68% | 5,75% | 61 | 7 | 0,0844 |

Os resultados são descritivos. Uma estação pode passar várias horas sob o mesmo episódio de chuva. Leituras do Cemaden são provisórias. A auditoria não altera horários, alertas ou pesos.

[Detalhes por estação, hora e região](sources.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/FONTES.md)
