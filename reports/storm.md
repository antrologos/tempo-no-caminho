# As pancadas ajudam a prever 6 mm ou mais em uma hora?

Corte em 2026-12-20T18:14:19Z UTC. Há 180 registros aguardando o fim da hora. Ensaio exploratório sem alteração nos aplicativos.

O sinal adicional exige que ao menos dois dos quatro modelos indiquem simultaneamente ar úmido, energia para convecção e pancadas ou trovoadas. Mantemos o sinal do Caminho quando a chance de chuva intensa atinge 30%. Cada tabela compara os mesmos pontos e horas.

## Previsões registradas com antecedência

De 0 combinações de estação e hora, 0 tinham registro e 0 tinham medição. Houve 0 ocorrências medidas.

Aguardando pares completos.

## Reconstrução inicial com previsões arquivadas

A regra foi proposta depois dessas medições. O resultado serve apenas para exploração.

De 2340 combinações de estação e hora, 2340 tinham registro e 1726 tinham medição. Houve 13 ocorrências medidas.

| Sinal | Pares | Acertos de chuva intensa | Perdas | Falsos avisos |
|---|---:|---:|---:|---:|
| Caminho · 30% | 1726 | 0 | 13 | 0 |
| Caminho + sinal convectivo | 1726 | 0 | 13 | 23 |

Os pares cobrem 2 dias UTC. As ocorrências se distribuem por 2 dias e 7 estações. Várias horas podem pertencer ao mesmo episódio.

### Quando os quatro modelos previram menos de 6 mm

| Sinal | Pares | Acertos de chuva intensa | Perdas | Falsos avisos |
|---|---:|---:|---:|---:|
| Caminho · 30% | 1719 | 0 | 12 | 0 |
| Caminho + sinal convectivo | 1719 | 0 | 12 | 22 |

### O que muda ao retirar uma exigência?

| Sinal | Pares | Acertos de chuva intensa | Perdas | Falsos avisos |
|---|---:|---:|---:|---:|
| Caminho · 30% | 1726 | 0 | 13 | 0 |
| Algum modelo ≥ 6 mm | 1726 | 1 | 12 | 6 |
| Caminho + sinal convectivo | 1726 | 0 | 13 | 23 |
| Sem CAPE | 1726 | 0 | 13 | 61 |
| Sem umidade | 1726 | 2 | 11 | 36 |
| Sem pancadas e trovoadas | 1726 | 6 | 7 | 631 |

Ausências ficam fora da comparação. A série do Cemaden é provisória. Os modelos compartilham informações e seu grau de concordância não representa uma probabilidade.

[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/TEMPESTADES.md) · [Casos, lacunas e indicadores](storm.json)
