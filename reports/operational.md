# Previsão do aplicativo nos instrumentos

Corte das observações em 2026-12-19T22:03:14Z. Foram lidos 8 lotes. 7510 previsões de ponto e hora ainda aguardam a validade.

O cálculo usa o código do aplicativo em uma estação por vez. Inclui quatro modelos detalhados e três conjuntos. Ficam de fora deslocamento, pontos vizinhos, modelos extras, rodadas anteriores e a API do Google. A série do Cemaden é provisória.

Chuva de pelo menos 0,2 mm na hora, com aviso experimental a partir de 30%. O Brier é o erro quadrático médio das probabilidades. Menor é melhor. Comparamos as mesmas horas completas. A referência dá pesos iguais aos três conjuntos. Amostras curtas e horas secas podem favorecer indicadores enganosos. Este diagnóstico não escolhe modelos nem altera os pesos da viagem.

A coluna WN3 mostra uma comparação retrospectiva de volumes em mm, com amostra própria. Ela informa quantos pares há e os erros absolutos médios da mediana dos quatro modelos e do P50 do WeatherNext 3. O horário de emissão do WN3 é desconhecido. Os percentis não entram no Brier.

## Calculado antes da hora avaliada

| Versão | Rede | Região | Antecedência | Pares / possíveis | Eventos | Brier app | Brier pesos iguais | Falsos / perdas do app | WN3 · pares / erro app / erro P50 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 5.7.1 · 2d3a938 | CEMADEN | Centro-Oeste | 0-1h | 3/4 | 1 | 0,198 | 0,198 | 1 / 0 | 4 / 3,025 / 2,825 |
| 5.7.1 · 2d3a938 | CEMADEN | Centro-Oeste | 1-6h | 7/20 | 2 | 0,237 | 0,213 | 4 / 1 | 8 / 0,725 / 0,562 |
| 5.7.1 · 2d3a938 | CEMADEN | Nordeste | 0-1h | 11/14 | 0 | 0,066 | 0,054 | 3 / 0 | 14 / 0,018 / 0,043 |
| 5.7.1 · 2d3a938 | CEMADEN | Nordeste | 1-6h | 20/70 | 1 | 0,076 | 0,071 | 3 / 1 | 28 / 0,025 / 0,032 |
| 5.7.1 · 2d3a938 | CEMADEN | Norte | 0-1h | 13/14 | 0 | 0,172 | 0,165 | 7 / 0 | 4 / 0,175 / 0,125 |
| 5.7.1 · 2d3a938 | CEMADEN | Norte | 1-6h | 25/70 | 2 | 0,168 | 0,164 | 11 / 1 | 8 / 1,456 / 1,425 |
| 5.7.1 · 2d3a938 | CEMADEN | Sudeste | 0-1h | 3/4 | 0 | 0,106 | 0,105 | 1 / 0 | 4 / 0,262 / 0,000 |
| 5.7.1 · 2d3a938 | CEMADEN | Sudeste | 1-6h | 7/20 | 0 | 0,133 | 0,143 | 4 / 0 | 8 / 0,075 / 0,200 |
| 5.7.1 · 2d3a938 | CEMADEN | Sul | 0-1h | 4/4 | 0 | 0,512 | 0,533 | 4 / 0 | 4 / 0,450 / 0,700 |
| 5.7.1 · 2d3a938 | CEMADEN | Sul | 1-6h | 7/20 | 1 | 0,494 | 0,496 | 6 / 0 | 8 / 0,519 / 0,450 |
| 5.7.1 · 2d3a938 | INMET | Centro-Oeste | 1-6h | 16/50 | 2 | 0,145 | 0,142 | 6 / 1 | 20 / 0,250 / 0,180 |
| 5.7.1 · 2d3a938 | INMET | Nordeste | 1-6h | 11/50 | 0 | 0,021 | 0,012 | 0 / 0 | 17 / 0,012 / 0,000 |
| 5.7.1 · 2d3a938 | INMET | Norte | 1-6h | 16/50 | 1 | 0,230 | 0,226 | 13 / 0 | 16 / 0,159 / 0,056 |
| 5.7.1 · 2d3a938 | INMET | Sudeste | 1-6h | 16/50 | 5 | 0,165 | 0,165 | 6 / 0 | 20 / 0,580 / 0,520 |
| 5.7.1 · 2d3a938 | INMET | Sul | 0-1h | 3/10 | 0 | 0,278 | 0,288 | 2 / 0 | 4 / 0,338 / 0,125 |
| 5.7.1 · 2d3a938 | INMET | Sul | 1-6h | 21/50 | 3 | 0,254 | 0,265 | 13 / 0 | 24 / 0,717 / 0,438 |

