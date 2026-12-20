# Tempo no Ponto · avaliação da previsão principal

Decisões desde 2026-11-20T02:22:35.724436+00:00 até 2026-12-20T02:22:35.724436+00:00 (corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos em locais públicos fixos.

[Métricas completas](latest.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PONTO.md)

## Cobertura por rede e painel

Cada grupo corresponde a uma região e uma faixa de antecedência nessa rede e painel. A tabela conta grupos com ao menos um par válido entre os grupos com oportunidades.

| Rede | Painel | Chance | Volume | Temperatura | Vento | Rajada |
|---|---|---:|---:|---:|---:|---:|
| CEMADEN | cemaden.csv | 25/25 | 25/25 | — | — | — |
| CEMADEN | extra.csv | 5/10 | 5/10 | — | — | — |
| INMET | points.csv | 0/25 | 0/25 | — | — | 0/25 |
| INMET | stations.csv | 25/25 | 25/25 | 20/20 | 20/20 | 25/25 |
| NOAA-AWC | points.csv | — | — | 25/25 | 25/25 | — |
| NOAA-GHCNh | points.csv | 0/5 | 0/5 | — | — | — |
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
| Centro-Oeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1316 | 6,88 | 21,25 |
| Centro-Oeste | 1-6h | 68 | 60 | 60/68 | 88,2% | 0,1892 | 6,27 | 20,03 |
| Centro-Oeste | 6-12h | 56 | 48 | 48/56 | 85,7% | 0,1591 | 7,77 | 11,52 |
| Centro-Oeste | 12-18h | 4 | 4 | 4/4 | 100,0% | 0,1713 | 39,00 | 39,00 |
| Centro-Oeste | 18-24h | 12 | 4 | 4/12 | 33,3% | 0,0894 | 26,75 | 26,75 |
| Nordeste | 0-1h | 46 | 46 | 46/46 | 100,0% | 0,2093 | 29,89 | 29,89 |
| Nordeste | 1-6h | 188 | 160 | 160/188 | 85,1% | 0,2790 | 39,77 | 39,77 |
| Nordeste | 6-12h | 146 | 118 | 118/146 | 80,8% | 0,2367 | 33,92 | 33,92 |
| Nordeste | 12-18h | 4 | 4 | 4/4 | 100,0% | 0,0176 | 10,25 | 10,25 |
| Nordeste | 18-24h | 12 | 4 | 4/12 | 33,3% | 0,0171 | 10,50 | 10,50 |
| Norte | 0-1h | 46 | 46 | 46/46 | 100,0% | 0,2015 | 31,17 | 31,17 |
| Norte | 1-6h | 188 | 159 | 159/188 | 84,6% | 0,2739 | 38,19 | 38,19 |
| Norte | 6-12h | 146 | 117 | 117/146 | 80,1% | 0,2821 | 42,41 | 42,41 |
| Norte | 12-18h | 4 | 4 | 4/4 | 100,0% | 0,0590 | 18,50 | 18,50 |
| Norte | 18-24h | 12 | 4 | 4/12 | 33,3% | 0,0169 | 8,75 | 8,75 |
| Sudeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1009 | 19,88 | 19,88 |
| Sudeste | 1-6h | 68 | 60 | 60/68 | 88,2% | 0,0997 | 11,92 | 12,75 |
| Sudeste | 6-12h | 56 | 48 | 48/56 | 85,7% | 0,1549 | 24,15 | 24,15 |
| Sudeste | 12-18h | 4 | 4 | 4/4 | 100,0% | 0,1581 | 9,75 | 34,25 |
| Sudeste | 18-24h | 12 | 4 | 4/12 | 33,3% | 0,0925 | 25,50 | 25,50 |
| Sul | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,4291 | 53,87 | 53,87 |
| Sul | 1-6h | 68 | 60 | 60/68 | 88,2% | 0,4510 | 44,68 | 50,05 |
| Sul | 6-12h | 56 | 48 | 48/56 | 85,7% | 0,5597 | 54,94 | 65,15 |
| Sul | 12-18h | 4 | 4 | 4/4 | 100,0% | 0,3517 | 58,50 | 58,50 |
| Sul | 18-24h | 12 | 4 | 4/12 | 33,3% | 0,2371 | 48,00 | 48,00 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,82 | -0,74 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 60/68 | 88,2% | 1,35 | -1,17 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 48/56 | 85,7% | 1,95 | -1,62 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 4/4 | 100,0% | 0,10 | 0,10 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 4/12 | 33,3% | 3,15 | 3,15 |
| Nordeste | 0-1h | Precipitação (mm) | 46/46 | 100,0% | 0,11 | 0,11 |
| Nordeste | 1-6h | Precipitação (mm) | 160/188 | 85,1% | 0,13 | 0,13 |
| Nordeste | 6-12h | Precipitação (mm) | 118/146 | 80,8% | 0,09 | 0,09 |
| Nordeste | 12-18h | Precipitação (mm) | 4/4 | 100,0% | 0,07 | 0,07 |
| Nordeste | 18-24h | Precipitação (mm) | 4/12 | 33,3% | 0,03 | 0,03 |
| Norte | 0-1h | Precipitação (mm) | 46/46 | 100,0% | 0,14 | 0,14 |
| Norte | 1-6h | Precipitação (mm) | 159/188 | 84,6% | 0,27 | 0,13 |
| Norte | 6-12h | Precipitação (mm) | 117/146 | 80,1% | 0,30 | 0,13 |
| Norte | 12-18h | Precipitação (mm) | 4/4 | 100,0% | 0,00 | 0,00 |
| Norte | 18-24h | Precipitação (mm) | 4/12 | 33,3% | 0,00 | 0,00 |
| Sudeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,41 | 0,41 |
| Sudeste | 1-6h | Precipitação (mm) | 60/68 | 88,2% | 0,43 | -0,30 |
| Sudeste | 6-12h | Precipitação (mm) | 48/56 | 85,7% | 0,36 | 0,22 |
| Sudeste | 12-18h | Precipitação (mm) | 4/4 | 100,0% | 0,05 | -0,05 |
| Sudeste | 18-24h | Precipitação (mm) | 4/12 | 33,3% | 0,00 | 0,00 |
| Sul | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,31 | 0,31 |
| Sul | 1-6h | Precipitação (mm) | 60/68 | 88,2% | 0,81 | 0,57 |
| Sul | 6-12h | Precipitação (mm) | 48/56 | 85,7% | 1,07 | 0,72 |
| Sul | 12-18h | Precipitação (mm) | 4/4 | 100,0% | 0,03 | 0,03 |
| Sul | 18-24h | Precipitação (mm) | 4/12 | 33,3% | 0,05 | 0,05 |

### Testes de alarme

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 16 | 1 | 2 | 1 | 12 | 50,0 | 66,7 |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 1 | 15 | 0,0 | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 60 | 5 | 14 | 5 | 36 | 50,0 | 73,7 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 60 | 0 | 0 | 4 | 56 | 0,0 | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 48 | 7 | 12 | 3 | 26 | 70,0 | 63,2 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 48 | 0 | 0 | 5 | 43 | 0,0 | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 4 | 0 | 3 | 0 | 1 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 4 | 0 | 2 | 0 | 2 | — | 100,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 4 | 0 | 1 | 0 | 3 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 46 | 1 | 17 | 0 | 28 | 100,0 | 94,4 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 160 | 1 | 85 | 0 | 74 | 100,0 | 98,8 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 160 | 0 | 0 | 0 | 160 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 118 | 1 | 51 | 0 | 66 | 100,0 | 98,1 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 118 | 0 | 0 | 0 | 118 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 4 | 0 | 0 | 0 | 4 | — | — |
| Nordeste | 12-18h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 4 | 0 | 0 | 0 | 4 | — | — |
| Nordeste | 18-24h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 46 | 0 | 19 | 0 | 27 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 159 | 4 | 82 | 1 | 72 | 80,0 | 95,3 |
| Norte | 1-6h | Volume ≥ 6 mm | 159 | 0 | 0 | 1 | 158 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 117 | 3 | 69 | 0 | 45 | 100,0 | 95,8 |
| Norte | 6-12h | Volume ≥ 6 mm | 117 | 0 | 1 | 1 | 115 | 0,0 | 100,0 |
| Norte | 12-18h | Chance ≥ 30% | 4 | 0 | 1 | 0 | 3 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 4 | 0 | 0 | 0 | 4 | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 0 | 5 | 0 | 11 | — | 100,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 60 | 5 | 13 | 0 | 42 | 100,0 | 72,2 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 60 | 1 | 0 | 0 | 59 | 100,0 | 0,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 48 | 3 | 18 | 0 | 27 | 100,0 | 85,7 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 48 | 0 | 0 | 0 | 48 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 4 | 1 | 2 | 0 | 1 | 100,0 | 66,7 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 4 | 0 | 2 | 0 | 2 | — | 100,0 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 16 | 0 | 11 | 0 | 5 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 60 | 6 | 37 | 3 | 14 | 66,7 | 86,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 60 | 0 | 0 | 0 | 60 | — | — |
| Sul | 6-12h | Chance ≥ 30% | 48 | 5 | 39 | 3 | 1 | 62,5 | 88,6 |
| Sul | 6-12h | Volume ≥ 6 mm | 48 | 0 | 0 | 0 | 48 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |

</details>

## CEMADEN · extra.csv · provisório

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,0579 | 2,63 | 5,12 |
| Centro-Oeste | 1-6h | 32 | 0 | 0/32 | 0,0% | — | — | — |
| Nordeste | 0-1h | 6 | 6 | 6/6 | 100,0% | 0,0286 | 9,67 | 9,67 |
| Nordeste | 1-6h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Norte | 0-1h | 6 | 5 | 5/6 | 83,3% | 0,0288 | 9,80 | 9,80 |
| Norte | 1-6h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Sudeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1067 | 3,94 | 20,94 |
| Sudeste | 1-6h | 32 | 0 | 0/32 | 0,0% | — | — | — |
| Sul | 0-1h | 16 | 14 | 14/16 | 87,5% | 0,1301 | 23,07 | 23,07 |
| Sul | 1-6h | 32 | 0 | 0/32 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | -0,04 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/32 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 6/6 | 100,0% | 0,02 | 0,02 |
| Nordeste | 1-6h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 5/6 | 83,3% | 0,00 | 0,00 |
| Norte | 1-6h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,37 | -0,36 |
| Sudeste | 1-6h | Precipitação (mm) | 0/32 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 14/16 | 87,5% | 0,11 | 0,02 |
| Sul | 1-6h | Precipitação (mm) | 0/32 | 0,0% | — | — |

### Testes de alarme

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 16 | 0 | 0 | 1 | 15 | 0,0 | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 6 | 0 | 1 | 0 | 5 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Chance ≥ 30% | 5 | 0 | 1 | 0 | 4 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 5 | 0 | 0 | 0 | 5 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 2 | 4 | 1 | 9 | 66,7 | 66,7 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Chance ≥ 30% | 14 | 1 | 7 | 0 | 6 | 100,0 | 87,5 |
| Sul | 0-1h | Volume ≥ 6 mm | 14 | 0 | 0 | 0 | 14 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>

## INMET · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 54 | 0 | 0/54 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 45 | 0 | 0/45 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 27 | 0 | 0/27 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 9 | 0 | 0/9 | 0,0% | — | — | — |
| Nordeste | 0-1h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Nordeste | 1-6h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Nordeste | 6-12h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Nordeste | 12-18h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Nordeste | 18-24h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Norte | 0-1h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Norte | 1-6h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Norte | 6-12h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Norte | 12-18h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Norte | 18-24h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Sudeste | 0-1h | 4 | 0 | 0/4 | 0,0% | — | — | — |
| Sudeste | 1-6h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Sudeste | 6-12h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Sudeste | 12-18h | 9 | 0 | 0/9 | 0,0% | — | — | — |
| Sudeste | 18-24h | 3 | 0 | 0/3 | 0,0% | — | — | — |
| Sul | 0-1h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Sul | 1-6h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Sul | 6-12h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sul | 12-18h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Sul | 18-24h | 6 | 0 | 0/6 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Rajada (km/h) | 0/54 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Rajada (km/h) | 0/45 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/45 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Rajada (km/h) | 0/27 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/27 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 0/9 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/9 | 0,0% | — | — |
| Nordeste | 0-1h | Rajada (km/h) | 0/8 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Nordeste | 1-6h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Nordeste | 6-12h | Rajada (km/h) | 0/30 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Nordeste | 12-18h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 0/6 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Norte | 0-1h | Rajada (km/h) | 0/8 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Norte | 1-6h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Norte | 6-12h | Rajada (km/h) | 0/30 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Norte | 12-18h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 0/6 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Sudeste | 0-1h | Rajada (km/h) | 0/4 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/4 | 0,0% | — | — |
| Sudeste | 1-6h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Sudeste | 6-12h | Rajada (km/h) | 0/15 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Sudeste | 12-18h | Rajada (km/h) | 0/9 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/9 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 0/3 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/3 | 0,0% | — | — |
| Sul | 0-1h | Rajada (km/h) | 0/8 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Sul | 1-6h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Sul | 6-12h | Rajada (km/h) | 0/30 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sul | 12-18h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 0/6 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/6 | 0,0% | — | — |

### Testes de alarme

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 6-12h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>

## INMET · stations.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 40 | 10 | 10/40 | 25,0% | 0,0263 | 12,60 | 12,60 |
| Centro-Oeste | 1-6h | 170 | 80 | 80/170 | 47,1% | 0,1402 | 10,11 | 14,24 |
| Centro-Oeste | 6-12h | 140 | 70 | 70/140 | 50,0% | 0,1233 | 12,11 | 13,31 |
| Centro-Oeste | 12-18h | 10 | 10 | 10/10 | 100,0% | 0,1015 | 29,00 | 29,00 |
| Centro-Oeste | 18-24h | 30 | 20 | 20/30 | 66,7% | 0,0351 | 14,75 | 14,75 |
| Nordeste | 0-1h | 40 | 9 | 9/40 | 22,5% | 0,0132 | 7,11 | 7,11 |
| Nordeste | 1-6h | 170 | 70 | 70/170 | 41,2% | 0,1050 | 20,71 | 20,71 |
| Nordeste | 6-12h | 140 | 61 | 61/140 | 43,6% | 0,1001 | 20,46 | 20,46 |
| Nordeste | 12-18h | 10 | 9 | 9/10 | 90,0% | 0,0797 | 19,22 | 19,22 |
| Nordeste | 18-24h | 30 | 18 | 18/30 | 60,0% | 0,0511 | 13,00 | 13,00 |
| Norte | 0-1h | 40 | 8 | 8/40 | 20,0% | 0,2107 | 12,62 | 27,62 |
| Norte | 1-6h | 170 | 64 | 64/170 | 37,6% | 0,3536 | 36,69 | 44,94 |
| Norte | 6-12h | 140 | 56 | 56/140 | 40,0% | 0,2817 | 32,52 | 38,70 |
| Norte | 12-18h | 10 | 8 | 8/10 | 80,0% | 0,0905 | 26,88 | 26,88 |
| Norte | 18-24h | 30 | 16 | 16/30 | 53,3% | 0,1433 | -0,19 | 22,06 |
| Sudeste | 0-1h | 40 | 10 | 10/40 | 25,0% | 0,1741 | 7,70 | 32,30 |
| Sudeste | 1-6h | 170 | 80 | 80/170 | 47,1% | 0,1198 | 15,39 | 16,16 |
| Sudeste | 6-12h | 140 | 71 | 71/140 | 50,7% | 0,1681 | 16,76 | 19,92 |
| Sudeste | 12-18h | 10 | 10 | 10/10 | 100,0% | 0,2435 | 11,30 | 26,90 |
| Sudeste | 18-24h | 30 | 20 | 20/30 | 66,7% | 0,1565 | 16,65 | 26,95 |
| Sul | 0-1h | 40 | 18 | 18/40 | 45,0% | 0,3905 | 54,89 | 54,89 |
| Sul | 1-6h | 170 | 106 | 106/170 | 62,4% | 0,5228 | 48,47 | 52,13 |
| Sul | 6-12h | 140 | 92 | 92/140 | 65,7% | 0,5396 | 55,04 | 58,11 |
| Sul | 12-18h | 10 | 10 | 10/10 | 100,0% | 0,2889 | 35,60 | 35,60 |
| Sul | 18-24h | 30 | 20 | 20/30 | 66,7% | 0,1837 | 32,25 | 32,25 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 13/40 | 32,5% | 6,37 | 1,99 |
| Centro-Oeste | 0-1h | Precipitação (mm) | 10/40 | 25,0% | 0,03 | 0,03 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 31/40 | 77,5% | 1,26 | 0,15 |
| Centro-Oeste | 0-1h | Vento · 10 min (km/h) | 31/40 | 77,5% | 4,57 | 2,92 |
| Centro-Oeste | 1-6h | Rajada (km/h) | 88/170 | 51,8% | 7,69 | 1,38 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/170 | 47,1% | 0,50 | -0,45 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 89/180 | 49,4% | 1,99 | 0,12 |
| Centro-Oeste | 1-6h | Vento · 10 min (km/h) | 89/180 | 49,4% | 3,93 | 1,46 |
| Centro-Oeste | 6-12h | Rajada (km/h) | 76/140 | 54,3% | 8,15 | 1,27 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 70/140 | 50,0% | 0,69 | -0,40 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 87/160 | 54,4% | 2,58 | 0,33 |
| Centro-Oeste | 6-12h | Vento · 10 min (km/h) | 87/160 | 54,4% | 3,71 | 1,23 |
| Centro-Oeste | 12-18h | Rajada (km/h) | 10/10 | 100,0% | 7,13 | -3,88 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 10/10 | 100,0% | 0,01 | 0,01 |
| Centro-Oeste | 18-24h | Rajada (km/h) | 20/30 | 66,7% | 5,05 | 1,06 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 20/30 | 66,7% | 0,13 | 0,13 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 30/40 | 75,0% | 2,07 | 0,83 |
| Centro-Oeste | 18-24h | Vento · 10 min (km/h) | 30/40 | 75,0% | 4,23 | 2,35 |
| Nordeste | 0-1h | Rajada (km/h) | 10/40 | 25,0% | 6,45 | 2,25 |
| Nordeste | 0-1h | Precipitação (mm) | 9/40 | 22,5% | 0,07 | 0,07 |
| Nordeste | 0-1h | Temperatura (°C) | 30/40 | 75,0% | 1,25 | -0,13 |
| Nordeste | 0-1h | Vento · 10 min (km/h) | 30/40 | 75,0% | 5,45 | 3,90 |
| Nordeste | 1-6h | Rajada (km/h) | 78/170 | 45,9% | 7,46 | 5,14 |
| Nordeste | 1-6h | Precipitação (mm) | 70/170 | 41,2% | 0,09 | 0,09 |
| Nordeste | 1-6h | Temperatura (°C) | 78/180 | 43,3% | 1,33 | -0,15 |
| Nordeste | 1-6h | Vento · 10 min (km/h) | 78/180 | 43,3% | 5,30 | 3,24 |
| Nordeste | 6-12h | Rajada (km/h) | 68/140 | 48,6% | 7,63 | 6,39 |
| Nordeste | 6-12h | Precipitação (mm) | 61/140 | 43,6% | 0,08 | 0,08 |
| Nordeste | 6-12h | Temperatura (°C) | 78/160 | 48,8% | 1,50 | -0,12 |
| Nordeste | 6-12h | Vento · 10 min (km/h) | 78/160 | 48,8% | 5,23 | 3,93 |
| Nordeste | 12-18h | Rajada (km/h) | 10/10 | 100,0% | 5,97 | 4,96 |
| Nordeste | 12-18h | Precipitação (mm) | 9/10 | 90,0% | 0,07 | 0,07 |
| Nordeste | 18-24h | Rajada (km/h) | 20/30 | 66,7% | 7,70 | 3,05 |
| Nordeste | 18-24h | Precipitação (mm) | 18/30 | 60,0% | 0,04 | 0,04 |
| Nordeste | 18-24h | Temperatura (°C) | 30/40 | 75,0% | 1,86 | -0,22 |
| Nordeste | 18-24h | Vento · 10 min (km/h) | 30/40 | 75,0% | 5,13 | 3,64 |
| Norte | 0-1h | Rajada (km/h) | 14/40 | 35,0% | 6,11 | 2,88 |
| Norte | 0-1h | Precipitação (mm) | 8/40 | 20,0% | 0,43 | 0,13 |
| Norte | 0-1h | Temperatura (°C) | 32/40 | 80,0% | 1,53 | -1,25 |
| Norte | 0-1h | Vento · 10 min (km/h) | 32/40 | 80,0% | 3,95 | 2,19 |
| Norte | 1-6h | Rajada (km/h) | 93/170 | 54,7% | 8,07 | 5,19 |
| Norte | 1-6h | Precipitação (mm) | 64/170 | 37,6% | 0,25 | 0,07 |
| Norte | 1-6h | Temperatura (°C) | 91/180 | 50,6% | 1,54 | -0,96 |
| Norte | 1-6h | Vento · 10 min (km/h) | 91/180 | 50,6% | 4,21 | 2,70 |
| Norte | 6-12h | Rajada (km/h) | 79/140 | 56,4% | 8,42 | 5,39 |
| Norte | 6-12h | Precipitação (mm) | 56/140 | 40,0% | 0,31 | 0,19 |
| Norte | 6-12h | Temperatura (°C) | 90/160 | 56,2% | 1,96 | -1,41 |
| Norte | 6-12h | Vento · 10 min (km/h) | 90/160 | 56,2% | 4,55 | 2,37 |
| Norte | 12-18h | Rajada (km/h) | 9/10 | 90,0% | 6,88 | 5,36 |
| Norte | 12-18h | Precipitação (mm) | 8/10 | 80,0% | 0,00 | 0,00 |
| Norte | 18-24h | Rajada (km/h) | 18/30 | 60,0% | 4,84 | 2,67 |
| Norte | 18-24h | Precipitação (mm) | 16/30 | 53,3% | 0,21 | -0,19 |
| Norte | 18-24h | Temperatura (°C) | 27/40 | 67,5% | 1,28 | -1,17 |
| Norte | 18-24h | Vento · 10 min (km/h) | 27/40 | 67,5% | 3,57 | 2,76 |
| Sudeste | 0-1h | Rajada (km/h) | 10/40 | 25,0% | 14,54 | -3,66 |
| Sudeste | 0-1h | Precipitação (mm) | 10/40 | 25,0% | 0,18 | -0,10 |
| Sudeste | 0-1h | Temperatura (°C) | 32/40 | 80,0% | 0,88 | -0,13 |
| Sudeste | 0-1h | Vento · 10 min (km/h) | 32/40 | 80,0% | 3,65 | 0,83 |
| Sudeste | 1-6h | Rajada (km/h) | 81/170 | 47,6% | 8,30 | 2,23 |
| Sudeste | 1-6h | Precipitação (mm) | 80/170 | 47,1% | 0,42 | 0,05 |
| Sudeste | 1-6h | Temperatura (°C) | 79/180 | 43,9% | 1,51 | -0,38 |
| Sudeste | 1-6h | Vento · 10 min (km/h) | 79/180 | 43,9% | 3,96 | 0,72 |
| Sudeste | 6-12h | Rajada (km/h) | 72/140 | 51,4% | 10,61 | 1,28 |
| Sudeste | 6-12h | Precipitação (mm) | 71/140 | 50,7% | 0,57 | 0,20 |
| Sudeste | 6-12h | Temperatura (°C) | 82/160 | 51,2% | 1,80 | -0,24 |
| Sudeste | 6-12h | Vento · 10 min (km/h) | 82/160 | 51,2% | 4,72 | 1,03 |
| Sudeste | 12-18h | Rajada (km/h) | 10/10 | 100,0% | 11,62 | -1,17 |
| Sudeste | 12-18h | Precipitação (mm) | 10/10 | 100,0% | 0,21 | 0,13 |
| Sudeste | 18-24h | Rajada (km/h) | 20/30 | 66,7% | 12,75 | 0,72 |
| Sudeste | 18-24h | Precipitação (mm) | 20/30 | 66,7% | 0,26 | -0,03 |
| Sudeste | 18-24h | Temperatura (°C) | 30/40 | 75,0% | 1,24 | 0,48 |
| Sudeste | 18-24h | Vento · 10 min (km/h) | 30/40 | 75,0% | 4,68 | 1,07 |
| Sul | 0-1h | Rajada (km/h) | 18/40 | 45,0% | 7,16 | 5,68 |
| Sul | 0-1h | Precipitação (mm) | 18/40 | 45,0% | 0,31 | 0,31 |
| Sul | 0-1h | Temperatura (°C) | 36/40 | 90,0% | 1,08 | -0,04 |
| Sul | 0-1h | Vento · 10 min (km/h) | 36/40 | 90,0% | 6,30 | 3,79 |
| Sul | 1-6h | Rajada (km/h) | 106/170 | 62,4% | 11,94 | 8,60 |
| Sul | 1-6h | Precipitação (mm) | 106/170 | 62,4% | 2,16 | 1,20 |
| Sul | 1-6h | Temperatura (°C) | 104/180 | 57,8% | 1,21 | -0,01 |
| Sul | 1-6h | Vento · 10 min (km/h) | 103/180 | 57,2% | 6,23 | 4,20 |
| Sul | 6-12h | Rajada (km/h) | 92/140 | 65,7% | 13,34 | 10,24 |
| Sul | 6-12h | Precipitação (mm) | 92/140 | 65,7% | 1,52 | 0,46 |
| Sul | 6-12h | Temperatura (°C) | 106/160 | 66,2% | 1,36 | -0,31 |
| Sul | 6-12h | Vento · 10 min (km/h) | 105/160 | 65,6% | 7,47 | 5,50 |
| Sul | 12-18h | Rajada (km/h) | 10/10 | 100,0% | 10,44 | 6,68 |
| Sul | 12-18h | Precipitação (mm) | 10/10 | 100,0% | 0,60 | -0,46 |
| Sul | 18-24h | Rajada (km/h) | 20/30 | 66,7% | 7,54 | 6,52 |
| Sul | 18-24h | Precipitação (mm) | 20/30 | 66,7% | 0,06 | 0,04 |
| Sul | 18-24h | Temperatura (°C) | 30/40 | 75,0% | 0,89 | 0,19 |
| Sul | 18-24h | Vento · 10 min (km/h) | 30/40 | 75,0% | 4,95 | 4,33 |

### Testes de alarme

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 13 | 0 | 0 | 0 | 13 | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 88 | 0 | 3 | 4 | 81 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 80 | 2 | 19 | 5 | 54 | 28,6 | 90,5 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 2 | 78 | 0,0 | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 76 | 0 | 1 | 4 | 71 | 0,0 | 100,0 |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 70 | 5 | 19 | 2 | 44 | 71,4 | 79,2 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 70 | 0 | 0 | 2 | 68 | 0,0 | — |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 10 | 0 | 4 | 0 | 6 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 20 | 0 | 4 | 0 | 16 | — | 100,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 9 | 0 | 0 | 0 | 9 | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 9 | 0 | 0 | 0 | 9 | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 78 | 0 | 5 | 0 | 73 | — | 100,0 |
| Nordeste | 1-6h | Chance ≥ 30% | 70 | 0 | 22 | 0 | 48 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 70 | 0 | 0 | 0 | 70 | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 68 | 0 | 6 | 1 | 61 | 0,0 | 100,0 |
| Nordeste | 6-12h | Chance ≥ 30% | 61 | 0 | 17 | 0 | 44 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 61 | 0 | 0 | 0 | 61 | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 10 | 0 | 1 | 1 | 8 | 0,0 | 100,0 |
| Nordeste | 12-18h | Chance ≥ 30% | 9 | 0 | 2 | 0 | 7 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 9 | 0 | 0 | 0 | 9 | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 0 | 19 | — | 100,0 |
| Nordeste | 18-24h | Chance ≥ 30% | 18 | 0 | 2 | 0 | 16 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 14 | 0 | 0 | 0 | 14 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 8 | 0 | 3 | 1 | 4 | 0,0 | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 8 | 0 | 0 | 0 | 8 | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 93 | 0 | 0 | 1 | 92 | 0,0 | — |
| Norte | 1-6h | Chance ≥ 30% | 64 | 3 | 37 | 3 | 21 | 50,0 | 92,5 |
| Norte | 1-6h | Volume ≥ 6 mm | 64 | 0 | 0 | 0 | 64 | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 79 | 0 | 0 | 1 | 78 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 56 | 1 | 32 | 3 | 20 | 25,0 | 97,0 |
| Norte | 6-12h | Volume ≥ 6 mm | 56 | 0 | 0 | 0 | 56 | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 9 | 0 | 0 | 0 | 9 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 8 | 0 | 5 | 0 | 3 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 8 | 0 | 0 | 0 | 8 | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 18 | 0 | 0 | 0 | 18 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 16 | 0 | 2 | 2 | 12 | 0,0 | 100,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 1 | 9 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 10 | 1 | 3 | 1 | 5 | 50,0 | 75,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 81 | 0 | 3 | 4 | 74 | 0,0 | 100,0 |
| Sudeste | 1-6h | Chance ≥ 30% | 80 | 10 | 20 | 0 | 50 | 100,0 | 66,7 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 1 | 79 | 0,0 | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 72 | 0 | 4 | 4 | 64 | 0,0 | 100,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 71 | 9 | 23 | 2 | 37 | 81,8 | 71,9 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 71 | 0 | 2 | 1 | 68 | 0,0 | 100,0 |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 10 | 2 | 4 | 1 | 3 | 66,7 | 66,7 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 1 | 19 | 0,0 | — |
| Sudeste | 18-24h | Chance ≥ 30% | 20 | 2 | 10 | 1 | 7 | 66,7 | 83,3 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 18 | 0 | 0 | 0 | 18 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 18 | 0 | 14 | 0 | 4 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 106 | 1 | 5 | 2 | 98 | 33,3 | 83,3 |
| Sul | 1-6h | Chance ≥ 30% | 106 | 22 | 70 | 3 | 11 | 88,0 | 76,1 |
| Sul | 1-6h | Volume ≥ 6 mm | 106 | 1 | 8 | 2 | 95 | 33,3 | 88,9 |
| Sul | 6-12h | Rajada ≥ 45 km/h | 92 | 1 | 8 | 2 | 81 | 33,3 | 88,9 |
| Sul | 6-12h | Chance ≥ 30% | 92 | 12 | 68 | 2 | 10 | 85,7 | 85,0 |
| Sul | 6-12h | Volume ≥ 6 mm | 92 | 0 | 2 | 2 | 88 | 0,0 | 100,0 |
| Sul | 12-18h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 10 | 2 | 7 | 0 | 1 | 100,0 | 77,8 |
| Sul | 12-18h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Sul | 18-24h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 20 | 0 | 13 | 1 | 6 | 0,0 | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |

</details>

## NOAA-AWC · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Temperatura (°C) | 12/12 | 100,0% | 1,14 | -0,39 |
| Centro-Oeste | 0-1h | Vento (km/h) | 12/12 | 100,0% | 4,23 | -2,19 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 56/57 | 98,2% | 1,69 | -0,50 |
| Centro-Oeste | 1-6h | Vento (km/h) | 56/57 | 98,2% | 4,02 | -3,04 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 47/48 | 97,9% | 1,68 | -0,74 |
| Centro-Oeste | 6-12h | Vento (km/h) | 47/48 | 97,9% | 3,88 | -1,65 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 29/30 | 96,7% | 2,30 | -0,82 |
| Centro-Oeste | 12-18h | Vento (km/h) | 29/30 | 96,7% | 3,86 | -1,14 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 12/12 | 100,0% | 1,47 | -0,21 |
| Centro-Oeste | 18-24h | Vento (km/h) | 12/12 | 100,0% | 2,53 | 0,08 |
| Nordeste | 0-1h | Temperatura (°C) | 8/16 | 50,0% | 1,55 | -1,55 |
| Nordeste | 0-1h | Vento (km/h) | 8/16 | 50,0% | 4,68 | -4,65 |
| Nordeste | 1-6h | Temperatura (°C) | 38/76 | 50,0% | 1,30 | -1,24 |
| Nordeste | 1-6h | Vento (km/h) | 38/76 | 50,0% | 4,85 | -3,58 |
| Nordeste | 6-12h | Temperatura (°C) | 32/64 | 50,0% | 1,11 | -1,07 |
| Nordeste | 6-12h | Vento (km/h) | 32/64 | 50,0% | 4,03 | -3,26 |
| Nordeste | 12-18h | Temperatura (°C) | 20/40 | 50,0% | 0,83 | -0,83 |
| Nordeste | 12-18h | Vento (km/h) | 20/40 | 50,0% | 2,47 | -1,11 |
| Nordeste | 18-24h | Temperatura (°C) | 8/16 | 50,0% | 0,79 | -0,76 |
| Nordeste | 18-24h | Vento (km/h) | 8/16 | 50,0% | 2,06 | 0,54 |
| Norte | 0-1h | Temperatura (°C) | 8/8 | 100,0% | 1,54 | -1,41 |
| Norte | 0-1h | Vento (km/h) | 8/8 | 100,0% | 6,78 | -0,37 |
| Norte | 1-6h | Temperatura (°C) | 38/38 | 100,0% | 1,01 | -0,48 |
| Norte | 1-6h | Vento (km/h) | 38/38 | 100,0% | 4,06 | -2,67 |
| Norte | 6-12h | Temperatura (°C) | 32/32 | 100,0% | 1,43 | -0,96 |
| Norte | 6-12h | Vento (km/h) | 32/32 | 100,0% | 4,80 | -3,48 |
| Norte | 12-18h | Temperatura (°C) | 20/20 | 100,0% | 1,23 | -0,89 |
| Norte | 12-18h | Vento (km/h) | 20/20 | 100,0% | 4,01 | -2,41 |
| Norte | 18-24h | Temperatura (°C) | 8/8 | 100,0% | 1,40 | -1,40 |
| Norte | 18-24h | Vento (km/h) | 8/8 | 100,0% | 4,03 | -4,01 |
| Sudeste | 0-1h | Temperatura (°C) | 8/12 | 66,7% | 2,64 | -1,26 |
| Sudeste | 0-1h | Vento (km/h) | 8/12 | 66,7% | 4,41 | -4,09 |
| Sudeste | 1-6h | Temperatura (°C) | 44/57 | 77,2% | 2,23 | -1,40 |
| Sudeste | 1-6h | Vento (km/h) | 44/57 | 77,2% | 7,43 | -7,16 |
| Sudeste | 6-12h | Temperatura (°C) | 42/48 | 87,5% | 2,08 | -0,93 |
| Sudeste | 6-12h | Vento (km/h) | 42/48 | 87,5% | 7,68 | -7,34 |
| Sudeste | 12-18h | Temperatura (°C) | 24/30 | 80,0% | 2,23 | 0,39 |
| Sudeste | 12-18h | Vento (km/h) | 24/30 | 80,0% | 9,15 | -8,95 |
| Sudeste | 18-24h | Temperatura (°C) | 8/12 | 66,7% | 1,70 | 1,70 |
| Sudeste | 18-24h | Vento (km/h) | 8/12 | 66,7% | 6,70 | -5,64 |
| Sul | 0-1h | Temperatura (°C) | 11/16 | 68,8% | 0,99 | 0,12 |
| Sul | 0-1h | Vento (km/h) | 11/16 | 68,8% | 5,93 | -2,08 |
| Sul | 1-6h | Temperatura (°C) | 51/76 | 67,1% | 1,10 | -0,06 |
| Sul | 1-6h | Vento (km/h) | 51/76 | 67,1% | 5,50 | -1,05 |
| Sul | 6-12h | Temperatura (°C) | 46/64 | 71,9% | 1,53 | -0,77 |
| Sul | 6-12h | Vento (km/h) | 46/64 | 71,9% | 6,65 | -0,72 |
| Sul | 12-18h | Temperatura (°C) | 28/40 | 70,0% | 1,40 | -0,80 |
| Sul | 12-18h | Vento (km/h) | 28/40 | 70,0% | 6,04 | -0,44 |
| Sul | 18-24h | Temperatura (°C) | 10/16 | 62,5% | 1,06 | -0,56 |
| Sul | 18-24h | Vento (km/h) | 10/16 | 62,5% | 7,90 | -0,86 |

</details>

## NOAA-GHCNh · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | 4 | 0 | 0/4 | 0,0% | — | — | — |
| Norte | 1-6h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Norte | 6-12h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Norte | 12-18h | 9 | 0 | 0/9 | 0,0% | — | — | — |
| Norte | 18-24h | 3 | 0 | 0/3 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Norte | 0-1h | Precipitação (mm) | 0/4 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/9 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/3 | 0,0% | — | — |

### Testes de alarme

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>

## NOAA-GHCNh · stations.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 20 | 0 | 0/20 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 85 | 0 | 0/85 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 70 | 0 | 0/70 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 5 | 0 | 0/5 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Nordeste | 0-1h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Nordeste | 1-6h | 153 | 0 | 0/153 | 0,0% | — | — | — |
| Nordeste | 6-12h | 126 | 0 | 0/126 | 0,0% | — | — | — |
| Nordeste | 12-18h | 9 | 0 | 0/9 | 0,0% | — | — | — |
| Nordeste | 18-24h | 27 | 0 | 0/27 | 0,0% | — | — | — |
| Norte | 0-1h | 32 | 0 | 0/32 | 0,0% | — | — | — |
| Norte | 1-6h | 136 | 0 | 0/136 | 0,0% | — | — | — |
| Norte | 6-12h | 112 | 0 | 0/112 | 0,0% | — | — | — |
| Norte | 12-18h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Norte | 18-24h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Sudeste | 0-1h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Sudeste | 1-6h | 170 | 0 | 0/170 | 0,0% | — | — | — |
| Sudeste | 6-12h | 140 | 0 | 0/140 | 0,0% | — | — | — |
| Sudeste | 12-18h | 10 | 0 | 0/10 | 0,0% | — | — | — |
| Sudeste | 18-24h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sul | 0-1h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Sul | 1-6h | 102 | 0 | 0/102 | 0,0% | — | — | — |
| Sul | 6-12h | 84 | 0 | 0/84 | 0,0% | — | — | — |
| Sul | 12-18h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Sul | 18-24h | 18 | 0 | 0/18 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/20 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/85 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/70 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/5 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/153 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/126 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/9 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/27 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/32 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/136 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/112 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/170 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/140 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/10 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/102 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/84 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/18 | 0,0% | — | — |

### Testes de alarme

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 6-12h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 6-12h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 12-18h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>
