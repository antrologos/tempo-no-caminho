# A correção da chance de chuva depende da região, do prazo e do tipo previsto?

Coletas desde 2026-12-19T00:00:00Z. Corte exclusivo em 2026-12-20T22:53:17Z, em UTC. 2700 combinações de estação e hora com previsão em tempo hábil.

**Reconstituição exploratória.** Ajustamos cada método só com medições já disponíveis antes da primeira coleta do bloco de seis horas. Os dias de teste podem ter sido examinados antes. Nada muda nos aplicativos.

Cada alvo usa os mesmos pares para todos os métodos. Brier menor é melhor. Falsos e perdas simulam um aviso a partir de 30%. A última linha de cada tabela principal preserva essa decisão por construção. Outros cortes podem ter resultados diferentes.

Nos recortes, cada coluna mostra a diferença frente ao original em **Brier / falsos / perdas**. Valores positivos indicam piora. Uma tempestade pode atingir vários instrumentos e horas. Confira os dias com eventos antes de interpretar diferenças pequenas.

## Caminho · pelo menos 0,2 mm

1518 pares de 1992 com medição e probabilidade original. Estações avaliadas · 87. Ocorrências · 59. Dias com evento / dias de teste · 2 / 2.

Sem medição · 708. Com medição e sem probabilidade original · 0. Sem ajuste comum · 474, incluindo 44 ocorrências.

| Método | Brier | Δ Brier | Viés médio | Detectadas | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0,06668 | 0,00000 | 0,10511 | 36 | 249 | 23 |
| Frequência passada | 0,05167 | -0,01501 | 0,11044 | 0 | 0 | 59 |
| Logística do ensaio | 0,05591 | -0,01077 | 0,08178 | 32 | 168 | 27 |
| Bayes hierárquico | 0,06117 | -0,00551 | 0,10572 | 35 | 231 | 24 |
| Isotônica | 0,03765 | -0,02903 | 0,02063 | 5 | 30 | 54 |
| Logística por par | 0,03645 | -0,03023 | 0,01726 | 5 | 26 | 54 |
| Região × prazo | 0,03517 | -0,03151 | 0,01553 | 8 | 31 | 51 |
| Região × prazo × tipo | 0,03575 | -0,03093 | 0,01553 | 5 | 25 | 54 |
| Mesma decisão a 30% | 0,04196 | -0,02472 | 0,04066 | 36 | 249 | 23 |

O viés é a probabilidade média menos a frequência observada. Acrescentar o tipo previsto ao ajuste por região e prazo mudou o Brier em 0,00058. Em 1175 pares havia exemplos da mesma região e prazo no treino. Em 1159 também havia o mesmo tipo previsto. Para combinações inéditas, o ajuste usa a logística por par.

O tipo vem do código de tempo do Open-Meteo na mesma rodada. Mesmo sem sinal de precipitação nesse código, pode chover.

| Recorte | Pares | Eventos | Dias | Logística do ensaio | Isotônica | Bayes | Região × prazo × tipo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 224 | 17 | 2 | -0,00189 / -9 / +1 | 0,01171 / -13 / +11 | 0,00235 / +0 / +0 | 0,00876 / -13 / +10 |
| Nordeste | 414 | 0 | 2 | -0,00179 / -5 / +0 | -0,00361 / -5 / +0 | 0,00104 / +0 / +0 | -0,00419 / -5 / +0 |
| Norte | 403 | 20 | 2 | -0,01789 / -38 / +2 | -0,04563 / -103 / +13 | -0,00968 / -11 / +1 | -0,04841 / -108 / +14 |
| Sudeste | 221 | 18 | 2 | -0,00860 / -7 / +1 | -0,02093 / -30 / +6 | -0,00394 / +0 / +0 | -0,02118 / -28 / +6 |
| Sul | 256 | 4 | 2 | -0,02373 / -22 / +0 | -0,08663 / -68 / +1 | -0,01774 / -7 / +0 | -0,08982 / -70 / +1 |
| 0-2h | 519 | 18 | 2 | -0,01137 / -33 / +2 | -0,03156 / -81 / +9 | -0,00586 / -8 / +0 | -0,03251 / -83 / +9 |
| 2-6h | 656 | 28 | 1 | -0,01367 / -35 / +1 | -0,04031 / -116 / +14 | -0,00834 / -10 / +0 | -0,04297 / -119 / +14 |
| 6-18h | 343 | 13 | 1 | -0,00431 / -13 / +1 | -0,00361 / -22 / +8 | 0,00045 / +0 / +1 | -0,00552 / -22 / +8 |
| Garoa | 349 | 23 | 2 | -0,02619 / -45 / +2 | -0,07724 / -126 / +19 | -0,01709 / -10 / +1 | -0,08351 / -131 / +18 |
| Sem indicação de precipitação | 1112 | 27 | 2 | -0,00442 / -31 / +1 | -0,00887 / -65 / +6 | -0,00045 / -8 / +0 | -0,00926 / -64 / +7 |
| Chuva | 1 | 1 | 1 | 0,07752 / +0 / +0 | 0,21160 / +0 / +0 | -0,00897 / +0 / +0 | 0,20359 / +0 / +0 |
| Pancadas | 27 | 4 | 2 | -0,04276 / -2 / +0 | -0,12226 / -13 / +3 | -0,03149 / +0 / +0 | -0,12612 / -13 / +3 |
| Trovoada | 29 | 4 | 2 | -0,04191 / -3 / +1 | -0,14329 / -15 / +3 | -0,03556 / +0 / +0 | -0,14834 / -16 / +3 |

