# Chuva por hora · modelos e atualizações

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T18:12:00Z
>
> **Google Weather** · 4 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1621 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T17:12:55Z. Foram 1667 pares de estação e hora com medição. Ensaio exploratório com as fontes abertas. Os avisos simulados usam chance de pelo menos 30%. Brier menor indica erro menor.

## O que muda ao atualizar?

A primeira e a última rodada precisam ter chances dos dois aplicativos nos mesmos locais e horas. Aqui usamos chuva de pelo menos 0,2 mm para ambos os aplicativos. A comparação usa a chance original do Ponto sem ajuste.

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · primeira | 732 | 0,06722 | 9 | 110 | 13 | 600 |
| Caminho · última | 732 | 0,05383 | 12 | 106 | 10 | 604 |
| Ponto · primeira | 732 | 0,11193 | 11 | 215 | 11 | 495 |
| Ponto · última | 732 | 0,10479 | 11 | 179 | 11 | 531 |

22 ocorrências em 87 instrumentos e 11 horários distintos. Em 732 pares também mudou a assinatura do código do Caminho. Só 0 pares mantiveram a mesma assinatura. Não podemos atribuir toda diferença à chegada de dados mais recentes.

Antecedência mediana de 17,75 h na primeira rodada e de 1,95 h na última. Em 258 pares, as duas últimas rodadas ficaram a até três horas de distância. O teste não determina com que frequência consultar uma API.

## Comparação dentro de cada aplicativo

Cada tabela usa a última rodada e exige as três famílias completas. A retirada de uma família altera só a média simples dos conjuntos. O cálculo original fica intacto. Abaixo de cada tabela, a comparação entre rodadas exige duas chances do aplicativo e pode ter outra cobertura.

### Caminho · pelo menos 0,2 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1011 | 0,08887 | 45 | 246 | 14 | 706 |
| Sempre seco | 1011 | 0,05836 | 0 | 0 | 59 | 952 |
| Média dos três | 1011 | 0,08898 | 45 | 241 | 14 | 711 |
| ECMWF | 1011 | 0,13024 | 40 | 278 | 19 | 674 |
| GFS | 1011 | 0,11327 | 46 | 218 | 13 | 734 |
| ICON | 1011 | 0,07477 | 33 | 191 | 26 | 761 |
| Média sem ECMWF | 1011 | 0,08229 | 44 | 211 | 15 | 741 |
| Média sem GFS | 1011 | 0,09123 | 40 | 233 | 19 | 719 |
| Média sem ICON | 1011 | 0,10626 | 43 | 273 | 16 | 679 |

Em 732 pares com duas chances, a última rodada removeu 37 sinais falsos e criou 33. Recuperou 4 ocorrências e perdeu 1 que a primeira já indicava.

### Caminho · pelo menos 6 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1011 | 0,01091 | 0 | 0 | 11 | 1000 |
| Sempre seco | 1011 | 0,01088 | 0 | 0 | 11 | 1000 |
| Média dos três | 1011 | 0,01091 | 0 | 0 | 11 | 1000 |
| ECMWF | 1011 | 0,01098 | 0 | 0 | 11 | 1000 |
| GFS | 1011 | 0,01088 | 0 | 0 | 11 | 1000 |
| ICON | 1011 | 0,01099 | 0 | 0 | 11 | 1000 |
| Média sem ECMWF | 1011 | 0,01091 | 0 | 0 | 11 | 1000 |
| Média sem GFS | 1011 | 0,01095 | 0 | 0 | 11 | 1000 |
| Média sem ICON | 1011 | 0,01091 | 0 | 0 | 11 | 1000 |

Em 732 pares com duas chances, a última rodada removeu 0 sinais falsos e criou 0. Recuperou 0 ocorrências e perdeu 0 que a primeira já indicava.

### Ponto · mais de 0,1 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 1011 | 0,19136 | 49 | 407 | 10 | 545 |
| Sempre seco | 1011 | 0,05836 | 0 | 0 | 59 | 952 |
| Média dos três | 1011 | 0,10907 | 48 | 302 | 11 | 650 |
| ECMWF | 1011 | 0,19075 | 42 | 387 | 17 | 565 |
| GFS | 1011 | 0,13761 | 47 | 270 | 12 | 682 |
| ICON | 1011 | 0,07477 | 33 | 191 | 26 | 761 |
| Média sem ECMWF | 1011 | 0,09136 | 47 | 245 | 12 | 707 |
| Média sem GFS | 1011 | 0,11238 | 44 | 305 | 15 | 647 |
| Média sem ICON | 1011 | 0,14243 | 49 | 346 | 10 | 606 |

Em 732 pares com duas chances, a última rodada removeu 54 sinais falsos e criou 18. Recuperou 0 ocorrências e perdeu 0 que a primeira já indicava.

Horas e estações próximas podem representar a mesma tempestade. Os resultados não autorizam alterar a previsão. Os dados do Cemaden são provisórios.

[Detalhes por rodada](simplicity.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/SIMPLICIDADE.md)
