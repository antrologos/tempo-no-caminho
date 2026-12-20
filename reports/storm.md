# As pancadas ajudam a prever 6 mm ou mais em uma hora?

Corte em 2026-12-20T20:44:05Z UTC. Há 270 registros aguardando o fim da hora. Ensaio exploratório sem alteração nos aplicativos.

O sinal adicional exige que ao menos dois dos quatro modelos indiquem simultaneamente ar úmido, energia para convecção e pancadas ou trovoadas. Mantemos o sinal do Caminho quando a chance de chuva intensa atinge 30%. Cada tabela compara os mesmos pontos e horas.

## Previsões registradas com antecedência

De 90 combinações de estação e hora, 90 tinham registro e 4 tinham medição. Houve 0 ocorrências medidas.

| Sinal | Pares | Acertos de chuva intensa | Perdas | Falsos avisos |
|---|---:|---:|---:|---:|
| Caminho · 30% | 4 | 0 | 0 | 0 |
| Caminho + sinal convectivo | 4 | 0 | 0 | 1 |

Os pares cobrem 1 dias UTC. As ocorrências se distribuem por 0 dias e 0 estações. Várias horas podem pertencer ao mesmo episódio.

### Quando os quatro modelos previram menos de 6 mm

| Sinal | Pares | Acertos de chuva intensa | Perdas | Falsos avisos |
|---|---:|---:|---:|---:|
| Caminho · 30% | 4 | 0 | 0 | 0 |
| Caminho + sinal convectivo | 4 | 0 | 0 | 1 |

### O que muda ao retirar uma exigência?

| Sinal | Pares | Acertos de chuva intensa | Perdas | Falsos avisos |
|---|---:|---:|---:|---:|
| Caminho · 30% | 4 | 0 | 0 | 0 |
| Algum modelo ≥ 6 mm | 4 | 0 | 0 | 0 |
| Caminho + sinal convectivo | 4 | 0 | 0 | 1 |
| Sem CAPE | 4 | 0 | 0 | 2 |
| Sem umidade | 4 | 0 | 0 | 1 |
| Sem pancadas e trovoadas | 4 | 0 | 0 | 4 |

### Movimento da chuva e raios no GOES-19

Simulação conjunta das emissões antecipadas na hora cheia. Exige registros válidos de raios, advecção e persistência. O movimento da chuva estimada sob as nuvens não mede a altura ou o resfriamento do topo.

Ainda não há pares válidos com as duas fontes de satélite.

## Reconstrução inicial com previsões arquivadas

A regra foi proposta depois dessas medições. O resultado serve apenas para exploração.

De 2430 combinações de estação e hora, 2430 tinham registro e 1814 tinham medição. Houve 13 ocorrências medidas.

| Sinal | Pares | Acertos de chuva intensa | Perdas | Falsos avisos |
|---|---:|---:|---:|---:|
| Caminho · 30% | 1814 | 0 | 13 | 0 |
| Caminho + sinal convectivo | 1814 | 0 | 13 | 28 |

Os pares cobrem 2 dias UTC. As ocorrências se distribuem por 2 dias e 7 estações. Várias horas podem pertencer ao mesmo episódio.

### Quando os quatro modelos previram menos de 6 mm

| Sinal | Pares | Acertos de chuva intensa | Perdas | Falsos avisos |
|---|---:|---:|---:|---:|
| Caminho · 30% | 1806 | 0 | 12 | 0 |
| Caminho + sinal convectivo | 1806 | 0 | 12 | 27 |

### O que muda ao retirar uma exigência?

| Sinal | Pares | Acertos de chuva intensa | Perdas | Falsos avisos |
|---|---:|---:|---:|---:|
| Caminho · 30% | 1814 | 0 | 13 | 0 |
| Algum modelo ≥ 6 mm | 1814 | 1 | 12 | 7 |
| Caminho + sinal convectivo | 1814 | 0 | 13 | 28 |
| Sem CAPE | 1814 | 0 | 13 | 70 |
| Sem umidade | 1814 | 2 | 11 | 43 |
| Sem pancadas e trovoadas | 1814 | 6 | 7 | 645 |

Ausências ficam fora da comparação. A série do Cemaden é provisória. Os modelos compartilham informações e seu grau de concordância não representa uma probabilidade.

[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/TEMPESTADES.md) · [Casos, lacunas e indicadores](storm.json)
