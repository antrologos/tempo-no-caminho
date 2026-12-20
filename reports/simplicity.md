# Chuva por hora · modelos e atualizações

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T18:15:12Z
>
> **Google Weather** · 4 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1621 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T18:14:34Z. Foram 1726 pares de estação e hora com medição. Ensaio exploratório com as fontes abertas. Os avisos simulados usam chance de pelo menos 30%. Brier menor indica erro menor.

## O que muda ao atualizar?

A primeira e a última rodada precisam ter chances dos dois aplicativos nos mesmos locais e horas. Aqui usamos chuva de pelo menos 0,2 mm para ambos os aplicativos. A comparação usa a chance original do Ponto sem ajuste.

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · primeira | 791 | 0,07413 | 11 | 136 | 13 | 631 |
| Caminho · última | 791 | 0,05993 | 14 | 132 | 10 | 635 |
| Ponto · primeira | 791 | 0,12570 | 13 | 251 | 11 | 516 |
| Ponto · última | 791 | 0,11551 | 13 | 209 | 11 | 558 |

24 ocorrências em 87 instrumentos e 12 horários distintos. Em 791 pares também mudou a assinatura do código do Caminho. Só 0 pares mantiveram a mesma assinatura. Não podemos atribuir toda diferença à chegada de dados mais recentes.

Antecedência mediana de 17,75 h na primeira rodada e de 1,95 h na última. Em 317 pares, as duas últimas rodadas ficaram a até três horas de distância. O teste não determina com que frequência consultar uma API.

## Comparação dentro de cada aplicativo

Cada tabela usa a última rodada e exige as três famílias completas. A retirada de uma família altera só a média simples dos conjuntos. O cálculo original fica intacto. Abaixo de cada tabela, a comparação entre rodadas exige duas chances do aplicativo e pode ter outra cobertura.

### Caminho · pelo menos 0,2 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1056 | 0,09212 | 46 | 271 | 14 | 725 |
| Sempre seco | 1056 | 0,05682 | 0 | 0 | 60 | 996 |
| Média dos três | 1056 | 0,09215 | 46 | 266 | 14 | 730 |
| ECMWF | 1056 | 0,13609 | 41 | 302 | 19 | 694 |
| GFS | 1056 | 0,11867 | 47 | 239 | 13 | 757 |
| ICON | 1056 | 0,07537 | 34 | 206 | 26 | 790 |
| Média sem ECMWF | 1056 | 0,08473 | 45 | 231 | 15 | 765 |
| Média sem GFS | 1056 | 0,09374 | 41 | 254 | 19 | 742 |
| Média sem ICON | 1056 | 0,11139 | 44 | 298 | 16 | 698 |

Em 791 pares com duas chances, a última rodada removeu 39 sinais falsos e criou 35. Recuperou 4 ocorrências e perdeu 1 que a primeira já indicava.

### Caminho · pelo menos 6 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1056 | 0,01045 | 0 | 0 | 11 | 1045 |
| Sempre seco | 1056 | 0,01042 | 0 | 0 | 11 | 1045 |
| Média dos três | 1056 | 0,01045 | 0 | 0 | 11 | 1045 |
| ECMWF | 1056 | 0,01051 | 0 | 0 | 11 | 1045 |
| GFS | 1056 | 0,01042 | 0 | 0 | 11 | 1045 |
| ICON | 1056 | 0,01052 | 0 | 0 | 11 | 1045 |
| Média sem ECMWF | 1056 | 0,01044 | 0 | 0 | 11 | 1045 |
| Média sem GFS | 1056 | 0,01048 | 0 | 0 | 11 | 1045 |
| Média sem ICON | 1056 | 0,01044 | 0 | 0 | 11 | 1045 |

Em 791 pares com duas chances, a última rodada removeu 0 sinais falsos e criou 0. Recuperou 0 ocorrências e perdeu 0 que a primeira já indicava.

### Ponto · mais de 0,1 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1056 | 0,19559 | 50 | 434 | 10 | 562 |
| Sempre seco | 1056 | 0,05682 | 0 | 0 | 60 | 996 |
| Média dos três | 1056 | 0,11324 | 49 | 328 | 11 | 668 |
| ECMWF | 1056 | 0,19911 | 43 | 418 | 17 | 578 |
| GFS | 1056 | 0,14430 | 48 | 292 | 12 | 704 |
| ICON | 1056 | 0,07537 | 34 | 206 | 26 | 790 |
| Média sem ECMWF | 1056 | 0,09429 | 48 | 267 | 12 | 729 |
| Média sem GFS | 1056 | 0,11580 | 45 | 332 | 15 | 664 |
| Média sem ICON | 1056 | 0,14939 | 50 | 376 | 10 | 620 |

Em 791 pares com duas chances, a última rodada removeu 62 sinais falsos e criou 20. Recuperou 0 ocorrências e perdeu 0 que a primeira já indicava.

Horas e estações próximas podem representar a mesma tempestade. Os resultados não autorizam alterar a previsão. Os dados do Cemaden são provisórios.

[Detalhes por rodada](simplicity.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/SIMPLICIDADE.md)
