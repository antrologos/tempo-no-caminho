# Chuva em passagens simuladas

De 2026-12-19T06:00:00Z até 2026-12-20T17:13:07Z. Horários em UTC. As saídas regulares são às 00h, 06h, 12h e 18h. As outras usam as 20 horas restantes.

## Houve previsão e medição em todo o percurso?

Chuva de pelo menos 0,2 mm na hora. Contamos saídas encerradas. A disponibilidade de dados, por si só, não diz se a previsão acertou.

| Percursos e saídas | Encerradas | Com previsão | Com medição | Com ambas | Parciais | Sem par |
|---|---:|---:|---:|---:|---:|---:|
| 10 originais · regulares | 59 | 35 | 26 | 19 | 20 | 20 |
| 14 adicionais · regulares | 81 | 42 | 54 | 32 | 21 | 28 |
| 10 originais · outras | 261 | 146 | 122 | 84 | 89 | 88 |
| 14 adicionais · outras | 359 | 199 | 243 | 147 | 90 | 122 |

Uma saída parcial tem ao menos uma passagem com previsão e medição, mas falta algum dado para avaliar o percurso inteiro. Os adicionais têm só dois pontos e foram escolhidos pela disponibilidade de medições. Compare cada grupo com ele próprio.

## Desde quando há previsões calculadas a tempo?

Os primeiros lotes elegíveis foram gerados em 2026-12-19T15:15:11Z. As saídas anteriores permanecem na tabela inicial. O acompanhamento após a definição das regras começa em 2026-12-20T18:00:00Z para as regulares e em 2026-12-21T00:00:00Z para as demais.

| Percursos e saídas | Previsão desde o primeiro lote | Medição desde o primeiro lote | Ambas desde o primeiro lote | Ambas após definir regras |
|---|---:|---:|---:|---:|
| 10 originais · regulares | 35/39 | 20/39 | 19/39 | — |
| 14 adicionais · regulares | 42/53 | 38/53 | 32/53 | — |
| 10 originais · outras | 146/181 | 94/181 | 84/181 | — |
| 14 adicionais · outras | 199/247 | 180/247 | 147/247 | — |

### Últimos horários regulares com percursos encerrados

Em cada grupo, a primeira coluna conta as saídas com previsão em todo o percurso. A segunda conta as que têm medições em todos os pontos. O JSON inclui todos os horários.

| Saída UTC | Originais · previsão | Originais · medição | Adicionais · previsão | Adicionais · medição |
|---|---:|---:|---:|---:|
| 19/12 06h | 0/10 | 4/10 | 0/14 | 11/14 |
| 19/12 12h | 0/10 | 2/10 | 0/14 | 5/14 |
| 19/12 18h | 10/10 | 4/10 | 14/14 | 10/14 |
| 20/12 00h | 10/10 | 4/10 | 14/14 | 13/14 |
| 20/12 06h | 6/10 | 7/10 | 3/14 | 9/14 |
| 20/12 12h | 9/9 | 5/9 | 11/11 | 6/11 |

## Avisos em viagens completas

Um aviso exige pelo menos 30% de probabilidade em algum ponto. A chuva pode ter ocorrido em outro ponto da mesma viagem. O restante do placar usa toda a janela, inclusive as simulações exploratórias.

| Percursos e saídas | mm em 1 h | Completas / encerradas | Aviso e chuva | Falsos avisos | Perdas | Sem aviso e abaixo do limiar |
|---|---|---:|---:|---:|---:|---:|
| 10 originais · regulares | ≥ 0,2 | 19/59 | 2 | 1 | 0 | 16 |
| 10 originais · regulares | ≥ 6 | 19/59 | 0 | 0 | 1 | 18 |
| 14 adicionais · regulares | ≥ 0,2 | 32/81 | 1 | 11 | 1 | 19 |
| 14 adicionais · regulares | ≥ 6 | 32/81 | 0 | 0 | 0 | 32 |
| 10 originais · outras | ≥ 0,2 | 84/261 | 6 | 12 | 4 | 62 |
| 10 originais · outras | ≥ 6 | 84/261 | 0 | 0 | 1 | 83 |
| 14 adicionais · outras | ≥ 0,2 | 147/359 | 13 | 48 | 7 | 79 |
| 14 adicionais · outras | ≥ 6 | 147/359 | 0 | 0 | 2 | 145 |

## Passagens verificadas individualmente

