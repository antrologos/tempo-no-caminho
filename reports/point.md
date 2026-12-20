# Tempo no Ponto · avaliação da previsão principal

Decisões desde 2026-11-20T17:13:13.028416+00:00 até 2026-12-20T17:13:13.028416+00:00 (corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos em locais públicos fixos.

[Métricas completas](latest.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PONTO.md)

## Cobertura por rede e painel

Cada grupo corresponde a uma região e uma faixa de antecedência nessa rede e painel. A tabela conta grupos com ao menos um par válido entre os grupos com oportunidades.

| Rede | Painel | Chance | Volume | Temperatura | Vento | Rajada |
|---|---|---:|---:|---:|---:|---:|
| CEMADEN | cemaden.csv | 25/25 | 25/25 | — | — | — |
| CEMADEN | extra.csv | 20/20 | 20/20 | — | — | — |
| INMET | points.csv | 0/30 | 0/30 | — | — | 0/30 |
| INMET | stations.csv | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 |
| NOAA-AWC | points.csv | — | — | 30/30 | 30/30 | — |
| NOAA-GHCNh | points.csv | 0/6 | 0/6 | — | — | — |
| NOAA-GHCNh | stations.csv | 0/25 | 0/25 | — | — | — |

## Como ler

- A chance se refere a **mais de 0,1 mm na hora**. Brier menor indica menor erro quadrático. O desvio de calibração compara chances e frequências em faixas de dez pontos percentuais, ponderadas pelo número de pares.
- O viés é previsão menos observação. Na chance, o viés está em pontos percentuais. Um valor positivo indica superestimativa. A cobertura conta pares válidos entre oportunidades registradas. Traço indica medida indisponível ou sem denominador.
- Os testes simulam avisos. O corte de 30% usa a chance para o evento acima de 0,1 mm. Os demais cortes usam os valores de volume e rajada. Detecção mede a fração dos eventos observados com aviso. Os testes não acionam alertas no aplicativo.
- As amostras podem ser pequenas e compartilhar estações, horas e tempestades. Leia cada rede e painel separadamente. O Cemaden é provisório. A velocidade no INMET é uma média de dez minutos comparada ao vento previsto na hora cheia.

## CEMADEN · cemaden.csv · provisório

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 24 | 24 | 24/24 | 100,0% | 0,1050 | 7,33 | 17,25 |
| Centro-Oeste | 1-6h | 104 | 96 | 96/104 | 92,3% | 0,1311 | 6,06 | 10,44 |
| Centro-Oeste | 6-12h | 84 | 80 | 80/84 | 95,2% | 0,1027 | 7,76 | 9,81 |
| Centro-Oeste | 12-18h | 16 | 12 | 12/16 | 75,0% | 0,0689 | 18,08 | 18,08 |
| Centro-Oeste | 18-24h | 60 | 60 | 60/60 | 100,0% | 0,0407 | 5,93 | 8,30 |
| Nordeste | 0-1h | 74 | 74 | 74/74 | 100,0% | 0,1523 | 25,01 | 25,01 |
| Nordeste | 1-6h | 314 | 286 | 286/314 | 91,1% | 0,1782 | 29,12 | 29,12 |
| Nordeste | 6-12h | 244 | 230 | 230/244 | 94,3% | 0,1372 | 23,32 | 23,32 |
| Nordeste | 12-18h | 46 | 32 | 32/46 | 69,6% | 0,0470 | 15,06 | 15,06 |
| Nordeste | 18-24h | 160 | 160 | 160/160 | 100,0% | 0,0979 | 22,48 | 22,48 |
| Norte | 0-1h | 74 | 74 | 74/74 | 100,0% | 0,1764 | 27,93 | 27,93 |
| Norte | 1-6h | 314 | 284 | 284/314 | 90,4% | 0,2098 | 31,52 | 31,52 |
| Norte | 6-12h | 244 | 229 | 229/244 | 93,9% | 0,1837 | 28,08 | 28,08 |
| Norte | 12-18h | 46 | 32 | 32/46 | 69,6% | 0,1022 | 7,84 | 13,97 |
| Norte | 18-24h | 160 | 159 | 159/160 | 99,4% | 0,0934 | 15,75 | 15,75 |
| Sudeste | 0-1h | 24 | 24 | 24/24 | 100,0% | 0,0710 | 15,25 | 15,25 |
| Sudeste | 1-6h | 104 | 96 | 96/104 | 92,3% | 0,0973 | 11,43 | 12,24 |
| Sudeste | 6-12h | 84 | 80 | 80/84 | 95,2% | 0,1210 | 15,69 | 18,34 |
| Sudeste | 12-18h | 16 | 12 | 12/16 | 75,0% | 0,1178 | -1,75 | 18,92 |
| Sudeste | 18-24h | 60 | 60 | 60/60 | 100,0% | 0,0598 | 4,17 | 4,83 |
| Sul | 0-1h | 24 | 24 | 24/24 | 100,0% | 0,2951 | 38,75 | 38,75 |
| Sul | 1-6h | 104 | 96 | 96/104 | 92,3% | 0,3099 | 35,77 | 35,77 |
| Sul | 6-12h | 84 | 80 | 80/84 | 95,2% | 0,3520 | 38,82 | 40,58 |
| Sul | 12-18h | 16 | 12 | 12/16 | 75,0% | 0,1249 | 25,00 | 25,00 |
| Sul | 18-24h | 60 | 60 | 60/60 | 100,0% | 0,0759 | 19,63 | 19,63 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 24/24 | 100,0% | 0,66 | -0,38 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 96/104 | 92,3% | 0,86 | -0,71 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 80/84 | 95,2% | 1,41 | -0,73 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 12/16 | 75,0% | 0,03 | 0,03 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 60/60 | 100,0% | 0,37 | 0,32 |
| Nordeste | 0-1h | Precipitação (mm) | 74/74 | 100,0% | 0,09 | 0,09 |
| Nordeste | 1-6h | Precipitação (mm) | 286/314 | 91,1% | 0,10 | 0,10 |
| Nordeste | 6-12h | Precipitação (mm) | 230/244 | 94,3% | 0,06 | 0,06 |
| Nordeste | 12-18h | Precipitação (mm) | 32/46 | 69,6% | 0,12 | 0,12 |
| Nordeste | 18-24h | Precipitação (mm) | 160/160 | 100,0% | 0,09 | 0,09 |
| Norte | 0-1h | Precipitação (mm) | 74/74 | 100,0% | 0,10 | 0,10 |
| Norte | 1-6h | Precipitação (mm) | 284/314 | 90,4% | 0,22 | 0,10 |
| Norte | 6-12h | Precipitação (mm) | 229/244 | 93,9% | 0,35 | 0,07 |
| Norte | 12-18h | Precipitação (mm) | 32/46 | 69,6% | 0,29 | 0,09 |
| Norte | 18-24h | Precipitação (mm) | 159/160 | 99,4% | 0,30 | -0,02 |
| Sudeste | 0-1h | Precipitação (mm) | 24/24 | 100,0% | 0,27 | 0,27 |
| Sudeste | 1-6h | Precipitação (mm) | 96/104 | 92,3% | 0,38 | -0,20 |
| Sudeste | 6-12h | Precipitação (mm) | 80/84 | 95,2% | 0,29 | 0,06 |
| Sudeste | 12-18h | Precipitação (mm) | 12/16 | 75,0% | 0,08 | -0,05 |
| Sudeste | 18-24h | Precipitação (mm) | 60/60 | 100,0% | 0,12 | -0,10 |
| Sul | 0-1h | Precipitação (mm) | 24/24 | 100,0% | 0,22 | 0,22 |
| Sul | 1-6h | Precipitação (mm) | 96/104 | 92,3% | 0,55 | 0,40 |
| Sul | 6-12h | Precipitação (mm) | 80/84 | 95,2% | 0,66 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 12/16 | 75,0% | 0,01 | 0,01 |
| Sul | 18-24h | Precipitação (mm) | 60/60 | 100,0% | 0,05 | 0,05 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 24 | 2 | 3 | 1 | 18 | 66,7 | 60,0 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 1 | 1 | 0 | 0 | 100,0 | 50,0 |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 24 | 0 | 0 | 1 | 23 | 0,0 | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 96 | 8 | 15 | 5 | 68 | 61,5 | 65,2 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 4 | 1 | 3 | 0 | 0 | 100,0 | 75,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 96 | 0 | 0 | 4 | 92 | 0,0 | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 80 | 7 | 13 | 3 | 57 | 70,0 | 65,0 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 3 | 2 | 1 | 0 | 0 | 100,0 | 33,3 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 1 | 5 | 74 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 12 | 0 | 4 | 0 | 8 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 60 | 3 | 6 | 0 | 51 | 100,0 | 66,7 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 60 | 0 | 1 | 0 | 59 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 74 | 1 | 24 | 0 | 49 | 100,0 | 96,0 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 74 | 0 | 0 | 0 | 74 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 286 | 1 | 110 | 0 | 175 | 100,0 | 99,1 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 17 | 0 | 17 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 286 | 0 | 0 | 0 | 286 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 230 | 1 | 62 | 0 | 167 | 100,0 | 98,4 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 230 | 0 | 0 | 0 | 230 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 32 | 0 | 4 | 0 | 28 | — | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 160 | 0 | 53 | 0 | 107 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 8 | 0 | 8 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 160 | 0 | 0 | 0 | 160 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 74 | 0 | 30 | 1 | 43 | 0,0 | 100,0 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 74 | 0 | 0 | 0 | 74 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 284 | 7 | 122 | 2 | 153 | 77,8 | 94,6 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 33 | 1 | 32 | 0 | 0 | 100,0 | 97,0 |
| Norte | 1-6h | Volume ≥ 6 mm | 284 | 0 | 1 | 1 | 282 | 0,0 | 100,0 |
| Norte | 6-12h | Chance ≥ 30% | 229 | 8 | 89 | 1 | 131 | 88,9 | 91,8 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 19 | 1 | 18 | 0 | 0 | 100,0 | 94,7 |
| Norte | 6-12h | Volume ≥ 6 mm | 229 | 0 | 2 | 4 | 223 | 0,0 | 100,0 |
| Norte | 12-18h | Chance ≥ 30% | 32 | 2 | 6 | 1 | 23 | 66,7 | 75,0 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 159 | 5 | 48 | 2 | 104 | 71,4 | 90,6 |
| Norte | 18-24h | Volume ≥ 6 mm | 159 | 0 | 0 | 3 | 156 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 24 | 0 | 5 | 0 | 19 | — | 100,0 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 96 | 5 | 19 | 2 | 70 | 71,4 | 79,2 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 8 | 2 | 6 | 0 | 0 | 100,0 | 75,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 96 | 1 | 0 | 0 | 95 | 100,0 | 0,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 80 | 3 | 20 | 2 | 55 | 60,0 | 87,0 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 1 | 4 | 0 | 0 | 100,0 | 80,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 12 | 1 | 2 | 1 | 8 | 50,0 | 66,7 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 60 | 0 | 5 | 3 | 52 | 0,0 | 100,0 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 60 | 0 | 0 | 0 | 60 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 24 | 0 | 12 | 0 | 12 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 96 | 6 | 45 | 3 | 42 | 66,7 | 88,2 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Sul | 1-6h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Sul | 6-12h | Chance ≥ 30% | 80 | 5 | 43 | 3 | 29 | 62,5 | 89,6 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 7 | 2 | 5 | 0 | 0 | 100,0 | 71,4 |
| Sul | 6-12h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 12 | 0 | 4 | 0 | 8 | — | 100,0 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 60 | 0 | 17 | 0 | 43 | — | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 60 | 0 | 0 | 0 | 60 | — | — |

</details>

## CEMADEN · extra.csv · provisório

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,0579 | 2,63 | 5,12 |
| Centro-Oeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,0559 | 0,69 | 4,64 |
| Centro-Oeste | 6-12h | 96 | 94 | 94/96 | 97,9% | 0,0916 | -4,31 | 10,03 |
| Centro-Oeste | 12-18h | 96 | 62 | 62/96 | 64,6% | 0,0712 | 3,13 | 7,94 |
| Nordeste | 0-1h | 6 | 6 | 6/6 | 100,0% | 0,0286 | 9,67 | 9,67 |
| Nordeste | 1-6h | 30 | 30 | 30/30 | 100,0% | 0,0470 | 11,67 | 11,67 |
| Nordeste | 6-12h | 36 | 36 | 36/36 | 100,0% | 0,0790 | 11,75 | 11,75 |
| Nordeste | 12-18h | 36 | 24 | 24/36 | 66,7% | 0,1342 | 8,58 | 21,58 |
| Norte | 0-1h | 6 | 5 | 5/6 | 83,3% | 0,0288 | 9,80 | 9,80 |
| Norte | 1-6h | 30 | 27 | 27/30 | 90,0% | 0,0403 | 13,81 | 13,81 |
| Norte | 6-12h | 36 | 35 | 35/36 | 97,2% | 0,0569 | 11,20 | 14,23 |
| Norte | 12-18h | 36 | 24 | 24/36 | 66,7% | 0,1137 | 24,71 | 24,71 |
| Sudeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1067 | 3,94 | 20,94 |
| Sudeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,0854 | 1,08 | 5,72 |
| Sudeste | 6-12h | 96 | 96 | 96/96 | 100,0% | 0,0315 | -1,19 | 2,79 |
| Sudeste | 12-18h | 96 | 64 | 64/96 | 66,7% | 0,0539 | -0,17 | 7,42 |
| Sul | 0-1h | 16 | 14 | 14/16 | 87,5% | 0,1301 | 23,07 | 23,07 |
| Sul | 1-6h | 80 | 73 | 73/80 | 91,2% | 0,0575 | 14,30 | 15,62 |
| Sul | 6-12h | 96 | 90 | 90/96 | 93,8% | 0,1541 | 22,76 | 22,91 |
| Sul | 12-18h | 96 | 60 | 60/96 | 62,5% | 0,3025 | 45,28 | 45,28 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | -0,04 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,06 | -0,03 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 94/96 | 97,9% | 0,10 | 0,02 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 62/96 | 64,6% | 0,10 | 0,08 |
| Nordeste | 0-1h | Precipitação (mm) | 6/6 | 100,0% | 0,02 | 0,02 |
| Nordeste | 1-6h | Precipitação (mm) | 30/30 | 100,0% | 0,00 | 0,00 |
| Nordeste | 6-12h | Precipitação (mm) | 36/36 | 100,0% | 0,01 | 0,01 |
| Nordeste | 12-18h | Precipitação (mm) | 24/36 | 66,7% | 0,02 | -0,01 |
| Norte | 0-1h | Precipitação (mm) | 5/6 | 83,3% | 0,00 | 0,00 |
| Norte | 1-6h | Precipitação (mm) | 27/30 | 90,0% | 0,02 | 0,02 |
| Norte | 6-12h | Precipitação (mm) | 35/36 | 97,2% | 0,45 | 0,23 |
| Norte | 12-18h | Precipitação (mm) | 24/36 | 66,7% | 0,15 | 0,15 |
| Sudeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,37 | -0,36 |
| Sudeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,30 | 0,08 |
| Sudeste | 6-12h | Precipitação (mm) | 96/96 | 100,0% | 0,01 | 0,00 |
| Sudeste | 12-18h | Precipitação (mm) | 64/96 | 66,7% | 0,04 | 0,02 |
| Sul | 0-1h | Precipitação (mm) | 14/16 | 87,5% | 0,11 | 0,02 |
| Sul | 1-6h | Precipitação (mm) | 73/80 | 91,2% | 0,19 | 0,18 |
| Sul | 6-12h | Precipitação (mm) | 90/96 | 93,8% | 0,46 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 60/96 | 62,5% | 0,64 | 0,64 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 16 | 0 | 0 | 1 | 15 | 0,0 | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 80 | 0 | 3 | 4 | 73 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 94 | 2 | 4 | 7 | 81 | 22,2 | 66,7 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 94 | 0 | 0 | 0 | 94 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 62 | 0 | 7 | 3 | 52 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 62 | 0 | 0 | 0 | 62 | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 6 | 0 | 1 | 0 | 5 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 30 | 0 | 6 | 0 | 24 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 36 | 0 | 6 | 0 | 30 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 36 | 0 | 0 | 0 | 36 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 24 | 0 | 4 | 2 | 18 | 0,0 | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 5 | 0 | 1 | 0 | 4 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 5 | 0 | 0 | 0 | 5 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 27 | 0 | 8 | 0 | 19 | — | 100,0 |
| Norte | 1-6h | Volume ≥ 6 mm | 27 | 0 | 0 | 0 | 27 | — | — |
| Norte | 6-12h | Chance ≥ 30% | 35 | 2 | 3 | 0 | 30 | 100,0 | 60,0 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 35 | 0 | 0 | 0 | 35 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 24 | 0 | 10 | 0 | 14 | — | 100,0 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 2 | 4 | 1 | 9 | 66,7 | 66,7 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 1 | 0 | 0 | 0 | 100,0 | 0,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 80 | 2 | 4 | 6 | 68 | 25,0 | 66,7 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 96 | 0 | 0 | 3 | 93 | 0,0 | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 64 | 0 | 2 | 3 | 59 | 0,0 | 100,0 |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Volume ≥ 6 mm | 64 | 0 | 0 | 0 | 64 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 14 | 1 | 7 | 0 | 6 | 100,0 | 87,5 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 14 | 0 | 0 | 0 | 14 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 73 | 2 | 17 | 0 | 54 | 100,0 | 89,5 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 73 | 0 | 1 | 0 | 72 | — | 100,0 |
| Sul | 6-12h | Chance ≥ 30% | 90 | 0 | 30 | 2 | 58 | 0,0 | 100,0 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 6-12h | Volume ≥ 6 mm | 90 | 0 | 1 | 0 | 89 | — | 100,0 |
| Sul | 12-18h | Chance ≥ 30% | 60 | 3 | 36 | 0 | 21 | 100,0 | 92,3 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 5 | 0 | 5 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 60 | 0 | 1 | 0 | 59 | — | 100,0 |

</details>

## INMET · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 78 | 0 | 0/78 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 72 | 0 | 0/72 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 54 | 0 | 0/54 | 0,0% | — | — | — |
| Centro-Oeste | 24-42h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Nordeste | 0-1h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Nordeste | 1-6h | 52 | 0 | 0/52 | 0,0% | — | — | — |
| Nordeste | 6-12h | 48 | 0 | 0/48 | 0,0% | — | — | — |
| Nordeste | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 18-24h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Nordeste | 24-42h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Norte | 0-1h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Norte | 1-6h | 52 | 0 | 0/52 | 0,0% | — | — | — |
| Norte | 6-12h | 48 | 0 | 0/48 | 0,0% | — | — | — |
| Norte | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 18-24h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Norte | 24-42h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Sudeste | 0-1h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Sudeste | 1-6h | 26 | 0 | 0/26 | 0,0% | — | — | — |
| Sudeste | 6-12h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Sudeste | 12-18h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 18-24h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Sudeste | 24-42h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Sul | 0-1h | 10 | 0 | 0/12 | 0,0% | — | — | — |
| Sul | 1-6h | 42 | 0 | 0/52 | 0,0% | — | — | — |
| Sul | 6-12h | 46 | 0 | 0/48 | 0,0% | — | — | — |
| Sul | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 18-24h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Sul | 24-42h | 24 | 0 | 0/24 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Rajada (km/h) | 0/78 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/78 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Rajada (km/h) | 0/72 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/72 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 0/54 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Nordeste | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Nordeste | 1-6h | Rajada (km/h) | 0/52 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/52 | 0,0% | — | — |
| Nordeste | 6-12h | Rajada (km/h) | 0/48 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/48 | 0,0% | — | — |
| Nordeste | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Nordeste | 24-42h | Rajada (km/h) | 0/24 | 0,0% | — | — |
| Nordeste | 24-42h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Norte | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Norte | 1-6h | Rajada (km/h) | 0/52 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/52 | 0,0% | — | — |
| Norte | 6-12h | Rajada (km/h) | 0/48 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/48 | 0,0% | — | — |
| Norte | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Norte | 24-42h | Rajada (km/h) | 0/24 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Sudeste | 0-1h | Rajada (km/h) | 0/6 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Sudeste | 1-6h | Rajada (km/h) | 0/26 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/26 | 0,0% | — | — |
| Sudeste | 6-12h | Rajada (km/h) | 0/24 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Sudeste | 12-18h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Sudeste | 24-42h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Sudeste | 24-42h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Sul | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Sul | 1-6h | Rajada (km/h) | 0/52 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/52 | 0,0% | — | — |
| Sul | 6-12h | Rajada (km/h) | 0/48 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/48 | 0,0% | — | — |
| Sul | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Sul | 24-42h | Rajada (km/h) | 0/24 | 0,0% | — | — |
| Sul | 24-42h | Precipitação (mm) | 0/24 | 0,0% | — | — |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 24-42h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 24-42h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 24-42h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 24-42h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 24-42h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 24-42h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 24-42h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 24-42h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 24-42h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 24-42h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 24-42h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 24-42h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 24-42h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 24-42h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 6-12h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 24-42h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 24-42h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 24-42h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>

## INMET · stations.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 60 | 20 | 20/60 | 33,3% | 0,0141 | 7,15 | 7,95 |
| Centro-Oeste | 1-6h | 260 | 148 | 148/260 | 56,9% | 0,0835 | 8,14 | 8,14 |
| Centro-Oeste | 6-12h | 200 | 110 | 110/200 | 55,0% | 0,0845 | 8,75 | 8,75 |
| Centro-Oeste | 12-18h | 50 | 30 | 30/50 | 60,0% | 0,0529 | 16,03 | 18,50 |
| Centro-Oeste | 18-24h | 150 | 108 | 108/150 | 72,0% | 0,0212 | 4,29 | 6,51 |
| Nordeste | 0-1h | 60 | 18 | 18/60 | 30,0% | 0,0667 | 14,39 | 14,39 |
| Nordeste | 1-6h | 260 | 124 | 124/260 | 47,7% | 0,0859 | 18,22 | 18,22 |
| Nordeste | 6-12h | 200 | 96 | 96/200 | 48,0% | 0,0696 | 16,08 | 16,08 |
| Nordeste | 12-18h | 50 | 26 | 26/50 | 52,0% | 0,0723 | 18,81 | 18,81 |
| Nordeste | 18-24h | 150 | 91 | 91/150 | 60,7% | 0,0664 | 15,52 | 15,52 |
| Norte | 0-1h | 60 | 16 | 16/60 | 26,7% | 0,1653 | 15,62 | 17,12 |
| Norte | 1-6h | 260 | 118 | 118/260 | 45,4% | 0,2802 | 34,14 | 37,80 |
| Norte | 6-12h | 200 | 87 | 87/200 | 43,5% | 0,2398 | 28,06 | 33,51 |
| Norte | 12-18h | 50 | 24 | 24/50 | 48,0% | 0,1680 | 25,42 | 25,42 |
| Norte | 18-24h | 150 | 86 | 86/150 | 57,3% | 0,1163 | 12,28 | 16,70 |
| Sudeste | 0-1h | 60 | 20 | 20/60 | 33,3% | 0,1221 | 10,95 | 18,85 |
| Sudeste | 1-6h | 260 | 144 | 144/260 | 55,4% | 0,1068 | 13,94 | 13,94 |
| Sudeste | 6-12h | 200 | 109 | 109/200 | 54,5% | 0,1333 | 10,74 | 12,28 |
| Sudeste | 12-18h | 50 | 30 | 30/50 | 60,0% | 0,1392 | 17,87 | 17,87 |
| Sudeste | 18-24h | 150 | 102 | 102/150 | 68,0% | 0,0744 | 6,93 | 7,91 |
| Sul | 0-1h | 60 | 32 | 32/60 | 53,3% | 0,2972 | 44,41 | 44,41 |
| Sul | 1-6h | 260 | 179 | 179/260 | 68,8% | 0,3866 | 40,22 | 41,11 |
| Sul | 6-12h | 200 | 140 | 140/200 | 70,0% | 0,3782 | 39,67 | 41,13 |
| Sul | 12-18h | 50 | 30 | 30/50 | 60,0% | 0,3132 | 41,77 | 41,77 |
| Sul | 18-24h | 150 | 121 | 121/150 | 80,7% | 0,1451 | 23,93 | 23,93 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 24/60 | 40,0% | 7,16 | 2,92 |
| Centro-Oeste | 0-1h | Precipitação (mm) | 20/60 | 33,3% | 1,06 | -1,03 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 42/70 | 60,0% | 1,24 | 0,04 |
| Centro-Oeste | 0-1h | Vento · 10 min (km/h) | 42/70 | 60,0% | 4,29 | 2,35 |
| Centro-Oeste | 1-6h | Rajada (km/h) | 157/260 | 60,4% | 7,04 | 1,94 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 148/260 | 56,9% | 0,74 | -0,70 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 152/270 | 56,3% | 1,76 | 0,14 |
| Centro-Oeste | 1-6h | Vento · 10 min (km/h) | 152/270 | 56,3% | 3,75 | 1,18 |
| Centro-Oeste | 6-12h | Rajada (km/h) | 117/200 | 58,5% | 7,62 | 1,98 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 110/200 | 55,0% | 0,75 | -0,26 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 147/240 | 61,3% | 2,08 | 0,31 |
| Centro-Oeste | 6-12h | Vento · 10 min (km/h) | 147/240 | 61,3% | 3,57 | 1,47 |
| Centro-Oeste | 12-18h | Rajada (km/h) | 31/50 | 62,0% | 6,18 | 1,02 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 30/50 | 60,0% | 0,09 | -0,07 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 1,46 | 0,48 |
| Centro-Oeste | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 3,02 | -1,91 |
| Centro-Oeste | 18-24h | Rajada (km/h) | 111/150 | 74,0% | 5,91 | 2,51 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 108/150 | 72,0% | 0,92 | -0,70 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 123/180 | 68,3% | 1,72 | 0,54 |
| Centro-Oeste | 18-24h | Vento · 10 min (km/h) | 123/180 | 68,3% | 3,68 | 1,88 |
| Nordeste | 0-1h | Rajada (km/h) | 20/60 | 33,3% | 6,67 | 4,50 |
| Nordeste | 0-1h | Precipitação (mm) | 18/60 | 30,0% | 0,06 | 0,06 |
| Nordeste | 0-1h | Temperatura (°C) | 40/70 | 57,1% | 1,14 | -0,16 |
| Nordeste | 0-1h | Vento · 10 min (km/h) | 40/70 | 57,1% | 5,31 | 3,88 |
| Nordeste | 1-6h | Rajada (km/h) | 141/260 | 54,2% | 7,11 | 5,31 |
| Nordeste | 1-6h | Precipitação (mm) | 124/260 | 47,7% | 0,07 | 0,07 |
| Nordeste | 1-6h | Temperatura (°C) | 135/270 | 50,0% | 1,22 | -0,12 |
| Nordeste | 1-6h | Vento · 10 min (km/h) | 135/270 | 50,0% | 5,17 | 3,72 |
| Nordeste | 6-12h | Rajada (km/h) | 107/200 | 53,5% | 6,72 | 5,16 |
| Nordeste | 6-12h | Precipitação (mm) | 96/200 | 48,0% | 0,07 | 0,07 |
| Nordeste | 6-12h | Temperatura (°C) | 132/240 | 55,0% | 1,36 | -0,10 |
| Nordeste | 6-12h | Vento · 10 min (km/h) | 132/240 | 55,0% | 4,85 | 3,93 |
| Nordeste | 12-18h | Rajada (km/h) | 29/50 | 58,0% | 6,48 | 5,99 |
| Nordeste | 12-18h | Precipitação (mm) | 26/50 | 52,0% | 0,04 | 0,04 |
| Nordeste | 12-18h | Temperatura (°C) | 9/10 | 90,0% | 0,49 | -0,27 |
| Nordeste | 12-18h | Vento · 10 min (km/h) | 9/10 | 90,0% | 5,59 | 5,59 |
| Nordeste | 18-24h | Rajada (km/h) | 104/150 | 69,3% | 7,00 | 5,36 |
| Nordeste | 18-24h | Precipitação (mm) | 91/150 | 60,7% | 0,04 | 0,04 |
| Nordeste | 18-24h | Temperatura (°C) | 114/180 | 63,3% | 1,41 | -0,23 |
| Nordeste | 18-24h | Vento · 10 min (km/h) | 114/180 | 63,3% | 5,12 | 4,49 |
| Norte | 0-1h | Rajada (km/h) | 26/60 | 43,3% | 7,24 | 5,12 |
| Norte | 0-1h | Precipitação (mm) | 16/60 | 26,7% | 0,24 | 0,05 |
| Norte | 0-1h | Temperatura (°C) | 43/70 | 61,4% | 1,44 | -0,95 |
| Norte | 0-1h | Vento · 10 min (km/h) | 43/70 | 61,4% | 3,96 | 2,07 |
| Norte | 1-6h | Rajada (km/h) | 159/260 | 61,2% | 8,49 | 5,73 |
| Norte | 1-6h | Precipitação (mm) | 118/260 | 45,4% | 0,21 | 0,08 |
| Norte | 1-6h | Temperatura (°C) | 152/270 | 56,3% | 1,42 | -0,70 |
| Norte | 1-6h | Vento · 10 min (km/h) | 152/270 | 56,3% | 4,36 | 2,80 |
| Norte | 6-12h | Rajada (km/h) | 120/200 | 60,0% | 8,11 | 5,51 |
| Norte | 6-12h | Precipitação (mm) | 87/200 | 43,5% | 0,27 | 0,19 |
| Norte | 6-12h | Temperatura (°C) | 148/240 | 61,7% | 1,57 | -1,11 |
| Norte | 6-12h | Vento · 10 min (km/h) | 148/240 | 61,7% | 4,36 | 2,63 |
| Norte | 12-18h | Rajada (km/h) | 29/50 | 58,0% | 6,98 | 5,99 |
| Norte | 12-18h | Precipitação (mm) | 24/50 | 48,0% | 0,20 | 0,20 |
| Norte | 12-18h | Temperatura (°C) | 9/10 | 90,0% | 1,68 | -0,01 |
| Norte | 12-18h | Vento · 10 min (km/h) | 9/10 | 90,0% | 5,39 | 2,97 |
| Norte | 18-24h | Rajada (km/h) | 108/150 | 72,0% | 7,55 | 5,87 |
| Norte | 18-24h | Precipitação (mm) | 86/150 | 57,3% | 0,21 | 0,10 |
| Norte | 18-24h | Temperatura (°C) | 119/180 | 66,1% | 1,20 | -0,70 |
| Norte | 18-24h | Vento · 10 min (km/h) | 119/180 | 66,1% | 4,15 | 3,11 |
| Sudeste | 0-1h | Rajada (km/h) | 20/60 | 33,3% | 10,62 | 1,30 |
| Sudeste | 0-1h | Precipitação (mm) | 20/60 | 33,3% | 0,18 | 0,04 |
| Sudeste | 0-1h | Temperatura (°C) | 42/70 | 60,0% | 0,93 | -0,26 |
| Sudeste | 0-1h | Vento · 10 min (km/h) | 42/70 | 60,0% | 3,43 | 0,95 |
| Sudeste | 1-6h | Rajada (km/h) | 147/260 | 56,5% | 7,98 | 3,91 |
| Sudeste | 1-6h | Precipitação (mm) | 144/260 | 55,4% | 0,32 | 0,10 |
| Sudeste | 1-6h | Temperatura (°C) | 139/270 | 51,5% | 1,40 | -0,50 |
| Sudeste | 1-6h | Vento · 10 min (km/h) | 139/270 | 51,5% | 3,72 | 0,96 |
| Sudeste | 6-12h | Rajada (km/h) | 110/200 | 55,0% | 9,77 | 2,95 |
| Sudeste | 6-12h | Precipitação (mm) | 109/200 | 54,5% | 0,39 | 0,13 |
| Sudeste | 6-12h | Temperatura (°C) | 136/240 | 56,7% | 1,53 | -0,24 |
| Sudeste | 6-12h | Vento · 10 min (km/h) | 136/240 | 56,7% | 4,51 | 1,57 |
| Sudeste | 12-18h | Rajada (km/h) | 30/50 | 60,0% | 9,27 | 3,42 |
| Sudeste | 12-18h | Precipitação (mm) | 30/50 | 60,0% | 0,12 | 0,10 |
| Sudeste | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 1,92 | -1,60 |
| Sudeste | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 3,14 | 0,45 |
| Sudeste | 18-24h | Rajada (km/h) | 104/150 | 69,3% | 8,64 | 5,32 |
| Sudeste | 18-24h | Precipitação (mm) | 102/150 | 68,0% | 0,08 | 0,00 |
| Sudeste | 18-24h | Temperatura (°C) | 114/180 | 63,3% | 1,06 | 0,19 |
| Sudeste | 18-24h | Vento · 10 min (km/h) | 114/180 | 63,3% | 3,95 | 1,84 |
| Sul | 0-1h | Rajada (km/h) | 32/60 | 53,3% | 7,59 | 5,81 |
| Sul | 0-1h | Precipitação (mm) | 32/60 | 53,3% | 0,42 | 0,42 |
| Sul | 0-1h | Temperatura (°C) | 46/70 | 65,7% | 1,19 | -0,05 |
| Sul | 0-1h | Vento · 10 min (km/h) | 46/70 | 65,7% | 5,93 | 3,43 |
| Sul | 1-6h | Rajada (km/h) | 179/260 | 68,8% | 10,16 | 7,78 |
| Sul | 1-6h | Precipitação (mm) | 179/260 | 68,8% | 1,42 | 0,84 |
| Sul | 1-6h | Temperatura (°C) | 172/270 | 63,7% | 1,30 | -0,24 |
| Sul | 1-6h | Vento · 10 min (km/h) | 171/270 | 63,3% | 5,76 | 3,80 |
| Sul | 6-12h | Rajada (km/h) | 140/200 | 70,0% | 11,81 | 9,05 |
| Sul | 6-12h | Precipitação (mm) | 140/200 | 70,0% | 1,05 | 0,34 |
| Sul | 6-12h | Temperatura (°C) | 173/240 | 72,1% | 1,33 | -0,37 |
| Sul | 6-12h | Vento · 10 min (km/h) | 172/240 | 71,7% | 6,69 | 4,89 |
| Sul | 12-18h | Rajada (km/h) | 30/50 | 60,0% | 10,89 | 7,58 |
| Sul | 12-18h | Precipitação (mm) | 30/50 | 60,0% | 0,35 | -0,00 |
| Sul | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 2,28 | -1,66 |
| Sul | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 6,10 | 4,69 |
| Sul | 18-24h | Rajada (km/h) | 121/150 | 80,7% | 10,05 | 7,12 |
| Sul | 18-24h | Precipitação (mm) | 121/150 | 80,7% | 0,19 | 0,18 |
| Sul | 18-24h | Temperatura (°C) | 131/180 | 72,8% | 1,41 | 0,03 |
| Sul | 18-24h | Vento · 10 min (km/h) | 131/180 | 72,8% | 6,03 | 4,05 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 24 | 0 | 0 | 0 | 24 | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 20 | 1 | 0 | 0 | 19 | 100,0 | 0,0 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 1 | 19 | 0,0 | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 157 | 0 | 3 | 4 | 150 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 148 | 6 | 22 | 5 | 115 | 54,5 | 78,6 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 5 | 0 | 5 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 148 | 0 | 0 | 5 | 143 | 0,0 | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 117 | 0 | 2 | 4 | 111 | 0,0 | 100,0 |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 110 | 6 | 21 | 2 | 81 | 75,0 | 77,8 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 110 | 0 | 1 | 3 | 106 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 31 | 0 | 0 | 0 | 31 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 30 | 1 | 4 | 0 | 25 | 100,0 | 80,0 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 111 | 0 | 1 | 0 | 110 | — | 100,0 |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 108 | 3 | 5 | 1 | 99 | 75,0 | 62,5 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 3 | 0 | 0 | 0 | 100,0 | 0,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 108 | 0 | 1 | 4 | 103 | 0,0 | 100,0 |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 0 | 19 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 18 | 0 | 3 | 0 | 15 | — | 100,0 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 141 | 0 | 8 | 0 | 133 | — | 100,0 |
| Nordeste | 1-6h | Chance ≥ 30% | 124 | 0 | 31 | 0 | 93 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 124 | 0 | 0 | 0 | 124 | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 107 | 0 | 6 | 1 | 100 | 0,0 | 100,0 |
| Nordeste | 6-12h | Chance ≥ 30% | 96 | 0 | 18 | 0 | 78 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 29 | 0 | 2 | 1 | 26 | 0,0 | 100,0 |
| Nordeste | 12-18h | Chance ≥ 30% | 26 | 0 | 7 | 0 | 19 | — | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 26 | 0 | 0 | 0 | 26 | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 104 | 0 | 4 | 0 | 100 | — | 100,0 |
| Nordeste | 18-24h | Chance ≥ 30% | 91 | 0 | 16 | 0 | 75 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 91 | 0 | 0 | 0 | 91 | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 26 | 0 | 0 | 0 | 26 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 16 | 1 | 5 | 1 | 9 | 50,0 | 83,3 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 159 | 0 | 0 | 1 | 158 | 0,0 | — |
| Norte | 1-6h | Chance ≥ 30% | 118 | 5 | 62 | 3 | 48 | 62,5 | 92,5 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 21 | 2 | 19 | 0 | 0 | 100,0 | 90,5 |
| Norte | 1-6h | Volume ≥ 6 mm | 118 | 0 | 0 | 0 | 118 | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 120 | 0 | 0 | 1 | 119 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 87 | 2 | 43 | 4 | 38 | 33,3 | 95,6 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 10 | 0 | 10 | 0 | 0 | — | 100,0 |
| Norte | 6-12h | Volume ≥ 6 mm | 87 | 0 | 0 | 0 | 87 | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 29 | 0 | 0 | 0 | 29 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 24 | 0 | 11 | 1 | 12 | 0,0 | 100,0 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 108 | 0 | 0 | 0 | 108 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 86 | 2 | 23 | 4 | 57 | 33,3 | 92,0 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 86 | 0 | 1 | 0 | 85 | — | 100,0 |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 1 | 18 | 0,0 | 100,0 |
| Sudeste | 0-1h | Chance ≥ 30% | 20 | 1 | 5 | 1 | 13 | 50,0 | 83,3 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 147 | 0 | 6 | 4 | 137 | 0,0 | 100,0 |
| Sudeste | 1-6h | Chance ≥ 30% | 144 | 10 | 34 | 3 | 97 | 76,9 | 77,3 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 6 | 3 | 3 | 0 | 0 | 100,0 | 50,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 144 | 0 | 0 | 1 | 143 | 0,0 | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 110 | 0 | 4 | 4 | 102 | 0,0 | 100,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 109 | 9 | 25 | 5 | 70 | 64,3 | 73,5 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 2 | 3 | 0 | 0 | 100,0 | 60,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 109 | 0 | 2 | 1 | 106 | 0,0 | 100,0 |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 30 | 0 | 0 | 0 | 30 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 30 | 2 | 9 | 1 | 18 | 66,7 | 81,8 |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 104 | 0 | 1 | 1 | 102 | 0,0 | 100,0 |
| Sudeste | 18-24h | Chance ≥ 30% | 102 | 3 | 16 | 4 | 79 | 42,9 | 84,2 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 1 | 2 | 0 | 0 | 100,0 | 66,7 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 102 | 0 | 0 | 0 | 102 | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 32 | 0 | 0 | 0 | 32 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 32 | 0 | 21 | 0 | 11 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 179 | 1 | 5 | 2 | 171 | 33,3 | 83,3 |
| Sul | 1-6h | Chance ≥ 30% | 179 | 22 | 99 | 4 | 54 | 84,6 | 81,8 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 12 | 2 | 10 | 0 | 0 | 100,0 | 83,3 |
| Sul | 1-6h | Volume ≥ 6 mm | 179 | 1 | 9 | 2 | 167 | 33,3 | 90,0 |
| Sul | 6-12h | Rajada ≥ 45 km/h | 140 | 1 | 8 | 2 | 129 | 33,3 | 88,9 |
| Sul | 6-12h | Chance ≥ 30% | 140 | 13 | 76 | 3 | 48 | 81,2 | 85,4 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 12 | 2 | 10 | 0 | 0 | 100,0 | 83,3 |
| Sul | 6-12h | Volume ≥ 6 mm | 140 | 0 | 2 | 2 | 136 | 0,0 | 100,0 |
| Sul | 12-18h | Rajada ≥ 45 km/h | 30 | 0 | 1 | 0 | 29 | — | 100,0 |
| Sul | 12-18h | Chance ≥ 30% | 30 | 2 | 16 | 0 | 12 | 100,0 | 88,9 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 5 | 0 | 5 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Sul | 18-24h | Rajada ≥ 45 km/h | 121 | 0 | 4 | 0 | 117 | — | 100,0 |
| Sul | 18-24h | Chance ≥ 30% | 121 | 0 | 46 | 4 | 71 | 0,0 | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 121 | 0 | 0 | 0 | 121 | — | — |

</details>

## NOAA-AWC · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Temperatura (°C) | 21/21 | 100,0% | 1,58 | 0,53 |
| Centro-Oeste | 0-1h | Vento (km/h) | 21/21 | 100,0% | 6,24 | -4,40 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 80/81 | 98,8% | 1,59 | -0,13 |
| Centro-Oeste | 1-6h | Vento (km/h) | 80/81 | 98,8% | 4,81 | -3,72 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 74/75 | 98,7% | 1,46 | -0,40 |
| Centro-Oeste | 6-12h | Vento (km/h) | 74/75 | 98,7% | 4,04 | -1,78 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 68/69 | 98,6% | 1,55 | -0,45 |
| Centro-Oeste | 12-18h | Vento (km/h) | 68/69 | 98,6% | 3,63 | -1,44 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 57/57 | 100,0% | 1,23 | -0,10 |
| Centro-Oeste | 18-24h | Vento (km/h) | 57/57 | 100,0% | 4,12 | -2,26 |
| Centro-Oeste | 24-42h | Temperatura (°C) | 39/39 | 100,0% | 1,15 | -0,05 |
| Centro-Oeste | 24-42h | Vento (km/h) | 39/39 | 100,0% | 5,10 | -2,92 |
| Nordeste | 0-1h | Temperatura (°C) | 14/28 | 50,0% | 1,55 | -1,55 |
| Nordeste | 0-1h | Vento (km/h) | 14/28 | 50,0% | 5,12 | -5,10 |
| Nordeste | 1-6h | Temperatura (°C) | 54/108 | 50,0% | 1,35 | -1,30 |
| Nordeste | 1-6h | Vento (km/h) | 54/108 | 50,0% | 4,72 | -3,78 |
| Nordeste | 6-12h | Temperatura (°C) | 50/100 | 50,0% | 1,06 | -0,97 |
| Nordeste | 6-12h | Vento (km/h) | 50/100 | 50,0% | 3,54 | -2,45 |
| Nordeste | 12-18h | Temperatura (°C) | 46/92 | 50,0% | 1,12 | -1,08 |
| Nordeste | 12-18h | Vento (km/h) | 46/92 | 50,0% | 2,99 | -1,87 |
| Nordeste | 18-24h | Temperatura (°C) | 38/76 | 50,0% | 1,18 | -1,16 |
| Nordeste | 18-24h | Vento (km/h) | 38/76 | 50,0% | 3,08 | -1,72 |
| Nordeste | 24-42h | Temperatura (°C) | 26/52 | 50,0% | 1,24 | -1,22 |
| Nordeste | 24-42h | Vento (km/h) | 26/52 | 50,0% | 3,86 | -3,05 |
| Norte | 0-1h | Temperatura (°C) | 14/14 | 100,0% | 1,29 | -0,48 |
| Norte | 0-1h | Vento (km/h) | 14/14 | 100,0% | 5,46 | -0,69 |
| Norte | 1-6h | Temperatura (°C) | 54/54 | 100,0% | 1,10 | -0,16 |
| Norte | 1-6h | Vento (km/h) | 54/54 | 100,0% | 4,22 | -3,00 |
| Norte | 6-12h | Temperatura (°C) | 50/50 | 100,0% | 1,28 | -0,72 |
| Norte | 6-12h | Vento (km/h) | 50/50 | 100,0% | 4,22 | -2,56 |
| Norte | 12-18h | Temperatura (°C) | 46/46 | 100,0% | 0,94 | -0,68 |
| Norte | 12-18h | Vento (km/h) | 46/46 | 100,0% | 3,99 | -2,58 |
| Norte | 18-24h | Temperatura (°C) | 38/38 | 100,0% | 1,02 | -0,67 |
| Norte | 18-24h | Vento (km/h) | 38/38 | 100,0% | 4,31 | -2,63 |
| Norte | 24-42h | Temperatura (°C) | 26/26 | 100,0% | 0,98 | -0,81 |
| Norte | 24-42h | Vento (km/h) | 26/26 | 100,0% | 4,10 | -2,86 |
| Sudeste | 0-1h | Temperatura (°C) | 15/21 | 71,4% | 2,26 | -1,53 |
| Sudeste | 0-1h | Vento (km/h) | 15/21 | 71,4% | 5,68 | -4,71 |
| Sudeste | 1-6h | Temperatura (°C) | 56/81 | 69,1% | 2,27 | -1,51 |
| Sudeste | 1-6h | Vento (km/h) | 56/81 | 69,1% | 7,82 | -7,47 |
| Sudeste | 6-12h | Temperatura (°C) | 52/75 | 69,3% | 1,92 | -0,78 |
| Sudeste | 6-12h | Vento (km/h) | 52/75 | 69,3% | 7,52 | -7,25 |
| Sudeste | 12-18h | Temperatura (°C) | 49/69 | 71,0% | 1,70 | 0,53 |
| Sudeste | 12-18h | Vento (km/h) | 49/69 | 71,0% | 7,68 | -7,22 |
| Sudeste | 18-24h | Temperatura (°C) | 39/57 | 68,4% | 1,49 | 0,23 |
| Sudeste | 18-24h | Vento (km/h) | 39/57 | 68,4% | 6,57 | -5,95 |
| Sudeste | 24-42h | Temperatura (°C) | 29/39 | 74,4% | 1,40 | 0,49 |
| Sudeste | 24-42h | Vento (km/h) | 29/39 | 74,4% | 6,22 | -5,12 |
| Sul | 0-1h | Temperatura (°C) | 17/28 | 60,7% | 0,82 | -0,11 |
| Sul | 0-1h | Vento (km/h) | 17/28 | 60,7% | 6,03 | -1,70 |
| Sul | 1-6h | Temperatura (°C) | 59/108 | 54,6% | 1,11 | -0,12 |
| Sul | 1-6h | Vento (km/h) | 59/108 | 54,6% | 5,32 | -1,07 |
| Sul | 6-12h | Temperatura (°C) | 60/100 | 60,0% | 1,48 | -0,61 |
| Sul | 6-12h | Vento (km/h) | 60/100 | 60,0% | 6,45 | -0,54 |
| Sul | 12-18h | Temperatura (°C) | 60/92 | 65,2% | 1,55 | -0,47 |
| Sul | 12-18h | Vento (km/h) | 60/92 | 65,2% | 6,11 | -0,01 |
| Sul | 18-24h | Temperatura (°C) | 48/76 | 63,2% | 1,51 | -0,42 |
| Sul | 18-24h | Vento (km/h) | 48/76 | 63,2% | 5,75 | 0,21 |
| Sul | 24-42h | Temperatura (°C) | 34/52 | 65,4% | 1,61 | -0,46 |
| Sul | 24-42h | Vento (km/h) | 34/52 | 65,4% | 6,12 | -0,28 |

</details>

## NOAA-GHCNh · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Norte | 1-6h | 26 | 0 | 0/26 | 0,0% | — | — | — |
| Norte | 6-12h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Norte | 12-18h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 18-24h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Norte | 24-42h | 12 | 0 | 0/12 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Norte | 0-1h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/26 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/12 | 0,0% | — | — |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 24-42h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 24-42h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 24-42h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>

## NOAA-GHCNh · stations.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 130 | 0 | 0/130 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 100 | 0 | 0/100 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 25 | 0 | 0/25 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 75 | 0 | 0/75 | 0,0% | — | — | — |
| Nordeste | 0-1h | 54 | 0 | 0/54 | 0,0% | — | — | — |
| Nordeste | 1-6h | 234 | 0 | 0/234 | 0,0% | — | — | — |
| Nordeste | 6-12h | 180 | 0 | 0/180 | 0,0% | — | — | — |
| Nordeste | 12-18h | 45 | 0 | 0/45 | 0,0% | — | — | — |
| Nordeste | 18-24h | 135 | 0 | 0/135 | 0,0% | — | — | — |
| Norte | 0-1h | 48 | 0 | 0/48 | 0,0% | — | — | — |
| Norte | 1-6h | 208 | 0 | 0/208 | 0,0% | — | — | — |
| Norte | 6-12h | 160 | 0 | 0/160 | 0,0% | — | — | — |
| Norte | 12-18h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Norte | 18-24h | 120 | 0 | 0/120 | 0,0% | — | — | — |
| Sudeste | 0-1h | 60 | 0 | 0/60 | 0,0% | — | — | — |
| Sudeste | 1-6h | 260 | 0 | 0/260 | 0,0% | — | — | — |
| Sudeste | 6-12h | 200 | 0 | 0/200 | 0,0% | — | — | — |
| Sudeste | 12-18h | 50 | 0 | 0/50 | 0,0% | — | — | — |
| Sudeste | 18-24h | 150 | 0 | 0/150 | 0,0% | — | — | — |
| Sul | 0-1h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Sul | 1-6h | 156 | 0 | 0/156 | 0,0% | — | — | — |
| Sul | 6-12h | 120 | 0 | 0/120 | 0,0% | — | — | — |
| Sul | 12-18h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sul | 18-24h | 90 | 0 | 0/90 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/130 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/100 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/25 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/75 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/234 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/180 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/45 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/135 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/48 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/208 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/160 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/120 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/60 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/260 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/200 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/150 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/156 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/120 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/90 | 0,0% | — | — |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>
