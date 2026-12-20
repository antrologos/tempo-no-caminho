# Previsão do aplicativo nos instrumentos

Corte das observações em 2026-12-20T02:22:32Z. Foram lidos 8 lotes. 6600 previsões de ponto e hora ainda aguardam a validade.

O cálculo usa o código do aplicativo em uma estação por vez. Inclui quatro modelos detalhados e três conjuntos. Ficam de fora deslocamento, pontos vizinhos, modelos extras, rodadas anteriores e a API do Google. A série do Cemaden é provisória.

Avaliamos **0 previsões** com chuva do INMET recuperada pelo arquivo GHCNh da NOAA. Só usamos o arquivo quando falta a chuva da mesma estação e hora, sem reprovação de qualidade. Uma medição pode avaliar previsões de diferentes antecedências.

Chuva de pelo menos 0,2 mm na hora, com aviso experimental a partir de 30%. O Brier é o erro quadrático médio das probabilidades. Menor é melhor. Comparamos as mesmas horas completas. A referência dá pesos iguais aos três conjuntos. Amostras curtas e horas secas podem favorecer indicadores enganosos. Este diagnóstico não escolhe modelos nem altera os pesos da viagem.

A coluna WN3 mostra uma comparação retrospectiva de volumes em mm, com amostra própria. Ela informa quantos pares há e os erros absolutos médios da mediana dos quatro modelos e do P50 do WeatherNext 3. O horário de emissão do WN3 é desconhecido. Os percentis não entram no Brier.

## Calculado antes da hora avaliada

