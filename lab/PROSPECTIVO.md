# Piloto privado de chuva horária

Ensaio manual, local e de uso interno não comercial. Serve para verificar se é possível conservar e avaliar previsões **antes** de observar o resultado. Nenhum dado do piloto vai ao aplicativo, ao GitHub ou a um workflow. O ensaio usa apenas os pontos públicos do INMET já cadastrados. O relatório padrão não acessa GPS, conta Google ou API paga. Há uma comparação diária opcional sujeita a cobrança pelo Google, desativada por padrão.

## Executar

Use Python 3.10+ em Linux, com a pasta pessoal privada fora de repositórios. Confira os [termos do Google DeepMind](https://storage.googleapis.com/weathernext-public/terms-of-use.pdf) e [do Open-Meteo](https://open-meteo.com/en/terms). A captura é opcional e requer elegibilidade e autorização para uso interno. A seção 2(a) dos termos do Google de 3/9/2026 prevê uso interno. Respeite as restrições territoriais e de uso. Exclua os arquivos conforme os termos em caso de encerramento do acesso.

Aponte `--data` para uma cópia atualizada e somente de leitura do diretório de dados do laboratório, com os manifestos, lotes de estações e diários de cota de hoje e ontem em UTC. Execute a partir da raiz do projeto.

```sh
python3 -B -m unittest lab.test_prospective lab.test_comparison
python3 -B -m lab.prospective freeze --data /caminho/externo/data
```

O primeiro comando só usa dados simulados. O segundo reserva **uma tentativa** em `~/.tempo-no-caminho-piloto/` (0700, arquivos 0600). A reserva permanece mesmo se houver falha de rede. Não compartilhe, sincronize ou versione essa pasta. A proteção depende do usuário e das permissões do sistema operacional. O resumo SHA-256 detecta alteração acidental, sem comprovar externamente a data de gravação.

A reserva estima 55 unidades para dois pedidos em lote. Antes de acessar a rede, o piloto verifica os limites locais de 500 por minuto, 4.700 por hora e 9.000 em 24 horas e reserva uma rodada nacional completa no orçamento diário. Recusa diário com último registro de mais de seis horas. A cópia local não reflete o consumo simultâneo por outros processos. Evite coletas simultâneas e cópias defasadas. A reserva privada não é enviada ao diário do laboratório.

Depois, atualize a cópia das observações e execute quantas vezes quiser, sem novas consultas à API.

```sh
python3 -B -m lab.prospective report --data /caminho/externo/data
```

## Desenho e interpretação

- Seleciona até uma estação INMET por região brasileira pela maior quantidade de horas com chuva válida nas 24 h anteriores. Zero medido é válido. Empates seguem o identificador em ordem crescente. Regiões sem dados válidos ficam de fora. A escolha independe da quantidade de chuva.
- Consulta no Open-Meteo o mesmo `google_weathernext3_ensemble_mean` do Tempo no Ponto e `best_match`, com recebimentos separados por no máximo cinco minutos. A hora UTC fornecida é o **fim** do acúmulo em mm. O piloto tenta congelar as próximas 24 horas completas e exige gravação dos dois modelos antes do início de cada intervalo.
- Descarta lacunas, unidades divergentes, células distantes e percentis incompletos ou invertidos. A comparação usa apenas pares na mesma estação e no mesmo intervalo, com observação direta válida do INMET. A retransmissão pelo arquivo histórico fica de fora. Só libera a comparação uma hora após o fim. O relatório separa pares pendentes, observações ausentes e pares avaliados.
- A partir de dois pares, mostra o erro absoluto médio (MAE em mm) da média do WeatherNext 3 e do valor de `best_match`. Para os percentis 10, 25, 50, 75 e 90 mostra a perda quantílica média (*pinball*, menor é melhor) e a fração de observações entre P10 e P90 inclusive. Chuva com muitos zeros pode inflar essa cobertura. Não estima chance de chuva a partir desses percentis.
- Cinco pontos e um dia servem para testar o procedimento. Os resultados não estabelecem superioridade de um modelo, desempenho regional ou pesos para combinação. Não use este piloto para orientar viagens ou emitir avisos.

## Comparação com o modo aberto do Tempo no Caminho

Use o acervo atualizado com as pastas irmãs `data` e `benchmarks` do ramo `lab-open-data`. O comando abaixo lê somente arquivos locais. Execute no computador que fez a captura.

```sh
python3 -B -m lab.comparison report --data /caminho/externo/data
```

O relatório reúne a média e a mediana P50 do WeatherNext 3, o `best_match` e a mediana dos quatro modelos detalhados do modo aberto, calculada pelo código do aplicativo. Usa o mesmo ponto do INMET, a mesma hora inteira e apenas uma fotografia operacional, selecionada pela proximidade temporal ao piloto antes de verificar as observações. Exige que as coletas e os cálculos tenham ocorrido em até 15 minutos entre si e antes do começo de cada hora. Os modelos podem ter horários de inicialização diferentes. O ensaio compara a informação disponível ao usuário na ocasião.

- `pilot_hours` e `matched_forecasts` indicam quantas passagens foram congeladas e quantas coincidem com uma previsão completa do modo aberto. `no_matching_app` conta as excluídas. A ausência de uma fotografia não dispara reconstrução. Séries históricas do WeatherNext ficam fora deste ensaio.
- `pending` conta horas em andamento ou encerradas há menos de uma hora. `missing_inmet` indica medição direta indisponível no corte. `verified` conta as horas por ponto efetivamente avaliadas e `unique_hours` conta os horários distintos.
- A comparação mostra erro absoluto médio e viés em mm na mesma amostra. Para 0,2 e 6 mm, `below_when_wet` indica previsão de volume abaixo do limiar quando o instrumento mediu ao menos esse valor. `above_when_dry` indica o inverso. Esses contadores são de volumes, sem converter quantidades em probabilidades ou aplicar as regras de aviso do aplicativo.
- Nenhum resultado escolhe pesos, ativa calibração ou gera classificação automática. A população é pequena e privilegia instrumentos disponíveis. Horas e regiões vizinhas podem compartilhar eventos meteorológicos.

## Comparação opcional com a Weather API do Google

Os [termos específicos do Google Maps Platform, seção 22](https://cloud.google.com/maps-platform/terms/maps-service-terms) limitam a uma hora o cache de previsões horárias. Até o acumulado da primeira hora futura completa e a medição correspondente chegarem, esse prazo já passou. Por isso o piloto exclui previsões horárias do produto Google Weather. O WeatherNext 3 obtido via Open-Meteo é um produto diferente.

Para comparar as três fontes com uma medição real, o modo opcional usa [previsões diárias](https://developers.google.com/maps/documentation/weather/reference/rest/v1/forecast.days/lookup), com prazo de cache de 24 horas, e escolhe um bloco inteiro de 12 horas do produto diário. Usa apenas o volume em milímetros do início ao fim do período local, das 7h às 19h ou das 19h às 7h. O horário retornado precisa coincidir exatamente. O teste verifica a soma do volume previsto e medido nesse bloco. Não informa em qual hora choveu, nem permite avaliar o aviso de chuva forte em uma hora. A soma das medianas horárias do modo aberto é uma referência de volume e pode diferir da mediana do total.

### Preparação e verificação sem cobrança pelo Google

1. Após uma rodada nacional recente, atualize os dados e as fotografias. Antes de iniciar outra captura, confira a cota e os termos indicados acima. A captura inicial continua disponível sem alterações. Para uma rodada adicional, acrescente `--round AAAA-MM-DD` ao fim de cada comando, inclusive `freeze`, usando a data UTC da coleta. Isso cria uma pasta privada por data, com no máximo uma tentativa em qualquer período de 24 horas, inclusive se a anterior falhou. O horário da captura e o da fotografia do aplicativo precisam caber na janela comum de 15 minutos.
2. Execute a simulação abaixo logo após a captura. Ela dispensa a chave e não faz requisições. Com menos de duas estações aptas ou janela vencida, a comparação permanece bloqueada. O campo `planned_requests` indica o máximo de consultas que o plano prevê.

```sh
python3 -B -m lab.comparison plan --data /caminho/externo/data
```

### Execução privada somente se o uso e a cobrança estiverem autorizados

O modo `daypart` pode gerar até cinco cobranças por execução. Confira antes os [preços e cotas](https://developers.google.com/maps/documentation/weather/usage-and-billing), os termos de uso, as exigências de atribuição e as restrições da sua conta. O comando solicita a chave em terminal interativo. Use uma chave apropriada para execução local e restrita à Weather API. Preserve as restrições da chave de navegador do aplicativo. Nunca inclua chaves na linha de comando, nos relatórios ou em arquivos do projeto.

```sh
python3 -B -m lab.comparison daypart --data /caminho/externo/data --allow-billable
```

A execução mantém os volumes do Google somente na memória do processo. Mantenha o computador ativo e atualize o acervo local de observações antes do horário informado pelo programa. A comparação ocorre três horas após o término do último bloco, com margem de pelo menos uma hora antes do prazo de 24 horas. Se o prazo interno passar, a comparação é abandonada. Uma hora sem medição direta exclui o bloco inteiro. Os erros agregados só aparecem com ao menos dois blocos verificados. O comando não publica resultados nem grava os dados do Google. Consulte a [seção 3.2.4 dos termos gerais](https://cloud.google.com/maps-platform/terms) antes de divulgar qualquer avaliação do serviço.

## Atribuição

INMET, observações de estações automáticas. [Open-Meteo](https://open-meteo.com/) e Google DeepMind WeatherNext 3 via Open-Meteo. Os horários foram alinhados e os erros agregados. Para o WeatherNext, dados de uma hora atrás ou mais seguem a [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Dados recentes e futuros estão sujeitos aos termos experimentais.

© 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.
