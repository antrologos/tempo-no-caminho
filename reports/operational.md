# Previsão do aplicativo nos instrumentos

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-21T00:12:00Z
>
> **Google Weather** · 9 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 54 blocos de dez locais pendentes e 1945 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

Corte das observações em 2026-12-20T22:52:21Z. Foram lidos 16 lotes. 13260 previsões de ponto e hora ainda aguardam a validade.

O cálculo usa o código do aplicativo em uma estação por vez. Inclui quatro modelos detalhados e três conjuntos. Ficam de fora deslocamento, pontos vizinhos, modelos extras, rodadas anteriores e a API do Google. A série do Cemaden é provisória.

Avaliamos **0 previsões** com chuva do INMET recuperada pelo arquivo GHCNh da NOAA. Só usamos o arquivo quando falta a chuva da mesma estação e hora, sem reprovação de qualidade. Uma medição pode avaliar previsões de diferentes antecedências.

Chuva de pelo menos 0,2 mm na hora, com aviso experimental a partir de 30%. O Brier é o erro quadrático médio das probabilidades. Menor é melhor. Comparamos as mesmas horas completas. A referência dá pesos iguais aos três conjuntos. Amostras curtas e horas secas podem favorecer indicadores enganosos. Este diagnóstico não escolhe modelos nem altera os pesos da viagem.

A coluna WN3 mostra uma comparação retrospectiva de volumes em mm, com amostra própria. Ela informa quantos pares há e os erros absolutos médios da mediana dos quatro modelos e do P50 do WeatherNext 3. O horário de emissão do WN3 é desconhecido. Os percentis não entram no Brier.

## Cobertura por versão

Cada previsão é de um ponto para uma hora. A versão atual está marcada com ★. Uma hora futura fica pendente. Depois, a falta de medição ainda pode ser resolvida por uma coleta posterior. Duplicatas ficam fora do placar.

| Versão e motor | Lotes | Registradas | Pendentes | Sem medição | Duplicatas | Avaliadas antecipadamente | Reconstituídas com medição |
|---|---:|---:|---:|---:|---:|---:|---:|
| 5.16.2 · e28c3959 ★ | 2 | 3150 | 3150 | 0 | 0 | 0 | 0 |
| 5.4.0 · 3d4eb578 | 4 | 4640 | 1920 | 821 | 0 | 0 | 1899 |
| 5.7.1 · 2d3a9388 | 2 | 2610 | 1080 | 370 | 0 | 1160 | 0 |
| 5.9.0 · 45bcfcd4 | 2 | 2560 | 1080 | 392 | 0 | 1088 | 0 |
| 5.14.2 · cf7fb2c8 | 2 | 2610 | 1620 | 323 | 0 | 667 | 0 |
| 5.15.0 · 218de960 | 2 | 2610 | 1710 | 123 | 540 | 237 | 0 |
| 5.16.0 · e28c3959 | 2 | 3150 | 2700 | 224 | 0 | 226 | 0 |

## Calculado antes da hora avaliada

