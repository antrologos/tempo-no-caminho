# O WeatherNext 3 ajuda a errar menos nos avisos de chuva?

20/12/2026 · [Protocolo](PROTOCOLO-WN3.md) · [Dados e datas exatas](comparacao-wn3.json) · [Reprodução](README.md#ampliação-do-weathernext-3)

**A combinação não reduziu simultaneamente os dois tipos de erro neste recorte.** A prova principal usa 16.643 pares de 504 estações entre julho e novembro de 2026. Choveu em 1.237 deles. Cada caso corresponde a uma estação durante uma hora. Foram simulados avisos para pelo menos 0,2 mm de chuva, com limite de 30% de probabilidade para os dois modelos.

| Ajuste | Avisos | Acertos de chuva | Falsos | Perdas | % dos avisos falsos | % das chuvas detectadas | Brier ↓ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GFS | 464 | 179 | 285 | 1.058 | 61,4% | 14,5% | 0,060393 |
| GFS + WeatherNext 3 | 867 | 457 | 410 | 780 | 47,3% | 36,9% | 0,052904 |
| Combinação com mesma quantidade de avisos | 464 | 239 | 225 | 998 | 48,5% | 19,3% | 0,052904 |
| Combinação com limite definido no 1º semestre | 315 | 207 | 108 | 1.030 | 34,3% | 16,7% | 0,052904 |

**O que mudou nas mesmas horas.** A combinação recuperou 304 chuvas perdidas pelo GFS e deixou escapar 26 que ele detectava. Evitou 144 avisos falsos e criou 269 novos. A proporção de avisos falsos e a quantidade de falsos avisos respondem a perguntas diferentes. A proporção pode cair mesmo com aumento da quantidade.

## Até onde vai a evidência

As diferenças têm o sinal da combinação menos o GFS. Valores negativos favorecem a combinação. Os intervalos são para a variação **a cada mil horas avaliadas**. Reamostramos em pares 11 blocos de duas semanas. Os intervalos bilaterais de 97,5% protegem a conclusão conjunta sobre dois tipos de erro no teste principal. Os outros testes são exploratórios.

| Regra | Δ falsos | Intervalo por mil | Δ perdas | Intervalo por mil |
| --- | ---: | ---: | ---: | ---: |
| 30% nos dois modelos | 125 | -0,001 a 17,105 | -278 | -25,252 a -8,293 |
| Mesma quantidade | -60 | -5,630 a -1,632 | -60 | -5,630 a -1,632 |
| Limite do primeiro semestre | -177 | -16,064 a -5,775 | -28 | -4,720 a 0,585 |

- **Mesma quantidade de avisos.** Para cada horário de previsão, a combinação escolhe os pontos de maior risco, mantendo a quantidade de avisos do GFS. Há evidência de redução dos dois erros neste recorte. Cada acerto a mais necessariamente retira um falso e uma perda. Houve empate na fronteira em 12 grupos. Essa simulação mede a capacidade de ordenar riscos e depende do conjunto de estações avaliadas.
- **Limite do primeiro semestre.** Em 14.790 casos anteriores, fora das áreas reservadas, o limite de 42,0% gerou 318 avisos da combinação ante 317 do GFS a 30%. Esse limite ficou fixo para julho a novembro. As duas contagens caíram na amostra, mas a incerteza impede confirmar melhora conjunta.
- **Qualidade das probabilidades.** A diferença de Brier foi -0,007490 com intervalo de 95% de -0,009757 a -0,005342. Menor é melhor. A pontuação mede o erro das probabilidades em todas as horas, inclusive as secas. Ela não garante melhores decisões em um limite específico.

## Combinar ou usar uma fonte sozinha?

Resultados nas mesmas horas da prova principal, com o corte de 30%. O WeatherNext 3 isolado usa a média e o percentil 90 como entradas de uma calibração experimental. O GFS com treino ampliado usa 2.832.822 exemplos. As outras três versões usam 31.494 cada.

| Versão | Avisos | Acertos de chuva | Falsos | Perdas | % dos avisos falsos | % das chuvas detectadas | Brier ↓ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GFS · treino nos mesmos pares | 464 | 179 | 285 | 1.058 | 61,4% | 14,5% | 0,060393 |
| GFS · treino com todas as horas disponíveis | 848 | 342 | 506 | 895 | 59,7% | 27,6% | 0,058595 |
| Apenas WeatherNext 3 calibrado | 988 | 498 | 490 | 739 | 49,6% | 40,3% | 0,052244 |
| GFS + WeatherNext 3 | 867 | 457 | 410 | 780 | 47,3% | 36,9% | 0,052904 |

Contra o GFS de treino ampliado, as diferenças de contagem foram -96 falsos e -115 perdas. O intervalo dos falsos foi de -18,153 a 7,765 por mil. Contra o WeatherNext 3 isolado, as diferenças foram -80 falsos e 41 perdas. A diferença de Brier frente a ele tem intervalo de -0,000336 a 0,001832.

## Onde a combinação melhora ou piora

| Recorte | Horas | Chuvas | Falsos GFS | Falsos combinação | Perdas GFS | Perdas combinação | Δ falsos | Δ perdas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Todas as horas novas de 2026 | 35.474 | 2.838 | 577 | 1.054 | 2.526 | 1.921 | 477 | -605 |
| Ciclos de janeiro a junho | 18.831 | 1.601 | 292 | 644 | 1.468 | 1.141 | 352 | -327 |
| Ciclos de julho a novembro | 16.643 | 1.237 | 285 | 410 | 1.058 | 780 | 125 | -278 |
| Setembro a novembro | 9.781 | 798 | 196 | 293 | 704 | 543 | 97 | -161 |
| Áreas fora da reserva, jul–nov | 13.088 | 965 | 214 | 341 | 842 | 624 | 127 | -218 |
| Áreas reservadas, jul–nov | 3.555 | 272 | 71 | 69 | 216 | 156 | -2 | -60 |
| Triagem adicional de zeros, jul–nov | 16.218 | 1.237 | 285 | 409 | 1.058 | 780 | 124 | -278 |
| Treino só no primeiro semestre, jul–nov | 16.643 | 1.237 | 238 | 325 | 1.085 | 835 | 87 | -250 |

O diagnóstico com limite de 42,0% variou entre locais. Nas áreas reservadas, a diferença foi de -51 avisos falsos e 5 perdas. Uma redução na soma nacional pode esconder piora em parte das estações.

### Prazo desde a inicialização e término da hora prevista, julho a novembro

| Recorte | Horas | Chuvas | Falsos GFS | Falsos combinação | Perdas GFS | Perdas combinação | Δ falsos | Δ perdas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| +12 h · término às 12 UTC | 2.042 | 172 | 52 | 51 | 117 | 82 | -1 | -35 |
| +18 h · término às 18 UTC | 2.004 | 165 | 62 | 123 | 122 | 87 | 61 | -35 |
| +30 h · término às 06 UTC | 2.361 | 188 | 25 | 37 | 171 | 116 | 12 | -55 |
| +39 h · término às 15 UTC | 2.017 | 99 | 23 | 14 | 91 | 85 | -9 | -6 |
| +48 h · término às 00 UTC | 1.967 | 137 | 38 | 34 | 120 | 103 | -4 | -17 |
| +57 h · término às 09 UTC | 1.969 | 167 | 18 | 21 | 155 | 115 | 3 | -40 |
| +69 h · término às 21 UTC | 2.388 | 140 | 33 | 73 | 133 | 114 | 40 | -19 |
| +78 h · término às 06 UTC | 1.895 | 169 | 34 | 57 | 149 | 78 | 23 | -71 |

Todos os ciclos começaram às 00 UTC. O prazo e o horário do dia variam juntos. A publicação prevista pelo Google ocorre cerca de 7h45 depois da inicialização. Um prazo nominal de 12 horas representa cerca de 3h15 até o início da hora prevista, antes de outros atrasos.

### Regiões, julho a novembro

| Recorte | Horas | Chuvas | Falsos GFS | Falsos combinação | Perdas GFS | Perdas combinação | Δ falsos | Δ perdas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N | 1.683 | 41 | 1 | 17 | 38 | 38 | 16 | 0 |
| NE | 2.608 | 88 | 6 | 45 | 85 | 68 | 39 | -17 |
| CO | 3.474 | 189 | 9 | 32 | 186 | 161 | 23 | -25 |
| SE | 4.716 | 411 | 57 | 103 | 389 | 328 | 46 | -61 |
| S | 4.162 | 508 | 212 | 213 | 360 | 185 | 1 | -175 |

Os totais nacionais dão o mesmo peso a cada par disponível. A amostra concentra mais observações nas regiões com mais estações em funcionamento. Ver também os recortes por mês e hora solar no arquivo de dados.

### Mudança de limite de aviso, julho a novembro

| Recorte | Horas | Chuvas | Falsos GFS | Falsos combinação | Perdas GFS | Perdas combinação | Δ falsos | Δ perdas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10,0% | 16.643 | 1.237 | 2.398 | 2.137 | 456 | 335 | -261 | -121 |
| 20,0% | 16.643 | 1.237 | 919 | 988 | 782 | 540 | 69 | -242 |
| 30,0% | 16.643 | 1.237 | 285 | 410 | 1.058 | 780 | 125 | -278 |
| 40,0% | 16.643 | 1.237 | 73 | 127 | 1.164 | 1.006 | 54 | -158 |
| 50,0% | 16.643 | 1.237 | 0 | 35 | 1.237 | 1.173 | 35 | -64 |

### Pancadas de pelo menos 6 mm em uma hora, julho a novembro

Foram medidas 108 pancadas. A coluna de chuvas nesta tabela conta somente os eventos com pelo menos 6 mm. O limite de 30% pode deixar de sinalizar fenômenos raros.

| Recorte | Horas | Chuvas | Falsos GFS | Falsos combinação | Perdas GFS | Perdas combinação | Δ falsos | Δ perdas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,0% | 16.643 | 108 | 2.392 | 2.454 | 42 | 18 | 62 | -24 |
| 2,0% | 16.643 | 108 | 1.466 | 1.431 | 58 | 31 | -35 | -27 |
| 5,0% | 16.643 | 108 | 261 | 606 | 100 | 57 | 345 | -43 |
| 10,0% | 16.643 | 108 | 3 | 122 | 108 | 96 | 119 | -12 |
| 30,0% | 16.643 | 108 | 0 | 0 | 108 | 108 | 0 | 0 |

## O que aconteceu com o piloto de 24 horas?

Com o calendário ampliado do GFS, o protocolo do [piloto](RESULTADOS.md) tem 10 datas de prova após duas iniciais de treino. Em cada rodada, os dois ajustes usam os mesmos casos anteriores de +24 h. O treino desse exercício é progressivo. Ele não se mistura ao treino fixo de 2024–2025 nem ao teste principal. Não some as tabelas.

| Área | Modelo | Horas | Chuvas | Detecções | Falsos | Perdas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Locais conhecidos | GFS | 2.857 | 204 | 45 | 86 | 159 |
| Locais conhecidos | GFS + WeatherNext 3 | 2.857 | 204 | 59 | 78 | 145 |
| Áreas reservadas | GFS | 793 | 38 | 6 | 23 | 32 |
| Áreas reservadas | GFS + WeatherNext 3 | 793 | 38 | 11 | 27 | 27 |

## O que foi possível recuperar

Calendário completo · 199 de 199 horários do WeatherNext 3 e 153 ciclos semanais do GFS. A base anual de treino de 2024 e 2025 tem 105 ciclos. Os 47 ciclos novos de 2026 forneceram 35.474 pares em 530 estações. A prova de julho a novembro abrange 21 ciclos. As datas de 24 h do [piloto anterior](RESULTADOS.md) ficaram fora deste ensaio. As observações são do INMET, sujeitas a revisões e lacunas. Os medidores não foram substituídos por previsões.

A série anterior ao lançamento do modelo foi reconstruída. Mesmo para datas posteriores, o arquivo não comprova entrega antecipada. Os resultados dizem respeito a estações e horas amostradas, sem avaliação direta de viagens ou dos avisos vistos pelos usuários. Nenhum peso ou limite dos aplicativos foi alterado.

[NOAA NWS NCEP GFS data processed by dynamical.org from NOAA Open Data Dissemination archives.](https://dynamical.org/catalog/noaa-gfs-forecast/) [Google WeatherNext 3 from dynamical.org.](https://doi.org/10.5281/zenodo.18777399) Recortes históricos, conversão para mm e agregações sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
