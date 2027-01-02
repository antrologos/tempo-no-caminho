# Chuva em 12 horas · Google Weather API e WeatherNext 3

Atualizado em 01/01/2027 às 21h12 de Brasília (02/01/2027 às 00h12 UTC). O teste compara o volume de chuva em cinco locais nos turnos das 7h às 19h e das 19h às 7h, no horário de Brasília. Inícios de 21/12/2026 a 19/01/2027.

Conta como chuva um volume de pelo menos **0,2 mm nas 12 horas**, tanto na previsão quanto na medição. Este teste não avalia probabilidades, a hora exata da chuva ou os avisos sonoros dos aplicativos.

**90 casos comparáveis.** Cada caso reúne as duas previsões e a medição completa do mesmo local nas mesmas 12 horas.

| Fonte | Erro médio absoluto (mm) | Viés médio (mm) | Menor erro |
|---|---:|---:|---:|
| Google Weather API | 0,88 | 0,23 | 25 |
| WeatherNext 3 | 0,92 | 0,29 | 33 |

Quanto menor o erro médio absoluto (MAE), mais perto ficou o volume previsto do medido. Viés positivo indica excesso de chuva prevista e negativo, falta. A última coluna conta os casos em que cada fonte ficou mais perto. Houve 32 empates.

| Fonte | Chuva detectada | Falso aviso | Chuva perdida | Tempo seco correto |
|---|---:|---:|---:|---:|
| Google Weather API | 11 | 26 | 4 | 49 |
| WeatherNext 3 | 12 | 31 | 3 | 44 |

Um falso aviso ocorre quando a previsão atinge o limite e a medição fica abaixo. Uma perda é o inverso. Os resultados são descritivos e podem mudar com novas chuvas.

Prever sempre zero deixaria passar todas as ocorrências de chuva (15) e não geraria falsos sinais. O erro médio absoluto dessa referência seria 0,53 mm.

### Chuva prevista a mais e a menos

| Fonte | Excesso médio (mm) | Déficit médio (mm) |
|---|---:|---:|
| Google Weather API | 0,56 | 0,32 |
| WeatherNext 3 | 0,61 | 0,32 |

Uma previsão pode acertar que vai chover e errar muito o volume. O excesso soma o que foi previsto a mais e o déficit soma o que foi previsto a menos. Dividimos cada soma pelos mesmos 90 casos. Antes do arredondamento, as duas médias somadas dão o erro médio absoluto.

## Cobertura e horários

A verificação pode começar duas horas após o fim do turno. O horário de publicação depende da chegada dos dados e da execução da rotina.

### Cobertura por turno

| Horário de Brasília | Turnos previstos | Sem registro | Falhas de coleta | Pares avaliados / previstos | Chuvas nos pares |
|---|---:|---:|---:|---:|---:|
| 07h às 19h | 12 | 2 | 1 | 35 / 60 | 8 |
| 19h às 07h | 11 | 0 | 0 | 55 / 55 | 7 |

Entram apenas os turnos que já podem ser conferidos. O traço indica ausência de dados. Um turno sem registro não indica falha do fornecedor. A última coluna conta a chuva medida nos pares avaliados.

**Conferências fora do prazo**

- 07h às 19h · 2 turnos · 10 casos com as duas previsões.

Os dois produtos responderam nesses locais. O prazo de comparação venceu. Esses casos ficam fora dos erros, dos acertos e das perdas.

| Turno | Produto | Erro médio absoluto (mm) | Falsos / secos | Perdas / chuvas |
|---|---|---:|---:|---:|
| 07h às 19h | Google Weather API | 1,68 | 14 / 27 | 0 / 8 |
| 07h às 19h | WeatherNext 3 | 1,74 | 12 / 27 | 0 / 8 |
| 19h às 07h | Google Weather API | 0,37 | 12 / 48 | 4 / 7 |
| 19h às 07h | WeatherNext 3 | 0,40 | 19 / 48 | 3 / 7 |

Cada período usa os mesmos pares para os dois produtos. Sem casos secos ou sem chuva, a respectiva fração fica indisponível.

As coletas pontuadas terminaram com **42 a 392 minutos** de antecedência. É o tempo até o início do turno. A hora de emissão pelo fornecedor pode ser anterior.

- Último turno com prazo de conferência atingido · início em 01/01/2027 às 07h00 de Brasília (01/01/2027 às 10h00 UTC) · comparação concluída.
- Dos 115 casos previstos até esse turno, 100 tinham as duas previsões, 90 tinham medição registrada e 90 entraram na comparação. Dados ausentes não contam como tempo seco.
- Turnos já iniciados sem registro de coleta · 2. Último início em 23/12/2026 às 07h00 de Brasília (23/12/2026 às 10h00 UTC). Sem registro, não é possível avaliar a disponibilidade dos produtos.
- Próxima conferência a partir de 02/01/2027 às 09h00 de Brasília (02/01/2027 às 12h00 UTC). É preciso concluir antes de 02/01/2027 às 11h24min22s de Brasília (02/01/2027 às 14h24min22s UTC).
- Último resultado registrado em 01/01/2027 às 21h12 de Brasília (02/01/2027 às 00h12 UTC).
- Consultas registradas à API do Google nos turnos do teste · 110.
- Turno mais recente com registro · início em 01/01/2027 às 19h00 de Brasília (01/01/2027 às 22h00 UTC), aguardando medições. Previsões disponíveis em 5/5 locais para o Google e 5/5 para o WeatherNext 3.

**Checagem de acesso, fora do teste.** Google em 5/5 locais e WeatherNext 3 em 5/5. Locais em comum · 5/5. Consultas à API do Google · 5. Nenhum resultado dessa checagem entra nas comparações.

[Método e critérios de comparação](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PRODUTOS.md)

Google Maps Platform Weather API. Pluviômetros do Cemaden/MCTI. Google DeepMind WeatherNext 3 via [Open-Meteo](https://open-meteo.com/). © 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.
