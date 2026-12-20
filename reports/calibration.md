# A correção da chance de chuva depende da região, do prazo e do tipo previsto?

Coletas desde 2026-12-19T00:00:00Z. Corte exclusivo em 2026-12-20T20:44:35Z, em UTC. 2520 combinações de estação e hora com previsão em tempo hábil.

**Reconstituição exploratória.** Ajustamos cada método só com medições já disponíveis antes da primeira coleta do bloco de seis horas. Os dias de teste podem ter sido examinados antes. Nada muda nos aplicativos.

Cada alvo usa os mesmos pares para todos os métodos. Brier menor é melhor. Falsos e perdas simulam um aviso a partir de 30%. A última linha de cada tabela principal preserva essa decisão por construção. Outros cortes podem ter resultados diferentes.

Nos recortes, cada coluna mostra a diferença frente ao original em **Brier / falsos / perdas**. Valores positivos indicam piora. Uma tempestade pode atingir vários instrumentos e horas. Confira os dias com eventos antes de interpretar diferenças pequenas.

## Caminho · pelo menos 0,2 mm

1344 pares de 1818 com medição e probabilidade original. Estações avaliadas · 87. Ocorrências · 42. Dias com evento / dias de teste · 2 / 2.

Sem medição · 702. Com medição e sem probabilidade original · 0. Sem ajuste comum · 474, incluindo 44 ocorrências.

| Método | Brier | Δ Brier | Viés médio | Detectadas | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0,05822 | 0,00000 | 0,10051 | 26 | 202 | 16 |
| Frequência passada | 0,04694 | -0,01128 | 0,12357 | 0 | 0 | 42 |
| Logística do ensaio | 0,04796 | -0,01025 | 0,07844 | 24 | 133 | 18 |
| Bayes hierárquico | 0,05367 | -0,00455 | 0,10238 | 25 | 187 | 17 |
| Isotônica | 0,03093 | -0,02729 | 0,02445 | 1 | 15 | 41 |
| Logística por par | 0,03018 | -0,02803 | 0,02011 | 1 | 15 | 41 |
| Região × prazo | 0,02963 | -0,02858 | 0,01769 | 2 | 19 | 40 |
| Região × prazo × tipo | 0,02963 | -0,02859 | 0,01844 | 2 | 16 | 40 |
| Mesma decisão a 30% | 0,03578 | -0,02244 | 0,04213 | 26 | 202 | 16 |

O viés é a probabilidade média menos a frequência observada. Acrescentar o tipo previsto ao ajuste por região e prazo mudou o Brier em -0,00001. Em 1001 pares havia exemplos da mesma região e prazo no treino. Em 986 também havia o mesmo tipo previsto. Para combinações inéditas, o ajuste usa a logística por par.

O tipo vem do código de tempo do Open-Meteo na mesma rodada. Mesmo sem sinal de precipitação nesse código, pode chover.

| Recorte | Pares | Eventos | Dias | Logística do ensaio | Isotônica | Bayes | Região × prazo × tipo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 196 | 11 | 2 | -0,00249 / -6 / +0 | 0,00929 / -10 / +10 | 0,00286 / +0 / +0 | 0,00734 / -10 / +9 |
| Nordeste | 368 | 0 | 2 | -0,00195 / -5 / +0 | -0,00392 / -5 / +0 | 0,00109 / +0 / +0 | -0,00456 / -5 / +0 |
| Norte | 359 | 17 | 2 | -0,01685 / -34 / +2 | -0,04130 / -93 / +13 | -0,00850 / -10 / +1 | -0,04386 / -93 / +13 |
| Sudeste | 193 | 10 | 2 | -0,00909 / -5 / +0 | -0,02831 / -23 / +1 | -0,00355 / +0 / +0 | -0,02633 / -21 / +1 |
| Sul | 228 | 4 | 2 | -0,02092 / -19 / +0 | -0,07353 / -56 / +1 | -0,01464 / -5 / +0 | -0,07613 / -57 / +1 |
| 0-2h | 479 | 14 | 2 | -0,01119 / -30 / +1 | -0,03124 / -74 / +8 | -0,00542 / -7 / +0 | -0,03204 / -74 / +8 |
| 2-6h | 522 | 15 | 1 | -0,01330 / -26 / +0 | -0,03922 / -91 / +9 | -0,00704 / -8 / +0 | -0,04059 / -90 / +8 |
| 6-18h | 343 | 13 | 1 | -0,00431 / -13 / +1 | -0,00361 / -22 / +8 | 0,00045 / +0 / +1 | -0,00552 / -22 / +8 |
| Garoa | 290 | 16 | 2 | -0,02494 / -38 / +1 | -0,07177 / -107 / +15 | -0,01470 / -8 / +1 | -0,07622 / -106 / +14 |
| Sem indicação de precipitação | 1008 | 21 | 2 | -0,00453 / -26 / +1 | -0,00965 / -56 / +6 | -0,00042 / -7 / +0 | -0,00990 / -55 / +6 |
| Chuva | 1 | 1 | 1 | 0,07752 / +0 / +0 | 0,21160 / +0 / +0 | -0,00897 / +0 / +0 | 0,20359 / +0 / +0 |
| Pancadas | 21 | 3 | 2 | -0,03850 / -2 / +0 | -0,08554 / -10 / +3 | -0,02343 / +0 / +0 | -0,09383 / -10 / +3 |
| Trovoada | 24 | 1 | 2 | -0,05216 / -3 / +0 | -0,18961 / -14 / +1 | -0,03858 / +0 / +0 | -0,19088 / -15 / +1 |

