# O que apareceria durante a viagem?

Reconstituição de 2026-12-19T16:00:00Z até 2026-12-20T22:53:27Z com o Caminho 5.16.2 e a regra do Ponto 1.1.1.

Avaliamos o código atual com previsões abertas que já existiam antes de cada hora. A viagem, o áudio e o GPS são simulados. Não há registros pessoais nem notificações reais.

## Chuva forte nas estações

Conferimos sinais de intensidade com o acumulado de pelo menos 6 mm na hora. Uma pancada breve pode ficar abaixo desse volume. A regra inclui códigos meteorológicos. Usamos a última previsão anterior à hora e os pontos disponíveis nos dois aplicativos.

| Indicação | Pares | Detectadas | Sinais falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|
| Caminho · risco visual no trecho | 1992 | 0 | 0 | 13 | 1979 |
| Ponto · indicação de chuva forte | 1992 | 1 | 4 | 12 | 1975 |

## Chuva moderada ou mais intensa ao dirigir

Em 640 saídas simuladas nos 24 trajetos, 1385 passagens foram programadas. Houve previsão suficiente em 1271, medição em 1113 e ambas em 1046.

Para conferir o aviso de chuva moderada ou mais intensa, usamos pelo menos 2 mm na hora iniciada na passagem. Um aviso que aparece várias vezes conta uma vez por passagem. A coluna de perdas indica quantas horas atingiram esse volume sem o sinal correspondente.

| Indicação | Pares | Detectadas | Sinais falsos | Perdas | Seco correto |
|---|---:|---:|---:|---:|---:|
| Risco calculado na saída | 1046 | 0 | 0 | 17 | 1029 |
| Risco atualizado na passagem | 1046 | 0 | 0 | 17 | 1029 |
| Apareceu no painel principal | 1046 | 0 | 0 | 17 | 1029 |
| Acionaria som por chuva | 1046 | 0 | 0 | 17 | 1029 |

Das 17 passagens com 2 mm ou mais, 13 tinham chance de chuva comum de pelo menos 30% no ponto e 8 exibiram trovoada no painel (2 antes da passagem). Essas indicações podem coincidir e não contam como avisos de intensidade.

Nas passagens com dados completos, houve 153 atualizações e 0 mudanças no nível de risco. Em 0 passagens o painel deixou de indicar chuva até a chegada ao ponto. Foram 0 toques adicionais, inclusive agravamentos.

- Painel nas detecções corretas com 0 antecipadas e 0 só na passagem, sem mediana.
- Som nas detecções corretas com 0 antecipadas e 0 só na passagem, sem mediana.

Os pontos são instrumentos públicos distantes entre si. Não simulamos chuva entre eles. A cada dez minutos o painel pode receber dados novos. Outros riscos podem ocupar o painel. O teste do som isola a chuva com o áudio ligado. Sem cobertura suficiente, o caso fica fora do placar.

## Teste de funcionamento da previsão por minuto

Uma pancada fictícia é deslocada minuto a minuto em um percurso de uma hora, sem consulta ao Google. O teste mede se o aplicativo mostrou ou sinalizou a informação simulada. Ele não mede a previsão do Google.

- Duração de 1 min em 60 posições. Na partida apareceram 3, ao longo da viagem 6 e com toque 6. Em 5 houve toque antes de a chuva começar.
- Duração de 5 min em 56 posições. Na partida apareceram 11, ao longo da viagem 26 e com toque 26. Em 25 houve toque antes de a chuva começar.
- Duração de 10 min em 51 posições. Na partida apareceram 21, ao longo da viagem 51 e com toque 51. Em 50 houve toque antes de a chuva começar.

[Passagens e resultados por rota](live_replay.json) · [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/NAVEGACAO.md)

Fontes Open-Meteo, INMET, Cemaden (leituras provisórias) e NOAA. Horários UTC.
