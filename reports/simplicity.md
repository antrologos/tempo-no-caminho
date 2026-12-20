# Chuva por hora · modelos e atualizações

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T16:48:39Z
>
> **Google Weather** · 0 pares no teste de minutos. Sem chave disponível no GitHub Actions. Nenhuma consulta nesta rodada.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1581 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T16:48:15Z. Foram 1581 pares de estação e hora com medição. Ensaio exploratório com as fontes abertas. Os avisos simulados usam chance de pelo menos 30%. Brier menor indica erro menor.

## O que muda ao atualizar?

A primeira e a última rodada precisam ter chances dos dois aplicativos nos mesmos locais e horas. Aqui usamos chuva de pelo menos 0,2 mm para ambos os aplicativos. A comparação usa a chance original do Ponto sem ajuste.

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · primeira | 646 | 0,06008 | 7 | 86 | 13 | 540 |
| Caminho · última | 646 | 0,04786 | 10 | 77 | 10 | 549 |
| Ponto · primeira | 646 | 0,09576 | 10 | 167 | 10 | 459 |
| Ponto · última | 646 | 0,09104 | 10 | 146 | 10 | 480 |

20 ocorrências em 87 instrumentos e 10 horários distintos. Em 646 pares também mudou a assinatura do código do Caminho. Só 0 pares mantiveram a mesma assinatura. Não podemos atribuir toda diferença à chegada de dados mais recentes.

Antecedência mediana de 17,75 h na primeira rodada e de 1,88 h na última. Em 172 pares, as duas últimas rodadas ficaram a até três horas de distância. O teste não determina com que frequência consultar uma API.

## Comparação dentro de cada aplicativo

Cada tabela usa a última rodada e exige as três famílias completas. A retirada de uma família altera só a média simples dos conjuntos. O cálculo original fica intacto. Abaixo de cada tabela, a comparação entre rodadas exige duas chances do aplicativo e pode ter outra cobertura.

### Caminho · pelo menos 0,2 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 946 | 0,08665 | 44 | 218 | 14 | 670 |
| Sempre seco | 946 | 0,06131 | 0 | 0 | 58 | 888 |
| Média dos três | 946 | 0,08640 | 44 | 213 | 14 | 675 |
| ECMWF | 946 | 0,12661 | 39 | 251 | 19 | 637 |
| GFS | 946 | 0,10734 | 45 | 189 | 13 | 699 |
| ICON | 946 | 0,07469 | 33 | 174 | 25 | 714 |
| Média sem ECMWF | 946 | 0,08001 | 43 | 184 | 15 | 704 |
| Média sem GFS | 946 | 0,09009 | 39 | 210 | 19 | 678 |
| Média sem ICON | 946 | 0,10145 | 42 | 243 | 16 | 645 |

Em 646 pares com duas chances, a última rodada removeu 33 sinais falsos e criou 24. Recuperou 4 ocorrências e perdeu 1 que a primeira já indicava.

### Caminho · pelo menos 6 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 946 | 0,01166 | 0 | 0 | 11 | 935 |
| Sempre seco | 946 | 0,01163 | 0 | 0 | 11 | 935 |
| Média dos três | 946 | 0,01166 | 0 | 0 | 11 | 935 |
| ECMWF | 946 | 0,01173 | 0 | 0 | 11 | 935 |
| GFS | 946 | 0,01163 | 0 | 0 | 11 | 935 |
| ICON | 946 | 0,01174 | 0 | 0 | 11 | 935 |
| Média sem ECMWF | 946 | 0,01166 | 0 | 0 | 11 | 935 |
| Média sem GFS | 946 | 0,01170 | 0 | 0 | 11 | 935 |
| Média sem ICON | 946 | 0,01165 | 0 | 0 | 11 | 935 |

Em 646 pares com duas chances, a última rodada removeu 0 sinais falsos e criou 0. Recuperou 0 ocorrências e perdeu 0 que a primeira já indicava.

### Ponto · mais de 0,1 mm

| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|---:|
| Previsão original | 946 | 0,18797 | 48 | 378 | 10 | 510 |
| Sempre seco | 946 | 0,06131 | 0 | 0 | 58 | 888 |
| Média dos três | 946 | 0,10505 | 47 | 270 | 11 | 618 |
| ECMWF | 946 | 0,18366 | 41 | 345 | 17 | 543 |
| GFS | 946 | 0,12978 | 46 | 236 | 12 | 652 |
| ICON | 946 | 0,07469 | 33 | 174 | 25 | 714 |
| Média sem ECMWF | 946 | 0,08840 | 46 | 216 | 12 | 672 |
| Média sem GFS | 946 | 0,11001 | 43 | 270 | 15 | 618 |
| Média sem ICON | 946 | 0,13499 | 48 | 311 | 10 | 577 |

Em 646 pares com duas chances, a última rodada removeu 37 sinais falsos e criou 16. Recuperou 0 ocorrências e perdeu 0 que a primeira já indicava.

Horas e estações próximas podem representar a mesma tempestade. Os resultados não autorizam alterar a previsão. Os dados do Cemaden são provisórios.

[Detalhes por rodada](simplicity.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/SIMPLICIDADE.md)
