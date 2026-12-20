# Chuva em passagens simuladas

De 2026-12-19T06:00:00Z até 2026-12-20T22:52:56Z. Horários em UTC. As saídas regulares são às 00h, 06h, 12h e 18h. As outras usam as 20 horas restantes.

## Houve previsão e medição em todo o percurso?

Chuva de pelo menos 0,2 mm na hora. Contamos saídas encerradas. A disponibilidade de dados, por si só, não diz se a previsão acertou.

| Percursos e saídas | Encerradas | Com previsão | Com medição | Com ambas | Parciais | Sem par |
|---|---:|---:|---:|---:|---:|---:|
| 10 originais · regulares | 66 | 42 | 30 | 23 | 22 | 21 |
| 14 adicionais · regulares | 90 | 51 | 65 | 43 | 17 | 30 |
| 10 originais · outras | 304 | 189 | 140 | 102 | 113 | 89 |
| 14 adicionais · outras | 420 | 260 | 281 | 185 | 110 | 125 |

Uma saída parcial tem ao menos uma passagem com previsão e medição, mas falta algum dado para avaliar o percurso inteiro. Os adicionais têm só dois pontos e foram escolhidos pela disponibilidade de medições. Compare cada grupo com ele próprio.

## Desde quando há previsões calculadas a tempo?

Os primeiros lotes elegíveis foram gerados em 2026-12-19T15:15:11Z. As saídas anteriores permanecem na tabela inicial. O acompanhamento após a definição das regras começa em 2026-12-20T18:00:00Z para as regulares e em 2026-12-21T00:00:00Z para as demais.

| Percursos e saídas | Previsão desde o primeiro lote | Medição desde o primeiro lote | Ambas desde o primeiro lote | Ambas após definir regras |
|---|---:|---:|---:|---:|
| 10 originais · regulares | 42/46 | 24/46 | 23/46 | 3/6 |
| 14 adicionais · regulares | 51/62 | 49/62 | 43/62 | 4/6 |
| 10 originais · outras | 189/224 | 112/224 | 102/224 | — |
| 14 adicionais · outras | 260/308 | 218/308 | 185/308 | — |

### Últimos horários regulares com percursos encerrados

Em cada grupo, a primeira coluna conta as saídas com previsão em todo o percurso. A segunda conta as que têm medições em todos os pontos. O JSON inclui todos os horários.

| Saída UTC | Originais · previsão | Originais · medição | Adicionais · previsão | Adicionais · medição |
|---|---:|---:|---:|---:|
| 19/12 06h | 0/10 | 4/10 | 0/14 | 11/14 |
| 19/12 12h | 0/10 | 2/10 | 0/14 | 5/14 |
| 19/12 18h | 10/10 | 4/10 | 14/14 | 10/14 |
| 20/12 00h | 10/10 | 4/10 | 14/14 | 13/14 |
| 20/12 06h | 6/10 | 7/10 | 3/14 | 9/14 |
| 20/12 12h | 10/10 | 6/10 | 14/14 | 13/14 |
| 20/12 18h | 6/6 | 3/6 | 6/6 | 4/6 |

## Avisos em viagens completas

Um aviso exige pelo menos 30% de probabilidade em algum ponto. A chuva pode ter ocorrido em outro ponto da mesma viagem. O restante do placar usa toda a janela, inclusive as simulações exploratórias.

| Percursos e saídas | mm em 1 h | Completas / encerradas | Aviso e chuva | Falsos avisos | Perdas | Sem aviso e abaixo do limiar |
|---|---|---:|---:|---:|---:|---:|
| 10 originais · regulares | ≥ 0,2 | 23/66 | 3 | 2 | 0 | 18 |
| 10 originais · regulares | ≥ 6 | 23/66 | 0 | 0 | 1 | 22 |
| 14 adicionais · regulares | ≥ 0,2 | 43/90 | 3 | 15 | 1 | 24 |
| 14 adicionais · regulares | ≥ 6 | 43/90 | 0 | 0 | 0 | 43 |
| 10 originais · outras | ≥ 0,2 | 102/304 | 6 | 23 | 4 | 69 |
| 10 originais · outras | ≥ 6 | 102/304 | 0 | 0 | 1 | 101 |
| 14 adicionais · outras | ≥ 0,2 | 185/420 | 16 | 65 | 9 | 95 |
| 14 adicionais · outras | ≥ 6 | 185/420 | 0 | 0 | 2 | 183 |

