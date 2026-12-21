# Quando a chuva supera a previsão

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-21T00:12:00Z
>
> **Google Weather** · 9 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 54 blocos de dez locais pendentes e 1945 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T22:52:29Z. Horários em UTC. Pares com medição em 87 instrumentos e 30 horas distintas.

Uma única previsão por estação e hora, registrada antes do início do intervalo. Aviso experimental a partir de 30%. As regras completas do celular podem produzir avisos diferentes.

Das 2700 combinações de estação e hora do calendário, 2700 tinham previsão de chuva e 2700 tinham previsão do risco de pelo menos 6 mm. Este teste aceita atualizações até o início de cada hora, inclusive depois da partida simulada. Ele não mede disponibilidade no celular.

| Chuva em 1 h | Pares válidos | Acertos com chuva | Perdas | Falsos avisos | Previsões de zero com medição | Ocorrências entre esses zeros |
|---|---:|---:|---:|---:|---:|---:|
| ≥ 0,2 mm | 1992 | 68 | 35 | 390 | 398 | 1 |
| ≥ 6 mm | 1992 | 0 | 13 | 0 | 1871 | 12 |

Zero significa que o cálculo não atribuiu peso a cenários que atingissem o limiar. Ainda pode chover mais do que todos os cenários indicam.

Horas medidas sem registro antecipado elegível · 0, das quais 0 com pelo menos 6 mm. Com registro elegível e sem chance calculada para esse volume, houve 0 ocorrências. Essas lacunas ficam fora das perdas.

## E se qualquer chance acima de zero gerasse aviso?

Simulação exploratória com os mesmos pares. Se nenhum cenário atinge o limiar, reduzir o corte da chance ainda deixa passar a ocorrência.

| Chuva | Avisos adicionais corretos | Falsos avisos adicionais | Perdas que restariam |
|---|---:|---:|---:|
| ≥ 0,2 mm | 34 | 1102 | 1 |
| ≥ 6 mm | 1 | 120 | 12 |

## Comparação nas mesmas estações e horas

Inclui apenas pares com probabilidade do aplicativo e três conjuntos completos. Cada conjunto recebe um terço do peso na referência. Brier menor indica erro médio menor. Horas secas dominam amostras curtas.

| Chuva | Cálculo | Pares | Perdas | Falsos avisos | Brier |
|---|---|---:|---:|---:|---:|
| ≥ 0,2 mm | Aplicativo | 1242 | 16 | 353 | 0,1043 |
| ≥ 0,2 mm | Referência | 1242 | 15 | 346 | 0,1037 |
| ≥ 6 mm | Aplicativo | 1242 | 11 | 0 | 0,0089 |
| ≥ 6 mm | Referência | 1242 | 11 | 0 | 0,0089 |

## Registros mais recentes de pelo menos 6 mm em uma hora

O máximo considera os membros disponíveis das três famílias no horário indicado. A mediana considera os modelos detalhados. O aplicativo pode também usar horários vizinhos.

| Início UTC | Local | Versão | Medido | Mediana | Máximo dos conjuntos | Membros ≥ 6 mm / válidos | Chance ≥ 0,2 mm | Chance ≥ 6 mm |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 2026-12-20 14h | Ponta Porã | 5.15.0 | 41,6 | 0,10 | 4,80 | 0/122 | 67,9% | 0% |
| 2026-12-20 12h | Ponta Porã | 5.15.0 | 21,6 | 0,60 | 4,80 | 0/122 | 75,3% | 0% |
| 2026-12-20 11h | Ponta Porã | 5.14.2 | 6,2 | 0,70 | 5,90 | 0/122 | 66,0% | 0% |
| 2026-12-20 08h | Ponta Porã | 5.9.0 | 18,2 | 0,45 | 5,77 | 0/122 | 44,6% | 0% |
| 2026-12-20 07h | Altamira · Preme | 5.9.0 | 7,4 | 0,40 | 5,70 | 0/122 | 50,1% | 0% |
| 2026-12-20 06h | Altamira · Preme | 5.9.0 | 8,6 | 0,15 | 4,00 | 0/122 | 53,5% | 0% |
| 2026-12-20 05h | Altamira · Preme | 5.9.0 | 6,0 | 0,65 | 3,50 | 0/122 | 67,4% | 0% |
| 2026-12-19 21h | Canela | 5.7.1 | 6,6 | 0,05 | 2,40 | 0/122 | 15,9% | 0% |
| 2026-12-19 21h | Belo Horizonte · Pampulha | 5.7.1 | 24,8 | 0,00 | 3,73 | 0/121 | 37,2% | 1,7% |
| 2026-12-19 20h | Canela | 5.7.1 | 7,2 | 0,20 | 2,80 | 0/121 | 54,9% | 0% |
| 2026-12-19 20h | Itapira | 5.7.1 | 7,6 | 0,10 | 4,80 | 0/122 | 64,8% | 0% |
| 2026-12-19 18h | Belém · Pedreira | 5.7.1 | 11,0 | 0,45 | 4,70 | 0/122 | 82,1% | 0% |
| 2026-12-19 16h | Dourados · Centro | 5.7.1 | 12,4 | 0,30 | 3,40 | 0/122 | 37,4% | 0% |

Volumes em mm. Dados do Cemaden são provisórios. As horas podem pertencer ao mesmo episódio. Este recorte combina versões e não autoriza recalibração.

[Todos os registros e recortes por versão, antecedência, rede e região](extremes.json) · [Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/EXTREMES.md)