| Versão | Rede | Região | Antecedência | Pares / possíveis | Eventos | Brier app | Brier pesos iguais | Falsos / perdas do app | WN3 · pares / erro app / erro P50 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 5.7.1 · 2d3a938 | CEMADEN | Centro-Oeste | 0-1h | 3/4 | 1 | 0,198 | 0,198 | 1 / 0 | 4 / 3,025 / 2,825 |
| 5.7.1 · 2d3a938 | CEMADEN | Centro-Oeste | 1-6h | 18/20 | 4 | 0,202 | 0,182 | 8 / 3 | 16 / 0,469 / 0,381 |
| 5.7.1 · 2d3a938 | CEMADEN | Centro-Oeste | 6-12h | 6/16 | 0 | 0,006 | 0,005 | 0 / 0 | 0 / — / — |
| 5.7.1 · 2d3a938 | CEMADEN | Nordeste | 0-1h | 11/14 | 0 | 0,066 | 0,054 | 3 / 0 | 14 / 0,018 / 0,043 |
| 5.7.1 · 2d3a938 | CEMADEN | Nordeste | 1-6h | 45/70 | 1 | 0,037 | 0,035 | 3 / 1 | 56 / 0,014 / 0,018 |
| 5.7.1 · 2d3a938 | CEMADEN | Nordeste | 6-12h | 14/56 | 0 | 0,006 | 0,009 | 0 / 0 | 0 / — / — |
| 5.7.1 · 2d3a938 | CEMADEN | Norte | 0-1h | 13/14 | 0 | 0,172 | 0,165 | 7 / 0 | 14 / 0,111 / 0,136 |
| 5.7.1 · 2d3a938 | CEMADEN | Norte | 1-6h | 59/70 | 4 | 0,137 | 0,130 | 23 / 1 | 55 / 0,297 / 0,273 |
| 5.7.1 · 2d3a938 | CEMADEN | Norte | 6-12h | 16/56 | 0 | 0,049 | 0,046 | 5 / 0 | 0 / — / — |
| 5.7.1 · 2d3a938 | CEMADEN | Sudeste | 0-1h | 3/4 | 0 | 0,106 | 0,105 | 1 / 0 | 4 / 0,262 / 0,000 |
| 5.7.1 · 2d3a938 | CEMADEN | Sudeste | 1-6h | 17/20 | 3 | 0,155 | 0,158 | 7 / 0 | 16 / 0,300 / 0,266 |
| 5.7.1 · 2d3a938 | CEMADEN | Sudeste | 6-12h | 4/16 | 0 | 0,121 | 0,128 | 2 / 0 | 0 / — / — |
| 5.7.1 · 2d3a938 | CEMADEN | Sul | 0-1h | 4/4 | 0 | 0,512 | 0,533 | 4 / 0 | 4 / 0,450 / 0,700 |
| 5.7.1 · 2d3a938 | CEMADEN | Sul | 1-6h | 17/20 | 2 | 0,371 | 0,369 | 13 / 0 | 16 / 0,434 / 0,300 |
| 5.7.1 · 2d3a938 | CEMADEN | Sul | 6-12h | 8/16 | 0 | 0,114 | 0,128 | 4 / 0 | 0 / — / — |
| 5.7.1 · 2d3a938 | INMET | Centro-Oeste | 1-6h | 20/50 | 2 | 0,119 | 0,118 | 6 / 1 | 20 / 0,250 / 0,180 |
| 5.7.1 · 2d3a938 | INMET | Centro-Oeste | 6-12h | 9/40 | 0 | 0,010 | 0,011 | 0 / 0 | 0 / — / — |
| 5.7.1 · 2d3a938 | INMET | Nordeste | 1-6h | 19/50 | 0 | 0,015 | 0,011 | 0 / 0 | 17 / 0,012 / 0,000 |
| 5.7.1 · 2d3a938 | INMET | Nordeste | 6-12h | 18/40 | 0 | 0,012 | 0,015 | 2 / 0 | 0 / — / — |
| 5.7.1 · 2d3a938 | INMET | Norte | 1-6h | 19/50 | 2 | 0,228 | 0,224 | 14 / 0 | 16 / 0,159 / 0,056 |
| 5.7.1 · 2d3a938 | INMET | Norte | 6-12h | 10/40 | 2 | 0,216 | 0,222 | 5 / 1 | 0 / — / — |
| 5.7.1 · 2d3a938 | INMET | Sudeste | 1-6h | 22/50 | 7 | 0,173 | 0,169 | 8 / 0 | 20 / 0,580 / 0,520 |
| 5.7.1 · 2d3a938 | INMET | Sudeste | 6-12h | 17/40 | 2 | 0,112 | 0,114 | 7 / 0 | 0 / — / — |
| 5.7.1 · 2d3a938 | INMET | Sul | 0-1h | 3/10 | 0 | 0,278 | 0,288 | 2 / 0 | 4 / 0,338 / 0,125 |
| 5.7.1 · 2d3a938 | INMET | Sul | 1-6h | 28/50 | 5 | 0,254 | 0,267 | 17 / 1 | 24 / 0,717 / 0,438 |
| 5.7.1 · 2d3a938 | INMET | Sul | 6-12h | 18/40 | 2 | 0,147 | 0,162 | 7 / 1 | 0 / — / — |
| 5.9.0 · 45bcfcd | CEMADEN | Centro-Oeste | 0-1h | 3/4 | 0 | 0,009 | 0,011 | 0 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | CEMADEN | Nordeste | 0-1h | 7/14 | 0 | 0,002 | 0,002 | 0 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | CEMADEN | Norte | 0-1h | 8/14 | 0 | 0,087 | 0,088 | 3 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | CEMADEN | Sudeste | 0-1h | 2/4 | 0 | 0,064 | 0,070 | 1 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | CEMADEN | Sul | 0-1h | 4/4 | 0 | 0,056 | 0,063 | 1 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | INMET | Centro-Oeste | 0-1h | 4/10 | 0 | 0,014 | 0,015 | 0 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | INMET | Centro-Oeste | 1-6h | 1/20 | 0 | 0,002 | 0,004 | 0 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | INMET | Nordeste | 0-1h | 7/10 | 0 | 0,009 | 0,010 | 0 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | INMET | Nordeste | 1-6h | 2/20 | 0 | 0,000 | 0,000 | 0 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | INMET | Norte | 0-1h | 3/10 | 1 | 0,233 | 0,223 | 1 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | INMET | Norte | 1-6h | 4/20 | 1 | 0,291 | 0,307 | 1 / 1 | 0 / — / — |
| 5.9.0 · 45bcfcd | INMET | Sudeste | 0-1h | 5/10 | 1 | 0,119 | 0,127 | 2 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | INMET | Sudeste | 1-6h | 5/20 | 0 | 0,024 | 0,026 | 0 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | INMET | Sul | 0-1h | 8/10 | 0 | 0,085 | 0,096 | 5 / 0 | 0 / — / — |
| 5.9.0 · 45bcfcd | INMET | Sul | 1-6h | 4/20 | 0 | 0,031 | 0,030 | 0 / 0 | 0 / — / — |

## Reconstrução com previsões arquivadas, fora do teste prospectivo