## Passagens verificadas individualmente

Cada par compara previsão e medição na mesma estação e hora. As passagens das parciais já estão no total. As duas faixas de chuva usam as mesmas medições. Não some essas linhas. Um traço indica ausência de casos avaliáveis. A última coluna mostra quantas vezes choveu no limiar indicado entre os pares previstos com 0%.

| Percursos e saídas | mm em 1 h | Passagens | Pares / possíveis | Aviso e chuva | Falsos avisos | Perdas | Sem aviso e abaixo do limiar | Perdas / previsões de 0% |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 10 originais · regulares | ≥ 0,2 | Todas | 83/157 | 4 | 8 | 1 | 70 | 0/26 |
| 10 originais · regulares | ≥ 0,2 | Das parciais | 34/58 | 0 | 4 | 1 | 29 | 0/9 |
| 10 originais · regulares | ≥ 6 | Todas | 83/157 | 0 | 0 | 1 | 82 | 1/78 |
| 10 originais · regulares | ≥ 6 | Das parciais | 34/58 | 0 | 0 | 0 | 34 | 0/33 |
| 14 adicionais · regulares | ≥ 0,2 | Todas | 103/180 | 4 | 27 | 1 | 71 | 0/10 |
| 14 adicionais · regulares | ≥ 0,2 | Das parciais | 17/34 | 1 | 3 | 0 | 13 | 0/1 |
| 14 adicionais · regulares | ≥ 6 | Todas | 103/180 | 0 | 0 | 1 | 102 | 1/97 |
| 14 adicionais · regulares | ≥ 6 | Das parciais | 17/34 | 0 | 0 | 1 | 16 | 1/14 |
| 10 originais · outras | ≥ 0,2 | Todas | 380/728 | 7 | 58 | 8 | 307 | 1/114 |
| 10 originais · outras | ≥ 0,2 | Das parciais | 155/290 | 2 | 19 | 2 | 132 | 0/47 |
| 10 originais · outras | ≥ 6 | Todas | 380/728 | 0 | 0 | 1 | 379 | 1/362 |
| 10 originais · outras | ≥ 6 | Das parciais | 155/290 | 0 | 0 | 0 | 155 | 0/149 |
| 14 adicionais · outras | ≥ 0,2 | Todas | 480/840 | 24 | 120 | 13 | 323 | 0/52 |
| 14 adicionais · outras | ≥ 0,2 | Das parciais | 110/220 | 9 | 23 | 3 | 75 | 0/15 |
| 14 adicionais · outras | ≥ 6 | Todas | 480/840 | 0 | 0 | 4 | 476 | 3/442 |
| 14 adicionais · outras | ≥ 6 | Das parciais | 110/220 | 0 | 0 | 2 | 108 | 2/103 |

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

Saídas completas sem reserva · 17. Com reserva · 23. Pares válidos · 64 sem reserva e 83 com reserva. Passagens com chuva medida e sem previsão · 2.

Viagens com aviso e chuva · 3. Sem coincidência de ponto · 0. Diferença absoluta média entre primeiro aviso e primeira chuva · 0,67 h.

| Região ou rede | Passagens | Com previsão | Dessas, de reserva | Com medição | Pares válidos |
|---|---:|---:|---:|---:|---:|
| Centro-Oeste | 39 | 26 | 5 | 29 | 21 |
| Nordeste | 36 | 22 | 4 | 19 | 14 |
| Norte | 26 | 17 | 3 | 18 | 13 |
| Sudeste | 28 | 20 | 4 | 22 | 18 |
| Sul | 28 | 20 | 4 | 24 | 17 |
| CEMADEN | 60 | 42 | 9 | 58 | 40 |
| INMET | 97 | 63 | 11 | 54 | 43 |

### Por que faltam medições?

- Boletim sem medições · 39
- Boletim sem medida de chuva · 4
- Sem boletim, hora encerrada há menos de 2 h · 2

### Chuva de pelo menos 0,2 mm por percurso

