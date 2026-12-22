# Chuva em 12 horas · Google Weather API e WeatherNext 3

Atualizado em 22/12/2026 às 11h51 de Brasília (22/12/2026 às 14h51 UTC). O teste compara o volume de chuva em cinco locais nos turnos das 7h às 19h e das 19h às 7h, no horário de Brasília. Inícios de 21/12/2026 a 19/01/2027.

Conta como chuva um volume de pelo menos **0,2 mm nas 12 horas**, tanto na previsão quanto na medição. Este teste não avalia probabilidades, a hora exata da chuva ou os avisos sonoros dos aplicativos.

**5 casos comparáveis.** Cada caso reúne as duas previsões e a medição completa do mesmo local nas mesmas 12 horas.

| Fonte | Erro médio absoluto (mm) | Viés médio (mm) | Menor erro |
|---|---:|---:|---:|
| Google Weather API | 0,13 | 0,13 | 2 |
| WeatherNext 3 | 0,24 | 0,24 | 1 |

Quanto menor o erro médio absoluto (MAE), mais perto ficou o volume previsto do medido. Viés positivo indica excesso de chuva prevista e negativo, falta. A última coluna conta os casos em que cada fonte ficou mais perto. Houve 2 empates.

| Fonte | Chuva detectada | Falso aviso | Chuva perdida | Tempo seco correto |
|---|---:|---:|---:|---:|
| Google Weather API | 0 | 2 | 0 | 3 |
| WeatherNext 3 | 0 | 3 | 0 | 2 |

Um falso aviso ocorre quando a previsão atinge o limite e a medição fica abaixo. Uma perda é o inverso. Os resultados são descritivos e podem mudar com novas chuvas.

Não houve chuva que atingisse o corte. Prever sempre zero evitaria falsos sinais. O erro médio absoluto dessa referência seria 0,00 mm.

## Cobertura e horários

A verificação pode começar duas horas após o fim do turno. O horário de publicação depende da chegada dos dados e da execução da rotina.

- Último turno com prazo de conferência atingido · início em 21/12/2026 às 19h00 de Brasília (21/12/2026 às 22h00 UTC) · comparação concluída.
- Dos 10 casos previstos até esse turno, 5 tinham as duas previsões, 5 tinham medição registrada e 5 entraram na comparação. Dados ausentes não contam como tempo seco.
- Turnos já iniciados sem registro de coleta · 1. Último início em 22/12/2026 às 07h00 de Brasília (22/12/2026 às 10h00 UTC). Sem registro, não é possível avaliar a disponibilidade dos produtos.
- Não há turno aguardando conferência. Se a próxima coleta formar pares, a conferência poderá começar em 23/12/2026 às 09h00 de Brasília (23/12/2026 às 12h00 UTC).
- Último resultado registrado em 22/12/2026 às 11h51 de Brasília (22/12/2026 às 14h51 UTC).
- Consultas registradas à API do Google nos turnos do teste · 10.
- Turno mais recente com registro · início em 21/12/2026 às 19h00 de Brasília (21/12/2026 às 22h00 UTC), comparação concluída. Previsões disponíveis em 5/5 locais para o Google e 5/5 para o WeatherNext 3.

**Checagem de acesso, fora do teste.** Google em 5/5 locais e WeatherNext 3 em 5/5. Locais em comum · 5/5. Consultas à API do Google · 5. Nenhum resultado dessa checagem entra nas comparações.

[Método e critérios de comparação](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PRODUTOS.md)

Google Maps Platform Weather API. Pluviômetros do Cemaden/MCTI. Google DeepMind WeatherNext 3 via [Open-Meteo](https://open-meteo.com/). © 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.
