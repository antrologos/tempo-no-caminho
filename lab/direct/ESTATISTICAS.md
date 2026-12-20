# Chuva horária do WeatherNext 3 por rodada

O comando local `python3 -m lab.direct.statistics` lê a média e os percentis P10, P25, P50, P75 e P90 da chuva em uma célula de 0,1°. Aceita **um ponto, uma rodada e até 24 horas consecutivas**. Os dados servem para avaliação retrospectiva. O aplicativo e as rotinas agendadas não executam esse comando.

O [catálogo de estatísticas do Google DeepMind](https://developers.google.com/weathernext/guides/gcs) identifica `gs://weathernext_3_0_0_statistics/zarr/predictions.zarr/res_0p1` como *Requester Pays OFF*. A ferramenta usa somente esse endereço, em modo de leitura e sem cabeçalho de cobrança. O acesso depende da permissão da conta. Podem existir custos próprios de computação ou conectividade. A consulta anônima aos metadados da raiz em 20/12/2026 recebeu HTTP 403. Os testes locais usam um Zarr sintético. A leitura autenticada e a disponibilidade de cada rodada ainda precisam de confirmação.

## Simular sem autenticação

Na raiz do projeto, rode o exemplo de Oiapoque (AP). A simulação só valida o pedido contra os cadastros locais e o relógio UTC.

```sh
python3 -m lab.direct.statistics --init 2026-10-01T00:00Z --point IN81609 --lead 24 --hours 6
```

Use um `point_id` de [estações](../stations.csv), [corredores](../points.csv), [Cemaden](../cemaden.csv) ou [painel complementar](../extra.csv). O prazo inicial de 24 horas termina em 02/10 às 00 UTC. A primeira medição correspondente acumula a chuva desde 01/10 às 23 UTC. As seis horas terminam às 00, 01, 02, 03, 04 e 05 UTC de 02/10. Sem `--hours`, o comando seleciona uma hora.

## Usar a conta institucional autorizada

1. Solicite [acesso ao WeatherNext](https://developers.google.com/weathernext/guides/access-forecast) para a conta institucional. Aguarde a liberação. Mantenha o login na sua máquina, fora do repositório, em uma sessão sem chaves de serviço, tokens avulsos ou substituições de endereço do Google Cloud.
2. Em um ambiente virtual Python 3.12, instale as dependências e confira os testes locais.

```sh
python3 -m pip install -r lab/direct/requirements.txt
python3 -m unittest -v lab.direct.test_statistics
```

3. Se ainda não houver um login local autorizado, use o [Google Cloud CLI](https://cloud.google.com/sdk/gcloud/reference/auth/application-default/login). Escolha a conta aprovada no navegador. O comando configura as credenciais padrão de aplicativo (ADC) do usuário e pode substituir um login ADC anterior. O próprio gcloud guarda o arquivo no perfil do usuário. Nunca coloque o arquivo no projeto, na conversa ou em variáveis do GitHub.

```sh
gcloud auth application-default login --disable-quota-project
```

4. Verifique a permissão com uma consulta HEAD ao arquivo `res_0p1/zarr.json`. O sucesso confirma a leitura dos metadados do grupo. Para 401 ou 403, confira a conta do login ADC e a permissão de leitura com a instituição. O comando encerra sem nova tentativa.

```sh
python3 -m lab.direct.statistics --check
```

5. Para importar o recorte no computador local, acrescente `--extract` à simulação.

```sh
python3 -m lab.direct.statistics --init 2026-10-01T00:00Z --point IN81609 --lead 24 --hours 6 --extract
```

O leitor verifica `is_processed` e `max_lead_hours` em `res_0p1` para a rodada exata. Os ciclos de 00, 06, 12 e 18 UTC chegam a 360 horas. A partir de 2026 o catálogo canônico também prevê rodadas intermediárias de até 48 horas. Cada prazo precisa ter terminado há pelo menos uma hora. O comando seleciona a célula mais próxima e os prazos antes de ler os valores. O Zarr pode transferir blocos internos de até 48 horas por 45 × 45 células para cada estatística.

## Conferir a saída

A linha final indica o JSON em `lab/data/direct/statistics/`, pasta ignorada pelo Git. O nome contém o SHA-256 do conteúdo. O arquivo traz origem, instante de coleta, intervalo de cada hora e coordenadas do ponto e da célula. Para comparar, use os mesmos pontos e os mesmos intervalos UTC das medições aprovadas. Mantenha separadas as rodadas distintas que preveem a mesma hora.

- `init_time` indica a inicialização. `lead_hours` mede o prazo até o fim do acumulado. Para o início da hora, subtraia uma hora. A publicação efetiva permanece desconhecida (`available_at` nulo). O resultado tem `eligible_for_prospective` falso.
- O [campo nativo](https://developers.google.com/weathernext/guides/models) é `total_precipitation_1hr` em metros. Em `values`, `precipitation_mm` guarda a média em milímetros e `p10_mm` a `p90_mm` guardam os percentis. Ausências ficam nulas. Valores negativos ou não finitos também ficam nulos. A ferramenta rejeita percentis fora de ordem.
- As seis estatísticas pertencem ao mesmo modelo. Elas não permitem recuperar os membros individuais, calcular a probabilidade exata de chuva ou somar percentis de várias horas para formar um percentil diário.
- [Licença do histórico](https://developers.google.com/weathernext/guides/disclaimers) para horas encerradas há pelo menos uma hora — [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Crédito a Google DeepMind WeatherNext 3 pelo produto de origem. O laboratório selecionou os pontos e converteu os valores para milímetros.
