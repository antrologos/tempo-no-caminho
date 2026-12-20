# O que o WeatherNext 3 acrescenta à detecção de chuva?

Corte exclusivo em 2026-12-20T22:53:23Z. Chuva significa pelo menos 0,2 mm na hora e chuva forte, pelo menos 6 mm. As duas análises podem conter as mesmas estações e horas. Não some seus totais. São diagnósticos exploratórios, sem treinamento, escolha de pesos ou alteração de avisos.

**Chuva forte.** O que mudaria se aceitássemos um sinal do P90 a partir de 6 mm, além dos avisos simulados do Caminho a partir de 30%? O traço indica ausência de pares.

| Origem do WeatherNext 3 | Pares | Fortes medidas | Novos acertos | Novos falsos | Ainda perdidas |
|---|---:|---:|---:|---:|---:|
| Consulta antecipada confirmada | — | — | — | — | — |
| Histórico posterior | 1945 | 13 | 2 | 8 | 11 |

## Consulta antecipada com recibo confirmado

Recibos com prazo vencido (4) distribuídos por blocos idênticos (0), alterados (4), incompletos (0) e sem histórico (0). Há 56 recibos pendentes e 0 tentativas sem recibo. As tentativas maduras abrangem 40 combinações de estação e hora.

A coleta em grupos de dez locais registrou respostas recuperadas na segunda tentativa (1) e falhas finais (0, incluindo 0 após repetição). As falhas sem resposta ficam fora da contagem de recibos por hora.

**Risco de viés de seleção.** A mudança de um único campo em uma das dez estações elimina o bloco. Isso pode favorecer tempo estável. O relógio do coletor não certifica a emissão do fornecedor. A decisão aberta precisa estar a até 30 minutos do recibo.

### O ajuste congelado do WeatherNext 3 reduziria os dois erros?

O teste exige que as duas previsões tenham sido registradas a partir de 2026-12-20T20:00:00Z. O piloto anterior fica separado. O WeatherNext 3 isolado usa a média e o percentil 90 de chuva. Os coeficientes foram estimados com dados de 2024–2025. Os cortes para chuva, escolhidos com dados do primeiro semestre de 2026, são 45,0% para WN3 isolado e 46,0% para a combinação.

**Transferência exploratória.** O ajuste treinado com GFS da NOAA recebe aqui outro produto, o GFS Seamless do Open-Meteo. Combinamos a média do WN3 com o volume do GFS na hora e seu máximo entre duas horas antes e duas depois. As cinco previsões precisam estar completas no mesmo lote e estação. Exigimos que as cinco horas comecem depois da coleta, o que pode excluir os primeiros horários. O recibo não identifica o ciclo de emissão. A janela de até seis horas após a coleta difere dos prazos do treino.

A chance de chuva forte é a chance de chuva multiplicada pela chance de atingir 6 mm se chover. Testamos o risco de chuva forte a 5% e 30% separadamente.

**Ainda sem pares após a fixação da regra.** O efeito nos avisos continua indeterminado.

#### Os cinco métodos nas mesmas estações e horas

Esta comparação exige recibo e fotografia aberta registrados a partir de 2026-12-21T00:00:00Z. Aplicamos ao GFS Seamless o ajuste treinado com o GFS da NOAA, usando o volume da hora e o pico de cinco horas. A combinação acrescenta a média do WeatherNext 3.

Ainda sem recibos com prazo vencido neste período. Os cortes são 30,0% para os dois aplicativos, 33,0% para o GFS, 45,0% para o WeatherNext 3 e 46,0% para a combinação.

#### O ajuste regional melhora a previsão de chuva?

Previsões novas desde 2026-12-20T23:00:00Z. Cada linha usa os mesmos locais e horas para as duas regras. As diferenças são do regional menos o nacional. O JSON mostra também as cinco regiões quando há medições.

| Fonte | Pares | Chuvas | Δ falsos | Δ perdas | Δ Brier |
|---|---:|---:|---:|---:|---:|
| WeatherNext 3 | 0 | — | — | — | — |
| WeatherNext 3 e GFS Seamless | 0 | — | — | — | — |

Caminho a 30% usa a probabilidade arquivada de cada evento. As outras referências reproduzem os sinais de intensidade dos dois apps com fontes abertas na estação. Uma pancada breve pode gerar um sinal forte e acumular menos de 6 mm na hora. O ensaio não inclui Google Weather, GPS ou sons da navegação. O JSON separa a combinação por horário de início do intervalo (faixas de seis horas em UTC) e pela antecedência entre a disponibilidade das duas previsões e o início da hora avaliada.

Desde 2026-11-20T22:53:23Z, 0 de 8 medições entraram com os dois volumes abertos e os cinco percentis. Foram 0 estações e 0 horas distintas. A amostra inclui 0 de 1 chuvas e **0 de 0 fortes**.

