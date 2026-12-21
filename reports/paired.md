# Comparação de chuva nas mesmas estações e horários

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-21T00:12:00Z
>
> **Google Weather** · 9 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 54 blocos de dez locais pendentes e 1945 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T22:52:46Z em UTC. Das 2700 previsões selecionadas, 1992 tinham medição válida. Foram 87 instrumentos e 30 horários distintos.

Cada par reúne uma previsão arquivada antes da hora e o volume medido na estação. Os avisos abaixo são simulações. A tela dos aplicativos pode considerar outros riscos e fontes. As leituras do Cemaden são provisórias.

## Quanto os dois cálculos coincidem?

Dos 390 falsos avisos simulados do Caminho aberto, 390 tinham a chance da previsão principal do Ponto. Nesse grupo, o Ponto chegou a 30% em 364 casos e a 60% em 265. Pela definição de chuva do Ponto, 364 também seriam falsos avisos com corte em 30%.

## Cada previsão com sua definição de chuva

O Caminho aberto considera pelo menos 0,2 mm em uma hora. A fonte principal do Ponto usa mais de 0,1 mm. As definições diferiram em 0 medições. Os cortes de 25% e 60% delimitam as frases do Ponto sobre a chance. Os 30% servem de referência para comparação. Os grupos podem ter coberturas diferentes.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1992 | 458 | 68 | 390 | 35 | 1499 |
| Caminho aberto ≥ 60% | 1992 | 110 | 23 | 87 | 80 | 1802 |
| Ponto · chance ≥ 25% | 1992 | 848 | 84 | 764 | 19 | 1125 |
| Ponto · chance ≥ 30% | 1992 | 751 | 77 | 674 | 26 | 1215 |
| Ponto · chance ≥ 60% | 1992 | 389 | 54 | 335 | 49 | 1554 |

## Comparação direta com o mesmo critério

A partir daqui, usamos pelo menos 0,2 mm para os dois cálculos, incluindo a chance original do Ponto sem ajuste. A tabela exige as duas chances na mesma rodada e medição.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1992 | 458 | 68 | 390 | 35 | 1499 |
| Ponto · chance ≥ 30% | 1992 | 751 | 77 | 674 | 26 | 1215 |
| Caminho aberto ≥ 60% | 1992 | 110 | 23 | 87 | 80 | 1802 |
| Ponto · chance ≥ 60% | 1992 | 389 | 54 | 335 | 49 | 1554 |

Nos 1992 pares dessa comparação, o erro de probabilidade (Brier) foi 0,0810 para o Caminho e 0,1664 para o Ponto. Prever sempre tempo seco daria 0,0517.

## Chuva forte · pelo menos 6 mm na hora

O Caminho calcula uma chance para esse volume. O Ponto pode sinalizar intensidade pelo volume ou código meteorológico. São critérios distintos. As duas linhas exigem a chance do Caminho e os dois insumos do Ponto. A contagem de cenários GFS mostrada nos detalhes não dispara esse aviso.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · chance ≥ 30% | 1992 | 0 | 0 | 0 | 13 | 1979 |
| Ponto · volume ≥ 6 mm ou código 65, 67 ou 82 | 1992 | 5 | 1 | 4 | 12 | 1975 |

Entre todas as horas medidas com previsão do Caminho, 1871 tiveram chance calculada de 0% para esse volume. Em 12 delas a chuva atingiu o limite. Zero nos cenários disponíveis não exclui chuva forte.

## Como ler as probabilidades

Cada quadro exige todos os cálculos daquela comparação. A primeira coluna numérica mostra quantos valores a fonte tinha antes desse filtro. Brier menor indica menor erro. A área sob a curva ROC mede se horas com chuva recebem chances maiores que horas sem chuva. 0,5 equivale à ordenação ao acaso. A precisão média resume a identificação de eventos raros. Compare-a com a frequência observada. Traço indica ausência de informação suficiente.

### ≥ 0,2 mm em uma hora

1242 pares comuns. Frequência medida de 5,7%. O Brier ao sempre prever tempo seco seria 0,0572. Usar a frequência da própria amostra resultaria em 0,0539. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1992 | 0,1043 | 0,7976 | 16,7% | 353 | 16 |
| Ponto · chance | 1992 | 0,2237 | 0,7467 | 12,7% | 559 | 10 |
| ECMWF · conjunto | 1258 | 0,1532 | 0,7308 | 11,4% | 384 | 21 |
| GFS · conjunto | 1954 | 0,1343 | 0,8042 | 17,2% | 309 | 14 |
| ICON · conjunto | 1992 | 0,0837 | 0,7986 | 18,4% | 267 | 31 |
| Média dos três conjuntos | 1242 | 0,1037 | 0,8048 | 17,9% | 346 | 15 |

