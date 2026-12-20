# Tempo no Ponto · avaliação da previsão principal

Decisões desde 2026-11-20T16:25:25.416201+00:00 até 2026-12-20T16:25:25.416201+00:00 (corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos em locais públicos fixos.

[Métricas completas](latest.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PONTO.md)

## Cobertura por rede e painel

Cada grupo corresponde a uma região e uma faixa de antecedência nessa rede e painel. A tabela conta grupos com ao menos um par válido entre os grupos com oportunidades.

| Rede | Painel | Chance | Volume | Temperatura | Vento | Rajada |
|---|---|---:|---:|---:|---:|---:|
| CEMADEN | cemaden.csv | 25/25 | 25/25 | — | — | — |
| CEMADEN | extra.csv | 20/20 | 20/20 | — | — | — |
| INMET | points.csv | 0/30 | 0/30 | — | — | 0/30 |
| INMET | stations.csv | 25/25 | 25/25 | 20/25 | 20/25 | 25/25 |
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
| Centro-Oeste | 1-6h | 100 | 92 | 92/100 | 92,0% | 0,1311 | 5,09 | 11,52 |
| Centro-Oeste | 6-12h | 80 | 80 | 80/80 | 100,0% | 0,1027 | 7,76 | 9,81 |
| Centro-Oeste | 12-18h | 12 | 12 | 12/12 | 100,0% | 0,0689 | 18,08 | 18,08 |
| Centro-Oeste | 18-24h | 60 | 56 | 56/60 | 93,3% | 0,0379 | 4,84 | 7,38 |
| Nordeste | 0-1h | 74 | 74 | 74/74 | 100,0% | 0,1523 | 25,01 | 25,01 |
| Nordeste | 1-6h | 300 | 272 | 272/300 | 90,7% | 0,1826 | 29,47 | 29,47 |
| Nordeste | 6-12h | 230 | 230 | 230/230 | 100,0% | 0,1372 | 23,32 | 23,32 |
| Nordeste | 12-18h | 32 | 32 | 32/32 | 100,0% | 0,0470 | 15,06 | 15,06 |
| Nordeste | 18-24h | 160 | 146 | 146/160 | 91,2% | 0,0886 | 21,17 | 21,17 |
| Norte | 0-1h | 74 | 74 | 74/74 | 100,0% | 0,1764 | 27,93 | 27,93 |
| Norte | 1-6h | 300 | 270 | 270/300 | 90,0% | 0,2061 | 31,05 | 31,05 |
| Norte | 6-12h | 230 | 229 | 229/230 | 99,6% | 0,1837 | 28,08 | 28,08 |
| Norte | 12-18h | 32 | 32 | 32/32 | 100,0% | 0,1022 | 7,84 | 13,97 |
| Norte | 18-24h | 160 | 145 | 145/160 | 90,6% | 0,0779 | 14,05 | 14,05 |
| Sudeste | 0-1h | 24 | 24 | 24/24 | 100,0% | 0,0710 | 15,25 | 15,25 |
| Sudeste | 1-6h | 100 | 92 | 92/100 | 92,0% | 0,0939 | 10,45 | 11,29 |
| Sudeste | 6-12h | 80 | 80 | 80/80 | 100,0% | 0,1210 | 15,69 | 18,34 |
| Sudeste | 12-18h | 12 | 12 | 12/12 | 100,0% | 0,1178 | -1,75 | 18,92 |
| Sudeste | 18-24h | 60 | 56 | 56/60 | 93,3% | 0,0591 | 3,07 | 3,93 |
| Sul | 0-1h | 24 | 24 | 24/24 | 100,0% | 0,2951 | 38,75 | 38,75 |
| Sul | 1-6h | 100 | 92 | 92/100 | 92,0% | 0,3138 | 35,62 | 35,62 |
| Sul | 6-12h | 80 | 80 | 80/80 | 100,0% | 0,3520 | 38,82 | 40,58 |
| Sul | 12-18h | 12 | 12 | 12/12 | 100,0% | 0,1249 | 25,00 | 25,00 |
| Sul | 18-24h | 60 | 56 | 56/60 | 93,3% | 0,0585 | 17,30 | 17,30 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 24/24 | 100,0% | 0,66 | -0,38 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 92/100 | 92,0% | 0,90 | -0,74 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 80/80 | 100,0% | 1,41 | -0,73 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 12/12 | 100,0% | 0,03 | 0,03 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 56/60 | 93,3% | 0,39 | 0,34 |
| Nordeste | 0-1h | Precipitação (mm) | 74/74 | 100,0% | 0,09 | 0,09 |
| Nordeste | 1-6h | Precipitação (mm) | 272/300 | 90,7% | 0,10 | 0,10 |
| Nordeste | 6-12h | Precipitação (mm) | 230/230 | 100,0% | 0,06 | 0,06 |
| Nordeste | 12-18h | Precipitação (mm) | 32/32 | 100,0% | 0,12 | 0,12 |
| Nordeste | 18-24h | Precipitação (mm) | 146/160 | 91,2% | 0,09 | 0,09 |
| Norte | 0-1h | Precipitação (mm) | 74/74 | 100,0% | 0,10 | 0,10 |
| Norte | 1-6h | Precipitação (mm) | 270/300 | 90,0% | 0,22 | 0,11 |
| Norte | 6-12h | Precipitação (mm) | 229/230 | 99,6% | 0,35 | 0,07 |
| Norte | 12-18h | Precipitação (mm) | 32/32 | 100,0% | 0,29 | 0,09 |
| Norte | 18-24h | Precipitação (mm) | 145/160 | 90,6% | 0,30 | -0,03 |
| Sudeste | 0-1h | Precipitação (mm) | 24/24 | 100,0% | 0,27 | 0,27 |
| Sudeste | 1-6h | Precipitação (mm) | 92/100 | 92,0% | 0,40 | -0,21 |
| Sudeste | 6-12h | Precipitação (mm) | 80/80 | 100,0% | 0,29 | 0,06 |
| Sudeste | 12-18h | Precipitação (mm) | 12/12 | 100,0% | 0,08 | -0,05 |
| Sudeste | 18-24h | Precipitação (mm) | 56/60 | 93,3% | 0,12 | -0,11 |
| Sul | 0-1h | Precipitação (mm) | 24/24 | 100,0% | 0,22 | 0,22 |
| Sul | 1-6h | Precipitação (mm) | 92/100 | 92,0% | 0,54 | 0,39 |
| Sul | 6-12h | Precipitação (mm) | 80/80 | 100,0% | 0,66 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 12/12 | 100,0% | 0,01 | 0,01 |
| Sul | 18-24h | Precipitação (mm) | 56/60 | 93,3% | 0,04 | 0,04 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 24 | 2 | 3 | 1 | 18 | 66,7 | 60,0 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 1 | 1 | 0 | 0 | 100,0 | 50,0 |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 24 | 0 | 0 | 1 | 23 | 0,0 | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 92 | 8 | 14 | 5 | 65 | 61,5 | 63,6 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 3 | 1 | 2 | 0 | 0 | 100,0 | 66,7 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 92 | 0 | 0 | 4 | 88 | 0,0 | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 80 | 7 | 13 | 3 | 57 | 70,0 | 65,0 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 3 | 2 | 1 | 0 | 0 | 100,0 | 33,3 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 1 | 5 | 74 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 12 | 0 | 4 | 0 | 8 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 56 | 3 | 5 | 0 | 48 | 100,0 | 62,5 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 56 | 0 | 1 | 0 | 55 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 74 | 1 | 24 | 0 | 49 | 100,0 | 96,0 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 74 | 0 | 0 | 0 | 74 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 272 | 1 | 107 | 0 | 164 | 100,0 | 99,1 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 17 | 0 | 17 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 272 | 0 | 0 | 0 | 272 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 230 | 1 | 62 | 0 | 167 | 100,0 | 98,4 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 230 | 0 | 0 | 0 | 230 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 32 | 0 | 4 | 0 | 28 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 146 | 0 | 44 | 0 | 102 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 146 | 0 | 0 | 0 | 146 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 74 | 0 | 30 | 1 | 43 | 0,0 | 100,0 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 74 | 0 | 0 | 0 | 74 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 270 | 6 | 112 | 2 | 150 | 75,0 | 94,9 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 30 | 1 | 29 | 0 | 0 | 100,0 | 96,7 |
| Norte | 1-6h | Volume ≥ 6 mm | 270 | 0 | 1 | 1 | 268 | 0,0 | 100,0 |
| Norte | 6-12h | Chance ≥ 30% | 229 | 8 | 89 | 1 | 131 | 88,9 | 91,8 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 19 | 1 | 18 | 0 | 0 | 100,0 | 94,7 |
| Norte | 6-12h | Volume ≥ 6 mm | 229 | 0 | 2 | 4 | 223 | 0,0 | 100,0 |
| Norte | 12-18h | Chance ≥ 30% | 32 | 2 | 6 | 1 | 23 | 66,7 | 75,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 145 | 5 | 39 | 1 | 100 | 83,3 | 88,6 |
| Norte | 18-24h | Volume ≥ 6 mm | 145 | 0 | 0 | 3 | 142 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 24 | 0 | 5 | 0 | 19 | — | 100,0 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 92 | 5 | 17 | 2 | 68 | 71,4 | 77,3 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 7 | 2 | 5 | 0 | 0 | 100,0 | 71,4 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 92 | 1 | 0 | 0 | 91 | 100,0 | 0,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 80 | 3 | 20 | 2 | 55 | 60,0 | 87,0 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 1 | 4 | 0 | 0 | 100,0 | 80,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 12 | 1 | 2 | 1 | 8 | 50,0 | 66,7 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 56 | 0 | 3 | 3 | 50 | 0,0 | 100,0 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 56 | 0 | 0 | 0 | 56 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 24 | 0 | 12 | 0 | 12 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 92 | 6 | 43 | 3 | 40 | 66,7 | 87,8 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Sul | 1-6h | Volume ≥ 6 mm | 92 | 0 | 0 | 0 | 92 | — | — |
| Sul | 6-12h | Chance ≥ 30% | 80 | 5 | 43 | 3 | 29 | 62,5 | 89,6 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 7 | 2 | 5 | 0 | 0 | 100,0 | 71,4 |
| Sul | 6-12h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 12 | 0 | 4 | 0 | 8 | — | 100,0 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 56 | 0 | 14 | 0 | 42 | — | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Volume ≥ 6 mm | 56 | 0 | 0 | 0 | 56 | — | — |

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
| Centro-Oeste | 12-18h | 80 | 46 | 46/80 | 57,5% | 0,0843 | 0,28 | 9,46 |
| Nordeste | 0-1h | 6 | 6 | 6/6 | 100,0% | 0,0286 | 9,67 | 9,67 |
| Nordeste | 1-6h | 30 | 30 | 30/30 | 100,0% | 0,0470 | 11,67 | 11,67 |
| Nordeste | 6-12h | 36 | 36 | 36/36 | 100,0% | 0,0790 | 11,75 | 11,75 |
| Nordeste | 12-18h | 30 | 18 | 18/30 | 60,0% | 0,1084 | 10,56 | 20,11 |
| Norte | 0-1h | 6 | 5 | 5/6 | 83,3% | 0,0288 | 9,80 | 9,80 |
| Norte | 1-6h | 30 | 27 | 27/30 | 90,0% | 0,0403 | 13,81 | 13,81 |
| Norte | 6-12h | 36 | 35 | 35/36 | 97,2% | 0,0569 | 11,20 | 14,23 |
| Norte | 12-18h | 30 | 18 | 18/30 | 60,0% | 0,0862 | 22,28 | 22,28 |
| Sudeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1067 | 3,94 | 20,94 |
| Sudeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,0854 | 1,08 | 5,72 |
| Sudeste | 6-12h | 96 | 96 | 96/96 | 100,0% | 0,0315 | -1,19 | 2,79 |
| Sudeste | 12-18h | 80 | 48 | 48/80 | 60,0% | 0,0645 | -3,31 | 7,40 |
| Sul | 0-1h | 16 | 14 | 14/16 | 87,5% | 0,1301 | 23,07 | 23,07 |
| Sul | 1-6h | 80 | 73 | 73/80 | 91,2% | 0,0575 | 14,30 | 15,62 |
| Sul | 6-12h | 96 | 90 | 90/96 | 93,8% | 0,1541 | 22,76 | 22,91 |
| Sul | 12-18h | 80 | 45 | 45/80 | 56,2% | 0,2641 | 41,36 | 41,36 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | -0,04 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,06 | -0,03 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 94/96 | 97,9% | 0,10 | 0,02 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 46/80 | 57,5% | 0,13 | 0,10 |
| Nordeste | 0-1h | Precipitação (mm) | 6/6 | 100,0% | 0,02 | 0,02 |
| Nordeste | 1-6h | Precipitação (mm) | 30/30 | 100,0% | 0,00 | 0,00 |
| Nordeste | 6-12h | Precipitação (mm) | 36/36 | 100,0% | 0,01 | 0,01 |
| Nordeste | 12-18h | Precipitação (mm) | 18/30 | 60,0% | 0,02 | -0,01 |
| Norte | 0-1h | Precipitação (mm) | 5/6 | 83,3% | 0,00 | 0,00 |
| Norte | 1-6h | Precipitação (mm) | 27/30 | 90,0% | 0,02 | 0,02 |
| Norte | 6-12h | Precipitação (mm) | 35/36 | 97,2% | 0,45 | 0,23 |
| Norte | 12-18h | Precipitação (mm) | 18/30 | 60,0% | 0,13 | 0,13 |
| Sudeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,37 | -0,36 |
| Sudeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,30 | 0,08 |
| Sudeste | 6-12h | Precipitação (mm) | 96/96 | 100,0% | 0,01 | 0,00 |
| Sudeste | 12-18h | Precipitação (mm) | 48/80 | 60,0% | 0,04 | 0,02 |
| Sul | 0-1h | Precipitação (mm) | 14/16 | 87,5% | 0,11 | 0,02 |
| Sul | 1-6h | Precipitação (mm) | 73/80 | 91,2% | 0,19 | 0,18 |
| Sul | 6-12h | Precipitação (mm) | 90/96 | 93,8% | 0,46 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 45/80 | 56,2% | 0,72 | 0,72 |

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
| Centro-Oeste | 12-18h | Chance ≥ 30% | 46 | 0 | 4 | 3 | 39 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 6 | 0 | 1 | 0 | 5 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 30 | 0 | 6 | 0 | 24 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 36 | 0 | 6 | 0 | 30 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 36 | 0 | 0 | 0 | 36 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 18 | 0 | 3 | 1 | 14 | 0,0 | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 5 | 0 | 1 | 0 | 4 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 5 | 0 | 0 | 0 | 5 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 27 | 0 | 8 | 0 | 19 | — | 100,0 |
| Norte | 1-6h | Volume ≥ 6 mm | 27 | 0 | 0 | 0 | 27 | — | — |
| Norte | 6-12h | Chance ≥ 30% | 35 | 2 | 3 | 0 | 30 | 100,0 | 60,0 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 35 | 0 | 0 | 0 | 35 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 18 | 0 | 7 | 0 | 11 | — | 100,0 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 2 | 4 | 1 | 9 | 66,7 | 66,7 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 1 | 0 | 0 | 0 | 100,0 | 0,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 80 | 2 | 4 | 6 | 68 | 25,0 | 66,7 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 96 | 0 | 0 | 3 | 93 | 0,0 | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 48 | 0 | 0 | 3 | 45 | 0,0 | — |
| Sudeste | 12-18h | Volume ≥ 6 mm | 48 | 0 | 0 | 0 | 48 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 14 | 1 | 7 | 0 | 6 | 100,0 | 87,5 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 14 | 0 | 0 | 0 | 14 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 73 | 2 | 17 | 0 | 54 | 100,0 | 89,5 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 73 | 0 | 1 | 0 | 72 | — | 100,0 |
| Sul | 6-12h | Chance ≥ 30% | 90 | 0 | 30 | 2 | 58 | 0,0 | 100,0 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 6-12h | Volume ≥ 6 mm | 90 | 0 | 1 | 0 | 89 | — | 100,0 |
| Sul | 12-18h | Chance ≥ 30% | 45 | 2 | 25 | 0 | 18 | 100,0 | 92,6 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 45 | 0 | 1 | 0 | 44 | — | 100,0 |

</details>

## INMET · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 75 | 0 | 0/75 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 51 | 0 | 0/51 | 0,0% | — | — | — |
| Centro-Oeste | 24-42h | 33 | 0 | 0/33 | 0,0% | — | — | — |
| Nordeste | 0-1h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Nordeste | 1-6h | 50 | 0 | 0/50 | 0,0% | — | — | — |
| Nordeste | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 18-24h | 34 | 0 | 0/34 | 0,0% | — | — | — |
| Nordeste | 24-42h | 22 | 0 | 0/22 | 0,0% | — | — | — |
| Norte | 0-1h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Norte | 1-6h | 50 | 0 | 0/50 | 0,0% | — | — | — |
| Norte | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 18-24h | 34 | 0 | 0/34 | 0,0% | — | — | — |
| Norte | 24-42h | 22 | 0 | 0/22 | 0,0% | — | — | — |
| Sudeste | 0-1h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Sudeste | 1-6h | 25 | 0 | 0/25 | 0,0% | — | — | — |
| Sudeste | 6-12h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 12-18h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 18-24h | 17 | 0 | 0/17 | 0,0% | — | — | — |
| Sudeste | 24-42h | 11 | 0 | 0/11 | 0,0% | — | — | — |
| Sul | 0-1h | 10 | 0 | 0/12 | 0,0% | — | — | — |
| Sul | 1-6h | 40 | 0 | 0/50 | 0,0% | — | — | — |
| Sul | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 18-24h | 34 | 0 | 0/34 | 0,0% | — | — | — |
| Sul | 24-42h | 22 | 0 | 0/22 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Rajada (km/h) | 0/75 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/75 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 0/51 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/51 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Rajada (km/h) | 0/33 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Precipitação (mm) | 0/33 | 0,0% | — | — |
| Nordeste | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Nordeste | 1-6h | Rajada (km/h) | 0/50 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Nordeste | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 0/34 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/34 | 0,0% | — | — |
| Nordeste | 24-42h | Rajada (km/h) | 0/22 | 0,0% | — | — |
| Nordeste | 24-42h | Precipitação (mm) | 0/22 | 0,0% | — | — |
| Norte | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Norte | 1-6h | Rajada (km/h) | 0/50 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Norte | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 0/34 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/34 | 0,0% | — | — |
| Norte | 24-42h | Rajada (km/h) | 0/22 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/22 | 0,0% | — | — |
| Sudeste | 0-1h | Rajada (km/h) | 0/6 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Sudeste | 1-6h | Rajada (km/h) | 0/25 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/25 | 0,0% | — | — |
| Sudeste | 6-12h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 12-18h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 0/17 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/17 | 0,0% | — | — |
| Sudeste | 24-42h | Rajada (km/h) | 0/11 | 0,0% | — | — |
| Sudeste | 24-42h | Precipitação (mm) | 0/11 | 0,0% | — | — |
| Sul | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Sul | 1-6h | Rajada (km/h) | 0/50 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Sul | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 0/34 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/34 | 0,0% | — | — |
| Sul | 24-42h | Rajada (km/h) | 0/22 | 0,0% | — | — |
| Sul | 24-42h | Precipitação (mm) | 0/22 | 0,0% | — | — |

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
| Centro-Oeste | 1-6h | 250 | 138 | 138/250 | 55,2% | 0,0852 | 7,35 | 7,87 |
| Centro-Oeste | 6-12h | 190 | 110 | 110/190 | 57,9% | 0,0845 | 8,75 | 8,75 |
| Centro-Oeste | 12-18h | 40 | 20 | 20/40 | 50,0% | 0,0555 | 17,60 | 17,60 |
| Centro-Oeste | 18-24h | 150 | 108 | 108/150 | 72,0% | 0,0212 | 4,29 | 6,51 |
| Nordeste | 0-1h | 60 | 18 | 18/60 | 30,0% | 0,0667 | 14,39 | 14,39 |
| Nordeste | 1-6h | 250 | 116 | 116/250 | 46,4% | 0,0872 | 18,15 | 18,15 |
| Nordeste | 6-12h | 190 | 96 | 96/190 | 50,5% | 0,0696 | 16,08 | 16,08 |
| Nordeste | 12-18h | 40 | 18 | 18/40 | 45,0% | 0,0448 | 13,50 | 13,50 |
| Nordeste | 18-24h | 150 | 91 | 91/150 | 60,7% | 0,0664 | 15,52 | 15,52 |
| Norte | 0-1h | 60 | 16 | 16/60 | 26,7% | 0,1653 | 15,62 | 17,12 |
| Norte | 1-6h | 250 | 110 | 110/250 | 44,0% | 0,2746 | 32,84 | 36,93 |
| Norte | 6-12h | 190 | 87 | 87/190 | 45,8% | 0,2398 | 28,06 | 33,51 |
| Norte | 12-18h | 40 | 16 | 16/40 | 40,0% | 0,0871 | 13,00 | 13,00 |
| Norte | 18-24h | 150 | 86 | 86/150 | 57,3% | 0,1163 | 12,28 | 16,70 |
| Sudeste | 0-1h | 60 | 20 | 20/60 | 33,3% | 0,1221 | 10,95 | 18,85 |
| Sudeste | 1-6h | 250 | 134 | 134/250 | 53,6% | 0,1015 | 12,43 | 12,90 |
| Sudeste | 6-12h | 190 | 109 | 109/190 | 57,4% | 0,1333 | 10,74 | 12,28 |
| Sudeste | 12-18h | 40 | 20 | 20/40 | 50,0% | 0,1351 | 12,05 | 15,65 |
| Sudeste | 18-24h | 150 | 102 | 102/150 | 68,0% | 0,0744 | 6,93 | 7,91 |
| Sul | 0-1h | 60 | 32 | 32/60 | 53,3% | 0,2972 | 44,41 | 44,41 |
| Sul | 1-6h | 250 | 169 | 169/250 | 67,6% | 0,3784 | 38,69 | 39,72 |
| Sul | 6-12h | 190 | 140 | 140/190 | 73,7% | 0,3782 | 39,67 | 41,13 |
| Sul | 12-18h | 40 | 20 | 20/40 | 50,0% | 0,1578 | 24,75 | 24,75 |
| Sul | 18-24h | 150 | 121 | 121/150 | 80,7% | 0,1451 | 23,93 | 23,93 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 24/60 | 40,0% | 7,16 | 2,92 |
| Centro-Oeste | 0-1h | Precipitação (mm) | 20/60 | 33,3% | 1,06 | -1,03 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 42/60 | 70,0% | 1,24 | 0,04 |
| Centro-Oeste | 0-1h | Vento · 10 min (km/h) | 42/60 | 70,0% | 4,29 | 2,35 |
| Centro-Oeste | 1-6h | Rajada (km/h) | 147/250 | 58,8% | 7,07 | 1,90 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 138/250 | 55,2% | 0,77 | -0,74 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 142/260 | 54,6% | 1,78 | 0,13 |
| Centro-Oeste | 1-6h | Vento · 10 min (km/h) | 142/260 | 54,6% | 3,82 | 1,41 |
| Centro-Oeste | 6-12h | Rajada (km/h) | 117/190 | 61,6% | 7,62 | 1,98 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 110/190 | 57,9% | 0,75 | -0,26 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 137/230 | 59,6% | 2,12 | 0,32 |
| Centro-Oeste | 6-12h | Vento · 10 min (km/h) | 137/230 | 59,6% | 3,63 | 1,74 |
| Centro-Oeste | 12-18h | Rajada (km/h) | 21/40 | 52,5% | 6,56 | -0,13 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 20/40 | 50,0% | 0,01 | 0,01 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 0/10 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Vento · 10 min (km/h) | 0/10 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 111/150 | 74,0% | 5,91 | 2,51 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 108/150 | 72,0% | 0,92 | -0,70 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 123/170 | 72,4% | 1,72 | 0,54 |
| Centro-Oeste | 18-24h | Vento · 10 min (km/h) | 123/170 | 72,4% | 3,68 | 1,88 |
| Nordeste | 0-1h | Rajada (km/h) | 20/60 | 33,3% | 6,67 | 4,50 |
| Nordeste | 0-1h | Precipitação (mm) | 18/60 | 30,0% | 0,06 | 0,06 |
| Nordeste | 0-1h | Temperatura (°C) | 40/60 | 66,7% | 1,14 | -0,16 |
| Nordeste | 0-1h | Vento · 10 min (km/h) | 40/60 | 66,7% | 5,31 | 3,88 |
| Nordeste | 1-6h | Rajada (km/h) | 132/250 | 52,8% | 7,08 | 5,23 |
| Nordeste | 1-6h | Precipitação (mm) | 116/250 | 46,4% | 0,07 | 0,07 |
| Nordeste | 1-6h | Temperatura (°C) | 126/260 | 48,5% | 1,26 | -0,14 |
| Nordeste | 1-6h | Vento · 10 min (km/h) | 126/260 | 48,5% | 5,17 | 3,60 |
| Nordeste | 6-12h | Rajada (km/h) | 107/190 | 56,3% | 6,72 | 5,16 |
| Nordeste | 6-12h | Precipitação (mm) | 96/190 | 50,5% | 0,07 | 0,07 |
| Nordeste | 6-12h | Temperatura (°C) | 123/230 | 53,5% | 1,40 | -0,11 |
| Nordeste | 6-12h | Vento · 10 min (km/h) | 123/230 | 53,5% | 4,82 | 3,83 |
| Nordeste | 12-18h | Rajada (km/h) | 20/40 | 50,0% | 6,21 | 5,60 |
| Nordeste | 12-18h | Precipitação (mm) | 18/40 | 45,0% | 0,06 | 0,06 |
| Nordeste | 12-18h | Temperatura (°C) | 0/10 | 0,0% | — | — |
| Nordeste | 12-18h | Vento · 10 min (km/h) | 0/10 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 104/150 | 69,3% | 7,00 | 5,36 |
| Nordeste | 18-24h | Precipitação (mm) | 91/150 | 60,7% | 0,04 | 0,04 |
| Nordeste | 18-24h | Temperatura (°C) | 114/170 | 67,1% | 1,41 | -0,23 |
| Nordeste | 18-24h | Vento · 10 min (km/h) | 114/170 | 67,1% | 5,12 | 4,49 |
| Norte | 0-1h | Rajada (km/h) | 26/60 | 43,3% | 7,24 | 5,12 |
| Norte | 0-1h | Precipitação (mm) | 16/60 | 26,7% | 0,24 | 0,05 |
| Norte | 0-1h | Temperatura (°C) | 43/60 | 71,7% | 1,44 | -0,95 |
| Norte | 0-1h | Vento · 10 min (km/h) | 43/60 | 71,7% | 3,96 | 2,07 |
| Norte | 1-6h | Rajada (km/h) | 150/250 | 60,0% | 8,40 | 5,48 |
| Norte | 1-6h | Precipitação (mm) | 110/250 | 44,0% | 0,21 | 0,07 |
| Norte | 1-6h | Temperatura (°C) | 143/260 | 55,0% | 1,41 | -0,73 |
| Norte | 1-6h | Vento · 10 min (km/h) | 143/260 | 55,0% | 4,32 | 2,75 |
| Norte | 6-12h | Rajada (km/h) | 120/190 | 63,2% | 8,11 | 5,51 |
| Norte | 6-12h | Precipitação (mm) | 87/190 | 45,8% | 0,27 | 0,19 |
| Norte | 6-12h | Temperatura (°C) | 139/230 | 60,4% | 1,57 | -1,17 |
| Norte | 6-12h | Vento · 10 min (km/h) | 139/230 | 60,4% | 4,32 | 2,57 |
| Norte | 12-18h | Rajada (km/h) | 20/40 | 50,0% | 5,58 | 4,14 |
| Norte | 12-18h | Precipitação (mm) | 16/40 | 40,0% | 0,26 | 0,26 |
| Norte | 12-18h | Temperatura (°C) | 0/10 | 0,0% | — | — |
| Norte | 12-18h | Vento · 10 min (km/h) | 0/10 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 108/150 | 72,0% | 7,55 | 5,87 |
| Norte | 18-24h | Precipitação (mm) | 86/150 | 57,3% | 0,21 | 0,10 |
| Norte | 18-24h | Temperatura (°C) | 119/170 | 70,0% | 1,20 | -0,70 |
| Norte | 18-24h | Vento · 10 min (km/h) | 119/170 | 70,0% | 4,15 | 3,11 |
| Sudeste | 0-1h | Rajada (km/h) | 20/60 | 33,3% | 10,62 | 1,30 |
| Sudeste | 0-1h | Precipitação (mm) | 20/60 | 33,3% | 0,18 | 0,04 |
| Sudeste | 0-1h | Temperatura (°C) | 42/60 | 70,0% | 0,93 | -0,26 |
| Sudeste | 0-1h | Vento · 10 min (km/h) | 42/60 | 70,0% | 3,43 | 0,95 |
| Sudeste | 1-6h | Rajada (km/h) | 137/250 | 54,8% | 8,05 | 3,77 |
| Sudeste | 1-6h | Precipitação (mm) | 134/250 | 53,6% | 0,33 | 0,10 |
| Sudeste | 1-6h | Temperatura (°C) | 129/260 | 49,6% | 1,35 | -0,38 |
| Sudeste | 1-6h | Vento · 10 min (km/h) | 129/260 | 49,6% | 3,73 | 1,02 |
| Sudeste | 6-12h | Rajada (km/h) | 110/190 | 57,9% | 9,77 | 2,95 |
| Sudeste | 6-12h | Precipitação (mm) | 109/190 | 57,4% | 0,39 | 0,13 |
| Sudeste | 6-12h | Temperatura (°C) | 126/230 | 54,8% | 1,49 | -0,10 |
| Sudeste | 6-12h | Vento · 10 min (km/h) | 126/230 | 54,8% | 4,59 | 1,68 |
| Sudeste | 12-18h | Rajada (km/h) | 20/40 | 50,0% | 9,91 | 2,29 |
| Sudeste | 12-18h | Precipitação (mm) | 20/40 | 50,0% | 0,11 | 0,06 |
| Sudeste | 12-18h | Temperatura (°C) | 0/10 | 0,0% | — | — |
| Sudeste | 12-18h | Vento · 10 min (km/h) | 0/10 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 104/150 | 69,3% | 8,64 | 5,32 |
| Sudeste | 18-24h | Precipitação (mm) | 102/150 | 68,0% | 0,08 | 0,00 |
| Sudeste | 18-24h | Temperatura (°C) | 114/170 | 67,1% | 1,06 | 0,19 |
| Sudeste | 18-24h | Vento · 10 min (km/h) | 114/170 | 67,1% | 3,95 | 1,84 |
| Sul | 0-1h | Rajada (km/h) | 32/60 | 53,3% | 7,59 | 5,81 |
| Sul | 0-1h | Precipitação (mm) | 32/60 | 53,3% | 0,42 | 0,42 |
| Sul | 0-1h | Temperatura (°C) | 46/60 | 76,7% | 1,19 | -0,05 |
| Sul | 0-1h | Vento · 10 min (km/h) | 46/60 | 76,7% | 5,93 | 3,43 |
| Sul | 1-6h | Rajada (km/h) | 169/250 | 67,6% | 10,26 | 7,76 |
| Sul | 1-6h | Precipitação (mm) | 169/250 | 67,6% | 1,48 | 0,87 |
| Sul | 1-6h | Temperatura (°C) | 162/260 | 62,3% | 1,28 | -0,19 |
| Sul | 1-6h | Vento · 10 min (km/h) | 161/260 | 61,9% | 5,88 | 3,88 |
| Sul | 6-12h | Rajada (km/h) | 140/190 | 73,7% | 11,81 | 9,05 |
| Sul | 6-12h | Precipitação (mm) | 140/190 | 73,7% | 1,05 | 0,34 |
| Sul | 6-12h | Temperatura (°C) | 163/230 | 70,9% | 1,31 | -0,33 |
| Sul | 6-12h | Vento · 10 min (km/h) | 162/230 | 70,4% | 6,86 | 5,04 |
| Sul | 12-18h | Rajada (km/h) | 20/40 | 50,0% | 9,49 | 5,28 |
| Sul | 12-18h | Precipitação (mm) | 20/40 | 50,0% | 0,30 | -0,23 |
| Sul | 12-18h | Temperatura (°C) | 0/10 | 0,0% | — | — |
| Sul | 12-18h | Vento · 10 min (km/h) | 0/10 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 121/150 | 80,7% | 10,05 | 7,12 |
| Sul | 18-24h | Precipitação (mm) | 121/150 | 80,7% | 0,19 | 0,18 |
| Sul | 18-24h | Temperatura (°C) | 131/170 | 77,1% | 1,41 | 0,03 |
| Sul | 18-24h | Vento · 10 min (km/h) | 131/170 | 77,1% | 6,03 | 4,05 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 24 | 0 | 0 | 0 | 24 | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 20 | 1 | 0 | 0 | 19 | 100,0 | 0,0 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 1 | 19 | 0,0 | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 147 | 0 | 3 | 4 | 140 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 138 | 5 | 20 | 5 | 108 | 50,0 | 80,0 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 5 | 0 | 5 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 138 | 0 | 0 | 5 | 133 | 0,0 | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 117 | 0 | 2 | 4 | 111 | 0,0 | 100,0 |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 110 | 6 | 21 | 2 | 81 | 75,0 | 77,8 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 110 | 0 | 1 | 3 | 106 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 21 | 0 | 0 | 0 | 21 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 20 | 0 | 4 | 0 | 16 | — | 100,0 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 111 | 0 | 1 | 0 | 110 | — | 100,0 |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 108 | 3 | 5 | 1 | 99 | 75,0 | 62,5 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 3 | 0 | 0 | 0 | 100,0 | 0,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 108 | 0 | 1 | 4 | 103 | 0,0 | 100,0 |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 0 | 19 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 18 | 0 | 3 | 0 | 15 | — | 100,0 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 132 | 0 | 7 | 0 | 125 | — | 100,0 |
| Nordeste | 1-6h | Chance ≥ 30% | 116 | 0 | 28 | 0 | 88 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 116 | 0 | 0 | 0 | 116 | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 107 | 0 | 6 | 1 | 100 | 0,0 | 100,0 |
| Nordeste | 6-12h | Chance ≥ 30% | 96 | 0 | 18 | 0 | 78 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 1 | 18 | 0,0 | 100,0 |
| Nordeste | 12-18h | Chance ≥ 30% | 18 | 0 | 2 | 0 | 16 | — | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 12-18h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 104 | 0 | 4 | 0 | 100 | — | 100,0 |
| Nordeste | 18-24h | Chance ≥ 30% | 91 | 0 | 16 | 0 | 75 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 91 | 0 | 0 | 0 | 91 | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 26 | 0 | 0 | 0 | 26 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 16 | 1 | 5 | 1 | 9 | 50,0 | 83,3 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 150 | 0 | 0 | 1 | 149 | 0,0 | — |
| Norte | 1-6h | Chance ≥ 30% | 110 | 5 | 56 | 3 | 46 | 62,5 | 91,8 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 21 | 2 | 19 | 0 | 0 | 100,0 | 90,5 |
| Norte | 1-6h | Volume ≥ 6 mm | 110 | 0 | 0 | 0 | 110 | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 120 | 0 | 0 | 1 | 119 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 87 | 2 | 43 | 4 | 38 | 33,3 | 95,6 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 10 | 0 | 10 | 0 | 0 | — | 100,0 |
| Norte | 6-12h | Volume ≥ 6 mm | 87 | 0 | 0 | 0 | 87 | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 16 | 0 | 5 | 1 | 10 | 0,0 | 100,0 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 108 | 0 | 0 | 0 | 108 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 86 | 2 | 23 | 4 | 57 | 33,3 | 92,0 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 86 | 0 | 1 | 0 | 85 | — | 100,0 |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 1 | 18 | 0,0 | 100,0 |
| Sudeste | 0-1h | Chance ≥ 30% | 20 | 1 | 5 | 1 | 13 | 50,0 | 83,3 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 137 | 0 | 5 | 4 | 128 | 0,0 | 100,0 |
| Sudeste | 1-6h | Chance ≥ 30% | 134 | 10 | 28 | 3 | 93 | 76,9 | 73,7 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 6 | 3 | 3 | 0 | 0 | 100,0 | 50,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 134 | 0 | 0 | 1 | 133 | 0,0 | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 110 | 0 | 4 | 4 | 102 | 0,0 | 100,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 109 | 9 | 25 | 5 | 70 | 64,3 | 73,5 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 2 | 3 | 0 | 0 | 100,0 | 60,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 109 | 0 | 2 | 1 | 106 | 0,0 | 100,0 |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 20 | 2 | 5 | 1 | 12 | 66,7 | 71,4 |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 104 | 0 | 1 | 1 | 102 | 0,0 | 100,0 |
| Sudeste | 18-24h | Chance ≥ 30% | 102 | 3 | 16 | 4 | 79 | 42,9 | 84,2 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 1 | 2 | 0 | 0 | 100,0 | 66,7 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 102 | 0 | 0 | 0 | 102 | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 32 | 0 | 0 | 0 | 32 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 32 | 0 | 21 | 0 | 11 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 169 | 1 | 5 | 2 | 161 | 33,3 | 83,3 |
| Sul | 1-6h | Chance ≥ 30% | 169 | 22 | 90 | 4 | 53 | 84,6 | 80,4 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 11 | 2 | 9 | 0 | 0 | 100,0 | 81,8 |
| Sul | 1-6h | Volume ≥ 6 mm | 169 | 1 | 9 | 2 | 157 | 33,3 | 90,0 |
| Sul | 6-12h | Rajada ≥ 45 km/h | 140 | 1 | 8 | 2 | 129 | 33,3 | 88,9 |
| Sul | 6-12h | Chance ≥ 30% | 140 | 13 | 76 | 3 | 48 | 81,2 | 85,4 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 12 | 2 | 10 | 0 | 0 | 100,0 | 83,3 |
| Sul | 6-12h | Volume ≥ 6 mm | 140 | 0 | 2 | 2 | 136 | 0,0 | 100,0 |
| Sul | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 20 | 2 | 7 | 0 | 11 | 100,0 | 77,8 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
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
| Centro-Oeste | 0-1h | Temperatura (°C) | 18/18 | 100,0% | 1,14 | -0,01 |
| Centro-Oeste | 0-1h | Vento (km/h) | 18/18 | 100,0% | 4,18 | -2,02 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 77/78 | 98,7% | 1,49 | -0,27 |
| Centro-Oeste | 1-6h | Vento (km/h) | 77/78 | 98,7% | 4,29 | -3,19 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 71/72 | 98,6% | 1,35 | -0,58 |
| Centro-Oeste | 6-12h | Vento (km/h) | 71/72 | 98,6% | 3,45 | -1,13 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 68/69 | 98,6% | 1,55 | -0,45 |
| Centro-Oeste | 12-18h | Vento (km/h) | 68/69 | 98,6% | 3,63 | -1,44 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 54/54 | 100,0% | 1,15 | -0,22 |
| Centro-Oeste | 18-24h | Vento (km/h) | 54/54 | 100,0% | 3,42 | -1,48 |
| Centro-Oeste | 24-42h | Temperatura (°C) | 36/36 | 100,0% | 0,85 | -0,30 |
| Centro-Oeste | 24-42h | Vento (km/h) | 36/36 | 100,0% | 3,92 | -1,64 |
| Nordeste | 0-1h | Temperatura (°C) | 12/24 | 50,0% | 1,59 | -1,59 |
| Nordeste | 0-1h | Vento (km/h) | 12/24 | 50,0% | 4,79 | -4,77 |
| Nordeste | 1-6h | Temperatura (°C) | 52/104 | 50,0% | 1,35 | -1,30 |
| Nordeste | 1-6h | Vento (km/h) | 52/104 | 50,0% | 4,65 | -3,68 |
| Nordeste | 6-12h | Temperatura (°C) | 48/96 | 50,0% | 1,05 | -0,96 |
| Nordeste | 6-12h | Vento (km/h) | 48/96 | 50,0% | 3,42 | -2,29 |
| Nordeste | 12-18h | Temperatura (°C) | 46/92 | 50,0% | 1,12 | -1,08 |
| Nordeste | 12-18h | Vento (km/h) | 46/92 | 50,0% | 2,99 | -1,87 |
| Nordeste | 18-24h | Temperatura (°C) | 36/72 | 50,0% | 1,18 | -1,15 |
| Nordeste | 18-24h | Vento (km/h) | 36/72 | 50,0% | 2,87 | -1,42 |
| Nordeste | 24-42h | Temperatura (°C) | 24/48 | 50,0% | 1,20 | -1,19 |
| Nordeste | 24-42h | Vento (km/h) | 24/48 | 50,0% | 3,61 | -2,73 |
| Norte | 0-1h | Temperatura (°C) | 12/12 | 100,0% | 1,24 | -0,74 |
| Norte | 0-1h | Vento (km/h) | 12/12 | 100,0% | 5,41 | -0,67 |
| Norte | 1-6h | Temperatura (°C) | 52/52 | 100,0% | 1,06 | -0,20 |
| Norte | 1-6h | Vento (km/h) | 52/52 | 100,0% | 4,18 | -3,02 |
| Norte | 6-12h | Temperatura (°C) | 48/48 | 100,0% | 1,24 | -0,79 |
| Norte | 6-12h | Vento (km/h) | 48/48 | 100,0% | 4,17 | -2,56 |
| Norte | 12-18h | Temperatura (°C) | 46/46 | 100,0% | 0,94 | -0,68 |
| Norte | 12-18h | Vento (km/h) | 46/46 | 100,0% | 3,99 | -2,58 |
| Norte | 18-24h | Temperatura (°C) | 36/36 | 100,0% | 0,99 | -0,62 |
| Norte | 18-24h | Vento (km/h) | 36/36 | 100,0% | 4,11 | -2,93 |
| Norte | 24-42h | Temperatura (°C) | 24/24 | 100,0% | 0,97 | -0,78 |
| Norte | 24-42h | Vento (km/h) | 24/24 | 100,0% | 4,16 | -3,06 |
| Sudeste | 0-1h | Temperatura (°C) | 12/18 | 66,7% | 2,07 | -1,15 |
| Sudeste | 0-1h | Vento (km/h) | 12/18 | 66,7% | 4,88 | -4,67 |
| Sudeste | 1-6h | Temperatura (°C) | 53/78 | 67,9% | 2,19 | -1,39 |
| Sudeste | 1-6h | Vento (km/h) | 53/78 | 67,9% | 7,84 | -7,60 |
| Sudeste | 6-12h | Temperatura (°C) | 51/72 | 70,8% | 1,86 | -0,70 |
| Sudeste | 6-12h | Vento (km/h) | 51/72 | 70,8% | 7,34 | -7,07 |
| Sudeste | 12-18h | Temperatura (°C) | 49/69 | 71,0% | 1,70 | 0,53 |
| Sudeste | 12-18h | Vento (km/h) | 49/69 | 71,0% | 7,68 | -7,22 |
| Sudeste | 18-24h | Temperatura (°C) | 36/54 | 66,7% | 1,45 | 0,41 |
| Sudeste | 18-24h | Vento (km/h) | 36/54 | 66,7% | 6,43 | -5,89 |
| Sudeste | 24-42h | Temperatura (°C) | 26/36 | 72,2% | 1,38 | 0,73 |
| Sudeste | 24-42h | Vento (km/h) | 26/36 | 72,2% | 6,04 | -4,94 |
| Sul | 0-1h | Temperatura (°C) | 14/24 | 58,3% | 0,88 | -0,01 |
| Sul | 0-1h | Vento (km/h) | 14/24 | 58,3% | 6,41 | -2,12 |
| Sul | 1-6h | Temperatura (°C) | 56/104 | 53,8% | 1,08 | -0,04 |
| Sul | 1-6h | Vento (km/h) | 56/104 | 53,8% | 5,33 | -1,16 |
| Sul | 6-12h | Temperatura (°C) | 60/96 | 62,5% | 1,48 | -0,61 |
| Sul | 6-12h | Vento (km/h) | 60/96 | 62,5% | 6,45 | -0,54 |
| Sul | 12-18h | Temperatura (°C) | 60/92 | 65,2% | 1,55 | -0,47 |
| Sul | 12-18h | Vento (km/h) | 60/92 | 65,2% | 6,11 | -0,01 |
| Sul | 18-24h | Temperatura (°C) | 45/72 | 62,5% | 1,49 | -0,32 |
| Sul | 18-24h | Vento (km/h) | 45/72 | 62,5% | 5,99 | 0,11 |
| Sul | 24-42h | Temperatura (°C) | 31/48 | 64,6% | 1,47 | -0,22 |
| Sul | 24-42h | Vento (km/h) | 31/48 | 64,6% | 6,21 | -0,33 |

</details>

## NOAA-GHCNh · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Norte | 1-6h | 25 | 0 | 0/25 | 0,0% | — | — | — |
| Norte | 6-12h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 12-18h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 18-24h | 17 | 0 | 0/17 | 0,0% | — | — | — |
| Norte | 24-42h | 11 | 0 | 0/11 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Norte | 0-1h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/25 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/17 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/11 | 0,0% | — | — |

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
| Centro-Oeste | 1-6h | 125 | 0 | 0/125 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 95 | 0 | 0/95 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 20 | 0 | 0/20 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 75 | 0 | 0/75 | 0,0% | — | — | — |
| Nordeste | 0-1h | 54 | 0 | 0/54 | 0,0% | — | — | — |
| Nordeste | 1-6h | 225 | 0 | 0/225 | 0,0% | — | — | — |
| Nordeste | 6-12h | 171 | 0 | 0/171 | 0,0% | — | — | — |
| Nordeste | 12-18h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Nordeste | 18-24h | 135 | 0 | 0/135 | 0,0% | — | — | — |
| Norte | 0-1h | 48 | 0 | 0/48 | 0,0% | — | — | — |
| Norte | 1-6h | 200 | 0 | 0/200 | 0,0% | — | — | — |
| Norte | 6-12h | 152 | 0 | 0/152 | 0,0% | — | — | — |
| Norte | 12-18h | 32 | 0 | 0/32 | 0,0% | — | — | — |
| Norte | 18-24h | 120 | 0 | 0/120 | 0,0% | — | — | — |
| Sudeste | 0-1h | 60 | 0 | 0/60 | 0,0% | — | — | — |
| Sudeste | 1-6h | 250 | 0 | 0/250 | 0,0% | — | — | — |
| Sudeste | 6-12h | 190 | 0 | 0/190 | 0,0% | — | — | — |
| Sudeste | 12-18h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Sudeste | 18-24h | 150 | 0 | 0/150 | 0,0% | — | — | — |
| Sul | 0-1h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Sul | 1-6h | 150 | 0 | 0/150 | 0,0% | — | — | — |
| Sul | 6-12h | 114 | 0 | 0/114 | 0,0% | — | — | — |
| Sul | 12-18h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Sul | 18-24h | 90 | 0 | 0/90 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/125 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/95 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/20 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/75 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/225 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/171 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/135 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/48 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/200 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/152 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/32 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/120 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/60 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/250 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/190 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/150 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/150 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/114 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/24 | 0,0% | — | — |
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
