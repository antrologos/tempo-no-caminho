# Tempo no Ponto · avaliação da previsão principal

Decisões desde 2026-11-20T18:14:51.578941+00:00 até 2026-12-20T18:14:51.578941+00:00 (corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos em locais públicos fixos.

[Métricas completas](latest.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PONTO.md)

## Cobertura por rede e painel

Cada grupo corresponde a uma região e uma faixa de antecedência nessa rede e painel. A tabela conta grupos com ao menos um par válido entre os grupos com oportunidades.

| Rede | Painel | Chance | Volume | Temperatura | Vento | Rajada |
|---|---|---:|---:|---:|---:|---:|
| CEMADEN | cemaden.csv | 25/25 | 25/25 | — | — | — |
| CEMADEN | extra.csv | 20/25 | 20/25 | — | — | — |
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
| Centro-Oeste | 0-1h | 28 | 24 | 24/28 | 85,7% | 0,1050 | 7,33 | 17,25 |
| Centro-Oeste | 1-6h | 108 | 100 | 100/108 | 92,6% | 0,1300 | 6,35 | 10,45 |
| Centro-Oeste | 6-12h | 88 | 80 | 80/88 | 90,9% | 0,1027 | 7,76 | 9,81 |
| Centro-Oeste | 12-18h | 16 | 12 | 12/16 | 75,0% | 0,0689 | 18,08 | 18,08 |
| Centro-Oeste | 18-24h | 64 | 60 | 60/64 | 93,8% | 0,0407 | 5,93 | 8,30 |
| Nordeste | 0-1h | 88 | 74 | 74/88 | 84,1% | 0,1523 | 25,01 | 25,01 |
| Nordeste | 1-6h | 328 | 300 | 300/328 | 91,5% | 0,1746 | 28,81 | 28,81 |
| Nordeste | 6-12h | 258 | 230 | 230/258 | 89,1% | 0,1372 | 23,32 | 23,32 |
| Nordeste | 12-18h | 46 | 32 | 32/46 | 69,6% | 0,0470 | 15,06 | 15,06 |
| Nordeste | 18-24h | 174 | 160 | 160/174 | 92,0% | 0,0979 | 22,48 | 22,48 |
| Norte | 0-1h | 88 | 74 | 74/88 | 84,1% | 0,1764 | 27,93 | 27,93 |
| Norte | 1-6h | 328 | 298 | 298/328 | 90,9% | 0,2162 | 32,30 | 32,30 |
| Norte | 6-12h | 258 | 229 | 229/258 | 88,8% | 0,1837 | 28,08 | 28,08 |
| Norte | 12-18h | 46 | 32 | 32/46 | 69,6% | 0,1022 | 7,84 | 13,97 |
| Norte | 18-24h | 174 | 159 | 159/174 | 91,4% | 0,0934 | 15,75 | 15,75 |
| Sudeste | 0-1h | 28 | 24 | 24/28 | 85,7% | 0,0710 | 15,25 | 15,25 |
| Sudeste | 1-6h | 108 | 100 | 100/108 | 92,6% | 0,1052 | 12,79 | 13,57 |
| Sudeste | 6-12h | 88 | 80 | 80/88 | 90,9% | 0,1210 | 15,69 | 18,34 |
| Sudeste | 12-18h | 16 | 12 | 12/16 | 75,0% | 0,1178 | -1,75 | 18,92 |
| Sudeste | 18-24h | 64 | 60 | 60/64 | 93,8% | 0,0598 | 4,17 | 4,83 |
| Sul | 0-1h | 28 | 24 | 24/28 | 85,7% | 0,2951 | 38,75 | 38,75 |
| Sul | 1-6h | 108 | 100 | 100/108 | 92,6% | 0,3103 | 36,28 | 36,28 |
| Sul | 6-12h | 88 | 80 | 80/88 | 90,9% | 0,3520 | 38,82 | 40,58 |
| Sul | 12-18h | 16 | 12 | 12/16 | 75,0% | 0,1249 | 25,00 | 25,00 |
| Sul | 18-24h | 64 | 60 | 60/64 | 93,8% | 0,0759 | 19,63 | 19,63 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 24/28 | 85,7% | 0,66 | -0,38 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 100/108 | 92,6% | 0,83 | -0,69 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 80/88 | 90,9% | 1,41 | -0,73 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 12/16 | 75,0% | 0,03 | 0,03 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 60/64 | 93,8% | 0,37 | 0,32 |
| Nordeste | 0-1h | Precipitação (mm) | 74/88 | 84,1% | 0,09 | 0,09 |
| Nordeste | 1-6h | Precipitação (mm) | 300/328 | 91,5% | 0,10 | 0,10 |
| Nordeste | 6-12h | Precipitação (mm) | 230/258 | 89,1% | 0,06 | 0,06 |
| Nordeste | 12-18h | Precipitação (mm) | 32/46 | 69,6% | 0,12 | 0,12 |
| Nordeste | 18-24h | Precipitação (mm) | 160/174 | 92,0% | 0,09 | 0,09 |
| Norte | 0-1h | Precipitação (mm) | 74/88 | 84,1% | 0,10 | 0,10 |
| Norte | 1-6h | Precipitação (mm) | 298/328 | 90,9% | 0,22 | 0,11 |
| Norte | 6-12h | Precipitação (mm) | 229/258 | 88,8% | 0,35 | 0,07 |
| Norte | 12-18h | Precipitação (mm) | 32/46 | 69,6% | 0,29 | 0,09 |
| Norte | 18-24h | Precipitação (mm) | 159/174 | 91,4% | 0,30 | -0,02 |
| Sudeste | 0-1h | Precipitação (mm) | 24/28 | 85,7% | 0,27 | 0,27 |
| Sudeste | 1-6h | Precipitação (mm) | 100/108 | 92,6% | 0,37 | -0,20 |
| Sudeste | 6-12h | Precipitação (mm) | 80/88 | 90,9% | 0,29 | 0,06 |
| Sudeste | 12-18h | Precipitação (mm) | 12/16 | 75,0% | 0,08 | -0,05 |
| Sudeste | 18-24h | Precipitação (mm) | 60/64 | 93,8% | 0,12 | -0,10 |
| Sul | 0-1h | Precipitação (mm) | 24/28 | 85,7% | 0,22 | 0,22 |
| Sul | 1-6h | Precipitação (mm) | 100/108 | 92,6% | 0,53 | 0,39 |
| Sul | 6-12h | Precipitação (mm) | 80/88 | 90,9% | 0,66 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 12/16 | 75,0% | 0,01 | 0,01 |
| Sul | 18-24h | Precipitação (mm) | 60/64 | 93,8% | 0,05 | 0,05 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 24 | 2 | 3 | 1 | 18 | 66,7 | 60,0 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 1 | 1 | 0 | 0 | 100,0 | 50,0 |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 24 | 0 | 0 | 1 | 23 | 0,0 | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 100 | 9 | 17 | 5 | 69 | 64,3 | 65,4 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 4 | 1 | 3 | 0 | 0 | 100,0 | 75,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 100 | 0 | 0 | 4 | 96 | 0,0 | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 80 | 7 | 13 | 3 | 57 | 70,0 | 65,0 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 3 | 2 | 1 | 0 | 0 | 100,0 | 33,3 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 1 | 5 | 74 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 12 | 0 | 4 | 0 | 8 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 60 | 3 | 6 | 0 | 51 | 100,0 | 66,7 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 60 | 0 | 1 | 0 | 59 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 74 | 1 | 24 | 0 | 49 | 100,0 | 96,0 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 74 | 0 | 0 | 0 | 74 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 300 | 1 | 113 | 0 | 186 | 100,0 | 99,1 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 18 | 0 | 18 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 300 | 0 | 0 | 0 | 300 | — | — |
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
| Norte | 1-6h | Chance ≥ 30% | 298 | 8 | 132 | 2 | 156 | 80,0 | 94,3 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 37 | 2 | 35 | 0 | 0 | 100,0 | 94,6 |
| Norte | 1-6h | Volume ≥ 6 mm | 298 | 0 | 1 | 1 | 296 | 0,0 | 100,0 |
| Norte | 6-12h | Chance ≥ 30% | 229 | 8 | 89 | 1 | 131 | 88,9 | 91,8 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 19 | 1 | 18 | 0 | 0 | 100,0 | 94,7 |
| Norte | 6-12h | Volume ≥ 6 mm | 229 | 0 | 2 | 4 | 223 | 0,0 | 100,0 |
| Norte | 12-18h | Chance ≥ 30% | 32 | 2 | 6 | 1 | 23 | 66,7 | 75,0 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 159 | 5 | 48 | 2 | 104 | 71,4 | 90,6 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 159 | 0 | 0 | 3 | 156 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 24 | 0 | 5 | 0 | 19 | — | 100,0 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 100 | 5 | 22 | 2 | 71 | 71,4 | 81,5 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 10 | 2 | 8 | 0 | 0 | 100,0 | 80,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 100 | 1 | 0 | 0 | 99 | 100,0 | 0,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 80 | 3 | 20 | 2 | 55 | 60,0 | 87,0 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 5 | 1 | 4 | 0 | 0 | 100,0 | 80,0 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 12 | 1 | 2 | 1 | 8 | 50,0 | 66,7 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 60 | 0 | 5 | 3 | 52 | 0,0 | 100,0 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Volume ≥ 6 mm | 60 | 0 | 0 | 0 | 60 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 24 | 0 | 12 | 0 | 12 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 100 | 6 | 48 | 3 | 43 | 66,7 | 88,9 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 9 | 1 | 8 | 0 | 0 | 100,0 | 88,9 |
| Sul | 1-6h | Volume ≥ 6 mm | 100 | 0 | 0 | 0 | 100 | — | — |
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
| Centro-Oeste | 12-18h | 96 | 78 | 78/96 | 81,2% | 0,0677 | 6,09 | 7,24 |
| Centro-Oeste | 18-24h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Nordeste | 0-1h | 6 | 6 | 6/6 | 100,0% | 0,0286 | 9,67 | 9,67 |
| Nordeste | 1-6h | 30 | 30 | 30/30 | 100,0% | 0,0470 | 11,67 | 11,67 |
| Nordeste | 6-12h | 36 | 36 | 36/36 | 100,0% | 0,0790 | 11,75 | 11,75 |
| Nordeste | 12-18h | 36 | 30 | 30/36 | 83,3% | 0,1258 | 10,23 | 19,50 |
| Nordeste | 18-24h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Norte | 0-1h | 6 | 5 | 5/6 | 83,3% | 0,0288 | 9,80 | 9,80 |
| Norte | 1-6h | 30 | 27 | 27/30 | 90,0% | 0,0403 | 13,81 | 13,81 |
| Norte | 6-12h | 36 | 35 | 35/36 | 97,2% | 0,0569 | 11,20 | 14,23 |
| Norte | 12-18h | 36 | 30 | 30/36 | 83,3% | 0,1396 | 27,23 | 27,23 |
| Norte | 18-24h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Sudeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1067 | 3,94 | 20,94 |
| Sudeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,0854 | 1,08 | 5,72 |
| Sudeste | 6-12h | 96 | 96 | 96/96 | 100,0% | 0,0315 | -1,19 | 2,79 |
| Sudeste | 12-18h | 96 | 80 | 80/96 | 83,3% | 0,0558 | 3,36 | 9,19 |
| Sudeste | 18-24h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Sul | 0-1h | 16 | 14 | 14/16 | 87,5% | 0,1301 | 23,07 | 23,07 |
| Sul | 1-6h | 80 | 73 | 73/80 | 91,2% | 0,0575 | 14,30 | 15,62 |
| Sul | 6-12h | 96 | 90 | 90/96 | 93,8% | 0,1541 | 22,76 | 22,91 |
| Sul | 12-18h | 96 | 75 | 75/96 | 78,1% | 0,3379 | 48,73 | 48,73 |
| Sul | 18-24h | 16 | 0 | 0/16 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | -0,04 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,06 | -0,03 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 94/96 | 97,9% | 0,10 | 0,02 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 78/96 | 81,2% | 0,08 | 0,07 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 6/6 | 100,0% | 0,02 | 0,02 |
| Nordeste | 1-6h | Precipitação (mm) | 30/30 | 100,0% | 0,00 | 0,00 |
| Nordeste | 6-12h | Precipitação (mm) | 36/36 | 100,0% | 0,01 | 0,01 |
| Nordeste | 12-18h | Precipitação (mm) | 30/36 | 83,3% | 0,02 | -0,00 |
| Nordeste | 18-24h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 5/6 | 83,3% | 0,00 | 0,00 |
| Norte | 1-6h | Precipitação (mm) | 27/30 | 90,0% | 0,02 | 0,02 |
| Norte | 6-12h | Precipitação (mm) | 35/36 | 97,2% | 0,45 | 0,23 |
| Norte | 12-18h | Precipitação (mm) | 30/36 | 83,3% | 0,14 | 0,14 |
| Norte | 18-24h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,37 | -0,36 |
| Sudeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,30 | 0,08 |
| Sudeste | 6-12h | Precipitação (mm) | 96/96 | 100,0% | 0,01 | 0,00 |
| Sudeste | 12-18h | Precipitação (mm) | 80/96 | 83,3% | 0,06 | 0,04 |
| Sudeste | 18-24h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 14/16 | 87,5% | 0,11 | 0,02 |
| Sul | 1-6h | Precipitação (mm) | 73/80 | 91,2% | 0,19 | 0,18 |
| Sul | 6-12h | Precipitação (mm) | 90/96 | 93,8% | 0,46 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 75/96 | 78,1% | 0,57 | 0,57 |
| Sul | 18-24h | Precipitação (mm) | 0/16 | 0,0% | — | — |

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
| Centro-Oeste | 12-18h | Chance ≥ 30% | 78 | 0 | 11 | 3 | 64 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 78 | 0 | 0 | 0 | 78 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 6 | 0 | 1 | 0 | 5 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 6 | 0 | 0 | 0 | 6 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 30 | 0 | 6 | 0 | 24 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 36 | 0 | 6 | 0 | 30 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 36 | 0 | 0 | 0 | 36 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 30 | 0 | 5 | 2 | 23 | 0,0 | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Chance ≥ 30% | 5 | 0 | 1 | 0 | 4 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 5 | 0 | 0 | 0 | 5 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 27 | 0 | 8 | 0 | 19 | — | 100,0 |
| Norte | 1-6h | Volume ≥ 6 mm | 27 | 0 | 0 | 0 | 27 | — | — |
| Norte | 6-12h | Chance ≥ 30% | 35 | 2 | 3 | 0 | 30 | 100,0 | 60,0 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 6-12h | Volume ≥ 6 mm | 35 | 0 | 0 | 0 | 35 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 30 | 0 | 13 | 0 | 17 | — | 100,0 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 30 | 0 | 0 | 0 | 30 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 16 | 2 | 4 | 1 | 9 | 66,7 | 66,7 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 1 | 1 | 0 | 0 | 0 | 100,0 | 0,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 80 | 2 | 4 | 6 | 68 | 25,0 | 66,7 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 6-12h | Chance ≥ 30% | 96 | 0 | 0 | 3 | 93 | 0,0 | — |
| Sudeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 80 | 0 | 7 | 3 | 70 | 0,0 | 100,0 |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 12-18h | Volume ≥ 6 mm | 80 | 0 | 0 | 0 | 80 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Chance ≥ 30% | 14 | 1 | 7 | 0 | 6 | 100,0 | 87,5 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 14 | 0 | 0 | 0 | 14 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 73 | 2 | 17 | 0 | 54 | 100,0 | 89,5 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 73 | 0 | 1 | 0 | 72 | — | 100,0 |
| Sul | 6-12h | Chance ≥ 30% | 90 | 0 | 30 | 2 | 58 | 0,0 | 100,0 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 6-12h | Volume ≥ 6 mm | 90 | 0 | 1 | 0 | 89 | — | 100,0 |
| Sul | 12-18h | Chance ≥ 30% | 75 | 4 | 48 | 0 | 23 | 100,0 | 92,3 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 6 | 0 | 6 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 75 | 0 | 1 | 0 | 74 | — | 100,0 |
| Sul | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>

## INMET · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 21 | 0 | 0/21 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 81 | 0 | 0/81 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 75 | 0 | 0/75 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 57 | 0 | 0/57 | 0,0% | — | — | — |
| Centro-Oeste | 24-42h | 39 | 0 | 0/39 | 0,0% | — | — | — |
| Nordeste | 0-1h | 14 | 0 | 0/14 | 0,0% | — | — | — |
| Nordeste | 1-6h | 54 | 0 | 0/54 | 0,0% | — | — | — |
| Nordeste | 6-12h | 50 | 0 | 0/50 | 0,0% | — | — | — |
| Nordeste | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 18-24h | 38 | 0 | 0/38 | 0,0% | — | — | — |
| Nordeste | 24-42h | 26 | 0 | 0/26 | 0,0% | — | — | — |
| Norte | 0-1h | 14 | 0 | 0/14 | 0,0% | — | — | — |
| Norte | 1-6h | 54 | 0 | 0/54 | 0,0% | — | — | — |
| Norte | 6-12h | 50 | 0 | 0/50 | 0,0% | — | — | — |
| Norte | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 18-24h | 38 | 0 | 0/38 | 0,0% | — | — | — |
| Norte | 24-42h | 26 | 0 | 0/26 | 0,0% | — | — | — |
| Sudeste | 0-1h | 7 | 0 | 0/7 | 0,0% | — | — | — |
| Sudeste | 1-6h | 27 | 0 | 0/27 | 0,0% | — | — | — |
| Sudeste | 6-12h | 25 | 0 | 0/25 | 0,0% | — | — | — |
| Sudeste | 12-18h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 18-24h | 19 | 0 | 0/19 | 0,0% | — | — | — |
| Sudeste | 24-42h | 13 | 0 | 0/13 | 0,0% | — | — | — |
| Sul | 0-1h | 12 | 0 | 0/14 | 0,0% | — | — | — |
| Sul | 1-6h | 44 | 0 | 0/54 | 0,0% | — | — | — |
| Sul | 6-12h | 46 | 0 | 0/50 | 0,0% | — | — | — |
| Sul | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 18-24h | 38 | 0 | 0/38 | 0,0% | — | — | — |
| Sul | 24-42h | 26 | 0 | 0/26 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 0/21 | 0,0% | — | — |
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/21 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Rajada (km/h) | 0/81 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/81 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Rajada (km/h) | 0/75 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/75 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 0/57 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/57 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Rajada (km/h) | 0/39 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Precipitação (mm) | 0/39 | 0,0% | — | — |
| Nordeste | 0-1h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Nordeste | 1-6h | Rajada (km/h) | 0/54 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Nordeste | 6-12h | Rajada (km/h) | 0/50 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Nordeste | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 0/38 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/38 | 0,0% | — | — |
| Nordeste | 24-42h | Rajada (km/h) | 0/26 | 0,0% | — | — |
| Nordeste | 24-42h | Precipitação (mm) | 0/26 | 0,0% | — | — |
| Norte | 0-1h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Norte | 1-6h | Rajada (km/h) | 0/54 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Norte | 6-12h | Rajada (km/h) | 0/50 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Norte | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 0/38 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/38 | 0,0% | — | — |
| Norte | 24-42h | Rajada (km/h) | 0/26 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/26 | 0,0% | — | — |
| Sudeste | 0-1h | Rajada (km/h) | 0/7 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/7 | 0,0% | — | — |
| Sudeste | 1-6h | Rajada (km/h) | 0/27 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/27 | 0,0% | — | — |
| Sudeste | 6-12h | Rajada (km/h) | 0/25 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/25 | 0,0% | — | — |
| Sudeste | 12-18h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 0/19 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/19 | 0,0% | — | — |
| Sudeste | 24-42h | Rajada (km/h) | 0/13 | 0,0% | — | — |
| Sudeste | 24-42h | Precipitação (mm) | 0/13 | 0,0% | — | — |
| Sul | 0-1h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Sul | 1-6h | Rajada (km/h) | 0/54 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/54 | 0,0% | — | — |
| Sul | 6-12h | Rajada (km/h) | 0/50 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Sul | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 0/38 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/38 | 0,0% | — | — |
| Sul | 24-42h | Rajada (km/h) | 0/26 | 0,0% | — | — |
| Sul | 24-42h | Precipitação (mm) | 0/26 | 0,0% | — | — |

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
| Centro-Oeste | 0-1h | 70 | 20 | 20/70 | 28,6% | 0,0141 | 7,15 | 7,95 |
| Centro-Oeste | 1-6h | 270 | 150 | 150/270 | 55,6% | 0,0876 | 8,75 | 8,75 |
| Centro-Oeste | 6-12h | 210 | 112 | 112/210 | 53,3% | 0,0900 | 9,68 | 9,68 |
| Centro-Oeste | 12-18h | 50 | 32 | 32/50 | 64,0% | 0,0662 | 18,09 | 18,09 |
| Centro-Oeste | 18-24h | 160 | 108 | 108/160 | 67,5% | 0,0212 | 4,29 | 6,51 |
| Nordeste | 0-1h | 70 | 18 | 18/70 | 25,7% | 0,0667 | 14,39 | 14,39 |
| Nordeste | 1-6h | 270 | 127 | 127/270 | 47,0% | 0,0844 | 18,06 | 18,06 |
| Nordeste | 6-12h | 210 | 99 | 99/210 | 47,1% | 0,0681 | 15,89 | 15,89 |
| Nordeste | 12-18h | 50 | 29 | 29/50 | 58,0% | 0,0713 | 18,76 | 18,76 |
| Nordeste | 18-24h | 160 | 91 | 91/160 | 56,9% | 0,0664 | 15,52 | 15,52 |
| Norte | 0-1h | 70 | 16 | 16/70 | 22,9% | 0,1653 | 15,62 | 17,12 |
| Norte | 1-6h | 270 | 118 | 118/270 | 43,7% | 0,2802 | 34,14 | 37,80 |
| Norte | 6-12h | 210 | 87 | 87/210 | 41,4% | 0,2398 | 28,06 | 33,51 |
| Norte | 12-18h | 50 | 24 | 24/50 | 48,0% | 0,1680 | 25,42 | 25,42 |
| Norte | 18-24h | 160 | 86 | 86/160 | 53,8% | 0,1163 | 12,28 | 16,70 |
| Sudeste | 0-1h | 70 | 20 | 20/70 | 28,6% | 0,1221 | 10,95 | 18,85 |
| Sudeste | 1-6h | 270 | 149 | 149/270 | 55,2% | 0,1121 | 14,96 | 14,96 |
| Sudeste | 6-12h | 210 | 114 | 114/210 | 54,3% | 0,1471 | 12,89 | 14,36 |
| Sudeste | 12-18h | 50 | 35 | 35/50 | 70,0% | 0,1606 | 22,14 | 22,14 |
| Sudeste | 18-24h | 160 | 102 | 102/160 | 63,7% | 0,0744 | 6,93 | 7,91 |
| Sul | 0-1h | 70 | 32 | 32/70 | 45,7% | 0,2972 | 44,41 | 44,41 |
| Sul | 1-6h | 270 | 188 | 188/270 | 69,6% | 0,3892 | 41,15 | 42,01 |
| Sul | 6-12h | 210 | 149 | 149/210 | 71,0% | 0,3883 | 41,44 | 42,81 |
| Sul | 12-18h | 50 | 39 | 39/50 | 78,0% | 0,3993 | 50,54 | 50,54 |
| Sul | 18-24h | 160 | 121 | 121/160 | 75,6% | 0,1451 | 23,93 | 23,93 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 24/70 | 34,3% | 7,16 | 2,92 |
| Centro-Oeste | 0-1h | Precipitação (mm) | 20/70 | 28,6% | 1,06 | -1,03 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 48/70 | 68,6% | 1,38 | -0,03 |
| Centro-Oeste | 0-1h | Vento · 10 min (km/h) | 48/70 | 68,6% | 4,40 | 1,57 |
| Centro-Oeste | 1-6h | Rajada (km/h) | 163/270 | 60,4% | 7,00 | 1,73 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 150/270 | 55,6% | 0,74 | -0,69 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 158/280 | 56,4% | 1,75 | 0,14 |
| Centro-Oeste | 1-6h | Vento · 10 min (km/h) | 158/280 | 56,4% | 3,82 | 0,99 |
| Centro-Oeste | 6-12h | Rajada (km/h) | 123/210 | 58,6% | 7,54 | 1,70 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 112/210 | 53,3% | 0,75 | -0,25 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 153/250 | 61,2% | 2,06 | 0,31 |
| Centro-Oeste | 6-12h | Vento · 10 min (km/h) | 153/250 | 61,2% | 3,64 | 1,27 |
| Centro-Oeste | 12-18h | Rajada (km/h) | 37/50 | 74,0% | 5,82 | 0,60 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 32/50 | 64,0% | 0,08 | -0,06 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 1,46 | 0,48 |
| Centro-Oeste | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 3,02 | -1,91 |
| Centro-Oeste | 18-24h | Rajada (km/h) | 111/160 | 69,4% | 5,91 | 2,51 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 108/160 | 67,5% | 0,92 | -0,70 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 129/190 | 67,9% | 1,75 | 0,51 |
| Centro-Oeste | 18-24h | Vento · 10 min (km/h) | 129/190 | 67,9% | 3,69 | 1,69 |
| Nordeste | 0-1h | Rajada (km/h) | 20/70 | 28,6% | 6,67 | 4,50 |
| Nordeste | 0-1h | Precipitação (mm) | 18/70 | 25,7% | 0,06 | 0,06 |
| Nordeste | 0-1h | Temperatura (°C) | 45/70 | 64,3% | 1,14 | -0,13 |
| Nordeste | 0-1h | Vento · 10 min (km/h) | 45/70 | 64,3% | 5,38 | 3,94 |
| Nordeste | 1-6h | Rajada (km/h) | 146/270 | 54,1% | 7,13 | 5,39 |
| Nordeste | 1-6h | Precipitação (mm) | 127/270 | 47,0% | 0,07 | 0,07 |
| Nordeste | 1-6h | Temperatura (°C) | 140/280 | 50,0% | 1,21 | -0,12 |
| Nordeste | 1-6h | Vento · 10 min (km/h) | 140/280 | 50,0% | 5,16 | 3,71 |
| Nordeste | 6-12h | Rajada (km/h) | 112/210 | 53,3% | 6,76 | 5,26 |
| Nordeste | 6-12h | Precipitação (mm) | 99/210 | 47,1% | 0,07 | 0,07 |
| Nordeste | 6-12h | Temperatura (°C) | 137/250 | 54,8% | 1,34 | -0,09 |
| Nordeste | 6-12h | Vento · 10 min (km/h) | 137/250 | 54,8% | 4,85 | 3,91 |
| Nordeste | 12-18h | Rajada (km/h) | 34/50 | 68,0% | 6,57 | 6,14 |
| Nordeste | 12-18h | Precipitação (mm) | 29/50 | 58,0% | 0,04 | 0,04 |
| Nordeste | 12-18h | Temperatura (°C) | 9/10 | 90,0% | 0,49 | -0,27 |
| Nordeste | 12-18h | Vento · 10 min (km/h) | 9/10 | 90,0% | 5,59 | 5,59 |
| Nordeste | 18-24h | Rajada (km/h) | 104/160 | 65,0% | 7,00 | 5,36 |
| Nordeste | 18-24h | Precipitação (mm) | 91/160 | 56,9% | 0,04 | 0,04 |
| Nordeste | 18-24h | Temperatura (°C) | 119/190 | 62,6% | 1,39 | -0,23 |
| Nordeste | 18-24h | Vento · 10 min (km/h) | 119/190 | 62,6% | 5,11 | 4,46 |
| Norte | 0-1h | Rajada (km/h) | 26/70 | 37,1% | 7,24 | 5,12 |
| Norte | 0-1h | Precipitação (mm) | 16/70 | 22,9% | 0,24 | 0,05 |
| Norte | 0-1h | Temperatura (°C) | 48/70 | 68,6% | 1,51 | -1,04 |
| Norte | 0-1h | Vento · 10 min (km/h) | 48/70 | 68,6% | 3,93 | 2,13 |
| Norte | 1-6h | Rajada (km/h) | 164/270 | 60,7% | 8,33 | 5,66 |
| Norte | 1-6h | Precipitação (mm) | 118/270 | 43,7% | 0,21 | 0,08 |
| Norte | 1-6h | Temperatura (°C) | 157/280 | 56,1% | 1,42 | -0,71 |
| Norte | 1-6h | Vento · 10 min (km/h) | 157/280 | 56,1% | 4,34 | 2,70 |
| Norte | 6-12h | Rajada (km/h) | 125/210 | 59,5% | 7,91 | 5,42 |
| Norte | 6-12h | Precipitação (mm) | 87/210 | 41,4% | 0,27 | 0,19 |
| Norte | 6-12h | Temperatura (°C) | 153/250 | 61,2% | 1,56 | -1,11 |
| Norte | 6-12h | Vento · 10 min (km/h) | 153/250 | 61,2% | 4,34 | 2,53 |
| Norte | 12-18h | Rajada (km/h) | 34/50 | 68,0% | 6,67 | 5,50 |
| Norte | 12-18h | Precipitação (mm) | 24/50 | 48,0% | 0,20 | 0,20 |
| Norte | 12-18h | Temperatura (°C) | 9/10 | 90,0% | 1,68 | -0,01 |
| Norte | 12-18h | Vento · 10 min (km/h) | 9/10 | 90,0% | 5,39 | 2,97 |
| Norte | 18-24h | Rajada (km/h) | 108/160 | 67,5% | 7,55 | 5,87 |
| Norte | 18-24h | Precipitação (mm) | 86/160 | 53,8% | 0,21 | 0,10 |
| Norte | 18-24h | Temperatura (°C) | 124/190 | 65,3% | 1,20 | -0,72 |
| Norte | 18-24h | Vento · 10 min (km/h) | 124/190 | 65,3% | 4,16 | 3,00 |
| Sudeste | 0-1h | Rajada (km/h) | 20/70 | 28,6% | 10,62 | 1,30 |
| Sudeste | 0-1h | Precipitação (mm) | 20/70 | 28,6% | 0,18 | 0,04 |
| Sudeste | 0-1h | Temperatura (°C) | 47/70 | 67,1% | 1,23 | -0,63 |
| Sudeste | 0-1h | Vento · 10 min (km/h) | 47/70 | 67,1% | 3,34 | 0,79 |
| Sudeste | 1-6h | Rajada (km/h) | 152/270 | 56,3% | 8,00 | 4,06 |
| Sudeste | 1-6h | Precipitação (mm) | 149/270 | 55,2% | 0,33 | 0,12 |
| Sudeste | 1-6h | Temperatura (°C) | 144/280 | 51,4% | 1,46 | -0,59 |
| Sudeste | 1-6h | Vento · 10 min (km/h) | 144/280 | 51,4% | 3,71 | 0,93 |
| Sudeste | 6-12h | Rajada (km/h) | 115/210 | 54,8% | 9,71 | 3,19 |
| Sudeste | 6-12h | Precipitação (mm) | 114/210 | 54,3% | 0,41 | 0,16 |
| Sudeste | 6-12h | Temperatura (°C) | 141/250 | 56,4% | 1,59 | -0,35 |
| Sudeste | 6-12h | Vento · 10 min (km/h) | 141/250 | 56,4% | 4,48 | 1,51 |
| Sudeste | 12-18h | Rajada (km/h) | 35/50 | 70,0% | 9,11 | 4,09 |
| Sudeste | 12-18h | Precipitação (mm) | 35/50 | 70,0% | 0,23 | 0,20 |
| Sudeste | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 1,92 | -1,60 |
| Sudeste | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 3,14 | 0,45 |
| Sudeste | 18-24h | Rajada (km/h) | 104/160 | 65,0% | 8,64 | 5,32 |
| Sudeste | 18-24h | Precipitação (mm) | 102/160 | 63,7% | 0,08 | 0,00 |
| Sudeste | 18-24h | Temperatura (°C) | 119/190 | 62,6% | 1,13 | 0,07 |
| Sudeste | 18-24h | Vento · 10 min (km/h) | 119/190 | 62,6% | 3,86 | 1,70 |
| Sul | 0-1h | Rajada (km/h) | 32/70 | 45,7% | 7,59 | 5,81 |
| Sul | 0-1h | Precipitação (mm) | 32/70 | 45,7% | 0,42 | 0,42 |
| Sul | 0-1h | Temperatura (°C) | 55/70 | 78,6% | 1,15 | -0,14 |
| Sul | 0-1h | Vento · 10 min (km/h) | 55/70 | 78,6% | 5,77 | 3,46 |
| Sul | 1-6h | Rajada (km/h) | 188/270 | 69,6% | 10,05 | 7,73 |
| Sul | 1-6h | Precipitação (mm) | 188/270 | 69,6% | 1,36 | 0,82 |
| Sul | 1-6h | Temperatura (°C) | 181/280 | 64,6% | 1,30 | -0,28 |
| Sul | 1-6h | Vento · 10 min (km/h) | 180/280 | 64,3% | 5,72 | 3,77 |
| Sul | 6-12h | Rajada (km/h) | 149/210 | 71,0% | 11,57 | 8,92 |
| Sul | 6-12h | Precipitação (mm) | 149/210 | 71,0% | 1,00 | 0,34 |
| Sul | 6-12h | Temperatura (°C) | 182/250 | 72,8% | 1,34 | -0,40 |
| Sul | 6-12h | Vento · 10 min (km/h) | 181/250 | 72,4% | 6,60 | 4,81 |
| Sul | 12-18h | Rajada (km/h) | 39/50 | 78,0% | 11,53 | 8,86 |
| Sul | 12-18h | Precipitação (mm) | 39/50 | 78,0% | 0,40 | 0,13 |
| Sul | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 2,28 | -1,66 |
| Sul | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 6,10 | 4,69 |
| Sul | 18-24h | Rajada (km/h) | 121/160 | 75,6% | 10,05 | 7,12 |
| Sul | 18-24h | Precipitação (mm) | 121/160 | 75,6% | 0,19 | 0,18 |
| Sul | 18-24h | Temperatura (°C) | 140/190 | 73,7% | 1,48 | -0,14 |
| Sul | 18-24h | Vento · 10 min (km/h) | 140/190 | 73,7% | 6,05 | 4,14 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 24 | 0 | 0 | 0 | 24 | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 20 | 1 | 0 | 0 | 19 | 100,0 | 0,0 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 1 | 19 | 0,0 | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 163 | 0 | 3 | 4 | 156 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 150 | 6 | 23 | 5 | 116 | 54,5 | 79,3 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 5 | 0 | 5 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 150 | 0 | 0 | 5 | 145 | 0,0 | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 123 | 0 | 2 | 4 | 117 | 0,0 | 100,0 |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 112 | 6 | 23 | 2 | 81 | 75,0 | 79,3 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 112 | 0 | 1 | 3 | 108 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 37 | 0 | 0 | 0 | 37 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 32 | 1 | 6 | 0 | 25 | 100,0 | 85,7 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 111 | 0 | 1 | 0 | 110 | — | 100,0 |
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
| Norte | 0-1h | Rajada ≥ 45 km/h | 26 | 0 | 0 | 0 | 26 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 16 | 1 | 5 | 1 | 9 | 50,0 | 83,3 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 164 | 0 | 0 | 1 | 163 | 0,0 | — |
| Norte | 1-6h | Chance ≥ 30% | 118 | 5 | 62 | 3 | 48 | 62,5 | 92,5 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 21 | 2 | 19 | 0 | 0 | 100,0 | 90,5 |
| Norte | 1-6h | Volume ≥ 6 mm | 118 | 0 | 0 | 0 | 118 | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 125 | 0 | 0 | 1 | 124 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 87 | 2 | 43 | 4 | 38 | 33,3 | 95,6 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 10 | 0 | 10 | 0 | 0 | — | 100,0 |
| Norte | 6-12h | Volume ≥ 6 mm | 87 | 0 | 0 | 0 | 87 | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 34 | 0 | 0 | 0 | 34 | — | — |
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
| Sul | 0-1h | Rajada ≥ 45 km/h | 32 | 0 | 0 | 0 | 32 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 32 | 0 | 21 | 0 | 11 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 188 | 1 | 5 | 2 | 180 | 33,3 | 83,3 |
| Sul | 1-6h | Chance ≥ 30% | 188 | 22 | 107 | 4 | 55 | 84,6 | 82,9 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 13 | 2 | 11 | 0 | 0 | 100,0 | 84,6 |
| Sul | 1-6h | Volume ≥ 6 mm | 188 | 1 | 9 | 2 | 176 | 33,3 | 90,0 |
| Sul | 6-12h | Rajada ≥ 45 km/h | 149 | 1 | 8 | 2 | 138 | 33,3 | 88,9 |
| Sul | 6-12h | Chance ≥ 30% | 149 | 13 | 84 | 3 | 49 | 81,2 | 86,6 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 14 | 2 | 12 | 0 | 0 | 100,0 | 85,7 |
| Sul | 6-12h | Volume ≥ 6 mm | 149 | 0 | 2 | 2 | 145 | 0,0 | 100,0 |
| Sul | 12-18h | Rajada ≥ 45 km/h | 39 | 0 | 2 | 0 | 37 | — | 100,0 |
| Sul | 12-18h | Chance ≥ 30% | 39 | 2 | 24 | 0 | 13 | 100,0 | 92,3 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 6 | 0 | 6 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 39 | 0 | 0 | 0 | 39 | — | — |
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
| Centro-Oeste | 1-6h | Temperatura (°C) | 83/84 | 98,8% | 1,64 | -0,02 |
| Centro-Oeste | 1-6h | Vento (km/h) | 83/84 | 98,8% | 4,87 | -3,82 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 77/78 | 98,7% | 1,52 | -0,28 |
| Centro-Oeste | 6-12h | Vento (km/h) | 77/78 | 98,7% | 4,08 | -1,90 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 68/69 | 98,6% | 1,55 | -0,45 |
| Centro-Oeste | 12-18h | Vento (km/h) | 68/69 | 98,6% | 3,63 | -1,44 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 60/60 | 100,0% | 1,34 | -0,12 |
| Centro-Oeste | 18-24h | Vento (km/h) | 60/60 | 100,0% | 4,19 | -2,35 |
| Centro-Oeste | 24-42h | Temperatura (°C) | 42/42 | 100,0% | 1,49 | -0,02 |
| Centro-Oeste | 24-42h | Vento (km/h) | 42/42 | 100,0% | 5,19 | -3,00 |
| Nordeste | 0-1h | Temperatura (°C) | 14/28 | 50,0% | 1,55 | -1,55 |
| Nordeste | 0-1h | Vento (km/h) | 14/28 | 50,0% | 5,12 | -5,10 |
| Nordeste | 1-6h | Temperatura (°C) | 56/112 | 50,0% | 1,32 | -1,27 |
| Nordeste | 1-6h | Vento (km/h) | 56/112 | 50,0% | 4,72 | -3,81 |
| Nordeste | 6-12h | Temperatura (°C) | 52/104 | 50,0% | 1,03 | -0,95 |
| Nordeste | 6-12h | Vento (km/h) | 52/104 | 50,0% | 3,57 | -2,52 |
| Nordeste | 12-18h | Temperatura (°C) | 46/92 | 50,0% | 1,12 | -1,08 |
| Nordeste | 12-18h | Vento (km/h) | 46/92 | 50,0% | 2,99 | -1,87 |
| Nordeste | 18-24h | Temperatura (°C) | 40/80 | 50,0% | 1,15 | -1,12 |
| Nordeste | 18-24h | Vento (km/h) | 40/80 | 50,0% | 3,12 | -1,82 |
| Nordeste | 24-42h | Temperatura (°C) | 28/56 | 50,0% | 1,20 | -1,19 |
| Nordeste | 24-42h | Vento (km/h) | 28/56 | 50,0% | 3,86 | -3,11 |
| Norte | 0-1h | Temperatura (°C) | 14/14 | 100,0% | 1,29 | -0,48 |
| Norte | 0-1h | Vento (km/h) | 14/14 | 100,0% | 5,46 | -0,69 |
| Norte | 1-6h | Temperatura (°C) | 56/56 | 100,0% | 1,15 | -0,24 |
| Norte | 1-6h | Vento (km/h) | 56/56 | 100,0% | 4,12 | -2,94 |
| Norte | 6-12h | Temperatura (°C) | 52/52 | 100,0% | 1,28 | -0,75 |
| Norte | 6-12h | Vento (km/h) | 52/52 | 100,0% | 4,35 | -2,76 |
| Norte | 12-18h | Temperatura (°C) | 46/46 | 100,0% | 0,94 | -0,68 |
| Norte | 12-18h | Vento (km/h) | 46/46 | 100,0% | 3,99 | -2,58 |
| Norte | 18-24h | Temperatura (°C) | 40/40 | 100,0% | 1,07 | -0,74 |
| Norte | 18-24h | Vento (km/h) | 40/40 | 100,0% | 4,23 | -2,60 |
| Norte | 24-42h | Temperatura (°C) | 28/28 | 100,0% | 1,01 | -0,84 |
| Norte | 24-42h | Vento (km/h) | 28/28 | 100,0% | 4,21 | -2,76 |
| Sudeste | 0-1h | Temperatura (°C) | 15/21 | 71,4% | 2,26 | -1,53 |
| Sudeste | 0-1h | Vento (km/h) | 15/21 | 71,4% | 5,68 | -4,71 |
| Sudeste | 1-6h | Temperatura (°C) | 59/84 | 70,2% | 2,32 | -1,55 |
| Sudeste | 1-6h | Vento (km/h) | 59/84 | 70,2% | 7,78 | -7,29 |
| Sudeste | 6-12h | Temperatura (°C) | 53/78 | 67,9% | 1,98 | -0,87 |
| Sudeste | 6-12h | Vento (km/h) | 53/78 | 67,9% | 7,61 | -7,34 |
| Sudeste | 12-18h | Temperatura (°C) | 49/69 | 71,0% | 1,70 | 0,53 |
| Sudeste | 12-18h | Vento (km/h) | 49/69 | 71,0% | 7,68 | -7,22 |
| Sudeste | 18-24h | Temperatura (°C) | 42/60 | 70,0% | 1,62 | -0,02 |
| Sudeste | 18-24h | Vento (km/h) | 42/60 | 70,0% | 6,46 | -5,88 |
| Sudeste | 24-42h | Temperatura (°C) | 32/42 | 76,2% | 1,44 | 0,30 |
| Sudeste | 24-42h | Vento (km/h) | 32/42 | 76,2% | 6,43 | -5,26 |
| Sul | 0-1h | Temperatura (°C) | 17/28 | 60,7% | 0,82 | -0,11 |
| Sul | 0-1h | Vento (km/h) | 17/28 | 60,7% | 6,03 | -1,70 |
| Sul | 1-6h | Temperatura (°C) | 62/112 | 55,4% | 1,14 | -0,20 |
| Sul | 1-6h | Vento (km/h) | 62/112 | 55,4% | 5,22 | -0,89 |
| Sul | 6-12h | Temperatura (°C) | 60/104 | 57,7% | 1,48 | -0,61 |
| Sul | 6-12h | Vento (km/h) | 60/104 | 57,7% | 6,45 | -0,54 |
| Sul | 12-18h | Temperatura (°C) | 60/92 | 65,2% | 1,55 | -0,47 |
| Sul | 12-18h | Vento (km/h) | 60/92 | 65,2% | 6,11 | -0,01 |
| Sul | 18-24h | Temperatura (°C) | 51/80 | 63,7% | 1,60 | -0,56 |
| Sul | 18-24h | Vento (km/h) | 51/80 | 63,7% | 5,71 | 0,28 |
| Sul | 24-42h | Temperatura (°C) | 37/56 | 66,1% | 1,78 | -0,73 |
| Sul | 24-42h | Vento (km/h) | 37/56 | 66,1% | 6,07 | -0,28 |

</details>

## NOAA-GHCNh · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | 7 | 0 | 0/7 | 0,0% | — | — | — |
| Norte | 1-6h | 27 | 0 | 0/27 | 0,0% | — | — | — |
| Norte | 6-12h | 25 | 0 | 0/25 | 0,0% | — | — | — |
| Norte | 12-18h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 18-24h | 19 | 0 | 0/19 | 0,0% | — | — | — |
| Norte | 24-42h | 13 | 0 | 0/13 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Norte | 0-1h | Precipitação (mm) | 0/7 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/27 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/25 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/19 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/13 | 0,0% | — | — |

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
| Centro-Oeste | 1-6h | 135 | 0 | 0/135 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 105 | 0 | 0/105 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 25 | 0 | 0/25 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 80 | 0 | 0/80 | 0,0% | — | — | — |
| Nordeste | 0-1h | 63 | 0 | 0/63 | 0,0% | — | — | — |
| Nordeste | 1-6h | 243 | 0 | 0/243 | 0,0% | — | — | — |
| Nordeste | 6-12h | 189 | 0 | 0/189 | 0,0% | — | — | — |
| Nordeste | 12-18h | 45 | 0 | 0/45 | 0,0% | — | — | — |
| Nordeste | 18-24h | 144 | 0 | 0/144 | 0,0% | — | — | — |
| Norte | 0-1h | 56 | 0 | 0/56 | 0,0% | — | — | — |
| Norte | 1-6h | 216 | 0 | 0/216 | 0,0% | — | — | — |
| Norte | 6-12h | 168 | 0 | 0/168 | 0,0% | — | — | — |
| Norte | 12-18h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Norte | 18-24h | 128 | 0 | 0/128 | 0,0% | — | — | — |
| Sudeste | 0-1h | 70 | 0 | 0/70 | 0,0% | — | — | — |
| Sudeste | 1-6h | 270 | 0 | 0/270 | 0,0% | — | — | — |
| Sudeste | 6-12h | 210 | 0 | 0/210 | 0,0% | — | — | — |
| Sudeste | 12-18h | 50 | 0 | 0/50 | 0,0% | — | — | — |
| Sudeste | 18-24h | 160 | 0 | 0/160 | 0,0% | — | — | — |
| Sul | 0-1h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Sul | 1-6h | 162 | 0 | 0/162 | 0,0% | — | — | — |
| Sul | 6-12h | 126 | 0 | 0/126 | 0,0% | — | — | — |
| Sul | 12-18h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sul | 18-24h | 96 | 0 | 0/96 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/35 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/135 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/105 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/25 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/80 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/63 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/243 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/189 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/45 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/144 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/56 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/216 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/168 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/128 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/70 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/270 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/210 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/160 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/162 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/126 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/96 | 0,0% | — | — |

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