| Versão | Rede | Região | Antecedência | Pares / possíveis | Eventos | Brier app | Brier pesos iguais | Falsos / perdas do app | WN3 · pares / erro app / erro P50 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 0-1h | 0/8 | — | — | — | — | 8 / 0,050 / 0,013 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 1-6h | 17/40 | 3 | 0,098 | 0,084 | 0 / 3 | 40 / 1,705 / 1,568 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 12-18h | 3/4 | 0 | 0,053 | 0,056 | 1 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 18-24h | 3/12 | 0 | 0,050 | 0,049 | 1 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 6-12h | 18/40 | 3 | 0,158 | 0,146 | 6 / 3 | 40 / 2,178 / 1,980 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 0-1h | 11/18 | 1 | 0,129 | 0,117 | 5 / 0 | 18 / 0,072 / 0,100 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 1-6h | 59/90 | 0 | 0,127 | 0,113 | 32 / 0 | 90 / 0,056 / 0,080 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 12-18h | 2/4 | 0 | 0,003 | 0,002 | 0 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 18-24h | 2/12 | 0 | 0,003 | 0,002 | 0 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 6-12h | 54/90 | 0 | 0,075 | 0,061 | 15 / 0 | 90 / 0,042 / 0,036 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 0-1h | 6/18 | 0 | 0,101 | 0,084 | 2 / 0 | 18 / 0,033 / 0,022 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 1-6h | 59/90 | 1 | 0,116 | 0,108 | 26 / 0 | 90 / 0,056 / 0,056 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 12-18h | 3/4 | 0 | 0,016 | 0,023 | 0 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 18-24h | 3/12 | 0 | 0,012 | 0,018 | 0 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 6-12h | 81/90 | 3 | 0,126 | 0,115 | 36 / 1 | 89 / 0,197 / 0,204 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 0-1h | 1/8 | 0 | 0,000 | 0,000 | 0 / 0 | 8 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 1-6h | 25/40 | 0 | 0,041 | 0,049 | 3 / 0 | 40 / 0,011 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 12-18h | 2/4 | 0 | 0,182 | 0,235 | 1 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 18-24h | 2/12 | 0 | 0,165 | 0,221 | 1 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 6-12h | 30/40 | 2 | 0,161 | 0,175 | 13 / 0 | 40 / 0,246 / 0,106 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 0-1h | 3/8 | 0 | 0,589 | 0,602 | 3 / 0 | 8 / 0,862 / 0,425 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 1-6h | 28/40 | 2 | 0,329 | 0,345 | 20 / 0 | 40 / 0,535 / 0,623 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 12-18h | 4/4 | 0 | 0,102 | 0,132 | 2 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 18-24h | 4/12 | 0 | 0,088 | 0,117 | 2 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 6-12h | 32/40 | 3 | 0,441 | 0,454 | 29 / 0 | 40 / 0,580 / 0,628 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 1-6h | 12/100 | 1 | 0,041 | 0,035 | 0 / 0 | 40 / 0,830 / 0,770 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 12-18h | 5/10 | 0 | 0,020 | 0,022 | 0 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 18-24h | 11/30 | 0 | 0,015 | 0,017 | 0 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 6-12h | 18/100 | 2 | 0,123 | 0,110 | 4 / 2 | 40 / 0,985 / 0,855 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 1-6h | 20/100 | 0 | 0,026 | 0,017 | 2 / 0 | 35 / 0,017 / 0,031 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 12-18h | 4/10 | 0 | 0,070 | 0,070 | 1 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 18-24h | 12/30 | 0 | 0,033 | 0,037 | 2 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 6-12h | 24/100 | 0 | 0,025 | 0,015 | 2 / 0 | 34 / 0,018 / 0,015 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 1-6h | 26/100 | 2 | 0,175 | 0,165 | 12 / 2 | 32 / 0,305 / 0,194 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 12-18h | 5/10 | 0 | 0,041 | 0,059 | 0 / 0 | 0 / — / — |
| 5.4.0 · 3d4eb57 | INMET | Norte | 18-24h | 12/30 | 2 | 0,116 | 0,116 | 0 / 1 | 0 / — / — |
| 5.4.0 · 3d4eb57 | INMET | Norte | 6-12h | 29/100 | 2 | 0,173 | 0,164 | 13 / 1 | 32 / 0,114 / 0,050 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 1-6h | 15/100 | 1 | 0,145 | 0,149 | 4 / 1 | 40 / 0,136 / 0,053 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 12-18h | 8/10 | 3 | 0,233 | 0,229 | 3 / 1 | 0 / — / — |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 18-24h | 16/30 | 3 | 0,148 | 0,159 | 5 / 1 | 0 / — / — |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 6-12h | 22/100 | 5 | 0,161 | 0,168 | 9 / 0 | 41 / 0,459 / 0,290 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 0-1h | 3/20 | 0 | 0,523 | 0,511 | 3 / 0 | 4 / 0,388 / 0,825 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 1-6h | 55/100 | 13 | 0,403 | 0,402 | 40 / 0 | 62 / 1,201 / 1,284 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 12-18h | 9/10 | 2 | 0,187 | 0,202 | 3 / 1 | 0 / — / — |
| 5.4.0 · 3d4eb57 | INMET | Sul | 18-24h | 16/30 | 1 | 0,117 | 0,129 | 4 / 1 | 0 / — / — |
| 5.4.0 · 3d4eb57 | INMET | Sul | 6-12h | 59/100 | 8 | 0,434 | 0,433 | 47 / 0 | 62 / 1,190 / 0,994 |

[Métricas completas](operational.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/OPERATIONAL.md)