Cada par compara previsão e medição na mesma estação e hora. As passagens das parciais já estão no total. As duas faixas de chuva usam as mesmas medições. Não some essas linhas. Um traço indica ausência de casos avaliáveis. A última coluna mostra quantas vezes choveu no limiar indicado entre os pares previstos com 0%.

| Percursos e saídas | mm em 1 h | Passagens | Pares / possíveis | Aviso e chuva | Falsos avisos | Perdas | Sem aviso e abaixo do limiar | Perdas / previsões de 0% |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 10 originais · regulares | ≥ 0,2 | Todas | 71/141 | 2 | 6 | 0 | 63 | 0/23 |
| 10 originais · regulares | ≥ 0,2 | Das parciais | 30/52 | 0 | 4 | 0 | 26 | 0/9 |
| 10 originais · regulares | ≥ 6 | Todas | 71/141 | 0 | 0 | 1 | 70 | 1/68 |
| 10 originais · regulares | ≥ 6 | Das parciais | 30/52 | 0 | 0 | 0 | 30 | 0/29 |
| 14 adicionais · regulares | ≥ 0,2 | Todas | 85/162 | 2 | 21 | 1 | 61 | 0/10 |
| 14 adicionais · regulares | ≥ 0,2 | Das parciais | 21/42 | 1 | 4 | 0 | 16 | 0/1 |
| 14 adicionais · regulares | ≥ 6 | Todas | 85/162 | 0 | 0 | 1 | 84 | 1/79 |
| 14 adicionais · regulares | ≥ 6 | Das parciais | 21/42 | 0 | 0 | 1 | 20 | 1/18 |
| 10 originais · outras | ≥ 0,2 | Todas | 311/624 | 7 | 31 | 8 | 265 | 1/101 |
| 10 originais · outras | ≥ 0,2 | Das parciais | 124/226 | 2 | 10 | 2 | 110 | 0/42 |
| 10 originais · outras | ≥ 6 | Todas | 311/624 | 0 | 0 | 1 | 310 | 1/301 |
| 10 originais · outras | ≥ 6 | Das parciais | 124/226 | 0 | 0 | 0 | 124 | 0/121 |
| 14 adicionais · outras | ≥ 0,2 | Todas | 384/718 | 19 | 82 | 10 | 273 | 0/47 |
| 14 adicionais · outras | ≥ 0,2 | Das parciais | 90/180 | 6 | 12 | 3 | 69 | 0/16 |
| 14 adicionais · outras | ≥ 6 | Todas | 384/718 | 0 | 0 | 4 | 380 | 3/349 |
| 14 adicionais · outras | ≥ 6 | Das parciais | 90/180 | 0 | 0 | 2 | 88 | 2/83 |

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

Saídas completas sem reserva · 13. Com reserva · 19. Pares válidos · 52 sem reserva e 71 com reserva. Passagens com chuva medida e sem previsão · 2.

Viagens com aviso e chuva · 2. Sem coincidência de ponto · 0. Diferença absoluta média entre primeiro aviso e primeira chuva · 1,00 h.

| Região ou rede | Passagens | Com previsão | Dessas, de reserva | Com medição | Pares válidos |
|---|---:|---:|---:|---:|---:|
| Centro-Oeste | 33 | 20 | 5 | 25 | 17 |
| Nordeste | 36 | 22 | 4 | 19 | 14 |
| Norte | 24 | 15 | 3 | 16 | 11 |
| Sudeste | 24 | 16 | 4 | 18 | 14 |
| Sul | 24 | 16 | 4 | 22 | 15 |
| CEMADEN | 53 | 35 | 9 | 52 | 34 |
| INMET | 88 | 54 | 11 | 48 | 37 |

### Por que faltam medições?

- Boletim sem medições · 34
- Boletim sem medida de chuva · 3
- Sem boletim, hora encerrada há menos de 2 h · 4

### Chuva de pelo menos 0,2 mm por percurso

