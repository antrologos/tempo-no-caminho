# Tempo no Ponto · avaliação da previsão principal

Decisões desde 2026-11-20T01:16:24.180057+00:00 até 2026-12-20T01:16:24.180057+00:00 (corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos em locais públicos fixos.

[Métricas completas](latest.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PONTO.md)

## Cobertura por rede e painel

Cada grupo corresponde a uma região e uma faixa de antecedência nessa rede e painel. A tabela conta grupos com ao menos um par válido entre os grupos com oportunidades.

| Rede | Painel | Chance | Volume | Temperatura | Vento | Rajada |
|---|---|---:|---:|---:|---:|---:|
| CEMADEN | cemaden.csv | 20/25 | 20/25 | — | — | — |
| CEMADEN | extra.csv | 0/10 | 0/10 | — | — | — |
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
| Centro-Oeste | 0-1h | 16 | 12 | 12/16 | 75,0% | 0,1627 | 3,33 | 25,17 |
| Centro-Oeste | 1-6h | 64 | 60 | 60/64 | 93,8% | 0,1892 | 6,27 | 20,03 |
| Centro-Oeste | 6-12h | 52 | 44 | 44/52 | 84,6% | 0,1701 | 6,89 | 11,98 |
| Centro-Oeste | 12-18h | 4 | 4 | 4/4 | 100,0% | 0,1713 | 39,00 | 39,00 |
| Centro-Oeste | 18-24h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Nordeste | 0-1h | 46 | 32 | 32/46 | 69,6% | 0,2932 | 39,69 | 39,69 |
| Nordeste | 1-6h | 174 | 160 | 160/174 | 92,0% | 0,2790 | 39,77 | 39,77 |
| Nordeste | 6-12h | 132 | 104 | 104/132 | 78,8% | 0,2662 | 37,47 | 37,47 |
| Nordeste | 12-18h | 4 | 4 | 4/4 | 100,0% | 0,0176 | 10,25 | 10,25 |
| Nordeste | 18-24h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Norte | 0-1h | 46 | 32 | 32/46 | 69,6% | 0,2389 | 34,53 | 34,53 |
| Norte | 1-6h | 174 | 159 | 159/174 | 91,4% | 0,2739 | 38,19 | 38,19 |
| Norte | 6-12h | 132 | 103 | 103/132 | 78,0% | 0,3047 | 44,98 | 44,98 |
| Norte | 12-18h | 4 | 4 | 4/4 | 100,0% | 0,0590 | 18,50 | 18,50 |
| Norte | 18-24h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Sudeste | 0-1h | 16 | 12 | 12/16 | 75,0% | 0,0821 | 15,92 | 15,92 |
| Sudeste | 1-6h | 64 | 60 | 60/64 | 93,8% | 0,0997 | 11,92 | 12,75 |
| Sudeste | 6-12h | 52 | 44 | 44/52 | 84,6% | 0,1547 | 23,45 | 23,45 |
| Sudeste | 12-18h | 4 | 4 | 4/4 | 100,0% | 0,1581 | 9,75 | 34,25 |
| Sudeste | 18-24h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Sul | 0-1h | 16 | 12 | 12/16 | 75,0% | 0,4775 | 55,00 | 55,00 |
| Sul | 1-6h | 64 | 60 | 60/64 | 93,8% | 0,4510 | 44,68 | 50,05 |
| Sul | 6-12h | 52 | 44 | 44/52 | 84,6% | 0,5847 | 55,34 | 66,48 |
| Sul | 12-18h | 4 | 4 | 4/4 | 100,0% | 0,3517 | 58,50 | 58,50 |
| Sul | 18-24h | 8 | 0 | 0/8 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 12/16 | 75,0% | 1,10 | -0,98 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 60/64 | 93,8% | 1,35 | -1,17 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 44/52 | 84,6% | 2,13 | -1,77 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 4/4 | 100,0% | 0,10 | 0,10 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 32/46 | 69,6% | 0,14 | 0,13 |
| Nordeste | 1-6h | Precipitação (mm) | 160/174 | 92,0% | 0,13 | 0,13 |
| Nordeste | 6-12h | Precipitação (mm) | 104/132 | 78,8% | 0,10 | 0,10 |
| Nordeste | 12-18h | Precipitação (mm) | 4/4 | 100,0% | 0,07 | 0,07 |
| Nordeste | 18-24h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 32/46 | 69,6% | 0,09 | 0,09 |
| Norte | 1-6h | Precipitação (mm) | 159/174 | 91,4% | 0,27 | 0,13 |
| Norte | 6-12h | Precipitação (mm) | 103/132 | 78,0% | 0,27 | 0,08 |
| Norte | 12-18h | Precipitação (mm) | 4/4 | 100,0% | 0,00 | 0,00 |
| Norte | 18-24h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 12/16 | 75,0% | 0,27 | 0,27 |
| Sudeste | 1-6h | Precipitação (mm) | 60/64 | 93,8% | 0,43 | -0,30 |
| Sudeste | 6-12h | Precipitação (mm) | 44/52 | 84,6% | 0,36 | 0,21 |
| Sudeste | 12-18h | Precipitação (mm) | 4/4 | 100,0% | 0,05 | -0,05 |
| Sudeste | 18-24h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 12/16 | 75,0% | 0,42 | 0,42 |
| Sul | 1-6h | Precipitação (mm) | 60/64 | 93,8% | 0,81 | 0,57 |
| Sul | 6-12h | Precipitação (mm) | 44/52 | 84,6% | 1,13 | 0,74 |
| Sul | 12-18h | Precipitação (mm) | 4/4 | 100,0% | 0,03 | 0,03 |
| Sul | 18-24h | Precipitação (mm) | 0/8 | 0,0% | — | — |

### Testes de alarme

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 12 | 1 | 2 | 1 | 8 | 50,0 | 66,7 |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 12 | 0 | 0 | 1 | 11 | 0,0 | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 60 | 5 | 14 | 5 | 36 | 50,0 | 73,7 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 60 | 0 | 0 | 4 | 56 | 0,0 | — |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 44 | 7 | 12 | 3 | 22 | 70,0 | 63,2 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 44 | 0 | 0 | 5 | 39 | 0,0 | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 4 | 0 | 3 | 0 | 1 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 32 | 1 | 16 | 0 | 15 | 100,0 | 94,1 |
| Nordeste | 0-1h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 160 | 1 | 85 | 0 | 74 | 100,0 | 98,8 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 160 | 0 | 0 | 0 | 160 | — | — |
| Nordeste | 6-12h | Chance ≥ 30% | 104 | 1 | 50 | 0 | 53 | 100,0 | 98,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 104 | 0 | 0 | 0 | 104 | — | — |
| Nordeste | 12-18h | Chance ≥ 30% | 4 | 0 | 0 | 0 | 4 | — | — |
| Nordeste | 12-18h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Nordeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Chance ≥ 30% | 32 | 0 | 15 | 0 | 17 | — | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 32 | 0 | 0 | 0 | 32 | — | — |
| Norte | 1-6h | Chance ≥ 30% | 159 | 4 | 82 | 1 | 72 | 80,0 | 95,3 |
| Norte | 1-6h | Volume ≥ 6 mm | 159 | 0 | 0 | 1 | 158 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 103 | 3 | 65 | 0 | 35 | 100,0 | 95,6 |
| Norte | 6-12h | Volume ≥ 6 mm | 103 | 0 | 0 | 1 | 102 | 0,0 | — |
| Norte | 12-18h | Chance ≥ 30% | 4 | 0 | 1 | 0 | 3 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 12 | 0 | 3 | 0 | 9 | — | 100,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 60 | 5 | 13 | 0 | 42 | 100,0 | 72,2 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 60 | 1 | 0 | 0 | 59 | 100,0 | 0,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 44 | 3 | 16 | 0 | 25 | 100,0 | 84,2 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 44 | 0 | 0 | 0 | 44 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 4 | 1 | 2 | 0 | 1 | 100,0 | 66,7 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Sudeste | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Chance ≥ 30% | 12 | 0 | 7 | 0 | 5 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 12 | 0 | 0 | 0 | 12 | — | — |
| Sul | 1-6h | Chance ≥ 30% | 60 | 6 | 37 | 3 | 14 | 66,7 | 86,0 |
| Sul | 1-6h | Volume ≥ 6 mm | 60 | 0 | 0 | 0 | 60 | — | — |
| Sul | 6-12h | Chance ≥ 30% | 44 | 5 | 35 | 3 | 1 | 62,5 | 87,5 |
| Sul | 6-12h | Volume ≥ 6 mm | 44 | 0 | 0 | 0 | 44 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 4 | 0 | 4 | 0 | 0 | — | 100,0 |
| Sul | 12-18h | Volume ≥ 6 mm | 4 | 0 | 0 | 0 | 4 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 18-24h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |

</details>

## CEMADEN · extra.csv · provisório

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Centro-Oeste | 1-6h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Nordeste | 0-1h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Nordeste | 1-6h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Norte | 0-1h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Norte | 1-6h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Sudeste | 0-1h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Sudeste | 1-6h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Sul | 0-1h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Sul | 1-6h | 16 | 0 | 0/16 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/16 | 0,0% | — | — |

### Testes de alarme

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Nordeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Norte | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sudeste | 1-6h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Chance ≥ 30% | 0 | — | — | — | — | — | — |
| Sul | 0-1h | Volume ≥ 6 mm | 0 | — | — | — | — | — | — |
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
| Centro-Oeste | 1-6h | 51 | 0 | 0/51 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 42 | 0 | 0/42 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Nordeste | 0-1h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Nordeste | 1-6h | 34 | 0 | 0/34 | 0,0% | — | — | — |
| Nordeste | 6-12h | 28 | 0 | 0/28 | 0,0% | — | — | — |
| Nordeste | 12-18h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Nordeste | 18-24h | 4 | 0 | 0/4 | 0,0% | — | — | — |
| Norte | 0-1h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Norte | 1-6h | 34 | 0 | 0/34 | 0,0% | — | — | — |
| Norte | 6-12h | 28 | 0 | 0/28 | 0,0% | — | — | — |
| Norte | 12-18h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Norte | 18-24h | 4 | 0 | 0/4 | 0,0% | — | — | — |
| Sudeste | 0-1h | 4 | 0 | 0/4 | 0,0% | — | — | — |
| Sudeste | 1-6h | 17 | 0 | 0/17 | 0,0% | — | — | — |
| Sudeste | 6-12h | 14 | 0 | 0/14 | 0,0% | — | — | — |
| Sudeste | 12-18h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Sudeste | 18-24h | 2 | 0 | 0/2 | 0,0% | — | — | — |
| Sul | 0-1h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Sul | 1-6h | 34 | 0 | 0/34 | 0,0% | — | — | — |
| Sul | 6-12h | 28 | 0 | 0/28 | 0,0% | — | — | — |
| Sul | 12-18h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Sul | 18-24h | 4 | 0 | 0/4 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 0/12 | 0,0% | — | — |
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/12 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Rajada (km/h) | 0/51 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/51 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Rajada (km/h) | 0/42 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/42 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Rajada (km/h) | 0/24 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Rajada (km/h) | 0/6 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Nordeste | 0-1h | Rajada (km/h) | 0/8 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Nordeste | 1-6h | Rajada (km/h) | 0/34 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/34 | 0,0% | — | — |
| Nordeste | 6-12h | Rajada (km/h) | 0/28 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/28 | 0,0% | — | — |
| Nordeste | 12-18h | Rajada (km/h) | 0/16 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Nordeste | 18-24h | Rajada (km/h) | 0/4 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/4 | 0,0% | — | — |
| Norte | 0-1h | Rajada (km/h) | 0/8 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Norte | 1-6h | Rajada (km/h) | 0/34 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/34 | 0,0% | — | — |
| Norte | 6-12h | Rajada (km/h) | 0/28 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/28 | 0,0% | — | — |
| Norte | 12-18h | Rajada (km/h) | 0/16 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Norte | 18-24h | Rajada (km/h) | 0/4 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/4 | 0,0% | — | — |
| Sudeste | 0-1h | Rajada (km/h) | 0/4 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/4 | 0,0% | — | — |
| Sudeste | 1-6h | Rajada (km/h) | 0/17 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/17 | 0,0% | — | — |
| Sudeste | 6-12h | Rajada (km/h) | 0/14 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Sudeste | 12-18h | Rajada (km/h) | 0/8 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Sudeste | 18-24h | Rajada (km/h) | 0/2 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/2 | 0,0% | — | — |
| Sul | 0-1h | Rajada (km/h) | 0/8 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Sul | 1-6h | Rajada (km/h) | 0/34 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/34 | 0,0% | — | — |
| Sul | 6-12h | Rajada (km/h) | 0/28 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/28 | 0,0% | — | — |
| Sul | 12-18h | Rajada (km/h) | 0/16 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Sul | 18-24h | Rajada (km/h) | 0/4 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/4 | 0,0% | — | — |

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
| Centro-Oeste | 1-6h | 160 | 70 | 70/160 | 43,8% | 0,1585 | 10,41 | 17,27 |
| Centro-Oeste | 6-12h | 130 | 60 | 60/130 | 46,2% | 0,1417 | 12,80 | 14,37 |
| Centro-Oeste | 12-18h | 10 | 10 | 10/10 | 100,0% | 0,1015 | 29,00 | 29,00 |
| Centro-Oeste | 18-24h | 20 | 10 | 10/20 | 50,0% | 0,0448 | 17,30 | 17,30 |
| Nordeste | 0-1h | 40 | 9 | 9/40 | 22,5% | 0,0132 | 7,11 | 7,11 |
| Nordeste | 1-6h | 160 | 61 | 61/160 | 38,1% | 0,1191 | 22,84 | 22,84 |
| Nordeste | 6-12h | 130 | 52 | 52/130 | 40,0% | 0,1158 | 22,90 | 22,90 |
| Nordeste | 12-18h | 10 | 9 | 9/10 | 90,0% | 0,0797 | 19,22 | 19,22 |
| Nordeste | 18-24h | 20 | 9 | 9/20 | 45,0% | 0,0626 | 14,56 | 14,56 |
| Norte | 0-1h | 40 | 8 | 8/40 | 20,0% | 0,2107 | 12,62 | 27,62 |
| Norte | 1-6h | 160 | 56 | 56/160 | 35,0% | 0,3739 | 40,89 | 47,46 |
| Norte | 6-12h | 130 | 48 | 48/130 | 36,9% | 0,2933 | 36,73 | 40,81 |
| Norte | 12-18h | 10 | 8 | 8/10 | 80,0% | 0,0905 | 26,88 | 26,88 |
| Norte | 18-24h | 20 | 8 | 8/20 | 40,0% | 0,1432 | 2,25 | 24,25 |
| Sudeste | 0-1h | 40 | 10 | 10/40 | 25,0% | 0,1741 | 7,70 | 32,30 |
| Sudeste | 1-6h | 160 | 70 | 70/160 | 43,8% | 0,1251 | 15,86 | 16,74 |
| Sudeste | 6-12h | 130 | 61 | 61/130 | 46,9% | 0,1821 | 17,52 | 21,20 |
| Sudeste | 12-18h | 10 | 10 | 10/10 | 100,0% | 0,2435 | 11,30 | 26,90 |
| Sudeste | 18-24h | 20 | 10 | 10/20 | 50,0% | 0,2132 | 14,60 | 37,20 |
| Sul | 0-1h | 40 | 18 | 18/40 | 45,0% | 0,3905 | 54,89 | 54,89 |
| Sul | 1-6h | 160 | 96 | 96/160 | 60,0% | 0,5575 | 51,68 | 54,16 |
| Sul | 6-12h | 130 | 82 | 82/130 | 63,1% | 0,5823 | 59,60 | 61,89 |
| Sul | 12-18h | 10 | 10 | 10/10 | 100,0% | 0,2889 | 35,60 | 35,60 |
| Sul | 18-24h | 20 | 10 | 10/20 | 50,0% | 0,2020 | 42,50 | 42,50 |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada (km/h) | 13/40 | 32,5% | 6,37 | 1,99 |
| Centro-Oeste | 0-1h | Precipitação (mm) | 10/40 | 25,0% | 0,03 | 0,03 |
| Centro-Oeste | 0-1h | Temperatura (°C) | 31/40 | 77,5% | 1,26 | 0,15 |
| Centro-Oeste | 0-1h | Vento · 10 min (km/h) | 31/40 | 77,5% | 4,57 | 2,92 |
| Centro-Oeste | 1-6h | Rajada (km/h) | 78/160 | 48,8% | 7,94 | 1,53 |
| Centro-Oeste | 1-6h | Precipitação (mm) | 70/160 | 43,8% | 0,57 | -0,52 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 79/170 | 46,5% | 2,02 | 0,04 |
| Centro-Oeste | 1-6h | Vento · 10 min (km/h) | 79/170 | 46,5% | 3,96 | 1,26 |
| Centro-Oeste | 6-12h | Rajada (km/h) | 66/130 | 50,8% | 8,35 | 1,45 |
| Centro-Oeste | 6-12h | Precipitação (mm) | 60/130 | 46,2% | 0,80 | -0,47 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 77/150 | 51,3% | 2,64 | 0,27 |
| Centro-Oeste | 6-12h | Vento · 10 min (km/h) | 77/150 | 51,3% | 3,68 | 1,02 |
| Centro-Oeste | 12-18h | Rajada (km/h) | 10/10 | 100,0% | 7,13 | -3,88 |
| Centro-Oeste | 12-18h | Precipitação (mm) | 10/10 | 100,0% | 0,01 | 0,01 |
| Centro-Oeste | 18-24h | Rajada (km/h) | 10/20 | 50,0% | 5,57 | -0,03 |
| Centro-Oeste | 18-24h | Precipitação (mm) | 10/20 | 50,0% | 0,00 | 0,00 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 20/30 | 66,7% | 2,22 | 0,90 |
| Centro-Oeste | 18-24h | Vento · 10 min (km/h) | 20/30 | 66,7% | 3,68 | 1,77 |
| Nordeste | 0-1h | Rajada (km/h) | 10/40 | 25,0% | 6,45 | 2,25 |
| Nordeste | 0-1h | Precipitação (mm) | 9/40 | 22,5% | 0,07 | 0,07 |
| Nordeste | 0-1h | Temperatura (°C) | 30/40 | 75,0% | 1,25 | -0,13 |
| Nordeste | 0-1h | Vento · 10 min (km/h) | 30/40 | 75,0% | 5,45 | 3,90 |
| Nordeste | 1-6h | Rajada (km/h) | 68/160 | 42,5% | 7,44 | 5,71 |
| Nordeste | 1-6h | Precipitação (mm) | 61/160 | 38,1% | 0,10 | 0,10 |
| Nordeste | 1-6h | Temperatura (°C) | 68/170 | 40,0% | 1,29 | -0,15 |
| Nordeste | 1-6h | Vento · 10 min (km/h) | 68/170 | 40,0% | 5,39 | 3,34 |
| Nordeste | 6-12h | Rajada (km/h) | 58/130 | 44,6% | 7,68 | 6,75 |
| Nordeste | 6-12h | Precipitação (mm) | 52/130 | 40,0% | 0,09 | 0,09 |
| Nordeste | 6-12h | Temperatura (°C) | 68/150 | 45,3% | 1,49 | -0,17 |
| Nordeste | 6-12h | Vento · 10 min (km/h) | 68/150 | 45,3% | 5,20 | 3,84 |
| Nordeste | 12-18h | Rajada (km/h) | 10/10 | 100,0% | 5,97 | 4,96 |
| Nordeste | 12-18h | Precipitação (mm) | 9/10 | 90,0% | 0,07 | 0,07 |
| Nordeste | 18-24h | Rajada (km/h) | 10/20 | 50,0% | 7,53 | 3,48 |
| Nordeste | 18-24h | Precipitação (mm) | 9/20 | 45,0% | 0,09 | 0,09 |
| Nordeste | 18-24h | Temperatura (°C) | 20/30 | 66,7% | 1,84 | -0,26 |
| Nordeste | 18-24h | Vento · 10 min (km/h) | 20/30 | 66,7% | 5,12 | 3,75 |
| Norte | 0-1h | Rajada (km/h) | 14/40 | 35,0% | 6,11 | 2,88 |
| Norte | 0-1h | Precipitação (mm) | 8/40 | 20,0% | 0,43 | 0,13 |
| Norte | 0-1h | Temperatura (°C) | 32/40 | 80,0% | 1,53 | -1,25 |
| Norte | 0-1h | Vento · 10 min (km/h) | 32/40 | 80,0% | 3,95 | 2,19 |
| Norte | 1-6h | Rajada (km/h) | 84/160 | 52,5% | 8,51 | 5,62 |
| Norte | 1-6h | Precipitação (mm) | 56/160 | 35,0% | 0,25 | 0,11 |
| Norte | 1-6h | Temperatura (°C) | 82/170 | 48,2% | 1,57 | -0,93 |
| Norte | 1-6h | Vento · 10 min (km/h) | 82/170 | 48,2% | 4,26 | 2,74 |
| Norte | 6-12h | Rajada (km/h) | 70/130 | 53,8% | 8,85 | 5,60 |
| Norte | 6-12h | Precipitação (mm) | 48/130 | 36,9% | 0,27 | 0,22 |
| Norte | 6-12h | Temperatura (°C) | 81/150 | 54,0% | 2,02 | -1,40 |
| Norte | 6-12h | Vento · 10 min (km/h) | 81/150 | 54,0% | 4,70 | 2,29 |
| Norte | 12-18h | Rajada (km/h) | 9/10 | 90,0% | 6,88 | 5,36 |
| Norte | 12-18h | Precipitação (mm) | 8/10 | 80,0% | 0,00 | 0,00 |
| Norte | 18-24h | Rajada (km/h) | 9/20 | 45,0% | 5,44 | 2,40 |
| Norte | 18-24h | Precipitação (mm) | 8/20 | 40,0% | 0,15 | -0,15 |
| Norte | 18-24h | Temperatura (°C) | 18/30 | 60,0% | 1,37 | -1,22 |
| Norte | 18-24h | Vento · 10 min (km/h) | 18/30 | 60,0% | 3,42 | 2,46 |
| Sudeste | 0-1h | Rajada (km/h) | 10/40 | 25,0% | 14,54 | -3,66 |
| Sudeste | 0-1h | Precipitação (mm) | 10/40 | 25,0% | 0,18 | -0,10 |
| Sudeste | 0-1h | Temperatura (°C) | 32/40 | 80,0% | 0,88 | -0,13 |
| Sudeste | 0-1h | Vento · 10 min (km/h) | 32/40 | 80,0% | 3,65 | 0,83 |
| Sudeste | 1-6h | Rajada (km/h) | 71/160 | 44,4% | 7,88 | 2,45 |
| Sudeste | 1-6h | Precipitação (mm) | 70/160 | 43,8% | 0,39 | 0,03 |
| Sudeste | 1-6h | Temperatura (°C) | 69/170 | 40,6% | 1,59 | -0,52 |
| Sudeste | 1-6h | Vento · 10 min (km/h) | 69/170 | 40,6% | 3,89 | 0,58 |
| Sudeste | 6-12h | Rajada (km/h) | 62/130 | 47,7% | 10,05 | 1,02 |
| Sudeste | 6-12h | Precipitação (mm) | 61/130 | 46,9% | 0,58 | 0,22 |
| Sudeste | 6-12h | Temperatura (°C) | 72/150 | 48,0% | 1,85 | -0,30 |
| Sudeste | 6-12h | Vento · 10 min (km/h) | 72/150 | 48,0% | 4,73 | 0,93 |
| Sudeste | 12-18h | Rajada (km/h) | 10/10 | 100,0% | 11,62 | -1,17 |
| Sudeste | 12-18h | Precipitação (mm) | 10/10 | 100,0% | 0,21 | 0,13 |
| Sudeste | 18-24h | Rajada (km/h) | 10/20 | 50,0% | 14,56 | -0,72 |
| Sudeste | 18-24h | Precipitação (mm) | 10/20 | 50,0% | 0,24 | 0,04 |
| Sudeste | 18-24h | Temperatura (°C) | 20/30 | 66,7% | 1,10 | 0,48 |
| Sudeste | 18-24h | Vento · 10 min (km/h) | 20/30 | 66,7% | 5,49 | 1,23 |
| Sul | 0-1h | Rajada (km/h) | 18/40 | 45,0% | 7,16 | 5,68 |
| Sul | 0-1h | Precipitação (mm) | 18/40 | 45,0% | 0,31 | 0,31 |
| Sul | 0-1h | Temperatura (°C) | 36/40 | 90,0% | 1,08 | -0,04 |
| Sul | 0-1h | Vento · 10 min (km/h) | 36/40 | 90,0% | 6,30 | 3,79 |
| Sul | 1-6h | Rajada (km/h) | 96/160 | 60,0% | 12,32 | 8,76 |
| Sul | 1-6h | Precipitação (mm) | 96/160 | 60,0% | 2,37 | 1,31 |
| Sul | 1-6h | Temperatura (°C) | 94/170 | 55,3% | 1,24 | 0,05 |
| Sul | 1-6h | Vento · 10 min (km/h) | 93/170 | 54,7% | 6,39 | 4,13 |
| Sul | 6-12h | Rajada (km/h) | 82/130 | 63,1% | 13,86 | 10,56 |
| Sul | 6-12h | Precipitação (mm) | 82/130 | 63,1% | 1,70 | 0,50 |
| Sul | 6-12h | Temperatura (°C) | 96/150 | 64,0% | 1,39 | -0,31 |
| Sul | 6-12h | Vento · 10 min (km/h) | 95/150 | 63,3% | 7,73 | 5,61 |
| Sul | 12-18h | Rajada (km/h) | 10/10 | 100,0% | 10,44 | 6,68 |
| Sul | 12-18h | Precipitação (mm) | 10/10 | 100,0% | 0,60 | -0,46 |
| Sul | 18-24h | Rajada (km/h) | 10/20 | 50,0% | 7,70 | 6,98 |
| Sul | 18-24h | Precipitação (mm) | 10/20 | 50,0% | 0,06 | 0,06 |
| Sul | 18-24h | Temperatura (°C) | 20/30 | 66,7% | 0,89 | 0,13 |
| Sul | 18-24h | Vento · 10 min (km/h) | 20/30 | 66,7% | 4,92 | 4,54 |

### Testes de alarme

| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Rajada ≥ 45 km/h | 13 | 0 | 0 | 0 | 13 | — | — |
| Centro-Oeste | 0-1h | Chance ≥ 30% | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 0-1h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 1-6h | Rajada ≥ 45 km/h | 78 | 0 | 3 | 4 | 71 | 0,0 | 100,0 |
| Centro-Oeste | 1-6h | Chance ≥ 30% | 70 | 2 | 19 | 5 | 44 | 28,6 | 90,5 |
| Centro-Oeste | 1-6h | Volume ≥ 6 mm | 70 | 0 | 0 | 2 | 68 | 0,0 | — |
| Centro-Oeste | 6-12h | Rajada ≥ 45 km/h | 66 | 0 | 1 | 4 | 61 | 0,0 | 100,0 |
| Centro-Oeste | 6-12h | Chance ≥ 30% | 60 | 5 | 19 | 2 | 34 | 71,4 | 79,2 |
| Centro-Oeste | 6-12h | Volume ≥ 6 mm | 60 | 0 | 0 | 2 | 58 | 0,0 | — |
| Centro-Oeste | 12-18h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 12-18h | Chance ≥ 30% | 10 | 0 | 4 | 0 | 6 | — | 100,0 |
| Centro-Oeste | 12-18h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 18-24h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Centro-Oeste | 18-24h | Chance ≥ 30% | 10 | 0 | 3 | 0 | 7 | — | 100,0 |
| Centro-Oeste | 18-24h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Nordeste | 0-1h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Nordeste | 0-1h | Chance ≥ 30% | 9 | 0 | 0 | 0 | 9 | — | — |
| Nordeste | 0-1h | Volume ≥ 6 mm | 9 | 0 | 0 | 0 | 9 | — | — |
| Nordeste | 1-6h | Rajada ≥ 45 km/h | 68 | 0 | 5 | 0 | 63 | — | 100,0 |
| Nordeste | 1-6h | Chance ≥ 30% | 61 | 0 | 22 | 0 | 39 | — | 100,0 |
| Nordeste | 1-6h | Volume ≥ 6 mm | 61 | 0 | 0 | 0 | 61 | — | — |
| Nordeste | 6-12h | Rajada ≥ 45 km/h | 58 | 0 | 6 | 1 | 51 | 0,0 | 100,0 |
| Nordeste | 6-12h | Chance ≥ 30% | 52 | 0 | 17 | 0 | 35 | — | 100,0 |
| Nordeste | 6-12h | Volume ≥ 6 mm | 52 | 0 | 0 | 0 | 52 | — | — |
| Nordeste | 12-18h | Rajada ≥ 45 km/h | 10 | 0 | 1 | 1 | 8 | 0,0 | 100,0 |
| Nordeste | 12-18h | Chance ≥ 30% | 9 | 0 | 2 | 0 | 7 | — | 100,0 |
| Nordeste | 12-18h | Volume ≥ 6 mm | 9 | 0 | 0 | 0 | 9 | — | — |
| Nordeste | 18-24h | Rajada ≥ 45 km/h | 10 | 0 | 1 | 0 | 9 | — | 100,0 |
| Nordeste | 18-24h | Chance ≥ 30% | 9 | 0 | 1 | 0 | 8 | — | 100,0 |
| Nordeste | 18-24h | Volume ≥ 6 mm | 9 | 0 | 0 | 0 | 9 | — | — |
| Norte | 0-1h | Rajada ≥ 45 km/h | 14 | 0 | 0 | 0 | 14 | — | — |
| Norte | 0-1h | Chance ≥ 30% | 8 | 0 | 3 | 1 | 4 | 0,0 | 100,0 |
| Norte | 0-1h | Volume ≥ 6 mm | 8 | 0 | 0 | 0 | 8 | — | — |
| Norte | 1-6h | Rajada ≥ 45 km/h | 84 | 0 | 0 | 1 | 83 | 0,0 | — |
| Norte | 1-6h | Chance ≥ 30% | 56 | 3 | 35 | 2 | 16 | 60,0 | 92,1 |
| Norte | 1-6h | Volume ≥ 6 mm | 56 | 0 | 0 | 0 | 56 | — | — |
| Norte | 6-12h | Rajada ≥ 45 km/h | 70 | 0 | 0 | 1 | 69 | 0,0 | — |
| Norte | 6-12h | Chance ≥ 30% | 48 | 1 | 30 | 2 | 15 | 33,3 | 96,8 |
| Norte | 6-12h | Volume ≥ 6 mm | 48 | 0 | 0 | 0 | 48 | — | — |
| Norte | 12-18h | Rajada ≥ 45 km/h | 9 | 0 | 0 | 0 | 9 | — | — |
| Norte | 12-18h | Chance ≥ 30% | 8 | 0 | 5 | 0 | 3 | — | 100,0 |
| Norte | 12-18h | Volume ≥ 6 mm | 8 | 0 | 0 | 0 | 8 | — | — |
| Norte | 18-24h | Rajada ≥ 45 km/h | 9 | 0 | 0 | 0 | 9 | — | — |
| Norte | 18-24h | Chance ≥ 30% | 8 | 0 | 1 | 1 | 6 | 0,0 | 100,0 |
| Norte | 18-24h | Volume ≥ 6 mm | 8 | 0 | 0 | 0 | 8 | — | — |
| Sudeste | 0-1h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 1 | 9 | 0,0 | — |
| Sudeste | 0-1h | Chance ≥ 30% | 10 | 1 | 3 | 1 | 5 | 50,0 | 75,0 |
| Sudeste | 0-1h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Sudeste | 1-6h | Rajada ≥ 45 km/h | 71 | 0 | 3 | 4 | 64 | 0,0 | 100,0 |
| Sudeste | 1-6h | Chance ≥ 30% | 70 | 9 | 17 | 0 | 44 | 100,0 | 65,4 |
| Sudeste | 1-6h | Volume ≥ 6 mm | 70 | 0 | 0 | 1 | 69 | 0,0 | — |
| Sudeste | 6-12h | Rajada ≥ 45 km/h | 62 | 0 | 4 | 4 | 54 | 0,0 | 100,0 |
| Sudeste | 6-12h | Chance ≥ 30% | 61 | 8 | 20 | 2 | 31 | 80,0 | 71,4 |
| Sudeste | 6-12h | Volume ≥ 6 mm | 61 | 0 | 2 | 1 | 58 | 0,0 | 100,0 |
| Sudeste | 12-18h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Sudeste | 12-18h | Chance ≥ 30% | 10 | 2 | 4 | 1 | 3 | 66,7 | 66,7 |
| Sudeste | 12-18h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Sudeste | 18-24h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 1 | 9 | 0,0 | — |
| Sudeste | 18-24h | Chance ≥ 30% | 10 | 1 | 5 | 1 | 3 | 50,0 | 83,3 |
| Sudeste | 18-24h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Sul | 0-1h | Rajada ≥ 45 km/h | 18 | 0 | 0 | 0 | 18 | — | — |
| Sul | 0-1h | Chance ≥ 30% | 18 | 0 | 14 | 0 | 4 | — | 100,0 |
| Sul | 0-1h | Volume ≥ 6 mm | 18 | 0 | 0 | 0 | 18 | — | — |
| Sul | 1-6h | Rajada ≥ 45 km/h | 96 | 1 | 5 | 2 | 88 | 33,3 | 83,3 |
| Sul | 1-6h | Chance ≥ 30% | 96 | 22 | 65 | 2 | 7 | 91,7 | 74,7 |
| Sul | 1-6h | Volume ≥ 6 mm | 96 | 1 | 8 | 2 | 85 | 33,3 | 88,9 |
| Sul | 6-12h | Rajada ≥ 45 km/h | 82 | 1 | 8 | 2 | 71 | 33,3 | 88,9 |
| Sul | 6-12h | Chance ≥ 30% | 82 | 12 | 63 | 1 | 6 | 92,3 | 84,0 |
| Sul | 6-12h | Volume ≥ 6 mm | 82 | 0 | 2 | 2 | 78 | 0,0 | 100,0 |
| Sul | 12-18h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Sul | 12-18h | Chance ≥ 30% | 10 | 2 | 7 | 0 | 1 | 100,0 | 77,8 |
| Sul | 12-18h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |
| Sul | 18-24h | Rajada ≥ 45 km/h | 10 | 0 | 0 | 0 | 10 | — | — |
| Sul | 18-24h | Chance ≥ 30% | 10 | 0 | 8 | 0 | 2 | — | 100,0 |
| Sul | 18-24h | Volume ≥ 6 mm | 10 | 0 | 0 | 0 | 10 | — | — |

</details>

## NOAA-AWC · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Temperatura (°C) | 12/12 | 100,0% | 1,14 | -0,39 |
| Centro-Oeste | 0-1h | Vento (km/h) | 12/12 | 100,0% | 4,23 | -2,19 |
| Centro-Oeste | 1-6h | Temperatura (°C) | 53/54 | 98,1% | 1,75 | -0,52 |
| Centro-Oeste | 1-6h | Vento (km/h) | 53/54 | 98,1% | 4,07 | -3,29 |
| Centro-Oeste | 6-12h | Temperatura (°C) | 44/45 | 97,8% | 1,72 | -0,74 |
| Centro-Oeste | 6-12h | Vento (km/h) | 44/45 | 97,8% | 3,98 | -1,92 |
| Centro-Oeste | 12-18h | Temperatura (°C) | 26/27 | 96,3% | 2,41 | -0,86 |
| Centro-Oeste | 12-18h | Vento (km/h) | 26/27 | 96,3% | 3,82 | -1,76 |
| Centro-Oeste | 18-24h | Temperatura (°C) | 9/9 | 100,0% | 1,53 | -0,18 |
| Centro-Oeste | 18-24h | Vento (km/h) | 9/9 | 100,0% | 2,37 | -0,72 |
| Nordeste | 0-1h | Temperatura (°C) | 8/16 | 50,0% | 1,55 | -1,55 |
| Nordeste | 0-1h | Vento (km/h) | 8/16 | 50,0% | 4,68 | -4,65 |
| Nordeste | 1-6h | Temperatura (°C) | 36/72 | 50,0% | 1,32 | -1,29 |
| Nordeste | 1-6h | Vento (km/h) | 36/72 | 50,0% | 4,92 | -3,69 |
| Nordeste | 6-12h | Temperatura (°C) | 30/60 | 50,0% | 1,13 | -1,10 |
| Nordeste | 6-12h | Vento (km/h) | 30/60 | 50,0% | 4,09 | -3,40 |
| Nordeste | 12-18h | Temperatura (°C) | 18/36 | 50,0% | 0,77 | -0,77 |
| Nordeste | 12-18h | Vento (km/h) | 18/36 | 50,0% | 2,45 | -1,05 |
| Nordeste | 18-24h | Temperatura (°C) | 6/12 | 50,0% | 0,75 | -0,72 |
| Nordeste | 18-24h | Vento (km/h) | 6/12 | 50,0% | 1,75 | 1,12 |
| Norte | 0-1h | Temperatura (°C) | 8/8 | 100,0% | 1,54 | -1,41 |
| Norte | 0-1h | Vento (km/h) | 8/8 | 100,0% | 6,78 | -0,37 |
| Norte | 1-6h | Temperatura (°C) | 36/36 | 100,0% | 1,04 | -0,48 |
| Norte | 1-6h | Vento (km/h) | 36/36 | 100,0% | 4,25 | -2,78 |
| Norte | 6-12h | Temperatura (°C) | 30/30 | 100,0% | 1,46 | -0,97 |
| Norte | 6-12h | Vento (km/h) | 30/30 | 100,0% | 5,06 | -3,65 |
| Norte | 12-18h | Temperatura (°C) | 18/18 | 100,0% | 1,26 | -0,87 |
| Norte | 12-18h | Vento (km/h) | 18/18 | 100,0% | 4,38 | -2,59 |
| Norte | 18-24h | Temperatura (°C) | 6/6 | 100,0% | 1,43 | -1,43 |
| Norte | 18-24h | Vento (km/h) | 6/6 | 100,0% | 4,23 | -4,23 |
| Sudeste | 0-1h | Temperatura (°C) | 8/12 | 66,7% | 2,64 | -1,26 |
| Sudeste | 0-1h | Vento (km/h) | 8/12 | 66,7% | 4,41 | -4,09 |
| Sudeste | 1-6h | Temperatura (°C) | 42/54 | 77,8% | 2,28 | -1,53 |
| Sudeste | 1-6h | Vento (km/h) | 42/54 | 77,8% | 7,53 | -7,25 |
| Sudeste | 6-12h | Temperatura (°C) | 40/45 | 88,9% | 2,12 | -1,04 |
| Sudeste | 6-12h | Vento (km/h) | 40/45 | 88,9% | 7,87 | -7,51 |
| Sudeste | 12-18h | Temperatura (°C) | 22/27 | 81,5% | 2,35 | 0,34 |
| Sudeste | 12-18h | Vento (km/h) | 22/27 | 81,5% | 9,45 | -9,23 |
| Sudeste | 18-24h | Temperatura (°C) | 6/9 | 66,7% | 1,67 | 1,67 |
| Sudeste | 18-24h | Vento (km/h) | 6/9 | 66,7% | 7,34 | -7,27 |
| Sul | 0-1h | Temperatura (°C) | 11/16 | 68,8% | 0,99 | 0,12 |
| Sul | 0-1h | Vento (km/h) | 11/16 | 68,8% | 5,93 | -2,08 |
| Sul | 1-6h | Temperatura (°C) | 49/72 | 68,1% | 1,11 | -0,05 |
| Sul | 1-6h | Vento (km/h) | 49/72 | 68,1% | 5,40 | -0,93 |
| Sul | 6-12h | Temperatura (°C) | 44/60 | 73,3% | 1,56 | -0,80 |
| Sul | 6-12h | Vento (km/h) | 44/60 | 73,3% | 6,46 | -0,65 |
| Sul | 12-18h | Temperatura (°C) | 26/36 | 72,2% | 1,43 | -0,87 |
| Sul | 12-18h | Vento (km/h) | 26/36 | 72,2% | 5,59 | -0,36 |
| Sul | 18-24h | Temperatura (°C) | 8/12 | 66,7% | 1,02 | -0,75 |
| Sul | 18-24h | Vento (km/h) | 8/12 | 66,7% | 7,24 | -0,49 |

</details>

## NOAA-GHCNh · points.csv

<details>

<summary>Ver resultados por região e antecedência</summary>

### Chance de precipitação acima de 0,1 mm em uma hora

| Região | Antecedência | Previsões | Medições | Pares / oportunidades | Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Norte | 0-1h | 4 | 0 | 0/4 | 0,0% | — | — | — |
| Norte | 1-6h | 17 | 0 | 0/17 | 0,0% | — | — | — |
| Norte | 6-12h | 14 | 0 | 0/14 | 0,0% | — | — | — |
| Norte | 12-18h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Norte | 18-24h | 2 | 0 | 0/2 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Norte | 0-1h | Precipitação (mm) | 0/4 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/17 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/14 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/2 | 0,0% | — | — |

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
| Centro-Oeste | 1-6h | 80 | 0 | 0/80 | 0,0% | — | — | — |
| Centro-Oeste | 6-12h | 65 | 0 | 0/65 | 0,0% | — | — | — |
| Centro-Oeste | 12-18h | 5 | 0 | 0/5 | 0,0% | — | — | — |
| Centro-Oeste | 18-24h | 10 | 0 | 0/10 | 0,0% | — | — | — |
| Nordeste | 0-1h | 36 | 0 | 0/36 | 0,0% | — | — | — |
| Nordeste | 1-6h | 144 | 0 | 0/144 | 0,0% | — | — | — |
| Nordeste | 6-12h | 117 | 0 | 0/117 | 0,0% | — | — | — |
| Nordeste | 12-18h | 9 | 0 | 0/9 | 0,0% | — | — | — |
| Nordeste | 18-24h | 18 | 0 | 0/18 | 0,0% | — | — | — |
| Norte | 0-1h | 32 | 0 | 0/32 | 0,0% | — | — | — |
| Norte | 1-6h | 128 | 0 | 0/128 | 0,0% | — | — | — |
| Norte | 6-12h | 104 | 0 | 0/104 | 0,0% | — | — | — |
| Norte | 12-18h | 8 | 0 | 0/8 | 0,0% | — | — | — |
| Norte | 18-24h | 16 | 0 | 0/16 | 0,0% | — | — | — |
| Sudeste | 0-1h | 40 | 0 | 0/40 | 0,0% | — | — | — |
| Sudeste | 1-6h | 160 | 0 | 0/160 | 0,0% | — | — | — |
| Sudeste | 6-12h | 130 | 0 | 0/130 | 0,0% | — | — | — |
| Sudeste | 12-18h | 10 | 0 | 0/10 | 0,0% | — | — | — |
| Sudeste | 18-24h | 20 | 0 | 0/20 | 0,0% | — | — | — |
| Sul | 0-1h | 24 | 0 | 0/24 | 0,0% | — | — | — |
| Sul | 1-6h | 96 | 0 | 0/96 | 0,0% | — | — | — |
| Sul | 6-12h | 78 | 0 | 0/78 | 0,0% | — | — | — |
| Sul | 12-18h | 6 | 0 | 0/6 | 0,0% | — | — | — |
| Sul | 18-24h | 12 | 0 | 0/12 | 0,0% | — | — | — |

### Erros na unidade da variável

| Região | Antecedência | Variável | Pares / oportunidades | Cobertura | Erro absoluto médio | Viés |
|---|---|---|---:|---:|---:|---:|
| Centro-Oeste | 0-1h | Precipitação (mm) | 0/20 | 0,0% | — | — |
| Centro-Oeste | 1-6h | Precipitação (mm) | 0/80 | 0,0% | — | — |
| Centro-Oeste | 6-12h | Precipitação (mm) | 0/65 | 0,0% | — | — |
| Centro-Oeste | 12-18h | Precipitação (mm) | 0/5 | 0,0% | — | — |
| Centro-Oeste | 18-24h | Precipitação (mm) | 0/10 | 0,0% | — | — |
| Nordeste | 0-1h | Precipitação (mm) | 0/36 | 0,0% | — | — |
| Nordeste | 1-6h | Precipitação (mm) | 0/144 | 0,0% | — | — |
| Nordeste | 6-12h | Precipitação (mm) | 0/117 | 0,0% | — | — |
| Nordeste | 12-18h | Precipitação (mm) | 0/9 | 0,0% | — | — |
| Nordeste | 18-24h | Precipitação (mm) | 0/18 | 0,0% | — | — |
| Norte | 0-1h | Precipitação (mm) | 0/32 | 0,0% | — | — |
| Norte | 1-6h | Precipitação (mm) | 0/128 | 0,0% | — | — |
| Norte | 6-12h | Precipitação (mm) | 0/104 | 0,0% | — | — |
| Norte | 12-18h | Precipitação (mm) | 0/8 | 0,0% | — | — |
| Norte | 18-24h | Precipitação (mm) | 0/16 | 0,0% | — | — |
| Sudeste | 0-1h | Precipitação (mm) | 0/40 | 0,0% | — | — |
| Sudeste | 1-6h | Precipitação (mm) | 0/160 | 0,0% | — | — |
| Sudeste | 6-12h | Precipitação (mm) | 0/130 | 0,0% | — | — |
| Sudeste | 12-18h | Precipitação (mm) | 0/10 | 0,0% | — | — |
| Sudeste | 18-24h | Precipitação (mm) | 0/20 | 0,0% | — | — |
| Sul | 0-1h | Precipitação (mm) | 0/24 | 0,0% | — | — |
| Sul | 1-6h | Precipitação (mm) | 0/96 | 0,0% | — | — |
| Sul | 6-12h | Precipitação (mm) | 0/78 | 0,0% | — | — |
| Sul | 12-18h | Precipitação (mm) | 0/6 | 0,0% | — | — |
| Sul | 18-24h | Precipitação (mm) | 0/12 | 0,0% | — | — |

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
