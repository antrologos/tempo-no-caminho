# Chuva por hora · modelos e atualizações

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T20:44:42Z
>
> **Google Weather** · 4 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 4 blocos de dez locais pendentes e 1621 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T20:44:17Z. Foram 1818 pares de estação e hora com medição. Ensaio exploratório com as fontes abertas. Os avisos simulados usam chance de pelo menos 30%. Brier menor indica erro menor.

## O que muda ao atualizar?

A primeira e a última rodada precisam ter chances dos dois aplicativos nos mesmos locais e horas. Aqui usamos chuva de pelo menos 0,2 mm para ambos os aplicativos. A comparação usa a chance original do Ponto sem ajuste.

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · primeira | 883 | 0,08209 | 13 | 171 | 13 | 686 |
| Caminho · última | 883 | 0,07083 | 16 | 173 | 10 | 684 |
| Ponto · primeira | 883 | 0,14952 | 15 | 316 | 11 | 541 |
| Ponto · última | 883 | 0,13869 | 15 | 267 | 11 | 590 |

26 ocorrências em 87 instrumentos e 15 horários distintos. Em 883 pares também mudou a assinatura do código do Caminho. Só 0 pares mantiveram a mesma assinatura. Não podemos atribuir toda diferença à chegada de dados mais recentes.

Antecedência mediana de 17,95 h na primeira rodada e de 1,95 h na última. Em 357 pares, as duas últimas rodadas ficaram a até três horas de distância. O teste não determina com que frequência consultar uma API.

## Comparação dentro de cada aplicativo

Cada tabela usa a última rodada e exige as três famílias completas. A retirada de uma família altera só a média simples dos conjuntos. O cálculo original fica intacto. Abaixo de cada tabela, a comparação entre rodadas exige duas chances do aplicativo e pode ter outra cobertura.

### Caminho · pelo menos 0,2 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1122 | 0,09959 | 48 | 310 | 14 | 750 |
| Sempre seco | 1122 | 0,05526 | 0 | 0 | 62 | 1060 |
| Média dos três | 1122 | 0,09890 | 48 | 303 | 14 | 757 |
| ECMWF | 1122 | 0,14801 | 43 | 344 | 19 | 716 |
| GFS | 1122 | 0,12590 | 49 | 269 | 13 | 791 |
| ICON | 1122 | 0,07969 | 35 | 234 | 27 | 826 |
| Média sem ECMWF | 1122 | 0,08995 | 47 | 262 | 15 | 798 |
| Média sem GFS | 1122 | 0,10091 | 43 | 292 | 19 | 768 |
| Média sem ICON | 1122 | 0,12007 | 46 | 336 | 16 | 724 |

Em 883 pares com duas chances, a última rodada removeu 41 sinais falsos e criou 43. Recuperou 4 ocorrências e perdeu 1 que a primeira já indicava.

### Caminho · pelo menos 6 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1122 | 0,00984 | 0 | 0 | 11 | 1111 |
| Sempre seco | 1122 | 0,00980 | 0 | 0 | 11 | 1111 |
| Média dos três | 1122 | 0,00984 | 0 | 0 | 11 | 1111 |
| ECMWF | 1122 | 0,00990 | 0 | 0 | 11 | 1111 |
| GFS | 1122 | 0,00981 | 0 | 0 | 11 | 1111 |
| ICON | 1122 | 0,00995 | 0 | 0 | 11 | 1111 |
| Média sem ECMWF | 1122 | 0,00984 | 0 | 0 | 11 | 1111 |
| Média sem GFS | 1122 | 0,00988 | 0 | 0 | 11 | 1111 |
| Média sem ICON | 1122 | 0,00983 | 0 | 0 | 11 | 1111 |

Em 883 pares com duas chances, a última rodada removeu 0 sinais falsos e criou 0. Recuperou 0 ocorrências e perdeu 0 que a primeira já indicava.

### Ponto · mais de 0,1 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1122 | 0,20960 | 52 | 483 | 10 | 577 |
| Sempre seco | 1122 | 0,05526 | 0 | 0 | 62 | 1060 |
| Média dos três | 1122 | 0,12089 | 51 | 368 | 11 | 692 |
| ECMWF | 1122 | 0,21375 | 45 | 466 | 17 | 594 |
| GFS | 1122 | 0,15225 | 50 | 325 | 12 | 735 |
| ICON | 1122 | 0,07969 | 35 | 234 | 27 | 826 |
| Média sem ECMWF | 1122 | 0,09986 | 50 | 300 | 12 | 760 |
| Média sem GFS | 1122 | 0,12391 | 47 | 375 | 15 | 685 |
| Média sem ICON | 1122 | 0,15966 | 52 | 422 | 10 | 638 |

Em 883 pares com duas chances, a última rodada removeu 76 sinais falsos e criou 27. Recuperou 0 ocorrências e perdeu 0 que a primeira já indicava.

Horas e estações próximas podem representar a mesma tempestade. Os resultados não autorizam alterar a previsão. Os dados do Cemaden são provisórios.

[Detalhes por rodada](simplicity.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/SIMPLICIDADE.md)
