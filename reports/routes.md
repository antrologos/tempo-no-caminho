# Chuva em passagens simuladas

De 2026-12-19T06:00:00Z até 2026-12-20T14:13:42Z. Horários em UTC. As saídas regulares são às 00h, 06h, 12h e 18h. As outras usam as 20 horas restantes.

## Houve previsão e medição em todo o percurso?

Chuva de pelo menos 0,2 mm na hora. Contamos saídas encerradas. A disponibilidade de dados, por si só, não diz se a previsão acertou.

| Percursos e saídas | Encerradas | Com previsão | Com medição | Com ambas | Parciais | Sem par |
|---|---:|---:|---:|---:|---:|---:|
| 10 originais · regulares | 50 | 26 | 21 | 14 | 16 | 20 |
| 14 adicionais · regulares | 70 | 31 | 48 | 26 | 16 | 28 |
| 10 originais · outras | 240 | 126 | 114 | 77 | 76 | 87 |
| 14 adicionais · outras | 328 | 171 | 219 | 136 | 71 | 121 |

Uma saída parcial tem ao menos uma passagem com previsão e medição, mas falta algum dado para avaliar o percurso inteiro. Os adicionais têm só dois pontos e foram escolhidos pela disponibilidade de medições. Compare cada grupo com ele próprio.

## Desde quando há previsões calculadas a tempo?

Os primeiros lotes elegíveis foram gerados em 2026-12-19T15:15:11Z. As saídas anteriores permanecem na tabela inicial. O acompanhamento após a definição das regras começa em 2026-12-20T18:00:00Z para as regulares e em 2026-12-21T00:00:00Z para as demais.

| Percursos e saídas | Previsão desde o primeiro lote | Medição desde o primeiro lote | Ambas desde o primeiro lote | Ambas após definir regras |
|---|---:|---:|---:|---:|
| 10 originais · regulares | 26/30 | 15/30 | 14/30 | — |
| 14 adicionais · regulares | 31/42 | 32/42 | 26/42 | — |
| 10 originais · outras | 126/160 | 86/160 | 77/160 | — |
| 14 adicionais · outras | 171/216 | 156/216 | 136/216 | — |

### Últimos horários regulares com percursos encerrados

Em cada grupo, a primeira coluna conta as saídas com previsão em todo o percurso. A segunda conta as que têm medições em todos os pontos. O JSON inclui todos os horários.

| Saída UTC | Originais · previsão | Originais · medição | Adicionais · previsão | Adicionais · medição |
|---|---:|---:|---:|---:|
| 19/12 06h | 0/10 | 4/10 | 0/14 | 11/14 |
| 19/12 12h | 0/10 | 2/10 | 0/14 | 5/14 |
| 19/12 18h | 10/10 | 4/10 | 14/14 | 10/14 |
| 20/12 00h | 10/10 | 4/10 | 14/14 | 13/14 |
| 20/12 06h | 6/10 | 7/10 | 3/14 | 9/14 |

## Avisos em viagens completas

Um aviso exige pelo menos 30% de probabilidade em algum ponto. A chuva pode ter ocorrido em outro ponto da mesma viagem. O restante do placar usa toda a janela, inclusive as simulações exploratórias.

| Percursos e saídas | mm em 1 h | Completas / encerradas | Aviso e chuva | Falsos avisos | Perdas | Sem aviso e abaixo do limiar |
|---|---|---:|---:|---:|---:|---:|
| 10 originais · regulares | ≥ 0,2 | 14/50 | 2 | 0 | 0 | 12 |
| 10 originais · regulares | ≥ 6 | 14/50 | 0 | 0 | 1 | 13 |
| 14 adicionais · regulares | ≥ 0,2 | 26/70 | 1 | 8 | 1 | 16 |
| 14 adicionais · regulares | ≥ 6 | 26/70 | 0 | 0 | 0 | 26 |
| 10 originais · outras | ≥ 0,2 | 77/240 | 6 | 11 | 4 | 56 |
| 10 originais · outras | ≥ 6 | 77/240 | 0 | 0 | 1 | 76 |
| 14 adicionais · outras | ≥ 0,2 | 136/328 | 13 | 41 | 7 | 75 |
| 14 adicionais · outras | ≥ 6 | 136/328 | 0 | 0 | 2 | 134 |

## Passagens verificadas individualmente

