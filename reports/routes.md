# Chuva em passagens simuladas

De 2026-12-19T06:00:00Z até 2026-12-20T16:48:25Z. Horários em UTC. As saídas regulares são às 00h, 06h, 12h e 18h. As outras usam as 20 horas restantes.

## Houve previsão e medição em todo o percurso?

Chuva de pelo menos 0,2 mm na hora. Contamos saídas encerradas. A disponibilidade de dados, por si só, não diz se a previsão acertou.

| Percursos e saídas | Encerradas | Com previsão | Com medição | Com ambas | Parciais | Sem par |
|---|---:|---:|---:|---:|---:|---:|
| 10 originais · regulares | 56 | 32 | 25 | 18 | 18 | 20 |
| 14 adicionais · regulares | 76 | 37 | 49 | 27 | 21 | 28 |
| 10 originais · outras | 254 | 139 | 117 | 79 | 85 | 90 |
| 14 adicionais · outras | 350 | 190 | 236 | 143 | 84 | 123 |

Uma saída parcial tem ao menos uma passagem com previsão e medição, mas falta algum dado para avaliar o percurso inteiro. Os adicionais têm só dois pontos e foram escolhidos pela disponibilidade de medições. Compare cada grupo com ele próprio.

## Desde quando há previsões calculadas a tempo?

Os primeiros lotes elegíveis foram gerados em 2026-12-19T15:15:11Z. As saídas anteriores permanecem na tabela inicial. O acompanhamento após a definição das regras começa em 2026-12-20T18:00:00Z para as regulares e em 2026-12-21T00:00:00Z para as demais.

| Percursos e saídas | Previsão desde o primeiro lote | Medição desde o primeiro lote | Ambas desde o primeiro lote | Ambas após definir regras |
|---|---:|---:|---:|---:|
| 10 originais · regulares | 32/36 | 19/36 | 18/36 | — |
| 14 adicionais · regulares | 37/48 | 33/48 | 27/48 | — |
| 10 originais · outras | 139/174 | 89/174 | 79/174 | — |
| 14 adicionais · outras | 190/238 | 173/238 | 143/238 | — |

### Últimos horários regulares com percursos encerrados

Em cada grupo, a primeira coluna conta as saídas com previsão em todo o percurso. A segunda conta as que têm medições em todos os pontos. O JSON inclui todos os horários.

| Saída UTC | Originais · previsão | Originais · medição | Adicionais · previsão | Adicionais · medição |
|---|---:|---:|---:|---:|
| 19/12 06h | 0/10 | 4/10 | 0/14 | 11/14 |
| 19/12 12h | 0/10 | 2/10 | 0/14 | 5/14 |
| 19/12 18h | 10/10 | 4/10 | 14/14 | 10/14 |
| 20/12 00h | 10/10 | 4/10 | 14/14 | 13/14 |
| 20/12 06h | 6/10 | 7/10 | 3/14 | 9/14 |
| 20/12 12h | 6/6 | 4/6 | 6/6 | 1/6 |

## Avisos em viagens completas

Um aviso exige pelo menos 30% de probabilidade em algum ponto. A chuva pode ter ocorrido em outro ponto da mesma viagem. O restante do placar usa toda a janela, inclusive as simulações exploratórias.

| Percursos e saídas | mm em 1 h | Completas / encerradas | Aviso e chuva | Falsos avisos | Perdas | Sem aviso e abaixo do limiar |
|---|---|---:|---:|---:|---:|---:|
| 10 originais · regulares | ≥ 0,2 | 18/56 | 2 | 1 | 0 | 15 |
| 10 originais · regulares | ≥ 6 | 18/56 | 0 | 0 | 1 | 17 |
| 14 adicionais · regulares | ≥ 0,2 | 27/76 | 1 | 8 | 1 | 17 |
| 14 adicionais · regulares | ≥ 6 | 27/76 | 0 | 0 | 0 | 27 |
| 10 originais · outras | ≥ 0,2 | 79/254 | 6 | 11 | 4 | 58 |
| 10 originais · outras | ≥ 6 | 79/254 | 0 | 0 | 1 | 78 |
| 14 adicionais · outras | ≥ 0,2 | 143/350 | 13 | 46 | 7 | 77 |
| 14 adicionais · outras | ≥ 6 | 143/350 | 0 | 0 | 2 | 141 |

## Passagens verificadas individualmente

Cada par compara previsão e medição na mesma estação e hora. As passagens das parciais já estão no total. As duas faixas de chuva usam as mesmas medições. Não some essas linhas. Um traço indica ausência de casos avaliáveis. A última coluna mostra quantas vezes choveu no limiar indicado entre os pares previstos com 0%.

