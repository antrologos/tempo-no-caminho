# Tempo no Ponto · avaliação da previsão principal

Decisões desde 2026-11-20T12:36:41.745459+00:00 até 2026-12-20T12:36:41.745459+00:00 (corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos em locais públicos fixos.

[Métricas completas](latest.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PONTO.md)

## Cobertura por rede e painel

Cada grupo corresponde a uma região e uma faixa de antecedência nessa rede e painel. A tabela conta grupos com ao menos um par válido entre os grupos com oportunidades.

| Rede | Painel | Chance | Volume | Temperatura | Vento | Rajada |
|---|---|---:|---:|---:|---:|---:|
| CEMADEN | cemaden.csv | 25/25 | 25/25 | — | — | — |
| CEMADEN | extra.csv | 15/20 | 15/20 | — | — | — |
| INMET | points.csv | 0/30 | 0/30 | — | — | 0/30 |
| INMET | stations.csv | 25/25 | 25/25 | 20/20 | 20/20 | 25/25 |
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
| Centro-Oeste | 0-1h | 20 | 16 | 16/20 | 80,0% | 0,1316 | 6,88 | 21,25 |
| Centro-Oeste | 1-6h | 84 | 80 | 80/84 | 95,2% | 0,1455 | 6,65 | 13,88 |
| Centro-Oeste | 6-12h | 80 | 80 | 80/80 | 100,0% | 0,1027 | 7,76 | 9,81 |
| Centro-Oeste | 12-18h | 12 | 12 | 12/12 | 100,0% | 0,0689 | 18,08 | 18,08 |
| Centro-Oeste | 18-24h | 48 | 40 | 40/48 | 83,3% | 0,0232 | 9,82 | 9,83 |
| Nordeste | 0-1h | 60 | 46 | 46/60 | 76,7% | 0,2093 | 29,89 | 29,89 |
| Nordeste | 1-6h | 244 | 230 | 230/244 | 94,3% | 0,2049 | 31,45 | 31,45 |
| Nordeste | 6-12h | 230 | 230 | 230/230 | 100,0% | 0,1372 | 23,32 | 23,32 |
| Nordeste | 12-18h | 32 | 32 | 32/32 | 100,0% | 0,0470 | 15,06 | 15,06 |
| Nordeste | 18-24h | 118 | 90 | 90/118 | 76,3% | 0,0589 | 16,77 | 16,77 |
| Norte | 0-1h | 60 | 46 | 46/60 | 76,7% | 0,2015 | 31,17 | 31,17 |
| Norte | 1-6h | 244 | 229 | 229/244 | 93,9% | 0,2145 | 31,66 | 31,66 |
| Norte | 6-12h | 230 | 229 | 229/230 | 99,6% | 0,1837 | 28,08 | 28,08 |
| Norte | 12-18h | 32 | 32 | 32/32 | 100,0% | 0,1022 | 7,84 | 13,97 |
| Norte | 18-24h | 118 | 90 | 90/118 | 76,3% | 0,0734 | 11,60 | 11,60 |
| Sudeste | 0-1h | 20 | 16 | 16/20 | 80,0% | 0,1009 | 19,88 | 19,88 |
| Sudeste | 1-6h | 84 | 80 | 80/84 | 95,2% | 0,1026 | 10,19 | 12,09 |
| Sudeste | 6-12h | 80 | 80 | 80/80 | 100,0% | 0,1210 | 15,69 | 18,34 |
| Sudeste | 12-18h | 12 | 12 | 12/12 | 100,0% | 0,1178 | -1,75 | 18,92 |
| Sudeste | 18-24h | 48 | 40 | 40/48 | 83,3% | 0,0783 | 1,98 | 4,72 |
| Sul | 0-1h | 20 | 16 | 16/20 | 80,0% | 0,4291 | 53,87 | 53,87 |
| Sul | 1-6h | 84 | 80 | 80/84 | 95,2% | 0,3538 | 38,61 | 39,26 |
| Sul | 6-12h | 80 | 80 | 80/80 | 100,0% | 0,3520 | 38,82 | 40,58 |
| Sul | 12-18h | 12 | 12 | 12/12 | 100,0% | 0,1249 | 25,00 | 25,00 |
| Sul | 18-24h | 48 | 40 | 40/48 | 83,3% | 0,0480 | 14,92 | 14,92 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/20 | 80,0% | 0,82 | -0,74 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/84 | 95,2% | 1,01 | -0,88 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 80/80 | 100,0% | 1,41 | -0,73 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 12/12 | 100,0% | 0,03 | 0,03 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 40/48 | 83,3% | 0,51 | 0,51 |
| Nordeste | 0-1h | Precipitação (mm) | 46/60 | 76,7% | 0,11 | 0,11 |
| Nordeste | 1-6h | Precipitação (mm) | 230/244 | 94,3% | 0,11 | 0,11 |
| Nordeste | 6-12h | Precipitação (mm) | 230/230 | 100,0% | 0,06 | 0,06 |
| Nordeste | 12-18h | Precipitação (mm) | 32/32 | 100,0% | 0,12 | 0,12 |
| Nordeste | 18-24h | Precipitação (mm) | 90/118 | 76,3% | 0,10 | 0,10 |
| Norte | 0-1h | Precipitação (mm) | 46/60 | 76,7% | 0,14 | 0,14 |
| Norte | 1-6h | Precipitação (mm) | 229/244 | 93,9% | 0,25 | 0,12 |
| Norte | 6-12h | Precipitação (mm) | 229/230 | 99,6% | 0,35 | 0,07 |
| Norte | 12-18h | Precipitação (mm) | 32/32 | 100,0% | 0,29 | 0,09 |
| Norte | 18-24h | Precipitação (mm) | 90/118 | 76,3% | 0,42 | -0,12 |
| Sudeste | 0-1h | Precipitação (mm) | 16/20 | 80,0% | 0,41 | 0,41 |
| Sudeste | 1-6h | Precipitação (mm) | 80/84 | 95,2% | 0,46 | -0,24 |
| Sudeste | 6-12h | Precipitação (mm) | 80/80 | 100,0% | 0,29 | 0,06 |
| Sudeste | 12-18h | Precipitação (mm) | 12/12 | 100,0% | 0,08 | -0,05 |
| Sudeste | 18-24h | Precipitação (mm) | 40/48 | 83,3% | 0,16 | -0,16 |
| Sul | 0-1h | Precipitação (mm) | 16/20 | 80,0% | 0,31 | 0,31 |
| Sul | 1-6h | Precipitação (mm) | 80/84 | 95,2% | 0,62 | 0,44 |
| Sul | 6-12h | Precipitação (mm) | 80/80 | 100,0% | 0,66 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 12/12 | 100,0% | 0,01 | 0,01 |
| Sul | 18-24h | Precipitação (mm) | 40/48 | 83,3% | 0,01 | 0,01 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 16 | 1 | 2 | 1 | 12 | 50,0 | 66,7 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 1 | 1 | 0 | 0 | 100,0 | 50,0 |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 1 | 15 | 0,0 | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 80 | 5 | 14 | 5 | 56 | 50,0 | 73,7 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 3 | 1 | 2 | 0 | 0 | 100,0 | 66,7 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 4 | 76 | 0,0 | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 80 | 7 | 13 | 3 | 57 | 70,0 | 65,0 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 3 | 2 | 1 | 0 | 0 | 100,0 | 33,3 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 1 | 5 | 74 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 12 | 0 | 4 | 0 | 8 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 40 | 0 | 4 | 0 | 36 | — | 100,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 40 | 0 | 1 | 0 | 39 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 46 | 1 | 17 | 0 | 28 | 100,0 | 94,4 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 230 | 1 | 95 | 0 | 134 | 100,0 | 99,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 16 | 0 | 16 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 230 | 0 | 0 | 0 | 230 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 230 | 1 | 62 | 0 | 167 | 100,0 | 98,4 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 230 | 0 | 0 | 0 | 230 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 32 | 0 | 4 | 0 | 28 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 90 | 0 | 17 | 0 | 73 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 90 | 0 | 0 | 0 | 90 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 46 | 0 | 19 | 0 | 27 | — | 100,0 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 229 | 6 | 95 | 1 | 127 | 85,7 | 94,1 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 26 | 1 | 25 | 0 | 0 | 100,0 | 96,2 |
| Norte | 1-6h | Volume ≥ 6 mm | 229 | 0 | 1 | 1 | 227 | 0,0 | 100,0 |
| Norte | 6-12h | Chance ≥ 30% | 229 | 8 | 89 | 1 | 131 | 88,9 | 91,8 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 19 | 1 | 18 | 0 | 0 | 100,0 | 94,7 |
| Norte | 6-12h | Volume ≥ 6 mm | 229 | 0 | 2 | 4 | 223 | 0,0 | 100,0 |
| Norte | 12-18h | Chance ≥ 30% | 32 | 2 | 6 | 1 | 23 | 66,7 | 75,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 90 | 5 | 19 | 0 | 66 | 100,0 | 79,2 |
| Norte | 18-24h | Volume ≥ 6 mm | 90 | 0 | 0 | 3 | 87 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 0 | 5 | 0 | 11 | — | 100,0 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 80 | 5 | 15 | 2 | 58 | 71,4 | 75,0 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 7 | 2 | 5 | 0 | 0 | 100,0 | 71,4 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 80 | 1 | 0 | 0 | 79 | 100,0 | 0,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 80 | 3 | 20 | 2 | 55 | 60,0 | 87,0 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 1 | 4 | 0 | 0 | 100,0 | 80,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 12 | 1 | 2 | 1 | 8 | 50,0 | 66,7 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 40 | 0 | 3 | 3 | 34 | 0,0 | 100,0 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 40 | 0 | 0 | 0 | 40 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 16 | 0 | 11 | 0 | 5 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 80 | 6 | 41 | 3 | 30 | 66,7 | 87,2 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Sul | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sul | 6-12h | Chance ≥ 30% | 80 | 5 | 43 | 3 | 29 | 62,5 | 89,6 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 7 | 2 | 5 | 0 | 0 | 100,0 | 71,4 |
| Sul | 6-12h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 12 | 0 | 4 | 0 | 8 | — | 100,0 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 40 | 0 | 8 | 0 | 32 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 40 | 0 | 0 | 0 | 40 | — | — |

</details>

## CEMADEN · extra.csv · provisório

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,0579 | 2,63 | 5,12 |
| Centro-Oeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,0559 | 0,69 | 4,64 |
| Centro-Oeste | 6-12h | 96 | 79 | 79/96 | 82,3% | 0,0921 | -4,82 | 10,19 |
| Centro-Oeste | 12-18h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Nordeste | 0-1h | 6 | 6 | 6/6 | 100,0% | 0,0286 | 9,67 | 9,67 |
| Nordeste | 1-6h | 30 | 30 | 30/30 | 100,0% | 0,0470 | 11,67 | 11,67 |
| Nordeste | 6-12h | 36 | 30 | 30/36 | 83,3% | 0,0769 | 11,40 | 11,40 |
| Nordeste | 12-18h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Norte | 0-1h | 6 | 5 | 5/6 | 83,3% | 0,0288 | 9,80 | 9,80 |
| Norte | 1-6h | 30 | 27 | 27/30 | 90,0% | 0,0403 | 13,81 | 13,81 |
| Norte | 6-12h | 36 | 29 | 29/36 | 80,6% | 0,0603 | 10,17 | 13,83 |
| Norte | 12-18h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Sudeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1067 | 3,94 | 20,94 |
| Sudeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,0854 | 1,08 | 5,72 |
| Sudeste | 6-12h | 96 | 80 | 80/96 | 83,3% | 0,0376 | -1,60 | 3,28 |
| Sudeste | 12-18h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Sul | 0-1h | 16 | 14 | 14/16 | 87,5% | 0,1301 | 23,07 | 23,07 |
| Sul | 1-6h | 80 | 73 | 73/80 | 91,2% | 0,0575 | 14,30 | 15,62 |
| Sul | 6-12h | 96 | 75 | 75/96 | 78,1% | 0,1454 | 20,75 | 22,40 |
| Sul | 12-18h | 16 | 0 | 0/16 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | -0,04 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,06 | -0,03 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 79/96 | 82,3% | 0,11 | 0,02 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 6/6 | 100,0% | 0,02 | 0,02 |
| Nordeste | 1-6h | Precipitação (mm) | 30/30 | 100,0% | 0,00 | 0,00 |
| Nordeste | 6-12h | Precipitação (mm) | 30/36 | 83,3% | 0,01 | 0,01 |
| Nordeste | 12-18h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 5/6 | 83,3% | 0,00 | 0,00 |
| Norte | 1-6h | Precipitação (mm) | 27/30 | 90,0% | 0,02 | 0,02 |
| Norte | 6-12h | Precipitação (mm) | 29/36 | 80,6% | 0,50 | 0,24 |
| Norte | 12-18h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,37 | -0,36 |
| Sudeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,30 | 0,08 |
| Sudeste | 6-12h | Precipitação (mm) | 80/96 | 83,3% | 0,01 | 0,00 |
| Sudeste | 12-18h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 14/16 | 87,5% | 0,11 | 0,02 |
| Sul | 1-6h | Precipitação (mm) | 73/80 | 91,2% | 0,19 | 0,18 |
| Sul | 6-12h | Precipitação (mm) | 75/96 | 78,1% | 0,48 | 0,47 |
| Sul | 12-18h | Precipitação (mm) | 0/16 | 0,0% | — | — |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 16 | 0 | 0 | 1 | 15 | 0,0 | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 80 | 0 | 3 | 4 | 73 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 79 | 2 | 3 | 6 | 68 | 25,0 | 60,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 79 | 0 | 0 | 0 | 79 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 6 | 0 | 1 | 0 | 5 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 30 | 0 | 6 | 0 | 24 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 30 | 0 | 5 | 0 | 25 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Chance ≥ 30% | 5 | 0 | 1 | 0 | 4 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 5 | 0 | 0 | 0 | 5 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 27 | 0 | 8 | 0 | 19 | — | 100,0 |
| Norte | 1-6h | Volume ≥ 6 mm | 27 | 0 | 0 | 0 | 27 | — | — |
| Norte | 6-12h | Chance ≥ 30% | 29 | 2 | 2 | 0 | 25 | 100,0 | 50,0 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 29 | 0 | 0 | 0 | 29 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 2 | 4 | 1 | 9 | 66,7 | 66,7 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 1 | 0 | 0 | 0 | 100,0 | 0,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 80 | 2 | 4 | 6 | 68 | 25,0 | 66,7 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 80 | 0 | 0 | 3 | 77 | 0,0 | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Chance ≥ 30% | 14 | 1 | 7 | 0 | 6 | 100,0 | 87,5 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 14 | 0 | 0 | 0 | 14 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 73 | 2 | 17 | 0 | 54 | 100,0 | 89,5 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 73 | 0 | 1 | 0 | 72 | — | 100,0 |
| Sul | 6-12h | Chance ≥ 30% | 75 | 0 | 23 | 2 | 50 | 0,0 | 100,0 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 6-12h | Volume ≥ 6 mm | 75 | 0 | 1 | 0 | 74 | — | 100,0 |
| Sul | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>

## INMET · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 63 | 0 | 0/63 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 57 | 0 | 0/57 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 39 | 0 | 0/39 | 0,0% | — | — | — |
| Centro-Oeste | 24-42h | 21 | 0 | 0/21 | 0,0% | — | — | — |
| Nordeste | 0-1h | 10 | 0 | 0/10 | 0,0% | — | — | — |
| Nordeste | 1-6h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Nordeste | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 12-18h | 38 | 0 | 0/38 | 0,0% | — | — | — |
| Nordeste | 18-24h | 26 | 0 | 0/26 | 0,0% | — | — | — |
| Nordeste | 24-42h | 14 | 0 | 0/14 | 0,0% | — | — | — |
| Norte | 0-1h | 10 | 0 | 0/10 | 0,0% | — | — | — |
| Norte | 1-6h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Norte | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 12-18h | 38 | 0 | 0/38 | 0,0% | — | — | — |
| Norte | 18-24h | 26 | 0 | 0/26 | 0,0% | — | — | — |
| Norte | 24-42h | 14 | 0 | 0/14 | 0,0% | — | — | — |
| Sudeste | 0-1h | 5 | 0 | 0/5 | 0,0% | — | — | — |
| Sudeste | 1-6h | 21 | 0 | 0/21 | 0,0% | — | — | — |
| Sudeste | 6-12h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 12-18h | 19 | 0 | 0/19 | 0,0% | — | — | — |
| Sudeste | 18-24h | 13 | 0 | 0/13 | 0,0% | — | — | — |
| Sudeste | 24-42h | 7 | 0 | 0/7 | 0,0% | — | — | — |
| Sul | 0-1h | 8 | 0 | 0/10 | 0,0% | — | — | — |
| Sul | 1-6h | 40 | 0 | 0/42 | 0,0% | — | — | — |
| Sul | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 12-18h | 38 | 0 | 0/38 | 0,0% | — | — | — |
| Sul | 18-24h | 26 | 0 | 0/26 | 0,0% | — | — | — |
| Sul | 24-42h | 14 | 0 | 0/14 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 0/15 | 0,0% | — | — |
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Rajada (km/h) | 0/63 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/63 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Rajada (km/h) | 0/57 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/57 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 0/39 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/39 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Rajada (km/h) | 0/21 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Precipitação (mm) | 0/21 | 0,0% | — | — |
| Nordeste | 0-1h | Rajada (km/h) | 0/10 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/10 | 0,0% | — | — |
| Nordeste | 1-6h | Rajada (km/h) | 0/42 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Nordeste | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 12-18h | Rajada (km/h) | 0/38 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/38 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 0/26 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/26 | 0,0% | — | — |
| Nordeste | 24-42h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Nordeste | 24-42h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Norte | 0-1h | Rajada (km/h) | 0/10 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/10 | 0,0% | — | — |
| Norte | 1-6h | Rajada (km/h) | 0/42 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Norte | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 12-18h | Rajada (km/h) | 0/38 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/38 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 0/26 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/26 | 0,0% | — | — |
| Norte | 24-42h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Sudeste | 0-1h | Rajada (km/h) | 0/5 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/5 | 0,0% | — | — |
| Sudeste | 1-6h | Rajada (km/h) | 0/21 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/21 | 0,0% | — | — |
| Sudeste | 6-12h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 12-18h | Rajada (km/h) | 0/19 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/19 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 0/13 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/13 | 0,0% | — | — |
| Sudeste | 24-42h | Rajada (km/h) | 0/7 | 0,0% | — | — |
| Sudeste | 24-42h | Precipitação (mm) | 0/7 | 0,0% | — | — |
| Sul | 0-1h | Rajada (km/h) | 0/10 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/10 | 0,0% | — | — |
| Sul | 1-6h | Rajada (km/h) | 0/42 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Sul | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 12-18h | Rajada (km/h) | 0/38 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/38 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 0/26 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/26 | 0,0% | — | — |
| Sul | 24-42h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Sul | 24-42h | Precipitação (mm) | 0/14 | 0,0% | — | — |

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
| Norte | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 24-42h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 24-42h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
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
| Centro-Oeste | 0-1h | 50 | 10 | 10/50 | 20,0% | 0,0263 | 12,60 | 12,60 |
| Centro-Oeste | 1-6h | 210 | 118 | 118/210 | 56,2% | 0,0970 | 7,71 | 9,90 |
| Centro-Oeste | 6-12h | 190 | 110 | 110/190 | 57,9% | 0,0845 | 8,75 | 8,75 |
| Centro-Oeste | 12-18h | 30 | 20 | 20/30 | 66,7% | 0,0555 | 17,60 | 17,60 |
| Centro-Oeste | 18-24h | 120 | 88 | 88/120 | 73,3% | 0,0211 | 5,09 | 6,02 |
| Nordeste | 0-1h | 50 | 9 | 9/50 | 18,0% | 0,0132 | 7,11 | 7,11 |
| Nordeste | 1-6h | 210 | 99 | 99/210 | 47,1% | 0,0859 | 17,83 | 17,83 |
| Nordeste | 6-12h | 190 | 96 | 96/190 | 50,5% | 0,0696 | 16,08 | 16,08 |
| Nordeste | 12-18h | 30 | 18 | 18/30 | 60,0% | 0,0448 | 13,50 | 13,50 |
| Nordeste | 18-24h | 120 | 74 | 74/120 | 61,7% | 0,0436 | 11,95 | 11,95 |
| Norte | 0-1h | 50 | 8 | 8/50 | 16,0% | 0,2107 | 12,62 | 27,62 |
| Norte | 1-6h | 210 | 94 | 94/210 | 44,8% | 0,2857 | 32,51 | 37,34 |
| Norte | 6-12h | 190 | 87 | 87/190 | 45,8% | 0,2398 | 28,06 | 33,51 |
| Norte | 12-18h | 30 | 16 | 16/30 | 53,3% | 0,0871 | 13,00 | 13,00 |
| Norte | 18-24h | 120 | 70 | 70/120 | 58,3% | 0,1009 | 8,34 | 14,09 |
| Sudeste | 0-1h | 50 | 10 | 10/50 | 20,0% | 0,1741 | 7,70 | 32,30 |
| Sudeste | 1-6h | 210 | 114 | 114/210 | 54,3% | 0,1011 | 12,35 | 12,89 |
| Sudeste | 6-12h | 190 | 109 | 109/190 | 57,4% | 0,1333 | 10,74 | 12,28 |
| Sudeste | 12-18h | 30 | 20 | 20/30 | 66,7% | 0,1351 | 12,05 | 15,65 |
| Sudeste | 18-24h | 120 | 82 | 82/120 | 68,3% | 0,0693 | 6,62 | 7,28 |
| Sul | 0-1h | 50 | 22 | 22/50 | 44,0% | 0,3269 | 47,55 | 47,55 |
| Sul | 1-6h | 210 | 149 | 149/210 | 71,0% | 0,3909 | 37,97 | 39,28 |
| Sul | 6-12h | 190 | 140 | 140/190 | 73,7% | 0,3782 | 39,67 | 41,13 |
| Sul | 12-18h | 30 | 20 | 20/30 | 66,7% | 0,1578 | 24,75 | 24,75 |
| Sul | 18-24h | 120 | 101 | 101/120 | 84,2% | 0,1011 | 17,85 | 17,85 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 14/50 | 28,0% | 6,74 | 2,66 |
| Centro-Oeste | 0-1h | Precipitação (mm) | 10/50 | 20,0% | 0,03 | 0,03 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 42/60 | 70,0% | 1,24 | 0,04 |
| Centro-Oeste | 0-1h | Vento · 10 min (km/h) | 42/60 | 70,0% | 4,29 | 2,35 |
| Centro-Oeste | 1-6h | Rajada (km/h) | 126/210 | 60,0% | 7,06 | 1,63 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 118/210 | 56,2% | 0,38 | -0,35 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 121/220 | 55,0% | 1,83 | 0,17 |
| Centro-Oeste | 1-6h | Vento · 10 min (km/h) | 121/220 | 55,0% | 3,93 | 1,77 |
| Centro-Oeste | 6-12h | Rajada (km/h) | 117/190 | 61,6% | 7,62 | 1,98 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 110/190 | 57,9% | 0,75 | -0,26 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 137/220 | 62,3% | 2,12 | 0,32 |
| Centro-Oeste | 6-12h | Vento · 10 min (km/h) | 137/220 | 62,3% | 3,63 | 1,74 |
| Centro-Oeste | 12-18h | Rajada (km/h) | 21/30 | 70,0% | 6,56 | -0,13 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 20/30 | 66,7% | 0,01 | 0,01 |
| Centro-Oeste | 18-24h | Rajada (km/h) | 90/120 | 75,0% | 5,87 | 2,09 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 88/120 | 73,3% | 0,41 | -0,14 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 102/140 | 72,9% | 1,69 | 0,51 |
| Centro-Oeste | 18-24h | Vento · 10 min (km/h) | 102/140 | 72,9% | 3,79 | 2,27 |
| Nordeste | 0-1h | Rajada (km/h) | 10/50 | 20,0% | 6,45 | 2,25 |
| Nordeste | 0-1h | Precipitação (mm) | 9/50 | 18,0% | 0,07 | 0,07 |
| Nordeste | 0-1h | Temperatura (°C) | 40/60 | 66,7% | 1,14 | -0,16 |
| Nordeste | 0-1h | Vento · 10 min (km/h) | 40/60 | 66,7% | 5,31 | 3,88 |
| Nordeste | 1-6h | Rajada (km/h) | 113/210 | 53,8% | 7,05 | 4,91 |
| Nordeste | 1-6h | Precipitação (mm) | 99/210 | 47,1% | 0,07 | 0,07 |
| Nordeste | 1-6h | Temperatura (°C) | 107/220 | 48,6% | 1,28 | -0,17 |
| Nordeste | 1-6h | Vento · 10 min (km/h) | 107/220 | 48,6% | 5,15 | 3,44 |
| Nordeste | 6-12h | Rajada (km/h) | 107/190 | 56,3% | 6,72 | 5,16 |
| Nordeste | 6-12h | Precipitação (mm) | 96/190 | 50,5% | 0,07 | 0,07 |
| Nordeste | 6-12h | Temperatura (°C) | 123/220 | 55,9% | 1,40 | -0,11 |
| Nordeste | 6-12h | Vento · 10 min (km/h) | 123/220 | 55,9% | 4,82 | 3,83 |
| Nordeste | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 6,21 | 5,60 |
| Nordeste | 12-18h | Precipitação (mm) | 18/30 | 60,0% | 0,06 | 0,06 |
| Nordeste | 18-24h | Rajada (km/h) | 85/120 | 70,8% | 6,85 | 4,87 |
| Nordeste | 18-24h | Precipitação (mm) | 74/120 | 61,7% | 0,03 | 0,03 |
| Nordeste | 18-24h | Temperatura (°C) | 95/140 | 67,9% | 1,42 | -0,22 |
| Nordeste | 18-24h | Vento · 10 min (km/h) | 95/140 | 67,9% | 4,97 | 4,37 |
| Norte | 0-1h | Rajada (km/h) | 17/50 | 34,0% | 6,83 | 4,17 |
| Norte | 0-1h | Precipitação (mm) | 8/50 | 16,0% | 0,43 | 0,13 |
| Norte | 0-1h | Temperatura (°C) | 43/60 | 71,7% | 1,44 | -0,95 |
| Norte | 0-1h | Vento · 10 min (km/h) | 43/60 | 71,7% | 3,96 | 2,07 |
| Norte | 1-6h | Rajada (km/h) | 130/210 | 61,9% | 8,27 | 4,98 |
| Norte | 1-6h | Precipitação (mm) | 94/210 | 44,8% | 0,22 | 0,07 |
| Norte | 1-6h | Temperatura (°C) | 123/220 | 55,9% | 1,41 | -0,82 |
| Norte | 1-6h | Vento · 10 min (km/h) | 123/220 | 55,9% | 4,22 | 2,67 |
| Norte | 6-12h | Rajada (km/h) | 120/190 | 63,2% | 8,11 | 5,51 |
| Norte | 6-12h | Precipitação (mm) | 87/190 | 45,8% | 0,27 | 0,19 |
| Norte | 6-12h | Temperatura (°C) | 139/220 | 63,2% | 1,57 | -1,17 |
| Norte | 6-12h | Vento · 10 min (km/h) | 139/220 | 63,2% | 4,32 | 2,57 |
| Norte | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 5,58 | 4,14 |
| Norte | 12-18h | Precipitação (mm) | 16/30 | 53,3% | 0,26 | 0,26 |
| Norte | 18-24h | Rajada (km/h) | 88/120 | 73,3% | 7,09 | 5,15 |
| Norte | 18-24h | Precipitação (mm) | 70/120 | 58,3% | 0,23 | 0,09 |
| Norte | 18-24h | Temperatura (°C) | 99/140 | 70,7% | 1,04 | -0,74 |
| Norte | 18-24h | Vento · 10 min (km/h) | 99/140 | 70,7% | 3,96 | 2,99 |
| Sudeste | 0-1h | Rajada (km/h) | 10/50 | 20,0% | 14,54 | -3,66 |
| Sudeste | 0-1h | Precipitação (mm) | 10/50 | 20,0% | 0,18 | -0,10 |
| Sudeste | 0-1h | Temperatura (°C) | 42/60 | 70,0% | 0,93 | -0,26 |
| Sudeste | 0-1h | Vento · 10 min (km/h) | 42/60 | 70,0% | 3,43 | 0,95 |
| Sudeste | 1-6h | Rajada (km/h) | 117/210 | 55,7% | 8,11 | 3,18 |
| Sudeste | 1-6h | Precipitação (mm) | 114/210 | 54,3% | 0,36 | 0,09 |
| Sudeste | 1-6h | Temperatura (°C) | 109/220 | 49,5% | 1,33 | -0,27 |
| Sudeste | 1-6h | Vento · 10 min (km/h) | 109/220 | 49,5% | 3,85 | 1,13 |
| Sudeste | 6-12h | Rajada (km/h) | 110/190 | 57,9% | 9,77 | 2,95 |
| Sudeste | 6-12h | Precipitação (mm) | 109/190 | 57,4% | 0,39 | 0,13 |
| Sudeste | 6-12h | Temperatura (°C) | 126/220 | 57,3% | 1,49 | -0,10 |
| Sudeste | 6-12h | Vento · 10 min (km/h) | 126/220 | 57,3% | 4,59 | 1,68 |
| Sudeste | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 9,91 | 2,29 |
| Sudeste | 12-18h | Precipitação (mm) | 20/30 | 66,7% | 0,11 | 0,06 |
| Sudeste | 18-24h | Rajada (km/h) | 84/120 | 70,0% | 8,79 | 4,81 |
| Sudeste | 18-24h | Precipitação (mm) | 82/120 | 68,3% | 0,08 | -0,01 |
| Sudeste | 18-24h | Temperatura (°C) | 94/140 | 67,1% | 1,01 | 0,29 |
| Sudeste | 18-24h | Vento · 10 min (km/h) | 94/140 | 67,1% | 4,09 | 2,05 |
| Sul | 0-1h | Rajada (km/h) | 22/50 | 44,0% | 7,35 | 5,45 |
| Sul | 0-1h | Precipitação (mm) | 22/50 | 44,0% | 0,29 | 0,29 |
| Sul | 0-1h | Temperatura (°C) | 46/60 | 76,7% | 1,19 | -0,05 |
| Sul | 0-1h | Vento · 10 min (km/h) | 46/60 | 76,7% | 5,93 | 3,43 |
| Sul | 1-6h | Rajada (km/h) | 149/210 | 71,0% | 10,56 | 7,83 |
| Sul | 1-6h | Precipitação (mm) | 149/210 | 71,0% | 1,56 | 0,87 |
| Sul | 1-6h | Temperatura (°C) | 142/220 | 64,5% | 1,22 | -0,14 |
| Sul | 1-6h | Vento · 10 min (km/h) | 141/220 | 64,1% | 6,01 | 3,93 |
| Sul | 6-12h | Rajada (km/h) | 140/190 | 73,7% | 11,81 | 9,05 |
| Sul | 6-12h | Precipitação (mm) | 140/190 | 73,7% | 1,05 | 0,34 |
| Sul | 6-12h | Temperatura (°C) | 163/220 | 74,1% | 1,31 | -0,33 |
| Sul | 6-12h | Vento · 10 min (km/h) | 162/220 | 73,6% | 6,86 | 5,04 |
| Sul | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 9,49 | 5,28 |
| Sul | 12-18h | Precipitação (mm) | 20/30 | 66,7% | 0,30 | -0,23 |
| Sul | 18-24h | Rajada (km/h) | 101/120 | 84,2% | 9,25 | 5,91 |
| Sul | 18-24h | Precipitação (mm) | 101/120 | 84,2% | 0,14 | 0,12 |
| Sul | 18-24h | Temperatura (°C) | 111/140 | 79,3% | 1,24 | 0,20 |
| Sul | 18-24h | Vento · 10 min (km/h) | 111/140 | 79,3% | 5,78 | 3,76 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 14 | 0 | 0 | 0 | 14 | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 126 | 0 | 3 | 4 | 119 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 118 | 3 | 20 | 5 | 90 | 37,5 | 87,0 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 5 | 0 | 5 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 118 | 0 | 0 | 3 | 115 | 0,0 | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 117 | 0 | 2 | 4 | 111 | 0,0 | 100,0 |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 110 | 6 | 21 | 2 | 81 | 75,0 | 77,8 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 110 | 0 | 1 | 3 | 106 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 21 | 0 | 0 | 0 | 21 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 20 | 0 | 4 | 0 | 16 | — | 100,0 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 90 | 0 | 1 | 0 | 89 | — | 100,0 |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 88 | 1 | 5 | 1 | 81 | 50,0 | 83,3 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 1 | 1 | 0 | 0 | 0 | 100,0 | 0,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 88 | 0 | 1 | 2 | 85 | 0,0 | 100,0 |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 9 | 0 | 0 | 0 | 9 | — | — |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 9 | 0 | 0 | 0 | 9 | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 113 | 0 | 5 | 0 | 108 | — | 100,0 |
| Nordeste | 1-6h | Chance ≥ 30% | 99 | 0 | 24 | 0 | 75 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 99 | 0 | 0 | 0 | 99 | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 107 | 0 | 6 | 1 | 100 | 0,0 | 100,0 |
| Nordeste | 6-12h | Chance ≥ 30% | 96 | 0 | 18 | 0 | 78 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 1 | 18 | 0,0 | 100,0 |
| Nordeste | 12-18h | Chance ≥ 30% | 18 | 0 | 2 | 0 | 16 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 85 | 0 | 2 | 0 | 83 | — | 100,0 |
| Nordeste | 18-24h | Chance ≥ 30% | 74 | 0 | 7 | 0 | 67 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 74 | 0 | 0 | 0 | 74 | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 17 | 0 | 0 | 0 | 17 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 8 | 0 | 3 | 1 | 4 | 0,0 | 100,0 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 8 | 0 | 0 | 0 | 8 | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 130 | 0 | 0 | 1 | 129 | 0,0 | — |
| Norte | 1-6h | Chance ≥ 30% | 94 | 4 | 48 | 3 | 39 | 57,1 | 92,3 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 19 | 2 | 17 | 0 | 0 | 100,0 | 89,5 |
| Norte | 1-6h | Volume ≥ 6 mm | 94 | 0 | 0 | 0 | 94 | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 120 | 0 | 0 | 1 | 119 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 87 | 2 | 43 | 4 | 38 | 33,3 | 95,6 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 10 | 0 | 10 | 0 | 0 | — | 100,0 |
| Norte | 6-12h | Volume ≥ 6 mm | 87 | 0 | 0 | 0 | 87 | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 16 | 0 | 5 | 1 | 10 | 0,0 | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 88 | 0 | 0 | 0 | 88 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 70 | 1 | 16 | 4 | 49 | 20,0 | 94,1 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 70 | 0 | 1 | 0 | 69 | — | 100,0 |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 1 | 9 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 10 | 1 | 3 | 1 | 5 | 50,0 | 75,0 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 117 | 0 | 3 | 4 | 110 | 0,0 | 100,0 |
| Sudeste | 1-6h | Chance ≥ 30% | 114 | 10 | 23 | 2 | 79 | 83,3 | 69,7 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 6 | 3 | 3 | 0 | 0 | 100,0 | 50,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 114 | 0 | 0 | 1 | 113 | 0,0 | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 110 | 0 | 4 | 4 | 102 | 0,0 | 100,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 109 | 9 | 25 | 5 | 70 | 64,3 | 73,5 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 2 | 3 | 0 | 0 | 100,0 | 60,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 109 | 0 | 2 | 1 | 106 | 0,0 | 100,0 |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 20 | 2 | 5 | 1 | 12 | 66,7 | 71,4 |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 84 | 0 | 0 | 1 | 83 | 0,0 | — |
| Sudeste | 18-24h | Chance ≥ 30% | 82 | 3 | 13 | 3 | 63 | 50,0 | 81,2 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 1 | 2 | 0 | 0 | 100,0 | 66,7 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 82 | 0 | 0 | 0 | 82 | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 22 | 0 | 0 | 0 | 22 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 22 | 0 | 15 | 0 | 7 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 22 | 0 | 0 | 0 | 22 | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 149 | 1 | 5 | 2 | 141 | 33,3 | 83,3 |
| Sul | 1-6h | Chance ≥ 30% | 149 | 22 | 78 | 4 | 45 | 84,6 | 78,0 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 10 | 2 | 8 | 0 | 0 | 100,0 | 80,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 149 | 1 | 8 | 2 | 138 | 33,3 | 88,9 |
| Sul | 6-12h | Rajada ≥ 45 km/h | 140 | 1 | 8 | 2 | 129 | 33,3 | 88,9 |
| Sul | 6-12h | Chance ≥ 30% | 140 | 13 | 76 | 3 | 48 | 81,2 | 85,4 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 12 | 2 | 10 | 0 | 0 | 100,0 | 83,3 |
| Sul | 6-12h | Volume ≥ 6 mm | 140 | 0 | 2 | 2 | 136 | 0,0 | 100,0 |
| Sul | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 20 | 2 | 7 | 0 | 11 | 100,0 | 77,8 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sul | 18-24h | Rajada ≥ 45 km/h | 101 | 0 | 1 | 0 | 100 | — | 100,0 |
| Sul | 18-24h | Chance ≥ 30% | 101 | 0 | 31 | 4 | 66 | 0,0 | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 101 | 0 | 0 | 0 | 101 | — | — |

</details>

## NOAA-AWC · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Temperatura (°C) | 18/18 | 100,0% | 1,14 | -0,01 |
| Centro-Oeste | 0-1h | Vento (km/h) | 18/18 | 100,0% | 4,18 | -2,02 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 65/66 | 98,5% | 1,61 | -0,40 |
| Centro-Oeste | 1-6h | Vento (km/h) | 65/66 | 98,5% | 4,09 | -2,79 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 68/69 | 98,6% | 1,38 | -0,61 |
| Centro-Oeste | 6-12h | Vento (km/h) | 68/69 | 98,6% | 3,36 | -0,94 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 59/60 | 98,3% | 1,67 | -0,55 |
| Centro-Oeste | 12-18h | Vento (km/h) | 59/60 | 98,3% | 3,32 | -0,80 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 42/42 | 100,0% | 1,22 | -0,20 |
| Centro-Oeste | 18-24h | Vento (km/h) | 42/42 | 100,0% | 2,95 | -0,45 |
| Centro-Oeste | 24-42h | Temperatura (°C) | 24/24 | 100,0% | 0,91 | -0,24 |
| Centro-Oeste | 24-42h | Vento (km/h) | 24/24 | 100,0% | 3,39 | 0,03 |
| Nordeste | 0-1h | Temperatura (°C) | 12/24 | 50,0% | 1,59 | -1,59 |
| Nordeste | 0-1h | Vento (km/h) | 12/24 | 50,0% | 4,79 | -4,77 |
| Nordeste | 1-6h | Temperatura (°C) | 44/88 | 50,0% | 1,32 | -1,26 |
| Nordeste | 1-6h | Vento (km/h) | 44/88 | 50,0% | 4,66 | -3,54 |
| Nordeste | 6-12h | Temperatura (°C) | 46/92 | 50,0% | 1,05 | -0,96 |
| Nordeste | 6-12h | Vento (km/h) | 46/92 | 50,0% | 3,46 | -2,31 |
| Nordeste | 12-18h | Temperatura (°C) | 40/80 | 50,0% | 1,03 | -0,99 |
| Nordeste | 12-18h | Vento (km/h) | 40/80 | 50,0% | 2,69 | -1,41 |
| Nordeste | 18-24h | Temperatura (°C) | 28/56 | 50,0% | 1,11 | -1,08 |
| Nordeste | 18-24h | Vento (km/h) | 28/56 | 50,0% | 2,47 | -0,61 |
| Nordeste | 24-42h | Temperatura (°C) | 16/32 | 50,0% | 1,09 | -1,06 |
| Nordeste | 24-42h | Vento (km/h) | 16/32 | 50,0% | 2,71 | -1,39 |
| Norte | 0-1h | Temperatura (°C) | 12/12 | 100,0% | 1,24 | -0,74 |
| Norte | 0-1h | Vento (km/h) | 12/12 | 100,0% | 5,41 | -0,67 |
| Norte | 1-6h | Temperatura (°C) | 44/44 | 100,0% | 0,98 | -0,37 |
| Norte | 1-6h | Vento (km/h) | 44/44 | 100,0% | 3,96 | -2,63 |
| Norte | 6-12h | Temperatura (°C) | 46/46 | 100,0% | 1,21 | -0,82 |
| Norte | 6-12h | Vento (km/h) | 46/46 | 100,0% | 4,18 | -2,54 |
| Norte | 12-18h | Temperatura (°C) | 40/40 | 100,0% | 0,94 | -0,70 |
| Norte | 12-18h | Vento (km/h) | 40/40 | 100,0% | 3,54 | -1,91 |
| Norte | 18-24h | Temperatura (°C) | 28/28 | 100,0% | 0,95 | -0,70 |
| Norte | 18-24h | Vento (km/h) | 28/28 | 100,0% | 3,71 | -2,24 |
| Norte | 24-42h | Temperatura (°C) | 16/16 | 100,0% | 0,78 | -0,63 |
| Norte | 24-42h | Vento (km/h) | 16/16 | 100,0% | 2,85 | -1,59 |
| Sudeste | 0-1h | Temperatura (°C) | 12/18 | 66,7% | 2,07 | -1,15 |
| Sudeste | 0-1h | Vento (km/h) | 12/18 | 66,7% | 4,88 | -4,67 |
| Sudeste | 1-6h | Temperatura (°C) | 47/66 | 71,2% | 2,14 | -1,29 |
| Sudeste | 1-6h | Vento (km/h) | 47/66 | 71,2% | 7,44 | -7,19 |
| Sudeste | 6-12h | Temperatura (°C) | 50/69 | 72,5% | 1,86 | -0,68 |
| Sudeste | 6-12h | Vento (km/h) | 50/69 | 72,5% | 7,19 | -6,91 |
| Sudeste | 12-18h | Temperatura (°C) | 40/60 | 66,7% | 1,71 | 0,60 |
| Sudeste | 12-18h | Vento (km/h) | 40/60 | 66,7% | 7,76 | -7,64 |
| Sudeste | 18-24h | Temperatura (°C) | 24/42 | 57,1% | 1,20 | 0,78 |
| Sudeste | 18-24h | Vento (km/h) | 24/42 | 57,1% | 6,00 | -5,45 |
| Sudeste | 24-42h | Temperatura (°C) | 14/24 | 58,3% | 0,96 | 0,38 |
| Sudeste | 24-42h | Vento (km/h) | 14/24 | 58,3% | 5,47 | -5,20 |
| Sul | 0-1h | Temperatura (°C) | 14/24 | 58,3% | 0,88 | -0,01 |
| Sul | 0-1h | Vento (km/h) | 14/24 | 58,3% | 6,41 | -2,12 |
| Sul | 1-6h | Temperatura (°C) | 53/88 | 60,2% | 1,10 | -0,07 |
| Sul | 1-6h | Vento (km/h) | 53/88 | 60,2% | 5,55 | -1,14 |
| Sul | 6-12h | Temperatura (°C) | 60/92 | 65,2% | 1,48 | -0,61 |
| Sul | 6-12h | Vento (km/h) | 60/92 | 65,2% | 6,45 | -0,54 |
| Sul | 12-18h | Temperatura (°C) | 51/80 | 63,7% | 1,56 | -0,47 |
| Sul | 12-18h | Vento (km/h) | 51/80 | 63,7% | 6,65 | -0,02 |
| Sul | 18-24h | Temperatura (°C) | 33/56 | 58,9% | 1,48 | -0,12 |
| Sul | 18-24h | Vento (km/h) | 33/56 | 58,9% | 7,46 | -0,38 |
| Sul | 24-42h | Temperatura (°C) | 19/32 | 59,4% | 1,56 | 0,26 |
| Sul | 24-42h | Vento (km/h) | 19/32 | 59,4% | 8,19 | -0,23 |

</details>

## NOAA-GHCNh · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | 5 | 0 | 0/5 | 0,0% | — | — | — |
| Norte | 1-6h | 21 | 0 | 0/21 | 0,0% | — | — | — |
| Norte | 6-12h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 12-18h | 19 | 0 | 0/19 | 0,0% | — | — | — |
| Norte | 18-24h | 13 | 0 | 0/13 | 0,0% | — | — | — |
| Norte | 24-42h | 7 | 0 | 0/7 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Norte | 0-1h | Precipitação (mm) | 0/5 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/21 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/19 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/13 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/7 | 0,0% | — | — |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 24-42h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 24-42h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>

## NOAA-GHCNh · stations.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 25 | 0 | 0/25 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 105 | 0 | 0/105 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 95 | 0 | 0/95 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 60 | 0 | 0/60 | 0,0% | — | — | — |
| Nordeste | 0-1h | 45 | 0 | 0/45 | 0,0% | — | — | — |
| Nordeste | 1-6h | 189 | 0 | 0/189 | 0,0% | — | — | — |
| Nordeste | 6-12h | 171 | 0 | 0/171 | 0,0% | — | — | — |
| Nordeste | 12-18h | 27 | 0 | 0/27 | 0,0% | — | — | — |
| Nordeste | 18-24h | 108 | 0 | 0/108 | 0,0% | — | — | — |
| Norte | 0-1h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Norte | 1-6h | 168 | 0 | 0/168 | 0,0% | — | — | — |
| Norte | 6-12h | 152 | 0 | 0/152 | 0,0% | — | — | — |
| Norte | 12-18h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Norte | 18-24h | 96 | 0 | 0/96 | 0,0% | — | — | — |
| Sudeste | 0-1h | 50 | 0 | 0/50 | 0,0% | — | — | — |
| Sudeste | 1-6h | 210 | 0 | 0/210 | 0,0% | — | — | — |
| Sudeste | 6-12h | 190 | 0 | 0/190 | 0,0% | — | — | — |
| Sudeste | 12-18h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sudeste | 18-24h | 120 | 0 | 0/120 | 0,0% | — | — | — |
| Sul | 0-1h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sul | 1-6h | 126 | 0 | 0/126 | 0,0% | — | — | — |
| Sul | 6-12h | 114 | 0 | 0/114 | 0,0% | — | — | — |
| Sul | 12-18h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Sul | 18-24h | 72 | 0 | 0/72 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/25 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/105 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/95 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/60 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/45 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/189 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/171 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/27 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/108 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/168 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/152 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/96 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/210 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/190 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/120 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/126 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/114 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/72 | 0,0% | — | — |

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
| Sul | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>