## Reconstrução com previsões arquivadas, fora do teste prospectivo

| Versão | Rede | Região | Antecedência | Pares / possíveis | Eventos | Brier app | Brier pesos iguais | Falsos / perdas do app | WN3 · pares / erro app / erro P50 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 0-1h | 0/8 | — | — | — | — | 8 / 0,050 / 0,013 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 1-6h | 17/40 | 3 | 0,098 | 0,084 | 0 / 3 | 40 / 1,705 / 1,568 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 6-12h | 12/40 | 3 | 0,176 | 0,169 | 2 / 3 | 32 / 2,677 / 2,425 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 0-1h | 11/18 | 1 | 0,129 | 0,117 | 5 / 0 | 18 / 0,072 / 0,100 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 1-6h | 59/90 | 0 | 0,127 | 0,113 | 32 / 0 | 90 / 0,056 / 0,080 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 6-12h | 36/90 | 0 | 0,102 | 0,083 | 15 / 0 | 62 / 0,057 / 0,050 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 0-1h | 6/18 | 0 | 0,101 | 0,084 | 2 / 0 | 18 / 0,033 / 0,022 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 1-6h | 59/90 | 1 | 0,116 | 0,108 | 26 / 0 | 70 / 0,046 / 0,037 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 6-12h | 53/90 | 2 | 0,143 | 0,132 | 25 / 1 | 32 / 0,423 / 0,413 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 0-1h | 1/8 | 0 | 0,000 | 0,000 | 0 / 0 | 8 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 1-6h | 25/40 | 0 | 0,041 | 0,049 | 3 / 0 | 40 / 0,011 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 6-12h | 24/40 | 0 | 0,150 | 0,169 | 10 / 0 | 32 / 0,083 / 0,050 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 0-1h | 3/8 | 0 | 0,589 | 0,602 | 3 / 0 | 8 / 0,862 / 0,425 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 1-6h | 28/40 | 2 | 0,329 | 0,345 | 20 / 0 | 40 / 0,535 / 0,623 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 6-12h | 24/40 | 2 | 0,477 | 0,485 | 22 / 0 | 32 / 0,694 / 0,747 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 1-6h | 12/100 | 1 | 0,041 | 0,035 | 0 / 0 | 40 / 0,830 / 0,770 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 6-12h | 18/100 | 2 | 0,123 | 0,110 | 4 / 2 | 40 / 0,985 / 0,855 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 1-6h | 20/100 | 0 | 0,026 | 0,017 | 2 / 0 | 35 / 0,017 / 0,031 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 6-12h | 24/100 | 0 | 0,025 | 0,015 | 2 / 0 | 34 / 0,018 / 0,015 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 1-6h | 26/100 | 2 | 0,175 | 0,165 | 12 / 2 | 32 / 0,305 / 0,194 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 6-12h | 29/100 | 2 | 0,173 | 0,164 | 13 / 1 | 32 / 0,114 / 0,050 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 1-6h | 15/100 | 1 | 0,145 | 0,149 | 4 / 1 | 40 / 0,136 / 0,053 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 6-12h | 22/100 | 5 | 0,161 | 0,168 | 9 / 0 | 41 / 0,459 / 0,290 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 0-1h | 3/20 | 0 | 0,523 | 0,511 | 3 / 0 | 4 / 0,388 / 0,825 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 1-6h | 55/100 | 13 | 0,403 | 0,402 | 40 / 0 | 62 / 1,201 / 1,284 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 6-12h | 59/100 | 8 | 0,434 | 0,433 | 47 / 0 | 62 / 1,190 / 0,994 |

[Métricas completas](operational.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/OPERATIONAL.md)
