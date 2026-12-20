# Tempo no Ponto · avaliação da previsão principal

Decisões desde 2026-11-20T22:53:03.321461+00:00 até 2026-12-20T22:53:03.321461+00:00 (corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos em locais públicos fixos.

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

## Indicadores nas mesmas estações do INMET

Cada linha usa a última rodada regular elegível por estação e hora, com medição, previsão principal do Ponto e quatro modelos completos. Os erros absolutos médios estão na unidade do indicador. O Caminho aberto usa a mediana para temperatura e o máximo para vento e rajada. A umidade é estimada com temperatura e ponto de orvalho.

| Indicador | Pares / previstos | Ponto | Mediana | Máximo |
|---|---:|---:|---:|---:|
| Temperatura (°C) | 1255 / 2100 | 1,44 | 1,31 | — |
| Ponto de orvalho (°C) | 1214 / 2100 | 1,49 | 1,36 | — |
| Umidade (p.p.) | 1214 / 2100 | 8,46 | 7,05 | — |
| Vento (km/h) | 1254 / 2100 | 4,58 | 3,75 | 5,78 |
| Rajada (km/h) | 1205 / 2050 | 8,11 | 6,17 | 10,12 |

**Rajadas** · acertos / falsos avisos / perdas. Um erro médio menor pode vir junto de mais perdas de rajadas perigosas.

| Limiar | Ponto | Mediana | Máximo |
|---|---:|---:|---:|
| 35 km/h | 41 / 119 / 32 | 27 / 42 / 46 | 48 / 191 / 25 |
| 45 km/h | 1 / 26 / 16 | 0 / 2 / 17 | 1 / 47 / 16 |
| 60 km/h | 0 / 1 / 2 | 0 / 0 / 2 | 0 / 3 / 2 |

Os cinco produtos podem compartilhar dados e modelos. O JSON em `surface` detalha coincidências com o IFS, regiões e antecedências. Este recorte exclui viagens, o Google Weather e as notificações reais.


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
| Centro-Oeste | 1-6h | 124 | 116 | 116/124 | 93,5% | 0,1400 | 6,87 | 9,27 |
| Centro-Oeste | 6-12h | 104 | 96 | 96/104 | 92,3% | 0,1398 | 11,33 | 11,33 |
| Centro-Oeste | 12-18h | 16 | 16 | 16/16 | 100,0% | 0,0931 | 18,19 | 18,19 |
| Centro-Oeste | 18-24h | 80 | 72 | 72/80 | 90,0% | 0,0871 | 9,51 | 11,65 |
| Nordeste | 0-1h | 88 | 88 | 88/88 | 100,0% | 0,1400 | 24,16 | 24,16 |
| Nordeste | 1-6h | 384 | 356 | 356/384 | 92,7% | 0,1576 | 26,88 | 26,88 |
| Nordeste | 6-12h | 314 | 286 | 286/314 | 91,1% | 0,1274 | 22,35 | 22,35 |
| Nordeste | 12-18h | 46 | 46 | 46/46 | 100,0% | 0,0822 | 19,78 | 19,78 |
| Nordeste | 18-24h | 230 | 202 | 202/230 | 87,8% | 0,0999 | 22,34 | 22,34 |
| Norte | 0-1h | 88 | 88 | 88/88 | 100,0% | 0,2365 | 34,43 | 34,43 |
| Norte | 1-6h | 384 | 354 | 354/384 | 92,2% | 0,2592 | 37,23 | 37,23 |
| Norte | 6-12h | 314 | 285 | 285/314 | 90,8% | 0,2373 | 34,88 | 34,88 |
| Norte | 12-18h | 46 | 46 | 46/46 | 100,0% | 0,1851 | 22,93 | 27,20 |
| Norte | 18-24h | 230 | 201 | 201/230 | 87,4% | 0,1679 | 25,44 | 25,44 |
| Sudeste | 0-1h | 28 | 28 | 28/28 | 100,0% | 0,1146 | 20,00 | 20,00 |
| Sudeste | 1-6h | 124 | 116 | 116/124 | 93,5% | 0,1404 | 16,42 | 17,09 |
| Sudeste | 6-12h | 104 | 96 | 96/104 | 92,3% | 0,1728 | 21,29 | 23,50 |
| Sudeste | 12-18h | 16 | 16 | 16/16 | 100,0% | 0,1627 | 10,00 | 25,50 |
| Sudeste | 18-24h | 80 | 72 | 72/80 | 90,0% | 0,1076 | 10,36 | 10,92 |
| Sul | 0-1h | 28 | 28 | 28/28 | 100,0% | 0,3278 | 42,18 | 42,18 |
| Sul | 1-6h | 124 | 116 | 116/124 | 93,5% | 0,3288 | 39,16 | 39,16 |
| Sul | 6-12h | 104 | 96 | 96/104 | 92,3% | 0,3807 | 43,17 | 44,33 |
| Sul | 12-18h | 16 | 16 | 16/16 | 100,0% | 0,2288 | 36,19 | 36,19 |
| Sul | 18-24h | 80 | 72 | 72/80 | 90,0% | 0,1706 | 29,31 | 29,31 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 28/28 | 100,0% | 0,74 | -0,29 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 116/124 | 93,5% | 0,79 | -0,65 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 96/104 | 92,3% | 1,29 | -0,67 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 16/16 | 100,0% | 0,40 | 0,29 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 72/80 | 90,0% | 0,41 | 0,25 |
| Nordeste | 0-1h | Precipitação (mm) | 88/88 | 100,0% | 0,08 | 0,08 |
| Nordeste | 1-6h | Precipitação (mm) | 356/384 | 92,7% | 0,08 | 0,08 |
| Nordeste | 6-12h | Precipitação (mm) | 286/314 | 91,1% | 0,06 | 0,06 |
| Nordeste | 12-18h | Precipitação (mm) | 46/46 | 100,0% | 0,11 | 0,11 |
| Nordeste | 18-24h | Precipitação (mm) | 202/230 | 87,8% | 0,08 | 0,08 |
| Norte | 0-1h | Precipitação (mm) | 88/88 | 100,0% | 0,17 | 0,17 |
| Norte | 1-6h | Precipitação (mm) | 354/384 | 92,2% | 0,23 | 0,14 |
| Norte | 6-12h | Precipitação (mm) | 285/314 | 90,8% | 0,35 | 0,12 |
| Norte | 12-18h | Precipitação (mm) | 46/46 | 100,0% | 0,25 | 0,11 |
| Norte | 18-24h | Precipitação (mm) | 201/230 | 87,4% | 0,31 | 0,05 |
| Sudeste | 0-1h | Precipitação (mm) | 28/28 | 100,0% | 0,26 | 0,26 |
| Sudeste | 1-6h | Precipitação (mm) | 116/124 | 93,5% | 0,36 | -0,13 |
| Sudeste | 6-12h | Precipitação (mm) | 96/104 | 92,3% | 0,30 | 0,10 |
| Sudeste | 12-18h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | 0,01 |
| Sudeste | 18-24h | Precipitação (mm) | 72/80 | 90,0% | 0,17 | -0,01 |
| Sul | 0-1h | Precipitação (mm) | 28/28 | 100,0% | 0,20 | 0,20 |
| Sul | 1-6h | Precipitação (mm) | 116/124 | 93,5% | 0,52 | 0,40 |
| Sul | 6-12h | Precipitação (mm) | 96/104 | 92,3% | 0,59 | 0,41 |
| Sul | 12-18h | Precipitação (mm) | 16/16 | 100,0% | 0,04 | 0,04 |
| Sul | 18-24h | Precipitação (mm) | 72/80 | 90,0% | 0,11 | 0,11 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 28 | 3 | 6 | 1 | 18 | 75,0 | 66,7 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 1 | 1 | 0 | 0 | 100,0 | 50,0 |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 28 | 0 | 0 | 1 | 27 | 0,0 | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 116 | 13 | 24 | 6 | 73 | 68,4 | 64,9 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 6 | 3 | 3 | 0 | 0 | 100,0 | 50,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 116 | 0 | 0 | 4 | 112 | 0,0 | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 96 | 12 | 24 | 3 | 57 | 80,0 | 66,7 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 15 | 6 | 9 | 0 | 0 | 100,0 | 60,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 1 | 5 | 90 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 16 | 1 | 6 | 0 | 9 | 100,0 | 85,7 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 72 | 7 | 14 | 0 | 51 | 100,0 | 66,7 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 2 | 2 | 0 | 0 | 0 | 100,0 | 0,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 72 | 0 | 1 | 0 | 71 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 88 | 1 | 29 | 0 | 58 | 100,0 | 96,7 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 88 | 0 | 0 | 0 | 88 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 356 | 1 | 122 | 0 | 233 | 100,0 | 99,2 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 18 | 0 | 18 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 356 | 0 | 0 | 0 | 356 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 286 | 1 | 73 | 0 | 212 | 100,0 | 98,6 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 10 | 1 | 9 | 0 | 0 | 100,0 | 90,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 286 | 0 | 0 | 0 | 286 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 46 | 0 | 11 | 0 | 35 | — | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 202 | 0 | 65 | 0 | 137 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 9 | 0 | 9 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 202 | 0 | 0 | 0 | 202 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 88 | 0 | 42 | 1 | 45 | 0,0 | 100,0 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 6 | 0 | 6 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 88 | 0 | 0 | 0 | 88 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 354 | 9 | 178 | 2 | 165 | 81,8 | 95,2 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 50 | 2 | 48 | 0 | 0 | 100,0 | 96,0 |
| Norte | 1-6h | Volume ≥ 6 mm | 354 | 0 | 1 | 1 | 352 | 0,0 | 100,0 |
| Norte | 6-12h | Chance ≥ 30% | 285 | 9 | 138 | 1 | 137 | 90,0 | 93,9 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 37 | 1 | 36 | 0 | 0 | 100,0 | 97,3 |
| Norte | 6-12h | Volume ≥ 6 mm | 285 | 0 | 2 | 4 | 279 | 0,0 | 100,0 |
| Norte | 12-18h | Chance ≥ 30% | 46 | 2 | 17 | 1 | 26 | 66,7 | 89,5 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 46 | 0 | 0 | 0 | 46 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 201 | 6 | 88 | 2 | 105 | 75,0 | 93,6 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 11 | 0 | 11 | 0 | 0 | — | 100,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 201 | 0 | 0 | 3 | 198 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 28 | 0 | 7 | 0 | 21 | — | 100,0 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 28 | 0 | 0 | 0 | 28 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 116 | 7 | 31 | 2 | 76 | 77,8 | 81,6 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 10 | 2 | 8 | 0 | 0 | 100,0 | 80,0 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 116 | 1 | 0 | 0 | 115 | 100,0 | 0,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 96 | 5 | 30 | 2 | 59 | 71,4 | 85,7 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 7 | 1 | 6 | 0 | 0 | 100,0 | 85,7 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 16 | 1 | 5 | 1 | 9 | 50,0 | 83,3 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 72 | 2 | 12 | 3 | 55 | 40,0 | 85,7 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 72 | 0 | 0 | 0 | 72 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 28 | 0 | 15 | 0 | 13 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 28 | 0 | 0 | 0 | 28 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 116 | 6 | 60 | 3 | 47 | 66,7 | 90,9 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 13 | 1 | 12 | 0 | 0 | 100,0 | 92,3 |
| Sul | 1-6h | Volume ≥ 6 mm | 116 | 0 | 0 | 0 | 116 | — | — |
| Sul | 6-12h | Chance ≥ 30% | 96 | 5 | 55 | 3 | 33 | 62,5 | 91,7 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 15 | 2 | 13 | 0 | 0 | 100,0 | 86,7 |
| Sul | 6-12h | Volume ≥ 6 mm | 96 | 0 | 0 | 0 | 96 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 16 | 0 | 8 | 0 | 8 | — | 100,0 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 72 | 0 | 29 | 0 | 43 | — | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 72 | 0 | 0 | 0 | 72 | — | — |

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
| Centro-Oeste | 18-24h | 80 | 48 | 48/80 | 60,0% | 0,1631 | 34,71 | 34,71 |
| Nordeste | 0-1h | 6 | 6 | 6/6 | 100,0% | 0,0286 | 9,67 | 9,67 |
| Nordeste | 1-6h | 30 | 30 | 30/30 | 100,0% | 0,0470 | 11,67 | 11,67 |
| Nordeste | 6-12h | 36 | 36 | 36/36 | 100,0% | 0,0790 | 11,75 | 11,75 |
| Nordeste | 12-18h | 36 | 36 | 36/36 | 100,0% | 0,1139 | 10,72 | 17,67 |
| Nordeste | 18-24h | 30 | 18 | 18/30 | 60,0% | 0,0211 | 7,56 | 7,56 |
| Norte | 0-1h | 6 | 5 | 5/6 | 83,3% | 0,0288 | 9,80 | 9,80 |
| Norte | 1-6h | 30 | 27 | 27/30 | 90,0% | 0,0403 | 13,81 | 13,81 |
| Norte | 6-12h | 36 | 35 | 35/36 | 97,2% | 0,0569 | 11,20 | 14,23 |
| Norte | 12-18h | 36 | 36 | 36/36 | 100,0% | 0,1631 | 29,72 | 29,72 |
| Norte | 18-24h | 30 | 18 | 18/30 | 60,0% | 0,3358 | 32,33 | 44,56 |
| Sudeste | 0-1h | 16 | 16 | 16/16 | 100,0% | 0,1067 | 3,94 | 20,94 |
| Sudeste | 1-6h | 80 | 80 | 80/80 | 100,0% | 0,0854 | 1,08 | 5,72 |
| Sudeste | 6-12h | 96 | 96 | 96/96 | 100,0% | 0,0315 | -1,19 | 2,79 |
| Sudeste | 12-18h | 96 | 96 | 96/96 | 100,0% | 0,0718 | 7,45 | 12,01 |
| Sudeste | 18-24h | 80 | 48 | 48/80 | 60,0% | 0,2213 | 30,00 | 30,00 |
| Sul | 0-1h | 16 | 14 | 14/16 | 87,5% | 0,1301 | 23,07 | 23,07 |
| Sul | 1-6h | 80 | 73 | 73/80 | 91,2% | 0,0575 | 14,30 | 15,62 |
| Sul | 6-12h | 96 | 90 | 90/96 | 93,8% | 0,1541 | 22,76 | 22,91 |
| Sul | 12-18h | 96 | 90 | 90/96 | 93,8% | 0,3675 | 51,61 | 51,61 |
| Sul | 18-24h | 80 | 45 | 45/80 | 56,2% | 0,5543 | 69,89 | 69,89 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,11 | -0,04 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,06 | -0,03 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 94/96 | 97,9% | 0,10 | 0,02 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 94/96 | 97,9% | 0,10 | 0,09 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 48/80 | 60,0% | 0,52 | 0,52 |
| Nordeste | 0-1h | Precipitação (mm) | 6/6 | 100,0% | 0,02 | 0,02 |
| Nordeste | 1-6h | Precipitação (mm) | 30/30 | 100,0% | 0,00 | 0,00 |
| Nordeste | 6-12h | Precipitação (mm) | 36/36 | 100,0% | 0,01 | 0,01 |
| Nordeste | 12-18h | Precipitação (mm) | 36/36 | 100,0% | 0,02 | -0,00 |
| Nordeste | 18-24h | Precipitação (mm) | 18/30 | 60,0% | 0,00 | 0,00 |
| Norte | 0-1h | Precipitação (mm) | 5/6 | 83,3% | 0,00 | 0,00 |
| Norte | 1-6h | Precipitação (mm) | 27/30 | 90,0% | 0,02 | 0,02 |
| Norte | 6-12h | Precipitação (mm) | 35/36 | 97,2% | 0,45 | 0,23 |
| Norte | 12-18h | Precipitação (mm) | 36/36 | 100,0% | 0,19 | 0,19 |
| Norte | 18-24h | Precipitação (mm) | 18/30 | 60,0% | 0,44 | 0,07 |
| Sudeste | 0-1h | Precipitação (mm) | 16/16 | 100,0% | 0,37 | -0,36 |
| Sudeste | 1-6h | Precipitação (mm) | 80/80 | 100,0% | 0,30 | 0,08 |
| Sudeste | 6-12h | Precipitação (mm) | 96/96 | 100,0% | 0,01 | 0,00 |
| Sudeste | 12-18h | Precipitação (mm) | 96/96 | 100,0% | 0,09 | 0,08 |
| Sudeste | 18-24h | Precipitação (mm) | 48/80 | 60,0% | 0,40 | 0,23 |
| Sul | 0-1h | Precipitação (mm) | 14/16 | 87,5% | 0,11 | 0,02 |
| Sul | 1-6h | Precipitação (mm) | 73/80 | 91,2% | 0,19 | 0,18 |
| Sul | 6-12h | Precipitação (mm) | 90/96 | 93,8% | 0,46 | 0,45 |
| Sul | 12-18h | Precipitação (mm) | 90/96 | 93,8% | 0,59 | 0,57 |
| Sul | 18-24h | Precipitação (mm) | 45/80 | 56,2% | 0,38 | 0,38 |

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
| Centro-Oeste | 18-24h | Chance ≥ 30% | 48 | 1 | 25 | 0 | 22 | 100,0 | 96,2 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 48 | 0 | 1 | 0 | 47 | — | 100,0 |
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
| Nordeste | 18-24h | Chance ≥ 30% | 18 | 0 | 2 | 0 | 16 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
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
| Norte | 18-24h | Chance ≥ 30% | 18 | 3 | 9 | 0 | 6 | 100,0 | 75,0 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 2 | 2 | 0 | 0 | 0 | 100,0 | 0,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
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
| Sudeste | 18-24h | Chance ≥ 30% | 48 | 4 | 20 | 0 | 24 | 100,0 | 83,3 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 6 | 1 | 5 | 0 | 0 | 100,0 | 83,3 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 48 | 0 | 0 | 0 | 48 | — | — |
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
| Sul | 18-24h | Chance ≥ 30% | 45 | 1 | 41 | 0 | 3 | 100,0 | 97,6 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 8 | 0 | 8 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 45 | 0 | 0 | 0 | 45 | — | — |

</details>

## INMET · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 21 | 0 | 0/21 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 93 | 0 | 0/93 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 87 | 0 | 0/87 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 69 | 0 | 0/69 | 0,0% | — | — | — |
| Centro-Oeste | 24-42h | 51 | 0 | 0/51 | 0,0% | — | — | — |
| Nordeste | 0-1h | 14 | 0 | 0/14 | 0,0% | — | — | — |
| Nordeste | 1-6h | 62 | 0 | 0/62 | 0,0% | — | — | — |
| Nordeste | 6-12h | 58 | 0 | 0/58 | 0,0% | — | — | — |
| Nordeste | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 18-24h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Nordeste | 24-42h | 34 | 0 | 0/34 | 0,0% | — | — | — |
| Norte | 0-1h | 14 | 0 | 0/14 | 0,0% | — | — | — |
| Norte | 1-6h | 62 | 0 | 0/62 | 0,0% | — | — | — |
| Norte | 6-12h | 58 | 0 | 0/58 | 0,0% | — | — | — |
| Norte | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 18-24h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Norte | 24-42h | 34 | 0 | 0/34 | 0,0% | — | — | — |
| Sudeste | 0-1h | 7 | 0 | 0/7 | 0,0% | — | — | — |
| Sudeste | 1-6h | 31 | 0 | 0/31 | 0,0% | — | — | — |
| Sudeste | 6-12h | 29 | 0 | 0/29 | 0,0% | — | — | — |
| Sudeste | 12-18h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 18-24h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Sudeste | 24-42h | 17 | 0 | 0/17 | 0,0% | — | — | — |
| Sul | 0-1h | 12 | 0 | 0/14 | 0,0% | — | — | — |
| Sul | 1-6h | 52 | 0 | 0/62 | 0,0% | — | — | — |
| Sul | 6-12h | 46 | 0 | 0/58 | 0,0% | — | — | — |
| Sul | 12-18h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 18-24h | 46 | 0 | 0/46 | 0,0% | — | — | — |
| Sul | 24-42h | 34 | 0 | 0/34 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 0/21 | 0,0% | — | — |
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/21 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Rajada (km/h) | 0/93 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/93 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Rajada (km/h) | 0/87 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/87 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/69 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Rajada (km/h) | 0/51 | 0,0% | — | — |
| Centro-Oeste | 24-42h | Precipitação (mm) | 0/51 | 0,0% | — | — |
| Nordeste | 0-1h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Nordeste | 1-6h | Rajada (km/h) | 0/62 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/62 | 0,0% | — | — |
| Nordeste | 6-12h | Rajada (km/h) | 0/58 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/58 | 0,0% | — | — |
| Nordeste | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Nordeste | 24-42h | Rajada (km/h) | 0/34 | 0,0% | — | — |
| Nordeste | 24-42h | Precipitação (mm) | 0/34 | 0,0% | — | — |
| Norte | 0-1h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Norte | 1-6h | Rajada (km/h) | 0/62 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/62 | 0,0% | — | — |
| Norte | 6-12h | Rajada (km/h) | 0/58 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/58 | 0,0% | — | — |
| Norte | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Norte | 24-42h | Rajada (km/h) | 0/34 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/34 | 0,0% | — | — |
| Sudeste | 0-1h | Rajada (km/h) | 0/7 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/7 | 0,0% | — | — |
| Sudeste | 1-6h | Rajada (km/h) | 0/31 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/31 | 0,0% | — | — |
| Sudeste | 6-12h | Rajada (km/h) | 0/29 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/29 | 0,0% | — | — |
| Sudeste | 12-18h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 0/23 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Sudeste | 24-42h | Rajada (km/h) | 0/17 | 0,0% | — | — |
| Sudeste | 24-42h | Precipitação (mm) | 0/17 | 0,0% | — | — |
| Sul | 0-1h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Sul | 1-6h | Rajada (km/h) | 0/62 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/62 | 0,0% | — | — |
| Sul | 6-12h | Rajada (km/h) | 0/58 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/58 | 0,0% | — | — |
| Sul | 12-18h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 0/46 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/46 | 0,0% | — | — |
| Sul | 24-42h | Rajada (km/h) | 0/34 | 0,0% | — | — |
| Sul | 24-42h | Precipitação (mm) | 0/34 | 0,0% | — | — |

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
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 24-42h | Rajada ≥ 45 km/h | 0 | — | — | — | — | — | — |
| Centro-Oeste | 24-42h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 24-42h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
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
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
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
| Centro-Oeste | 1-6h | 310 | 170 | 170/310 | 54,8% | 0,1178 | 11,19 | 12,11 |
| Centro-Oeste | 6-12h | 250 | 132 | 132/250 | 52,8% | 0,1345 | 14,08 | 15,37 |
| Centro-Oeste | 12-18h | 50 | 32 | 32/50 | 64,0% | 0,0662 | 18,09 | 18,09 |
| Centro-Oeste | 18-24h | 190 | 118 | 118/190 | 62,1% | 0,0510 | 7,50 | 8,36 |
| Nordeste | 0-1h | 70 | 18 | 18/70 | 25,7% | 0,0667 | 14,39 | 14,39 |
| Nordeste | 1-6h | 310 | 145 | 145/310 | 46,8% | 0,0752 | 16,52 | 16,52 |
| Nordeste | 6-12h | 250 | 117 | 117/250 | 46,8% | 0,0607 | 14,59 | 14,59 |
| Nordeste | 12-18h | 50 | 29 | 29/50 | 58,0% | 0,0713 | 18,76 | 18,76 |
| Nordeste | 18-24h | 190 | 100 | 100/190 | 52,6% | 0,0663 | 15,43 | 15,43 |
| Norte | 0-1h | 70 | 16 | 16/70 | 22,9% | 0,1653 | 15,62 | 17,12 |
| Norte | 1-6h | 310 | 134 | 134/310 | 43,2% | 0,2917 | 35,78 | 39,00 |
| Norte | 6-12h | 250 | 103 | 103/250 | 41,2% | 0,2588 | 30,93 | 35,46 |
| Norte | 12-18h | 50 | 24 | 24/50 | 48,0% | 0,1680 | 25,42 | 25,42 |
| Norte | 18-24h | 190 | 94 | 94/190 | 49,5% | 0,1278 | 14,88 | 18,93 |
| Sudeste | 0-1h | 70 | 20 | 20/70 | 28,6% | 0,1221 | 10,95 | 18,85 |
| Sudeste | 1-6h | 310 | 169 | 169/310 | 54,5% | 0,1205 | 15,50 | 15,50 |
| Sudeste | 6-12h | 250 | 134 | 134/250 | 53,6% | 0,1563 | 14,53 | 15,54 |
| Sudeste | 12-18h | 50 | 35 | 35/50 | 70,0% | 0,1606 | 22,14 | 22,14 |
| Sudeste | 18-24h | 190 | 112 | 112/190 | 58,9% | 0,0837 | 7,62 | 8,58 |
| Sul | 0-1h | 70 | 36 | 36/70 | 51,4% | 0,3296 | 47,75 | 47,75 |
| Sul | 1-6h | 310 | 220 | 220/310 | 71,0% | 0,4088 | 45,20 | 45,93 |
| Sul | 6-12h | 250 | 181 | 181/250 | 72,4% | 0,4114 | 45,89 | 47,02 |
| Sul | 12-18h | 50 | 39 | 39/50 | 78,0% | 0,3993 | 50,54 | 50,54 |
| Sul | 18-24h | 190 | 143 | 143/190 | 75,3% | 0,2175 | 31,71 | 31,71 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Ponto de orvalho (°C) | 48/70 | 68,6% | 1,31 | 0,79 |
| Centro-Oeste | 0-1h | Rajada (km/h) | 25/70 | 35,7% | 7,00 | 2,68 |
| Centro-Oeste | 0-1h | Precipitação (mm) | 20/70 | 28,6% | 1,06 | -1,03 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 48/70 | 68,6% | 1,38 | -0,03 |
| Centro-Oeste | 0-1h | Vento · 10 min (km/h) | 48/70 | 68,6% | 4,40 | 1,57 |
| Centro-Oeste | 1-6h | Ponto de orvalho (°C) | 181/320 | 56,6% | 1,80 | 1,25 |
| Centro-Oeste | 1-6h | Rajada (km/h) | 186/310 | 60,0% | 7,59 | 0,17 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 170/310 | 54,8% | 0,69 | -0,63 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 181/320 | 56,6% | 1,81 | 0,27 |
| Centro-Oeste | 1-6h | Vento · 10 min (km/h) | 181/320 | 56,6% | 4,09 | 0,34 |
| Centro-Oeste | 6-12h | Ponto de orvalho (°C) | 176/290 | 60,7% | 1,93 | 1,60 |
| Centro-Oeste | 6-12h | Rajada (km/h) | 146/250 | 58,4% | 8,27 | 0,18 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 132/250 | 52,8% | 0,73 | -0,18 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 176/290 | 60,7% | 2,05 | 0,37 |
| Centro-Oeste | 6-12h | Vento · 10 min (km/h) | 176/290 | 60,7% | 3,90 | 0,71 |
| Centro-Oeste | 12-18h | Ponto de orvalho (°C) | 10/10 | 100,0% | 1,25 | 1,25 |
| Centro-Oeste | 12-18h | Rajada (km/h) | 37/50 | 74,0% | 5,82 | 0,60 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 32/50 | 64,0% | 0,08 | -0,06 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 1,46 | 0,48 |
| Centro-Oeste | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 3,02 | -1,91 |
| Centro-Oeste | 18-24h | Ponto de orvalho (°C) | 142/220 | 64,5% | 1,79 | 1,34 |
| Centro-Oeste | 18-24h | Rajada (km/h) | 124/190 | 65,3% | 6,51 | 1,64 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 118/190 | 62,1% | 0,89 | -0,66 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 142/220 | 64,5% | 1,93 | 0,40 |
| Centro-Oeste | 18-24h | Vento · 10 min (km/h) | 142/220 | 64,5% | 4,00 | 1,13 |
| Nordeste | 0-1h | Ponto de orvalho (°C) | 43/70 | 61,4% | 1,71 | 0,15 |
| Nordeste | 0-1h | Rajada (km/h) | 20/70 | 28,6% | 6,67 | 4,50 |
| Nordeste | 0-1h | Precipitação (mm) | 18/70 | 25,7% | 0,06 | 0,06 |
| Nordeste | 0-1h | Temperatura (°C) | 45/70 | 64,3% | 1,14 | -0,13 |
| Nordeste | 0-1h | Vento · 10 min (km/h) | 45/70 | 64,3% | 5,38 | 3,94 |
| Nordeste | 1-6h | Ponto de orvalho (°C) | 158/320 | 49,4% | 2,03 | -0,00 |
| Nordeste | 1-6h | Rajada (km/h) | 166/310 | 53,5% | 7,45 | 5,81 |
| Nordeste | 1-6h | Precipitação (mm) | 145/310 | 46,8% | 0,06 | 0,06 |
| Nordeste | 1-6h | Temperatura (°C) | 160/320 | 50,0% | 1,20 | -0,06 |
| Nordeste | 1-6h | Vento · 10 min (km/h) | 160/320 | 50,0% | 5,32 | 3,90 |
| Nordeste | 6-12h | Ponto de orvalho (°C) | 154/290 | 53,1% | 1,90 | 0,13 |
| Nordeste | 6-12h | Rajada (km/h) | 132/250 | 52,8% | 7,28 | 5,91 |
| Nordeste | 6-12h | Precipitação (mm) | 117/250 | 46,8% | 0,06 | 0,06 |
| Nordeste | 6-12h | Temperatura (°C) | 157/290 | 54,1% | 1,33 | -0,06 |
| Nordeste | 6-12h | Vento · 10 min (km/h) | 157/290 | 54,1% | 5,12 | 4,16 |
| Nordeste | 12-18h | Ponto de orvalho (°C) | 9/10 | 90,0% | 2,24 | 0,42 |
| Nordeste | 12-18h | Rajada (km/h) | 34/50 | 68,0% | 6,57 | 6,14 |
| Nordeste | 12-18h | Precipitação (mm) | 29/50 | 58,0% | 0,04 | 0,04 |
| Nordeste | 12-18h | Temperatura (°C) | 9/10 | 90,0% | 0,49 | -0,27 |
| Nordeste | 12-18h | Vento · 10 min (km/h) | 9/10 | 90,0% | 5,59 | 5,59 |
| Nordeste | 18-24h | Ponto de orvalho (°C) | 126/220 | 57,3% | 2,05 | 0,28 |
| Nordeste | 18-24h | Rajada (km/h) | 114/190 | 60,0% | 7,04 | 5,49 |
| Nordeste | 18-24h | Precipitação (mm) | 100/190 | 52,6% | 0,04 | 0,04 |
| Nordeste | 18-24h | Temperatura (°C) | 129/220 | 58,6% | 1,35 | -0,25 |
| Nordeste | 18-24h | Vento · 10 min (km/h) | 129/220 | 58,6% | 5,25 | 4,52 |
| Norte | 0-1h | Ponto de orvalho (°C) | 40/70 | 57,1% | 1,30 | 0,46 |
| Norte | 0-1h | Rajada (km/h) | 28/70 | 40,0% | 7,54 | 5,56 |
| Norte | 0-1h | Precipitação (mm) | 16/70 | 22,9% | 0,24 | 0,05 |
| Norte | 0-1h | Temperatura (°C) | 48/70 | 68,6% | 1,51 | -1,04 |
| Norte | 0-1h | Vento · 10 min (km/h) | 48/70 | 68,6% | 3,93 | 2,13 |
| Norte | 1-6h | Ponto de orvalho (°C) | 159/320 | 49,7% | 1,68 | 0,41 |
| Norte | 1-6h | Rajada (km/h) | 190/310 | 61,3% | 8,44 | 5,26 |
| Norte | 1-6h | Precipitação (mm) | 134/310 | 43,2% | 0,24 | 0,06 |
| Norte | 1-6h | Temperatura (°C) | 183/320 | 57,2% | 1,55 | -0,91 |
| Norte | 1-6h | Vento · 10 min (km/h) | 183/320 | 57,2% | 4,44 | 2,81 |
| Norte | 6-12h | Ponto de orvalho (°C) | 155/290 | 53,4% | 1,87 | 0,76 |
| Norte | 6-12h | Rajada (km/h) | 151/250 | 60,4% | 7,92 | 4,50 |
| Norte | 6-12h | Precipitação (mm) | 103/250 | 41,2% | 0,30 | 0,14 |
| Norte | 6-12h | Temperatura (°C) | 179/290 | 61,7% | 1,71 | -1,29 |
| Norte | 6-12h | Vento · 10 min (km/h) | 179/290 | 61,7% | 4,40 | 2,62 |
| Norte | 12-18h | Ponto de orvalho (°C) | 8/10 | 80,0% | 2,18 | -0,50 |
| Norte | 12-18h | Rajada (km/h) | 34/50 | 68,0% | 6,67 | 5,50 |
| Norte | 12-18h | Precipitação (mm) | 24/50 | 48,0% | 0,20 | 0,20 |
| Norte | 12-18h | Temperatura (°C) | 9/10 | 90,0% | 1,68 | -0,01 |
| Norte | 12-18h | Vento · 10 min (km/h) | 9/10 | 90,0% | 5,39 | 2,97 |
| Norte | 18-24h | Ponto de orvalho (°C) | 119/220 | 54,1% | 1,55 | 0,57 |
| Norte | 18-24h | Rajada (km/h) | 125/190 | 65,8% | 7,73 | 5,29 |
| Norte | 18-24h | Precipitação (mm) | 94/190 | 49,5% | 0,23 | 0,08 |
| Norte | 18-24h | Temperatura (°C) | 141/220 | 64,1% | 1,40 | -0,88 |
| Norte | 18-24h | Vento · 10 min (km/h) | 141/220 | 64,1% | 4,34 | 3,08 |
| Sudeste | 0-1h | Ponto de orvalho (°C) | 47/70 | 67,1% | 1,04 | 0,36 |
| Sudeste | 0-1h | Rajada (km/h) | 20/70 | 28,6% | 10,62 | 1,30 |
| Sudeste | 0-1h | Precipitação (mm) | 20/70 | 28,6% | 0,18 | 0,04 |
| Sudeste | 0-1h | Temperatura (°C) | 47/70 | 67,1% | 1,23 | -0,63 |
| Sudeste | 0-1h | Vento · 10 min (km/h) | 47/70 | 67,1% | 3,34 | 0,79 |
| Sudeste | 1-6h | Ponto de orvalho (°C) | 164/320 | 51,2% | 1,31 | 0,90 |
| Sudeste | 1-6h | Rajada (km/h) | 172/310 | 55,5% | 8,04 | 3,56 |
| Sudeste | 1-6h | Precipitação (mm) | 169/310 | 54,5% | 0,36 | 0,13 |
| Sudeste | 1-6h | Temperatura (°C) | 164/320 | 51,2% | 1,50 | -0,63 |
| Sudeste | 1-6h | Vento · 10 min (km/h) | 164/320 | 51,2% | 3,74 | 0,83 |
| Sudeste | 6-12h | Ponto de orvalho (°C) | 161/290 | 55,5% | 1,54 | 1,10 |
| Sudeste | 6-12h | Rajada (km/h) | 135/250 | 54,0% | 9,38 | 2,83 |
| Sudeste | 6-12h | Precipitação (mm) | 134/250 | 53,6% | 0,58 | 0,34 |
| Sudeste | 6-12h | Temperatura (°C) | 161/290 | 55,5% | 1,61 | -0,40 |
| Sudeste | 6-12h | Vento · 10 min (km/h) | 161/290 | 55,5% | 4,37 | 1,44 |
| Sudeste | 12-18h | Ponto de orvalho (°C) | 10/10 | 100,0% | 1,46 | 1,14 |
| Sudeste | 12-18h | Rajada (km/h) | 35/50 | 70,0% | 9,11 | 4,09 |
| Sudeste | 12-18h | Precipitação (mm) | 35/50 | 70,0% | 0,23 | 0,20 |
| Sudeste | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 1,92 | -1,60 |
| Sudeste | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 3,14 | 0,45 |
| Sudeste | 18-24h | Ponto de orvalho (°C) | 129/220 | 58,6% | 1,49 | 1,09 |
| Sudeste | 18-24h | Rajada (km/h) | 114/190 | 60,0% | 8,35 | 4,83 |
| Sudeste | 18-24h | Precipitação (mm) | 112/190 | 58,9% | 0,19 | 0,03 |
| Sudeste | 18-24h | Temperatura (°C) | 129/220 | 58,6% | 1,19 | -0,02 |
| Sudeste | 18-24h | Vento · 10 min (km/h) | 129/220 | 58,6% | 3,86 | 1,67 |
| Sul | 0-1h | Ponto de orvalho (°C) | 55/70 | 78,6% | 0,97 | 0,03 |
| Sul | 0-1h | Rajada (km/h) | 36/70 | 51,4% | 7,77 | 6,18 |
| Sul | 0-1h | Precipitação (mm) | 36/70 | 51,4% | 0,53 | 0,53 |
| Sul | 0-1h | Temperatura (°C) | 55/70 | 78,6% | 1,15 | -0,14 |
| Sul | 0-1h | Vento · 10 min (km/h) | 55/70 | 78,6% | 5,77 | 3,46 |
| Sul | 1-6h | Ponto de orvalho (°C) | 213/320 | 66,6% | 1,01 | -0,03 |
| Sul | 1-6h | Rajada (km/h) | 220/310 | 71,0% | 9,41 | 6,73 |
| Sul | 1-6h | Precipitação (mm) | 220/310 | 71,0% | 1,23 | 0,76 |
| Sul | 1-6h | Temperatura (°C) | 213/320 | 66,6% | 1,48 | -0,60 |
| Sul | 1-6h | Vento · 10 min (km/h) | 212/320 | 66,2% | 5,41 | 3,36 |
| Sul | 6-12h | Ponto de orvalho (°C) | 214/290 | 73,8% | 1,16 | 0,14 |
| Sul | 6-12h | Rajada (km/h) | 181/250 | 72,4% | 10,49 | 7,47 |
| Sul | 6-12h | Precipitação (mm) | 181/250 | 72,4% | 0,88 | 0,34 |
| Sul | 6-12h | Temperatura (°C) | 214/290 | 73,8% | 1,47 | -0,66 |
| Sul | 6-12h | Vento · 10 min (km/h) | 213/290 | 73,4% | 6,05 | 4,23 |
| Sul | 12-18h | Ponto de orvalho (°C) | 10/10 | 100,0% | 1,66 | 0,40 |
| Sul | 12-18h | Rajada (km/h) | 39/50 | 78,0% | 11,53 | 8,86 |
| Sul | 12-18h | Precipitação (mm) | 39/50 | 78,0% | 0,40 | 0,13 |
| Sul | 12-18h | Temperatura (°C) | 10/10 | 100,0% | 2,28 | -1,66 |
| Sul | 12-18h | Vento · 10 min (km/h) | 10/10 | 100,0% | 6,10 | 4,69 |
| Sul | 18-24h | Ponto de orvalho (°C) | 162/220 | 73,6% | 1,29 | 0,63 |
| Sul | 18-24h | Rajada (km/h) | 143/190 | 75,3% | 9,83 | 6,71 |
| Sul | 18-24h | Precipitação (mm) | 143/190 | 75,3% | 0,24 | 0,23 |
| Sul | 18-24h | Temperatura (°C) | 162/220 | 73,6% | 1,70 | -0,52 |
| Sul | 18-24h | Vento · 10 min (km/h) | 162/220 | 73,6% | 5,74 | 3,76 |

### Testes de alarme

O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. Como todas já têm aviso, só os acertos e falsos alarmes são informativos.

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 25 | 0 | 0 | 0 | 25 | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 20 | 1 | 0 | 0 | 19 | 100,0 | 0,0 |
| Centro-Oeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 1 | 19 | 0,0 | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 186 | 0 | 3 | 6 | 177 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 170 | 7 | 37 | 7 | 119 | 50,0 | 84,1 |
| Centro-Oeste | 1-6h | 0 mm com chance ≥ 50% | 10 | 0 | 10 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 170 | 0 | 0 | 5 | 165 | 0,0 | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 146 | 0 | 2 | 6 | 138 | 0,0 | 100,0 |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 132 | 7 | 38 | 4 | 83 | 63,6 | 84,4 |
| Centro-Oeste | 6-12h | 0 mm com chance ≥ 50% | 8 | 0 | 8 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 132 | 0 | 1 | 3 | 128 | 0,0 | 100,0 |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 37 | 0 | 0 | 0 | 37 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 32 | 1 | 6 | 0 | 25 | 100,0 | 85,7 |
| Centro-Oeste | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 124 | 0 | 1 | 1 | 122 | 0,0 | 100,0 |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 118 | 5 | 13 | 1 | 99 | 83,3 | 72,2 |
| Centro-Oeste | 18-24h | 0 mm com chance ≥ 50% | 5 | 3 | 2 | 0 | 0 | 100,0 | 40,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 118 | 0 | 1 | 4 | 113 | 0,0 | 100,0 |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 0 | 19 | — | 100,0 |
| Nordeste | 0-1h | Chance ≥ 30% | 18 | 0 | 3 | 0 | 15 | — | 100,0 |
| Nordeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 166 | 0 | 11 | 0 | 155 | — | 100,0 |
| Nordeste | 1-6h | Chance ≥ 30% | 145 | 0 | 31 | 0 | 114 | — | 100,0 |
| Nordeste | 1-6h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 145 | 0 | 0 | 0 | 145 | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 132 | 0 | 11 | 1 | 120 | 0,0 | 100,0 |
| Nordeste | 6-12h | Chance ≥ 30% | 117 | 0 | 19 | 0 | 98 | — | 100,0 |
| Nordeste | 6-12h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 117 | 0 | 0 | 0 | 117 | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 34 | 0 | 3 | 1 | 30 | 0,0 | 100,0 |
| Nordeste | 12-18h | Chance ≥ 30% | 29 | 0 | 8 | 0 | 21 | — | 100,0 |
| Nordeste | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 29 | 0 | 0 | 0 | 29 | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 114 | 0 | 4 | 0 | 110 | — | 100,0 |
| Nordeste | 18-24h | Chance ≥ 30% | 100 | 0 | 18 | 0 | 82 | — | 100,0 |
| Nordeste | 18-24h | 0 mm com chance ≥ 50% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 100 | 0 | 0 | 0 | 100 | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 28 | 0 | 0 | 0 | 28 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 16 | 1 | 5 | 1 | 9 | 50,0 | 83,3 |
| Norte | 0-1h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 16 | 0 | 0 | 0 | 16 | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 190 | 0 | 0 | 2 | 188 | 0,0 | — |
| Norte | 1-6h | Chance ≥ 30% | 134 | 7 | 72 | 3 | 52 | 70,0 | 91,1 |
| Norte | 1-6h | 0 mm com chance ≥ 50% | 27 | 4 | 23 | 0 | 0 | 100,0 | 85,2 |
| Norte | 1-6h | Volume ≥ 6 mm | 134 | 0 | 0 | 0 | 134 | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 151 | 0 | 0 | 2 | 149 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 103 | 4 | 55 | 4 | 40 | 50,0 | 93,2 |
| Norte | 6-12h | 0 mm com chance ≥ 50% | 17 | 2 | 15 | 0 | 0 | 100,0 | 88,2 |
| Norte | 6-12h | Volume ≥ 6 mm | 103 | 0 | 0 | 0 | 103 | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 34 | 0 | 0 | 0 | 34 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 24 | 0 | 11 | 1 | 12 | 0,0 | 100,0 |
| Norte | 12-18h | 0 mm com chance ≥ 50% | 1 | 0 | 1 | 0 | 0 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 24 | 0 | 0 | 0 | 24 | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 125 | 0 | 0 | 1 | 124 | 0,0 | — |
| Norte | 18-24h | Chance ≥ 30% | 94 | 3 | 28 | 4 | 59 | 42,9 | 90,3 |
| Norte | 18-24h | 0 mm com chance ≥ 50% | 4 | 1 | 3 | 0 | 0 | 100,0 | 75,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 94 | 0 | 1 | 0 | 93 | — | 100,0 |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 20 | 0 | 1 | 1 | 18 | 0,0 | 100,0 |
| Sudeste | 0-1h | Chance ≥ 30% | 20 | 1 | 5 | 1 | 13 | 50,0 | 83,3 |
| Sudeste | 0-1h | 0 mm com chance ≥ 50% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 20 | 0 | 0 | 0 | 20 | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 172 | 0 | 6 | 4 | 162 | 0,0 | 100,0 |
| Sudeste | 1-6h | Chance ≥ 30% | 169 | 16 | 45 | 3 | 105 | 84,2 | 73,8 |
| Sudeste | 1-6h | 0 mm com chance ≥ 50% | 9 | 4 | 5 | 0 | 0 | 100,0 | 55,6 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 169 | 0 | 0 | 1 | 168 | 0,0 | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 135 | 0 | 4 | 4 | 127 | 0,0 | 100,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 134 | 15 | 37 | 5 | 77 | 75,0 | 71,2 |
| Sudeste | 6-12h | 0 mm com chance ≥ 50% | 11 | 4 | 7 | 0 | 0 | 100,0 | 63,6 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 134 | 0 | 4 | 1 | 129 | 0,0 | 100,0 |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 35 | 0 | 0 | 0 | 35 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 35 | 2 | 13 | 1 | 19 | 66,7 | 86,7 |
| Sudeste | 12-18h | 0 mm com chance ≥ 50% | 2 | 0 | 2 | 0 | 0 | — | 100,0 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 35 | 0 | 0 | 0 | 35 | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 114 | 0 | 1 | 1 | 112 | 0,0 | 100,0 |
| Sudeste | 18-24h | Chance ≥ 30% | 112 | 7 | 19 | 4 | 82 | 63,6 | 73,1 |
| Sudeste | 18-24h | 0 mm com chance ≥ 50% | 6 | 3 | 3 | 0 | 0 | 100,0 | 50,0 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 112 | 0 | 0 | 0 | 112 | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 36 | 0 | 0 | 0 | 36 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 36 | 0 | 25 | 0 | 11 | — | 100,0 |
| Sul | 0-1h | 0 mm com chance ≥ 50% | 3 | 0 | 3 | 0 | 0 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 36 | 0 | 0 | 0 | 36 | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 220 | 1 | 5 | 2 | 212 | 33,3 | 83,3 |
| Sul | 1-6h | Chance ≥ 30% | 220 | 22 | 139 | 4 | 55 | 84,6 | 86,3 |
| Sul | 1-6h | 0 mm com chance ≥ 50% | 15 | 2 | 13 | 0 | 0 | 100,0 | 86,7 |
| Sul | 1-6h | Volume ≥ 6 mm | 220 | 1 | 9 | 2 | 208 | 33,3 | 90,0 |
| Sul | 6-12h | Rajada ≥ 45 km/h | 181 | 1 | 8 | 2 | 170 | 33,3 | 88,9 |
| Sul | 6-12h | Chance ≥ 30% | 181 | 13 | 113 | 3 | 52 | 81,2 | 89,7 |
| Sul | 6-12h | 0 mm com chance ≥ 50% | 16 | 2 | 14 | 0 | 0 | 100,0 | 87,5 |
| Sul | 6-12h | Volume ≥ 6 mm | 181 | 0 | 2 | 2 | 177 | 0,0 | 100,0 |
| Sul | 12-18h | Rajada ≥ 45 km/h | 39 | 0 | 2 | 0 | 37 | — | 100,0 |
| Sul | 12-18h | Chance ≥ 30% | 39 | 2 | 24 | 0 | 13 | 100,0 | 92,3 |
| Sul | 12-18h | 0 mm com chance ≥ 50% | 6 | 0 | 6 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 39 | 0 | 0 | 0 | 39 | — | — |
| Sul | 18-24h | Rajada ≥ 45 km/h | 143 | 0 | 4 | 0 | 139 | — | 100,0 |
| Sul | 18-24h | Chance ≥ 30% | 143 | 0 | 64 | 4 | 75 | 0,0 | 100,0 |
| Sul | 18-24h | 0 mm com chance ≥ 50% | 7 | 0 | 7 | 0 | 0 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 143 | 0 | 0 | 0 | 143 | — | — |

</details>

## NOAA-AWC · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Ponto de orvalho (°C) | 21/21 | 100,0% | 1,50 | -0,24 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 21/21 | 100,0% | 1,58 | 0,53 |
| Centro-Oeste | 0-1h | Vento (km/h) | 21/21 | 100,0% | 6,24 | -4,40 |
| Centro-Oeste | 1-6h | Ponto de orvalho (°C) | 95/96 | 99,0% | 1,50 | -0,40 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 95/96 | 99,0% | 1,91 | 0,45 |
| Centro-Oeste | 1-6h | Vento (km/h) | 95/96 | 99,0% | 5,09 | -4,06 |
| Centro-Oeste | 6-12h | Ponto de orvalho (°C) | 89/90 | 98,9% | 1,60 | -0,02 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 89/90 | 98,9% | 1,77 | 0,19 |
| Centro-Oeste | 6-12h | Vento (km/h) | 89/90 | 98,9% | 4,31 | -2,03 |
| Centro-Oeste | 12-18h | Ponto de orvalho (°C) | 71/72 | 98,6% | 1,40 | -0,04 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 71/72 | 98,6% | 1,55 | -0,38 |
| Centro-Oeste | 12-18h | Vento (km/h) | 71/72 | 98,6% | 3,74 | -1,58 |
| Centro-Oeste | 18-24h | Ponto de orvalho (°C) | 69/69 | 100,0% | 1,44 | 0,08 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 69/69 | 100,0% | 1,63 | 0,28 |
| Centro-Oeste | 18-24h | Vento (km/h) | 69/69 | 100,0% | 4,64 | -2,49 |
| Centro-Oeste | 24-42h | Ponto de orvalho (°C) | 54/54 | 100,0% | 0,96 | 0,44 |
| Centro-Oeste | 24-42h | Temperatura (°C) | 54/54 | 100,0% | 1,94 | 0,47 |
| Centro-Oeste | 24-42h | Vento (km/h) | 54/54 | 100,0% | 5,57 | -3,45 |
| Nordeste | 0-1h | Ponto de orvalho (°C) | 14/28 | 50,0% | 1,24 | -1,24 |
| Nordeste | 0-1h | Temperatura (°C) | 14/28 | 50,0% | 1,55 | -1,55 |
| Nordeste | 0-1h | Vento (km/h) | 14/28 | 50,0% | 5,12 | -5,10 |
| Nordeste | 1-6h | Ponto de orvalho (°C) | 64/128 | 50,0% | 1,06 | -1,03 |
| Nordeste | 1-6h | Temperatura (°C) | 64/128 | 50,0% | 1,26 | -1,21 |
| Nordeste | 1-6h | Vento (km/h) | 64/128 | 50,0% | 4,79 | -4,00 |
| Nordeste | 6-12h | Ponto de orvalho (°C) | 60/120 | 50,0% | 1,05 | -1,04 |
| Nordeste | 6-12h | Temperatura (°C) | 60/120 | 50,0% | 0,99 | -0,92 |
| Nordeste | 6-12h | Vento (km/h) | 60/120 | 50,0% | 3,81 | -2,90 |
| Nordeste | 12-18h | Ponto de orvalho (°C) | 48/96 | 50,0% | 1,01 | -0,96 |
| Nordeste | 12-18h | Temperatura (°C) | 48/96 | 50,0% | 1,11 | -1,07 |
| Nordeste | 12-18h | Vento (km/h) | 48/96 | 50,0% | 3,01 | -1,94 |
| Nordeste | 18-24h | Ponto de orvalho (°C) | 46/92 | 50,0% | 0,83 | -0,79 |
| Nordeste | 18-24h | Temperatura (°C) | 46/92 | 50,0% | 1,10 | -1,08 |
| Nordeste | 18-24h | Vento (km/h) | 46/92 | 50,0% | 3,41 | -2,28 |
| Nordeste | 24-42h | Ponto de orvalho (°C) | 36/72 | 50,0% | 0,76 | -0,64 |
| Nordeste | 24-42h | Temperatura (°C) | 36/72 | 50,0% | 1,17 | -1,16 |
| Nordeste | 24-42h | Vento (km/h) | 36/72 | 50,0% | 4,05 | -3,47 |
| Norte | 0-1h | Ponto de orvalho (°C) | 14/14 | 100,0% | 0,94 | -0,76 |
| Norte | 0-1h | Temperatura (°C) | 14/14 | 100,0% | 1,29 | -0,48 |
| Norte | 0-1h | Vento (km/h) | 14/14 | 100,0% | 5,46 | -0,69 |
| Norte | 1-6h | Ponto de orvalho (°C) | 64/64 | 100,0% | 0,84 | -0,77 |
| Norte | 1-6h | Temperatura (°C) | 64/64 | 100,0% | 1,19 | -0,32 |
| Norte | 1-6h | Vento (km/h) | 64/64 | 100,0% | 4,16 | -2,96 |
| Norte | 6-12h | Ponto de orvalho (°C) | 60/60 | 100,0% | 0,89 | -0,68 |
| Norte | 6-12h | Temperatura (°C) | 60/60 | 100,0% | 1,33 | -0,75 |
| Norte | 6-12h | Vento (km/h) | 60/60 | 100,0% | 4,42 | -2,84 |
| Norte | 12-18h | Ponto de orvalho (°C) | 48/48 | 100,0% | 0,76 | -0,32 |
| Norte | 12-18h | Temperatura (°C) | 48/48 | 100,0% | 0,98 | -0,67 |
| Norte | 12-18h | Vento (km/h) | 48/48 | 100,0% | 3,93 | -2,46 |
| Norte | 18-24h | Ponto de orvalho (°C) | 46/46 | 100,0% | 0,55 | -0,25 |
| Norte | 18-24h | Temperatura (°C) | 46/46 | 100,0% | 1,18 | -0,82 |
| Norte | 18-24h | Vento (km/h) | 46/46 | 100,0% | 4,41 | -2,79 |
| Norte | 24-42h | Ponto de orvalho (°C) | 36/36 | 100,0% | 0,86 | -0,53 |
| Norte | 24-42h | Temperatura (°C) | 36/36 | 100,0% | 1,16 | -0,90 |
| Norte | 24-42h | Vento (km/h) | 36/36 | 100,0% | 4,10 | -2,83 |
| Sudeste | 0-1h | Ponto de orvalho (°C) | 15/21 | 71,4% | 1,06 | 0,50 |
| Sudeste | 0-1h | Temperatura (°C) | 15/21 | 71,4% | 2,26 | -1,53 |
| Sudeste | 0-1h | Vento (km/h) | 15/21 | 71,4% | 5,68 | -4,71 |
| Sudeste | 1-6h | Ponto de orvalho (°C) | 70/96 | 72,9% | 1,39 | 0,75 |
| Sudeste | 1-6h | Temperatura (°C) | 70/96 | 72,9% | 2,36 | -1,60 |
| Sudeste | 1-6h | Vento (km/h) | 70/96 | 72,9% | 7,62 | -7,21 |
| Sudeste | 6-12h | Ponto de orvalho (°C) | 58/90 | 64,4% | 1,77 | 1,41 |
| Sudeste | 6-12h | Temperatura (°C) | 58/90 | 64,4% | 2,15 | -1,14 |
| Sudeste | 6-12h | Vento (km/h) | 58/90 | 64,4% | 7,42 | -7,15 |
| Sudeste | 12-18h | Ponto de orvalho (°C) | 50/72 | 69,4% | 1,49 | 1,24 |
| Sudeste | 12-18h | Temperatura (°C) | 50/72 | 69,4% | 1,70 | 0,48 |
| Sudeste | 12-18h | Vento (km/h) | 50/72 | 69,4% | 7,66 | -7,21 |
| Sudeste | 18-24h | Ponto de orvalho (°C) | 51/69 | 73,9% | 1,05 | 0,87 |
| Sudeste | 18-24h | Temperatura (°C) | 51/69 | 73,9% | 1,95 | -0,61 |
| Sudeste | 18-24h | Vento (km/h) | 51/69 | 73,9% | 7,05 | -6,57 |
| Sudeste | 24-42h | Ponto de orvalho (°C) | 43/54 | 79,6% | 1,25 | 0,85 |
| Sudeste | 24-42h | Temperatura (°C) | 43/54 | 79,6% | 1,60 | -0,07 |
| Sudeste | 24-42h | Vento (km/h) | 43/54 | 79,6% | 6,71 | -5,84 |
| Sul | 0-1h | Ponto de orvalho (°C) | 17/28 | 60,7% | 1,06 | -0,12 |
| Sul | 0-1h | Temperatura (°C) | 17/28 | 60,7% | 0,82 | -0,11 |
| Sul | 0-1h | Vento (km/h) | 17/28 | 60,7% | 6,03 | -1,70 |
| Sul | 1-6h | Ponto de orvalho (°C) | 74/128 | 57,8% | 0,99 | -0,03 |
| Sul | 1-6h | Temperatura (°C) | 74/128 | 57,8% | 1,46 | -0,67 |
| Sul | 1-6h | Vento (km/h) | 74/128 | 57,8% | 5,79 | -2,06 |
| Sul | 6-12h | Ponto de orvalho (°C) | 63/120 | 52,5% | 1,13 | 0,19 |
| Sul | 6-12h | Temperatura (°C) | 63/120 | 52,5% | 1,47 | -0,63 |
| Sul | 6-12h | Vento (km/h) | 63/120 | 52,5% | 6,53 | -0,90 |
| Sul | 12-18h | Ponto de orvalho (°C) | 60/96 | 62,5% | 1,10 | 0,33 |
| Sul | 12-18h | Temperatura (°C) | 60/96 | 62,5% | 1,55 | -0,47 |
| Sul | 12-18h | Vento (km/h) | 60/96 | 62,5% | 6,11 | -0,01 |
| Sul | 18-24h | Ponto de orvalho (°C) | 60/92 | 65,2% | 1,16 | 0,53 |
| Sul | 18-24h | Temperatura (°C) | 60/92 | 65,2% | 2,01 | -1,14 |
| Sul | 18-24h | Vento (km/h) | 60/92 | 65,2% | 5,93 | -0,62 |
| Sul | 24-42h | Ponto de orvalho (°C) | 49/72 | 68,1% | 1,28 | 0,52 |
| Sul | 24-42h | Temperatura (°C) | 49/72 | 68,1% | 2,20 | -1,40 |
| Sul | 24-42h | Vento (km/h) | 49/72 | 68,1% | 6,08 | -1,35 |

</details>

## NOAA-GHCNh · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | 7 | 0 | 0/7 | 0,0% | — | — | — |
| Norte | 1-6h | 31 | 0 | 0/31 | 0,0% | — | — | — |
| Norte | 6-12h | 29 | 0 | 0/29 | 0,0% | — | — | — |
| Norte | 12-18h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 18-24h | 23 | 0 | 0/23 | 0,0% | — | — | — |
| Norte | 24-42h | 17 | 0 | 0/17 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Norte | 0-1h | Precipitação (mm) | 0/7 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/31 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/29 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/23 | 0,0% | — | — |
| Norte | 24-42h | Precipitação (mm) | 0/17 | 0,0% | — | — |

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
| Centro-Oeste | 1-6h | 155 | 0 | 0/155 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 125 | 0 | 0/125 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 25 | 0 | 0/25 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 95 | 0 | 0/95 | 0,0% | — | — | — |
| Nordeste | 0-1h | 63 | 0 | 0/63 | 0,0% | — | — | — |
| Nordeste | 1-6h | 279 | 0 | 0/279 | 0,0% | — | — | — |
| Nordeste | 6-12h | 225 | 0 | 0/225 | 0,0% | — | — | — |
| Nordeste | 12-18h | 45 | 0 | 0/45 | 0,0% | — | — | — |
| Nordeste | 18-24h | 171 | 0 | 0/171 | 0,0% | — | — | — |
| Norte | 0-1h | 56 | 0 | 0/56 | 0,0% | — | — | — |
| Norte | 1-6h | 248 | 0 | 0/248 | 0,0% | — | — | — |
| Norte | 6-12h | 200 | 0 | 0/200 | 0,0% | — | — | — |
| Norte | 12-18h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Norte | 18-24h | 152 | 0 | 0/152 | 0,0% | — | — | — |
| Sudeste | 0-1h | 70 | 0 | 0/70 | 0,0% | — | — | — |
| Sudeste | 1-6h | 310 | 0 | 0/310 | 0,0% | — | — | — |
| Sudeste | 6-12h | 250 | 0 | 0/250 | 0,0% | — | — | — |
| Sudeste | 12-18h | 50 | 0 | 0/50 | 0,0% | — | — | — |
| Sudeste | 18-24h | 190 | 0 | 0/190 | 0,0% | — | — | — |
| Sul | 0-1h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Sul | 1-6h | 186 | 0 | 0/186 | 0,0% | — | — | — |
| Sul | 6-12h | 150 | 0 | 0/150 | 0,0% | — | — | — |
| Sul | 12-18h | 30 | 0 | 0/30 | 0,0% | — | — | — |
| Sul | 18-24h | 114 | 0 | 0/114 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/35 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/155 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/125 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/25 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/95 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/63 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/279 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/225 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/45 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/171 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/56 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/248 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/200 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/152 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/70 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/310 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/250 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/50 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/190 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/186 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/150 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/30 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/114 | 0,0% | — | — |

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
