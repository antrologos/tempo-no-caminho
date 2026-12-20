# Comparação de chuva nas mesmas estações e horários

De 2026-12-19T16:00:00Z até 2026-12-20T14:44:51Z em UTC. Das 1980 previsões selecionadas, 1456 tinham medição válida. Foram 87 instrumentos e 21 horários distintos.

Cada par reúne uma previsão arquivada antes da hora e o volume medido na estação. Os avisos abaixo são simulações. A tela dos aplicativos pode considerar outros riscos e fontes. As leituras do Cemaden são provisórias.

## Quanto os dois cálculos coincidem?

Dos 221 falsos avisos simulados do Caminho aberto, 221 tinham a chance da previsão principal do Ponto. Nesse grupo, o Ponto chegou a 30% em 206 casos e a 60% em 145. Pela definição de chuva do Ponto, 206 também seriam falsos avisos com corte em 30%.

## Cada previsão com sua definição de chuva

O Caminho aberto considera pelo menos 0,2 mm em uma hora. A fonte principal do Ponto usa mais de 0,1 mm. As definições diferiram em 0 medições. Os cortes de 25% e 60% delimitam as frases do Ponto sobre a chance. Os 30% servem de referência para comparação. Os grupos podem ter coberturas diferentes.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1456 | 270 | 49 | 221 | 26 | 1160 |
| Caminho aberto ≥ 60% | 1456 | 62 | 17 | 45 | 58 | 1336 |
| Ponto · chance ≥ 25% | 1456 | 548 | 59 | 489 | 16 | 892 |
| Ponto · chance ≥ 30% | 1456 | 475 | 55 | 420 | 20 | 961 |
| Ponto · chance ≥ 60% | 1456 | 228 | 39 | 189 | 36 | 1192 |

## Comparação direta com o mesmo critério

A partir daqui, usamos pelo menos 0,2 mm para os dois cálculos, incluindo a chance original do Ponto sem ajuste. A tabela exige as duas chances na mesma rodada e medição.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1456 | 270 | 49 | 221 | 26 | 1160 |
| Ponto · chance ≥ 30% | 1456 | 475 | 55 | 420 | 20 | 961 |
| Caminho aberto ≥ 60% | 1456 | 62 | 17 | 45 | 58 | 1336 |
| Ponto · chance ≥ 60% | 1456 | 228 | 39 | 189 | 36 | 1192 |

Nos 1456 pares dessa comparação, o erro de probabilidade (Brier) foi 0,0676 para o Caminho e 0,1365 para o Ponto. Prever sempre tempo seco daria 0,0515.

## Chuva forte · pelo menos 6 mm na hora

O Caminho calcula uma chance para esse volume. O Ponto pode sinalizar intensidade pelo volume ou código meteorológico. São critérios distintos. As duas linhas exigem a chance do Caminho e os dois insumos do Ponto. A contagem de cenários GFS mostrada nos detalhes não dispara esse aviso.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · chance ≥ 30% | 1456 | 0 | 0 | 0 | 12 | 1444 |
| Ponto · volume ≥ 6 mm ou código 65, 67 ou 82 | 1456 | 4 | 1 | 3 | 11 | 1441 |

Entre todas as horas medidas com previsão do Caminho, 1371 tiveram chance calculada de 0% para esse volume. Em 11 delas a chuva atingiu o limite. Zero nos cenários disponíveis não exclui chuva forte.

## Como ler as probabilidades

Cada quadro exige todos os cálculos daquela comparação. A primeira coluna numérica mostra quantos valores a fonte tinha antes desse filtro. Brier menor indica menor erro. A área sob a curva ROC mede se horas com chuva recebem chances maiores que horas sem chuva. 0,5 equivale à ordenação ao acaso. A precisão média resume a identificação de eventos raros. Compare-a com a frequência observada. Traço indica ausência de informação suficiente.

### ≥ 0,2 mm em uma hora

865 pares comuns. Frequência medida de 6,4%. O Brier ao sempre prever tempo seco seria 0,0636. Usar a frequência da própria amostra resultaria em 0,0595. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1456 | 0,0880 | 0,8123 | 22,7% | 194 | 14 |
| Ponto · chance | 1456 | 0,1877 | 0,7517 | 14,7% | 341 | 10 |
| ECMWF · conjunto | 880 | 0,1282 | 0,7371 | 13,4% | 228 | 19 |
| GFS · conjunto | 1423 | 0,1089 | 0,8112 | 21,6% | 168 | 13 |
| ICON · conjunto | 1456 | 0,0756 | 0,8215 | 24,9% | 157 | 24 |
| Média dos três conjuntos | 865 | 0,0879 | 0,8166 | 24,4% | 191 | 14 |

