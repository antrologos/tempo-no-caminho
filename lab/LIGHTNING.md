# Atividade elétrica recente vista pelo GOES-19

O coletor `lab.lightning` consulta o produto GLM-L2-LCFA do satélite GOES-19, distribuído pelo programa [NOAA Open Data Dissemination na AWS](https://registry.opendata.aws/noaa-goes/). O produto do projeto é um recorte transformado, filtrado e arredondado. A NOAA permite uso público e solicita atribuição. Não há vínculo ou endosso da NOAA.

O [Geostationary Lightning Mapper](https://www.goes-r.gov/spacesegment/glm.html) observa pulsos ópticos de relâmpagos dentro das nuvens, entre nuvens e entre nuvem e solo. O ponto mostrado é o centro dos eventos ópticos ponderados por energia. O sensor tem resolução nominal de 8 km no nadir até 14 km na borda do campo de visão. O centro pode estar longe do trecho atingido. O produto não identifica quedas no solo, intensidade de chuva, movimento da célula ou horário de chegada de uma tempestade. Há falhas de detecção e falsos positivos. A ausência de flashes não permite declarar segurança.

## Cobertura nas Américas

A [ficha técnica da NOAA](https://www.nesdis.noaa.gov/s3/2025-12/GLM_Fact_Sheet_lightning.pdf) mostra o campo de visão curvo dos dois satélites. Este aplicativo consulta apenas o GOES Leste. Os extremos de latitude e longitude publicados nos arquivos não garantem observação nos cantos do retângulo.

A área de uso deste projeto é uma aproximação conservadora, definida entre 50° S e 50° N, até 31° O na borda leste e a até 55° de distância angular do ponto de latitude zero e longitude 75,2° O. Com latitude φ e longitude λ em graus, o critério espacial é `|φ| ≤ 50°`, `−130,2° ≤ λ ≤ −31°` e `cos(φ) × cos(λ + 75,2°) ≥ cos(55°)`. O código confere em cada boletim a posição nominal do satélite e os extremos geográficos dos metadados. Esses limites são uma decisão de serviço, sujeita a validação geográfica. O mapa oficial do sensor e as condições de observação locais continuam relevantes.

O recorte inclui a maior parte da América do Sul, o Caribe, a América Central, o México, parte dos EUA e o sul do Canadá em torno de Toronto. Vancouver e Ushuaia ficam de fora. A aplicação só usa o produto se houver pontos elegíveis no trecho percorrido nos próximos 30 minutos. Se o percurso cruzar o limite ou ficar a menos de aproximadamente 20 km da borda, a cobertura aparece como parcial. O navegador aplica o filtro espacial no próprio aparelho. A mudança de área usa as mesmas 30 consultas de arquivos por rodada, sem envio de localização ao serviço.

## Consulta direta durante a viagem

O agendamento do GitHub pode atrasar. A partir da versão 5.12 o aplicativo visível tenta obter o boletim compartilhado a cada cinco minutos em viagens atuais no recorte. Se faltar o boletim, se o último arquivo válido tiver dez minutos ou mais ou se vierem menos de 15 arquivos, `src/glm.js` consulta o catálogo da NOAA no S3. A janela termina no último múltiplo de 20 segundos anterior ao corte de 40 segundos para publicação. A consulta usa apenas a data e a hora UTC. Como em qualquer conexão de rede, o provedor recebe o IP. A localização, o caminho e a chave pessoal ficam fora dessas chamadas.

O navegador escolhe entre os 15 intervalos de 20 segundos dos cinco minutos finais da janela. Uma amostra por faixa de 100 segundos prioriza o arquivo mais novo da faixa. A opção ampliada busca os quinze intervalos. Quando o navegador indica economia de dados, só uma amostra pode ser lida. Os respectivos limites de tamanho acumulado dos arquivos nessa rodada são 1,8 MB, 7,5 MB e 0,6 MB, além do catálogo, dos boletins do GitHub e do código do leitor. São limites, e o tamanho real varia com a atividade observada. O prazo de consulta direta é de 30 segundos.

O navegador processa os arquivos em um Web Worker, com até três downloads simultâneos. O leitor incorporado usa jsfive e pako, com licenças em `src/vendor/glm-hdf5.js`. O resultado sempre indica cobertura parcial na janela de dez minutos. A amostra pode perder flashes. A falta de sinal em uma amostra não apaga uma detecção válida dos boletins anteriores. Até cinco boletins ficam apenas na memória. A cada atualização, o app confronta os sinais com o trecho atual, observa a validade individual de 20 minutos e pausa a comparação se perder a posição durante o acompanhamento.

Os testes `node test/glm-decode.js` e `node test/agora.js` usam um arquivo sintético para verificar leitura HDF5, horário, catálogo, orçamento, ausência de dados, interrupção e retorno da conexão. Na conferência com 24 arquivos reais da NOAA, o leitor do navegador e a rotina Python concordaram nos 7.459 sinais admitidos. Essa comparação avalia a leitura dos arquivos, sem aferir a precisão geográfica das detecções.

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
| `domain` | `goes19-americas-v1`. Identifica a regra de distância angular e limites geográficos aplicada pelo coletor e pelo aplicativo |
| `bounds` | Extremos oeste, sul, leste e norte em graus. A envoltória atual é `[-130.2,-50,-31,50]`. Durante a atualização, boletins antigos sem `domain` ficam restritos ao retângulo original `[-75,-35,-33,6]` |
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

## Ensaios com dados reais

Em 19/12/2026, a leitura dos arquivos de 09h00 a 09h10 UTC obteve os 30 boletins. A rotina preservou 6.337 flashes no retângulo original e descartou 429 registros globais pelos controles individuais antes do recorte. O JSON ficou com cerca de 188 kB. Essas quantidades variam conforme a atividade elétrica e a cobertura. O ensaio verificou o transporte e a interpretação dos campos, sem aferir a ocorrência de raios numa estrada.

Na ampliação internacional, a leitura de 19/12/2026 das 10h04 às 10h14 UTC obteve os 30 arquivos em 13,6 segundos antes do ajuste da borda leste. Dos 4.941 sinais no recorte de teste, 325 estavam concentrados no Atlântico aberto, em torno de 21,303° N e 28,682° O. A concentração em um ponto fixo merece investigação mesmo com código individual de qualidade zero. Não foi possível confirmar se era um artefato óptico. Para priorizar trajetos terrestres e poupar tráfego, restringimos o envio até 31° O mantendo Fernando de Noronha. Reaplicando esse corte geográfico à amostra, restam 4.616 flashes, dos quais 407 ficam fora do retângulo original. Os contadores das duas janelas não são diretamente comparáveis, pois os fenômenos meteorológicos também mudaram nesse intervalo.

O ensaio final das 10h06 às 10h16 UTC usou o limite leste de 31° O desde a extração. Foram lidos 30 de 30 arquivos em 12,1 segundos. O JSON de 134 kB continha 4.468 flashes, 392 deles fora da área antiga. O aplicativo aceitou a geometria de todos os pontos. As duas janelas compartilham oito minutos, portanto não devem ser somadas como amostras independentes.
