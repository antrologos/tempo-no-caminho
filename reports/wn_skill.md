# O que o WeatherNext 3 acrescenta à detecção de chuva?

Corte exclusivo em 2026-12-20T20:44:38Z. Chuva significa pelo menos 0,2 mm na hora e chuva forte, pelo menos 6 mm. As duas análises podem conter as mesmas estações e horas. Não some seus totais. São diagnósticos exploratórios, sem treinamento, escolha de pesos ou alteração de avisos.

**Chuva forte.** O que mudaria se aceitássemos um sinal do P90 a partir de 6 mm, além dos avisos simulados do Caminho a partir de 30%? O traço indica ausência de pares.

| Origem do WeatherNext 3 | Pares | Fortes medidas | Novos acertos | Novos falsos | Ainda perdidas |
|---|---:|---:|---:|---:|---:|
| Consulta antecipada confirmada | — | — | — | — | — |
| Histórico posterior | 1621 | 13 | 2 | 7 | 11 |

## Consulta antecipada com recibo confirmado

Recibos com prazo vencido (2) distribuídos por blocos idênticos (0), alterados (0), incompletos (0) e sem histórico (2). Há 4 recibos pendentes e 0 tentativas sem recibo. As tentativas maduras abrangem 20 combinações de estação e hora.

**Risco de viés de seleção.** A mudança de um único campo em uma das dez estações elimina o bloco. Isso pode favorecer tempo estável. O relógio do coletor não certifica a emissão do fornecedor. A decisão aberta precisa estar a até 30 minutos do recibo.

### O ajuste congelado do WeatherNext 3 reduziria os dois erros?

O teste exige que as duas previsões tenham sido registradas a partir de 2026-12-20T20:00:00Z. O piloto anterior fica separado. O WeatherNext 3 isolado usa a média e o percentil 90 de chuva. Os coeficientes foram estimados com dados de 2024–2025. Os cortes para chuva, escolhidos com dados do primeiro semestre de 2026, são 45,0% para WN3 isolado e 46,0% para a combinação.

**Transferência exploratória.** O ajuste treinado com GFS da NOAA recebe aqui outro produto, o GFS Seamless do Open-Meteo. Combinamos a média do WN3 com o volume do GFS na hora e seu máximo entre duas horas antes e duas depois. As cinco previsões precisam estar completas no mesmo lote e estação. Exigimos que as cinco horas comecem depois da coleta, o que pode excluir os primeiros horários. O recibo não identifica o ciclo de emissão. A janela de até seis horas após a coleta difere dos prazos do treino.

A chance de chuva forte é a chance de chuva multiplicada pela chance de atingir 6 mm se chover. Testamos o risco de chuva forte a 5% e 30% separadamente.

**Ainda sem pares após a fixação da regra.** O efeito nos avisos continua indeterminado.

Caminho a 30% usa a probabilidade arquivada de cada evento. As outras referências reproduzem os sinais de intensidade dos dois apps com fontes abertas na estação. Uma pancada breve pode gerar um sinal forte e acumular menos de 6 mm na hora. O ensaio não inclui Google Weather, GPS ou sons da navegação. O JSON separa a combinação por horário de início do intervalo (faixas de seis horas em UTC) e pela antecedência entre a disponibilidade das duas previsões e o início da hora avaliada.

## Histórico retrospectivo

**Emissão desconhecida.** O histórico chegou pelo menos uma hora após o fim do intervalo. A comparação com previsões abertas anteriores à hora não demonstra ganho em tempo real.

Desde 2026-12-19T16:00:00Z, 1621 de 1818 medições entraram com os dois volumes abertos e os cinco percentis. Foram 87 estações e 23 horas distintas. A amostra inclui 81 de 86 chuvas e **13 de 13 fortes**.

### O que mudaria ao acrescentar ou trocar um sinal?

Resgates são ocorrências sinalizadas só pelo WeatherNext 3. Falsos extras são os novos falsos avisos ao aceitar qualquer um dos dois sinais. Ao trocar a referência pelo WeatherNext 3, perdem-se os acertos exclusivos da referência e evitam-se seus falsos exclusivos. A coluna Nenhum conta ocorrências perdidas pelos dois.

| mm em 1 h | WN3 | Referência | Pares | Ocorrências | Resgates | Falsos extras | Perdas na troca | Falsos evitados | Nenhum |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| ≥ 0,2 | P50 | Caminho ≥ 30% | 1621 | 81 | 8 | 23 | 28 | 191 | 20 |
| ≥ 0,2 | P75 | Caminho ≥ 30% | 1621 | 81 | 10 | 106 | 17 | 127 | 18 |
| ≥ 0,2 | P90 | Caminho ≥ 30% | 1621 | 81 | 14 | 257 | 7 | 58 | 14 |
| ≥ 0,2 | P90 | Ponto aberto · best_match | 1621 | 81 | 34 | 297 | 1 | 80 | 20 |
| ≥ 0,2 | P90 | Caminho ou Ponto | 1621 | 81 | 13 | 213 | 8 | 114 | 13 |
| ≥ 0,2 | P90 | P90 dos três conjuntos | 972 | 58 | 2 | 64 | 9 | 153 | 4 |
| ≥ 0,2 | P90 | Qualquer membro | 972 | 58 | 0 | 0 | 13 | 398 | 0 |
| ≥ 6 | P50 | Caminho ≥ 30% | 1621 | 13 | 0 | 0 | 0 | 0 | 13 |
| ≥ 6 | P75 | Caminho ≥ 30% | 1621 | 13 | 0 | 1 | 0 | 0 | 13 |
| ≥ 6 | P90 | Caminho ≥ 30% | 1621 | 13 | 2 | 7 | 0 | 0 | 11 |
| ≥ 6 | P90 | Ponto aberto · best_match | 1621 | 13 | 2 | 7 | 1 | 4 | 10 |
| ≥ 6 | P90 | Caminho ou Ponto | 1621 | 13 | 2 | 7 | 1 | 4 | 10 |
| ≥ 6 | P90 | P90 dos três conjuntos | 972 | 11 | 2 | 7 | 0 | 0 | 9 |
| ≥ 6 | P90 | Qualquer membro | 972 | 11 | 2 | 6 | 0 | 55 | 9 |