## Caminho · pelo menos 6 mm

540 pares de 1818 com medição e probabilidade original. Estações avaliadas · 87. Ocorrências · 3. Dias com evento / dias de teste · 1 / 1.

Sem medição · 702. Com medição e sem probabilidade original · 0. Sem ajuste comum · 1278, incluindo 10 ocorrências.

| Método | Brier | Δ Brier | Viés médio | Detectadas | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0,00558 | 0,00000 | -0,00476 | 0 | 0 | 3 |
| Frequência passada | 0,00766 | 0,00209 | 0,04624 | 0 | 0 | 3 |
| Logística do ensaio | 0,00555 | -0,00002 | 0,00008 | 0 | 0 | 3 |
| Bayes hierárquico | 0,00559 | 0,00002 | 0,00381 | 0 | 0 | 3 |
| Isotônica | 0,00555 | -0,00003 | 0,00163 | 0 | 0 | 3 |
| Logística por par | 0,00556 | -0,00001 | 0,00155 | 0 | 0 | 3 |
| Região × prazo | 0,00556 | -0,00002 | 0,00142 | 0 | 0 | 3 |
| Região × prazo × tipo | 0,00556 | -0,00001 | 0,00152 | 0 | 0 | 3 |
| Mesma decisão a 30% | 0,00556 | -0,00001 | 0,00152 | 0 | 0 | 3 |

O viés é a probabilidade média menos a frequência observada. Acrescentar o tipo previsto ao ajuste por região e prazo mudou o Brier em 0,00001. Em 540 pares havia exemplos da mesma região e prazo no treino. Em 531 também havia o mesmo tipo previsto. Para combinações inéditas, o ajuste usa a logística por par.

O tipo vem do código de tempo do Open-Meteo na mesma rodada. Mesmo sem sinal de precipitação nesse código, pode chover.

| Recorte | Pares | Eventos | Dias | Logística do ensaio | Isotônica | Bayes | Região × prazo × tipo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 74 | 3 | 1 | -0,00038 / +0 / +0 | -0,00053 / +0 / +0 | -0,00059 / +0 / +0 | -0,00047 / +0 / +0 |
| Nordeste | 149 | 0 | 1 | 0,00002 / +0 / +0 | 0,00004 / +0 / +0 | 0,00006 / +0 / +0 | 0,00003 / +0 / +0 |
| Norte | 143 | 0 | 1 | 0,00004 / +0 / +0 | 0,00008 / +0 / +0 | 0,00013 / +0 / +0 | 0,00007 / +0 / +0 |
| Sudeste | 77 | 0 | 1 | 0,00004 / +0 / +0 | 0,00000 / +0 / +0 | 0,00019 / +0 / +0 | 0,00010 / +0 / +0 |
| Sul | 97 | 0 | 1 | 0,00004 / +0 / +0 | 0,00006 / +0 / +0 | 0,00012 / +0 / +0 | 0,00007 / +0 / +0 |
| 0-2h | 305 | 2 | 1 | -0,00003 / +0 / +0 | -0,00005 / +0 / +0 | 0,00001 / +0 / +0 | -0,00003 / +0 / +0 |
| 2-6h | 235 | 1 | 1 | -0,00001 / +0 / +0 | -0,00001 / +0 / +0 | 0,00003 / +0 / +0 | 0,00000 / +0 / +0 |
| Garoa | 166 | 2 | 1 | -0,00008 / +0 / +0 | -0,00013 / +0 / +0 | -0,00003 / +0 / +0 | -0,00006 / +0 / +0 |
| Sem indicação de precipitação | 348 | 0 | 1 | 0,00002 / +0 / +0 | 0,00005 / +0 / +0 | 0,00008 / +0 / +0 | 0,00004 / +0 / +0 |
| Pancadas | 8 | 1 | 1 | -0,00119 / +0 / +0 | -0,00177 / +0 / +0 | -0,00181 / +0 / +0 | -0,00148 / +0 / +0 |
| Trovoada | 18 | 0 | 1 | 0,00004 / +0 / +0 | 0,00003 / +0 / +0 | 0,00013 / +0 / +0 | 0,00007 / +0 / +0 |

