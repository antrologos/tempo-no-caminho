# Comparação de chuva nas mesmas estações e horários

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T16:48:39Z
>
> **Google Weather** · 0 pares no teste de minutos. Sem chave disponível no GitHub Actions. Nenhuma consulta nesta rodada.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1581 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

De 2026-12-19T16:00:00Z até 2026-12-20T16:48:18Z em UTC. Das 2160 previsões selecionadas, 1581 tinham medição válida. Foram 87 instrumentos e 23 horários distintos.

Cada par reúne uma previsão arquivada antes da hora e o volume medido na estação. Os avisos abaixo são simulações. A tela dos aplicativos pode considerar outros riscos e fontes. As leituras do Cemaden são provisórias.

## Quanto os dois cálculos coincidem?

Dos 247 falsos avisos simulados do Caminho aberto, 247 tinham a chance da previsão principal do Ponto. Nesse grupo, o Ponto chegou a 30% em 229 casos e a 60% em 162. Pela definição de chuva do Ponto, 229 também seriam falsos avisos com corte em 30%.

## Cada previsão com sua definição de chuva

O Caminho aberto considera pelo menos 0,2 mm em uma hora. A fonte principal do Ponto usa mais de 0,1 mm. As definições diferiram em 0 medições. Os cortes de 25% e 60% delimitam as frases do Ponto sobre a chance. Os 30% servem de referência para comparação. Os grupos podem ter coberturas diferentes.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1581 | 299 | 52 | 247 | 28 | 1254 |
| Caminho aberto ≥ 60% | 1581 | 65 | 18 | 47 | 62 | 1454 |
| Ponto · chance ≥ 25% | 1581 | 595 | 63 | 532 | 17 | 969 |
| Ponto · chance ≥ 30% | 1581 | 519 | 58 | 461 | 22 | 1040 |
| Ponto · chance ≥ 60% | 1581 | 249 | 42 | 207 | 38 | 1294 |

## Comparação direta com o mesmo critério

A partir daqui, usamos pelo menos 0,2 mm para os dois cálculos, incluindo a chance original do Ponto sem ajuste. A tabela exige as duas chances na mesma rodada e medição.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto ≥ 30% | 1581 | 299 | 52 | 247 | 28 | 1254 |
| Ponto · chance ≥ 30% | 1581 | 519 | 58 | 461 | 22 | 1040 |
| Caminho aberto ≥ 60% | 1581 | 65 | 18 | 47 | 62 | 1454 |
| Ponto · chance ≥ 60% | 1581 | 249 | 42 | 207 | 38 | 1294 |

Nos 1581 pares dessa comparação, o erro de probabilidade (Brier) foi 0,0675 para o Caminho e 0,1372 para o Ponto. Prever sempre tempo seco daria 0,0506.

## Chuva forte · pelo menos 6 mm na hora

O Caminho calcula uma chance para esse volume. O Ponto pode sinalizar intensidade pelo volume ou código meteorológico. São critérios distintos. As duas linhas exigem a chance do Caminho e os dois insumos do Ponto. A contagem de cenários GFS mostrada nos detalhes não dispara esse aviso.

| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |
|---|---:|---:|---:|---:|---:|---:|
| Caminho · chance ≥ 30% | 1581 | 0 | 0 | 0 | 13 | 1568 |
| Ponto · volume ≥ 6 mm ou código 65, 67 ou 82 | 1581 | 5 | 1 | 4 | 12 | 1564 |

Entre todas as horas medidas com previsão do Caminho, 1492 tiveram chance calculada de 0% para esse volume. Em 12 delas a chuva atingiu o limite. Zero nos cenários disponíveis não exclui chuva forte.

## Como ler as probabilidades

Cada quadro exige todos os cálculos daquela comparação. A primeira coluna numérica mostra quantos valores a fonte tinha antes desse filtro. Brier menor indica menor erro. A área sob a curva ROC mede se horas com chuva recebem chances maiores que horas sem chuva. 0,5 equivale à ordenação ao acaso. A precisão média resume a identificação de eventos raros. Compare-a com a frequência observada. Traço indica ausência de informação suficiente.

### ≥ 0,2 mm em uma hora

946 pares comuns. Frequência medida de 6,1%. O Brier ao sempre prever tempo seco seria 0,0613. Usar a frequência da própria amostra resultaria em 0,0576. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1581 | 0,0866 | 0,8183 | 23,2% | 218 | 14 |
| Ponto · chance | 1581 | 0,1880 | 0,7610 | 15,3% | 378 | 10 |
| ECMWF · conjunto | 961 | 0,1266 | 0,7467 | 14,2% | 251 | 19 |
| GFS · conjunto | 1548 | 0,1073 | 0,8149 | 21,0% | 189 | 13 |
| ICON · conjunto | 1581 | 0,0747 | 0,8213 | 24,0% | 174 | 25 |
| Média dos três conjuntos | 946 | 0,0864 | 0,8224 | 24,7% | 213 | 14 |

