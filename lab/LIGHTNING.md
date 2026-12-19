# Atividade elétrica recente vista pelo GOES-19

O coletor `lab.lightning` consulta o produto GLM-L2-LCFA do satélite GOES-19, distribuído pelo programa [NOAA Open Data Dissemination na AWS](https://registry.opendata.aws/noaa-goes/). O produto do projeto é um recorte transformado, filtrado e arredondado. A NOAA permite uso público e solicita atribuição. Não há vínculo ou endosso da NOAA.

O [Geostationary Lightning Mapper](https://www.goes-r.gov/spacesegment/glm.html) observa pulsos ópticos de relâmpagos dentro das nuvens, entre nuvens e entre nuvem e solo. O ponto mostrado é o centro dos eventos ópticos ponderados por energia. O sensor tem resolução nominal de 8 km no nadir até 14 km na borda do campo de visão. O centro pode estar longe do trecho atingido. O produto não identifica quedas no solo, intensidade de chuva, movimento da célula ou horário de chegada de uma tempestade. Há falhas de detecção e falsos positivos. A ausência de flashes não permite declarar segurança.

## Executar

Em ambiente virtual Python 3.11 ou 3.12, na raiz do projeto, sem credenciais ou GPS pessoal.

```sh
python3 -m pip install h5py==3.16.0
python3 -m unittest lab.test_lightning
python3 -m lab.lightning --output /tmp/relampagos.json
```

Os testes de catálogo usam a biblioteca padrão. Os testes de leitura dos arquivos científicos usam h5py, que inclui NumPy como dependência, e fabricam amostras em memória. A coleta baixa arquivos apenas do bucket público `noaa-goes19`. Os boletins brutos ficam em memória. Cada execução substitui atomicamente o último JSON no caminho indicado, sem alterar as previsões da rota ou o treinamento. Só o instantâneo precisa ser distribuído ao navegador.

## O que significa cada campo

| Campo | Leitura |
|---|---|
| `schema`, `source` | Versão 1 e identificação do produto NOAA GOES-19 GLM-L2-LCFA |
| `window_start`, `window_end` | Início inclusivo e fim exclusivo da janela em ISO 8601 UTC |
| `generated_at` | Fechamento da coleta, posterior às observações |
| `latest_at` | Fim do arquivo válido mais recente ou nulo se nenhum foi recebido |
| `coverage` | `complete` para todos os arquivos recebidos sem degradação de navegação, perda global ou truncamento. `partial` para lacunas ou degradação. `unavailable` sem arquivo válido |
| `received`, `expected` | Quantidade de arquivos válidos e esperados. Um arquivo válido pode ter zero flashes na área |
| `bounds` | Oeste, sul, leste e norte em graus. O retângulo de 75° O a 33° O e de 35° S a 6° N inclui o Brasil continental e partes de países vizinhos. Não é uma contagem nacional |
| `flashes` | Lista em ordem recente de triplas com segundo Unix UTC do último evento óptico, latitude e longitude em graus. Só qualidade individual zero. Três casas decimais reduzem o arquivo, sem conferir precisão métrica ao sensor |
| `files` | Chave pública de cada objeto no S3 e SHA-256 dos bytes para auditoria |
| `rejected_global` | Flashes descartados por qualidade, posição ou hora inválida antes do recorte espacial |
| `degraded`, `errors` | Número de arquivos com perda global ou problemas parciais de navegação, e motivos de falha ou truncamento |

## Controles e limites

- Uma janela de dez minutos usa 30 boletins de 20 segundos. A hora final é arredondada para baixo após desconto de 40 segundos para publicação. Os catálogos de horas adjacentes são consultados se necessário, inclusive nas viradas de dia e ano. Uma nova coleta pode ter lacunas entre janelas por atraso da execução.
- Para cada intervalo, selecionamos a revisão mais recente disponível no instante inicial da rodada. O arquivo precisa coincidir com o nome, o satélite, o horário e a origem operacional. A leitura reconhece tipos sem sinal, preenchimento, escalas e deslocamentos do padrão NetCDF. Flashes agrupados podem ter um instante ligeiramente anterior ao início do arquivo. Somente instantes dentro da janela são exibidos.
- A qualidade individual é lida em `flash_quality_flag`. O resumo percentual global pode estar arredondado. Dados não navegados ou com perda completa são descartados. Navegação parcial e perda positiva marcam o instantâneo como parcial. O estado de cobertura indica recepção dos boletins. Ele não estima a sensibilidade do sensor em uma cidade.
- Há até cinco leituras concorrentes, uma única repetição em caso de falha transitória, interrupção por cota ou proibição, prazo de 100 segundos para iniciar consultas e limite de 4 MB por arquivo. Se houver mais de 25 mil flashes elegíveis, os mais recentes são mantidos e a saída fica marcada como parcial. A ausência de qualquer arquivo válido grava um instantâneo indisponível e sinaliza falha com código 1.
- Para exibição recente, conferir a idade de cada flash e de `latest_at`, além de rejeitar horários futuros. Um instantâneo servido por cache pode ter ficado velho. A atividade elétrica observada deve permanecer separada da previsão e dos alertas oficiais.

## Conferência de campo

Em 19/12/2026, a leitura dos arquivos de 09h00 a 09h10 UTC obteve os 30 boletins. A rotina preservou 6.337 flashes no retângulo e descartou 429 registros globais pelos controles individuais antes do recorte. O JSON ficou com cerca de 188 kB. Essas quantidades variam conforme a atividade elétrica e a cobertura. O ensaio verificou o transporte e a interpretação dos campos, sem aferir a ocorrência de raios numa estrada.