## Ponto · mais de 0,1 mm

1344 pares de 1818 com medição e probabilidade original. Estações avaliadas · 87. Ocorrências · 42. Dias com evento / dias de teste · 2 / 2.

Sem medição · 702. Com medição e sem probabilidade original · 0. Sem ajuste comum · 474, incluindo 44 ocorrências.

| Método | Brier | Δ Brier | Viés médio | Detectadas | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0,10871 | 0,00000 | 0,17520 | 25 | 313 | 17 |
| Frequência passada | 0,04694 | -0,06177 | 0,12357 | 0 | 0 | 42 |
| Logística do ensaio | 0,07373 | -0,03498 | 0,11783 | 23 | 193 | 19 |
| Bayes hierárquico | 0,08518 | -0,02352 | 0,15124 | 24 | 250 | 18 |
| Isotônica | 0,03048 | -0,07823 | 0,01665 | 0 | 0 | 42 |
| Logística por par | 0,03090 | -0,07781 | 0,02192 | 0 | 9 | 42 |
| Região × prazo | 0,03024 | -0,07846 | 0,01862 | 0 | 10 | 42 |
| Região × prazo × tipo | 0,03051 | -0,07820 | 0,01984 | 0 | 9 | 42 |
| Mesma decisão a 30% | 0,04353 | -0,06518 | 0,06922 | 25 | 313 | 17 |

O viés é a probabilidade média menos a frequência observada. Acrescentar o tipo previsto ao ajuste por região e prazo mudou o Brier em 0,00026. Em 1001 pares havia exemplos da mesma região e prazo no treino. Em 986 também havia o mesmo tipo previsto. Para combinações inéditas, o ajuste usa a logística por par.

O tipo vem do código de tempo do Open-Meteo na mesma rodada. Mesmo sem sinal de precipitação nesse código, pode chover.

| Recorte | Pares | Eventos | Dias | Logística do ensaio | Isotônica | Bayes | Região × prazo × tipo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 196 | 11 | 2 | -0,00799 / -7 / +0 | 0,01198 / -11 / +11 | -0,00223 / -3 / +0 | 0,01144 / -11 / +11 |
| Nordeste | 368 | 0 | 2 | -0,02606 / -36 / +0 | -0,04930 / -58 / +0 | -0,01200 / -18 / +0 | -0,05014 / -58 / +0 |
| Norte | 359 | 17 | 2 | -0,05533 / -33 / +1 | -0,12394 / -128 / +11 | -0,04236 / -18 / +1 | -0,12531 / -126 / +11 |
| Sudeste | 193 | 10 | 2 | -0,02255 / -16 / +0 | -0,04857 / -33 / +2 | -0,01333 / -6 / +0 | -0,04865 / -33 / +2 |
| Sul | 228 | 4 | 2 | -0,05104 / -28 / +1 | -0,15561 / -83 / +1 | -0,03941 / -18 / +0 | -0,15139 / -76 / +1 |
| 0-2h | 479 | 14 | 2 | -0,04135 / -53 / +0 | -0,09018 / -138 / +9 | -0,02840 / -28 / +0 | -0,08974 / -133 / +9 |
| 2-6h | 522 | 15 | 1 | -0,04194 / -45 / +1 | -0,10720 / -140 / +8 | -0,03069 / -27 / +1 | -0,10692 / -136 / +8 |
| 6-18h | 343 | 13 | 1 | -0,01548 / -22 / +1 | -0,01745 / -35 / +8 | -0,00582 / -8 / +0 | -0,01838 / -35 / +8 |
| Garoa | 290 | 16 | 2 | -0,08254 / -45 / +1 | -0,20062 / -162 / +16 | -0,06081 / -18 / +0 | -0,20100 / -157 / +16 |
| Sem indicação de precipitação | 1008 | 21 | 2 | -0,01911 / -65 / +1 | -0,03444 / -119 / +5 | -0,01099 / -41 / +1 | -0,03495 / -118 / +5 |
| Chuva | 1 | 1 | 1 | 0,16070 / +0 / +0 | 0,28679 / +0 / +0 | 0,04591 / +0 / +0 | 0,30413 / +0 / +0 |
| Pancadas | 21 | 3 | 2 | -0,06924 / -5 / +0 | -0,16338 / -13 / +3 | -0,04750 / -2 / +0 | -0,15017 / -12 / +3 |
| Trovoada | 24 | 1 | 2 | -0,10470 / -5 / +0 | -0,37923 / -19 / +1 | -0,08135 / -2 / +0 | -0,36375 / -17 / +1 |

[Histórico diário, regressões, cruzamentos, versões e curvas de calibração](calibration.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/CALIBRACAO.md)

Fontes abertas de Open-Meteo, INMET, Cemaden e NOAA-GHCNh. Leituras do Cemaden sujeitas a revisão. A confirmação de br-rain-v1 permanece fora desta análise.
