# Comparação de chuva nas mesmas estações e horários

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T20:44:42Z
>
> **Google Weather** · 4 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 4 blocos de dez locais pendentes e 1621 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T20:44:20Z em UTC. Das 2520 previsões selecionadas, 1818 tinham medição válida. Foram 87 instrumentos e 28 horários distintos.

Cada par reúne uma previsão arquivada antes da hora e o volume medido na estação. Os avisos abaixo são simulações. A tela dos aplicativos pode considerar outros riscos e fontes. As leituras do Cemaden são provisórias.

## Quanto os dois cálculos coincidem?

Dos 343 falsos avisos simulados do Caminho aberto, 343 tinham a chance da previsão principal do Ponto. Nesse grupo, o Ponto chegou a 30% em 317 casos e a 60% em 226. Pela definição de chuva do Ponto, 317 também seriam falsos avisos com corte em 30%.

## Cada previsão com sua definição de chuva

O Caminho aberto considera pelo menos 0,2 mm em uma hora. A fonte principal do Ponto usa mais de 0,1 mm. As definições diferiram em 0 medições. Os cortes de 25% e 60% delimitam as frases do Ponto sobre a chance. Os 30% servem de referência para comparação. Os grupos podem ter coberturas diferentes.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1818 | 401 | 58 | 343 | 28 | 1389 |
| Caminho aberto ≥ 60% | 1818 | 89 | 18 | 71 | 68 | 1661 |
| Ponto · chance ≥ 25% | 1818 | 733 | 69 | 664 | 17 | 1068 |
| Ponto · chance ≥ 30% | 1818 | 645 | 63 | 582 | 23 | 1150 |
| Ponto · chance ≥ 60% | 1818 | 327 | 45 | 282 | 41 | 1450 |

## Comparação direta com o mesmo critério

A partir daqui, usamos pelo menos 0,2 mm para os dois cálculos, incluindo a chance original do Ponto sem ajuste. A tabela exige as duas chances na mesma rodada e medição.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1818 | 401 | 58 | 343 | 28 | 1389 |
| Ponto · chance ≥ 30% | 1818 | 645 | 63 | 582 | 23 | 1150 |
| Caminho aberto ≥ 60% | 1818 | 89 | 18 | 71 | 68 | 1661 |
| Ponto · chance ≥ 60% | 1818 | 327 | 45 | 282 | 41 | 1450 |

Nos 1818 pares dessa comparação, o erro de probabilidade (Brier) foi 0,0761 para o Caminho e 0,1543 para o Ponto. Prever sempre tempo seco daria 0,0473.

## Chuva forte · pelo menos 6 mm na hora

O Caminho calcula uma chance para esse volume. O Ponto pode sinalizar intensidade pelo volume ou código meteorológico. São critérios distintos. As duas linhas exigem a chance do Caminho e os dois insumos do Ponto. A contagem de cenários GFS mostrada nos detalhes não dispara esse aviso.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · chance ≥ 30% | 1818 | 0 | 0 | 0 | 13 | 1805 |
| Ponto · volume ≥ 6 mm ou código 65, 67 ou 82 | 1818 | 5 | 1 | 4 | 12 | 1801 |

Entre todas as horas medidas com previsão do Caminho, 1712 tiveram chance calculada de 0% para esse volume. Em 12 delas a chuva atingiu o limite. Zero nos cenários disponíveis não exclui chuva forte.

## Como ler as probabilidades

Cada quadro exige todos os cálculos daquela comparação. A primeira coluna numérica mostra quantos valores a fonte tinha antes desse filtro. Brier menor indica menor erro. A área sob a curva ROC mede se horas com chuva recebem chances maiores que horas sem chuva. 0,5 equivale à ordenação ao acaso. A precisão média resume a identificação de eventos raros. Compare-a com a frequência observada. Traço indica ausência de informação suficiente.

### ≥ 0,2 mm em uma hora

1122 pares comuns. Frequência medida de 5,5%. O Brier ao sempre prever tempo seco seria 0,0553. Usar a frequência da própria amostra resultaria em 0,0522. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1818 | 0,0996 | 0,7960 | 16,1% | 310 | 14 |
| Ponto · chance | 1818 | 0,2096 | 0,7450 | 12,3% | 483 | 10 |
| ECMWF · conjunto | 1138 | 0,1480 | 0,7218 | 10,6% | 344 | 19 |
| GFS · conjunto | 1781 | 0,1259 | 0,8021 | 17,1% | 269 | 13 |
| ICON · conjunto | 1818 | 0,0797 | 0,8012 | 18,6% | 234 | 27 |
| Média dos três conjuntos | 1122 | 0,0989 | 0,8029 | 17,4% | 303 | 14 |