### ≥ 6 mm em uma hora

1242 pares comuns. Frequência medida de 0,9%. O Brier ao sempre prever tempo seco seria 0,0089. Usar a frequência da própria amostra resultaria em 0,0088. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1992 | 0,0089 | 0,4614 | 0,9% | 0 | 11 |
| ECMWF · conjunto | 1258 | 0,0089 | 0,4862 | 0,9% | 0 | 11 |
| GFS · conjunto | 1954 | 0,0089 | 0,4988 | 0,9% | 0 | 11 |
| ICON · conjunto | 1992 | 0,0091 | 0,4760 | 0,9% | 0 | 11 |
| Média dos três conjuntos | 1242 | 0,0089 | 0,4663 | 0,9% | 0 | 11 |

## A chance prevista corresponde à frequência observada?

Pares dos dois aplicativos com a mesma referência de pelo menos 0,2 mm. As faixas começam no limite inferior e terminam antes do superior. A última inclui 100%. Só aparecem faixas com dados. O JSON também detalha os conjuntos e a chuva forte.

| Cálculo | Faixa | Pares | Chance média | Choveu em |
|---|---:|---:|---:|---:|
| Caminho aberto | 0–10% | 1094 | 2,5% | 1,4% |
| Caminho aberto | 10–20% | 273 | 14,2% | 3,7% |
| Caminho aberto | 20–30% | 167 | 24,8% | 6,0% |
| Caminho aberto | 30–40% | 155 | 34,4% | 9,7% |
| Caminho aberto | 40–50% | 109 | 44,8% | 15,6% |
| Caminho aberto | 50–60% | 84 | 54,9% | 15,5% |
| Caminho aberto | 60–70% | 59 | 64,9% | 20,3% |
| Caminho aberto | 70–80% | 33 | 74,8% | 24,2% |
| Caminho aberto | 80–90% | 18 | 84,9% | 16,7% |
| Ponto · chance | 0–10% | 762 | 2,0% | 1,2% |
| Ponto · chance | 10–20% | 255 | 14,1% | 3,9% |
| Ponto · chance | 20–30% | 224 | 24,1% | 3,1% |
| Ponto · chance | 30–40% | 141 | 34,4% | 4,3% |
| Ponto · chance | 40–50% | 113 | 44,8% | 8,0% |
| Ponto · chance | 50–60% | 108 | 55,0% | 7,4% |
| Ponto · chance | 60–70% | 102 | 65,2% | 14,7% |
| Ponto · chance | 70–80% | 97 | 74,2% | 14,4% |
| Ponto · chance | 80–90% | 96 | 84,3% | 10,4% |
| Ponto · chance | 90–100% | 94 | 95,6% | 16,0% |

## Previsões de volume

1992 pares comuns com volumes de todas as fontes. Prever sempre 0 mm daria erro absoluto médio de 0,138 mm. O viés é previsão menos medição. Os cortes físicos são aplicados ao volume. A mediana dos modelos do Caminho difere do volume condicionado à chuva.

| Volume | Disponíveis | Erro absoluto médio em mm | Viés em mm | Falsos ≥ 0,2 | Perdas ≥ 0,2 | Falsos ≥ 6 | Perdas ≥ 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mediana do Caminho | 1992 | 0,192 | -0,066 | 189 | 72 | 0 | 13 |
| ECMWF | 1992 | 0,291 | 0,046 | 337 | 64 | 4 | 12 |
| GFS | 1992 | 0,230 | -0,017 | 239 | 58 | 0 | 13 |
| ICON | 1992 | 0,249 | -0,003 | 219 | 64 | 2 | 13 |
| UKMO | 1992 | 0,253 | -0,006 | 242 | 71 | 1 | 13 |
| Ponto · volume | 1992 | 0,291 | 0,046 | 337 | 64 | 4 | 12 |

Horas próximas podem compartilhar a mesma tempestade. Os aplicativos e as fontes também compartilham modelos. Os resultados não alteram pesos nem permitem escolher um vencedor com base em poucos episódios.

A [comparação retrospectiva do WeatherNext 3](operational.md) usa volumes com emissão desconhecida. O [Google Weather](external.md) tem um teste de minutos com alvo próprio. Consulte o [protocolo privado](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROSPECTIVO.md) para outras comparações.

[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PARES.md) · [Resultados agregados por fonte em JSON](paired.json) · [Casos extremos](extremes.md)
