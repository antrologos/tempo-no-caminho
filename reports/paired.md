# Comparação de chuva nas mesmas estações e horários

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T18:15:12Z
>
> **Google Weather** · 4 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1621 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T18:14:38Z em UTC. Das 2340 previsões selecionadas, 1726 tinham medição válida. Foram 87 instrumentos e 25 horários distintos.

Cada par reúne uma previsão arquivada antes da hora e o volume medido na estação. Os avisos abaixo são simulações. A tela dos aplicativos pode considerar outros riscos e fontes. As leituras do Cemaden são provisórias.

## Quanto os dois cálculos coincidem?

Dos 302 falsos avisos simulados do Caminho aberto, 302 tinham a chance da previsão principal do Ponto. Nesse grupo, o Ponto chegou a 30% em 276 casos e a 60% em 195. Pela definição de chuva do Ponto, 276 também seriam falsos avisos com corte em 30%.

## Cada previsão com sua definição de chuva

O Caminho aberto considera pelo menos 0,2 mm em uma hora. A fonte principal do Ponto usa mais de 0,1 mm. As definições diferiram em 0 medições. Os cortes de 25% e 60% delimitam as frases do Ponto sobre a chance. Os 30% servem de referência para comparação. Os grupos podem ter coberturas diferentes.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1726 | 358 | 56 | 302 | 28 | 1340 |
| Caminho aberto ≥ 60% | 1726 | 74 | 18 | 56 | 66 | 1586 |
| Ponto · chance ≥ 25% | 1726 | 670 | 67 | 603 | 17 | 1039 |
| Ponto · chance ≥ 30% | 1726 | 585 | 61 | 524 | 23 | 1118 |
| Ponto · chance ≥ 60% | 1726 | 289 | 44 | 245 | 40 | 1397 |

## Comparação direta com o mesmo critério

A partir daqui, usamos pelo menos 0,2 mm para os dois cálculos, incluindo a chance original do Ponto sem ajuste. A tabela exige as duas chances na mesma rodada e medição.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1726 | 358 | 56 | 302 | 28 | 1340 |
| Ponto · chance ≥ 30% | 1726 | 585 | 61 | 524 | 23 | 1118 |
| Caminho aberto ≥ 60% | 1726 | 74 | 18 | 56 | 66 | 1586 |
| Ponto · chance ≥ 60% | 1726 | 289 | 44 | 245 | 40 | 1397 |

Nos 1726 pares dessa comparação, o erro de probabilidade (Brier) foi 0,0714 para o Caminho e 0,1445 para o Ponto. Prever sempre tempo seco daria 0,0487.

## Chuva forte · pelo menos 6 mm na hora

O Caminho calcula uma chance para esse volume. O Ponto pode sinalizar intensidade pelo volume ou código meteorológico. São critérios distintos. As duas linhas exigem a chance do Caminho e os dois insumos do Ponto. A contagem de cenários GFS mostrada nos detalhes não dispara esse aviso.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · chance ≥ 30% | 1726 | 0 | 0 | 0 | 13 | 1713 |
| Ponto · volume ≥ 6 mm ou código 65, 67 ou 82 | 1726 | 5 | 1 | 4 | 12 | 1709 |

Entre todas as horas medidas com previsão do Caminho, 1629 tiveram chance calculada de 0% para esse volume. Em 12 delas a chuva atingiu o limite. Zero nos cenários disponíveis não exclui chuva forte.

## Como ler as probabilidades

Cada quadro exige todos os cálculos daquela comparação. A primeira coluna numérica mostra quantos valores a fonte tinha antes desse filtro. Brier menor indica menor erro. A área sob a curva ROC mede se horas com chuva recebem chances maiores que horas sem chuva. 0,5 equivale à ordenação ao acaso. A precisão média resume a identificação de eventos raros. Compare-a com a frequência observada. Traço indica ausência de informação suficiente.

### ≥ 0,2 mm em uma hora

1056 pares comuns. Frequência medida de 5,7%. O Brier ao sempre prever tempo seco seria 0,0568. Usar a frequência da própria amostra resultaria em 0,0536. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1726 | 0,0921 | 0,8074 | 19,3% | 271 | 14 |
| Ponto · chance | 1726 | 0,1956 | 0,7578 | 14,0% | 434 | 10 |
| ECMWF · conjunto | 1071 | 0,1361 | 0,7356 | 12,1% | 302 | 19 |
| GFS · conjunto | 1692 | 0,1187 | 0,8056 | 18,5% | 239 | 13 |
| ICON · conjunto | 1726 | 0,0754 | 0,8119 | 21,9% | 206 | 26 |
| Média dos três conjuntos | 1056 | 0,0921 | 0,8120 | 20,7% | 266 | 14 |