### ≥ 6 mm em uma hora

946 pares comuns. Frequência medida de 1,2%. O Brier ao sempre prever tempo seco seria 0,0116. Usar a frequência da própria amostra resultaria em 0,0115. Essa última referência só fica conhecida depois das medições.

| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |
|---|---:|---:|---:|---:|---:|---:|
| Caminho aberto | 1581 | 0,0117 | 0,4647 | 1,2% | 0 | 11 |
| ECMWF · conjunto | 961 | 0,0117 | 0,4872 | 1,2% | 0 | 11 |
| GFS · conjunto | 1548 | 0,0116 | 0,5000 | 1,2% | 0 | 11 |
| ICON · conjunto | 1581 | 0,0117 | 0,4775 | 1,2% | 0 | 11 |
| Média dos três conjuntos | 946 | 0,0117 | 0,4706 | 1,2% | 0 | 11 |

## A chance prevista corresponde à frequência observada?

Pares dos dois aplicativos com a mesma referência de pelo menos 0,2 mm. As faixas começam no limite inferior e terminam antes do superior. A última inclui 100%. Só aparecem faixas com dados. O JSON também detalha os conjuntos e a chuva forte.

| Cálculo | Faixa | Pares | Chance média | Choveu em |
|---|---:|---:|---:|---:|
| Caminho aberto | 0–10% | 940 | 2,5% | 1,5% |
| Caminho aberto | 10–20% | 213 | 14,0% | 4,7% |
| Caminho aberto | 20–30% | 129 | 24,8% | 3,1% |
| Caminho aberto | 30–40% | 111 | 34,4% | 11,7% |
| Caminho aberto | 40–50% | 72 | 44,9% | 18,1% |
| Caminho aberto | 50–60% | 51 | 54,5% | 15,7% |
| Caminho aberto | 60–70% | 45 | 65,1% | 24,4% |
| Caminho aberto | 70–80% | 16 | 73,9% | 37,5% |
| Caminho aberto | 80–90% | 4 | 83,9% | 25,0% |
| Ponto · chance | 0–10% | 676 | 2,0% | 1,2% |
| Ponto · chance | 10–20% | 204 | 14,0% | 4,4% |
| Ponto · chance | 20–30% | 182 | 24,1% | 2,7% |
| Ponto · chance | 30–40% | 111 | 34,4% | 3,6% |
| Ponto · chance | 40–50% | 83 | 45,0% | 7,2% |
| Ponto · chance | 50–60% | 76 | 55,0% | 7,9% |
| Ponto · chance | 60–70% | 76 | 65,1% | 18,4% |
| Ponto · chance | 70–80% | 72 | 74,2% | 16,7% |
| Ponto · chance | 80–90% | 47 | 84,3% | 8,5% |
| Ponto · chance | 90–100% | 54 | 95,2% | 22,2% |

## Previsões de volume

1581 pares comuns com volumes de todas as fontes. Prever sempre 0 mm daria erro absoluto médio de 0,154 mm. O viés é previsão menos medição. Os cortes físicos são aplicados ao volume. A mediana dos modelos do Caminho difere do volume condicionado à chuva.

| Volume | Disponíveis | Erro absoluto médio em mm | Viés em mm | Falsos ≥ 0,2 | Perdas ≥ 0,2 | Falsos ≥ 6 | Perdas ≥ 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mediana do Caminho | 1581 | 0,195 | -0,096 | 118 | 55 | 0 | 13 |
| ECMWF | 1581 | 0,295 | 0,019 | 230 | 53 | 4 | 12 |
| GFS | 1581 | 0,233 | -0,051 | 156 | 48 | 0 | 13 |
| ICON | 1581 | 0,245 | -0,036 | 144 | 48 | 1 | 13 |
| UKMO | 1581 | 0,251 | -0,038 | 152 | 52 | 1 | 13 |
| Ponto · volume | 1581 | 0,295 | 0,019 | 230 | 53 | 4 | 12 |

Horas próximas podem compartilhar a mesma tempestade. Os aplicativos e as fontes também compartilham modelos. Os resultados não alteram pesos nem permitem escolher um vencedor com base em poucos episódios.

A [comparação retrospectiva do WeatherNext 3](operational.md) usa volumes com emissão desconhecida. O [Google Weather](external.md) tem um teste de minutos com alvo próprio. Consulte o [protocolo privado](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROSPECTIVO.md) para outras comparações.

[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PARES.md) · [Resultados agregados por fonte em JSON](paired.json) · [Casos extremos](extremes.md)
