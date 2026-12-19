# Previsão do aplicativo nos instrumentos

Corte das observações em 2026-12-19T10:29:46Z. Foram lidos 4 lotes. 4290 previsões de ponto e hora ainda aguardam a validade.

O cálculo usa o código do aplicativo em uma estação por vez. Inclui quatro modelos detalhados e três conjuntos. Ficam de fora deslocamento, pontos vizinhos, modelos extras, rodadas anteriores e a API do Google. A série do Cemaden é provisória.

Chuva de pelo menos 0,2 mm na hora, com aviso experimental a partir de 30%. O Brier é o erro quadrático médio das probabilidades. Menor é melhor. Comparamos as mesmas horas completas. A referência dá pesos iguais aos três conjuntos. Amostras curtas e horas secas podem favorecer indicadores enganosos. Este diagnóstico não escolhe modelos nem altera os pesos da viagem.

A coluna WN3 mostra uma comparação retrospectiva de volumes em mm, com amostra própria. Ela informa quantos pares há e os erros absolutos médios da mediana dos quatro modelos e do P50 do WeatherNext 3. O horário de emissão do WN3 é desconhecido. Os percentis não entram no Brier.

## Calculado antes da hora avaliada

Ainda não há horas com observações pareadas neste recorte.

## Reconstrução com previsões arquivadas, fora do teste prospectivo

| Versão | Rede | Região | Antecedência | Pares / possíveis | Eventos | Brier app | Brier pesos iguais | Falsos / perdas do app | WN3 · pares / erro app / erro P50 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 0-1h | 0/4 | — | — | — | — | 4 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 1-6h | 4/16 | 0 | 0,002 | 0,004 | 0 / 0 | 4 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 0-1h | 4/4 | 1 | 0,080 | 0,076 | 0 / 0 | 4 / 0,111 / 0,123 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 1-6h | 4/16 | 0 | 0,085 | 0,078 | 2 / 0 | 4 / 0,062 / 0,125 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 0-1h | 0/4 | — | — | — | — | 4 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 1-6h | 2/16 | 0 | 0,086 | 0,064 | 1 / 0 | 4 / 0,025 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 0-1h | 1/4 | 0 | 0,000 | 0,000 | 0 / 0 | 4 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 1-6h | 4/16 | 0 | 0,000 | 0,000 | 0 / 0 | 4 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 0-1h | 1/4 | 0 | 0,875 | 0,859 | 1 / 0 | 4 / 1,500 / 0,225 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 1-6h | 4/16 | 0 | 0,243 | 0,255 | 2 / 0 | 4 / 0,825 / 0,225 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 1-6h | 6/40 | 0 | 0,000 | 0,001 | 0 / 0 | 10 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 1-6h | 7/40 | 0 | 0,003 | 0,002 | 0 / 0 | 9 / 0,000 / 0,033 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 1-6h | 7/40 | 0 | 0,092 | 0,085 | 2 / 0 | 8 / 0,181 / 0,138 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 1-6h | 6/40 | 1 | 0,147 | 0,150 | 0 / 1 | 9 / 0,067 / 0,067 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 1-6h | 9/40 | 6 | 0,110 | 0,119 | 2 / 0 | 10 / 0,780 / 1,030 |

[Métricas completas](operational.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/OPERATIONAL.md)