| Versão | Rede | Região | Antecedência | Pares / possíveis | Eventos | Brier app | Brier pesos iguais | Falsos / perdas do app | WN3 · pares / erro app / erro P50 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 5.14.2 · cf7fb2c | CEMADEN | Centro-Oeste | 0-1h | 0/4 | — | — | — | — | 4 / 0,413 / 0,050 |
| 5.14.2 · cf7fb2c | CEMADEN | Centro-Oeste | 1-6h | 13/20 | 3 | 0,139 | 0,161 | 3 / 0 | 20 / 0,068 / 0,135 |
| 5.14.2 · cf7fb2c | CEMADEN | Centro-Oeste | 6-12h | 16/20 | 5 | 0,187 | 0,177 | 5 / 0 | 16 / 0,500 / 0,344 |
| 5.14.2 · cf7fb2c | CEMADEN | Nordeste | 0-1h | 11/14 | 0 | 0,002 | 0,002 | 0 / 0 | 14 / 0,011 / 0,029 |
| 5.14.2 · cf7fb2c | CEMADEN | Nordeste | 1-6h | 57/70 | 0 | 0,008 | 0,006 | 0 / 0 | 70 / 0,005 / 0,020 |
| 5.14.2 · cf7fb2c | CEMADEN | Nordeste | 6-12h | 44/70 | 0 | 0,007 | 0,005 | 0 / 0 | 56 / 0,001 / 0,000 |
| 5.14.2 · cf7fb2c | CEMADEN | Norte | 0-1h | 9/14 | 0 | 0,054 | 0,054 | 3 / 0 | 14 / 0,132 / 0,021 |
| 5.14.2 · cf7fb2c | CEMADEN | Norte | 1-6h | 64/70 | 3 | 0,110 | 0,103 | 27 / 1 | 69 / 0,134 / 0,086 |
| 5.14.2 · cf7fb2c | CEMADEN | Norte | 6-12h | 54/70 | 1 | 0,147 | 0,134 | 25 / 0 | 56 / 0,155 / 0,096 |
| 5.14.2 · cf7fb2c | CEMADEN | Sudeste | 0-1h | 3/4 | 0 | 0,000 | 0,000 | 0 / 0 | 4 / 0,000 / 0,000 |
| 5.14.2 · cf7fb2c | CEMADEN | Sudeste | 1-6h | 13/20 | 0 | 0,061 | 0,057 | 2 / 0 | 20 / 0,020 / 0,025 |
| 5.14.2 · cf7fb2c | CEMADEN | Sudeste | 6-12h | 16/20 | 2 | 0,221 | 0,215 | 9 / 0 | 16 / 0,337 / 0,143 |
| 5.14.2 · cf7fb2c | CEMADEN | Sul | 0-1h | 4/4 | 0 | 0,003 | 0,003 | 0 / 0 | 4 / 0,000 / 0,000 |
| 5.14.2 · cf7fb2c | CEMADEN | Sul | 1-6h | 17/20 | 0 | 0,094 | 0,096 | 6 / 0 | 20 / 0,048 / 0,050 |
| 5.14.2 · cf7fb2c | CEMADEN | Sul | 6-12h | 16/20 | 0 | 0,270 | 0,285 | 12 / 0 | 16 / 0,209 / 0,175 |
| 5.14.2 · cf7fb2c | INMET | Centro-Oeste | 1-6h | 27/50 | 4 | 0,051 | 0,056 | 0 / 0 | 40 / 1,761 / 1,730 |
| 5.14.2 · cf7fb2c | INMET | Centro-Oeste | 6-12h | 11/50 | 1 | 0,139 | 0,129 | 5 / 0 | 12 / 0,517 / 0,442 |
| 5.14.2 · cf7fb2c | INMET | Nordeste | 1-6h | 22/50 | 0 | 0,005 | 0,003 | 0 / 0 | 34 / 0,004 / 0,018 |
| 5.14.2 · cf7fb2c | INMET | Nordeste | 6-12h | 9/50 | 0 | 0,002 | 0,001 | 0 / 0 | 12 / 0,000 / 0,000 |
| 5.14.2 · cf7fb2c | INMET | Norte | 1-6h | 27/50 | 1 | 0,149 | 0,159 | 12 / 0 | 32 / 0,078 / 0,059 |
| 5.14.2 · cf7fb2c | INMET | Norte | 6-12h | 8/50 | 1 | 0,131 | 0,123 | 4 / 0 | 8 / 0,306 / 0,263 |
| 5.14.2 · cf7fb2c | INMET | Sudeste | 1-6h | 30/50 | 0 | 0,087 | 0,098 | 9 / 0 | 40 / 0,024 / 0,022 |
| 5.14.2 · cf7fb2c | INMET | Sudeste | 6-12h | 14/50 | 4 | 0,235 | 0,243 | 7 / 0 | 15 / 0,573 / 0,427 |
| 5.14.2 · cf7fb2c | INMET | Sul | 0-1h | 3/10 | 0 | 0,038 | 0,041 | 0 / 0 | 4 / 0,013 / 0,075 |
| 5.14.2 · cf7fb2c | INMET | Sul | 1-6h | 33/50 | 0 | 0,185 | 0,189 | 22 / 0 | 40 / 0,101 / 0,113 |
| 5.14.2 · cf7fb2c | INMET | Sul | 6-12h | 28/50 | 0 | 0,397 | 0,421 | 25 / 0 | 31 / 0,329 / 0,229 |
| 5.15.0 · 218de96 | CEMADEN | Centro-Oeste | 0-1h | 2/4 | 1 | 0,121 | 0,152 | 0 / 0 | 4 / 0,025 / 0,025 |
| 5.15.0 · 218de96 | CEMADEN | Centro-Oeste | 1-6h | 8/8 | 2 | 0,091 | 0,089 | 0 / 0 | 8 / 0,400 / 0,200 |
| 5.15.0 · 218de96 | CEMADEN | Nordeste | 0-1h | 8/14 | 0 | 0,013 | 0,013 | 0 / 0 | 14 / 0,000 / 0,029 |
| 5.15.0 · 218de96 | CEMADEN | Nordeste | 1-6h | 14/28 | 0 | 0,016 | 0,011 | 1 / 0 | 28 / 0,004 / 0,000 |
| 5.15.0 · 218de96 | CEMADEN | Norte | 0-1h | 11/14 | 0 | 0,086 | 0,082 | 5 / 0 | 14 / 0,146 / 0,057 |
| 5.15.0 · 218de96 | CEMADEN | Norte | 1-6h | 20/28 | 0 | 0,197 | 0,170 | 14 / 0 | 28 / 0,218 / 0,118 |
| 5.15.0 · 218de96 | CEMADEN | Sudeste | 0-1h | 3/4 | 0 | 0,004 | 0,005 | 0 / 0 | 4 / 0,000 / 0,000 |
| 5.15.0 · 218de96 | CEMADEN | Sudeste | 1-6h | 8/8 | 0 | 0,207 | 0,192 | 4 / 0 | 8 / 0,212 / 0,163 |
| 5.15.0 · 218de96 | CEMADEN | Sul | 0-1h | 2/4 | 0 | 0,126 | 0,126 | 1 / 0 | 4 / 0,037 / 0,025 |
| 5.15.0 · 218de96 | CEMADEN | Sul | 1-6h | 6/8 | 0 | 0,298 | 0,305 | 6 / 0 | 8 / 0,181 / 0,163 |
| 5.15.0 · 218de96 | INMET | Centro-Oeste | 0-1h | 5/10 | 1 | 0,022 | 0,029 | 0 / 0 | 10 / 2,100 / 2,120 |
| 5.15.0 · 218de96 | INMET | Centro-Oeste | 1-6h | 2/20 | 0 | 0,179 | 0,179 | 1 / 0 | 2 / 0,475 / 0,350 |
| 5.15.0 · 218de96 | INMET | Centro-Oeste | 6-12h | 1/10 | 0 | 0,003 | 0,002 | 0 / 0 | 0 / — / — |
| 5.15.0 · 218de96 | INMET | Nordeste | 0-1h | 5/10 | 0 | 0,015 | 0,010 | 0 / 0 | 9 / 0,000 / 0,033 |
| 5.15.0 · 218de96 | INMET | Nordeste | 1-6h | 2/20 | 0 | 0,001 | 0,000 | 0 / 0 | 3 / 0,000 / 0,000 |
| 5.15.0 · 218de96 | INMET | Nordeste | 6-12h | 3/10 | 0 | 0,002 | 0,002 | 0 / 0 | 0 / — / — |
| 5.15.0 · 218de96 | INMET | Norte | 0-1h | 7/10 | 1 | 0,145 | 0,167 | 2 / 0 | 8 / 0,050 / 0,075 |
| 5.15.0 · 218de96 | INMET | Norte | 6-12h | 3/10 | 1 | 0,217 | 0,191 | 0 / 1 | 0 / — / — |
| 5.15.0 · 218de96 | INMET | Sudeste | 0-1h | 4/10 | 0 | 0,057 | 0,049 | 2 / 0 | 10 / 0,015 / 0,010 |
| 5.15.0 · 218de96 | INMET | Sudeste | 1-6h | 5/20 | 0 | 0,240 | 0,258 | 4 / 0 | 5 / 0,300 / 0,100 |
| 5.15.0 · 218de96 | INMET | Sudeste | 6-12h | 7/10 | 1 | 0,174 | 0,176 | 3 / 0 | 0 / — / — |
| 5.15.0 · 218de96 | INMET | Sul | 0-1h | 9/10 | 0 | 0,135 | 0,131 | 6 / 0 | 10 / 0,045 / 0,070 |
| 5.15.0 · 218de96 | INMET | Sul | 1-6h | 11/20 | 0 | 0,317 | 0,322 | 10 / 0 | 13 / 0,365 / 0,285 |
| 5.15.0 · 218de96 | INMET | Sul | 6-12h | 7/10 | 0 | 0,168 | 0,193 | 5 / 0 | 0 / — / — |
| 5.16.0 · e28c395 | CEMADEN | Centro-Oeste | 0-1h | 2/4 | 1 | 0,230 | 0,212 | 1 / 0 | 4 / 0,512 / 0,350 |
| 5.16.0 · e28c395 | CEMADEN | Centro-Oeste | 1-6h | 2/16 | 0 | 0,024 | 0,016 | 0 / 0 | 8 / 0,644 / 0,488 |
| 5.16.0 · e28c395 | CEMADEN | Nordeste | 0-1h | 5/14 | 0 | 0,011 | 0,008 | 0 / 0 | 14 / 0,000 / 0,000 |
| 5.16.0 · e28c395 | CEMADEN | Nordeste | 1-6h | 12/56 | 0 | 0,003 | 0,002 | 0 / 0 | 28 / 0,000 / 0,000 |
| 5.16.0 · e28c395 | CEMADEN | Norte | 0-1h | 12/14 | 0 | 0,189 | 0,162 | 8 / 0 | 14 / 0,164 / 0,100 |
| 5.16.0 · e28c395 | CEMADEN | Norte | 1-6h | 22/56 | 1 | 0,166 | 0,143 | 9 / 0 | 28 / 0,161 / 0,075 |
| 5.16.0 · e28c395 | CEMADEN | Sudeste | 0-1h | 4/4 | 0 | 0,242 | 0,225 | 2 / 0 | 4 / 0,287 / 0,175 |
| 5.16.0 · e28c395 | CEMADEN | Sudeste | 1-6h | 8/16 | 2 | 0,223 | 0,227 | 4 / 0 | 8 / 0,342 / 0,124 |
| 5.16.0 · e28c395 | CEMADEN | Sul | 0-1h | 3/4 | 0 | 0,338 | 0,355 | 3 / 0 | 4 / 0,213 / 0,250 |
| 5.16.0 · e28c395 | CEMADEN | Sul | 1-6h | 6/16 | 0 | 0,352 | 0,391 | 6 / 0 | 8 / 0,362 / 0,188 |
| 5.16.0 · e28c395 | INMET | Centro-Oeste | 1-6h | 11/40 | 1 | 0,084 | 0,088 | 1 / 1 | 10 / 0,475 / 0,460 |
| 5.16.0 · e28c395 | INMET | Nordeste | 1-6h | 12/40 | 0 | 0,002 | 0,002 | 0 / 0 | 9 / 0,000 / 0,000 |
| 5.16.0 · e28c395 | INMET | Norte | 1-6h | 13/40 | 1 | 0,133 | 0,125 | 5 / 0 | 8 / 0,531 / 0,263 |
| 5.16.0 · e28c395 | INMET | Sudeste | 1-6h | 18/40 | 4 | 0,153 | 0,153 | 5 / 1 | 10 / 0,555 / 0,590 |
| 5.16.0 · e28c395 | INMET | Sul | 0-1h | 4/10 | 0 | 0,412 | 0,404 | 4 / 0 | 4 / 0,862 / 0,525 |
| 5.16.0 · e28c395 | INMET | Sul | 1-6h | 24/40 | 0 | 0,367 | 0,384 | 21 / 0 | 18 / 0,378 / 0,189 |
| 5.7.1 · 2d3a938 | CEMADEN | Centro-Oeste | 0-1h | 3/4 | 1 | 0,198 | 0,198 | 1 / 0 | 4 / 3,025 / 2,825 |
| 5.7.1 · 2d3a938 | CEMADEN | Centro-Oeste | 1-6h | 18/20 | 4 | 0,202 | 0,182 | 8 / 3 | 20 / 0,375 / 0,330 |
| 5.7.1 · 2d3a938 | CEMADEN | Centro-Oeste | 12-18h | 2/4 | 0 | 0,039 | 0,048 | 0 / 0 | 4 / 0,000 / 0,250 |
| 5.7.1 · 2d3a938 | CEMADEN | Centro-Oeste | 18-24h | 13/20 | 1 | 0,053 | 0,052 | 0 / 1 | 20 / 0,077 / 0,070 |
| 5.7.1 · 2d3a938 | CEMADEN | Centro-Oeste | 6-12h | 6/20 | 0 | 0,006 | 0,005 | 0 / 0 | 20 / 0,000 / 0,000 |
| 5.7.1 · 2d3a938 | CEMADEN | Nordeste | 0-1h | 11/14 | 0 | 0,066 | 0,054 | 3 / 0 | 14 / 0,018 / 0,043 |
| 5.7.1 · 2d3a938 | CEMADEN | Nordeste | 1-6h | 45/70 | 1 | 0,037 | 0,035 | 3 / 1 | 70 / 0,011 / 0,014 |
| 5.7.1 · 2d3a938 | CEMADEN | Nordeste | 12-18h | 10/14 | 0 | 0,023 | 0,019 | 1 / 0 | 14 / 0,021 / 0,014 |
| 5.7.1 · 2d3a938 | CEMADEN | Nordeste | 18-24h | 59/70 | 0 | 0,020 | 0,017 | 5 / 0 | 70 / 0,017 / 0,024 |
| 5.7.1 · 2d3a938 | CEMADEN | Nordeste | 6-12h | 32/70 | 0 | 0,005 | 0,006 | 0 / 0 | 70 / 0,004 / 0,007 |
| 5.7.1 · 2d3a938 | CEMADEN | Norte | 0-1h | 13/14 | 0 | 0,172 | 0,165 | 7 / 0 | 14 / 0,111 / 0,136 |
| 5.7.1 · 2d3a938 | CEMADEN | Norte | 1-6h | 59/70 | 4 | 0,137 | 0,130 | 23 / 1 | 69 / 0,251 / 0,229 |
| 5.7.1 · 2d3a938 | CEMADEN | Norte | 12-18h | 9/14 | 2 | 0,177 | 0,182 | 0 / 1 | 14 / 0,054 / 0,043 |
| 5.7.1 · 2d3a938 | CEMADEN | Norte | 18-24h | 59/70 | 2 | 0,063 | 0,058 | 7 / 1 | 69 / 0,097 / 0,063 |
| 5.7.1 · 2d3a938 | CEMADEN | Norte | 6-12h | 34/70 | 0 | 0,066 | 0,060 | 12 / 0 | 70 / 0,047 / 0,167 |
| 5.7.1 · 2d3a938 | CEMADEN | Sudeste | 0-1h | 3/4 | 0 | 0,106 | 0,105 | 1 / 0 | 4 / 0,262 / 0,000 |
| 5.7.1 · 2d3a938 | CEMADEN | Sudeste | 1-6h | 17/20 | 3 | 0,155 | 0,158 | 7 / 0 | 20 / 1,512 / 1,485 |
| 5.7.1 · 2d3a938 | CEMADEN | Sudeste | 12-18h | 1/4 | 0 | 0,000 | 0,000 | 0 / 0 | 4 / 0,000 / 0,000 |
| 5.7.1 · 2d3a938 | CEMADEN | Sudeste | 18-24h | 11/20 | 0 | 0,021 | 0,023 | 0 / 0 | 20 / 0,010 / 0,000 |
| 5.7.1 · 2d3a938 | CEMADEN | Sudeste | 6-12h | 7/20 | 0 | 0,069 | 0,073 | 2 / 0 | 20 / 0,371 / 0,321 |
| 5.7.1 · 2d3a938 | CEMADEN | Sul | 0-1h | 4/4 | 0 | 0,512 | 0,533 | 4 / 0 | 4 / 0,450 / 0,700 |
| 5.7.1 · 2d3a938 | CEMADEN | Sul | 1-6h | 17/20 | 2 | 0,371 | 0,369 | 13 / 0 | 20 / 0,412 / 0,240 |
| 5.7.1 · 2d3a938 | CEMADEN | Sul | 12-18h | 2/4 | 0 | 0,047 | 0,043 | 0 / 0 | 4 / 0,013 / 0,000 |
| 5.7.1 · 2d3a938 | CEMADEN | Sul | 18-24h | 16/20 | 0 | 0,170 | 0,188 | 9 / 0 | 20 / 0,307 / 0,040 |
| 5.7.1 · 2d3a938 | CEMADEN | Sul | 6-12h | 17/20 | 0 | 0,066 | 0,077 | 4 / 0 | 20 / 0,027 / 0,005 |
| 5.7.1 · 2d3a938 | INMET | Centro-Oeste | 1-6h | 20/50 | 2 | 0,119 | 0,118 | 6 / 1 | 30 / 0,167 / 0,130 |
| 5.7.1 · 2d3a938 | INMET | Centro-Oeste | 18-24h | 18/50 | 3 | 0,068 | 0,069 | 0 / 0 | 30 / 2,307 / 2,277 |
| 5.7.1 · 2d3a938 | INMET | Centro-Oeste | 6-12h | 10/50 | 0 | 0,009 | 0,010 | 0 / 0 | 40 / 0,000 / 0,003 |
| 5.7.1 · 2d3a938 | INMET | Nordeste | 1-6h | 19/50 | 0 | 0,015 | 0,011 | 0 / 0 | 26 / 0,008 / 0,000 |
| 5.7.1 · 2d3a938 | INMET | Nordeste | 18-24h | 13/50 | 0 | 0,012 | 0,007 | 0 / 0 | 26 / 0,008 / 0,023 |
| 5.7.1 · 2d3a938 | INMET | Nordeste | 6-12h | 20/50 | 0 | 0,011 | 0,014 | 2 / 0 | 35 / 0,007 / 0,006 |
| 5.7.1 · 2d3a938 | INMET | Norte | 1-6h | 19/50 | 2 | 0,228 | 0,224 | 14 / 0 | 24 / 0,113 / 0,050 |
| 5.7.1 · 2d3a938 | INMET | Norte | 18-24h | 19/50 | 1 | 0,108 | 0,108 | 5 / 1 | 24 / 0,069 / 0,058 |
| 5.7.1 · 2d3a938 | INMET | Norte | 6-12h | 14/50 | 2 | 0,191 | 0,197 | 7 / 1 | 31 / 0,145 / 0,226 |
| 5.7.1 · 2d3a938 | INMET | Sudeste | 1-6h | 22/50 | 7 | 0,173 | 0,169 | 8 / 0 | 30 / 0,603 / 0,563 |
| 5.7.1 · 2d3a938 | INMET | Sudeste | 18-24h | 15/50 | 1 | 0,108 | 0,116 | 3 / 1 | 30 / 0,042 / 0,023 |
| 5.7.1 · 2d3a938 | INMET | Sudeste | 6-12h | 22/50 | 3 | 0,106 | 0,107 | 7 / 0 | 40 / 0,200 / 0,143 |
| 5.7.1 · 2d3a938 | INMET | Sul | 0-1h | 3/10 | 0 | 0,278 | 0,288 | 2 / 0 | 4 / 0,338 / 0,125 |
| 5.7.1 · 2d3a938 | INMET | Sul | 1-6h | 28/50 | 5 | 0,254 | 0,267 | 17 / 1 | 34 / 0,760 / 0,550 |
| 5.7.1 · 2d3a938 | INMET | Sul | 18-24h | 31/50 | 0 | 0,299 | 0,316 | 25 / 0 | 34 / 0,362 / 0,091 |
| 5.7.1 · 2d3a938 | INMET | Sul | 6-12h | 23/50 | 2 | 0,125 | 0,138 | 8 / 1 | 44 / 0,145 / 0,145 |
| 5.9.0 · 45bcfcd | CEMADEN | Centro-Oeste | 0-1h | 3/4 | 0 | 0,009 | 0,011 | 0 / 0 | 4 / 0,000 / 0,000 |
| 5.9.0 · 45bcfcd | CEMADEN | Centro-Oeste | 1-6h | 0/20 | — | — | — | — | 20 / 0,000 / 0,000 |
| 5.9.0 · 45bcfcd | CEMADEN | Centro-Oeste | 12-18h | 2/4 | 1 | 0,210 | 0,225 | 0 / 0 | 4 / 0,275 / 0,050 |
| 5.9.0 · 45bcfcd | CEMADEN | Centro-Oeste | 18-24h | 8/20 | 2 | 0,172 | 0,165 | 3 / 0 | 12 / 0,646 / 0,442 |
| 5.9.0 · 45bcfcd | CEMADEN | Centro-Oeste | 6-12h | 14/20 | 0 | 0,034 | 0,031 | 4 / 0 | 20 / 0,120 / 0,110 |
| 5.9.0 · 45bcfcd | CEMADEN | Nordeste | 0-1h | 7/14 | 0 | 0,002 | 0,002 | 0 / 0 | 14 / 0,004 / 0,000 |
| 5.9.0 · 45bcfcd | CEMADEN | Nordeste | 1-6h | 38/70 | 0 | 0,005 | 0,004 | 0 / 0 | 70 / 0,006 / 0,013 |
| 5.9.0 · 45bcfcd | CEMADEN | Nordeste | 12-18h | 12/14 | 0 | 0,024 | 0,018 | 1 / 0 | 14 / 0,011 / 0,000 |
| 5.9.0 · 45bcfcd | CEMADEN | Nordeste | 18-24h | 34/70 | 0 | 0,010 | 0,008 | 1 / 0 | 42 / 0,000 / 0,000 |
| 5.9.0 · 45bcfcd | CEMADEN | Nordeste | 6-12h | 56/70 | 0 | 0,005 | 0,005 | 0 / 0 | 70 / 0,005 / 0,009 |
| 5.9.0 · 45bcfcd | CEMADEN | Norte | 0-1h | 8/14 | 0 | 0,087 | 0,088 | 3 / 0 | 14 / 0,071 / 0,000 |
| 5.9.0 · 45bcfcd | CEMADEN | Norte | 1-6h | 32/70 | 2 | 0,079 | 0,079 | 7 / 0 | 70 / 0,096 / 0,259 |
| 5.9.0 · 45bcfcd | CEMADEN | Norte | 12-18h | 13/14 | 0 | 0,139 | 0,128 | 6 / 0 | 14 / 0,096 / 0,136 |
| 5.9.0 · 45bcfcd | CEMADEN | Norte | 18-24h | 41/70 | 1 | 0,130 | 0,112 | 17 / 0 | 42 / 0,105 / 0,083 |
| 5.9.0 · 45bcfcd | CEMADEN | Norte | 6-12h | 40/70 | 6 | 0,080 | 0,080 | 3 / 1 | 70 / 0,365 / 0,327 |
| 5.9.0 · 45bcfcd | CEMADEN | Sudeste | 0-1h | 2/4 | 0 | 0,064 | 0,070 | 1 / 0 | 4 / 0,075 / 0,000 |
| 5.9.0 · 45bcfcd | CEMADEN | Sudeste | 1-6h | 7/20 | 0 | 0,002 | 0,001 | 0 / 0 | 20 / 0,319 / 0,317 |
| 5.9.0 · 45bcfcd | CEMADEN | Sudeste | 12-18h | 4/4 | 0 | 0,206 | 0,186 | 2 / 0 | 4 / 0,200 / 0,150 |
| 5.9.0 · 45bcfcd | CEMADEN | Sudeste | 18-24h | 12/20 | 2 | 0,200 | 0,186 | 6 / 0 | 12 / 0,603 / 0,141 |
| 5.9.0 · 45bcfcd | CEMADEN | Sudeste | 6-12h | 12/20 | 1 | 0,069 | 0,072 | 0 / 1 | 20 / 0,013 / 0,010 |
| 5.9.0 · 45bcfcd | CEMADEN | Sul | 0-1h | 4/4 | 0 | 0,056 | 0,063 | 1 / 0 | 4 / 0,000 / 0,000 |
| 5.9.0 · 45bcfcd | CEMADEN | Sul | 1-6h | 13/20 | 0 | 0,004 | 0,004 | 0 / 0 | 20 / 0,000 / 0,005 |
| 5.9.0 · 45bcfcd | CEMADEN | Sul | 12-18h | 4/4 | 0 | 0,327 | 0,351 | 3 / 0 | 4 / 0,113 / 0,075 |
| 5.9.0 · 45bcfcd | CEMADEN | Sul | 18-24h | 12/20 | 0 | 0,310 | 0,319 | 9 / 0 | 12 / 0,250 / 0,208 |
| 5.9.0 · 45bcfcd | CEMADEN | Sul | 6-12h | 10/20 | 0 | 0,011 | 0,008 | 0 / 0 | 20 / 0,013 / 0,000 |
| 5.9.0 · 45bcfcd | INMET | Centro-Oeste | 0-1h | 4/10 | 0 | 0,014 | 0,015 | 0 / 0 | 10 / 0,000 / 0,000 |
| 5.9.0 · 45bcfcd | INMET | Centro-Oeste | 1-6h | 7/50 | 0 | 0,012 | 0,016 | 0 / 0 | 38 / 0,000 / 0,003 |
| 5.9.0 · 45bcfcd | INMET | Centro-Oeste | 12-18h | 10/20 | 1 | 0,076 | 0,073 | 1 / 0 | 12 / 0,283 / 0,133 |
| 5.9.0 · 45bcfcd | INMET | Centro-Oeste | 18-24h | 10/40 | 2 | 0,171 | 0,166 | 2 / 1 | 10 / 0,555 / 0,460 |
| 5.9.0 · 45bcfcd | INMET | Centro-Oeste | 6-12h | 21/40 | 1 | 0,029 | 0,031 | 2 / 0 | 30 / 0,592 / 0,593 |
| 5.9.0 · 45bcfcd | INMET | Nordeste | 0-1h | 7/10 | 0 | 0,009 | 0,010 | 0 / 0 | 9 / 0,000 / 0,000 |
| 5.9.0 · 45bcfcd | INMET | Nordeste | 1-6h | 8/50 | 0 | 0,000 | 0,000 | 0 / 0 | 29 / 0,000 / 0,007 |
| 5.9.0 · 45bcfcd | INMET | Nordeste | 12-18h | 7/20 | 0 | 0,005 | 0,003 | 0 / 0 | 11 / 0,005 / 0,000 |
| 5.9.0 · 45bcfcd | INMET | Nordeste | 18-24h | 8/40 | 0 | 0,006 | 0,005 | 0 / 0 | 9 / 0,000 / 0,000 |
| 5.9.0 · 45bcfcd | INMET | Nordeste | 6-12h | 14/40 | 0 | 0,002 | 0,002 | 0 / 0 | 27 / 0,002 / 0,007 |
| 5.9.0 · 45bcfcd | INMET | Norte | 0-1h | 3/10 | 1 | 0,233 | 0,223 | 1 / 0 | 8 / 0,244 / 0,163 |
| 5.9.0 · 45bcfcd | INMET | Norte | 1-6h | 14/50 | 2 | 0,176 | 0,181 | 5 / 1 | 30 / 0,160 / 0,277 |
| 5.9.0 · 45bcfcd | INMET | Norte | 12-18h | 8/20 | 0 | 0,152 | 0,165 | 2 / 0 | 8 / 0,081 / 0,062 |
| 5.9.0 · 45bcfcd | INMET | Norte | 18-24h | 6/40 | 1 | 0,136 | 0,137 | 3 / 0 | 8 / 0,300 / 0,263 |
| 5.9.0 · 45bcfcd | INMET | Norte | 6-12h | 17/40 | 2 | 0,134 | 0,139 | 3 / 1 | 24 / 0,052 / 0,121 |
| 5.9.0 · 45bcfcd | INMET | Sudeste | 0-1h | 5/10 | 1 | 0,119 | 0,127 | 2 / 0 | 10 / 0,220 / 0,230 |
| 5.9.0 · 45bcfcd | INMET | Sudeste | 1-6h | 10/50 | 1 | 0,084 | 0,088 | 0 / 1 | 34 / 0,100 / 0,076 |
| 5.9.0 · 45bcfcd | INMET | Sudeste | 12-18h | 13/20 | 0 | 0,223 | 0,230 | 10 / 0 | 15 / 0,173 / 0,047 |
| 5.9.0 · 45bcfcd | INMET | Sudeste | 18-24h | 9/40 | 4 | 0,188 | 0,200 | 2 / 0 | 10 / 0,885 / 0,590 |
| 5.9.0 · 45bcfcd | INMET | Sudeste | 6-12h | 10/40 | 1 | 0,108 | 0,112 | 0 / 1 | 28 / 0,007 / 0,025 |
| 5.9.0 · 45bcfcd | INMET | Sul | 0-1h | 8/10 | 0 | 0,085 | 0,096 | 5 / 0 | 10 / 0,025 / 0,010 |
| 5.9.0 · 45bcfcd | INMET | Sul | 1-6h | 9/50 | 0 | 0,029 | 0,028 | 1 / 0 | 43 / 0,030 / 0,035 |
| 5.9.0 · 45bcfcd | INMET | Sul | 12-18h | 17/20 | 0 | 0,464 | 0,484 | 17 / 0 | 19 / 0,300 / 0,174 |
| 5.9.0 · 45bcfcd | INMET | Sul | 18-24h | 21/40 | 0 | 0,331 | 0,355 | 18 / 0 | 22 / 0,291 / 0,250 |
| 5.9.0 · 45bcfcd | INMET | Sul | 6-12h | 21/40 | 0 | 0,060 | 0,064 | 4 / 0 | 34 / 0,157 / 0,015 |