| Região | Percurso | Completas / encerradas | Parciais | Falsos avisos | Perdas | Pares / passagens |
|---|---|---:|---:|---:|---:|---:|
| Norte | Boa Vista → Pacaraima | 4/7 | 1 | 0 | 0 | 9/14 |
| Norte | Belém → Tomé-Açu | 0/6 | 4 | — | — | 4/12 |
| Nordeste | Campina Grande → Cabaceiras → Arcoverde | 0/6 | 4 | — | — | 6/18 |
| Nordeste | Salvador → Lauro de Freitas → Itabaianinha | 0/6 | 4 | — | — | 8/18 |
| Centro-Oeste | Brasília → Alexânia → Morrinhos | 1/6 | 3 | 0 | 0 | 9/18 |
| Centro-Oeste | Águas Emendadas → Cidade Estrutural → Luziânia | 2/7 | 3 | 0 | 0 | 12/21 |
| Sudeste | Petrópolis → Nova Friburgo | 4/7 | 1 | 0 | 0 | 9/14 |
| Sudeste | Vitória → Linhares | 4/7 | 1 | 0 | 0 | 9/14 |
| Sul | Curitiba → Paranaguá | 3/7 | 1 | 0 | 0 | 7/14 |
| Sul | Porto Alegre → Canela | 5/7 | 0 | 2 | 0 | 10/14 |

</details>

<details>
<summary>14 adicionais · saídas regulares por região, rede e percurso</summary>

Saídas completas sem reserva · 40. Com reserva · 43. Pares válidos · 86 sem reserva e 103 com reserva. Passagens com chuva medida e sem previsão · 4.

Viagens com aviso e chuva · 3. Sem coincidência de ponto · 0. Diferença absoluta média entre primeiro aviso e primeira chuva · 2,00 h.

| Região ou rede | Passagens | Com previsão | Dessas, de reserva | Com medição | Pares válidos |
|---|---:|---:|---:|---:|---:|
| Centro-Oeste | 26 | 17 | 3 | 20 | 13 |
| Nordeste | 38 | 24 | 4 | 35 | 23 |
| Norte | 50 | 30 | 4 | 44 | 29 |
| Sudeste | 26 | 16 | 2 | 22 | 15 |
| Sul | 40 | 26 | 4 | 32 | 23 |
| CEMADEN | 107 | 67 | 11 | 105 | 65 |
| INMET | 73 | 46 | 6 | 48 | 38 |

### Por que faltam medições?

- Boletim sem medições · 21
- Boletim sem medida de chuva · 4
- Sem boletim, hora encerrada há menos de 2 h · 2

### Chuva de pelo menos 0,2 mm por percurso

| Região | Percurso | Completas / encerradas | Parciais | Falsos avisos | Perdas | Pares / passagens |
|---|---|---:|---:|---:|---:|---:|
| Norte | Araguaína → Araguatins | 4/7 | 1 | 3 | 0 | 9/14 |
| Norte | Altamira → Pacajá | 2/6 | 2 | 2 | 0 | 6/12 |
| Norte | Feijó → Cruzeiro do Sul | 3/6 | 1 | 2 | 0 | 7/12 |
| Norte | Porto Velho → Guajará-Mirim | 3/6 | 1 | 1 | 0 | 7/12 |
| Nordeste | Teresina → Caxias | 4/7 | 1 | 0 | 0 | 9/14 |
| Nordeste | Camaragibe → Tibau do Sul | 3/6 | 1 | 0 | 0 | 7/12 |
| Nordeste | Petrolina → Crato | 3/6 | 1 | 0 | 0 | 7/12 |
| Centro-Oeste | Campo Verde → Chapada dos Guimarães | 3/7 | 1 | 0 | 0 | 7/14 |
| Centro-Oeste | Campo Grande → Dourados | 2/6 | 2 | 0 | 0 | 6/12 |
| Sudeste | Belo Horizonte → São João del-Rei | 4/7 | 1 | 1 | 0 | 9/14 |
| Sudeste | Itapira → Santos | 2/6 | 2 | 1 | 0 | 6/12 |
| Sul | Itajaí → Florianópolis | 3/7 | 1 | 0 | 0 | 7/14 |
| Sul | Santo Augusto → Passo Fundo | 4/7 | 1 | 3 | 0 | 9/14 |
| Sul | Caxias do Sul → São Joaquim | 3/6 | 1 | 2 | 1 | 7/12 |

</details>

Os dados do Cemaden são provisórios. Uma tempestade pode afetar vários pontos e horas. A simulação não mede o que ocorreu entre os pontos nem a precisão da navegação. Não há GPS de usuários ou alteração de pesos.

[Saídas regulares (CSV)](routes-audit.csv) · [Demais horários (CSV comprimido)](routes-hourly.csv.gz) · [Métricas e cronologia (JSON)](routes.json) · [Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ROTA.md)