Ainda sem pares completos. O desempenho continua indeterminado.

## Histórico retrospectivo

**Emissão desconhecida.** O histórico chegou pelo menos uma hora após o fim do intervalo. A comparação com previsões abertas anteriores à hora não demonstra ganho em tempo real.

Desde 2026-12-19T16:00:00Z, 1945 de 1992 medições entraram com os dois volumes abertos e os cinco percentis. Foram 87 estações e 29 horas distintas. A amostra inclui 99 de 103 chuvas e **13 de 13 fortes**.

### O que mudaria ao acrescentar ou trocar um sinal?

Resgates são ocorrências sinalizadas só pelo WeatherNext 3. Falsos extras são os novos falsos avisos ao aceitar qualquer um dos dois sinais. Ao trocar a referência pelo WeatherNext 3, perdem-se os acertos exclusivos da referência e evitam-se seus falsos exclusivos. A coluna Nenhum conta ocorrências perdidas pelos dois.

| mm em 1 h | WN3 | Referência | Pares | Ocorrências | Resgates | Falsos extras | Perdas na troca | Falsos evitados | Nenhum |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| ≥ 0,2 | P50 | Caminho ≥ 30% | 1945 | 99 | 10 | 26 | 36 | 275 | 22 |
| ≥ 0,2 | P75 | Caminho ≥ 30% | 1945 | 99 | 14 | 123 | 19 | 170 | 18 |
| ≥ 0,2 | P90 | Caminho ≥ 30% | 1945 | 99 | 18 | 297 | 7 | 80 | 14 |
| ≥ 0,2 | P90 | Ponto aberto · best_match | 1945 | 99 | 41 | 363 | 1 | 96 | 20 |
| ≥ 0,2 | P90 | Caminho ou Ponto | 1945 | 99 | 16 | 247 | 8 | 148 | 13 |
| ≥ 0,2 | P90 | P90 dos três conjuntos | 1205 | 69 | 2 | 66 | 9 | 194 | 4 |
| ≥ 0,2 | P90 | Qualquer membro | 1205 | 69 | 0 | 0 | 13 | 466 | 0 |
| ≥ 6 | P50 | Caminho ≥ 30% | 1945 | 13 | 0 | 0 | 0 | 0 | 13 |
| ≥ 6 | P75 | Caminho ≥ 30% | 1945 | 13 | 0 | 1 | 0 | 0 | 13 |
| ≥ 6 | P90 | Caminho ≥ 30% | 1945 | 13 | 2 | 8 | 0 | 0 | 11 |
| ≥ 6 | P90 | Ponto aberto · best_match | 1945 | 13 | 2 | 8 | 1 | 4 | 10 |
| ≥ 6 | P90 | Caminho ou Ponto | 1945 | 13 | 2 | 8 | 1 | 4 | 10 |
| ≥ 6 | P90 | P90 dos três conjuntos | 1205 | 11 | 2 | 8 | 0 | 0 | 9 |
| ≥ 6 | P90 | Qualquer membro | 1205 | 11 | 2 | 7 | 0 | 80 | 9 |

Cada linha compara a mesma estação e hora. O Caminho usa a chance arquivada para cada evento. O Ponto usa o volume best_match. Caminho ou Ponto aceita um sinal de qualquer dos dois. Os percentis e cada membro são comparados com o limite em mm. Qualquer membro considera o máximo dos três conjuntos completos. As regras de aviso no celular podem diferir.

### Qual foi o erro de volume?

As oito séries têm 1945 pares em comum, com 99 chuvas e 13 fortes. O erro absoluto médio (MAE) e o viés (previsão menos medição) estão em mm. As colunas de chuva e de chuva forte usam apenas horas com esse volume medido.

| Série | MAE geral | Viés geral | MAE com chuva | MAE nas fortes | Viés nas fortes |
|---|---:|---:|---:|---:|---:|
| Caminho aberto · mediana | 0,193 | -0,067 | 2,607 | 13,469 | -13,469 |
| Ponto aberto · best_match | 0,293 | 0,046 | 2,558 | 12,865 | -12,865 |
| ECMWF | 0,293 | 0,046 | 2,558 | 12,865 | -12,865 |
| GFS | 0,227 | -0,022 | 2,560 | 13,388 | -13,388 |
| ICON | 0,248 | -0,006 | 2,701 | 13,065 | -13,065 |
| UKMO | 0,256 | -0,004 | 2,628 | 13,419 | -13,419 |
| WeatherNext 3 · mediana (P50) | 0,175 | -0,076 | 2,548 | 13,196 | -13,196 |
| WeatherNext 3 · média | 0,240 | 0,009 | 2,447 | 12,742 | -12,742 |