### ≥ 6 mm em uma hora

1056 pares comuns. Frequência medida de 1,0%. O Brier ao sempre prever tempo seco seria 0,0104. Usar a frequência da própria amostra resultaria em 0,0103. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1726 | 0,0104 | 0,4646 | 1,0% | 0 | 11 |
| ECMWF · conjunto | 1071 | 0,0105 | 0,4866 | 1,0% | 0 | 11 |
| GFS · conjunto | 1692 | 0,0104 | 0,4986 | 1,0% | 0 | 11 |
| ICON · conjunto | 1726 | 0,0105 | 0,4785 | 1,0% | 0 | 11 |
| Média dos três conjuntos | 1056 | 0,0104 | 0,4699 | 1,0% | 0 | 11 |

## A chance prevista corresponde à frequência observada?

Pares dos dois aplicativos com a mesma referência de pelo menos 0,2 mm. As faixas começam no limite inferior e terminam antes do superior. A última inclui 100%. Só aparecem faixas com dados. O JSON também detalha os conjuntos e a chuva forte.

| Cálculo | Faixa | Pares | Chance média | Choveu em |
|---|---:|---:|---:|---:|
| Caminho aberto | 0–10% | 993 | 2,5% | 1,4% |
| Caminho aberto | 10–20% | 234 | 14,0% | 4,3% |
| Caminho aberto | 20–30% | 141 | 24,8% | 2,8% |
| Caminho aberto | 30–40% | 127 | 34,5% | 10,2% |
| Caminho aberto | 40–50% | 90 | 44,8% | 16,7% |
| Caminho aberto | 50–60% | 67 | 54,7% | 14,9% |
| Caminho aberto | 60–70% | 48 | 65,1% | 22,9% |
| Caminho aberto | 70–80% | 20 | 74,3% | 30,0% |
| Caminho aberto | 80–90% | 6 | 83,6% | 16,7% |
| Ponto · chance | 0–10% | 706 | 2,0% | 1,1% |
| Ponto · chance | 10–20% | 229 | 14,1% | 3,9% |
| Ponto · chance | 20–30% | 206 | 24,0% | 2,9% |
| Ponto · chance | 30–40% | 122 | 34,4% | 4,1% |
| Ponto · chance | 40–50% | 89 | 45,0% | 6,7% |
| Ponto · chance | 50–60% | 85 | 54,9% | 7,1% |
| Ponto · chance | 60–70% | 88 | 65,1% | 15,9% |
| Ponto · chance | 70–80% | 76 | 74,3% | 15,8% |
| Ponto · chance | 80–90% | 62 | 84,4% | 9,7% |
| Ponto · chance | 90–100% | 63 | 94,9% | 19,0% |

## Previsões de volume

1726 pares comuns com volumes de todas as fontes. Prever sempre 0 mm daria erro absoluto médio de 0,144 mm. O viés é previsão menos medição. Os cortes físicos são aplicados ao volume. A mediana dos modelos do Caminho difere do volume condicionado à chuva.

| Volume | Disponíveis | Erro absoluto médio em mm | Viés em mm | Falsos ≥ 0,2 | Perdas ≥ 0,2 | Falsos ≥ 6 | Perdas ≥ 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mediana do Caminho | 1726 | 0,188 | -0,083 | 140 | 58 | 0 | 13 |
| ECMWF | 1726 | 0,286 | 0,028 | 264 | 56 | 4 | 12 |
| GFS | 1726 | 0,229 | -0,036 | 184 | 49 | 0 | 13 |
| ICON | 1726 | 0,235 | -0,027 | 165 | 50 | 1 | 13 |
| UKMO | 1726 | 0,248 | -0,021 | 193 | 56 | 1 | 13 |
| Ponto · volume | 1726 | 0,286 | 0,028 | 264 | 56 | 4 | 12 |

Horas próximas podem compartilhar a mesma tempestade. Os aplicativos e as fontes também compartilham modelos. Os resultados não alteram pesos nem permitem escolher um vencedor com base em poucos episódios.

A [comparação retrospectiva do WeatherNext 3](operational.md) usa volumes com emissão desconhecida. O [Google Weather](external.md) tem um teste de minutos com alvo próprio. Consulte o [protocolo privado](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROSPECTIVO.md) para outras comparações.

[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PARES.md) · [Resultados agregados por fonte em JSON](paired.json) · [Casos extremos](extremes.md)