### ≥ 6 mm em uma hora

865 pares comuns. Frequência medida de 1,2%. O Brier ao sempre prever tempo seco seria 0,0116. Usar a frequência da própria amostra resultaria em 0,0114. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1456 | 0,0116 | 0,4632 | 1,2% | 0 | 10 |
| ECMWF · conjunto | 880 | 0,0117 | 0,4860 | 1,2% | 0 | 10 |
| GFS · conjunto | 1423 | 0,0116 | 0,5000 | 1,2% | 0 | 10 |
| ICON · conjunto | 1456 | 0,0117 | 0,4760 | 1,2% | 0 | 10 |
| Média dos três conjuntos | 865 | 0,0116 | 0,4684 | 1,2% | 0 | 10 |

## A chance prevista corresponde à frequência observada?

Pares dos dois aplicativos com a mesma referência de pelo menos 0,2 mm. As faixas começam no limite inferior e terminam antes do superior. A última inclui 100%. Só aparecem faixas com dados. O JSON também detalha os conjuntos e a chuva forte.

| Cálculo | Faixa | Pares | Chance média | Choveu em |
|---|---:|---:|---:|---:|
| Caminho aberto | 0–10% | 878 | 2,5% | 1,4% |
| Caminho aberto | 10–20% | 191 | 14,1% | 5,2% |
| Caminho aberto | 20–30% | 117 | 24,9% | 3,4% |
| Caminho aberto | 30–40% | 99 | 34,5% | 13,1% |
| Caminho aberto | 40–50% | 64 | 44,9% | 20,3% |
| Caminho aberto | 50–60% | 45 | 54,6% | 13,3% |
| Caminho aberto | 60–70% | 42 | 65,1% | 23,8% |
| Caminho aberto | 70–80% | 16 | 73,9% | 37,5% |
| Caminho aberto | 80–90% | 4 | 83,9% | 25,0% |
| Ponto · chance | 0–10% | 632 | 2,0% | 1,1% |
| Ponto · chance | 10–20% | 181 | 14,1% | 5,0% |
| Ponto · chance | 20–30% | 168 | 24,1% | 2,4% |
| Ponto · chance | 30–40% | 102 | 34,5% | 3,9% |
| Ponto · chance | 40–50% | 75 | 45,1% | 8,0% |
| Ponto · chance | 50–60% | 70 | 54,9% | 8,6% |
| Ponto · chance | 60–70% | 72 | 65,2% | 19,4% |
| Ponto · chance | 70–80% | 65 | 74,0% | 18,5% |
| Ponto · chance | 80–90% | 42 | 84,5% | 9,5% |
| Ponto · chance | 90–100% | 49 | 95,2% | 18,4% |

## Previsões de volume

1456 pares comuns com volumes de todas as fontes. Prever sempre 0 mm daria erro absoluto médio de 0,138 mm. O viés é previsão menos medição. Os cortes físicos são aplicados ao volume. A mediana dos modelos do Caminho difere do volume condicionado à chuva.

| Volume | Disponíveis | Erro absoluto médio em mm | Viés em mm | Falsos ≥ 0,2 | Perdas ≥ 0,2 | Falsos ≥ 6 | Perdas ≥ 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mediana do Caminho | 1456 | 0,178 | -0,079 | 106 | 52 | 0 | 12 |
| ECMWF | 1456 | 0,280 | 0,037 | 212 | 51 | 3 | 11 |
| GFS | 1456 | 0,212 | -0,038 | 135 | 44 | 0 | 12 |
| ICON | 1456 | 0,223 | -0,024 | 133 | 44 | 0 | 12 |
| UKMO | 1456 | 0,232 | -0,024 | 132 | 49 | 1 | 12 |
| Ponto · volume | 1456 | 0,280 | 0,037 | 212 | 51 | 3 | 11 |

Horas próximas podem compartilhar a mesma tempestade. Os aplicativos e as fontes também compartilham modelos. Os resultados não alteram pesos nem permitem escolher um vencedor com base em poucos episódios.

A [comparação retrospectiva do WeatherNext 3](operational.md) usa volumes com emissão desconhecida. O Google Weather não integra o arquivo aberto. Consulte o [protocolo privado](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROSPECTIVO.md) para outras comparações.

[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PARES.md) · [Resultados agregados por fonte em JSON](paired.json) · [Casos extremos](extremes.md)