Cada linha compara a mesma estação e hora. O Caminho usa a chance arquivada para cada evento. O Ponto usa o volume best_match. Caminho ou Ponto aceita um sinal de qualquer dos dois. Os percentis e cada membro são comparados com o limite em mm. Qualquer membro considera o máximo dos três conjuntos completos. As regras de aviso no celular podem diferir.

### Qual foi o erro de volume?

As oito séries têm 1621 pares em comum, com 81 chuvas e 13 fortes. O erro absoluto médio (MAE) e o viés (previsão menos medição) estão em mm. As colunas de chuva e de chuva forte usam apenas horas com esse volume medido.

| Série | MAE geral | Viés geral | MAE com chuva | MAE nas fortes | Viés nas fortes |
|---|---:|---:|---:|---:|---:|
| Caminho aberto · mediana | 0,192 | -0,093 | 2,899 | 13,469 | -13,469 |
| Ponto aberto · best_match | 0,292 | 0,020 | 2,843 | 12,865 | -12,865 |
| ECMWF | 0,292 | 0,020 | 2,843 | 12,865 | -12,865 |
| GFS | 0,231 | -0,048 | 2,892 | 13,388 | -13,388 |
| ICON | 0,244 | -0,032 | 2,980 | 13,065 | -13,065 |
| UKMO | 0,249 | -0,034 | 2,910 | 13,419 | -13,419 |
| WeatherNext 3 · mediana (P50) | 0,182 | -0,094 | 2,859 | 13,196 | -13,196 |
| WeatherNext 3 · média | 0,238 | -0,022 | 2,763 | 12,742 | -12,742 |

Prever sempre zero daria MAE de 0,151 mm e perderia todas as chuvas. A frequência de horas secas afeta muito o erro geral.

### Como se distribuem os volumes?

Nos 1621 pares, P10–P90 do WeatherNext 3 incluiu 93,8% das medições e 0 de 13 fortes. O P90 pode sinalizar 6 mm e ainda ficar abaixo do volume medido. Faixas largas e zeros repetidos podem elevar a cobertura.

Os três conjuntos completos coincidiram com os cinco percentis em 972 pares, com 58 chuvas e 11 fortes.

A tabela usa apenas essa interseção. Os valores P10 a P90 são perdas quantílicas médias em mm, menores quando o quantil descreve melhor os dados. A faixa P10–P90 inclui os extremos. A mistura atribui um terço a cada família e divide sua parcela entre seus membros.

| Família | P10 | P25 | P50 | P75 | P90 | Cobertura P10–P90 | Largura média (mm) | Fortes dentro |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WeatherNext 3 | 0,026 | 0,062 | 0,120 | 0,162 | 0,158 | 91,9% | 0,406 | 0/11 |
| Três conjuntos | 0,020 | 0,054 | 0,117 | 0,172 | 0,177 | 96,0% | 0,509 | 0/11 |
| ECMWF · conjunto | 0,034 | 0,074 | 0,137 | 0,182 | 0,181 | 78,6% | 0,488 | 0/11 |
| GFS · conjunto | 0,031 | 0,074 | 0,137 | 0,176 | 0,171 | 82,8% | 0,383 | 0/11 |
| ICON · conjunto | 0,020 | 0,051 | 0,107 | 0,167 | 0,178 | 96,6% | 0,467 | 0/11 |

### Em que faixas os eventos apareceram?

Os cinco percentis só delimitam faixas nominais de excedência. Por exemplo, se P75 fica abaixo do limite e P90 o alcança, a faixa é de 10% a 25% sob quantis exatos. Arredondamento e interpolação podem afetar esses limites. A frequência é a fração efetivamente medida no grupo.

| mm em 1 h | Faixa nominal WN3 | Pares | Ocorrências | Frequência medida |
|---|---|---:|---:|---:|
| ≥ 0,2 | 0–10% | 1106 | 21 | 1,9% |
| ≥ 0,2 | 10–25% | 234 | 14 | 6,0% |
| ≥ 0,2 | 25–50% | 160 | 13 | 8,1% |
| ≥ 0,2 | 50–75% | 77 | 22 | 28,6% |
| ≥ 0,2 | 75–90% | 27 | 4 | 14,8% |
| ≥ 0,2 | 90–100% | 17 | 7 | 41,2% |
| ≥ 6 | 0–10% | 1612 | 11 | 0,7% |
| ≥ 6 | 10–25% | 8 | 2 | 25,0% |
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
