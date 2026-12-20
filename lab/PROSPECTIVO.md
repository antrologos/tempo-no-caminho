# Piloto privado de chuva horária

Ensaio manual, local e de uso interno não comercial. Serve para verificar se é possível conservar e avaliar previsões **antes** de observar o resultado. Nenhum dado do piloto vai ao aplicativo, ao GitHub ou a um workflow. O ensaio usa apenas os pontos públicos do INMET já cadastrados. Não acessa GPS, conta Google ou API paga.

## Executar

Use Python 3.10+ em Linux, com a pasta pessoal privada fora de repositórios. Confira os [termos do Google DeepMind](https://storage.googleapis.com/weathernext-public/terms-of-use.pdf) e [do Open-Meteo](https://open-meteo.com/en/terms). A captura é opcional e requer elegibilidade e autorização para uso interno. A seção 2(a) dos termos do Google de 3/9/2026 prevê uso interno. Respeite as restrições territoriais e de uso. Exclua os arquivos conforme os termos em caso de encerramento do acesso.

Aponte `--data` para uma cópia atualizada e somente de leitura do diretório de dados do laboratório, com os manifestos, lotes de estações e diários de cota de hoje e ontem em UTC. Execute a partir da raiz do projeto.

```sh
python3 -B -m unittest lab.test_prospective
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

## Atribuição

INMET, observações de estações automáticas. [Open-Meteo](https://open-meteo.com/) e Google DeepMind WeatherNext 3 via Open-Meteo. Os horários foram alinhados e os erros agregados. Para o WeatherNext, dados de uma hora atrás ou mais seguem a [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Dados recentes e futuros estão sujeitos aos termos experimentais.

© 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.