Cada par compara previsão e medição na mesma estação e hora. As passagens das parciais já estão no total. As duas faixas de chuva usam as mesmas medições. Não some essas linhas. Um traço indica ausência de casos avaliáveis. A última coluna mostra quantas vezes choveu no limiar indicado entre os pares previstos com 0%.

| Percursos e saídas | mm em 1 h | Passagens | Pares / possíveis | Aviso e chuva | Falsos avisos | Perdas | Sem aviso e abaixo do limiar | Perdas / previsões de 0% |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 10 originais · regulares | ≥ 0,2 | Todas | 55/120 | 2 | 5 | 0 | 48 | 0/19 |
| 10 originais · regulares | ≥ 0,2 | Das parciais | 25/42 | 0 | 4 | 0 | 21 | 0/7 |
| 10 originais · regulares | ≥ 6 | Todas | 55/120 | 0 | 0 | 1 | 54 | 1/53 |
| 10 originais · regulares | ≥ 6 | Das parciais | 25/42 | 0 | 0 | 0 | 25 | 0/24 |
| 14 adicionais · regulares | ≥ 0,2 | Todas | 68/140 | 2 | 14 | 1 | 51 | 0/10 |
| 14 adicionais · regulares | ≥ 0,2 | Das parciais | 16/32 | 1 | 2 | 0 | 13 | 0/1 |
| 14 adicionais · regulares | ≥ 6 | Todas | 68/140 | 0 | 0 | 1 | 67 | 1/64 |
| 14 adicionais · regulares | ≥ 6 | Das parciais | 16/32 | 0 | 0 | 1 | 15 | 1/14 |
| 10 originais · outras | ≥ 0,2 | Todas | 276/573 | 7 | 29 | 8 | 232 | 1/93 |
| 10 originais · outras | ≥ 0,2 | Das parciais | 104/193 | 2 | 9 | 2 | 91 | 0/39 |
| 10 originais · outras | ≥ 6 | Todas | 276/573 | 0 | 0 | 1 | 275 | 1/267 |
| 10 originais · outras | ≥ 6 | Das parciais | 104/193 | 0 | 0 | 0 | 104 | 0/102 |
| 14 adicionais · outras | ≥ 0,2 | Todas | 343/656 | 19 | 70 | 10 | 244 | 0/41 |
| 14 adicionais · outras | ≥ 0,2 | Das parciais | 71/142 | 6 | 10 | 3 | 52 | 0/12 |
| 14 adicionais · outras | ≥ 6 | Todas | 343/656 | 0 | 0 | 4 | 339 | 3/310 |
| 14 adicionais · outras | ≥ 6 | Das parciais | 71/142 | 0 | 0 | 2 | 69 | 2/64 |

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
| 10 originais · outras | 192 | 0 | 43 | 0 | 9 |
| 14 adicionais · outras | 224 | 0 | 50 | 0 | 17 |

<details>
<summary>10 originais · saídas regulares por região, rede e percurso</summary>

Saídas completas sem reserva · 8. Com reserva · 14. Pares válidos · 36 sem reserva e 55 com reserva. Passagens com chuva medida e sem previsão · 2.

Viagens com aviso e chuva · 2. Sem coincidência de ponto · 0. Diferença absoluta média entre primeiro aviso e primeira chuva · 1,00 h.

| Região ou rede | Passagens | Com previsão | Dessas, de reserva | Com medição | Pares válidos |
|---|---:|---:|---:|---:|---:|
| Centro-Oeste | 30 | 17 | 5 | 22 | 14 |
| Nordeste | 30 | 16 | 4 | 16 | 11 |
| Norte | 20 | 11 | 3 | 14 | 9 |
| Sudeste | 20 | 12 | 4 | 14 | 10 |
| Sul | 20 | 12 | 4 | 18 | 11 |
| CEMADEN | 45 | 27 | 9 | 45 | 27 |
| INMET | 75 | 41 | 11 | 39 | 28 |

### Por que faltam medições?

- Boletim sem medições · 33
- Boletim sem medida de chuva · 3

### Chuva de pelo menos 0,2 mm por percurso

