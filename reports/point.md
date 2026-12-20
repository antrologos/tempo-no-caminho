# Tempo no Ponto · avaliação da previsão principal

Decisões desde 2026-11-20T11:11:12.599346+00:00 até 2026-12-20T11:11:12.599346+00:00 (corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos em locais públicos fixos.

[Métricas completas](latest.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PONTO.md)

## Cobertura por rede e painel

Cada grupo corresponde a uma região e uma faixa de antecedência nessa rede e painel. A tabela conta grupos com ao menos um par válido entre os grupos com oportunidades.

| Rede | Painel | Chance | Volume | Temperatura | Vento | Rajada |
|---|---|---:|---:|---:|---:|---:|
| CEMADEN | cemaden.csv | 25/25 | 25/25 | — | — | — |
| CEMADEN | extra.csv | 15/15 | 15/15 | — | — | — |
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
| Centro-Oeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,1455 | 6,65 | 13,88 |
| Centro-Oeste | 6-12h | 80 | 76 | 76/80 | 95,0% | 0,1069 | 7,78 | 9,93 |
| Centro-Oeste | 12-18h | 12 | 8 | 8/12 | 66,7% | 0,0921 | 23,38 | 23,38 |
| Centro-Oeste | 18-24h | 44 | 40 | 40/44 | 90,9% | 0,0232 | 9,82 | 9,83 |
| Nordeste | 0-1h | 60 | 46 | 46/60 | 76,7% | 0,2093 | 29,89 | 29,89 |
| Nordeste | 1-6h | 230 | 230 | 230/230 | 100,0% | 0,2049 | 31,45 | 31,45 |
| Nordeste | 6-12h | 230 | 216 | 216/230 | 93,9% | 0,1436 | 23,88 | 23,88 |
| Nordeste | 12-18h | 32 | 18 | 18/32 | 56,2% | 0,0535 | 15,44 | 15,44 |
| Nordeste | 18-24h | 104 | 90 | 90/104 | 86,5% | 0,0589 | 16,77 | 16,77 |
| Norte | 0-1h | 60 | 46 | 46/60 | 76,7% | 0,2015 | 31,17 | 31,17 |
| Norte | 1-6h | 230 | 229 | 229/230 | 99,6% | 0,2145 | 31,66 | 31,66 |
| Norte | 6-12h | 230 | 215 | 215/230 | 93,5% | 0,1874 | 29,81 | 29,81 |
| Norte | 12-18h | 32 | 18 | 18/32 | 56,2% | 0,0830 | 12,78 | 14,33 |
| Norte | 18-24h | 104 | 90 | 90/104 | 86,5% | 0,0734 | 11,60 | 11,60 |
| Sudeste | 0-1h | 20 | 16 | 16/20 | 80,0% | 0,1009 | 19,88 | 19,88 |
| Sudeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,1026 | 10,19 | 12,09 |
| Sudeste | 6-12h | 80 | 76 | 76/80 | 95,0% | 0,1272 | 16,36 | 19,14 |
| Sudeste | 12-18h | 12 | 8 | 8/12 | 66,7% | 0,1755 | -4,12 | 26,88 |
| Sudeste | 18-24h | 44 | 40 | 40/44 | 90,9% | 0,0783 | 1,98 | 4,72 |
| Sul | 0-1h | 20 | 16 | 16/20 | 80,0% | 0,4291 | 53,87 | 53,87 |
| Sul | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,3538 | 38,61 | 39,26 |
| Sul | 6-12h | 80 | 76 | 76/80 | 95,0% | 0,3699 | 40,46 | 42,30 |
| Sul | 12-18h | 12 | 8 | 8/12 | 66,7% | 0,1815 | 33,62 | 33,62 |
| Sul | 18-24h | 44 | 40 | 40/44 | 90,9% | 0,0480 | 14,92 | 14,92 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/20 | 80,0% | 0,82 | -0,74 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 1,01 | -0,88 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 76/80 | 95,0% | 1,49 | -0,77 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 8/12 | 66,7% | 0,05 | 0,05 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 40/44 | 90,9% | 0,51 | 0,51 |
| Nordeste | 0-1h | Precipitação (mm) | 46/60 | 76,7% | 0,11 | 0,11 |
| Nordeste | 1-6h | Precipitação (mm) | 230/230 | 100,0% | 0,11 | 0,11 |
| Nordeste | 6-12h | Precipitação (mm) | 216/230 | 93,9% | 0,07 | 0,06 |
| Nordeste | 12-18h | Precipitação (mm) | 18/32 | 56,2% | 0,12 | 0,12 |
| Nordeste | 18-24h | Precipitação (mm) | 90/104 | 86,5% | 0,10 | 0,10 |
| Norte | 0-1h | Precipitação (mm) | 46/60 | 76,7% | 0,14 | 0,14 |
| Norte | 1-6h | Precipitação (mm) | 229/230 | 99,6% | 0,25 | 0,12 |
| Norte | 6-12h | Precipitação (mm) | 215/230 | 93,5% | 0,35 | 0,06 |
| Norte | 12-18h | Precipitação (mm) | 18/32 | 56,2% | 0,43 | 0,12 |
| Norte | 18-24h | Precipitação (mm) | 90/104 | 86,5% | 0,42 | -0,12 |
| Sudeste | 0-1h | Precipitação (mm) | 16/20 | 80,0% | 0,41 | 0,41 |
| Sudeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,46 | -0,24 |
| Sudeste | 6-12h | Precipitação (mm) | 76/80 | 95,0% | 0,31 | 0,06 |
| Sudeste | 12-18h | Precipitação (mm) | 8/12 | 66,7% | 0,12 | -0,07 |
| Sudeste | 18-24h | Precipitação (mm) | 40/44 | 90,9% | 0,16 | -0,16 |
| Sul | 0-1h | Precipitação (mm) | 16/20 | 80,0% | 0,31 | 0,31 |
| Sul | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,62 | 0,44 |
| Sul | 6-12h | Precipitação (mm) | 76/80 | 95,0% | 0,68 | 0,46 |
| Sul | 12-18h | Precipitação (mm) | 8/12 | 66,7% | 0,01 | 0,01 |
| Sul | 18-24h | Precipitação (mm) | 40/44 | 90,9% | 0,01 | 0,01 |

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
| Centro-Oeste | 6-12h | Chance ≥ 30% | 76 | 7 | 12 | 3 | 54 | 70,0 | 63,2 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 3 | 2 | 1 | 0 | 0 | 100,0 | 33,3 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 76 | 0 | 1 | 5 | 70 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 8 | 0 | 3 | 0 | 5 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 8 | 0 | 0 | 0 | 8 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 40 | 0 | 4 | 0 | 36 | — | 100,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 40 | 0 | 1 | 0 | 39 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 46 | 1 | 17 | 0 | 28 | 100,0 | 94,4 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 230 | 1 | 95 | 0 | 134 | 100,0 | 99,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 16 | 0 | 16 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 230 | 0 | 0 | 0 | 230 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 216 | 1 | 60 | 0 | 155 | 100,0 | 98,4 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 216 | 0 | 0 | 0 | 216 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 18 | 0 | 2 | 0 | 16 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 90 | 0 | 17 | 0 | 73 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 90 | 0 | 0 | 0 | 90 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 46 | 0 | 19 | 0 | 27 | — | 100,0 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 229 | 6 | 95 | 1 | 127 | 85,7 | 94,1 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 26 | 1 | 25 | 0 | 0 | 100,0 | 96,2 |
| Norte | 1-6h | Volume ≥ 6 mm | 229 | 0 | 1 | 1 | 227 | 0,0 | 100,0 |
| Norte | 6-12h | Chance ≥ 30% | 215 | 7 | 86 | 0 | 122 | 100,0 | 92,5 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 19 | 1 | 18 | 0 | 0 | 100,0 | 94,7 |
| Norte | 6-12h | Volume ≥ 6 mm | 215 | 0 | 2 | 4 | 209 | 0,0 | 100,0 |
| Norte | 12-18h | Chance ≥ 30% | 18 | 1 | 3 | 0 | 14 | 100,0 | 75,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 90 | 5 | 19 | 0 | 66 | 100,0 | 79,2 |
| Norte | 18-24h | Volume ≥ 6 mm | 90 | 0 | 0 | 3 | 87 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 0 | 5 | 0 | 11 | — | 100,0 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 80 | 5 | 15 | 2 | 58 | 71,4 | 75,0 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 7 | 2 | 5 | 0 | 0 | 100,0 | 71,4 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 80 | 1 | 0 | 0 | 79 | 100,0 | 0,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 76 | 3 | 20 | 2 | 51 | 60,0 | 87,0 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 1 | 4 | 0 | 0 | 100,0 | 80,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 76 | 0 | 0 | 0 | 76 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 8 | 1 | 2 | 1 | 4 | 50,0 | 66,7 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 8 | 0 | 0 | 0 | 8 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 40 | 0 | 3 | 3 | 34 | 0,0 | 100,0 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 40 | 0 | 0 | 0 | 40 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 16 | 0 | 11 | 0 | 5 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 80 | 6 | 41 | 3 | 30 | 66,7 | 87,2 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Sul | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sul | 6-12h | Chance ≥ 30% | 76 | 5 | 43 | 3 | 25 | 62,5 | 89,6 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 7 | 2 | 5 | 0 | 0 | 100,0 | 71,4 |
| Sul | 6-12h | Volume ≥ 6 mm | 76 | 0 | 0 | 0 | 76 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 8 | 0 | 4 | 0 | 4 | — | 100,0 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 8 | 0 | 0 | 0 | 8 | — | — |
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
| Centro-Oeste | 6-12h | 96 | 64 | 64/96 | 66,7% | 0,0935 | -5,61 | 10,58 |
| Nordeste | 0-1h | 6 | 6 | 6/6 | 100,0% | 0,0286 | 9,67 | 9,67 |
| Nordeste | 1-6h | 30 | 30 | 30/30 | 100,0% | 0,0470 | 11,67 | 11,67 |
| Nordeste | 6-12h | 36 | 24 | 24/36 | 66,7% | 0,0740 | 11,08 | 11,08 |
| Norte | 0-1h | 6 | 5 | 5/6 | 83,3% | 0,0288 | 9,80 | 9,80 |
| Norte | 1-6h | 30 | 27 | 27/30 | 90,0% | 0,0403 | 13,81 | 13,81 |
| Norte | 6-12h | 36 | 23 | 23/36 | 63,9% | 0,0669 | 8,87 | 13,48 |
| Sudeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1067 | 3,94 | 20,94 |
| Sudeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,0854 | 1,08 | 5,72 |
| Sudeste | 6-12h | 96 | 64 | 64/96 | 66,7% | 0,0468 | -2,25 | 4,00 |
| Sul | 0-1h | 16 | 14 | 14/16 | 87,5% | 0,1301 | 23,07 | 23,07 |
| Sul | 1-6h | 80 | 73 | 73/80 | 91,2% | 0,0575 | 14,30 | 15,62 |
| Sul | 6-12h | 96 | 60 | 60/96 | 62,5% | 0,1359 | 18,28 | 21,05 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | -0,04 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,06 | -0,03 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 64/96 | 66,7% | 0,13 | 0,03 |
| Nordeste | 0-1h | Precipitação (mm) | 6/6 | 100,0% | 0,02 | 0,02 |
| Nordeste | 1-6h | Precipitação (mm) | 30/30 | 100,0% | 0,00 | 0,00 |
| Nordeste | 6-12h | Precipitação (mm) | 24/36 | 66,7% | 0,00 | 0,00 |
| Norte | 0-1h | Precipitação (mm) | 5/6 | 83,3% | 0,00 | 0,00 |
| Norte | 1-6h | Precipitação (mm) | 27/30 | 90,0% | 0,02 | 0,02 |
| Norte | 6-12h | Precipitação (mm) | 23/36 | 63,9% | 0,57 | 0,25 |
| Sudeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,37 | -0,36 |
| Sudeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,30 | 0,08 |
| Sudeste | 6-12h | Precipitação (mm) | 64/96 | 66,7% | 0,02 | 0,00 |
| Sul | 0-1h | Precipitação (mm) | 14/16 | 87,5% | 0,11 | 0,02 |
| Sul | 1-6h | Precipitação (mm) | 73/80 | 91,2% | 0,19 | 0,18 |
| Sul | 6-12h | Precipitação (mm) | 60/96 | 62,5% | 0,45 | 0,43 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 16 | 0 | 0 | 1 | 15 | 0,0 | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 80 | 0 | 3 | 4 | 73 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 64 | 2 | 2 | 5 | 55 | 28,6 | 50,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 64 | 0 | 0 | 0 | 64 | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 6 | 0 | 1 | 0 | 5 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 30 | 0 | 6 | 0 | 24 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 24 | 0 | 4 | 0 | 20 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 5 | 0 | 1 | 0 | 4 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 5 | 0 | 0 | 0 | 5 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 27 | 0 | 8 | 0 | 19 | — | 100,0 |
| Norte | 1-6h | Volume ≥ 6 mm | 27 | 0 | 0 | 0 | 27 | — | — |
| Norte | 6-12h | Chance ≥ 30% | 23 | 2 | 2 | 0 | 19 | 100,0 | 50,0 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 23 | 0 | 0 | 0 | 23 | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 2 | 4 | 1 | 9 | 66,7 | 66,7 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 1 | 0 | 0 | 0 | 100,0 | 0,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 80 | 2 | 4 | 6 | 68 | 25,0 | 66,7 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 64 | 0 | 0 | 3 | 61 | 0,0 | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 64 | 0 | 0 | 0 | 64 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 14 | 1 | 7 | 0 | 6 | 100,0 | 87,5 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 14 | 0 | 0 | 0 | 14 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 73 | 2 | 17 | 0 | 54 | 100,0 | 89,5 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 73 | 0 | 1 | 0 | 72 | — | 100,0 |
| Sul | 6-12h | Chance ≥ 30% | 60 | 0 | 17 | 2 | 41 | 0,0 | 100,0 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 6-12h | Volume ≥ 6 mm | 60 | 0 | 1 | 0 | 59 | — | 100,0 |

</details>

## INMET · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 60 | 0 | 0/60 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 54 | 0 | 0/54 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Centro-Oeste | 24-42h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Nordeste | 0-1h | 10 | 0 | 0/10 | 0,0% | — | — | — |
| Nordeste | 1-6h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Nordeste | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 12-18h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Nordeste | 18-24h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Nordeste | 24-42h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Norte | 0-1h | 10 | 0 | 0/10 | 0,0% | — | — | — |
| Norte | 1-6h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Norte | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 12-18h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Norte | 18-24h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Norte | 24-42h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Sudeste | 0-1h | 5 | 0 | 0/5 | 0,0% | — | — | — |
| Sudeste | 1-6h | 20 | 0 | 0/20 | 0,0% | — | — | — |
| Sudeste | 6-12h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 12-18h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Sudeste | 18-24h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Sudeste | 24-42h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Sul | 0-1h | 8 | 0 | 0/10 | 0,0% | — | — | — |
| Sul | 1-6h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Sul | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 12-18h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Sul | 18-24h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Sul | 24-42h | 12 | 0 | 0/12 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 0/15 | 0,0% | — | — |
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Rajada (km/h) | 0/60 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/60 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Rajada (km/h) | 0/54 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Nordeste | 0-1h | Rajada (km/h) | 0/10 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/10 | 0,0% | — | — |
| Nordeste | 1-6h | Rajada (km/h) | 0/40 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Nordeste | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 12-18h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 0/24 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Nordeste | 24-42h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Nordeste | 24-42h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Norte | 0-1h | Rajada (km/h) | 0/10 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/10 | 0,0% | — | — |
| Norte | 1-6h | Rajada (km/h) | 0/40 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Norte | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 12-18h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 0/24 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Norte | 24-42h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Sudeste | 0-1h | Rajada (km/h) | 0/5 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/5 | 0,0% | — | — |
| Sudeste | 1-6h | Rajada (km/h) | 0/20 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/20 | 0,0% | — | — |
| Sudeste | 6-12h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 12-18h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Sudeste | 24-42h | Rajada (km/h) | 0/6 | 0,0% | — | — |
| Sudeste | 24-42h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Sul | 0-1h | Rajada (km/h) | 0/10 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/10 | 0,0% | — | — |
| Sul | 1-6h | Rajada (km/h) | 0/40 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Sul | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 12-18h | Rajada (km/h) | 0/36 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 0/24 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Sul | 24-42h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Sul | 24-42h | Precipitação (mm) | 0/12 | 0,0% | — | — |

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
| Centro-Oeste | 1-6h | 200 | 108 | 108/200 | 54,0% | 0,1057 | 8,50 | 10,89 |
| Centro-Oeste | 6-12h | 190 | 110 | 110/190 | 57,9% | 0,0845 | 8,75 | 8,75 |
| Centro-Oeste | 12-18h | 30 | 20 | 20/30 | 66,7% | 0,0555 | 17,60 | 17,60 |
| Centro-Oeste | 18-24h | 110 | 78 | 78/110 | 70,9% | 0,0217 | 6,24 | 6,24 |
| Nordeste | 0-1h | 50 | 9 | 9/50 | 18,0% | 0,0132 | 7,11 | 7,11 |
| Nordeste | 1-6h | 200 | 90 | 90/200 | 45,0% | 0,0844 | 17,92 | 17,92 |
| Nordeste | 6-12h | 190 | 96 | 96/190 | 50,5% | 0,0696 | 16,08 | 16,08 |
| Nordeste | 12-18h | 30 | 18 | 18/30 | 60,0% | 0,0448 | 13,50 | 13,50 |
| Nordeste | 18-24h | 110 | 65 | 65/110 | 59,1% | 0,0272 | 10,29 | 10,29 |
| Norte | 0-1h | 50 | 8 | 8/50 | 16,0% | 0,2107 | 12,62 | 27,62 |
| Norte | 1-6h | 200 | 86 | 86/200 | 43,0% | 0,2967 | 32,73 | 38,06 |
| Norte | 6-12h | 190 | 87 | 87/190 | 45,8% | 0,2398 | 28,06 | 33,51 |
| Norte | 12-18h | 30 | 16 | 16/30 | 53,3% | 0,0871 | 13,00 | 13,00 |
| Norte | 18-24h | 110 | 62 | 62/110 | 56,4% | 0,1019 | 6,50 | 13,05 |
| Sudeste | 0-1h | 50 | 10 | 10/50 | 20,0% | 0,1741 | 7,70 | 32,30 |
| Sudeste | 1-6h | 200 | 104 | 104/200 | 52,0% | 0,1076 | 12,66 | 13,26 |
| Sudeste | 6-12h | 190 | 109 | 109/190 | 57,4% | 0,1333 | 10,74 | 12,28 |
| Sudeste | 12-18h | 30 | 20 | 20/30 | 66,7% | 0,1351 | 12,05 | 15,65 |
| Sudeste | 18-24h | 110 | 72 | 72/110 | 65,5% | 0,0781 | 7,04 | 7,79 |
| Sul | 0-1h | 50 | 18 | 18/50 | 36,0% | 0,3905 | 54,89 | 54,89 |
| Sul | 1-6h | 200 | 139 | 139/200 | 69,5% | 0,4131 | 39,33 | 41,09 |
| Sul | 6-12h | 190 | 140 | 140/190 | 73,7% | 0,3782 | 39,67 | 41,13 |
| Sul | 12-18h | 30 | 20 | 20/30 | 66,7% | 0,1578 | 24,75 | 24,75 |
| Sul | 18-24h | 110 | 87 | 87/110 | 79,1% | 0,0989 | 16,69 | 16,69 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 13/50 | 26,0% | 6,37 | 1,99 |
| Centro-Oeste | 0-1h | Precipitação (mm) | 10/50 | 20,0% | 0,03 | 0,03 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 32/50 | 64,0% | 1,23 | 0,14 |
| Centro-Oeste | 0-1h | Vento · 10 min (km/h) | 32/50 | 64,0% | 4,71 | 3,12 |
| Centro-Oeste | 1-6h | Rajada (km/h) | 116/200 | 58,0% | 7,32 | 1,63 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 108/200 | 54,0% | 0,37 | -0,34 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 110/210 | 52,4% | 1,89 | 0,21 |
| Centro-Oeste | 1-6h | Vento · 10 min (km/h) | 110/210 | 52,4% | 4,02 | 1,92 |
| Centro-Oeste | 6-12h | Rajada (km/h) | 117/190 | 61,6% | 7,62 | 1,98 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 110/190 | 57,9% | 0,75 | -0,26 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 137/220 | 62,3% | 2,12 | 0,32 |
| Centro-Oeste | 6-12h | Vento · 10 min (km/h) | 137/220 | 62,3% | 3,63 | 1,74 |
| Centro-Oeste | 12-18h | Rajada (km/h) | 21/30 | 70,0% | 6,56 | -0,13 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 20/30 | 66,7% | 0,01 | 0,01 |
| Centro-Oeste | 18-24h | Rajada (km/h) | 79/110 | 71,8% | 6,00 | 1,92 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 78/110 | 70,9% | 0,38 | -0,08 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 91/130 | 70,0% | 1,66 | 0,57 |
| Centro-Oeste | 18-24h | Vento · 10 min (km/h) | 91/130 | 70,0% | 3,89 | 2,45 |
| Nordeste | 0-1h | Rajada (km/h) | 10/50 | 20,0% | 6,45 | 2,25 |
| Nordeste | 0-1h | Precipitação (mm) | 9/50 | 18,0% | 0,07 | 0,07 |
| Nordeste | 0-1h | Temperatura (°C) | 30/50 | 60,0% | 1,25 | -0,13 |
| Nordeste | 0-1h | Vento · 10 min (km/h) | 30/50 | 60,0% | 5,45 | 3,90 |
| Nordeste | 1-6h | Rajada (km/h) | 103/200 | 51,5% | 6,99 | 4,69 |
| Nordeste | 1-6h | Precipitação (mm) | 90/200 | 45,0% | 0,07 | 0,07 |
| Nordeste | 1-6h | Temperatura (°C) | 97/210 | 46,2% | 1,32 | -0,16 |
| Nordeste | 1-6h | Vento · 10 min (km/h) | 97/210 | 46,2% | 5,18 | 3,40 |
| Nordeste | 6-12h | Rajada (km/h) | 107/190 | 56,3% | 6,72 | 5,16 |
| Nordeste | 6-12h | Precipitação (mm) | 96/190 | 50,5% | 0,07 | 0,07 |
| Nordeste | 6-12h | Temperatura (°C) | 123/220 | 55,9% | 1,40 | -0,11 |
| Nordeste | 6-12h | Vento · 10 min (km/h) | 123/220 | 55,9% | 4,82 | 3,83 |
| Nordeste | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 6,21 | 5,60 |
| Nordeste | 12-18h | Precipitação (mm) | 18/30 | 60,0% | 0,06 | 0,06 |
| Nordeste | 18-24h | Rajada (km/h) | 75/110 | 68,2% | 6,51 | 4,27 |
| Nordeste | 18-24h | Precipitação (mm) | 65/110 | 59,1% | 0,02 | 0,02 |
| Nordeste | 18-24h | Temperatura (°C) | 85/130 | 65,4% | 1,48 | -0,21 |
| Nordeste | 18-24h | Vento · 10 min (km/h) | 85/130 | 65,4% | 4,93 | 4,35 |
| Norte | 0-1h | Rajada (km/h) | 14/50 | 28,0% | 6,11 | 2,88 |
| Norte | 0-1h | Precipitação (mm) | 8/50 | 16,0% | 0,43 | 0,13 |
| Norte | 0-1h | Temperatura (°C) | 34/50 | 68,0% | 1,48 | -1,16 |
| Norte | 0-1h | Vento · 10 min (km/h) | 34/50 | 68,0% | 3,85 | 2,19 |
| Norte | 1-6h | Rajada (km/h) | 121/200 | 60,5% | 8,08 | 4,87 |
| Norte | 1-6h | Precipitação (mm) | 86/200 | 43,0% | 0,24 | 0,07 |
| Norte | 1-6h | Temperatura (°C) | 111/210 | 52,9% | 1,44 | -0,90 |
| Norte | 1-6h | Vento · 10 min (km/h) | 111/210 | 52,9% | 4,20 | 2,70 |
| Norte | 6-12h | Rajada (km/h) | 120/190 | 63,2% | 8,11 | 5,51 |
| Norte | 6-12h | Precipitação (mm) | 87/190 | 45,8% | 0,27 | 0,19 |
| Norte | 6-12h | Temperatura (°C) | 139/220 | 63,2% | 1,57 | -1,17 |
| Norte | 6-12h | Vento · 10 min (km/h) | 139/220 | 63,2% | 4,32 | 2,57 |
| Norte | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 5,58 | 4,14 |
| Norte | 12-18h | Precipitação (mm) | 16/30 | 53,3% | 0,26 | 0,26 |
| Norte | 18-24h | Rajada (km/h) | 76/110 | 69,1% | 6,43 | 4,54 |
| Norte | 18-24h | Precipitação (mm) | 62/110 | 56,4% | 0,25 | 0,10 |
| Norte | 18-24h | Temperatura (°C) | 87/130 | 66,9% | 0,96 | -0,75 |
| Norte | 18-24h | Vento · 10 min (km/h) | 87/130 | 66,9% | 3,84 | 2,98 |
| Sudeste | 0-1h | Rajada (km/h) | 10/50 | 20,0% | 14,54 | -3,66 |
| Sudeste | 0-1h | Precipitação (mm) | 10/50 | 20,0% | 0,18 | -0,10 |
| Sudeste | 0-1h | Temperatura (°C) | 32/50 | 64,0% | 0,88 | -0,13 |
| Sudeste | 0-1h | Vento · 10 min (km/h) | 32/50 | 64,0% | 3,65 | 0,83 |
| Sudeste | 1-6h | Rajada (km/h) | 107/200 | 53,5% | 8,19 | 2,79 |
| Sudeste | 1-6h | Precipitação (mm) | 104/200 | 52,0% | 0,38 | 0,09 |
| Sudeste | 1-6h | Temperatura (°C) | 99/210 | 47,1% | 1,36 | -0,22 |
| Sudeste | 1-6h | Vento · 10 min (km/h) | 99/210 | 47,1% | 3,97 | 1,11 |
| Sudeste | 6-12h | Rajada (km/h) | 110/190 | 57,9% | 9,77 | 2,95 |
| Sudeste | 6-12h | Precipitação (mm) | 109/190 | 57,4% | 0,39 | 0,13 |
| Sudeste | 6-12h | Temperatura (°C) | 126/220 | 57,3% | 1,49 | -0,10 |
| Sudeste | 6-12h | Vento · 10 min (km/h) | 126/220 | 57,3% | 4,59 | 1,68 |
| Sudeste | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 9,91 | 2,29 |
| Sudeste | 12-18h | Precipitação (mm) | 20/30 | 66,7% | 0,11 | 0,06 |
| Sudeste | 18-24h | Rajada (km/h) | 74/110 | 67,3% | 8,74 | 4,35 |
| Sudeste | 18-24h | Precipitação (mm) | 72/110 | 65,5% | 0,09 | -0,02 |
| Sudeste | 18-24h | Temperatura (°C) | 84/130 | 64,6% | 1,01 | 0,28 |
| Sudeste | 18-24h | Vento · 10 min (km/h) | 84/130 | 64,6% | 4,24 | 2,14 |
| Sul | 0-1h | Rajada (km/h) | 18/50 | 36,0% | 7,16 | 5,68 |
| Sul | 0-1h | Precipitação (mm) | 18/50 | 36,0% | 0,31 | 0,31 |
| Sul | 0-1h | Temperatura (°C) | 36/50 | 72,0% | 1,08 | -0,04 |
| Sul | 0-1h | Vento · 10 min (km/h) | 36/50 | 72,0% | 6,30 | 3,79 |
| Sul | 1-6h | Rajada (km/h) | 139/200 | 69,5% | 10,81 | 8,10 |
| Sul | 1-6h | Precipitação (mm) | 139/200 | 69,5% | 1,66 | 0,92 |
| Sul | 1-6h | Temperatura (°C) | 128/210 | 61,0% | 1,17 | -0,11 |
| Sul | 1-6h | Vento · 10 min (km/h) | 127/210 | 60,5% | 6,13 | 4,24 |
| Sul | 6-12h | Rajada (km/h) | 140/190 | 73,7% | 11,81 | 9,05 |
| Sul | 6-12h | Precipitação (mm) | 140/190 | 73,7% | 1,05 | 0,34 |
| Sul | 6-12h | Temperatura (°C) | 163/220 | 74,1% | 1,31 | -0,33 |
| Sul | 6-12h | Vento · 10 min (km/h) | 162/220 | 73,6% | 6,86 | 5,04 |
| Sul | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 9,49 | 5,28 |
| Sul | 12-18h | Precipitação (mm) | 20/30 | 66,7% | 0,30 | -0,23 |
| Sul | 18-24h | Rajada (km/h) | 87/110 | 79,1% | 8,74 | 5,45 |
| Sul | 18-24h | Precipitação (mm) | 87/110 | 79,1% | 0,09 | 0,07 |
| Sul | 18-24h | Temperatura (°C) | 97/130 | 74,6% | 1,19 | 0,33 |
| Sul | 18-24h | Vento · 10 min (km/h) | 97/130 | 74,6% | 5,56 | 3,75 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 13 | 0 | 0 | 0 | 13 | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 116 | 0 | 3 | 4 | 109 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 108 | 2 | 20 | 5 | 81 | 28,6 | 90,9 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 5 | 0 | 5 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 108 | 0 | 0 | 2 | 106 | 0,0 | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 117 | 0 | 2 | 4 | 111 | 0,0 | 100,0 |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 110 | 6 | 21 | 2 | 81 | 75,0 | 77,8 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 110 | 0 | 1 | 3 | 106 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 21 | 0 | 0 | 0 | 21 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 20 | 0 | 4 | 0 | 16 | — | 100,0 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 79 | 0 | 1 | 0 | 78 | — | 100,0 |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 78 | 0 | 5 | 1 | 72 | 0,0 | 100,0 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 78 | 0 | 1 | 1 | 76 | 0,0 | 100,0 |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 9 | 0 | 0 | 0 | 9 | — | — |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 9 | 0 | 0 | 0 | 9 | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 103 | 0 | 5 | 0 | 98 | — | 100,0 |
| Nordeste | 1-6h | Chance ≥ 30% | 90 | 0 | 22 | 0 | 68 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 90 | 0 | 0 | 0 | 90 | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 107 | 0 | 6 | 1 | 100 | 0,0 | 100,0 |
| Nordeste | 6-12h | Chance ≥ 30% | 96 | 0 | 18 | 0 | 78 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 1 | 18 | 0,0 | 100,0 |
| Nordeste | 12-18h | Chance ≥ 30% | 18 | 0 | 2 | 0 | 16 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 75 | 0 | 1 | 0 | 74 | — | 100,0 |
| Nordeste | 18-24h | Chance ≥ 30% | 65 | 0 | 4 | 0 | 61 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 65 | 0 | 0 | 0 | 65 | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 14 | 0 | 0 | 0 | 14 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 8 | 0 | 3 | 1 | 4 | 0,0 | 100,0 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 8 | 0 | 0 | 0 | 8 | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 121 | 0 | 0 | 1 | 120 | 0,0 | — |
| Norte | 1-6h | Chance ≥ 30% | 86 | 4 | 44 | 3 | 35 | 57,1 | 91,7 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 18 | 2 | 16 | 0 | 0 | 100,0 | 88,9 |
| Norte | 1-6h | Volume ≥ 6 mm | 86 | 0 | 0 | 0 | 86 | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 120 | 0 | 0 | 1 | 119 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 87 | 2 | 43 | 4 | 38 | 33,3 | 95,6 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 10 | 0 | 10 | 0 | 0 | — | 100,0 |
| Norte | 6-12h | Volume ≥ 6 mm | 87 | 0 | 0 | 0 | 87 | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 16 | 0 | 5 | 1 | 10 | 0,0 | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 76 | 0 | 0 | 0 | 76 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 62 | 1 | 13 | 4 | 44 | 20,0 | 92,9 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 62 | 0 | 1 | 0 | 61 | — | 100,0 |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 1 | 9 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 10 | 1 | 3 | 1 | 5 | 50,0 | 75,0 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 107 | 0 | 3 | 4 | 100 | 0,0 | 100,0 |
| Sudeste | 1-6h | Chance ≥ 30% | 104 | 10 | 22 | 2 | 70 | 83,3 | 68,8 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 6 | 3 | 3 | 0 | 0 | 100,0 | 50,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 104 | 0 | 0 | 1 | 103 | 0,0 | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 110 | 0 | 4 | 4 | 102 | 0,0 | 100,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 109 | 9 | 25 | 5 | 70 | 64,3 | 73,5 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 2 | 3 | 0 | 0 | 100,0 | 60,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 109 | 0 | 2 | 1 | 106 | 0,0 | 100,0 |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 20 | 2 | 5 | 1 | 12 | 66,7 | 71,4 |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 74 | 0 | 0 | 1 | 73 | 0,0 | — |
| Sudeste | 18-24h | Chance ≥ 30% | 72 | 3 | 13 | 3 | 53 | 50,0 | 81,2 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 1 | 2 | 0 | 0 | 100,0 | 66,7 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 72 | 0 | 0 | 0 | 72 | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 18 | 0 | 0 | 0 | 18 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 18 | 0 | 14 | 0 | 4 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 139 | 1 | 5 | 2 | 131 | 33,3 | 83,3 |
| Sul | 1-6h | Chance ≥ 30% | 139 | 22 | 75 | 4 | 38 | 84,6 | 77,3 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 10 | 2 | 8 | 0 | 0 | 100,0 | 80,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 139 | 1 | 8 | 2 | 128 | 33,3 | 88,9 |
| Sul | 6-12h | Rajada ≥ 45 km/h | 140 | 1 | 8 | 2 | 129 | 33,3 | 88,9 |
| Sul | 6-12h | Chance ≥ 30% | 140 | 13 | 76 | 3 | 48 | 81,2 | 85,4 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 12 | 2 | 10 | 0 | 0 | 100,0 | 83,3 |
| Sul | 6-12h | Volume ≥ 6 mm | 140 | 0 | 2 | 2 | 136 | 0,0 | 100,0 |
| Sul | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 20 | 2 | 7 | 0 | 11 | 100,0 | 77,8 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sul | 18-24h | Rajada ≥ 45 km/h | 87 | 0 | 0 | 0 | 87 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 87 | 0 | 24 | 4 | 59 | 0,0 | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 87 | 0 | 0 | 0 | 87 | — | — |

</details>

## NOAA-AWC · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Temperatura (°C) | 15/15 | 100,0% | 1,13 | -0,13 |
| Centro-Oeste | 0-1h | Vento (km/h) | 15/15 | 100,0% | 3,93 | -1,35 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 62/63 | 98,4% | 1,63 | -0,44 |
| Centro-Oeste | 1-6h | Vento (km/h) | 62/63 | 98,4% | 4,03 | -2,66 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 68/69 | 98,6% | 1,38 | -0,61 |
| Centro-Oeste | 6-12h | Vento (km/h) | 68/69 | 98,6% | 3,36 | -0,94 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 56/57 | 98,2% | 1,67 | -0,61 |
| Centro-Oeste | 12-18h | Vento (km/h) | 56/57 | 98,2% | 3,16 | -0,56 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 39/39 | 100,0% | 1,16 | -0,22 |
| Centro-Oeste | 18-24h | Vento (km/h) | 39/39 | 100,0% | 2,72 | -0,06 |
| Centro-Oeste | 24-42h | Temperatura (°C) | 21/21 | 100,0% | 0,80 | -0,26 |
| Centro-Oeste | 24-42h | Vento (km/h) | 21/21 | 100,0% | 2,99 | 0,90 |
| Nordeste | 0-1h | Temperatura (°C) | 10/20 | 50,0% | 1,55 | -1,55 |
| Nordeste | 0-1h | Vento (km/h) | 10/20 | 50,0% | 4,97 | -4,95 |
| Nordeste | 1-6h | Temperatura (°C) | 42/84 | 50,0% | 1,30 | -1,23 |
| Nordeste | 1-6h | Vento (km/h) | 42/84 | 50,0% | 4,70 | -3,53 |
| Nordeste | 6-12h | Temperatura (°C) | 46/92 | 50,0% | 1,05 | -0,96 |
| Nordeste | 6-12h | Vento (km/h) | 46/92 | 50,0% | 3,46 | -2,31 |
| Nordeste | 12-18h | Temperatura (°C) | 38/76 | 50,0% | 1,00 | -0,96 |
| Nordeste | 12-18h | Vento (km/h) | 38/76 | 50,0% | 2,66 | -1,31 |
| Nordeste | 18-24h | Temperatura (°C) | 26/52 | 50,0% | 1,07 | -1,03 |
| Nordeste | 18-24h | Vento (km/h) | 26/52 | 50,0% | 2,44 | -0,45 |
| Nordeste | 24-42h | Temperatura (°C) | 14/28 | 50,0% | 1,04 | -1,01 |
| Nordeste | 24-42h | Vento (km/h) | 14/28 | 50,0% | 2,51 | -1,01 |
| Norte | 0-1h | Temperatura (°C) | 10/10 | 100,0% | 1,25 | -1,13 |
| Norte | 0-1h | Vento (km/h) | 10/10 | 100,0% | 5,87 | -0,19 |
| Norte | 1-6h | Temperatura (°C) | 42/42 | 100,0% | 0,96 | -0,45 |
| Norte | 1-6h | Vento (km/h) | 42/42 | 100,0% | 4,00 | -2,61 |
| Norte | 6-12h | Temperatura (°C) | 46/46 | 100,0% | 1,21 | -0,82 |
| Norte | 6-12h | Vento (km/h) | 46/46 | 100,0% | 4,18 | -2,54 |
| Norte | 12-18h | Temperatura (°C) | 38/38 | 100,0% | 0,97 | -0,72 |
| Norte | 12-18h | Vento (km/h) | 38/38 | 100,0% | 3,62 | -1,94 |
| Norte | 18-24h | Temperatura (°C) | 26/26 | 100,0% | 0,92 | -0,85 |
| Norte | 18-24h | Vento (km/h) | 26/26 | 100,0% | 3,67 | -2,09 |
| Norte | 24-42h | Temperatura (°C) | 14/14 | 100,0% | 0,84 | -0,67 |
| Norte | 24-42h | Vento (km/h) | 14/14 | 100,0% | 2,67 | -1,22 |
| Sudeste | 0-1h | Temperatura (°C) | 9/15 | 60,0% | 2,41 | -1,19 |
| Sudeste | 0-1h | Vento (km/h) | 9/15 | 60,0% | 4,71 | -4,42 |
| Sudeste | 1-6h | Temperatura (°C) | 46/63 | 73,0% | 2,18 | -1,30 |
| Sudeste | 1-6h | Vento (km/h) | 46/63 | 73,0% | 7,38 | -7,12 |
| Sudeste | 6-12h | Temperatura (°C) | 50/69 | 72,5% | 1,86 | -0,68 |
| Sudeste | 6-12h | Vento (km/h) | 50/69 | 72,5% | 7,19 | -6,91 |
| Sudeste | 12-18h | Temperatura (°C) | 37/57 | 64,9% | 1,74 | 0,55 |
| Sudeste | 12-18h | Vento (km/h) | 37/57 | 64,9% | 7,86 | -7,73 |
| Sudeste | 18-24h | Temperatura (°C) | 21/39 | 53,8% | 1,12 | 0,86 |
| Sudeste | 18-24h | Vento (km/h) | 21/39 | 53,8% | 5,98 | -5,35 |
| Sudeste | 24-42h | Temperatura (°C) | 11/21 | 52,4% | 0,74 | 0,17 |
| Sudeste | 24-42h | Vento (km/h) | 11/21 | 52,4% | 5,52 | -5,17 |
| Sul | 0-1h | Temperatura (°C) | 11/20 | 55,0% | 0,99 | 0,12 |
| Sul | 0-1h | Vento (km/h) | 11/20 | 55,0% | 5,93 | -2,08 |
| Sul | 1-6h | Temperatura (°C) | 53/84 | 63,1% | 1,10 | -0,07 |
| Sul | 1-6h | Vento (km/h) | 53/84 | 63,1% | 5,55 | -1,14 |
| Sul | 6-12h | Temperatura (°C) | 60/92 | 65,2% | 1,48 | -0,61 |
| Sul | 6-12h | Vento (km/h) | 60/92 | 65,2% | 6,45 | -0,54 |
| Sul | 12-18h | Temperatura (°C) | 48/76 | 63,2% | 1,58 | -0,43 |
| Sul | 12-18h | Vento (km/h) | 48/76 | 63,2% | 6,72 | 0,15 |
| Sul | 18-24h | Temperatura (°C) | 30/52 | 57,7% | 1,55 | -0,05 |
| Sul | 18-24h | Vento (km/h) | 30/52 | 57,7% | 8,14 | -0,35 |
| Sul | 24-42h | Temperatura (°C) | 16/28 | 57,1% | 1,81 | 0,35 |
| Sul | 24-42h | Vento (km/h) | 16/28 | 57,1% | 9,19 | 0,08 |

</details>

## NOAA-GHCNh · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | 5 | 0 | 0/5 | 0,0% | — | — | — |
| Norte | 1-6h | 20 | 0 | 0/20 | 0,0% | — | — | — |
| Norte | 6-12h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 12-18h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Norte | 18-24h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Norte | 24-42h | 6 | 0 | 0/6 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Norte | 0-1h | Precipitação (mm) | 0/5 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/20 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/6 | 0,0% | — | — |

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
| Centro-Oeste | 1-6h | 100 | 0 | 0/100 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 95 | 0 | 0/95 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 55 | 0 | 0/55 | 0,0% | — | — | — |
| Nordeste | 0-1h | 45 | 0 | 0/45 | 0,0% | — | — | — |
| Nordeste | 1-6h | 180 | 0 | 0/180 | 0,0% | — | — | — |
| Nordeste | 6-12h | 171 | 0 | 0/171 | 0,0% | — | — | — |
| Nordeste | 12-18h | 27 | 0 | 0/27 | 0,0% | — | — | — |
| Nordeste | 18-24h | 99 | 0 | 0/99 | 0,0% | — | — | — |
| Norte | 0-1h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Norte | 1-6h | 160 | 0 | 0/160 | 0,0% | — | — | — |
| Norte | 6-12h | 152 | 0 | 0/152 | 0,0% | — | — | — |
| Norte | 12-18h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Norte | 18-24h | 88 | 0 | 0/88 | 0,0% | — | — | — |
| Sudeste | 0-1h | 50 | 0 | 0/50 | 0,0% | — | — | — |
| Sudeste | 1-6h | 200 | 0 | 0/200 | 0,0% | — | — | — |
| Sudeste | 6-12h | 190 | 0 | 0/190 | 0,0% | — | — | — |
| Sudeste | 12-18h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sudeste | 18-24h | 110 | 0 | 0/110 | 0,0% | — | — | — |
| Sul | 0-1h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sul | 1-6h | 120 | 0 | 0/120 | 0,0% | — | — | — |
| Sul | 6-12h | 114 | 0 | 0/114 | 0,0% | — | — | — |
| Sul | 12-18h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Sul | 18-24h | 66 | 0 | 0/66 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/25 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/100 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/95 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/55 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/45 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/180 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/171 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/27 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/99 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/160 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/152 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/88 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/200 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/190 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/110 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/120 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/114 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/66 | 0,0% | — | — |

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
