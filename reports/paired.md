# Comparação de chuva nas mesmas estações e horários

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T18:12:00Z
>
> **Google Weather** · 4 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1621 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T17:12:59Z em UTC. Das 2250 previsões selecionadas, 1667 tinham medição válida. Foram 87 instrumentos e 24 horários distintos.

Cada par reúne uma previsão arquivada antes da hora e o volume medido na estação. Os avisos abaixo são simulações. A tela dos aplicativos pode considerar outros riscos e fontes. As leituras do Cemaden são provisórias.

## Quanto os dois cálculos coincidem?

Dos 276 falsos avisos simulados do Caminho aberto, 276 tinham a chance da previsão principal do Ponto. Nesse grupo, o Ponto chegou a 30% em 252 casos e a 60% em 179. Pela definição de chuva do Ponto, 252 também seriam falsos avisos com corte em 30%.

## Cada previsão com sua definição de chuva

O Caminho aberto considera pelo menos 0,2 mm em uma hora. A fonte principal do Ponto usa mais de 0,1 mm. As definições diferiram em 0 medições. Os cortes de 25% e 60% delimitam as frases do Ponto sobre a chance. Os 30% servem de referência para comparação. Os grupos podem ter coberturas diferentes.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1667 | 330 | 54 | 276 | 28 | 1309 |
| Caminho aberto ≥ 60% | 1667 | 69 | 18 | 51 | 64 | 1534 |
| Ponto · chance ≥ 25% | 1667 | 636 | 65 | 571 | 17 | 1014 |
| Ponto · chance ≥ 30% | 1667 | 553 | 59 | 494 | 23 | 1091 |
| Ponto · chance ≥ 60% | 1667 | 270 | 43 | 227 | 39 | 1358 |

## Comparação direta com o mesmo critério

A partir daqui, usamos pelo menos 0,2 mm para os dois cálculos, incluindo a chance original do Ponto sem ajuste. A tabela exige as duas chances na mesma rodada e medição.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1667 | 330 | 54 | 276 | 28 | 1309 |
| Ponto · chance ≥ 30% | 1667 | 553 | 59 | 494 | 23 | 1091 |
| Caminho aberto ≥ 60% | 1667 | 69 | 18 | 51 | 64 | 1534 |
| Ponto · chance ≥ 60% | 1667 | 270 | 43 | 227 | 39 | 1358 |

Nos 1667 pares dessa comparação, o erro de probabilidade (Brier) foi 0,0692 para o Caminho e 0,1408 para o Ponto. Prever sempre tempo seco daria 0,0492.

## Chuva forte · pelo menos 6 mm na hora

O Caminho calcula uma chance para esse volume. O Ponto pode sinalizar intensidade pelo volume ou código meteorológico. São critérios distintos. As duas linhas exigem a chance do Caminho e os dois insumos do Ponto. A contagem de cenários GFS mostrada nos detalhes não dispara esse aviso.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · chance ≥ 30% | 1667 | 0 | 0 | 0 | 13 | 1654 |
| Ponto · volume ≥ 6 mm ou código 65, 67 ou 82 | 1667 | 5 | 1 | 4 | 12 | 1650 |

Entre todas as horas medidas com previsão do Caminho, 1573 tiveram chance calculada de 0% para esse volume. Em 12 delas a chuva atingiu o limite. Zero nos cenários disponíveis não exclui chuva forte.

## Como ler as probabilidades

Cada quadro exige todos os cálculos daquela comparação. A primeira coluna numérica mostra quantos valores a fonte tinha antes desse filtro. Brier menor indica menor erro. A área sob a curva ROC mede se horas com chuva recebem chances maiores que horas sem chuva. 0,5 equivale à ordenação ao acaso. A precisão média resume a identificação de eventos raros. Compare-a com a frequência observada. Traço indica ausência de informação suficiente.

### ≥ 0,2 mm em uma hora

1011 pares comuns. Frequência medida de 5,8%. O Brier ao sempre prever tempo seco seria 0,0584. Usar a frequência da própria amostra resultaria em 0,0550. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1667 | 0,0889 | 0,8131 | 20,9% | 246 | 14 |
| Ponto · chance | 1667 | 0,1914 | 0,7597 | 14,5% | 407 | 10 |
| ECMWF · conjunto | 1026 | 0,1302 | 0,7422 | 13,1% | 278 | 19 |
| GFS · conjunto | 1634 | 0,1133 | 0,8094 | 19,4% | 218 | 13 |
| ICON · conjunto | 1667 | 0,0748 | 0,8162 | 22,5% | 191 | 26 |
| Média dos três conjuntos | 1011 | 0,0890 | 0,8171 | 22,3% | 241 | 14 |