| Percursos e saídas | mm em 1 h | Passagens | Pares / possíveis | Aviso e chuva | Falsos avisos | Perdas | Sem aviso e abaixo do limiar | Perdas / previsões de 0% |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 10 originais · regulares | ≥ 0,2 | Todas | 66/133 | 2 | 6 | 0 | 58 | 0/22 |
| 10 originais · regulares | ≥ 0,2 | Das parciais | 27/46 | 0 | 4 | 0 | 23 | 0/8 |
| 10 originais · regulares | ≥ 6 | Todas | 66/133 | 0 | 0 | 1 | 65 | 1/63 |
| 10 originais · regulares | ≥ 6 | Das parciais | 27/46 | 0 | 0 | 0 | 27 | 0/26 |
| 14 adicionais · regulares | ≥ 0,2 | Todas | 75/152 | 2 | 16 | 1 | 56 | 0/10 |
| 14 adicionais · regulares | ≥ 0,2 | Das parciais | 21/42 | 1 | 4 | 0 | 16 | 0/1 |
| 14 adicionais · regulares | ≥ 6 | Todas | 75/152 | 0 | 0 | 1 | 74 | 1/70 |
| 14 adicionais · regulares | ≥ 6 | Das parciais | 21/42 | 0 | 0 | 1 | 20 | 1/18 |
| 10 originais · outras | ≥ 0,2 | Todas | 294/608 | 7 | 29 | 8 | 250 | 1/97 |
| 10 originais · outras | ≥ 0,2 | Das parciais | 118/216 | 2 | 9 | 2 | 105 | 0/42 |
| 10 originais · outras | ≥ 6 | Todas | 294/608 | 0 | 0 | 1 | 293 | 1/285 |
| 10 originais · outras | ≥ 6 | Das parciais | 118/216 | 0 | 0 | 0 | 118 | 0/116 |
| 14 adicionais · outras | ≥ 0,2 | Todas | 370/700 | 19 | 78 | 10 | 263 | 0/46 |
| 14 adicionais · outras | ≥ 0,2 | Das parciais | 84/168 | 6 | 11 | 3 | 64 | 0/15 |
| 14 adicionais · outras | ≥ 6 | Todas | 370/700 | 0 | 0 | 4 | 366 | 3/335 |
| 14 adicionais · outras | ≥ 6 | Das parciais | 84/168 | 0 | 0 | 2 | 82 | 2/77 |

### Erros recentes para pelo menos 6 mm em uma hora

Até oito casos, pelo início da hora medida. A lista completa está no JSON.

| Hora UTC | Estação | Percursos e saídas | Trajeto | Previsão | Medição | Resultado |
|---|---|---|---|---:|---:|---|
| 20/12 07h | CM9080 | 14 adicionais · outras | Parcial | 0,00% | 7,40 mm | Perda |
| 20/12 06h | CM9080 | 14 adicionais · regulares | Parcial | 0,00% | 8,60 mm | Perda |
| 20/12 05h | CM9080 | 14 adicionais · outras | Parcial | 0,00% | 6,00 mm | Perda |
| 19/12 21h | IN86980 | 10 originais · outras | Completo | 0,00% | 6,60 mm | Perda |
| 19/12 21h | CM3064 | 14 adicionais · outras | Completo | 1,74% | 24,84 mm | Perda |
| 19/12 20h | IN86980 | 10 originais · regulares | Completo | 0,00% | 7,20 mm | Perda |
| 19/12 20h | IN86869 | 14 adicionais · outras | Completo | 0,00% | 7,60 mm | Perda |

## Onde faltou previsão?

Passagens sem probabilidade para pelo menos 0,2 mm. A reserva usa previsões de até 12 horas da mesma versão para o ponto e hora exatos. A última coluna mostra quantas saídas completas dependem dessa reserva.

| Percursos e saídas | Sem lote elegível | Versões incompatíveis | Ponto ou hora ausente | Probabilidade ausente ou inválida | Saídas recuperadas |
|---|---:|---:|---:|---:|---:|
| 10 originais · regulares | 48 | 0 | 4 | 0 | 6 |
| 14 adicionais · regulares | 56 | 0 | 11 | 0 | 3 |
| 10 originais · outras | 192 | 0 | 46 | 0 | 9 |
| 14 adicionais · outras | 224 | 0 | 53 | 0 | 17 |

<details>
<summary>10 originais · saídas regulares por região, rede e percurso</summary>

Saídas completas sem reserva · 12. Com reserva · 18. Pares válidos · 47 sem reserva e 66 com reserva. Passagens com chuva medida e sem previsão · 2.

Viagens com aviso e chuva · 2. Sem coincidência de ponto · 0. Diferença absoluta média entre primeiro aviso e primeira chuva · 1,00 h.

| Região ou rede | Passagens | Com previsão | Dessas, de reserva | Com medição | Pares válidos |
|---|---:|---:|---:|---:|---:|
| Centro-Oeste | 33 | 20 | 5 | 25 | 17 |
| Nordeste | 30 | 16 | 4 | 16 | 11 |
| Norte | 22 | 13 | 3 | 15 | 10 |
| Sudeste | 24 | 16 | 4 | 18 | 14 |
| Sul | 24 | 16 | 4 | 21 | 14 |
| CEMADEN | 51 | 33 | 9 | 49 | 31 |
| INMET | 82 | 48 | 11 | 46 | 35 |

### Por que faltam medições?

