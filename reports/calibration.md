# A correção da chance de chuva depende da região, do prazo e do tipo previsto?

Coletas desde 2026-12-19T00:00:00Z. Corte exclusivo em 2026-12-20T18:15:00Z, em UTC. 2340 combinações de estação e hora com previsão em tempo hábil.

**Reconstituição exploratória.** Ajustamos cada método só com medições já disponíveis antes da primeira coleta do bloco de seis horas. Os dias de teste podem ter sido examinados antes. Nada muda nos aplicativos.

Cada alvo usa os mesmos pares para todos os métodos. Brier menor é melhor. Falsos e perdas simulam um aviso a partir de 30%. A última linha de cada tabela principal preserva essa decisão por construção. Outros cortes podem ter resultados diferentes.

Nos recortes, cada coluna mostra a diferença frente ao original em **Brier / falsos / perdas**. Valores positivos indicam piora. Uma tempestade pode atingir vários instrumentos e horas. Confira os dias com eventos antes de interpretar diferenças pequenas.

## Caminho · pelo menos 0,2 mm

1252 pares de 1726 com medição e probabilidade original. Estações avaliadas · 87. Ocorrências · 40. Dias com evento / dias de teste · 2 / 2.

Sem medição · 614. Com medição e sem probabilidade original · 0. Sem ajuste comum · 474, incluindo 44 ocorrências.

| Método | Brier | Δ Brier | Viés médio | Detectadas | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0,05041 | 0,00000 | 0,08727 | 24 | 161 | 16 |
| Frequência passada | 0,04830 | -0,00211 | 0,12645 | 0 | 0 | 40 |
| Logística do ensaio | 0,04164 | -0,00876 | 0,06647 | 22 | 100 | 18 |
| Bayes hierárquico | 0,04737 | -0,00304 | 0,09059 | 23 | 147 | 17 |
| Isotônica | 0,02991 | -0,02050 | 0,01910 | 1 | 6 | 39 |
| Logística por par | 0,02911 | -0,02130 | 0,01429 | 1 | 6 | 39 |
| Região × prazo | 0,02910 | -0,02131 | 0,01280 | 2 | 11 | 38 |
| Região × prazo × tipo | 0,02891 | -0,02150 | 0,01336 | 2 | 7 | 38 |
| Mesma decisão a 30% | 0,03410 | -0,01631 | 0,03468 | 24 | 161 | 16 |

O viés é a probabilidade média menos a frequência observada. Acrescentar o tipo previsto ao ajuste por região e prazo mudou o Brier em -0,00019. Em 909 pares havia exemplos da mesma região e prazo no treino. Em 896 também havia o mesmo tipo previsto. Para combinações inéditas, o ajuste usa a logística por par.

O tipo vem do código de tempo do Open-Meteo na mesma rodada. Mesmo sem sinal de precipitação nesse código, pode chover.

| Recorte | Pares | Eventos | Dias | Logística do ensaio | Isotônica | Bayes | Região × prazo × tipo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 188 | 9 | 2 | -0,00272 / -5 / +0 | 0,00717 / -9 / +8 | 0,00255 / +0 / +0 | 0,00531 / -9 / +7 |
| Nordeste | 340 | 0 | 2 | -0,00190 / -4 / +0 | -0,00367 / -4 / +0 | 0,00107 / +0 / +0 | -0,00438 / -4 / +0 |
| Norte | 331 | 17 | 2 | -0,01472 / -31 / +2 | -0,03276 / -77 / +13 | -0,00673 / -9 / +1 | -0,03480 / -77 / +13 |
| Sudeste | 185 | 10 | 2 | -0,00759 / -5 / +0 | -0,02183 / -20 / +1 | -0,00235 / +0 / +0 | -0,01965 / -19 / +1 |
| Sul | 208 | 4 | 2 | -0,01702 / -16 / +0 | -0,05231 / -45 / +1 | -0,00955 / -5 / +0 | -0,05422 / -45 / +1 |
| 0-2h | 431 | 13 | 2 | -0,00870 / -26 / +1 | -0,01963 / -57 / +7 | -0,00277 / -7 / +0 | -0,01973 / -57 / +7 |
| 2-6h | 478 | 14 | 1 | -0,01202 / -22 / +0 | -0,03340 / -76 / +8 | -0,00579 / -7 / +0 | -0,03457 / -75 / +7 |
| 6-18h | 343 | 13 | 1 | -0,00431 / -13 / +1 | -0,00361 / -22 / +8 | 0,00045 / +0 / +1 | -0,00552 / -22 / +8 |
| Garoa | 257 | 15 | 2 | -0,02123 / -33 / +1 | -0,05242 / -86 / +14 | -0,01044 / -7 / +1 | -0,05656 / -86 / +13 |
| Sem indicação de precipitação | 958 | 20 | 2 | -0,00429 / -24 / +1 | -0,00908 / -49 / +5 | -0,00032 / -7 / +0 | -0,00919 / -48 / +5 |
| Chuva | 1 | 1 | 1 | 0,07752 / +0 / +0 | 0,21160 / +0 / +0 | -0,00897 / +0 / +0 | 0,20359 / +0 / +0 |
| Pancadas | 19 | 3 | 2 | -0,03483 / -2 / +0 | -0,06386 / -9 / +3 | -0,01788 / +0 / +0 | -0,06898 / -9 / +3 |
| Trovoada | 17 | 1 | 2 | -0,04827 / -2 / +0 | -0,14634 / -11 / +1 | -0,02747 / +0 / +0 | -0,14554 / -11 / +1 |