## Caminho · pelo menos 6 mm

714 pares de 1992 com medição e probabilidade original. Estações avaliadas · 87. Ocorrências · 3. Dias com evento / dias de teste · 1 / 1.

Sem medição · 708. Com medição e sem probabilidade original · 0. Sem ajuste comum · 1278, incluindo 10 ocorrências.

| Método | Brier | Δ Brier | Viés médio | Detectadas | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0,00424 | 0,00000 | -0,00318 | 0 | 0 | 3 |
| Frequência passada | 0,00647 | 0,00223 | 0,04777 | 0 | 0 | 3 |
| Logística do ensaio | 0,00423 | -0,00001 | 0,00164 | 0 | 0 | 3 |
| Bayes hierárquico | 0,00429 | 0,00006 | 0,00546 | 0 | 0 | 3 |
| Isotônica | 0,00422 | -0,00002 | 0,00314 | 0 | 0 | 3 |
| Logística por par | 0,00425 | 0,00001 | 0,00317 | 0 | 0 | 3 |
| Região × prazo | 0,00425 | 0,00002 | 0,00311 | 0 | 0 | 3 |
| Região × prazo × tipo | 0,00426 | 0,00002 | 0,00318 | 0 | 0 | 3 |
| Mesma decisão a 30% | 0,00426 | 0,00002 | 0,00318 | 0 | 0 | 3 |

O viés é a probabilidade média menos a frequência observada. Acrescentar o tipo previsto ao ajuste por região e prazo mudou o Brier em 0,00000. Em 714 pares havia exemplos da mesma região e prazo no treino. Em 704 também havia o mesmo tipo previsto. Para combinações inéditas, o ajuste usa a logística por par.

O tipo vem do código de tempo do Open-Meteo na mesma rodada. Mesmo sem sinal de precipitação nesse código, pode chover.

| Recorte | Pares | Eventos | Dias | Logística do ensaio | Isotônica | Bayes | Região × prazo × tipo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 102 | 3 | 1 | -0,00027 / +0 / +0 | -0,00037 / +0 / +0 | -0,00041 / +0 / +0 | -0,00033 / +0 / +0 |
| Nordeste | 195 | 0 | 1 | 0,00002 / +0 / +0 | 0,00004 / +0 / +0 | 0,00006 / +0 / +0 | 0,00003 / +0 / +0 |
| Norte | 187 | 0 | 1 | 0,00004 / +0 / +0 | 0,00007 / +0 / +0 | 0,00012 / +0 / +0 | 0,00006 / +0 / +0 |
| Sudeste | 105 | 0 | 1 | 0,00006 / +0 / +0 | -0,00005 / +0 / +0 | 0,00033 / +0 / +0 | 0,00020 / +0 / +0 |
| Sul | 125 | 0 | 1 | 0,00004 / +0 / +0 | 0,00006 / +0 / +0 | 0,00011 / +0 / +0 | 0,00007 / +0 / +0 |
| 0-2h | 345 | 2 | 1 | -0,00002 / +0 / +0 | -0,00004 / +0 / +0 | 0,00003 / +0 / +0 | -0,00001 / +0 / +0 |
| 2-6h | 369 | 1 | 1 | 0,00001 / +0 / +0 | -0,00000 / +0 / +0 | 0,00008 / +0 / +0 | 0,00005 / +0 / +0 |
| Garoa | 225 | 2 | 1 | -0,00005 / +0 / +0 | -0,00008 / +0 / +0 | 0,00002 / +0 / +0 | -0,00001 / +0 / +0 |
| Sem indicação de precipitação | 452 | 0 | 1 | 0,00002 / +0 / +0 | 0,00005 / +0 / +0 | 0,00007 / +0 / +0 | 0,00004 / +0 / +0 |
| Pancadas | 14 | 1 | 1 | -0,00055 / +0 / +0 | -0,00144 / +0 / +0 | -0,00014 / +0 / +0 | -0,00018 / +0 / +0 |
| Trovoada | 23 | 0 | 1 | 0,00007 / +0 / +0 | -0,00000 / +0 / +0 | 0,00031 / +0 / +0 | 0,00016 / +0 / +0 |

