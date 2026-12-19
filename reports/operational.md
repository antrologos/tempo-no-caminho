# Previsão do aplicativo nos instrumentos

Corte das observações em 2026-12-19T15:15:10Z. Foram lidos 6 lotes. 6100 previsões de ponto e hora ainda aguardam a validade.

O cálculo usa o código do aplicativo em uma estação por vez. Inclui quatro modelos detalhados e três conjuntos. Ficam de fora deslocamento, pontos vizinhos, modelos extras, rodadas anteriores e a API do Google. A série do Cemaden é provisória.

Chuva de pelo menos 0,2 mm na hora, com aviso experimental a partir de 30%. O Brier é o erro quadrático médio das probabilidades. Menor é melhor. Comparamos as mesmas horas completas. A referência dá pesos iguais aos três conjuntos. Amostras curtas e horas secas podem favorecer indicadores enganosos. Este diagnóstico não escolhe modelos nem altera os pesos da viagem.

A coluna WN3 mostra uma comparação retrospectiva de volumes em mm, com amostra própria. Ela informa quantos pares há e os erros absolutos médios da mediana dos quatro modelos e do P50 do WeatherNext 3. O horário de emissão do WN3 é desconhecido. Os percentis não entram no Brier.

## Calculado antes da hora avaliada

Ainda não há horas com observações pareadas neste recorte.

## Reconstrução com previsões arquivadas, fora do teste prospectivo

| Versão | Rede | Região | Antecedência | Pares / possíveis | Eventos | Brier app | Brier pesos iguais | Falsos / perdas do app | WN3 · pares / erro app / erro P50 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 0-1h | 0/8 | — | — | — | — | 6 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 1-6h | 13/36 | 1 | 0,045 | 0,039 | 0 / 1 | 18 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 6-12h | 1/16 | 1 | 0,568 | 0,525 | 0 / 1 | 4 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 0-1h | 11/18 | 1 | 0,129 | 0,117 | 5 / 0 | 16 / 0,056 / 0,093 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 1-6h | 36/76 | 0 | 0,134 | 0,117 | 21 / 0 | 38 / 0,051 / 0,105 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 6-12h | 8/16 | 0 | 0,158 | 0,131 | 5 / 0 | 4 / 0,075 / 0,150 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 0-1h | 6/18 | 0 | 0,101 | 0,084 | 2 / 0 | 16 / 0,038 / 0,025 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 1-6h | 26/76 | 1 | 0,102 | 0,089 | 10 / 0 | 38 / 0,045 / 0,024 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 6-12h | 5/16 | 0 | 0,145 | 0,122 | 3 / 0 | 4 / 0,050 / 0,050 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 0-1h | 1/8 | 0 | 0,000 | 0,000 | 0 / 0 | 6 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 1-6h | 15/36 | 0 | 0,004 | 0,007 | 0 / 0 | 18 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 6-12h | 3/16 | 0 | 0,024 | 0,040 | 0 / 0 | 4 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 0-1h | 3/8 | 0 | 0,589 | 0,602 | 3 / 0 | 6 / 1,008 / 0,183 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 1-6h | 20/36 | 1 | 0,294 | 0,309 | 13 / 0 | 18 / 0,407 / 0,173 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 6-12h | 4/16 | 0 | 0,510 | 0,507 | 4 / 0 | 4 / 0,717 / 0,180 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 1-6h | 12/90 | 1 | 0,041 | 0,035 | 0 / 0 | 40 / 0,830 / 0,770 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 6-12h | 4/40 | 1 | 0,135 | 0,115 | 0 / 1 | 20 / 1,663 / 1,530 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 1-6h | 20/90 | 0 | 0,026 | 0,017 | 2 / 0 | 35 / 0,017 / 0,031 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 6-12h | 9/40 | 0 | 0,041 | 0,023 | 2 / 0 | 17 / 0,032 / 0,029 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 1-6h | 26/90 | 2 | 0,175 | 0,165 | 12 / 2 | 32 / 0,305 / 0,194 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 6-12h | 13/40 | 1 | 0,212 | 0,200 | 8 / 1 | 16 / 0,138 / 0,044 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 1-6h | 14/90 | 1 | 0,131 | 0,133 | 3 / 1 | 39 / 0,135 / 0,046 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 6-12h | 5/40 | 0 | 0,173 | 0,176 | 2 / 0 | 20 / 0,095 / 0,060 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 0-1h | 3/20 | 0 | 0,523 | 0,511 | 3 / 0 | 4 / 0,388 / 0,825 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 1-6h | 45/90 | 13 | 0,379 | 0,376 | 31 / 0 | 52 / 1,365 / 1,442 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 6-12h | 21/40 | 3 | 0,515 | 0,510 | 18 / 0 | 24 / 2,090 / 1,917 |

[Métricas completas](operational.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/OPERATIONAL.md)