- Boletim sem medições · 33
- Boletim sem medida de chuva · 3
- Sem boletim, hora encerrada há menos de 2 h · 2

### Chuva de pelo menos 0,2 mm por percurso

| Região | Percurso | Completas / encerradas | Parciais | Falsos avisos | Perdas | Pares / passagens |
|---|---|---:|---:|---:|---:|---:|
| Norte | Boa Vista → Pacaraima | 3/6 | 1 | 0 | 0 | 7/12 |
| Norte | Belém → Tomé-Açu | 0/5 | 3 | — | — | 3/10 |
| Nordeste | Campina Grande → Cabaceiras → Arcoverde | 0/5 | 3 | — | — | 5/15 |
| Nordeste | Salvador → Lauro de Freitas → Itabaianinha | 0/5 | 3 | — | — | 6/15 |
| Centro-Oeste | Brasília → Alexânia → Morrinhos | 1/5 | 2 | 0 | 0 | 7/15 |
| Centro-Oeste | Águas Emendadas → Cidade Estrutural → Luziânia | 2/6 | 2 | 0 | 0 | 10/18 |
| Sudeste | Petrópolis → Nova Friburgo | 3/6 | 1 | 0 | 0 | 7/12 |
| Sudeste | Vitória → Linhares | 3/6 | 1 | 0 | 0 | 7/12 |
| Sul | Curitiba → Paranaguá | 2/6 | 2 | 0 | 0 | 6/12 |
| Sul | Porto Alegre → Canela | 4/6 | 0 | 1 | 0 | 8/12 |

</details>

<details>
<summary>14 adicionais · saídas regulares por região, rede e percurso</summary>

Saídas completas sem reserva · 24. Com reserva · 27. Pares válidos · 58 sem reserva e 75 com reserva. Passagens com chuva medida e sem previsão · 4.

Viagens com aviso e chuva · 1. Sem coincidência de ponto · 0. Diferença absoluta média entre primeiro aviso e primeira chuva · 3,00 h.

| Região ou rede | Passagens | Com previsão | Dessas, de reserva | Com medição | Pares válidos |
|---|---:|---:|---:|---:|---:|
| Centro-Oeste | 22 | 13 | 3 | 17 | 10 |
| Nordeste | 32 | 18 | 4 | 29 | 17 |
| Norte | 42 | 22 | 4 | 36 | 21 |
| Sudeste | 22 | 12 | 2 | 17 | 10 |
| Sul | 34 | 20 | 4 | 26 | 17 |
| CEMADEN | 90 | 50 | 11 | 88 | 48 |
| INMET | 62 | 35 | 6 | 37 | 27 |

### Por que faltam medições?

- Boletim sem medições · 19
- Boletim sem medida de chuva · 3
- Sem boletim, hora encerrada há menos de 2 h · 5

### Chuva de pelo menos 0,2 mm por percurso

| Região | Percurso | Completas / encerradas | Parciais | Falsos avisos | Perdas | Pares / passagens |
|---|---|---:|---:|---:|---:|---:|
| Norte | Araguaína → Araguatins | 2/6 | 2 | 2 | 0 | 6/12 |
| Norte | Altamira → Pacajá | 2/5 | 1 | 2 | 0 | 5/10 |
| Norte | Feijó → Cruzeiro do Sul | 2/5 | 1 | 1 | 0 | 5/10 |
| Norte | Porto Velho → Guajará-Mirim | 2/5 | 1 | 1 | 0 | 5/10 |
| Nordeste | Teresina → Caxias | 3/6 | 1 | 0 | 0 | 7/12 |
| Nordeste | Camaragibe → Tibau do Sul | 2/5 | 1 | 0 | 0 | 5/10 |
| Nordeste | Petrolina → Crato | 2/5 | 1 | 0 | 0 | 5/10 |
| Centro-Oeste | Campo Verde → Chapada dos Guimarães | 2/6 | 2 | 0 | 0 | 6/12 |
| Centro-Oeste | Campo Grande → Dourados | 1/5 | 2 | 0 | 0 | 4/10 |
| Sudeste | Belo Horizonte → São João del-Rei | 2/6 | 2 | 0 | 0 | 6/12 |
| Sudeste | Itapira → Santos | 1/5 | 2 | 0 | 0 | 4/10 |
| Sul | Itajaí → Florianópolis | 2/6 | 2 | 0 | 0 | 6/12 |
| Sul | Santo Augusto → Passo Fundo | 2/6 | 2 | 1 | 0 | 6/12 |
| Sul | Caxias do Sul → São Joaquim | 2/5 | 1 | 1 | 1 | 5/10 |

</details>

Os dados do Cemaden são provisórios. Uma tempestade pode afetar vários pontos e horas. A simulação não mede o que ocorreu entre os pontos nem a precisão da navegação. Não há GPS de usuários ou alteração de pesos.

[Saídas regulares (CSV)](routes-audit.csv) · [Demais horários (CSV comprimido)](routes-hourly.csv.gz) · [Métricas e cronologia (JSON)](routes.json) · [Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ROTA.md)