### ≥ 6 mm em uma hora

1011 pares comuns. Frequência medida de 1,1%. O Brier ao sempre prever tempo seco seria 0,0109. Usar a frequência da própria amostra resultaria em 0,0108. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1667 | 0,0109 | 0,4645 | 1,1% | 0 | 11 |
| ECMWF · conjunto | 1026 | 0,0110 | 0,4870 | 1,1% | 0 | 11 |
| GFS · conjunto | 1634 | 0,0109 | 0,4990 | 1,1% | 0 | 11 |
| ICON · conjunto | 1667 | 0,0110 | 0,4780 | 1,1% | 0 | 11 |
| Média dos três conjuntos | 1011 | 0,0109 | 0,4700 | 1,1% | 0 | 11 |

## A chance prevista corresponde à frequência observada?

Pares dos dois aplicativos com a mesma referência de pelo menos 0,2 mm. As faixas começam no limite inferior e terminam antes do superior. A última inclui 100%. Só aparecem faixas com dados. O JSON também detalha os conjuntos e a chuva forte.

| Cálculo | Faixa | Pares | Chance média | Choveu em |
|---|---:|---:|---:|---:|
| Caminho aberto | 0–10% | 973 | 2,5% | 1,4% |
| Caminho aberto | 10–20% | 227 | 14,0% | 4,4% |
| Caminho aberto | 20–30% | 137 | 24,8% | 2,9% |
| Caminho aberto | 30–40% | 120 | 34,4% | 10,8% |
| Caminho aberto | 40–50% | 83 | 44,9% | 16,9% |
| Caminho aberto | 50–60% | 58 | 54,6% | 15,5% |
| Caminho aberto | 60–70% | 46 | 65,2% | 23,9% |
| Caminho aberto | 70–80% | 18 | 74,2% | 33,3% |
| Caminho aberto | 80–90% | 5 | 84,0% | 20,0% |
| Ponto · chance | 0–10% | 695 | 2,0% | 1,2% |
| Ponto · chance | 10–20% | 221 | 14,1% | 4,1% |
| Ponto · chance | 20–30% | 198 | 24,1% | 3,0% |
| Ponto · chance | 30–40% | 117 | 34,4% | 3,4% |
| Ponto · chance | 40–50% | 84 | 45,0% | 7,1% |
| Ponto · chance | 50–60% | 82 | 55,0% | 7,3% |
| Ponto · chance | 60–70% | 81 | 65,1% | 17,3% |
| Ponto · chance | 70–80% | 74 | 74,3% | 16,2% |
| Ponto · chance | 80–90% | 55 | 84,2% | 9,1% |
| Ponto · chance | 90–100% | 60 | 94,9% | 20,0% |

## Previsões de volume

1667 pares comuns com volumes de todas as fontes. Prever sempre 0 mm daria erro absoluto médio de 0,148 mm. O viés é previsão menos medição. Os cortes físicos são aplicados ao volume. A mediana dos modelos do Caminho difere do volume condicionado à chuva.

| Volume | Disponíveis | Erro absoluto médio em mm | Viés em mm | Falsos ≥ 0,2 | Perdas ≥ 0,2 | Falsos ≥ 6 | Perdas ≥ 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mediana do Caminho | 1667 | 0,190 | -0,090 | 129 | 57 | 0 | 13 |
| ECMWF | 1667 | 0,289 | 0,023 | 248 | 54 | 4 | 12 |
| GFS | 1667 | 0,229 | -0,045 | 170 | 48 | 0 | 13 |
| ICON | 1667 | 0,240 | -0,031 | 154 | 49 | 1 | 13 |
| UKMO | 1667 | 0,250 | -0,029 | 176 | 54 | 1 | 13 |
| Ponto · volume | 1667 | 0,289 | 0,023 | 248 | 54 | 4 | 12 |

Horas próximas podem compartilhar a mesma tempestade. Os aplicativos e as fontes também compartilham modelos. Os resultados não alteram pesos nem permitem escolher um vencedor com base em poucos episódios.

A [comparação retrospectiva do WeatherNext 3](operational.md) usa volumes com emissão desconhecida. O [Google Weather](external.md) tem um teste de minutos com alvo próprio. Consulte o [protocolo privado](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROSPECTIVO.md) para outras comparações.

[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PARES.md) · [Resultados agregados por fonte em JSON](paired.json) · [Casos extremos](extremes.md)