| Região | Percurso | Completas / encerradas | Parciais | Falsos avisos | Perdas | Pares / passagens |
|---|---|---:|---:|---:|---:|---:|
| Norte | Boa Vista → Pacaraima | 3/6 | 1 | 0 | 0 | 7/12 |
| Norte | Belém → Tomé-Açu | 0/6 | 4 | — | — | 4/12 |
| Nordeste | Campina Grande → Cabaceiras → Arcoverde | 0/6 | 4 | — | — | 6/18 |
| Nordeste | Salvador → Lauro de Freitas → Itabaianinha | 0/6 | 4 | — | — | 8/18 |
| Centro-Oeste | Brasília → Alexânia → Morrinhos | 1/5 | 2 | 0 | 0 | 7/15 |
| Centro-Oeste | Águas Emendadas → Cidade Estrutural → Luziânia | 2/6 | 2 | 0 | 0 | 10/18 |
| Sudeste | Petrópolis → Nova Friburgo | 3/6 | 1 | 0 | 0 | 7/12 |
| Sudeste | Vitória → Linhares | 3/6 | 1 | 0 | 0 | 7/12 |
| Sul | Curitiba → Paranaguá | 3/6 | 1 | 0 | 0 | 7/12 |
| Sul | Porto Alegre → Canela | 4/6 | 0 | 1 | 0 | 8/12 |

</details>

<details>
<summary>14 adicionais · saídas regulares por região, rede e percurso</summary>

Saídas completas sem reserva · 29. Com reserva · 32. Pares válidos · 68 sem reserva e 85 com reserva. Passagens com chuva medida e sem previsão · 4.

Viagens com aviso e chuva · 1. Sem coincidência de ponto · 0. Diferença absoluta média entre primeiro aviso e primeira chuva · 3,00 h.

| Região ou rede | Passagens | Com previsão | Dessas, de reserva | Com medição | Pares válidos |
|---|---:|---:|---:|---:|---:|
| Centro-Oeste | 24 | 15 | 3 | 19 | 12 |
| Nordeste | 34 | 20 | 4 | 30 | 18 |
| Norte | 44 | 24 | 4 | 38 | 23 |
| Sudeste | 24 | 14 | 2 | 19 | 12 |
| Sul | 36 | 22 | 4 | 29 | 20 |
| CEMADEN | 96 | 56 | 11 | 93 | 53 |
| INMET | 66 | 39 | 6 | 42 | 32 |

### Por que faltam medições?

- Boletim sem medições · 19
- Boletim sem medida de chuva · 3
- Sem boletim, hora encerrada há menos de 2 h · 5

### Chuva de pelo menos 0,2 mm por percurso

| Região | Percurso | Completas / encerradas | Parciais | Falsos avisos | Perdas | Pares / passagens |
|---|---|---:|---:|---:|---:|---:|
| Norte | Araguaína → Araguatins | 3/6 | 1 | 3 | 0 | 7/12 |
| Norte | Altamira → Pacajá | 2/6 | 2 | 2 | 0 | 6/12 |
| Norte | Feijó → Cruzeiro do Sul | 2/5 | 1 | 1 | 0 | 5/10 |
| Norte | Porto Velho → Guajará-Mirim | 2/5 | 1 | 1 | 0 | 5/10 |
| Nordeste | Teresina → Caxias | 3/6 | 1 | 0 | 0 | 7/12 |
| Nordeste | Camaragibe → Tibau do Sul | 2/6 | 2 | 0 | 0 | 6/12 |
| Nordeste | Petrolina → Crato | 2/5 | 1 | 0 | 0 | 5/10 |
| Centro-Oeste | Campo Verde → Chapada dos Guimarães | 3/6 | 1 | 0 | 0 | 7/12 |
| Centro-Oeste | Campo Grande → Dourados | 1/6 | 3 | 0 | 0 | 5/12 |
| Sudeste | Belo Horizonte → São João del-Rei | 3/6 | 1 | 1 | 0 | 7/12 |
| Sudeste | Itapira → Santos | 1/6 | 3 | 0 | 0 | 5/12 |
| Sul | Itajaí → Florianópolis | 3/6 | 1 | 0 | 0 | 7/12 |
| Sul | Santo Augusto → Passo Fundo | 3/6 | 1 | 2 | 0 | 7/12 |
| Sul | Caxias do Sul → São Joaquim | 2/6 | 2 | 1 | 1 | 6/12 |

</details>

Os dados do Cemaden são provisórios. Uma tempestade pode afetar vários pontos e horas. A simulação não mede o que ocorreu entre os pontos nem a precisão da navegação. Não há GPS de usuários ou alteração de pesos.

[Saídas regulares (CSV)](routes-audit.csv) · [Demais horários (CSV comprimido)](routes-hourly.csv.gz) · [Métricas e cronologia (JSON)](routes.json) · [Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ROTA.md)
