# Chuva no local e na hora da passagem

A [auditoria de fontes](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/sources.md) acompanha a diferença entre a previsão regional e a chuva medida pelos instrumentos. O [JSON](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/sources.json) traz os recortes por rede, região, estação, hora UTC, faixa de probabilidade e distância. A rotina é local, não faz novas consultas e não altera previsões, horários, pesos ou avisos.

## O que conta como erro

Uma previsão de 30% admite a possibilidade de tempo seco. Para avaliar uma decisão simples, marcamos todas as chances de pelo menos 30% e verificamos se choveu pelo menos 0,2 mm na hora. Uma marcação seguida de menos de 0,2 mm é um falso nesse teste. A ocorrência sem marcação é uma perda. O aplicativo considera outros critérios para avisar quem está dirigindo. Não contamos notificações de usuários.

O calendário do [ensaio de chuva forte](EXTREMES.md) começa no primeiro intervalo após o início do registro antecipado em 19/12/2026 às 16h UTC. Usamos até os últimos 30 dias e apenas horas inteiras encerradas antes do corte. Para cada estação e hora selecionamos a decisão mais recente cujo cálculo terminou antes de começar a hora e no máximo 30 minutos após a coleta. Um campo ausente no último registro continua ausente. Essa escolha ocorre antes da leitura das observações. A validação confere os arquivos originais, o instante de disponibilidade e os intervalos de 60 minutos.

A medição deve corresponder ao próprio instrumento e à mesma hora UTC. O [protocolo de estações](OPERATIONAL.md) aplica os vetos de qualidade, conserva zeros válidos e permite uma retransmissão da NOAA na mesma estação do INMET. A chuva do Cemaden é provisória. O horário do fim do acumulado identifica a medição. A coluna `hour_utc` mostra o início da hora.

- `opportunities` conta todas as combinações de estação e hora no calendário. `forecasts` e `observations` contam valores válidos de cada lado. Somente a interseção `n` entra nas métricas. Ausência de dados jamais vira tempo seco.
- `mean_probability_bias` é a média das probabilidades menos a frequência observada. Um valor de 0,09 corresponde a uma diferença de 9 pontos percentuais. `expected_events` soma as probabilidades e `expected_over_observed` divide essa soma pelo número de ocorrências. Uma razão maior que 1 indica excesso médio no recorte. Ela fica nula se nenhum evento foi observado. Não é fator para corrigir previsões.
- `false_runs` agrupa as horas consecutivas de falsos na mesma estação. Uma lacuna encerra a sequência. A contagem de sequências não estima o número de sistemas meteorológicos independentes. Uma mesma frente de chuva pode atingir várias estações em horários próximos.
- `probability` separa o zero exato e as faixas positivas delimitadas por 10%, 30% e 60%. Um valor na fronteira entra na faixa superior. O Brier é a média do quadrado da diferença entre a probabilidade e a ocorrência de chuva (0 ou 1). Menor é melhor na mesma amostra.

## O que muda ao comparar os horários vizinhos

Em `timing`, cada previsão é mantida fixa. O teste calcula o Brier usando as medições na hora anterior, na prevista e na seguinte, sempre para o mesmo pluviômetro. Só entram casos com as três medições válidas, dentro da janela, e previsão concluída antes de começar a primeira dessas três horas. As exclusões ficam documentadas em `excluded`. Só a hora exata participa do placar principal.

A distribuição `false_context` mostra em quantos falsos dessa amostra choveu antes, depois, nas duas horas ou em nenhuma delas. Chuva em hora próxima não vira acerto. As três frequências observadas podem diferir mesmo com as mesmas previsões, especialmente perto das bordas da janela. O Brier pode melhorar por haver menos chuva. Esse diagnóstico sozinho não comprova atraso, erro de fuso ou necessidade de deslocar o gráfico.

## O que significa a distância

Os campos `grid_lat` e `grid_lon` identificam a posição devolvida pela Open-Meteo para cada consulta agrupada. O cálculo usa a distância de grande círculo, com raio terrestre de 6.371 km, entre essa posição e o cadastro do instrumento. Se a posição da medição diferir do cadastro, a distância não é atribuída ao par. Coordenadas ausentes ou conflitantes ficam em `unknown`. Divergência da posição cadastrada no arquivo original ou distância acima da tolerância de 60 km impede a publicação da comparação.

O grupo `detailed` usa a posição da consulta dos modelos detalhados. O grupo `ensemble` usa a posição da consulta dos conjuntos de cenários. Os valores em km por instrumento ficam em `station.grid_km`. A mesma chance do aplicativo aparece em cada agrupamento, por isso não se somam os resultados das duas tabelas. As faixas de distância incluem o limite inferior e excluem o superior. A localização da resposta agrupada não revela a resolução de cada modelo nem todas as células usadas no cálculo. O relevo, a distribuição das estações, a chuva local e as lacunas também podem explicar diferenças entre faixas.

## Reprodução

Depois de gerar as fotografias de `lab.operational`, defina `DATABASE` como a pasta do ramo `lab-open-data`. O relatório precisa de `data` e `benchmarks` na mesma pasta. Para reproduzir a primeira conferência, use o [arquivo de 20/12/2026](https://github.com/antrologos/tempo-no-caminho/tree/2377d24e5ba4d5bee2386ec45721c5ce0f9b89eb) e acrescente `--as-of 2026-12-20T14:13:41Z` ao segundo comando.

```sh
python3 -m unittest lab.test_source_audit
python3 -m lab.source_audit --data "$DATABASE/data" --output "$DATABASE/reports"
```
