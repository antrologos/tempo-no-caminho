# Tempo no Ponto · avaliação da previsão principal

Decisões desde 2026-11-20T20:44:28.879701+00:00 até 2026-12-20T20:44:28.879701+00:00 (corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos em locais públicos fixos.

[Métricas completas](latest.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PONTO.md)

## Cobertura por rede e painel

Cada grupo corresponde a uma região e uma faixa de antecedência nessa rede e painel. A tabela conta grupos com ao menos um par válido entre os grupos com oportunidades.

| Rede | Painel | Chance | Volume | Temperatura | Vento | Rajada |
|---|---|---:|---:|---:|---:|---:|
| CEMADEN | cemaden.csv | 25/25 | 25/25 | — | — | — |
| CEMADEN | extra.csv | 25/25 | 25/25 | — | — | — |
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
| Centro-Oeste | 0-1h | 28 | 28 | 28/28 | 100,0% | 0,1218 | 9,79 | 21,21 |
| Centro-Oeste | 1-6h | 116 | 108 | 108/116 | 93,1% | 0,1257 | 6,68 | 9,86 |
| Centro-Oeste | 6-12h | 96 | 88 | 88/96 | 91,7% | 0,1160 | 9,74 | 10,26 |
| Centro-Oeste | 12-18h | 16 | 16 | 16/16 | 100,0% | 0,0931 | 18,19 | 18,19 |
| Centro-Oeste | 18-24h | 72 | 64 | 64/72 | 88,9% | 0,0545 | 7,34 | 8,09 |
| Nordeste | 0-1h | 88 | 88 | 88/88 | 100,0% | 0,1400 | 24,16 | 24,16 |
| Nordeste | 1-6h | 356 | 328 | 328/356 | 92,1% | 0,1667 | 27,95 | 27,95 |
| Nordeste | 6-12h | 286 | 258 | 258/286 | 90,2% | 0,1331 | 23,08 | 23,08 |
| Nordeste | 12-18h | 46 | 46 | 46/46 | 100,0% | 0,0822 | 19,78 | 19,78 |
| Nordeste | 18-24h | 202 | 174 | 174/202 | 86,1% | 0,1015 | 22,79 | 22,79 |
| Norte | 0-1h | 88 | 88 | 88/88 | 100,0% | 0,2365 | 34,43 | 34,43 |
| Norte | 1-6h | 356 | 326 | 326/356 | 91,6% | 0,2383 | 34,99 | 34,99 |
| Norte | 6-12h | 286 | 257 | 257/286 | 89,9% | 0,2141 | 32,02 | 32,02 |
| Norte | 12-18h | 46 | 46 | 46/46 | 100,0% | 0,1851 | 22,93 | 27,20 |
| Norte | 18-24h | 202 | 173 | 173/202 | 85,6% | 0,1222 | 19,57 | 19,57 |
| Sudeste | 0-1h | 28 | 28 | 28/28 | 100,0% | 0,1146 | 20,00 | 20,00 |
| Sudeste | 1-6h | 116 | 108 | 108/116 | 93,1% | 0,1233 | 15,39 | 16,11 |
| Sudeste | 6-12h | 96 | 88 | 88/96 | 91,7% | 0,1561 | 19,77 | 22,18 |
| Sudeste | 12-18h | 16 | 16 | 16/16 | 100,0% | 0,1627 | 10,00 | 25,50 |
| Sudeste | 18-24h | 72 | 64 | 64/72 | 88,9% | 0,0828 | 7,36 | 7,98 |
| Sul | 0-1h | 28 | 28 | 28/28 | 100,0% | 0,3278 | 42,18 | 42,18 |
| Sul | 1-6h | 116 | 108 | 108/116 | 93,1% | 0,3182 | 37,56 | 37,56 |
| Sul | 6-12h | 96 | 88 | 88/96 | 91,7% | 0,3619 | 40,73 | 42,32 |
| Sul | 12-18h | 16 | 16 | 16/16 | 100,0% | 0,2288 | 36,19 | 36,19 |
| Sul | 18-24h | 72 | 64 | 64/72 | 88,9% | 0,1097 | 23,11 | 23,11 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 28/28 | 100,0% | 0,74 | -0,29 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 108/116 | 93,1% | 0,80 | -0,66 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 88/96 | 91,7% | 1,32 | -0,70 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 16/16 | 100,0% | 0,40 | 0,29 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 64/72 | 88,9% | 0,40 | 0,30 |
| Nordeste | 0-1h | Precipitação (mm) | 88/88 | 100,0% | 0,08 | 0,08 |
| Nordeste | 1-6h | Precipitação (mm) | 328/356 | 92,1% | 0,09 | 0,09 |
| Nordeste | 6-12h | Precipitação (mm) | 258/286 | 90,2% | 0,06 | 0,06 |
| Nordeste | 12-18h | Precipitação (mm) | 46/46 | 100,0% | 0,11 | 0,11 |
| Nordeste | 18-24h | Precipitação (mm) | 174/202 | 86,1% | 0,09 | 0,09 |
| Norte | 0-1h | Precipitação (mm) | 88/88 | 100,0% | 0,17 | 0,17 |
| Norte | 1-6h | Precipitação (mm) | 326/356 | 91,6% | 0,23 | 0,13 |
| Norte | 6-12h | Precipitação (mm) | 257/286 | 89,9% | 0,35 | 0,10 |
| Norte | 12-18h | Precipitação (mm) | 46/46 | 100,0% | 0,25 | 0,11 |
| Norte | 18-24h | Precipitação (mm) | 173/202 | 85,6% | 0,30 | -0,00 |
| Sudeste | 0-1h | Precipitação (mm) | 28/28 | 100,0% | 0,26 | 0,26 |
| Sudeste | 1-6h | Precipitação (mm) | 108/116 | 93,1% | 0,36 | -0,16 |
| Sudeste | 6-12h | Precipitação (mm) | 88/96 | 91,7% | 0,29 | 0,08 |
| Sudeste | 12-18h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | 0,01 |
| Sudeste | 18-24h | Precipitação (mm) | 64/72 | 88,9% | 0,16 | -0,04 |
| Sul | 0-1h | Precipitação (mm) | 28/28 | 100,0% | 0,20 | 0,20 |
| Sul | 1-6h | Precipitação (mm) | 108/116 | 93,1% | 0,51 | 0,38 |
| Sul | 6-12h | Precipitação (mm) | 88/96 | 91,7% | 0,61 | 0,42 |
| Sul | 12-18h | Precipitação (mm) | 16/16 | 100,0% | 0,04 | 0,04 |
| Sul | 18-24h | Precipitação (mm) | 64/72 | 88,9% | 0,07 | 0,07 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 28 | 3 | 6 | 1 | 18 | 75,0 | 66,7 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 1 | 1 | 0 | 0 | 100,0 | 50,0 |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 28 | 0 | 0 | 1 | 27 | 0,0 | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 108 | 11 | 19 | 5 | 73 | 68,8 | 63,3 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 6 | 3 | 3 | 0 | 0 | 100,0 | 50,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 108 | 0 | 0 | 4 | 104 | 0,0 | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 88 | 9 | 19 | 3 | 57 | 75,0 | 67,9 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 9 | 4 | 5 | 0 | 0 | 100,0 | 55,6 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 88 | 0 | 1 | 5 | 82 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 16 | 1 | 6 | 0 | 9 | 100,0 | 85,7 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 64 | 4 | 9 | 0 | 51 | 100,0 | 69,2 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 1 | 1 | 0 | 0 | 0 | 100,0 | 0,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 64 | 0 | 1 | 0 | 63 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 88 | 1 | 29 | 0 | 58 | 100,0 | 96,7 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 88 | 0 | 0 | 0 | 88 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 328 | 1 | 118 | 0 | 209 | 100,0 | 99,2 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 18 | 0 | 18 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 328 | 0 | 0 | 0 | 328 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 258 | 1 | 68 | 0 | 189 | 100,0 | 98,6 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 10 | 1 | 9 | 0 | 0 | 100,0 | 90,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 258 | 0 | 0 | 0 | 258 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 46 | 0 | 11 | 0 | 35 | — | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 174 | 0 | 58 | 0 | 116 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 8 | 0 | 8 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 174 | 0 | 0 | 0 | 174 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 88 | 0 | 42 | 1 | 45 | 0,0 | 100,0 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 6 | 0 | 6 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 88 | 0 | 0 | 0 | 88 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 326 | 8 | 156 | 2 | 160 | 80,0 | 95,1 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 44 | 2 | 42 | 0 | 0 | 100,0 | 95,5 |
| Norte | 1-6h | Volume ≥ 6 mm | 326 | 0 | 1 | 1 | 324 | 0,0 | 100,0 |
| Norte | 6-12h | Chance ≥ 30% | 257 | 8 | 113 | 1 | 135 | 88,9 | 93,4 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 29 | 1 | 28 | 0 | 0 | 100,0 | 96,6 |
| Norte | 6-12h | Volume ≥ 6 mm | 257 | 0 | 2 | 4 | 251 | 0,0 | 100,0 |
| Norte | 12-18h | Chance ≥ 30% | 46 | 2 | 17 | 1 | 26 | 66,7 | 89,5 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 173 | 5 | 62 | 2 | 104 | 71,4 | 92,5 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 173 | 0 | 0 | 3 | 170 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 28 | 0 | 7 | 0 | 21 | — | 100,0 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 28 | 0 | 0 | 0 | 28 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 108 | 5 | 27 | 2 | 74 | 71,4 | 84,4 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 10 | 2 | 8 | 0 | 0 | 100,0 | 80,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 108 | 1 | 0 | 0 | 107 | 100,0 | 0,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 88 | 3 | 26 | 2 | 57 | 60,0 | 89,7 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 7 | 1 | 6 | 0 | 0 | 100,0 | 85,7 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 88 | 0 | 0 | 0 | 88 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 16 | 1 | 5 | 1 | 9 | 50,0 | 83,3 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 64 | 0 | 8 | 3 | 53 | 0,0 | 100,0 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 64 | 0 | 0 | 0 | 64 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 28 | 0 | 15 | 0 | 13 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 28 | 0 | 0 | 0 | 28 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 108 | 6 | 54 | 3 | 45 | 66,7 | 90,0 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 11 | 1 | 10 | 0 | 0 | 100,0 | 90,9 |
| Sul | 1-6h | Volume ≥ 6 mm | 108 | 0 | 0 | 0 | 108 | — | — |
| Sul | 6-12h | Chance ≥ 30% | 88 | 5 | 49 | 3 | 31 | 62,5 | 90,7 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 11 | 2 | 9 | 0 | 0 | 100,0 | 81,8 |
| Sul | 6-12h | Volume ≥ 6 mm | 88 | 0 | 0 | 0 | 88 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 16 | 0 | 8 | 0 | 8 | — | 100,0 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 64 | 0 | 21 | 0 | 43 | — | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 64 | 0 | 0 | 0 | 64 | — | — |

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
| Centro-Oeste | 12-18h | 96 | 94 | 94/96 | 97,9% | 0,0770 | 8,39 | 9,01 |
| Centro-Oeste | 18-24h | 48 | 16 | 16/48 | 33,3% | 0,1413 | 32,38 | 32,38 |
| Nordeste | 0-1h | 6 | 6 | 6/6 | 100,0% | 0,0286 | 9,67 | 9,67 |
| Nordeste | 1-6h | 30 | 30 | 30/30 | 100,0% | 0,0470 | 11,67 | 11,67 |
| Nordeste | 6-12h | 36 | 36 | 36/36 | 100,0% | 0,0790 | 11,75 | 11,75 |
| Nordeste | 12-18h | 36 | 36 | 36/36 | 100,0% | 0,1139 | 10,72 | 17,67 |
| Nordeste | 18-24h | 18 | 6 | 6/18 | 33,3% | 0,0299 | 9,50 | 9,50 |
| Norte | 0-1h | 6 | 5 | 5/6 | 83,3% | 0,0288 | 9,80 | 9,80 |
| Norte | 1-6h | 30 | 27 | 27/30 | 90,0% | 0,0403 | 13,81 | 13,81 |
| Norte | 6-12h | 36 | 35 | 35/36 | 97,2% | 0,0569 | 11,20 | 14,23 |
| Norte | 12-18h | 36 | 36 | 36/36 | 100,0% | 0,1631 | 29,72 | 29,72 |
| Norte | 18-24h | 18 | 6 | 6/18 | 33,3% | 0,3032 | 29,50 | 45,17 |
| Sudeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1067 | 3,94 | 20,94 |
| Sudeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,0854 | 1,08 | 5,72 |
| Sudeste | 6-12h | 96 | 96 | 96/96 | 100,0% | 0,0315 | -1,19 | 2,79 |
| Sudeste | 12-18h | 96 | 96 | 96/96 | 100,0% | 0,0718 | 7,45 | 12,01 |
| Sudeste | 18-24h | 48 | 16 | 16/48 | 33,3% | 0,2453 | 35,69 | 35,69 |
| Sul | 0-1h | 16 | 14 | 14/16 | 87,5% | 0,1301 | 23,07 | 23,07 |
| Sul | 1-6h | 80 | 73 | 73/80 | 91,2% | 0,0575 | 14,30 | 15,62 |
| Sul | 6-12h | 96 | 90 | 90/96 | 93,8% | 0,1541 | 22,76 | 22,91 |
| Sul | 12-18h | 96 | 90 | 90/96 | 93,8% | 0,3675 | 51,61 | 51,61 |
| Sul | 18-24h | 48 | 15 | 15/48 | 31,2% | 0,5913 | 73,93 | 73,93 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | -0,04 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,06 | -0,03 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 94/96 | 97,9% | 0,10 | 0,02 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 94/96 | 97,9% | 0,10 | 0,09 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 16/48 | 33,3% | 0,30 | 0,30 |
| Nordeste | 0-1h | Precipitação (mm) | 6/6 | 100,0% | 0,02 | 0,02 |
| Nordeste | 1-6h | Precipitação (mm) | 30/30 | 100,0% | 0,00 | 0,00 |
| Nordeste | 6-12h | Precipitação (mm) | 36/36 | 100,0% | 0,01 | 0,01 |
| Nordeste | 12-18h | Precipitação (mm) | 36/36 | 100,0% | 0,02 | -0,00 |
| Nordeste | 18-24h | Precipitação (mm) | 6/18 | 33,3% | 0,00 | 0,00 |
| Norte | 0-1h | Precipitação (mm) | 5/6 | 83,3% | 0,00 | 0,00 |
| Norte | 1-6h | Precipitação (mm) | 27/30 | 90,0% | 0,02 | 0,02 |
| Norte | 6-12h | Precipitação (mm) | 35/36 | 97,2% | 0,45 | 0,23 |
| Norte | 12-18h | Precipitação (mm) | 36/36 | 100,0% | 0,19 | 0,19 |
| Norte | 18-24h | Precipitação (mm) | 6/18 | 33,3% | 0,40 | -0,13 |
| Sudeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,37 | -0,36 |
| Sudeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,30 | 0,08 |
| Sudeste | 6-12h | Precipitação (mm) | 96/96 | 100,0% | 0,01 | 0,00 |
| Sudeste | 12-18h | Precipitação (mm) | 96/96 | 100,0% | 0,09 | 0,08 |
| Sudeste | 18-24h | Precipitação (mm) | 16/48 | 33,3% | 0,29 | 0,29 |
| Sul | 0-1h | Precipitação (mm) | 14/16 | 87,5% | 0,11 | 0,02 |
| Sul | 1-6h | Precipitação (mm) | 73/80 | 91,2% | 0,19 | 0,18 |
| Sul | 6-12h | Precipitação (mm) | 90/96 | 93,8% | 0,46 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 90/96 | 93,8% | 0,59 | 0,57 |
| Sul | 18-24h | Precipitação (mm) | 15/48 | 31,2% | 0,61 | 0,61 |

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
| Centro-Oeste | 12-18h | Chance ≥ 30% | 94 | 1 | 15 | 3 | 75 | 25,0 | 93,8 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 94 | 0 | 0 | 0 | 94 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 16 | 0 | 6 | 0 | 10 | — | 100,0 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 6 | 0 | 1 | 0 | 5 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 30 | 0 | 6 | 0 | 24 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 36 | 0 | 6 | 0 | 30 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 36 | 0 | 0 | 0 | 36 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 36 | 0 | 6 | 2 | 28 | 0,0 | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 36 | 0 | 0 | 0 | 36 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 6 | 0 | 1 | 0 | 5 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 5 | 0 | 1 | 0 | 4 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 5 | 0 | 0 | 0 | 5 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 27 | 0 | 8 | 0 | 19 | — | 100,0 |
| Norte | 1-6h | Volume ≥ 6 mm | 27 | 0 | 0 | 0 | 27 | — | — |
| Norte | 6-12h | Chance ≥ 30% | 35 | 2 | 3 | 0 | 30 | 100,0 | 60,0 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 35 | 0 | 0 | 0 | 35 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 36 | 0 | 16 | 0 | 20 | — | 100,0 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 36 | 0 | 0 | 0 | 36 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 6 | 1 | 2 | 0 | 3 | 100,0 | 66,7 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 1 | 1 | 0 | 0 | 0 | 100,0 | 0,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 2 | 4 | 1 | 9 | 66,7 | 66,7 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 1 | 0 | 0 | 0 | 100,0 | 0,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 80 | 2 | 4 | 6 | 68 | 25,0 | 66,7 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 96 | 0 | 0 | 3 | 93 | 0,0 | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 96 | 0 | 14 | 3 | 79 | 0,0 | 100,0 |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 16 | 0 | 8 | 0 | 8 | — | 100,0 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 14 | 1 | 7 | 0 | 6 | 100,0 | 87,5 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 14 | 0 | 0 | 0 | 14 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 73 | 2 | 17 | 0 | 54 | 100,0 | 89,5 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 73 | 0 | 1 | 0 | 72 | — | 100,0 |
| Sul | 6-12h | Chance ≥ 30% | 90 | 0 | 30 | 2 | 58 | 0,0 | 100,0 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 6-12h | Volume ≥ 6 mm | 90 | 0 | 1 | 0 | 89 | — | 100,0 |
| Sul | 12-18h | Chance ≥ 30% | 90 | 5 | 61 | 0 | 24 | 100,0 | 92,4 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 6 | 0 | 6 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 90 | 0 | 1 | 0 | 89 | — | 100,0 |
| Sul | 18-24h | Chance ≥ 30% | 15 | 0 | 14 | 0 | 1 | — | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 15 | 0 | 0 | 0 | 15 | — | — |

</details>

## INMET · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 21 | 0 | 0/21 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 87 | 0 | 0/87 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 81 | 0 | 0/81 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 63 | 0 | 0/63 | 0,0% | — | — | — |
| Centro-Oeste | 24-42h | 45 | 0 | 0/45 | 0,0% | — | — | — |
| Nordeste | 0-1h | 14 | 0 | 0/14 | 0,0% | — | — | — |
| Nordeste | 1-6h | 58 | 0 | 0/58 | 0,0% | — | — | — |
| Nordeste | 6-12h | 54 | 0 | 0/54 | 0,0% | — | — | — |
| Nordeste | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 18-24h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Nordeste | 24-42h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Norte | 0-1h | 14 | 0 | 0/14 | 0,0% | — | — | — |
| Norte | 1-6h | 58 | 0 | 0/58 | 0,0% | — | — | — |
| Norte | 6-12h | 54 | 0 | 0/54 | 0,0% | — | — | — |
| Norte | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 18-24h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Norte | 24-42h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sudeste | 0-1h | 7 | 0 | 0/7 | 0,0% | — | — | — |
| Sudeste | 1-6h | 29 | 0 | 0/29 | 0,0% | — | — | — |
| Sudeste | 6-12h | 27 | 0 | 0/27 | 0,0% | — | — | — |
| Sudeste | 12-18h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 18-24h | 21 | 0 | 0/21 | 0,0% | — | — | — |
| Sudeste | 24-42h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Sul | 0-1h | 12 | 0 | 0/14 | 0,0% | — | — | — |
| Sul | 1-6h | 48 | 0 | 0/58 | 0,0% | — | — | — |
| Sul | 6-12h | 46 | 0 | 0/54 | 0,0% | — | — | — |
| Sul | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 18-24h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Sul | 24-42h | 30 | 0 | 0/30 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 0/21 | 0,0% | — | — |
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/21 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Rajada (km/h) | 0/87 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/87 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Rajada (km/h) | 0/81 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/81 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 0/63 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/63 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Rajada (km/h) | 0/45 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Precipitação (mm) | 0/45 | 0,0% | — | — |
| Nordeste | 0-1h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Nordeste | 1-6h | Rajada (km/h) | 0/58 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/58 | 0,0% | — | — |
| Nordeste | 6-12h | Rajada (km/h) | 0/54 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Nordeste | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 0/42 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Nordeste | 24-42h | Rajada (km/h) | 0/30 | 0,0% | — | — |
| Nordeste | 24-42h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Norte | 0-1h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Norte | 1-6h | Rajada (km/h) | 0/58 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/58 | 0,0% | — | — |
| Norte | 6-12h | Rajada (km/h) | 0/54 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Norte | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 0/42 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Norte | 24-42h | Rajada (km/h) | 0/30 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sudeste | 0-1h | Rajada (km/h) | 0/7 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/7 | 0,0% | — | — |
| Sudeste | 1-6h | Rajada (km/h) | 0/29 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/29 | 0,0% | — | — |
| Sudeste | 6-12h | Rajada (km/h) | 0/27 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/27 | 0,0% | — | — |
| Sudeste | 12-18h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 0/21 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/21 | 0,0% | — | — |
| Sudeste | 24-42h | Rajada (km/h) | 0/15 | 0,0% | — | — |
| Sudeste | 24-42h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Sul | 0-1h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Sul | 1-6h | Rajada (km/h) | 0/58 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/58 | 0,0% | — | — |
| Sul | 6-12h | Rajada (km/h) | 0/54 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Sul | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 0/42 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Sul | 24-42h | Rajada (km/h) | 0/30 | 0,0% | — | — |
| Sul | 24-42h | Precipitação (mm) | 0/30 | 0,0% | — | — |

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
| Norte | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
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
| Sudeste | 24-42h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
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
| Sul | 24-42h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 24-42h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>

## INMET · stations.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 70 | 20 | 20/70 | 28,6% | 0,0141 | 7,15 | 7,95 |
| Centro-Oeste | 1-6h | 290 | 150 | 150/290 | 51,7% | 0,0876 | 8,75 | 8,75 |
| Centro-Oeste | 6-12h | 230 | 112 | 112/230 | 48,7% | 0,0900 | 9,68 | 9,68 |
| Centro-Oeste | 12-18h | 50 | 32 | 32/50 | 64,0% | 0,0662 | 18,09 | 18,09 |
| Centro-Oeste | 18-24h | 180 | 108 | 108/180 | 60,0% | 0,0212 | 4,29 | 6,51 |
| Nordeste | 0-1h | 70 | 18 | 18/70 | 25,7% | 0,0667 | 14,39 | 14,39 |
| Nordeste | 1-6h | 290 | 127 | 127/290 | 43,8% | 0,0844 | 18,06 | 18,06 |
| Nordeste | 6-12h | 230 | 99 | 99/230 | 43,0% | 0,0681 | 15,89 | 15,89 |
| Nordeste | 12-18h | 50 | 29 | 29/50 | 58,0% | 0,0713 | 18,76 | 18,76 |
| Nordeste | 18-24h | 180 | 91 | 91/180 | 50,6% | 0,0664 | 15,52 | 15,52 |
| Norte | 0-1h | 70 | 16 | 16/70 | 22,9% | 0,1653 | 15,62 | 17,12 |
| Norte | 1-6h | 290 | 118 | 118/290 | 40,7% | 0,2802 | 34,14 | 37,80 |
| Norte | 6-12h | 230 | 87 | 87/230 | 37,8% | 0,2398 | 28,06 | 33,51 |
| Norte | 12-18h | 50 | 24 | 24/50 | 48,0% | 0,1680 | 25,42 | 25,42 |
| Norte | 18-24h | 180 | 86 | 86/180 | 47,8% | 0,1163 | 12,28 | 16,70 |
| Sudeste | 0-1h | 70 | 20 | 20/70 | 28,6% | 0,1221 | 10,95 | 18,85 |
| Sudeste | 1-6h | 290 | 149 | 149/290 | 51,4% | 0,1121 | 14,96 | 14,96 |
| Sudeste | 6-12h | 230 | 114 | 114/230 | 49,6% | 0,1471 | 12,89 | 14,36 |
| Sudeste | 12-18h | 50 | 35 | 35/50 | 70,0% | 0,1606 | 22,14 | 22,14 |
| Sudeste | 18-24h | 180 | 102 | 102/180 | 56,7% | 0,0744 | 6,93 | 7,91 |
| Sul | 0-1h | 70 | 36 | 36/70 | 51,4% | 0,3296 | 47,75 | 47,75 |
| Sul | 1-6h | 290 | 200 | 200/290 | 69,0% | 0,4032 | 43,30 | 44,09 |
| Sul | 6-12h | 230 | 161 | 161/230 | 70,0% | 0,4067 | 43,88 | 45,15 |
| Sul | 12-18h | 50 | 39 | 39/50 | 78,0% | 0,3993 | 50,54 | 50,54 |
| Sul | 18-24h | 180 | 133 | 133/180 | 73,9% | 0,1888 | 28,46 | 28,46 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 25/70 | 35,7% | 7,00 | 2,68 |
| Centro-Oeste | 0-1h | Precipitação (mm) | 20/70 | 28,6% | 1,06 | -1,03 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 48/70 | 68,6% | 1,38 | -0,03 |
| Centro-Oeste | 0-1h | Vento · 10 min (km/h) | 48/70 | 68,6% | 4,40 | 1,57 |
| Centro-Oeste | 1-6h | Rajada (km/h) | 166/290 | 57,2% | 6,95 | 1,63 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 150/290 | 51,7% | 0,74 | -0,69 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 161/300 | 53,7% | 1,78 | 0,08 |
| Centro-Oeste | 1-6h | Vento · 10 min (km/h) | 161/300 | 53,7% | 3,84 | 0,87 |
| Centro-Oeste | 6-12h | Rajada (km/h) | 126/230 | 54,8% | 7,46 | 1,57 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 112/230 | 48,7% | 0,75 | -0,25 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 156/270 | 57,8% | 2,07 | 0,25 |
| Centro-Oeste | 6-12h | Vento · 10 min (km/h) | 156/270 | 57,8% | 3,66 | 1,16 |
| Centro-Oeste | 12-18h | Rajada (km/h) | 37/50 | 74,0% | 5,82 | 0,60 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 32/50 | 64,0% | 0,08 | -0,06 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 1,46 | 0,48 |
| Centro-Oeste | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 3,02 | -1,91 |
| Centro-Oeste | 18-24h | Rajada (km/h) | 114/180 | 63,3% | 5,98 | 2,52 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 108/180 | 60,0% | 0,92 | -0,70 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 132/210 | 62,9% | 1,88 | 0,33 |
| Centro-Oeste | 18-24h | Vento · 10 min (km/h) | 132/210 | 62,9% | 3,71 | 1,59 |
| Nordeste | 0-1h | Rajada (km/h) | 20/70 | 28,6% | 6,67 | 4,50 |
| Nordeste | 0-1h | Precipitação (mm) | 18/70 | 25,7% | 0,06 | 0,06 |
| Nordeste | 0-1h | Temperatura (°C) | 45/70 | 64,3% | 1,14 | -0,13 |
| Nordeste | 0-1h | Vento · 10 min (km/h) | 45/70 | 64,3% | 5,38 | 3,94 |
| Nordeste | 1-6h | Rajada (km/h) | 146/290 | 50,3% | 7,13 | 5,39 |
| Nordeste | 1-6h | Precipitação (mm) | 127/290 | 43,8% | 0,07 | 0,07 |
| Nordeste | 1-6h | Temperatura (°C) | 140/300 | 46,7% | 1,21 | -0,12 |
| Nordeste | 1-6h | Vento · 10 min (km/h) | 140/300 | 46,7% | 5,16 | 3,71 |
| Nordeste | 6-12h | Rajada (km/h) | 112/230 | 48,7% | 6,76 | 5,26 |
| Nordeste | 6-12h | Precipitação (mm) | 99/230 | 43,0% | 0,07 | 0,07 |
| Nordeste | 6-12h | Temperatura (°C) | 137/270 | 50,7% | 1,34 | -0,09 |
| Nordeste | 6-12h | Vento · 10 min (km/h) | 137/270 | 50,7% | 4,85 | 3,91 |
| Nordeste | 12-18h | Rajada (km/h) | 34/50 | 68,0% | 6,57 | 6,14 |
| Nordeste | 12-18h | Precipitação (mm) | 29/50 | 58,0% | 0,04 | 0,04 |
| Nordeste | 12-18h | Temperatura (°C) | 9/10 | 90,0% | 0,49 | -0,27 |
| Nordeste | 12-18h | Vento · 10 min (km/h) | 9/10 | 90,0% | 5,59 | 5,59 |
| Nordeste | 18-24h | Rajada (km/h) | 104/180 | 57,8% | 7,00 | 5,36 |
| Nordeste | 18-24h | Precipitação (mm) | 91/180 | 50,6% | 0,04 | 0,04 |
| Nordeste | 18-24h | Temperatura (°C) | 119/210 | 56,7% | 1,39 | -0,23 |
| Nordeste | 18-24h | Vento · 10 min (km/h) | 119/210 | 56,7% | 5,11 | 4,46 |
| Norte | 0-1h | Rajada (km/h) | 28/70 | 40,0% | 7,54 | 5,56 |
| Norte | 0-1h | Precipitação (mm) | 16/70 | 22,9% | 0,24 | 0,05 |
| Norte | 0-1h | Temperatura (°C) | 48/70 | 68,6% | 1,51 | -1,04 |
| Norte | 0-1h | Vento · 10 min (km/h) | 48/70 | 68,6% | 3,93 | 2,13 |
| Norte | 1-6h | Rajada (km/h) | 172/290 | 59,3% | 8,32 | 5,70 |
| Norte | 1-6h | Precipitação (mm) | 118/290 | 40,7% | 0,21 | 0,08 |
| Norte | 1-6h | Temperatura (°C) | 165/300 | 55,0% | 1,53 | -0,86 |
| Norte | 1-6h | Vento · 10 min (km/h) | 165/300 | 55,0% | 4,46 | 2,85 |
| Norte | 6-12h | Rajada (km/h) | 133/230 | 57,8% | 7,65 | 5,27 |
| Norte | 6-12h | Precipitação (mm) | 87/230 | 37,8% | 0,27 | 0,19 |
| Norte | 6-12h | Temperatura (°C) | 161/270 | 59,6% | 1,70 | -1,26 |
| Norte | 6-12h | Vento · 10 min (km/h) | 161/270 | 59,6% | 4,38 | 2,60 |
| Norte | 12-18h | Rajada (km/h) | 34/50 | 68,0% | 6,67 | 5,50 |
| Norte | 12-18h | Precipitação (mm) | 24/50 | 48,0% | 0,20 | 0,20 |
| Norte | 12-18h | Temperatura (°C) | 9/10 | 90,0% | 1,68 | -0,01 |
| Norte | 12-18h | Vento · 10 min (km/h) | 9/10 | 90,0% | 5,39 | 2,97 |
| Norte | 18-24h | Rajada (km/h) | 116/180 | 64,4% | 7,60 | 5,96 |
| Norte | 18-24h | Precipitação (mm) | 86/180 | 47,8% | 0,21 | 0,10 |
| Norte | 18-24h | Temperatura (°C) | 132/210 | 62,9% | 1,36 | -0,90 |
| Norte | 18-24h | Vento · 10 min (km/h) | 132/210 | 62,9% | 4,34 | 3,17 |
| Sudeste | 0-1h | Rajada (km/h) | 20/70 | 28,6% | 10,62 | 1,30 |
| Sudeste | 0-1h | Precipitação (mm) | 20/70 | 28,6% | 0,18 | 0,04 |
| Sudeste | 0-1h | Temperatura (°C) | 47/70 | 67,1% | 1,23 | -0,63 |
| Sudeste | 0-1h | Vento · 10 min (km/h) | 47/70 | 67,1% | 3,34 | 0,79 |
| Sudeste | 1-6h | Rajada (km/h) | 152/290 | 52,4% | 8,00 | 4,06 |
| Sudeste | 1-6h | Precipitação (mm) | 149/290 | 51,4% | 0,33 | 0,12 |
| Sudeste | 1-6h | Temperatura (°C) | 144/300 | 48,0% | 1,46 | -0,59 |
| Sudeste | 1-6h | Vento · 10 min (km/h) | 144/300 | 48,0% | 3,71 | 0,93 |
| Sudeste | 6-12h | Rajada (km/h) | 115/230 | 50,0% | 9,71 | 3,19 |
| Sudeste | 6-12h | Precipitação (mm) | 114/230 | 49,6% | 0,41 | 0,16 |
| Sudeste | 6-12h | Temperatura (°C) | 141/270 | 52,2% | 1,59 | -0,35 |
| Sudeste | 6-12h | Vento · 10 min (km/h) | 141/270 | 52,2% | 4,48 | 1,51 |
| Sudeste | 12-18h | Rajada (km/h) | 35/50 | 70,0% | 9,11 | 4,09 |
| Sudeste | 12-18h | Precipitação (mm) | 35/50 | 70,0% | 0,23 | 0,20 |
| Sudeste | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 1,92 | -1,60 |
| Sudeste | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 3,14 | 0,45 |
| Sudeste | 18-24h | Rajada (km/h) | 104/180 | 57,8% | 8,64 | 5,32 |
| Sudeste | 18-24h | Precipitação (mm) | 102/180 | 56,7% | 0,08 | 0,00 |
| Sudeste | 18-24h | Temperatura (°C) | 119/210 | 56,7% | 1,13 | 0,07 |
| Sudeste | 18-24h | Vento · 10 min (km/h) | 119/210 | 56,7% | 3,86 | 1,70 |
| Sul | 0-1h | Rajada (km/h) | 36/70 | 51,4% | 7,77 | 6,18 |
| Sul | 0-1h | Precipitação (mm) | 36/70 | 51,4% | 0,53 | 0,53 |
| Sul | 0-1h | Temperatura (°C) | 55/70 | 78,6% | 1,15 | -0,14 |
| Sul | 0-1h | Vento · 10 min (km/h) | 55/70 | 78,6% | 5,77 | 3,46 |
| Sul | 1-6h | Rajada (km/h) | 200/290 | 69,0% | 9,82 | 7,49 |
| Sul | 1-6h | Precipitação (mm) | 200/290 | 69,0% | 1,31 | 0,79 |
| Sul | 1-6h | Temperatura (°C) | 193/300 | 64,3% | 1,38 | -0,42 |
| Sul | 1-6h | Vento · 10 min (km/h) | 192/300 | 64,0% | 5,61 | 3,56 |
| Sul | 6-12h | Rajada (km/h) | 161/230 | 70,0% | 11,11 | 8,59 |
| Sul | 6-12h | Precipitação (mm) | 161/230 | 70,0% | 0,96 | 0,35 |
| Sul | 6-12h | Temperatura (°C) | 194/270 | 71,9% | 1,38 | -0,48 |
| Sul | 6-12h | Vento · 10 min (km/h) | 193/270 | 71,5% | 6,39 | 4,56 |
| Sul | 12-18h | Rajada (km/h) | 39/50 | 78,0% | 11,53 | 8,86 |
| Sul | 12-18h | Precipitação (mm) | 39/50 | 78,0% | 0,40 | 0,13 |
| Sul | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 2,28 | -1,66 |
| Sul | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 6,10 | 4,69 |
| Sul | 18-24h | Rajada (km/h) | 133/180 | 73,9% | 10,02 | 7,34 |
| Sul | 18-24h | Precipitação (mm) | 133/180 | 73,9% | 0,25 | 0,24 |
| Sul | 18-24h | Temperatura (°C) | 152/210 | 72,4% | 1,62 | -0,37 |
| Sul | 18-24h | Vento · 10 min (km/h) | 152/210 | 72,4% | 5,91 | 4,01 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 25 | 0 | 0 | 0 | 25 | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 20 | 1 | 0 | 0 | 19 | 100,0 | 0,0 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 1 | 19 | 0,0 | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 166 | 0 | 3 | 4 | 159 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 150 | 6 | 23 | 5 | 116 | 54,5 | 79,3 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 5 | 0 | 5 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 150 | 0 | 0 | 5 | 145 | 0,0 | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 126 | 0 | 2 | 4 | 120 | 0,0 | 100,0 |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 112 | 6 | 23 | 2 | 81 | 75,0 | 79,3 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 112 | 0 | 1 | 3 | 108 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 37 | 0 | 0 | 0 | 37 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 32 | 1 | 6 | 0 | 25 | 100,0 | 85,7 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 114 | 0 | 1 | 0 | 113 | — | 100,0 |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 108 | 3 | 5 | 1 | 99 | 75,0 | 62,5 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 3 | 0 | 0 | 0 | 100,0 | 0,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 108 | 0 | 1 | 4 | 103 | 0,0 | 100,0 |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 0 | 19 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 18 | 0 | 3 | 0 | 15 | — | 100,0 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 146 | 0 | 9 | 0 | 137 | — | 100,0 |
| Nordeste | 1-6h | Chance ≥ 30% | 127 | 0 | 31 | 0 | 96 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 127 | 0 | 0 | 0 | 127 | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 112 | 0 | 7 | 1 | 104 | 0,0 | 100,0 |
| Nordeste | 6-12h | Chance ≥ 30% | 99 | 0 | 18 | 0 | 81 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 99 | 0 | 0 | 0 | 99 | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 34 | 0 | 3 | 1 | 30 | 0,0 | 100,0 |
| Nordeste | 12-18h | Chance ≥ 30% | 29 | 0 | 8 | 0 | 21 | — | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 29 | 0 | 0 | 0 | 29 | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 104 | 0 | 4 | 0 | 100 | — | 100,0 |
| Nordeste | 18-24h | Chance ≥ 30% | 91 | 0 | 16 | 0 | 75 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 91 | 0 | 0 | 0 | 91 | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 28 | 0 | 0 | 0 | 28 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 16 | 1 | 5 | 1 | 9 | 50,0 | 83,3 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 172 | 0 | 0 | 1 | 171 | 0,0 | — |
| Norte | 1-6h | Chance ≥ 30% | 118 | 5 | 62 | 3 | 48 | 62,5 | 92,5 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 21 | 2 | 19 | 0 | 0 | 100,0 | 90,5 |
| Norte | 1-6h | Volume ≥ 6 mm | 118 | 0 | 0 | 0 | 118 | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 133 | 0 | 0 | 1 | 132 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 87 | 2 | 43 | 4 | 38 | 33,3 | 95,6 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 10 | 0 | 10 | 0 | 0 | — | 100,0 |
| Norte | 6-12h | Volume ≥ 6 mm | 87 | 0 | 0 | 0 | 87 | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 34 | 0 | 0 | 0 | 34 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 24 | 0 | 11 | 1 | 12 | 0,0 | 100,0 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 116 | 0 | 0 | 0 | 116 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 86 | 2 | 23 | 4 | 57 | 33,3 | 92,0 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 86 | 0 | 1 | 0 | 85 | — | 100,0 |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 1 | 18 | 0,0 | 100,0 |
| Sudeste | 0-1h | Chance ≥ 30% | 20 | 1 | 5 | 1 | 13 | 50,0 | 83,3 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 152 | 0 | 6 | 4 | 142 | 0,0 | 100,0 |
| Sudeste | 1-6h | Chance ≥ 30% | 149 | 10 | 38 | 3 | 98 | 76,9 | 79,2 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 6 | 3 | 3 | 0 | 0 | 100,0 | 50,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 149 | 0 | 0 | 1 | 148 | 0,0 | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 115 | 0 | 4 | 4 | 107 | 0,0 | 100,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 114 | 9 | 29 | 5 | 71 | 64,3 | 76,3 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 6 | 2 | 4 | 0 | 0 | 100,0 | 66,7 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 114 | 0 | 2 | 1 | 111 | 0,0 | 100,0 |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 35 | 0 | 0 | 0 | 35 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 35 | 2 | 13 | 1 | 19 | 66,7 | 86,7 |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 35 | 0 | 0 | 0 | 35 | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 104 | 0 | 1 | 1 | 102 | 0,0 | 100,0 |
| Sudeste | 18-24h | Chance ≥ 30% | 102 | 3 | 16 | 4 | 79 | 42,9 | 84,2 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 1 | 2 | 0 | 0 | 100,0 | 66,7 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 102 | 0 | 0 | 0 | 102 | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 36 | 0 | 0 | 0 | 36 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 36 | 0 | 25 | 0 | 11 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 36 | 0 | 0 | 0 | 36 | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 200 | 1 | 5 | 2 | 192 | 33,3 | 83,3 |
| Sul | 1-6h | Chance ≥ 30% | 200 | 22 | 119 | 4 | 55 | 84,6 | 84,4 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 14 | 2 | 12 | 0 | 0 | 100,0 | 85,7 |
| Sul | 1-6h | Volume ≥ 6 mm | 200 | 1 | 9 | 2 | 188 | 33,3 | 90,0 |
| Sul | 6-12h | Rajada ≥ 45 km/h | 161 | 1 | 8 | 2 | 150 | 33,3 | 88,9 |
| Sul | 6-12h | Chance ≥ 30% | 161 | 13 | 94 | 3 | 51 | 81,2 | 87,9 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 15 | 2 | 13 | 0 | 0 | 100,0 | 86,7 |
| Sul | 6-12h | Volume ≥ 6 mm | 161 | 0 | 2 | 2 | 157 | 0,0 | 100,0 |
| Sul | 12-18h | Rajada ≥ 45 km/h | 39 | 0 | 2 | 0 | 37 | — | 100,0 |
| Sul | 12-18h | Chance ≥ 30% | 39 | 2 | 24 | 0 | 13 | 100,0 | 92,3 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 6 | 0 | 6 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 39 | 0 | 0 | 0 | 39 | — | — |
| Sul | 18-24h | Rajada ≥ 45 km/h | 133 | 0 | 4 | 0 | 129 | — | 100,0 |
| Sul | 18-24h | Chance ≥ 30% | 133 | 0 | 55 | 4 | 74 | 0,0 | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 133 | 0 | 0 | 0 | 133 | — | — |

</details>

## NOAA-AWC · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Temperatura (°C) | 21/21 | 100,0% | 1,58 | 0,53 |
| Centro-Oeste | 0-1h | Vento (km/h) | 21/21 | 100,0% | 6,24 | -4,40 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 89/90 | 98,9% | 1,85 | 0,30 |
| Centro-Oeste | 1-6h | Vento (km/h) | 89/90 | 98,9% | 5,15 | -4,05 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 83/84 | 98,8% | 1,77 | 0,09 |
| Centro-Oeste | 6-12h | Vento (km/h) | 83/84 | 98,8% | 4,30 | -2,11 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 68/69 | 98,6% | 1,55 | -0,45 |
| Centro-Oeste | 12-18h | Vento (km/h) | 68/69 | 98,6% | 3,63 | -1,44 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 66/66 | 100,0% | 1,59 | 0,21 |
| Centro-Oeste | 18-24h | Vento (km/h) | 66/66 | 100,0% | 4,64 | -2,56 |
| Centro-Oeste | 24-42h | Temperatura (°C) | 48/48 | 100,0% | 1,98 | 0,44 |
| Centro-Oeste | 24-42h | Vento (km/h) | 48/48 | 100,0% | 5,60 | -3,56 |
| Nordeste | 0-1h | Temperatura (°C) | 14/28 | 50,0% | 1,55 | -1,55 |
| Nordeste | 0-1h | Vento (km/h) | 14/28 | 50,0% | 5,12 | -5,10 |
| Nordeste | 1-6h | Temperatura (°C) | 60/120 | 50,0% | 1,29 | -1,25 |
| Nordeste | 1-6h | Vento (km/h) | 60/120 | 50,0% | 4,84 | -4,00 |
| Nordeste | 6-12h | Temperatura (°C) | 56/112 | 50,0% | 1,02 | -0,94 |
| Nordeste | 6-12h | Vento (km/h) | 56/112 | 50,0% | 3,77 | -2,79 |
| Nordeste | 12-18h | Temperatura (°C) | 46/92 | 50,0% | 1,12 | -1,08 |
| Nordeste | 12-18h | Vento (km/h) | 46/92 | 50,0% | 2,99 | -1,87 |
| Nordeste | 18-24h | Temperatura (°C) | 44/88 | 50,0% | 1,12 | -1,10 |
| Nordeste | 18-24h | Vento (km/h) | 44/88 | 50,0% | 3,35 | -2,17 |
| Nordeste | 24-42h | Temperatura (°C) | 32/64 | 50,0% | 1,19 | -1,18 |
| Nordeste | 24-42h | Vento (km/h) | 32/64 | 50,0% | 4,12 | -3,46 |
| Norte | 0-1h | Temperatura (°C) | 14/14 | 100,0% | 1,29 | -0,48 |
| Norte | 0-1h | Vento (km/h) | 14/14 | 100,0% | 5,46 | -0,69 |
| Norte | 1-6h | Temperatura (°C) | 60/60 | 100,0% | 1,17 | -0,33 |
| Norte | 1-6h | Vento (km/h) | 60/60 | 100,0% | 4,29 | -3,19 |
| Norte | 6-12h | Temperatura (°C) | 56/56 | 100,0% | 1,29 | -0,79 |
| Norte | 6-12h | Vento (km/h) | 56/56 | 100,0% | 4,54 | -3,06 |
| Norte | 12-18h | Temperatura (°C) | 46/46 | 100,0% | 0,94 | -0,68 |
| Norte | 12-18h | Vento (km/h) | 46/46 | 100,0% | 3,99 | -2,58 |
| Norte | 18-24h | Temperatura (°C) | 44/44 | 100,0% | 1,14 | -0,84 |
| Norte | 18-24h | Vento (km/h) | 44/44 | 100,0% | 4,45 | -2,98 |
| Norte | 24-42h | Temperatura (°C) | 32/32 | 100,0% | 1,07 | -0,93 |
| Norte | 24-42h | Vento (km/h) | 32/32 | 100,0% | 4,50 | -3,24 |
| Sudeste | 0-1h | Temperatura (°C) | 15/21 | 71,4% | 2,26 | -1,53 |
| Sudeste | 0-1h | Vento (km/h) | 15/21 | 71,4% | 5,68 | -4,71 |
| Sudeste | 1-6h | Temperatura (°C) | 65/90 | 72,2% | 2,37 | -1,58 |
| Sudeste | 1-6h | Vento (km/h) | 65/90 | 72,2% | 7,91 | -7,46 |
| Sudeste | 6-12h | Temperatura (°C) | 55/84 | 65,5% | 2,10 | -1,03 |
| Sudeste | 6-12h | Vento (km/h) | 55/84 | 65,5% | 7,61 | -7,35 |
| Sudeste | 12-18h | Temperatura (°C) | 49/69 | 71,0% | 1,70 | 0,53 |
| Sudeste | 12-18h | Vento (km/h) | 49/69 | 71,0% | 7,68 | -7,22 |
| Sudeste | 18-24h | Temperatura (°C) | 48/66 | 72,7% | 1,85 | -0,43 |
| Sudeste | 18-24h | Vento (km/h) | 48/66 | 72,7% | 7,05 | -6,54 |
| Sudeste | 24-42h | Temperatura (°C) | 38/48 | 79,2% | 1,49 | 0,19 |
| Sudeste | 24-42h | Vento (km/h) | 38/48 | 79,2% | 7,10 | -6,11 |
| Sul | 0-1h | Temperatura (°C) | 17/28 | 60,7% | 0,82 | -0,11 |
| Sul | 0-1h | Vento (km/h) | 17/28 | 60,7% | 6,03 | -1,70 |
| Sul | 1-6h | Temperatura (°C) | 68/120 | 56,7% | 1,35 | -0,49 |
| Sul | 1-6h | Vento (km/h) | 68/120 | 56,7% | 5,55 | -1,60 |
| Sul | 6-12h | Temperatura (°C) | 60/112 | 53,6% | 1,48 | -0,61 |
| Sul | 6-12h | Vento (km/h) | 60/112 | 53,6% | 6,45 | -0,54 |
| Sul | 12-18h | Temperatura (°C) | 60/92 | 65,2% | 1,55 | -0,47 |
| Sul | 12-18h | Vento (km/h) | 60/92 | 65,2% | 6,11 | -0,01 |
| Sul | 18-24h | Temperatura (°C) | 57/88 | 64,8% | 1,92 | -1,00 |
| Sul | 18-24h | Vento (km/h) | 57/88 | 64,8% | 5,74 | -0,15 |
| Sul | 24-42h | Temperatura (°C) | 43/64 | 67,2% | 2,14 | -1,23 |
| Sul | 24-42h | Vento (km/h) | 43/64 | 67,2% | 5,96 | -0,82 |

</details>

## NOAA-GHCNh · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | 7 | 0 | 0/7 | 0,0% | — | — | — |
| Norte | 1-6h | 29 | 0 | 0/29 | 0,0% | — | — | — |
| Norte | 6-12h | 27 | 0 | 0/27 | 0,0% | — | — | — |
| Norte | 12-18h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 18-24h | 21 | 0 | 0/21 | 0,0% | — | — | — |
| Norte | 24-42h | 15 | 0 | 0/15 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Norte | 0-1h | Precipitação (mm) | 0/7 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/29 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/27 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/21 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/15 | 0,0% | — | — |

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
| Centro-Oeste | 0-1h | 35 | 0 | 0/35 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 145 | 0 | 0/145 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 115 | 0 | 0/115 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 25 | 0 | 0/25 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 90 | 0 | 0/90 | 0,0% | — | — | — |
| Nordeste | 0-1h | 63 | 0 | 0/63 | 0,0% | — | — | — |
| Nordeste | 1-6h | 261 | 0 | 0/261 | 0,0% | — | — | — |
| Nordeste | 6-12h | 207 | 0 | 0/207 | 0,0% | — | — | — |
| Nordeste | 12-18h | 45 | 0 | 0/45 | 0,0% | — | — | — |
| Nordeste | 18-24h | 162 | 0 | 0/162 | 0,0% | — | — | — |
| Norte | 0-1h | 56 | 0 | 0/56 | 0,0% | — | — | — |
| Norte | 1-6h | 232 | 0 | 0/232 | 0,0% | — | — | — |
| Norte | 6-12h | 184 | 0 | 0/184 | 0,0% | — | — | — |
| Norte | 12-18h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Norte | 18-24h | 144 | 0 | 0/144 | 0,0% | — | — | — |
| Sudeste | 0-1h | 70 | 0 | 0/70 | 0,0% | — | — | — |
| Sudeste | 1-6h | 290 | 0 | 0/290 | 0,0% | — | — | — |
| Sudeste | 6-12h | 230 | 0 | 0/230 | 0,0% | — | — | — |
| Sudeste | 12-18h | 50 | 0 | 0/50 | 0,0% | — | — | — |
| Sudeste | 18-24h | 180 | 0 | 0/180 | 0,0% | — | — | — |
| Sul | 0-1h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Sul | 1-6h | 174 | 0 | 0/174 | 0,0% | — | — | — |
| Sul | 6-12h | 138 | 0 | 0/138 | 0,0% | — | — | — |
| Sul | 12-18h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sul | 18-24h | 108 | 0 | 0/108 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/35 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/145 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/115 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/25 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/90 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/63 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/261 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/207 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/45 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/162 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/56 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/232 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/184 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/144 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/70 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/290 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/230 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/180 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/174 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/138 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/108 | 0,0% | — | — |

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
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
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
