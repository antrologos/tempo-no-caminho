# Chuva horária em estações brasileiras

[Resultados e decisão](RESULTADOS.md) · [Totais e calendário em JSON](resultado.json) · [Laboratório em operação](../README.md)

A pergunta é se usar mais anos ou combinar fontes ajuda a identificar a chuva em outra data e em outra localidade. Estes testes reconstruíram previsões pelo ciclo de origem. Não há registro de quando cada campo foi publicado ou de qual versão o aplicativo teria recebido. A comparação mede modelos experimentais em pontos fixos. Ela não reproduz a viagem de um usuário.

## O que entra na conta

1. Os [arquivos anuais do INMET](https://portal.inmet.gov.br/dadoshistoricos) fornecem leituras horárias até 30/11/2026 às 23 UTC. A referência é a localização mais recente de cada código. Descartamos anos com mudança de UF, distância superior a 1 km ou variação de altitude conhecida acima de 100 m. Uma hora duplicada, inválida, ausente ou fora de 0 a 300 mm fica sem medição. A triagem remove pelo menos 24 leituras horárias consecutivas com o mesmo valor positivo e séries anuais inteiramente zeradas com ao menos 2.160 leituras válidas. O arquivo local `gauges.json` explica as exclusões por estação e ano.
2. Para avaliar a influência de possíveis sensores defeituosos, repetimos o treino e a prova excluindo também séries anuais mais curtas só com zeros e sequências de pelo menos 90 dias ininterruptos de zeros. Uma seca verdadeira pode passar nesse filtro. Por isso essa repetição é apenas uma análise de sensibilidade.
3. Usamos a célula mais próxima de cada estação, o ciclo das segundas às 00 UTC e a chuva da hora **encerrada** no instante da medição. Um prazo de 24 horas corresponde à chuva das 23 às 00 UTC. As taxas médias de cada hora em kg/m²/s são multiplicadas por 3.600. Para o [GFS](https://dynamical.org/catalog/noaa-gfs-forecast/) de 0,25° lemos os prazos de 1 a 104 h e pontuamos de 7 a 96 h. A janela evita contagem duplicada e permite comparar vizinhas da mesma rodada. Não cobre fins de semana. A data do ciclo é a origem do prazo. A hora de entrega ao público pode ser posterior.
4. Para o [WeatherNext 3](https://dynamical.org/catalog/google-weathernext3-forecast-15-day-0-1-degree-virtual/) de 0,1° a amostra predefinida usa 12 segundas de 2026 e o prazo de 24 h. O recorte limita o volume de download. Comparamos **médias** em milímetros com a chuva medida e, separadamente, contamos quantas observações ultrapassam o percentil 90. Esse percentil é um valor em mm. Não fornece por si só a chance de chover. A comparação direta com GFS exige o mesmo ciclo, estação, hora e medição válida.
5. O GEFS é uma extensão opcional. A média do conjunto NOAA em blocos de seis horas descreve o ambiente daquela hora. Não repartimos a chuva igualmente entre as horas. Só comparamos as variantes com e sem GEFS na interseção completa das duas fontes. As duas usam o mesmo treino e teste. A coleta inicial incompleta ficou fora do resultado publicado.

## Como funciona o ajuste

O desfecho é atingir pelo menos 0,2 mm ou 6 mm em uma hora, em duas análises separadas. São definições de pesquisa. Não são critérios de segurança pública. Em cada nível, a estimativa bayesiana empírica é `(eventos + força × probabilidade do grupo anterior) / (casos + força)`. A taxa inicial é `(eventos + 1) / (casos + 2)`. Em grupos pequenos a estimativa conserva mais da informação geral. Um grupo vazio herda a probabilidade anterior. O ajuste estima a frequência de eventos, sem estimar uma distribuição posterior completa dos parâmetros.

A versão nacional usa só a faixa de volume prevista pelo GFS. A versão completa acrescenta o máximo previsto em cinco horas centradas no alvo, macrorregião, prazo em dias, estação do ano (dez–fev, mar–mai, jun–ago, set–nov) e períodos de seis horas solares locais. A hora solar média é aproximada pela longitude no meio do intervalo. As horas vizinhas são **previsões do mesmo ciclo**, nunca medições vizinhas. Faixas e forças fixas estão em [study.py](study.py). O ganho da versão completa reúne todos esses fatores. O sistema não permite que a chance de 6 mm supere a de 0,2 mm.

- Treinos de 12 e 24 meses usam medições encerradas em 2025 e em 2024–25, respectivamente. Os testes só usam ciclos a partir de 05/01/2026. Um terceiro treino aparece como `historical` se houver pares anteriores a 2024. Meses acrescentados não alteram o corte dos outros dois.
- A função `reserved` usa apenas a posição da célula do GFS para reservar aproximadamente um quinto das quadrículas de 1°. Nenhuma delas fornece medições para o treino. O teste temporal exige que a estação apareça em ambos os treinos. O geográfico usa as quadrículas reservadas em datas futuras. Estações próximas em lados opostos de uma fronteira ainda podem compartilhar o mesmo sistema meteorológico.
- O experimento adicional com WeatherNext 3 refaz o treino **apenas nos pares comuns**. Em cada data após as duas primeiras rodadas comuns, compara o ajuste GFS com outro que inclui a média e o P90 do WeatherNext 3. Só usa medições anteriores ao ciclo, sempre fora das áreas reservadas. Os dados desse exercício de 2026 nunca entram nos modelos de 12 e 24 meses. A amostra é pequena e as datas se repetem entre os experimentos.
- O erro de Brier é a média de `(probabilidade − evento)²`, com evento igual a 0 ou 1. Quanto menor, melhor. A simulação inicial acende o aviso a partir de 30%. Outros cortes em `cutoffs` mostram o custo de baixar ou subir a exigência. Nenhum é selecionado automaticamente.
- Para a diferença de Brier entre 24 e 12 meses, reamostramos em conjunto as rodadas em blocos de quatro semanas de calendário, 2.000 vezes, com semente fixa e modelos já ajustados. Os percentis 2,5 e 97,5 são aproximados. Poucos blocos, revisões dos arquivos, variações de cobertura e a dependência entre estações limitam a interpretação. Cada par válido tem o mesmo peso. Revisitar estes resultados para mudar regras exige uma prova futura em outras datas.

## Reproduzir

Use Python 3.12 em um ambiente virtual e uma pasta fora do repositório. Baixe os ZIPs anuais oficiais, sem descompactar. O ZIP de 2026 pode receber revisões. Confira os SHA-256 em `inmet.years` antes de comparar resultados. O código dos aplicativos e os agendamentos do GitHub não executam este estudo. A primeira reprodução baixa centenas de MB por fonte pública, sem chamadas à Weather API, ao Open-Meteo ou ao BigQuery.

```sh
python3 -m pip install numpy==2.5.5 icechunk==2.5.0 zarr==3.4.2
D="$HOME/chuva-retrospectiva"
python3 -m lab.retrospective.gauges --out "$D" "$D/2024.zip" "$D/2025.zip" "$D/2026.zip"
python3 -m lab.retrospective.gfs --stations "$D/stations.csv" --output "$D/gfs.npz" \
  --snapshot PZ7PP2KEKZEYXKE2QHE0 --cache "$D/rows" --calendar lab/retrospective/resultado.json
python3 -m lab.retrospective.wn3 --stations "$D/stations.csv" --output "$D/wn3.npz" \
  --snapshot XJ1DB1TAKWPH838SH8Y0
python3 -m lab.retrospective.study --data "$D"
python3 -m unittest discover -s lab/retrospective -t .
```

O último cálculo dispensa rede e grava `resultado.json` e `model-gfs.json` na pasta local. Sem `wn3.npz`, a seção correspondente fica ausente. O GFS mantém o cache por versão, grade e rodada. Use `--offline` no coletor GFS para conferir o cache sem consulta remota. Para atualizar até novembro, remova `--calendar`. Não confunda datas do calendário planejado com rodadas realmente recuperadas.

**Anos adicionais.** O catálogo do GFS inicia em 01/05/2021. Para ampliar, coloque os arquivos de 2021, 2022 e 2023 em ordem antes dos três ZIPs no comando de estações. Use `--start 2021-05-01` no GFS e remova `--calendar`. Os anos precisam ser consecutivos e o esquema de cada arquivo é verificado. Alterações de modelo e de estação ao longo dos anos podem reduzir a utilidade de observações mais antigas. A duração efetivamente avaliada aparece nos resultados.

**Ensaio opcional.** Instale `eccodes==2.50.1`, execute `python3 -m lab.retrospective.gefs --stations "$D/stations.csv" --cache "$D/gefs" --output "$D/gefs.npz"` e acrescente `--gefs "$D/gefs.npz"` ao comando do estudo. São no máximo 574 campos no calendário padrão, com índice e faixa GRIB por campo. Pode haver pausas por indisponibilidade. Repita com o mesmo cache para retomar. O arquivo de saída registra o hash de cada campo recuperado. [Arquivo NOAA GEFS](https://registry.opendata.aws/noaa-gefs/).

## Créditos e acesso

- INMET, Banco de Dados Meteorológicos. Os relatórios publicam totais. Os ZIPs e séries das estações ficam no ambiente de análise.
- NOAA NWS NCEP GFS data processed by dynamical.org from NOAA Open Data Dissemination archives.
- [Google WeatherNext 3 from dynamical.org.](https://doi.org/10.5281/zenodo.18777399) © 2024–2026 Google LLC. Apenas histórico com hora de validade encerrada há pelo menos uma hora, segundo os [termos da fonte](https://developers.google.com/weathernext/guides/disclaimers).
- Os campos históricos de dynamical.org sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) foram recortados no espaço e no tempo, convertidos para mm e agregados para análise. [Alternativa com acesso direto ao Google](../direct/ESTATISTICAS.md) · [Regras separadas da Google Weather API](../EXTERNAS.md).