### ≥ 6 mm em uma hora

1122 pares comuns. Frequência medida de 1,0%. O Brier ao sempre prever tempo seco seria 0,0098. Usar a frequência da própria amostra resultaria em 0,0097. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1818 | 0,0098 | 0,4631 | 1,0% | 0 | 11 |
| ECMWF · conjunto | 1138 | 0,0099 | 0,4865 | 1,0% | 0 | 11 |
| GFS · conjunto | 1781 | 0,0098 | 0,4986 | 1,0% | 0 | 11 |
| ICON · conjunto | 1818 | 0,0100 | 0,4775 | 1,0% | 0 | 11 |
| Média dos três conjuntos | 1122 | 0,0098 | 0,4685 | 1,0% | 0 | 11 |

## A chance prevista corresponde à frequência observada?

Pares dos dois aplicativos com a mesma referência de pelo menos 0,2 mm. As faixas começam no limite inferior e terminam antes do superior. A última inclui 100%. Só aparecem faixas com dados. O JSON também detalha os conjuntos e a chuva forte.

| Cálculo | Faixa | Pares | Chance média | Choveu em |
|---|---:|---:|---:|---:|
| Caminho aberto | 0–10% | 1022 | 2,5% | 1,4% |
| Caminho aberto | 10–20% | 249 | 14,1% | 4,0% |
| Caminho aberto | 20–30% | 146 | 24,9% | 2,7% |
| Caminho aberto | 30–40% | 138 | 34,5% | 9,4% |
| Caminho aberto | 40–50% | 98 | 44,7% | 16,3% |
| Caminho aberto | 50–60% | 76 | 54,8% | 14,5% |
| Caminho aberto | 60–70% | 53 | 64,9% | 20,8% |
| Caminho aberto | 70–80% | 25 | 74,6% | 24,0% |
| Caminho aberto | 80–90% | 11 | 84,8% | 9,1% |
| Ponto · chance | 0–10% | 722 | 2,0% | 1,1% |
| Ponto · chance | 10–20% | 240 | 14,2% | 3,8% |
| Ponto · chance | 20–30% | 211 | 24,1% | 2,8% |
| Ponto · chance | 30–40% | 134 | 34,4% | 3,7% |
| Ponto · chance | 40–50% | 92 | 45,1% | 6,5% |
| Ponto · chance | 50–60% | 92 | 55,1% | 7,6% |
| Ponto · chance | 60–70% | 92 | 65,2% | 15,2% |
| Ponto · chance | 70–80% | 85 | 74,4% | 15,3% |
| Ponto · chance | 80–90% | 77 | 84,3% | 7,8% |
| Ponto · chance | 90–100% | 73 | 95,2% | 16,4% |

## Previsões de volume

1818 pares comuns com volumes de todas as fontes. Prever sempre 0 mm daria erro absoluto médio de 0,138 mm. O viés é previsão menos medição. Os cortes físicos são aplicados ao volume. A mediana dos modelos do Caminho difere do volume condicionado à chuva.

| Volume | Disponíveis | Erro absoluto médio em mm | Viés em mm | Falsos ≥ 0,2 | Perdas ≥ 0,2 | Falsos ≥ 6 | Perdas ≥ 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mediana do Caminho | 1818 | 0,188 | -0,073 | 164 | 60 | 0 | 13 |
| ECMWF | 1818 | 0,287 | 0,039 | 297 | 57 | 4 | 12 |
| GFS | 1818 | 0,225 | -0,030 | 203 | 51 | 0 | 13 |
| ICON | 1818 | 0,243 | -0,009 | 191 | 52 | 2 | 13 |
| UKMO | 1818 | 0,253 | -0,007 | 222 | 58 | 1 | 13 |
| Ponto · volume | 1818 | 0,287 | 0,039 | 297 | 57 | 4 | 12 |

Horas próximas podem compartilhar a mesma tempestade. Os aplicativos e as fontes também compartilham modelos. Os resultados não alteram pesos nem permitem escolher um vencedor com base em poucos episódios.

A [comparação retrospectiva do WeatherNext 3](operational.md) usa volumes com emissão desconhecida. O [Google Weather](external.md) tem um teste de minutos com alvo próprio. Consulte o [protocolo privado](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROSPECTIVO.md) para outras comparações.

[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PARES.md) · [Resultados agregados por fonte em JSON](paired.json) · [Casos extremos](extremes.md)