## Reconstrução com previsões arquivadas, fora do teste prospectivo

| Versão | Rede | Região | Antecedência | Pares / possíveis | Eventos | Brier app | Brier pesos iguais | Falsos / perdas do app | WN3 · pares / erro app / erro P50 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 0-1h | 0/8 | — | — | — | — | 8 / 0,050 / 0,013 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 1-6h | 17/40 | 3 | 0,098 | 0,084 | 0 / 3 | 40 / 1,705 / 1,568 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 12-18h | 5/8 | 0 | 0,033 | 0,035 | 1 / 0 | 8 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 18-24h | 28/40 | 0 | 0,011 | 0,010 | 1 / 0 | 40 / 0,022 / 0,030 |
| 5.4.0 · 3d4eb57 | CEMADEN | Centro-Oeste | 6-12h | 18/40 | 3 | 0,158 | 0,146 | 6 / 3 | 40 / 2,178 / 1,980 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 0-1h | 11/18 | 1 | 0,129 | 0,117 | 5 / 0 | 18 / 0,072 / 0,100 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 1-6h | 59/90 | 0 | 0,127 | 0,113 | 32 / 0 | 90 / 0,056 / 0,080 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 12-18h | 9/18 | 0 | 0,017 | 0,014 | 1 / 0 | 18 / 0,014 / 0,011 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 18-24h | 54/90 | 0 | 0,016 | 0,014 | 2 / 0 | 90 / 0,016 / 0,010 |
| 5.4.0 · 3d4eb57 | CEMADEN | Nordeste | 6-12h | 54/90 | 0 | 0,075 | 0,061 | 15 / 0 | 90 / 0,042 / 0,036 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 0-1h | 6/18 | 0 | 0,101 | 0,084 | 2 / 0 | 18 / 0,033 / 0,022 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 1-6h | 59/90 | 1 | 0,116 | 0,108 | 26 / 0 | 90 / 0,056 / 0,056 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 12-18h | 12/18 | 1 | 0,054 | 0,049 | 1 / 0 | 18 / 0,156 / 0,178 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 18-24h | 53/90 | 5 | 0,076 | 0,073 | 11 / 0 | 90 / 0,310 / 0,286 |
| 5.4.0 · 3d4eb57 | CEMADEN | Norte | 6-12h | 81/90 | 3 | 0,126 | 0,115 | 36 / 1 | 89 / 0,197 / 0,204 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 0-1h | 1/8 | 0 | 0,000 | 0,000 | 0 / 0 | 8 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 1-6h | 25/40 | 0 | 0,041 | 0,049 | 3 / 0 | 40 / 0,011 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 12-18h | 5/8 | 0 | 0,080 | 0,103 | 1 / 0 | 8 / 0,155 / 0,137 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 18-24h | 26/40 | 2 | 0,088 | 0,097 | 1 / 2 | 40 / 0,166 / 0,163 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sudeste | 6-12h | 30/40 | 2 | 0,161 | 0,175 | 13 / 0 | 40 / 0,246 / 0,106 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 0-1h | 3/8 | 0 | 0,589 | 0,602 | 3 / 0 | 8 / 0,862 / 0,425 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 1-6h | 28/40 | 2 | 0,329 | 0,345 | 20 / 0 | 40 / 0,535 / 0,623 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 12-18h | 6/8 | 0 | 0,070 | 0,090 | 2 / 0 | 8 / 0,000 / 0,000 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 18-24h | 24/40 | 0 | 0,025 | 0,031 | 2 / 0 | 40 / 0,026 / 0,003 |
| 5.4.0 · 3d4eb57 | CEMADEN | Sul | 6-12h | 32/40 | 3 | 0,441 | 0,454 | 29 / 0 | 40 / 0,580 / 0,628 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 1-6h | 12/100 | 1 | 0,041 | 0,035 | 0 / 0 | 40 / 0,830 / 0,770 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 12-18h | 8/20 | 0 | 0,017 | 0,019 | 0 / 0 | 20 / 0,008 / 0,010 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 18-24h | 33/100 | 1 | 0,027 | 0,028 | 0 / 1 | 78 / 0,235 / 0,229 |
| 5.4.0 · 3d4eb57 | INMET | Centro-Oeste | 6-12h | 18/100 | 2 | 0,123 | 0,110 | 4 / 2 | 40 / 0,985 / 0,855 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 1-6h | 20/100 | 0 | 0,026 | 0,017 | 2 / 0 | 35 / 0,017 / 0,031 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 12-18h | 11/20 | 0 | 0,026 | 0,026 | 1 / 0 | 18 / 0,008 / 0,000 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 18-24h | 45/100 | 0 | 0,011 | 0,012 | 2 / 0 | 65 / 0,003 / 0,006 |
| 5.4.0 · 3d4eb57 | INMET | Nordeste | 6-12h | 24/100 | 0 | 0,025 | 0,015 | 2 / 0 | 34 / 0,018 / 0,015 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 1-6h | 26/100 | 2 | 0,175 | 0,165 | 12 / 2 | 32 / 0,305 / 0,194 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 12-18h | 7/20 | 1 | 0,066 | 0,075 | 0 / 0 | 16 / 0,028 / 0,131 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 18-24h | 34/100 | 5 | 0,123 | 0,127 | 3 / 2 | 62 / 0,102 / 0,202 |
| 5.4.0 · 3d4eb57 | INMET | Norte | 6-12h | 29/100 | 2 | 0,173 | 0,164 | 13 / 1 | 32 / 0,114 / 0,050 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 1-6h | 15/100 | 1 | 0,145 | 0,149 | 4 / 1 | 40 / 0,136 / 0,053 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 12-18h | 15/20 | 3 | 0,131 | 0,133 | 3 / 1 | 20 / 0,070 / 0,080 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 18-24h | 47/100 | 5 | 0,092 | 0,099 | 6 / 3 | 72 / 0,079 / 0,078 |
| 5.4.0 · 3d4eb57 | INMET | Sudeste | 6-12h | 22/100 | 5 | 0,161 | 0,168 | 9 / 0 | 41 / 0,459 / 0,290 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 0-1h | 3/20 | 0 | 0,523 | 0,511 | 3 / 0 | 4 / 0,388 / 0,825 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 1-6h | 55/100 | 13 | 0,403 | 0,402 | 40 / 0 | 62 / 1,201 / 1,284 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 12-18h | 15/20 | 2 | 0,124 | 0,136 | 3 / 1 | 20 / 0,285 / 0,280 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 18-24h | 55/100 | 1 | 0,083 | 0,097 | 15 / 1 | 87 / 0,059 / 0,024 |
| 5.4.0 · 3d4eb57 | INMET | Sul | 6-12h | 59/100 | 8 | 0,434 | 0,433 | 47 / 0 | 62 / 1,190 / 0,994 |

[Métricas completas](operational.json) · [Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/OPERATIONAL.md)