Prever sempre zero daria MAE de 0,139 mm e perderia todas as chuvas. A frequência de horas secas afeta muito o erro geral.

### Como se distribuem os volumes?

Nos 1945 pares, P10–P90 do WeatherNext 3 incluiu 93,4% das medições e 0 de 13 fortes. O P90 pode sinalizar 6 mm e ainda ficar abaixo do volume medido. Faixas largas e zeros repetidos podem elevar a cobertura.

Os três conjuntos completos coincidiram com os cinco percentis em 1205 pares, com 69 chuvas e 11 fortes.

A tabela usa apenas essa interseção. Os valores P10 a P90 são perdas quantílicas médias em mm, menores quando o quantil descreve melhor os dados. A faixa P10–P90 inclui os extremos. A mistura atribui um terço a cada família e divide sua parcela entre seus membros.

| Família | P10 | P25 | P50 | P75 | P90 | Cobertura P10–P90 | Largura média (mm) | Fortes dentro |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WeatherNext 3 | 0,024 | 0,057 | 0,110 | 0,148 | 0,142 | 91,5% | 0,472 | 0/11 |
| Três conjuntos | 0,018 | 0,051 | 0,113 | 0,161 | 0,160 | 95,7% | 0,567 | 0/11 |
| ECMWF · conjunto | 0,038 | 0,077 | 0,137 | 0,173 | 0,164 | 73,8% | 0,529 | 0/11 |
| GFS · conjunto | 0,035 | 0,078 | 0,136 | 0,165 | 0,152 | 80,2% | 0,421 | 0/11 |
| ICON · conjunto | 0,017 | 0,046 | 0,100 | 0,155 | 0,161 | 96,8% | 0,514 | 0/11 |

### Em que faixas os eventos apareceram?

Os cinco percentis só delimitam faixas nominais de excedência. Por exemplo, se P75 fica abaixo do limite e P90 o alcança, a faixa é de 10% a 25% sob quantis exatos. Arredondamento e interpolação podem afetar esses limites. A frequência é a fração efetivamente medida no grupo.

| mm em 1 h | Faixa nominal WN3 | Pares | Ocorrências | Frequência medida |
|---|---|---:|---:|---:|
| ≥ 0,2 | 0–10% | 1270 | 21 | 1,7% |
| ≥ 0,2 | 10–25% | 280 | 16 | 5,7% |
| ≥ 0,2 | 25–50% | 223 | 21 | 9,4% |
| ≥ 0,2 | 50–75% | 110 | 26 | 23,6% |
| ≥ 0,2 | 75–90% | 39 | 5 | 12,8% |
| ≥ 0,2 | 90–100% | 23 | 10 | 43,5% |
| ≥ 6 | 0–10% | 1935 | 11 | 0,6% |
| ≥ 6 | 10–25% | 9 | 2 | 22,2% |
| ≥ 6 | 25–50% | 1 | 0 | 0,0% |

### Chuvas fortes mais recentes

Sinais para 6 mm em uma hora. O traço indica dado ausente. Horas vizinhas podem ser do mesmo episódio.

| Fim UTC | Estação | Medido (mm) | Caminho ≥ 30% | Ponto | Algum membro | WN3 P90 |
|---|---|---:|---:|---:|---:|---:|
| 2026-12-20 15h | IN86857 | 41,60 | não | não | não | não |
| 2026-12-20 13h | IN86857 | 21,60 | não | não | não | não |
| 2026-12-20 12h | IN86857 | 6,20 | não | não | não | não |
| 2026-12-20 09h | IN86857 | 18,20 | não | não | não | sim |
| 2026-12-20 08h | CM9080 | 7,40 | não | não | não | não |
| 2026-12-20 07h | CM9080 | 8,60 | não | não | não | não |
| 2026-12-20 06h | CM9080 | 6,00 | não | não | não | não |
| 2026-12-19 22h | IN86980 | 6,60 | não | não | não | não |
| 2026-12-19 22h | CM3064 | 24,84 | não | sim | — | não |
| 2026-12-19 21h | IN86980 | 7,20 | não | não | — | não |
| 2026-12-19 21h | IN86869 | 7,60 | não | não | não | sim |
| 2026-12-19 19h | CM9091 | 11,00 | não | não | não | não |

[Dados, recortes por rede, região, antecedência e versão](wn_skill.json) · [Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/CONTRIBUICAO.md) · [Recibos e comparação de volumes](external.md)

Medições provisórias do Cemaden e complemento NOAA GHCNh. INMET. Open-Meteo (https://open-meteo.com/), horários alinhados e erros agregados. Dados históricos sob CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Google DeepMind WeatherNext 3 via Open-Meteo. © 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.