## Caminho · pelo menos 6 mm

448 pares de 1726 com medição e probabilidade original. Estações avaliadas · 87. Ocorrências · 3. Dias com evento / dias de teste · 1 / 1.

Sem medição · 614. Com medição e sem probabilidade original · 0. Sem ajuste comum · 1278, incluindo 10 ocorrências.

| Método | Brier | Δ Brier | Viés médio | Detectadas | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0,00671 | 0,00000 | -0,00612 | 0 | 0 | 3 |
| Frequência passada | 0,00868 | 0,00197 | 0,04502 | 0 | 0 | 3 |
| Logística do ensaio | 0,00667 | -0,00004 | -0,00130 | 0 | 0 | 3 |
| Bayes hierárquico | 0,00669 | -0,00002 | 0,00233 | 0 | 0 | 3 |
| Isotônica | 0,00667 | -0,00004 | 0,00034 | 0 | 0 | 3 |
| Logística por par | 0,00667 | -0,00004 | 0,00008 | 0 | 0 | 3 |
| Região × prazo | 0,00666 | -0,00004 | -0,00001 | 0 | 0 | 3 |
| Região × prazo × tipo | 0,00667 | -0,00004 | 0,00007 | 0 | 0 | 3 |
| Mesma decisão a 30% | 0,00667 | -0,00004 | 0,00007 | 0 | 0 | 3 |

O viés é a probabilidade média menos a frequência observada. Acrescentar o tipo previsto ao ajuste por região e prazo mudou o Brier em 0,00001. Em 448 pares havia exemplos da mesma região e prazo no treino. Em 441 também havia o mesmo tipo previsto. Para combinações inéditas, o ajuste usa a logística por par.

O tipo vem do código de tempo do Open-Meteo na mesma rodada. Mesmo sem sinal de precipitação nesse código, pode chover.

| Recorte | Pares | Eventos | Dias | Logística do ensaio | Isotônica | Bayes | Região × prazo × tipo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 66 | 3 | 1 | -0,00043 / +0 / +0 | -0,00060 / +0 / +0 | -0,00068 / +0 / +0 | -0,00054 / +0 / +0 |
| Nordeste | 121 | 0 | 1 | 0,00002 / +0 / +0 | 0,00004 / +0 / +0 | 0,00006 / +0 / +0 | 0,00003 / +0 / +0 |
| Norte | 115 | 0 | 1 | 0,00004 / +0 / +0 | 0,00008 / +0 / +0 | 0,00013 / +0 / +0 | 0,00007 / +0 / +0 |
| Sudeste | 69 | 0 | 1 | 0,00002 / +0 / +0 | 0,00004 / +0 / +0 | 0,00008 / +0 / +0 | 0,00004 / +0 / +0 |
| Sul | 77 | 0 | 1 | 0,00003 / +0 / +0 | 0,00007 / +0 / +0 | 0,00011 / +0 / +0 | 0,00007 / +0 / +0 |
| 0-2h | 257 | 2 | 1 | -0,00005 / +0 / +0 | -0,00005 / +0 / +0 | -0,00004 / +0 / +0 | -0,00005 / +0 / +0 |
| 2-6h | 191 | 1 | 1 | -0,00002 / +0 / +0 | -0,00002 / +0 / +0 | 0,00001 / +0 / +0 | -0,00001 / +0 / +0 |
| Garoa | 133 | 2 | 1 | -0,00012 / +0 / +0 | -0,00015 / +0 / +0 | -0,00014 / +0 / +0 | -0,00012 / +0 / +0 |
| Sem indicação de precipitação | 298 | 0 | 1 | 0,00003 / +0 / +0 | 0,00005 / +0 / +0 | 0,00008 / +0 / +0 | 0,00004 / +0 / +0 |
| Pancadas | 6 | 1 | 1 | -0,00160 / +0 / +0 | -0,00237 / +0 / +0 | -0,00248 / +0 / +0 | -0,00202 / +0 / +0 |
| Trovoada | 11 | 0 | 1 | 0,00004 / +0 / +0 | 0,00002 / +0 / +0 | 0,00015 / +0 / +0 | 0,00007 / +0 / +0 |

