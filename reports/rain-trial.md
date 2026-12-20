# A combinação reduz os dois erros de chuva?

**Aguardando o início.** Prova de 2026-12-21T00:00:00Z até 2027-03-15T00:00:00Z, com leitura em 2027-03-22T00:00:00Z. O último instante de cada intervalo é exclusivo. Nenhuma troca automática nos aplicativos.

[Protocolo registrado antes da coleta](https://github.com/antrologos/tempo-no-caminho/blob/10098eb/lab/PROVA_CONJUNTA.md)

## Diagnóstico separado dos dados abertos

De 2026-12-19T16:00:00Z a 2026-12-20T22:53:39Z. Chuva de pelo menos 0,2 mm em uma hora. Cada aplicativo enfrenta o GFS Seamless com ajuste NOAA e a média das duas probabilidades. A última coluna conta chuva de 6 mm ou mais sem aviso de qualquer chuva. Os cortes de alerta são de 30%, exceto para o GFS isolado, que usa 33%.

### Caminho

De 2700 previsões do aplicativo, 1570 tinham as cinco horas do GFS e 1260 também tinham medição. São 18 horários, 74 ocorrências de chuva e 9 de chuva forte. O Ponto originalmente estima mais de 0,1 mm.

| Regra simulada | Brier | Detectadas | Falsos | Perdas | Fortes perdidas |
|---|---:|---:|---:|---:|---:|
| Caminho | 0.08470 | 50 | 255 | 24 | 1 |
| GFS | 0.05074 | 5 | 10 | 69 | 9 |
| GFS por ordem de risco | — | 49 | 264 | 25 | 2 |
| Média | 0.05753 | 39 | 131 | 35 | 3 |
| Média por ordem de risco | — | 56 | 253 | 18 | 1 |

### Ponto

De 2700 previsões do aplicativo, 1570 tinham as cinco horas do GFS e 1260 também tinham medição. São 18 horários, 74 ocorrências de chuva e 9 de chuva forte. O Ponto originalmente estima mais de 0,1 mm.

| Regra simulada | Brier | Detectadas | Falsos | Perdas | Fortes perdidas |
|---|---:|---:|---:|---:|---:|
| Ponto | 0.17709 | 57 | 450 | 17 | 0 |
| GFS | 0.05074 | 5 | 10 | 69 | 9 |
| GFS por ordem de risco | — | 60 | 456 | 14 | 1 |
| Média | 0.08127 | 51 | 289 | 23 | 0 |
| Média por ordem de risco | — | 62 | 447 | 12 | 0 |

A ordenação preserva o número de avisos do aplicativo em cada rede, lote e hora **antes** da conferência. Como faltam medições, os totais avaliados podem diferir. Desempate pelo identificador da estação. O Brier avalia as probabilidades originais. Classificar estações entre si é um diagnóstico, sem aplicação automática em um endereço individual. Este recorte móvel não constitui prova de ganho.

[Ver os dados agregados](rain-trial.json)

INMET. Open-Meteo (https://open-meteo.com/), horários alinhados e erros agregados. Dados históricos sob CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Google DeepMind WeatherNext 3 via Open-Meteo. © 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.