| Região | Percurso | Completas / encerradas | Parciais | Falsos avisos | Perdas | Pares / passagens |
|---|---|---:|---:|---:|---:|---:|
| Norte | Boa Vista → Pacaraima | 3/5 | 0 | 0 | 0 | 6/10 |
| Norte | Belém → Tomé-Açu | 0/5 | 3 | — | — | 3/10 |
| Nordeste | Campina Grande → Cabaceiras → Arcoverde | 0/5 | 3 | — | — | 5/15 |
| Nordeste | Salvador → Lauro de Freitas → Itabaianinha | 0/5 | 3 | — | — | 6/15 |
| Centro-Oeste | Brasília → Alexânia → Morrinhos | 1/5 | 2 | 0 | 0 | 7/15 |
| Centro-Oeste | Águas Emendadas → Cidade Estrutural → Luziânia | 1/5 | 2 | 0 | 0 | 7/15 |
| Sudeste | Petrópolis → Nova Friburgo | 2/5 | 1 | 0 | 0 | 5/10 |
| Sudeste | Vitória → Linhares | 2/5 | 1 | 0 | 0 | 5/10 |
| Sul | Curitiba → Paranaguá | 2/5 | 1 | 0 | 0 | 5/10 |
| Sul | Porto Alegre → Canela | 3/5 | 0 | 0 | 0 | 6/10 |

</details>

<details>
<summary>14 adicionais · saídas regulares por região, rede e percurso</summary>

Saídas completas sem reserva · 23. Com reserva · 26. Pares válidos · 51 sem reserva e 68 com reserva. Passagens com chuva medida e sem previsão · 4.

Viagens com aviso e chuva · 1. Sem coincidência de ponto · 0. Diferença absoluta média entre primeiro aviso e primeira chuva · 3,00 h.

| Região ou rede | Passagens | Com previsão | Dessas, de reserva | Com medição | Pares válidos |
|---|---:|---:|---:|---:|---:|
| Centro-Oeste | 20 | 11 | 3 | 16 | 9 |
| Nordeste | 30 | 16 | 4 | 27 | 15 |
| Norte | 40 | 20 | 4 | 35 | 20 |
| Sudeste | 20 | 10 | 2 | 16 | 9 |
| Sul | 30 | 16 | 4 | 24 | 15 |
| CEMADEN | 85 | 45 | 11 | 85 | 45 |
| INMET | 55 | 28 | 6 | 33 | 23 |

### Por que faltam medições?

- Boletim sem medições · 19
- Boletim sem medida de chuva · 3

### Chuva de pelo menos 0,2 mm por percurso

| Região | Percurso | Completas / encerradas | Parciais | Falsos avisos | Perdas | Pares / passagens |
|---|---|---:|---:|---:|---:|---:|
| Norte | Araguaína → Araguatins | 2/5 | 1 | 2 | 0 | 5/10 |
| Norte | Altamira → Pacajá | 2/5 | 1 | 2 | 0 | 5/10 |
| Norte | Feijó → Cruzeiro do Sul | 2/5 | 1 | 1 | 0 | 5/10 |
| Norte | Porto Velho → Guajará-Mirim | 2/5 | 1 | 1 | 0 | 5/10 |
| Nordeste | Teresina → Caxias | 2/5 | 1 | 0 | 0 | 5/10 |
| Nordeste | Camaragibe → Tibau do Sul | 2/5 | 1 | 0 | 0 | 5/10 |
| Nordeste | Petrolina → Crato | 2/5 | 1 | 0 | 0 | 5/10 |
| Centro-Oeste | Campo Verde → Chapada dos Guimarães | 2/5 | 1 | 0 | 0 | 5/10 |
| Centro-Oeste | Campo Grande → Dourados | 1/5 | 2 | 0 | 0 | 4/10 |
| Sudeste | Belo Horizonte → São João del-Rei | 2/5 | 1 | 0 | 0 | 5/10 |
| Sudeste | Itapira → Santos | 1/5 | 2 | 0 | 0 | 4/10 |
| Sul | Itajaí → Florianópolis | 2/5 | 1 | 0 | 0 | 5/10 |
| Sul | Santo Augusto → Passo Fundo | 2/5 | 1 | 1 | 0 | 5/10 |
| Sul | Caxias do Sul → São Joaquim | 2/5 | 1 | 1 | 1 | 5/10 |

</details>

Os dados do Cemaden são provisórios. Uma tempestade pode afetar vários pontos e horas. A simulação não mede o que ocorreu entre os pontos nem a precisão da navegação. Não há GPS de usuários ou alteração de pesos.

[Saídas regulares (CSV)](routes-audit.csv) · [Demais horários (CSV comprimido)](routes-hourly.csv.gz) · [Métricas e cronologia (JSON)](routes.json) · [Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ROTA.md)
