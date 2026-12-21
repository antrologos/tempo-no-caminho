# Chuva por hora · modelos e atualizações

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-21T00:12:00Z
>
> **Google Weather** · 9 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 54 blocos de dez locais pendentes e 1945 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T22:52:41Z. Foram 1992 pares de estação e hora com medição. Ensaio exploratório com as fontes abertas. Os avisos simulados usam chance de pelo menos 30%. Brier menor indica erro menor.

## O que muda ao atualizar?

A primeira e a última rodada precisam ter chances dos dois aplicativos nos mesmos locais e horas. Aqui usamos chuva de pelo menos 0,2 mm para ambos os aplicativos. A comparação usa a chance original do Ponto sem ajuste.

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · primeira | 1057 | 0,08935 | 25 | 222 | 18 | 792 |
| Caminho · última | 1057 | 0,08090 | 26 | 220 | 17 | 794 |
| Ponto · primeira | 1057 | 0,17364 | 31 | 420 | 12 | 594 |
| Ponto · última | 1057 | 0,16413 | 29 | 359 | 14 | 655 |

43 ocorrências em 87 instrumentos e 17 horários distintos. Em 1057 pares também mudou a assinatura do código do Caminho. Só 0 pares mantiveram a mesma assinatura. Não podemos atribuir toda diferença à chegada de dados mais recentes.

Antecedência mediana de 17,95 h na primeira rodada e de 2,60 h na última. Em 357 pares, as duas últimas rodadas ficaram a até três horas de distância. O teste não determina com que frequência consultar uma API.

## Comparação dentro de cada aplicativo

Cada tabela usa a última rodada e exige as três famílias completas. A retirada de uma família altera só a média simples dos conjuntos. O cálculo original fica intacto. Abaixo de cada tabela, a comparação entre rodadas exige duas chances do aplicativo e pode ter outra cobertura.

### Caminho · pelo menos 0,2 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1242 | 0,10429 | 55 | 353 | 16 | 818 |
| Sempre seco | 1242 | 0,05717 | 0 | 0 | 71 | 1171 |
| Média dos três | 1242 | 0,10374 | 56 | 346 | 15 | 825 |
| ECMWF | 1242 | 0,15322 | 50 | 384 | 21 | 787 |
| GFS | 1242 | 0,13431 | 57 | 309 | 14 | 862 |
| ICON | 1242 | 0,08366 | 40 | 267 | 31 | 904 |
| Média sem ECMWF | 1242 | 0,09479 | 55 | 302 | 16 | 869 |
| Média sem GFS | 1242 | 0,10539 | 50 | 330 | 21 | 841 |
| Média sem ICON | 1242 | 0,12604 | 54 | 384 | 17 | 787 |

Em 1057 pares com duas chances, a última rodada removeu 49 sinais falsos e criou 47. Recuperou 4 ocorrências e perdeu 3 que a primeira já indicava.

### Caminho · pelo menos 6 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1242 | 0,00890 | 0 | 0 | 11 | 1231 |
| Sempre seco | 1242 | 0,00886 | 0 | 0 | 11 | 1231 |
| Média dos três | 1242 | 0,00890 | 0 | 0 | 11 | 1231 |
| ECMWF | 1242 | 0,00894 | 0 | 0 | 11 | 1231 |
| GFS | 1242 | 0,00886 | 0 | 0 | 11 | 1231 |
| ICON | 1242 | 0,00911 | 0 | 0 | 11 | 1231 |
| Média sem ECMWF | 1242 | 0,00892 | 0 | 0 | 11 | 1231 |
| Média sem GFS | 1242 | 0,00895 | 0 | 0 | 11 | 1231 |
| Média sem ICON | 1242 | 0,00888 | 0 | 0 | 11 | 1231 |

Em 1057 pares com duas chances, a última rodada removeu 0 sinais falsos e criou 0. Recuperou 0 ocorrências e perdeu 0 que a primeira já indicava.

### Ponto · mais de 0,1 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1242 | 0,22370 | 61 | 559 | 10 | 612 |
| Sempre seco | 1242 | 0,05717 | 0 | 0 | 71 | 1171 |
| Média dos três | 1242 | 0,12592 | 59 | 420 | 12 | 751 |
| ECMWF | 1242 | 0,21966 | 53 | 531 | 18 | 640 |
| GFS | 1242 | 0,16111 | 58 | 370 | 13 | 801 |
| ICON | 1242 | 0,08366 | 40 | 267 | 31 | 904 |
| Média sem ECMWF | 1242 | 0,10477 | 58 | 344 | 13 | 827 |
| Média sem GFS | 1242 | 0,12856 | 55 | 422 | 16 | 749 |
| Média sem ICON | 1242 | 0,16611 | 61 | 480 | 10 | 691 |

Em 1057 pares com duas chances, a última rodada removeu 91 sinais falsos e criou 30. Recuperou 0 ocorrências e perdeu 2 que a primeira já indicava.

Horas e estações próximas podem representar a mesma tempestade. Os resultados não autorizam alterar a previsão. Os dados do Cemaden são provisórios.

[Detalhes por rodada](simplicity.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/SIMPLICIDADE.md)