## Ponto · mais de 0,1 mm

1252 pares de 1726 com medição e probabilidade original. Estações avaliadas · 87. Ocorrências · 40. Dias com evento / dias de teste · 2 / 2.

Sem medição · 614. Com medição e sem probabilidade original · 0. Sem ajuste comum · 474, incluindo 44 ocorrências.

| Método | Brier | Δ Brier | Viés médio | Detectadas | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0,09186 | 0,00000 | 0,15409 | 23 | 255 | 17 |
| Frequência passada | 0,04830 | -0,04356 | 0,12645 | 0 | 0 | 40 |
| Logística do ensaio | 0,06067 | -0,03119 | 0,09914 | 21 | 148 | 19 |
| Bayes hierárquico | 0,07177 | -0,02009 | 0,13257 | 22 | 200 | 18 |
| Isotônica | 0,03044 | -0,06142 | 0,01225 | 0 | 0 | 40 |
| Logística por par | 0,03005 | -0,06182 | 0,01688 | 0 | 3 | 40 |
| Região × prazo | 0,02986 | -0,06200 | 0,01446 | 0 | 5 | 40 |
| Região × prazo × tipo | 0,02989 | -0,06197 | 0,01548 | 0 | 3 | 40 |
| Mesma decisão a 30% | 0,04109 | -0,05077 | 0,06005 | 23 | 255 | 17 |

O viés é a probabilidade média menos a frequência observada. Acrescentar o tipo previsto ao ajuste por região e prazo mudou o Brier em 0,00003. Em 909 pares havia exemplos da mesma região e prazo no treino. Em 896 também havia o mesmo tipo previsto. Para combinações inéditas, o ajuste usa a logística por par.

O tipo vem do código de tempo do Open-Meteo na mesma rodada. Mesmo sem sinal de precipitação nesse código, pode chover.

| Recorte | Pares | Eventos | Dias | Logística do ensaio | Isotônica | Bayes | Região × prazo × tipo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 188 | 9 | 2 | -0,00737 / -4 / +0 | 0,01004 / -7 / +9 | -0,00194 / -2 / +0 | 0,00934 / -7 / +9 |
| Nordeste | 340 | 0 | 2 | -0,02526 / -30 / +0 | -0,04686 / -50 / +0 | -0,01148 / -14 / +0 | -0,04768 / -50 / +0 |
| Norte | 331 | 17 | 2 | -0,04894 / -30 / +1 | -0,09423 / -104 / +11 | -0,03606 / -16 / +1 | -0,09585 / -104 / +11 |
| Sudeste | 185 | 10 | 2 | -0,01905 / -16 / +0 | -0,03716 / -29 / +2 | -0,01082 / -6 / +0 | -0,03721 / -29 / +2 |
| Sul | 208 | 4 | 2 | -0,04497 / -27 / +1 | -0,11921 / -65 / +1 | -0,03340 / -17 / +0 | -0,11790 / -62 / +1 |
| 0-2h | 431 | 13 | 2 | -0,03624 / -46 / +0 | -0,06184 / -105 / +8 | -0,02360 / -24 / +0 | -0,06271 / -105 / +8 |
| 2-6h | 478 | 14 | 1 | -0,03791 / -39 / +1 | -0,09261 / -115 / +7 | -0,02716 / -23 / +1 | -0,09259 / -112 / +7 |
| 6-18h | 343 | 13 | 1 | -0,01548 / -22 / +1 | -0,01745 / -35 / +8 | -0,00582 / -8 / +0 | -0,01838 / -35 / +8 |
| Garoa | 257 | 15 | 2 | -0,07451 / -42 / +1 | -0,15990 / -130 / +15 | -0,05218 / -16 / +0 | -0,16065 / -127 / +15 |
| Sem indicação de precipitação | 958 | 20 | 2 | -0,01781 / -56 / +1 | -0,03038 / -102 / +4 | -0,01006 / -35 / +1 | -0,03096 / -102 / +4 |
| Chuva | 1 | 1 | 1 | 0,16070 / +0 / +0 | 0,28679 / +0 / +0 | 0,04591 / +0 / +0 | 0,30413 / +0 / +0 |
| Pancadas | 19 | 3 | 2 | -0,06591 / -5 / +0 | -0,09327 / -11 / +3 | -0,04153 / -2 / +0 | -0,08969 / -11 / +3 |
| Trovoada | 17 | 1 | 2 | -0,10296 / -4 / +0 | -0,30721 / -12 / +1 | -0,07996 / -2 / +0 | -0,30844 / -12 / +1 |

[Histórico diário, regressões, cruzamentos, versões e curvas de calibração](calibration.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/CALIBRACAO.md)

Fontes abertas de Open-Meteo, INMET, Cemaden e NOAA-GHCNh. Leituras do Cemaden sujeitas a revisão. A confirmação de br-rain-v1 permanece fora desta análise.