## Ponto · mais de 0,1 mm

1518 pares de 1992 com medição e probabilidade original. Estações avaliadas · 87. Ocorrências · 59. Dias com evento / dias de teste · 2 / 2.

Sem medição · 708. Com medição e sem probabilidade original · 0. Sem ajuste comum · 474, incluindo 44 ocorrências.

| Método | Brier | Δ Brier | Viés médio | Detectadas | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Original | 0,12986 | 0,00000 | 0,19542 | 39 | 405 | 20 |
| Frequência passada | 0,05167 | -0,07819 | 0,11044 | 0 | 0 | 59 |
| Logística do ensaio | 0,09131 | -0,03855 | 0,13462 | 35 | 268 | 24 |
| Bayes hierárquico | 0,10299 | -0,02687 | 0,16830 | 38 | 339 | 21 |
| Isotônica | 0,03706 | -0,09279 | 0,01387 | 0 | 0 | 59 |
| Logística por par | 0,03806 | -0,09180 | 0,02035 | 2 | 19 | 57 |
| Região × prazo | 0,03641 | -0,09345 | 0,01757 | 5 | 21 | 54 |
| Região × prazo × tipo | 0,03732 | -0,09254 | 0,01812 | 2 | 18 | 57 |
| Mesma decisão a 30% | 0,05086 | -0,07900 | 0,07317 | 39 | 405 | 20 |

O viés é a probabilidade média menos a frequência observada. Acrescentar o tipo previsto ao ajuste por região e prazo mudou o Brier em 0,00091. Em 1175 pares havia exemplos da mesma região e prazo no treino. Em 1159 também havia o mesmo tipo previsto. Para combinações inéditas, o ajuste usa a logística por par.

O tipo vem do código de tempo do Open-Meteo na mesma rodada. Mesmo sem sinal de precipitação nesse código, pode chover.

| Recorte | Pares | Eventos | Dias | Logística do ensaio | Isotônica | Bayes | Região × prazo × tipo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 224 | 17 | 2 | -0,01536 / -13 / +1 | -0,00657 / -30 / +14 | -0,00818 / -3 / +0 | -0,00776 / -30 / +14 |
| Nordeste | 414 | 0 | 2 | -0,02530 / -37 / +0 | -0,04766 / -62 / +0 | -0,01160 / -18 / +0 | -0,04844 / -62 / +0 |
| Norte | 403 | 20 | 2 | -0,06031 / -35 / +1 | -0,15298 / -160 / +14 | -0,04734 / -19 / +1 | -0,15467 / -153 / +12 |
| Sudeste | 221 | 18 | 2 | -0,02477 / -18 / +1 | -0,04525 / -44 / +10 | -0,01551 / -7 / +0 | -0,04589 / -44 / +10 |
| Sul | 256 | 4 | 2 | -0,05792 / -34 / +1 | -0,18753 / -109 / +1 | -0,04548 / -19 / +0 | -0,18052 / -98 / +1 |
| 0-2h | 519 | 18 | 2 | -0,04294 / -56 / +1 | -0,09933 / -157 / +13 | -0,03026 / -29 / +0 | -0,09913 / -150 / +12 |
| 2-6h | 656 | 28 | 1 | -0,04713 / -59 / +2 | -0,12702 / -213 / +18 | -0,03519 / -29 / +1 | -0,12610 / -202 / +17 |
| 6-18h | 343 | 13 | 1 | -0,01548 / -22 / +1 | -0,01745 / -35 / +8 | -0,00582 / -8 / +0 | -0,01838 / -35 / +8 |
| Garoa | 349 | 23 | 2 | -0,08539 / -52 / +2 | -0,23246 / -212 / +23 | -0,06480 / -20 / +0 | -0,23171 / -200 / +22 |
| Sem indicação de precipitação | 1112 | 27 | 2 | -0,02188 / -75 / +1 | -0,04042 / -154 / +8 | -0,01314 / -42 / +1 | -0,04127 / -153 / +7 |
| Chuva | 1 | 1 | 1 | 0,16070 / +0 / +0 | 0,28679 / +0 / +0 | 0,04591 / +0 / +0 | 0,30413 / +0 / +0 |
| Pancadas | 27 | 4 | 2 | -0,07987 / -5 / +0 | -0,22491 / -18 / +4 | -0,05895 / -2 / +0 | -0,20971 / -16 / +4 |
| Trovoada | 29 | 4 | 2 | -0,08227 / -5 / +1 | -0,31052 / -21 / +4 | -0,06948 / -2 / +0 | -0,28839 / -18 / +4 |

[Histórico diário, regressões, cruzamentos, versões e curvas de calibração](calibration.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/CALIBRACAO.md)

Fontes abertas de Open-Meteo, INMET, Cemaden e NOAA-GHCNh. Leituras do Cemaden sujeitas a revisão. A confirmação de br-rain-v1 permanece fora desta análise.
