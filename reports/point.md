# Tempo no Ponto · avaliação da previsão principal

Decisões desde 2026-11-20T14:13:45.347573+00:00 até 2026-12-20T14:13:45.347573+00:00 (corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos em locais públicos fixos.

[Métricas completas](latest.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PONTO.md)

## Cobertura por rede e painel

Cada grupo corresponde a uma região e uma faixa de antecedência nessa rede e painel. A tabela conta grupos com ao menos um par válido entre os grupos com oportunidades.

| Rede | Painel | Chance | Volume | Temperatura | Vento | Rajada |
|---|---|---:|---:|---:|---:|---:|
| CEMADEN | cemaden.csv | 25/25 | 25/25 | — | — | — |
| CEMADEN | extra.csv | 20/20 | 20/20 | — | — | — |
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
| Centro-Oeste | 0-1h | 24 | 20 | 20/24 | 83,3% | 0,1257 | 8,70 | 20,20 |
| Centro-Oeste | 1-6h | 92 | 84 | 84/92 | 91,3% | 0,1400 | 5,92 | 12,80 |
| Centro-Oeste | 6-12h | 80 | 80 | 80/80 | 100,0% | 0,1027 | 7,76 | 9,81 |
| Centro-Oeste | 12-18h | 12 | 12 | 12/12 | 100,0% | 0,0689 | 18,08 | 18,08 |
| Centro-Oeste | 18-24h | 56 | 48 | 48/56 | 85,7% | 0,0303 | 7,50 | 7,50 |
| Nordeste | 0-1h | 74 | 60 | 60/74 | 81,1% | 0,1687 | 25,95 | 25,95 |
| Nordeste | 1-6h | 272 | 244 | 244/272 | 89,7% | 0,1962 | 30,57 | 30,57 |
| Nordeste | 6-12h | 230 | 230 | 230/230 | 100,0% | 0,1372 | 23,32 | 23,32 |
| Nordeste | 12-18h | 32 | 32 | 32/32 | 100,0% | 0,0470 | 15,06 | 15,06 |
| Nordeste | 18-24h | 146 | 118 | 118/146 | 80,8% | 0,0699 | 18,42 | 18,42 |
| Norte | 0-1h | 74 | 60 | 60/74 | 81,1% | 0,1761 | 28,93 | 28,93 |
| Norte | 1-6h | 272 | 243 | 243/272 | 89,3% | 0,2085 | 31,17 | 31,17 |
| Norte | 6-12h | 230 | 229 | 229/230 | 99,6% | 0,1837 | 28,08 | 28,08 |
| Norte | 12-18h | 32 | 32 | 32/32 | 100,0% | 0,1022 | 7,84 | 13,97 |
| Norte | 18-24h | 146 | 118 | 118/146 | 80,8% | 0,0667 | 12,28 | 12,28 |
| Sudeste | 0-1h | 24 | 20 | 20/24 | 83,3% | 0,0809 | 16,25 | 16,25 |
| Sudeste | 1-6h | 92 | 84 | 84/92 | 91,3% | 0,0978 | 9,85 | 11,42 |
| Sudeste | 6-12h | 80 | 80 | 80/80 | 100,0% | 0,1210 | 15,69 | 18,34 |
| Sudeste | 12-18h | 12 | 12 | 12/12 | 100,0% | 0,1178 | -1,75 | 18,92 |
| Sudeste | 18-24h | 56 | 48 | 48/56 | 85,7% | 0,0656 | 2,04 | 3,54 |
| Sul | 0-1h | 24 | 20 | 20/24 | 83,3% | 0,3436 | 43,60 | 43,60 |
| Sul | 1-6h | 92 | 84 | 84/92 | 91,3% | 0,3371 | 37,01 | 37,63 |
| Sul | 6-12h | 80 | 80 | 80/80 | 100,0% | 0,3520 | 38,82 | 40,58 |
| Sul | 12-18h | 12 | 12 | 12/12 | 100,0% | 0,1249 | 25,00 | 25,00 |
| Sul | 18-24h | 56 | 48 | 48/56 | 85,7% | 0,0450 | 14,65 | 14,65 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 20/24 | 83,3% | 0,77 | -0,48 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 84/92 | 91,3% | 0,98 | -0,82 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 80/80 | 100,0% | 1,41 | -0,73 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 12/12 | 100,0% | 0,03 | 0,03 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 48/56 | 85,7% | 0,44 | 0,40 |
| Nordeste | 0-1h | Precipitação (mm) | 60/74 | 81,1% | 0,10 | 0,10 |
| Nordeste | 1-6h | Precipitação (mm) | 244/272 | 89,7% | 0,11 | 0,11 |
| Nordeste | 6-12h | Precipitação (mm) | 230/230 | 100,0% | 0,06 | 0,06 |
| Nordeste | 12-18h | Precipitação (mm) | 32/32 | 100,0% | 0,12 | 0,12 |
| Nordeste | 18-24h | Precipitação (mm) | 118/146 | 80,8% | 0,10 | 0,10 |
| Norte | 0-1h | Precipitação (mm) | 60/74 | 81,1% | 0,12 | 0,12 |
| Norte | 1-6h | Precipitação (mm) | 243/272 | 89,3% | 0,24 | 0,12 |
| Norte | 6-12h | Precipitação (mm) | 229/230 | 99,6% | 0,35 | 0,07 |
| Norte | 12-18h | Precipitação (mm) | 32/32 | 100,0% | 0,29 | 0,09 |
| Norte | 18-24h | Precipitação (mm) | 118/146 | 80,8% | 0,36 | -0,06 |
| Sudeste | 0-1h | Precipitação (mm) | 20/24 | 83,3% | 0,33 | 0,33 |
| Sudeste | 1-6h | Precipitação (mm) | 84/92 | 91,3% | 0,44 | -0,23 |
| Sudeste | 6-12h | Precipitação (mm) | 80/80 | 100,0% | 0,29 | 0,06 |
| Sudeste | 12-18h | Precipitação (mm) | 12/12 | 100,0% | 0,08 | -0,05 |
| Sudeste | 18-24h | Precipitação (mm) | 48/56 | 85,7% | 0,14 | -0,14 |
| Sul | 0-1h | Precipitação (mm) | 20/24 | 83,3% | 0,25 | 0,25 |
| Sul | 1-6h | Precipitação (mm) | 84/92 | 91,3% | 0,59 | 0,42 |
| Sul | 6-12h | Precipitação (mm) | 80/80 | 100,0% | 0,66 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 12/12 | 100,0% | 0,01 | 0,01 |
| Sul | 18-24h | Precipitação (mm) | 48/56 | 85,7% | 0,01 | 0,01 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 20 | 1 | 3 | 1 | 15 | 50,0 | 75,0 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 1 | 1 | 0 | 0 | 100,0 | 50,0 |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 1 | 19 | 0,0 | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 84 | 6 | 14 | 5 | 59 | 54,5 | 70,0 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 3 | 1 | 2 | 0 | 0 | 100,0 | 66,7 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 84 | 0 | 0 | 4 | 80 | 0,0 | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 80 | 7 | 13 | 3 | 57 | 70,0 | 65,0 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 3 | 2 | 1 | 0 | 0 | 100,0 | 33,3 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 1 | 5 | 74 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 12 | 0 | 4 | 0 | 8 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 48 | 1 | 5 | 0 | 42 | 100,0 | 83,3 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 48 | 0 | 1 | 0 | 47 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 60 | 1 | 20 | 0 | 39 | 100,0 | 95,2 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 60 | 0 | 0 | 0 | 60 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 244 | 1 | 98 | 0 | 145 | 100,0 | 99,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 16 | 0 | 16 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 244 | 0 | 0 | 0 | 244 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 230 | 1 | 62 | 0 | 167 | 100,0 | 98,4 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 230 | 0 | 0 | 0 | 230 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 32 | 0 | 4 | 0 | 28 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 118 | 0 | 29 | 0 | 89 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Volume ≥ 6 mm | 118 | 0 | 0 | 0 | 118 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 60 | 0 | 23 | 0 | 37 | — | 100,0 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 60 | 0 | 0 | 0 | 60 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 243 | 6 | 99 | 1 | 137 | 85,7 | 94,3 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 27 | 1 | 26 | 0 | 0 | 100,0 | 96,3 |
| Norte | 1-6h | Volume ≥ 6 mm | 243 | 0 | 1 | 1 | 241 | 0,0 | 100,0 |
| Norte | 6-12h | Chance ≥ 30% | 229 | 8 | 89 | 1 | 131 | 88,9 | 91,8 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 19 | 1 | 18 | 0 | 0 | 100,0 | 94,7 |
| Norte | 6-12h | Volume ≥ 6 mm | 229 | 0 | 2 | 4 | 223 | 0,0 | 100,0 |
| Norte | 12-18h | Chance ≥ 30% | 32 | 2 | 6 | 1 | 23 | 66,7 | 75,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 118 | 5 | 27 | 0 | 86 | 100,0 | 84,4 |
| Norte | 18-24h | Volume ≥ 6 mm | 118 | 0 | 0 | 3 | 115 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 20 | 0 | 5 | 0 | 15 | — | 100,0 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 84 | 5 | 15 | 2 | 62 | 71,4 | 75,0 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 7 | 2 | 5 | 0 | 0 | 100,0 | 71,4 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 84 | 1 | 0 | 0 | 83 | 100,0 | 0,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 80 | 3 | 20 | 2 | 55 | 60,0 | 87,0 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 1 | 4 | 0 | 0 | 100,0 | 80,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 12 | 1 | 2 | 1 | 8 | 50,0 | 66,7 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 48 | 0 | 3 | 3 | 42 | 0,0 | 100,0 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 48 | 0 | 0 | 0 | 48 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 20 | 0 | 11 | 0 | 9 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 84 | 6 | 41 | 3 | 34 | 66,7 | 87,2 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Sul | 1-6h | Volume ≥ 6 mm | 84 | 0 | 0 | 0 | 84 | — | — |
| Sul | 6-12h | Chance ≥ 30% | 80 | 5 | 43 | 3 | 29 | 62,5 | 89,6 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 7 | 2 | 5 | 0 | 0 | 100,0 | 71,4 |
| Sul | 6-12h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 12 | 0 | 4 | 0 | 8 | — | 100,0 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 48 | 0 | 9 | 0 | 39 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 48 | 0 | 0 | 0 | 48 | — | — |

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
| Centro-Oeste | 12-18h | 48 | 15 | 15/48 | 31,2% | 0,0906 | -1,27 | 9,13 |
| Nordeste | 0-1h | 6 | 6 | 6/6 | 100,0% | 0,0286 | 9,67 | 9,67 |
| Nordeste | 1-6h | 30 | 30 | 30/30 | 100,0% | 0,0470 | 11,67 | 11,67 |
| Nordeste | 6-12h | 36 | 36 | 36/36 | 100,0% | 0,0790 | 11,75 | 11,75 |
| Nordeste | 12-18h | 18 | 6 | 6/18 | 33,3% | 0,0760 | 13,83 | 13,83 |
| Norte | 0-1h | 6 | 5 | 5/6 | 83,3% | 0,0288 | 9,80 | 9,80 |
| Norte | 1-6h | 30 | 27 | 27/30 | 90,0% | 0,0403 | 13,81 | 13,81 |
| Norte | 6-12h | 36 | 35 | 35/36 | 97,2% | 0,0569 | 11,20 | 14,23 |
| Norte | 12-18h | 18 | 6 | 6/18 | 33,3% | 0,0504 | 18,00 | 18,00 |
| Sudeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1067 | 3,94 | 20,94 |
| Sudeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,0854 | 1,08 | 5,72 |
| Sudeste | 6-12h | 96 | 96 | 96/96 | 100,0% | 0,0315 | -1,19 | 2,79 |
| Sudeste | 12-18h | 48 | 16 | 16/48 | 33,3% | 0,0636 | -5,12 | 6,62 |
| Sul | 0-1h | 16 | 14 | 14/16 | 87,5% | 0,1301 | 23,07 | 23,07 |
| Sul | 1-6h | 80 | 73 | 73/80 | 91,2% | 0,0575 | 14,30 | 15,62 |
| Sul | 6-12h | 96 | 90 | 90/96 | 93,8% | 0,1541 | 22,76 | 22,91 |
| Sul | 12-18h | 48 | 15 | 15/48 | 31,2% | 0,1761 | 30,27 | 30,27 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | -0,04 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,06 | -0,03 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 94/96 | 97,9% | 0,10 | 0,02 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 15/48 | 31,2% | 0,13 | 0,11 |
| Nordeste | 0-1h | Precipitação (mm) | 6/6 | 100,0% | 0,02 | 0,02 |
| Nordeste | 1-6h | Precipitação (mm) | 30/30 | 100,0% | 0,00 | 0,00 |
| Nordeste | 6-12h | Precipitação (mm) | 36/36 | 100,0% | 0,01 | 0,01 |
| Nordeste | 12-18h | Precipitação (mm) | 6/18 | 33,3% | 0,00 | 0,00 |
| Norte | 0-1h | Precipitação (mm) | 5/6 | 83,3% | 0,00 | 0,00 |
| Norte | 1-6h | Precipitação (mm) | 27/30 | 90,0% | 0,02 | 0,02 |
| Norte | 6-12h | Precipitação (mm) | 35/36 | 97,2% | 0,45 | 0,23 |
| Norte | 12-18h | Precipitação (mm) | 6/18 | 33,3% | 0,10 | 0,10 |
| Sudeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,37 | -0,36 |
| Sudeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,30 | 0,08 |
| Sudeste | 6-12h | Precipitação (mm) | 96/96 | 100,0% | 0,01 | 0,00 |
| Sudeste | 12-18h | Precipitação (mm) | 16/48 | 33,3% | 0,06 | 0,03 |
| Sul | 0-1h | Precipitação (mm) | 14/16 | 87,5% | 0,11 | 0,02 |
| Sul | 1-6h | Precipitação (mm) | 73/80 | 91,2% | 0,19 | 0,18 |
| Sul | 6-12h | Precipitação (mm) | 90/96 | 93,8% | 0,46 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 15/48 | 31,2% | 1,08 | 1,08 |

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
| Centro-Oeste | 12-18h | Chance ≥ 30% | 15 | 0 | 1 | 1 | 13 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 15 | 0 | 0 | 0 | 15 | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 6 | 0 | 1 | 0 | 5 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 30 | 0 | 6 | 0 | 24 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 36 | 0 | 6 | 0 | 30 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 36 | 0 | 0 | 0 | 36 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 6 | 0 | 1 | 0 | 5 | — | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 5 | 0 | 1 | 0 | 4 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 5 | 0 | 0 | 0 | 5 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 27 | 0 | 8 | 0 | 19 | — | 100,0 |
| Norte | 1-6h | Volume ≥ 6 mm | 27 | 0 | 0 | 0 | 27 | — | — |
| Norte | 6-12h | Chance ≥ 30% | 35 | 2 | 3 | 0 | 30 | 100,0 | 60,0 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 35 | 0 | 0 | 0 | 35 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 6 | 0 | 2 | 0 | 4 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 2 | 4 | 1 | 9 | 66,7 | 66,7 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 1 | 0 | 0 | 0 | 100,0 | 0,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 80 | 2 | 4 | 6 | 68 | 25,0 | 66,7 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 96 | 0 | 0 | 3 | 93 | 0,0 | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 16 | 0 | 0 | 1 | 15 | 0,0 | — |
| Sudeste | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 14 | 1 | 7 | 0 | 6 | 100,0 | 87,5 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 14 | 0 | 0 | 0 | 14 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 73 | 2 | 17 | 0 | 54 | 100,0 | 89,5 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 73 | 0 | 1 | 0 | 72 | — | 100,0 |
| Sul | 6-12h | Chance ≥ 30% | 90 | 0 | 30 | 2 | 58 | 0,0 | 100,0 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 6-12h | Volume ≥ 6 mm | 90 | 0 | 1 | 0 | 89 | — | 100,0 |
| Sul | 12-18h | Chance ≥ 30% | 15 | 1 | 6 | 0 | 8 | 100,0 | 85,7 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 15 | 0 | 1 | 0 | 14 | — | 100,0 |

</details>

## INMET · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 63 | 0 | 0/63 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 45 | 0 | 0/45 | 0,0% | — | — | — |
| Centro-Oeste | 24-42h | 27 | 0 | 0/27 | 0,0% | — | — | — |
| Nordeste | 0-1h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Nordeste | 1-6h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 12-18h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Nordeste | 18-24h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Nordeste | 24-42h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Norte | 0-1h | 12 | 0 | 0/12 | 0,0% | — | — | — |
| Norte | 1-6h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 12-18h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Norte | 18-24h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Norte | 24-42h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Sudeste | 0-1h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Sudeste | 1-6h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 6-12h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 12-18h | 21 | 0 | 0/21 | 0,0% | — | — | — |
| Sudeste | 18-24h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Sudeste | 24-42h | 9 | 0 | 0/9 | 0,0% | — | — | — |
| Sul | 0-1h | 10 | 0 | 0/12 | 0,0% | — | — | — |
| Sul | 1-6h | 40 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 6-12h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 12-18h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Sul | 18-24h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sul | 24-42h | 18 | 0 | 0/18 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Rajada (km/h) | 0/63 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/63 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 0/45 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/45 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Rajada (km/h) | 0/27 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Precipitação (mm) | 0/27 | 0,0% | — | — |
| Nordeste | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Nordeste | 1-6h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 12-18h | Rajada (km/h) | 0/42 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 0/30 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Nordeste | 24-42h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Nordeste | 24-42h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Norte | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Norte | 1-6h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 12-18h | Rajada (km/h) | 0/42 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 0/30 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Norte | 24-42h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Sudeste | 0-1h | Rajada (km/h) | 0/6 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Sudeste | 1-6h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 6-12h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 12-18h | Rajada (km/h) | 0/21 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/21 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 0/15 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Sudeste | 24-42h | Rajada (km/h) | 0/9 | 0,0% | — | — |
| Sudeste | 24-42h | Precipitação (mm) | 0/9 | 0,0% | — | — |
| Sul | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Sul | 1-6h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 6-12h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 12-18h | Rajada (km/h) | 0/42 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 0/30 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sul | 24-42h | Rajada (km/h) | 0/18 | 0,0% | — | — |
| Sul | 24-42h | Precipitação (mm) | 0/18 | 0,0% | — | — |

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
| Centro-Oeste | 0-1h | 60 | 20 | 20/60 | 33,3% | 0,0141 | 7,15 | 7,95 |
| Centro-Oeste | 1-6h | 230 | 128 | 128/230 | 55,7% | 0,0898 | 7,20 | 9,06 |
| Centro-Oeste | 6-12h | 190 | 110 | 110/190 | 57,9% | 0,0845 | 8,75 | 8,75 |
| Centro-Oeste | 12-18h | 30 | 20 | 20/30 | 66,7% | 0,0555 | 17,60 | 17,60 |
| Centro-Oeste | 18-24h | 140 | 98 | 98/140 | 70,0% | 0,0207 | 4,33 | 5,98 |
| Nordeste | 0-1h | 60 | 18 | 18/60 | 30,0% | 0,0667 | 14,39 | 14,39 |
| Nordeste | 1-6h | 230 | 108 | 108/230 | 47,0% | 0,0871 | 17,90 | 17,90 |
| Nordeste | 6-12h | 190 | 96 | 96/190 | 50,5% | 0,0696 | 16,08 | 16,08 |
| Nordeste | 12-18h | 30 | 18 | 18/30 | 60,0% | 0,0448 | 13,50 | 13,50 |
| Nordeste | 18-24h | 140 | 83 | 83/140 | 59,3% | 0,0565 | 13,66 | 13,66 |
| Norte | 0-1h | 60 | 16 | 16/60 | 26,7% | 0,1653 | 15,62 | 17,12 |
| Norte | 1-6h | 230 | 102 | 102/230 | 44,3% | 0,2724 | 31,73 | 36,18 |
| Norte | 6-12h | 190 | 87 | 87/190 | 45,8% | 0,2398 | 28,06 | 33,51 |
| Norte | 12-18h | 30 | 16 | 16/30 | 53,3% | 0,0871 | 13,00 | 13,00 |
| Norte | 18-24h | 140 | 78 | 78/140 | 55,7% | 0,1024 | 9,08 | 14,00 |
| Sudeste | 0-1h | 60 | 20 | 20/60 | 33,3% | 0,1221 | 10,95 | 18,85 |
| Sudeste | 1-6h | 230 | 124 | 124/230 | 53,9% | 0,0963 | 12,33 | 12,83 |
| Sudeste | 6-12h | 190 | 109 | 109/190 | 57,4% | 0,1333 | 10,74 | 12,28 |
| Sudeste | 12-18h | 30 | 20 | 20/30 | 66,7% | 0,1351 | 12,05 | 15,65 |
| Sudeste | 18-24h | 140 | 92 | 92/140 | 65,7% | 0,0636 | 6,67 | 7,26 |
| Sul | 0-1h | 60 | 32 | 32/60 | 53,3% | 0,2972 | 44,41 | 44,41 |
| Sul | 1-6h | 230 | 159 | 159/230 | 69,1% | 0,3751 | 37,48 | 38,57 |
| Sul | 6-12h | 190 | 140 | 140/190 | 73,7% | 0,3782 | 39,67 | 41,13 |
| Sul | 12-18h | 30 | 20 | 20/30 | 66,7% | 0,1578 | 24,75 | 24,75 |
| Sul | 18-24h | 140 | 111 | 111/140 | 79,3% | 0,1118 | 19,95 | 19,95 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 24/60 | 40,0% | 7,16 | 2,92 |
| Centro-Oeste | 0-1h | Precipitação (mm) | 20/60 | 33,3% | 1,06 | -1,03 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 42/60 | 70,0% | 1,24 | 0,04 |
| Centro-Oeste | 0-1h | Vento · 10 min (km/h) | 42/60 | 70,0% | 4,29 | 2,35 |
| Centro-Oeste | 1-6h | Rajada (km/h) | 136/230 | 59,1% | 7,11 | 1,75 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 128/230 | 55,7% | 0,51 | -0,48 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 131/240 | 54,6% | 1,80 | 0,14 |
| Centro-Oeste | 1-6h | Vento · 10 min (km/h) | 131/240 | 54,6% | 3,91 | 1,60 |
| Centro-Oeste | 6-12h | Rajada (km/h) | 117/190 | 61,6% | 7,62 | 1,98 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 110/190 | 57,9% | 0,75 | -0,26 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 137/220 | 62,3% | 2,12 | 0,32 |
| Centro-Oeste | 6-12h | Vento · 10 min (km/h) | 137/220 | 62,3% | 3,63 | 1,74 |
| Centro-Oeste | 12-18h | Rajada (km/h) | 21/30 | 70,0% | 6,56 | -0,13 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 20/30 | 66,7% | 0,01 | 0,01 |
| Centro-Oeste | 18-24h | Rajada (km/h) | 100/140 | 71,4% | 5,87 | 2,26 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 98/140 | 70,0% | 0,59 | -0,35 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 112/160 | 70,0% | 1,71 | 0,53 |
| Centro-Oeste | 18-24h | Vento · 10 min (km/h) | 112/160 | 70,0% | 3,80 | 2,01 |
| Nordeste | 0-1h | Rajada (km/h) | 20/60 | 33,3% | 6,67 | 4,50 |
| Nordeste | 0-1h | Precipitação (mm) | 18/60 | 30,0% | 0,06 | 0,06 |
| Nordeste | 0-1h | Temperatura (°C) | 40/60 | 66,7% | 1,14 | -0,16 |
| Nordeste | 0-1h | Vento · 10 min (km/h) | 40/60 | 66,7% | 5,31 | 3,88 |
| Nordeste | 1-6h | Rajada (km/h) | 123/230 | 53,5% | 7,04 | 5,06 |
| Nordeste | 1-6h | Precipitação (mm) | 108/230 | 47,0% | 0,07 | 0,07 |
| Nordeste | 1-6h | Temperatura (°C) | 117/240 | 48,8% | 1,25 | -0,16 |
| Nordeste | 1-6h | Vento · 10 min (km/h) | 117/240 | 48,8% | 5,16 | 3,47 |
| Nordeste | 6-12h | Rajada (km/h) | 107/190 | 56,3% | 6,72 | 5,16 |
| Nordeste | 6-12h | Precipitação (mm) | 96/190 | 50,5% | 0,07 | 0,07 |
| Nordeste | 6-12h | Temperatura (°C) | 123/220 | 55,9% | 1,40 | -0,11 |
| Nordeste | 6-12h | Vento · 10 min (km/h) | 123/220 | 55,9% | 4,82 | 3,83 |
| Nordeste | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 6,21 | 5,60 |
| Nordeste | 12-18h | Precipitação (mm) | 18/30 | 60,0% | 0,06 | 0,06 |
| Nordeste | 18-24h | Rajada (km/h) | 95/140 | 67,9% | 6,96 | 5,17 |
| Nordeste | 18-24h | Precipitação (mm) | 83/140 | 59,3% | 0,04 | 0,04 |
| Nordeste | 18-24h | Temperatura (°C) | 105/160 | 65,6% | 1,40 | -0,24 |
| Nordeste | 18-24h | Vento · 10 min (km/h) | 105/160 | 65,6% | 5,07 | 4,39 |
| Norte | 0-1h | Rajada (km/h) | 26/60 | 43,3% | 7,24 | 5,12 |
| Norte | 0-1h | Precipitação (mm) | 16/60 | 26,7% | 0,24 | 0,05 |
| Norte | 0-1h | Temperatura (°C) | 43/60 | 71,7% | 1,44 | -0,95 |
| Norte | 0-1h | Vento · 10 min (km/h) | 43/60 | 71,7% | 3,96 | 2,07 |
| Norte | 1-6h | Rajada (km/h) | 139/230 | 60,4% | 8,26 | 5,11 |
| Norte | 1-6h | Precipitação (mm) | 102/230 | 44,3% | 0,21 | 0,06 |
| Norte | 1-6h | Temperatura (°C) | 132/240 | 55,0% | 1,40 | -0,76 |
| Norte | 1-6h | Vento · 10 min (km/h) | 132/240 | 55,0% | 4,26 | 2,67 |
| Norte | 6-12h | Rajada (km/h) | 120/190 | 63,2% | 8,11 | 5,51 |
| Norte | 6-12h | Precipitação (mm) | 87/190 | 45,8% | 0,27 | 0,19 |
| Norte | 6-12h | Temperatura (°C) | 139/220 | 63,2% | 1,57 | -1,17 |
| Norte | 6-12h | Vento · 10 min (km/h) | 139/220 | 63,2% | 4,32 | 2,57 |
| Norte | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 5,58 | 4,14 |
| Norte | 12-18h | Precipitação (mm) | 16/30 | 53,3% | 0,26 | 0,26 |
| Norte | 18-24h | Rajada (km/h) | 97/140 | 69,3% | 7,21 | 5,34 |
| Norte | 18-24h | Precipitação (mm) | 78/140 | 55,7% | 0,22 | 0,09 |
| Norte | 18-24h | Temperatura (°C) | 108/160 | 67,5% | 1,10 | -0,70 |
| Norte | 18-24h | Vento · 10 min (km/h) | 108/160 | 67,5% | 4,07 | 3,05 |
| Sudeste | 0-1h | Rajada (km/h) | 20/60 | 33,3% | 10,62 | 1,30 |
| Sudeste | 0-1h | Precipitação (mm) | 20/60 | 33,3% | 0,18 | 0,04 |
| Sudeste | 0-1h | Temperatura (°C) | 42/60 | 70,0% | 0,93 | -0,26 |
| Sudeste | 0-1h | Vento · 10 min (km/h) | 42/60 | 70,0% | 3,43 | 0,95 |
| Sudeste | 1-6h | Rajada (km/h) | 127/230 | 55,2% | 8,00 | 3,42 |
| Sudeste | 1-6h | Precipitação (mm) | 124/230 | 53,9% | 0,34 | 0,09 |
| Sudeste | 1-6h | Temperatura (°C) | 119/240 | 49,6% | 1,30 | -0,32 |
| Sudeste | 1-6h | Vento · 10 min (km/h) | 119/240 | 49,6% | 3,83 | 1,04 |
| Sudeste | 6-12h | Rajada (km/h) | 110/190 | 57,9% | 9,77 | 2,95 |
| Sudeste | 6-12h | Precipitação (mm) | 109/190 | 57,4% | 0,39 | 0,13 |
| Sudeste | 6-12h | Temperatura (°C) | 126/220 | 57,3% | 1,49 | -0,10 |
| Sudeste | 6-12h | Vento · 10 min (km/h) | 126/220 | 57,3% | 4,59 | 1,68 |
| Sudeste | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 9,91 | 2,29 |
| Sudeste | 12-18h | Precipitação (mm) | 20/30 | 66,7% | 0,11 | 0,06 |
| Sudeste | 18-24h | Rajada (km/h) | 94/140 | 67,1% | 8,71 | 5,07 |
| Sudeste | 18-24h | Precipitação (mm) | 92/140 | 65,7% | 0,07 | -0,01 |
| Sudeste | 18-24h | Temperatura (°C) | 104/160 | 65,0% | 1,01 | 0,28 |
| Sudeste | 18-24h | Vento · 10 min (km/h) | 104/160 | 65,0% | 4,04 | 1,97 |
| Sul | 0-1h | Rajada (km/h) | 32/60 | 53,3% | 7,59 | 5,81 |
| Sul | 0-1h | Precipitação (mm) | 32/60 | 53,3% | 0,42 | 0,42 |
| Sul | 0-1h | Temperatura (°C) | 46/60 | 76,7% | 1,19 | -0,05 |
| Sul | 0-1h | Vento · 10 min (km/h) | 46/60 | 76,7% | 5,93 | 3,43 |
| Sul | 1-6h | Rajada (km/h) | 159/230 | 69,1% | 10,41 | 7,75 |
| Sul | 1-6h | Precipitação (mm) | 159/230 | 69,1% | 1,51 | 0,86 |
| Sul | 1-6h | Temperatura (°C) | 152/240 | 63,3% | 1,25 | -0,15 |
| Sul | 1-6h | Vento · 10 min (km/h) | 151/240 | 62,9% | 5,97 | 3,84 |
| Sul | 6-12h | Rajada (km/h) | 140/190 | 73,7% | 11,81 | 9,05 |
| Sul | 6-12h | Precipitação (mm) | 140/190 | 73,7% | 1,05 | 0,34 |
| Sul | 6-12h | Temperatura (°C) | 163/220 | 74,1% | 1,31 | -0,33 |
| Sul | 6-12h | Vento · 10 min (km/h) | 162/220 | 73,6% | 6,86 | 5,04 |
| Sul | 12-18h | Rajada (km/h) | 20/30 | 66,7% | 9,49 | 5,28 |
| Sul | 12-18h | Precipitação (mm) | 20/30 | 66,7% | 0,30 | -0,23 |
| Sul | 18-24h | Rajada (km/h) | 111/140 | 79,3% | 9,65 | 6,56 |
| Sul | 18-24h | Precipitação (mm) | 111/140 | 79,3% | 0,17 | 0,16 |
| Sul | 18-24h | Temperatura (°C) | 121/160 | 75,6% | 1,33 | 0,11 |
| Sul | 18-24h | Vento · 10 min (km/h) | 121/160 | 75,6% | 5,93 | 3,95 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 24 | 0 | 0 | 0 | 24 | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 20 | 1 | 0 | 0 | 19 | 100,0 | 0,0 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 1 | 19 | 0,0 | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 136 | 0 | 3 | 4 | 129 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 128 | 4 | 20 | 5 | 99 | 44,4 | 83,3 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 5 | 0 | 5 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 128 | 0 | 0 | 4 | 124 | 0,0 | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 117 | 0 | 2 | 4 | 111 | 0,0 | 100,0 |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 110 | 6 | 21 | 2 | 81 | 75,0 | 77,8 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 110 | 0 | 1 | 3 | 106 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 21 | 0 | 0 | 0 | 21 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 20 | 0 | 4 | 0 | 16 | — | 100,0 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 100 | 0 | 1 | 0 | 99 | — | 100,0 |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 98 | 2 | 5 | 1 | 90 | 66,7 | 71,4 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 2 | 2 | 0 | 0 | 0 | 100,0 | 0,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 98 | 0 | 1 | 3 | 94 | 0,0 | 100,0 |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 0 | 19 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 18 | 0 | 3 | 0 | 15 | — | 100,0 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 123 | 0 | 6 | 0 | 117 | — | 100,0 |
| Nordeste | 1-6h | Chance ≥ 30% | 108 | 0 | 26 | 0 | 82 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 108 | 0 | 0 | 0 | 108 | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 107 | 0 | 6 | 1 | 100 | 0,0 | 100,0 |
| Nordeste | 6-12h | Chance ≥ 30% | 96 | 0 | 18 | 0 | 78 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 1 | 18 | 0,0 | 100,0 |
| Nordeste | 12-18h | Chance ≥ 30% | 18 | 0 | 2 | 0 | 16 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 95 | 0 | 3 | 0 | 92 | — | 100,0 |
| Nordeste | 18-24h | Chance ≥ 30% | 83 | 0 | 10 | 0 | 73 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 83 | 0 | 0 | 0 | 83 | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 26 | 0 | 0 | 0 | 26 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 16 | 1 | 5 | 1 | 9 | 50,0 | 83,3 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 139 | 0 | 0 | 1 | 138 | 0,0 | — |
| Norte | 1-6h | Chance ≥ 30% | 102 | 5 | 51 | 3 | 43 | 62,5 | 91,1 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 20 | 2 | 18 | 0 | 0 | 100,0 | 90,0 |
| Norte | 1-6h | Volume ≥ 6 mm | 102 | 0 | 0 | 0 | 102 | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 120 | 0 | 0 | 1 | 119 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 87 | 2 | 43 | 4 | 38 | 33,3 | 95,6 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 10 | 0 | 10 | 0 | 0 | — | 100,0 |
| Norte | 6-12h | Volume ≥ 6 mm | 87 | 0 | 0 | 0 | 87 | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 16 | 0 | 5 | 1 | 10 | 0,0 | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 97 | 0 | 0 | 0 | 97 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 78 | 2 | 17 | 4 | 55 | 33,3 | 89,5 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 78 | 0 | 1 | 0 | 77 | — | 100,0 |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 1 | 18 | 0,0 | 100,0 |
| Sudeste | 0-1h | Chance ≥ 30% | 20 | 1 | 5 | 1 | 13 | 50,0 | 83,3 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 127 | 0 | 4 | 4 | 119 | 0,0 | 100,0 |
| Sudeste | 1-6h | Chance ≥ 30% | 124 | 10 | 24 | 2 | 88 | 83,3 | 70,6 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 6 | 3 | 3 | 0 | 0 | 100,0 | 50,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 124 | 0 | 0 | 1 | 123 | 0,0 | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 110 | 0 | 4 | 4 | 102 | 0,0 | 100,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 109 | 9 | 25 | 5 | 70 | 64,3 | 73,5 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 2 | 3 | 0 | 0 | 100,0 | 60,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 109 | 0 | 2 | 1 | 106 | 0,0 | 100,0 |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 20 | 2 | 5 | 1 | 12 | 66,7 | 71,4 |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 94 | 0 | 0 | 1 | 93 | 0,0 | — |
| Sudeste | 18-24h | Chance ≥ 30% | 92 | 3 | 14 | 3 | 72 | 50,0 | 82,4 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 3 | 1 | 2 | 0 | 0 | 100,0 | 66,7 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 92 | 0 | 0 | 0 | 92 | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 32 | 0 | 0 | 0 | 32 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 32 | 0 | 21 | 0 | 11 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 159 | 1 | 5 | 2 | 151 | 33,3 | 83,3 |
| Sul | 1-6h | Chance ≥ 30% | 159 | 22 | 83 | 4 | 50 | 84,6 | 79,0 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 10 | 2 | 8 | 0 | 0 | 100,0 | 80,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 159 | 1 | 8 | 2 | 148 | 33,3 | 88,9 |
| Sul | 6-12h | Rajada ≥ 45 km/h | 140 | 1 | 8 | 2 | 129 | 33,3 | 88,9 |
| Sul | 6-12h | Chance ≥ 30% | 140 | 13 | 76 | 3 | 48 | 81,2 | 85,4 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 12 | 2 | 10 | 0 | 0 | 100,0 | 83,3 |
| Sul | 6-12h | Volume ≥ 6 mm | 140 | 0 | 2 | 2 | 136 | 0,0 | 100,0 |
| Sul | 12-18h | Rajada ≥ 45 km/h | 20 | 0 | 0 | 0 | 20 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 20 | 2 | 7 | 0 | 11 | 100,0 | 77,8 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sul | 18-24h | Rajada ≥ 45 km/h | 111 | 0 | 2 | 0 | 109 | — | 100,0 |
| Sul | 18-24h | Chance ≥ 30% | 111 | 0 | 37 | 4 | 70 | 0,0 | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 111 | 0 | 0 | 0 | 111 | — | — |

</details>

## NOAA-AWC · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Temperatura (°C) | 18/18 | 100,0% | 1,14 | -0,01 |
| Centro-Oeste | 0-1h | Vento (km/h) | 18/18 | 100,0% | 4,18 | -2,02 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 71/72 | 98,6% | 1,55 | -0,32 |
| Centro-Oeste | 1-6h | Vento (km/h) | 71/72 | 98,6% | 4,18 | -2,99 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 68/69 | 98,6% | 1,38 | -0,61 |
| Centro-Oeste | 6-12h | Vento (km/h) | 68/69 | 98,6% | 3,36 | -0,94 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 65/66 | 98,5% | 1,60 | -0,47 |
| Centro-Oeste | 12-18h | Vento (km/h) | 65/66 | 98,5% | 3,49 | -1,20 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 48/48 | 100,0% | 1,19 | -0,17 |
| Centro-Oeste | 18-24h | Vento (km/h) | 48/48 | 100,0% | 3,14 | -0,95 |
| Centro-Oeste | 24-42h | Temperatura (°C) | 30/30 | 100,0% | 0,88 | -0,21 |
| Centro-Oeste | 24-42h | Vento (km/h) | 30/30 | 100,0% | 3,63 | -0,90 |
| Nordeste | 0-1h | Temperatura (°C) | 12/24 | 50,0% | 1,59 | -1,59 |
| Nordeste | 0-1h | Vento (km/h) | 12/24 | 50,0% | 4,79 | -4,77 |
| Nordeste | 1-6h | Temperatura (°C) | 48/96 | 50,0% | 1,34 | -1,28 |
| Nordeste | 1-6h | Vento (km/h) | 48/96 | 50,0% | 4,76 | -3,74 |
| Nordeste | 6-12h | Temperatura (°C) | 46/92 | 50,0% | 1,05 | -0,96 |
| Nordeste | 6-12h | Vento (km/h) | 46/92 | 50,0% | 3,46 | -2,31 |
| Nordeste | 12-18h | Temperatura (°C) | 44/88 | 50,0% | 1,09 | -1,05 |
| Nordeste | 12-18h | Vento (km/h) | 44/88 | 50,0% | 2,91 | -1,74 |
| Nordeste | 18-24h | Temperatura (°C) | 32/64 | 50,0% | 1,15 | -1,12 |
| Nordeste | 18-24h | Vento (km/h) | 32/64 | 50,0% | 2,80 | -1,18 |
| Nordeste | 24-42h | Temperatura (°C) | 20/40 | 50,0% | 1,09 | -1,07 |
| Nordeste | 24-42h | Vento (km/h) | 20/40 | 50,0% | 3,51 | -2,46 |
| Norte | 0-1h | Temperatura (°C) | 12/12 | 100,0% | 1,24 | -0,74 |
| Norte | 0-1h | Vento (km/h) | 12/12 | 100,0% | 5,41 | -0,67 |
| Norte | 1-6h | Temperatura (°C) | 48/48 | 100,0% | 1,00 | -0,23 |
| Norte | 1-6h | Vento (km/h) | 48/48 | 100,0% | 4,10 | -2,88 |
| Norte | 6-12h | Temperatura (°C) | 46/46 | 100,0% | 1,21 | -0,82 |
| Norte | 6-12h | Vento (km/h) | 46/46 | 100,0% | 4,18 | -2,54 |
| Norte | 12-18h | Temperatura (°C) | 44/44 | 100,0% | 0,92 | -0,69 |
| Norte | 12-18h | Vento (km/h) | 44/44 | 100,0% | 3,83 | -2,35 |
| Norte | 18-24h | Temperatura (°C) | 32/32 | 100,0% | 0,95 | -0,57 |
| Norte | 18-24h | Vento (km/h) | 32/32 | 100,0% | 3,94 | -2,65 |
| Norte | 24-42h | Temperatura (°C) | 20/20 | 100,0% | 0,71 | -0,55 |
| Norte | 24-42h | Vento (km/h) | 20/20 | 100,0% | 3,74 | -2,73 |
| Sudeste | 0-1h | Temperatura (°C) | 12/18 | 66,7% | 2,07 | -1,15 |
| Sudeste | 0-1h | Vento (km/h) | 12/18 | 66,7% | 4,88 | -4,67 |
| Sudeste | 1-6h | Temperatura (°C) | 49/72 | 68,1% | 2,19 | -1,37 |
| Sudeste | 1-6h | Vento (km/h) | 49/72 | 68,1% | 7,71 | -7,47 |
| Sudeste | 6-12h | Temperatura (°C) | 50/69 | 72,5% | 1,86 | -0,68 |
| Sudeste | 6-12h | Vento (km/h) | 50/69 | 72,5% | 7,19 | -6,91 |
| Sudeste | 12-18h | Temperatura (°C) | 46/66 | 69,7% | 1,66 | 0,55 |
| Sudeste | 12-18h | Vento (km/h) | 46/66 | 69,7% | 7,55 | -7,06 |
| Sudeste | 18-24h | Temperatura (°C) | 30/48 | 62,5% | 1,32 | 0,60 |
| Sudeste | 18-24h | Vento (km/h) | 30/48 | 62,5% | 6,10 | -5,66 |
| Sudeste | 24-42h | Temperatura (°C) | 20/30 | 66,7% | 1,18 | 0,61 |
| Sudeste | 24-42h | Vento (km/h) | 20/30 | 66,7% | 5,51 | -4,75 |
| Sul | 0-1h | Temperatura (°C) | 14/24 | 58,3% | 0,88 | -0,01 |
| Sul | 0-1h | Vento (km/h) | 14/24 | 58,3% | 6,41 | -2,12 |
| Sul | 1-6h | Temperatura (°C) | 53/96 | 55,2% | 1,10 | -0,07 |
| Sul | 1-6h | Vento (km/h) | 53/96 | 55,2% | 5,55 | -1,14 |
| Sul | 6-12h | Temperatura (°C) | 60/92 | 65,2% | 1,48 | -0,61 |
| Sul | 6-12h | Vento (km/h) | 60/92 | 65,2% | 6,45 | -0,54 |
| Sul | 12-18h | Temperatura (°C) | 57/88 | 64,8% | 1,56 | -0,46 |
| Sul | 12-18h | Vento (km/h) | 57/88 | 64,8% | 6,21 | -0,18 |
| Sul | 18-24h | Temperatura (°C) | 39/64 | 60,9% | 1,53 | -0,23 |
| Sul | 18-24h | Vento (km/h) | 39/64 | 60,9% | 6,46 | -0,33 |
| Sul | 24-42h | Temperatura (°C) | 25/40 | 62,5% | 1,44 | 0,07 |
| Sul | 24-42h | Vento (km/h) | 25/40 | 62,5% | 6,83 | -0,40 |

</details>

## NOAA-GHCNh · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Norte | 1-6h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 6-12h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 12-18h | 21 | 0 | 0/21 | 0,0% | — | — | — |
| Norte | 18-24h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Norte | 24-42h | 9 | 0 | 0/9 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Norte | 0-1h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/21 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/9 | 0,0% | — | — |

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
| Centro-Oeste | 0-1h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 115 | 0 | 0/115 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 95 | 0 | 0/95 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 15 | 0 | 0/15 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 70 | 0 | 0/70 | 0,0% | — | — | — |
| Nordeste | 0-1h | 54 | 0 | 0/54 | 0,0% | — | — | — |
| Nordeste | 1-6h | 207 | 0 | 0/207 | 0,0% | — | — | — |
| Nordeste | 6-12h | 171 | 0 | 0/171 | 0,0% | — | — | — |
| Nordeste | 12-18h | 27 | 0 | 0/27 | 0,0% | — | — | — |
| Nordeste | 18-24h | 126 | 0 | 0/126 | 0,0% | — | — | — |
| Norte | 0-1h | 48 | 0 | 0/48 | 0,0% | — | — | — |
| Norte | 1-6h | 184 | 0 | 0/184 | 0,0% | — | — | — |
| Norte | 6-12h | 152 | 0 | 0/152 | 0,0% | — | — | — |
| Norte | 12-18h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Norte | 18-24h | 112 | 0 | 0/112 | 0,0% | — | — | — |
| Sudeste | 0-1h | 60 | 0 | 0/60 | 0,0% | — | — | — |
| Sudeste | 1-6h | 230 | 0 | 0/230 | 0,0% | — | — | — |
| Sudeste | 6-12h | 190 | 0 | 0/190 | 0,0% | — | — | — |
| Sudeste | 12-18h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sudeste | 18-24h | 140 | 0 | 0/140 | 0,0% | — | — | — |
| Sul | 0-1h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Sul | 1-6h | 138 | 0 | 0/138 | 0,0% | — | — | — |
| Sul | 6-12h | 114 | 0 | 0/114 | 0,0% | — | — | — |
| Sul | 12-18h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Sul | 18-24h | 84 | 0 | 0/84 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/115 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/95 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/15 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/70 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/207 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/171 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/27 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/126 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/48 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/184 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/152 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/112 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/60 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/230 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/190 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/140 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/138 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/114 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/84 | 0,0% | — | — |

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
| Sul | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>
