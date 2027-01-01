# Google Weather API ou WeatherNext 3 para prever chuva?

[Placar](https://github.com/antrologos/tempo-no-caminho/tree/lab-google) · [Execuções](https://github.com/antrologos/tempo-no-caminho/actions/workflows/produtos.yml) · [Código](product_check.py)

## O que o teste responde

Qual dos produtos prontos erra menos o **volume de chuva em 12 horas** nos mesmos cinco pluviômetros? A referência para cada produto é a medição do Cemaden/MCTI. Não treinamos modelos, não misturamos fontes e não ajustamos cortes depois de ver as chuvas. O Google [integrou o WeatherNext 3 à Weather API](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/introducing-weathernext-3/). Medimos o produto entregue ao cliente e a saída isolada do modelo distribuída via Open-Meteo. Eles podem ter informações em comum.

O teste não identifica a melhor previsão por minuto ou por hora, a probabilidade para a viagem inteira, o desempenho no celular ou a segurança de um trajeto. O sistema de avisos dos aplicativos tem regras próprias.

## Como reproduzir

- Painel fixo em [cemaden.csv](cemaden.csv). Petrópolis, Morin (CM3321), Belo Horizonte, Pampulha (CM3064), Santos, Vila Mathias (CM3886), Belém, Pedreira (CM9091) e Camaragibe, Timbi (CM2997). Cada instrumento tem peso igual por turno completo. São cinco pontos de três regiões. Não representam todo o Brasil.
- Inícios diários de 21/12/2026 até 19/01/2027 inclusive, às 07h e às 19h de Brasília. Janelas de 12 horas, incluindo o início e excluindo o fim. Máximo de 300 pares em 60 turnos. O número de tempestades independentes pode ser muito menor.
- Coleta antes de cada turno, no mesmo dia local do início, com antecedência de 20 minutos a 7 horas. As duas consultas devem terminar em menos de 3 minutos no total. A primeira execução elegível reserva o turno em Git. O cron tenta a coleta a partir de 01h13 ou 13h13 de Brasília. A entrega real pode atrasar. Um teste anterior de conexão pede dois dias para conferir os campos da manhã seguinte. Ele descarta os valores e não entra no placar.
- [Weather API](https://developers.google.com/maps/documentation/weather/daily-forecast). Uma página de `forecast/days:lookup` por local, em unidades métricas. Antes das 7h, pedimos dois dias na mesma página (`days=2`, `pageSize=2`), pois o [dia da API começa às 7h locais](https://developers.google.com/maps/documentation/weather/reference/rest/v1/forecast.days/lookup#ForecastDay). Para o turno das 19h, pedimos um dia. O [primeiro turno de 21/12](https://github.com/antrologos/tempo-no-caminho/blob/lab-google/turnos/20261221-10.json) usou um dia antes das 7h e ficou sem pares. Ele permanece excluído. Somente precipitation.qpf.quantity em milímetros do período diurno ou noturno com início e fim idênticos aos do teste.
- [WeatherNext 3](https://open-meteo.com/en/docs/google-weathernext3-api). Uma consulta conjunta ao Open-Meteo para a média do conjunto, por hora e ponto. A previsão da primeira hora tem carimbo no fim da primeira hora. Somamos as doze médias, incluindo zeros. Não somamos probabilidades nem percentis. A célula da grade pode diferir da posição do instrumento.
- [Cemaden](cemaden.py). A série provisória deve ter doze leituras horárias válidas e coincidentes. A conferência começa pelo menos duas horas após o fim do turno para acomodar o atraso dos sensores. Soma das doze medições em mm. Uma lacuna elimina o par para ambas as fontes. Turnos com menos de dois pares ficam fora dos escores. Um erro de rede não se transforma em zero.
- Medida principal por produto = soma dos desvios absolutos dividida pelo número de pares. O viés usa previsão menos observação. O número de vitórias por menor desvio e as contagens de chuva são complementares. O corte de 0,2 mm de **volume total** separa chuva e seco em ambos os produtos e no pluviômetro, com arredondamento de seis casas para evitar resíduos numéricos. A previsão média pode sinalizar pequenos volumes mesmo com baixa probabilidade. Esse corte não define um alerta de perigo.
- Comparar também com a estratégia trivial de sempre dizer seco, que perde todas as chuvas. Dias vizinhos e locais próximos podem compartilhar tempestades. Um placar parcial ou uma vitória por pequena diferença não estabelece superioridade. Nenhum produto é promovido automaticamente.

## Como ler o placar

A cobertura do dia e da noite usa os mesmos turnos que já chegaram à conferência. As chuvas nessa tabela correspondem às medições dos pares pontuados. Uma faixa sem pares tem quantidade de chuvas desconhecida. Compare a cobertura das duas faixas antes de generalizar o erro de um produto.

Desde 24/12/2026, quando há pares nas duas faixas, o placar também separa o erro de volume, os falsos sinais por caso seco e as perdas por caso chuvoso em cada uma. Uma fração sem denominador aparece como traço. O placar geral continua ponderado por par. A antecedência é o intervalo entre o fim da coleta dos dois produtos e o início do turno, em minutos completos. Esse intervalo pode diferir da antecedência de emissão dos fornecedores.

O próximo horário de conferência corresponde ao primeiro turno que já tem previsões em comum e aguarda medição. Se nenhum estiver nessa situação, o placar indica a primeira oportunidade condicionada ao sucesso de uma nova coleta. Uma reserva ou falha não cria uma nova tentativa para aquele turno.

Um turno iniciado sem registro indica uma lacuna de coleta. A disponibilidade dos produtos nesse turno é desconhecida. O placar conta essas lacunas desde o início de cada turno e só inclui os locais no denominador da comparação quando chega a hora de conferência.

A referência de chuva zero usa exatamente os pares pontuados. Seu erro absoluto médio é o total medido nesses pares dividido pelo número de pares, inclusive quando a medição fica abaixo de 0,2 mm. O relatório guarda apenas a soma por turno elegível. Se faltar a soma em algum turno pontuado, o erro da referência fica indisponível. A contagem de perdas continua verificável pelas ocorrências observadas. Essa referência não participa da contagem de vitórias dos dois produtos.

### Como interpretar o excesso e o déficit de chuva

Um produto pode acertar a ocorrência de chuva e subestimar o volume. Também é possível que erros em sentidos opostos produzam um viés próximo de zero. Desde 29/12, o placar exibe as duas partes do erro médio absoluto dos mesmos pares. A decomposição usa somente as somas agregadas que já estavam disponíveis e mantém a pontuação original.

Para cada produto, chamamos de `A` a soma dos erros absolutos e de `B` a soma das diferenças entre previsão e medição. Se `N` for o número de casos pontuados, o excesso médio é `(A + B) / (2 × N)` e o déficit médio é `(A − B) / (2 × N)`. As duas contribuições são positivas ou nulas e usam todos os casos, inclusive os sem erro. O arredondamento ocorre apenas na exibição. Sem pares, o quadro fica ausente.

Por exemplo, se o volume foi superestimado em 4 mm num caso e subestimado em 4 mm em outro, o viés é zero. O erro médio absoluto de 4 mm resulta de 2 mm de excesso e 2 mm de déficit por caso. Isso não indica quantos falsos sinais ocorreram nem permite identificar o erro de um local ou de uma hora específica.

Como as previsões são não negativas, a soma dos déficits não pode superar o total observado no turno. O verificador testa essa condição quando há total arquivado. Também rejeita valores lógicos como erros numéricos. Se houver total medido, cada ocorrência exige pelo menos 0,2 mm. Num turno inteiramente seco, cada leitura de 12 horas pode chegar no máximo a 0,199999 mm após o arredondamento a seis casas. O teste desses limites não atribui valores a totais antigos ausentes. Para reproduzir os controles sem rede, execute `python3 -B -m unittest lab.test_product_report`.

## Auditoria local das lacunas

Use uma cópia de `lab-open-data` com a pasta `data` e uma cópia de `lab-google` com a pasta `turnos`, ambas nas últimas revisões disponíveis até o corte desejado. Para reproduzir o corte de 24/12, use [002d83b](https://github.com/antrologos/tempo-no-caminho/tree/002d83b) e [72e7f91](https://github.com/antrologos/tempo-no-caminho/tree/72e7f91), respectivamente. A partir da raiz do código, execute sem rede ou credenciais.

```sh
python3 -B -m lab.product_gaps ../002d83b ../72e7f91 --corte 2026-12-24T13:51:17Z
python3 -B -m unittest lab.test_product_gaps
```

O verificador conta chuva nas janelas inteiramente excluídas por falta de coleta, coleta falha ou expiração. Usa a última revisão admissível das doze horas por pluviômetro. A chuva de 0,2 mm ou mais é definida pelo total das doze horas. Em separado, conta quantas horas alcançaram 6 mm. Sem doze horas válidas, o caso fica de fora. Se não há casos completos, os campos de chuva ficam nulos.

Os agregados dos turnos parciais não identificam quais locais ficaram de fora. O verificador mantém esses turnos e os que aguardam conferência fora das contagens de chuva. A disponibilidade posterior das medições ajuda a identificar viés de seleção. Não é possível atribuir erros aos produtos sem previsões comparáveis. Nenhuma pontuação é refeita.

Desde 25/12/2026, as conferências vencidas aparecem separadas das falhas de coleta. O placar soma apenas os locais onde os dois produtos responderam nesses turnos. O diagnóstico local `expirados` verifica as medições dos cinco locais do painel, sem identificar em quais deles havia as duas previsões. As contagens anteriores de `dia` e `noite` permanecem limitadas aos turnos sem registro ou com falha de coleta. Nenhum caso expirado volta à pontuação.

Uma expiração exige que o prazo de 23 horas tenha terminado no corte. Para os novos registros, exige também que a execução já tenha constatado o vencimento. O primeiro vencimento, referente à manhã de 24/12, não tinha a hora de constatação. Para esse único caso, o verificador exige a hora de [publicação do registro](https://github.com/antrologos/tempo-no-caminho/commit/fe5dc2b35f231ca2eaa0488c3c5706ec5576e4e0) em 25/12 às 05h50min07s UTC ou um corte posterior.

O placar recusa registros com horário posterior ao corte, turnos pontuados fora da janela permitida ou contagens incompatíveis. Para reconstruir um dia passado, use a revisão histórica do ramo correspondente.

### Quanto da chuva medida ficou fora da comparação?

A partir de 27/12, o diagnóstico local `selecao_v1` lê a mesma revisão pública do Cemaden para os dois grupos. Ele não usa previsões, não reabre turnos e não altera a série original.

- `incluidos` reúne os turnos com cinco pares pontuados. `excluidos` reúne os turnos sem registro, com falha de coleta ou com prazo expirado.
- `casos_sem_classificacao` conta os cinco locais de cada turno parcial, reservado, pendente, sem dados ou com dados insuficientes. Esses turnos ficam fora dos dois grupos. O calendário só inclui turnos que já chegaram ao horário de conferência.
- `casos` conta locais por turno. `completos` exige 12 medições válidas no arquivo público para aquele local. O arquivo pode demorar mais que a conferência original ou trazer revisões. Uma lacuna aqui não apaga um par do placar.
- `soma_mm` soma os acumulados dos casos completos, inclusive valores abaixo de 0,2 mm. A fração `fracao_mm_excluida_nos_completos` divide a soma dos excluídos pela soma dos dois grupos. Fica nula quando um dos grupos não tem casos completos ou quando o total é zero. A fração descreve a amostra dos pluviômetros. Não estima a chuva de uma região nem o desempenho dos produtos nos casos ausentes.

Para reproduzir o corte de 27/12 às 11h35 de Brasília, use [39522f7](https://github.com/antrologos/tempo-no-caminho/tree/39522f799500cdbc9d4296753922498629b6c483) para as medições e [d64a9b7](https://github.com/antrologos/tempo-no-caminho/tree/d64a9b77a8f299ec05c928382c5db32d454fab29) para os turnos.

```sh
python3 -B -m lab.product_gaps ../39522f7 ../d64a9b7 --corte 2026-12-27T14:35:23Z
```

Havia 12 horas válidas em 30 dos 35 casos pontuados e em todos os 25 excluídos. Nesses 55 casos, os acumulados somaram 0,80 mm dentro do placar e 18,55 mm fora dele. Assim, 95,9% da soma ficou fora. Os cinco casos restantes já tinham sido avaliados, mas o último lote público ainda não cobria o fim da noite.

### Em quais regiões as chuvas ficaram fora do placar?

O campo `selecao_regional_v1` detalha a cobertura por macrorregião a partir de 28/12. A mesma auditoria local separa as medições públicas dos pluviômetros por região e aplica as regras de `selecao_v1` em cada grupo. Cada local pertence a uma única região. Nas regiões sem instrumentos, as contagens de casos são zero e os indicadores de chuva são nulos. Nenhum turno parcial é atribuído a locais específicos.

O placar publica erros agregados para o conjunto de locais. O novo diagnóstico permite localizar as lacunas nas medições e na amostra de comparação. Ele não permite atribuir acertos ou erros de um produto a determinada região.

Para reproduzir a primeira semana, use as [medições de efc73d2](https://github.com/antrologos/tempo-no-caminho/tree/efc73d2f5cd5a839a7ef4b3433db889af4c032ca) e os [turnos de 62646d0](https://github.com/antrologos/tempo-no-caminho/tree/62646d082006f47c70c06af0338d50812c6cebae).

```sh
python3 -B -m lab.product_gaps ../efc73d2 ../62646d0 --corte 2026-12-28T14:25:24Z
python3 -B -m unittest lab.test_product_gaps
```

Dos 70 casos com 12 medições completas, o placar incluiu 45. A frequência de chuva pareceu semelhante dentro (7/45) e fora do placar (4/25). Em Belém, único local do painel no Norte, entraram apenas uma das quatro chuvas e 0,20 dos 15,20 mm acumulados. Os cinco turnos ausentes foram diurnos em todos os locais. O recorte ajuda a identificar viés, sem extrapolar o resultado de um pluviômetro para uma região.

### Como comparar dia e noite nas mesmas datas?

O diagnóstico local [dias-completos-v1](product_days.py) usa somente os agregados públicos. O placar principal segue contando todos os pares possíveis. Neste recorte exploratório, `dias_elegiveis` conta as datas em que os dois turnos já alcançaram o horário de conferência. A noite pertence à data de início, às 19h de Brasília. Uma data entra em `dias_completos` somente com os cinco locais pontuados nos dois turnos. A escolha independe da chuva e do erro.

Quando falta uma das duas conferências ou há um turno parcial, a data inteira fica fora das duas tabelas deste diagnóstico. Sem datas completas os resultados ficam nulos. A faixa de antecedência, em minutos inteiros, começa no fim da coleta e termina no início do turno. A hora de emissão original pode ser anterior.

Para reproduzir a análise de 30/12 com a pasta `turnos` da [revisão 9536985](https://github.com/antrologos/tempo-no-caminho/tree/9536985b540523345abe4fc62095e13bd62afd00), execute localmente os dois comandos.

```sh
python3 -B -m lab.product_days ../9536985 --corte 2026-12-30T14:23:11Z
python3 -B -m unittest lab.test_product_report lab.test_product_days
```

Naquele corte, quatro das nove datas tinham os dois turnos completos. A antecedência variou de 181 a 265 minutos de dia e de 239 a 392 à noite. Usar as mesmas datas reduz a diferença de calendário. As condições meteorológicas e as antecedências ainda podem diferir. A análise não estabelece que o horário cause um erro nem seleciona uma fonte por turno.

### Quanto pesa cada data no resultado?

O diagnóstico exploratório `sensibilidade-por-data-v1` recalcula o resultado sem cada data de início, uma de cada vez, no horário de Brasília. Retira juntos todos os locais e turnos daquela data. O campo `todos_os_pares` inclui turnos parciais pontuados, com o mesmo peso por par do placar. Em `dias_completos` entram só datas com dez pares. Ambos mostram o resultado integral e todas as omissões possíveis quando há pelo menos duas datas. A referência de volume sempre zero só aparece se houver totais medidos para todos os turnos daquele recorte.

Para repetir o corte de 31/12, use os [turnos de 970496c](https://github.com/antrologos/tempo-no-caminho/tree/970496cf45815eb8edb08849bed783826b019b2c) e os [dados públicos de cfc6092](https://github.com/antrologos/tempo-no-caminho/tree/cfc6092f09f6746c9932ffb1df1ff4baae088f59) em diretórios separados. Os comandos usam apenas arquivos locais.

```sh
python3 -B -m lab.product_days ../970496c --sensibilidade --corte 2026-12-31T14:21:12Z
python3 -B -m lab.product_gaps ../cfc6092 ../970496c --corte 2026-12-31T14:21:12Z
python3 -B -m unittest lab.test_product_days lab.test_product_check lab.test_product_report lab.test_product_gaps
```

O erro absoluto médio do Google Weather ficou 0,072 mm abaixo do WeatherNext 3 nos 75 pares. A diferença variou de 0,003 a 0,121 mm nas dez omissões. Sem 27/12, as duas fontes perderam três chuvas. O placar conserva 27/12 e as demais datas. Esse diagnóstico mede a influência das observações disponíveis. Ele não fornece intervalo de confiança nem resolve as lacunas de cobertura. Uma tempestade pode atravessar datas.

O validador confere se os totais medidos e o viés de cada fonte são compatíveis com as respectivas contagens de chuva. Após o arredondamento a seis casas, cada falso sinal exige pelo menos um passo de excesso e cada perda, um passo de déficit. Essa última verificação também se aplica aos registros antigos sem total medido. O relatório permanece agregado.

### As fontes erraram nos mesmos casos?

A análise local `coincidencias-v1` usa só os agregados de turnos já pontuados. Os falsos sinais têm como denominador os pares secos e as perdas, os pares com chuva. Sem casos no denominador, o campo é nulo. Os limites de `em_comum` são contagens conservadoras. Não identificam os locais nem representam um intervalo de confiança.

Em cada turno, se ocorreram `a` erros de uma fonte e `b` da outra em `n` casos do mesmo tipo, entre `max(0, a + b − n)` e `min(a, b)` erros podem coincidir. Somamos os limites por turno para impedir coincidências entre horários distintos.

Quando a soma medida dos pares é exatamente zero, todos os acumulados medidos são zero na precisão do teste. Se apenas uma fonte deu falso sinal em um par, a outra teve erro absoluto menor. Assim, a quantidade de falsos exclusivos de cada fonte não pode ultrapassar o número de vitórias da outra por menor erro. Esse limite adicional não vale para uma soma positiva, mesmo que só haja traços de chuva, nem para arquivos sem total medido.

Para repetir com os [turnos de 929d249](https://github.com/antrologos/tempo-no-caminho/tree/929d2496f36f3bbec7ef7a27a15a2dc9968a9ccc), execute na raiz do código.

```sh
python3 -B -m lab.product_days ../929d249 --coincidencias --corte 2027-01-01T14:24:25Z
python3 -B -m unittest lab.test_product_days
```

Em 31/12, última data com os dez pares, cada fonte deu cinco falsos sinais. Entre três e cinco coincidiram. Nos 85 pares acumulados, houve entre 11 e 22 falsos em comum nos 72 casos secos e entre duas e três perdas em comum nas 13 chuvas. As margens publicadas não informam o número exato.

## Limites e proteção

### Conferência a partir das medições publicadas

Os turnos diurnos de 24 e 25/12 expiraram. Nos dois casos, a rotina de [medições](../.github/workflows/medicoes.yml) publicou um lote do Cemaden dentro do prazo, com as doze horas nos cinco locais. É possível verificar as leituras nos lotes de [25/12 às 01h UTC](https://github.com/antrologos/tempo-no-caminho/blob/b4631ae/data/2026/12/25/cemaden-01.json) e [26/12 às 03h UTC](https://github.com/antrologos/tempo-no-caminho/blob/2d84abc/data/2026/12/26/cemaden-03.json). Os dois turnos continuam excluídos. Nenhuma previsão vencida é recuperada.

Desde 26/12, a publicação de um novo lote regular do Cemaden pode chamar o [mesmo verificador](../.github/workflows/produtos.yml) para um turno pendente dentro do prazo. Os oito horários diários continuam iguais. Um lote elegível pode gerar uma execução auxiliar de até nove minutos. Ela disputa a mesma fila da rotina principal e relê o estado da reserva antes de prosseguir. O GitHub pode atrasar ambas. A chamada auxiliar não reserva turnos, não consulta provedores e não prorroga o prazo.

O verificador usa um único lote do commit publicado pela rotina. Confere a assinatura do arquivo, painel, estação, posição, carimbos e qualidade. Os dois caminhos usam a mesma soma de doze horas completas. O lote auxiliar precisa fornecer ao menos dois locais com medição e as duas previsões para fechar a comparação. Caso contrário, o turno continua disponível à rotina normal enquanto válido. O campo `cemaden_sha256` identifica o lote público usado nessa conferência. Revisões posteriores dos sensores podem divergir e não substituem os resultados já apurados.

### Prazos e consultas

Se o GitHub falhar ao baixar o pacote de um turno, o fluxo apaga o arquivo parcial. Enquanto houver tempo, o turno continua pendente para a próxima execução normal. O prazo não se estende. Se nenhuma execução conseguir recuperar o pacote a tempo, o turno expira. Um pacote recuperado com conteúdo inválido continua fora do placar. Uma falha de transferência não autoriza nova consulta aos produtos.

Em 23/12/2026, depois de duas manhãs sem execução na janela de coleta, os disparos de reserva de 09h13 e 21h13 UTC passaram para 05h43 e 17h43 UTC. Os outros seis horários permanecem iguais. A última oportunidade programada passa a ter 2h27 de margem até o limite de consulta, em vez de 27 minutos. A entrega pelo GitHub pode atrasar ou faltar. A primeira tentativa elegível continua valendo para os dois produtos. Mantivemos os mesmos limites de antecedência, datas, locais e critérios. A conferência de cada turno usa o horário real da consulta para calcular o vencimento.

A distribuição das antecedências reais pode mudar. Para avaliar esse efeito, compare os horários de início e de consulta registrados por turno antes e depois da mudança. O fluxo também confere mudanças de calendário quando não há trabalho de coleta. Uma atualização que só alteraria a hora impressa no relatório não gera publicação.

Na virada de 24 para 25/12, nenhuma execução começou dentro do prazo do turno diurno de 24/12. Em 25/12 redistribuímos os mesmos oito horários UTC. Às 00h13 e 01h23 há duas oportunidades de conferência até para a janela mínima de duas horas. Às 04h13 e 06h43 há duas oportunidades nominais de reserva em vez de três. Os quatro horários se repetem 12 horas depois. O último horário de reserva tem 2h57 de margem. O GitHub pode omitir ou atrasar mais de uma execução. A rotina continua a decidir pela hora real, inclusive quando um disparo atrasado chega na janela de reserva. Essa redistribuição pode mudar a antecedência e a cobertura, sem aumentar o limite de consultas ou o prazo de uso dos dados.

Só a primeira tentativa de uma execução agendada pode reservar um turno e consultar as previsões. Uma execução manual, uma repetição ou uma publicação do próprio fluxo pode conferir turnos já coletados com os dados do Cemaden, sem fazer novas consultas aos produtos. A conferência é permitida a partir de 14 horas após o início do turno e deve terminar antes de completar 23 horas desde o início da coleta. Se esse prazo já venceu, o fluxo registra a expiração sem baixar o pacote. Os horários previstos e as regras de pontuação permanecem iguais.

O teste usa somente o segredo do Actions LAB_GOOGLE_WEATHER_KEY. O código limita as consultas a cinco por turno, até dez por dia de coleta mais uma checagem única de até cinco. Não há nova tentativa faturável de uma reserva, mesmo com falha. Uma interrupção pode deixar uma reserva sem contagem final. A cota de faturamento é compartilhada com outros usos. LAB_GOOGLE_DISABLED=true suspende o ensaio. A coleta de previsões se encerra após 30 dias.

Usamos só os valores do dia do início do turno e uma janela operacional de no máximo 23 horas após a captura. O pacote temporário é cifrado, com autenticação por turno, fora do Git, e expira no Actions em um dia. As respostas brutas não são gravadas. A branch lab-google só contém horários, disponibilidade e resultados agregados. Com a previsão horária da Weather API, o prazo de cache de uma hora termina antes de uma hora futura completa ser medida e publicada. Por isso usamos o período diurno ou noturno fornecido pela API.

## Decisão sobre uma próxima série

Antes de 19/01/2027, avaliar se a cobertura diurna e noturna, a distribuição das antecedências e a quantidade de chuvas independentes permitem interpretar a série. Se a amostra continuar concentrada, o resultado fica limitado aos períodos e locais observados. Um sucessor precisaria de identificação e datas próprias, com mínimos de dias e de eventos por turno, representação regional e análise de incerteza por blocos de tempo definidos antes das novas observações. Essa proposta não inicia outra coleta, não estende a série atual e não modifica a confirmação reservada.

Em 30/12, a cobertura desigual e as faixas diferentes de antecedência justificam preparar um sucessor. Para testar diferenças entre turnos, a proposta é manter o mesmo painel em ambos e buscar antecedências comparáveis. A análise deve contar quantos dias têm os dois turnos completos e mostrar também o resultado com todos os pares disponíveis. Definir antes do início o tamanho da amostra a partir da diferença de interesse e da dependência entre dias, com limites de custo e retenção verificados. Se faltarem eventos independentes, o resultado permanece descritivo.

Para a próxima série, decidir previamente como avaliar o volume e a ocorrência. Com muitos turnos secos, o erro absoluto médio pode favorecer uma previsão sempre seca. Se o objetivo incluir a média do volume, considerar também o erro quadrático médio, sensível às chuvas intensas. Seu cálculo exigiria agregar os quadrados dos erros durante a conferência. Os totais desta série não permitem recuperá-los. Para conhecer as coincidências exatas, prever contagens conjuntas de erros na conferência, separando os casos secos dos chuvosos e respeitando os limites de publicação e retenção. Nenhuma dessas propostas altera o ensaio vigente.

[Condições do Google Maps Platform, seção 3.2.4](https://cloud.google.com/maps-platform/terms) · [Restrições e retenção, seção 22](https://cloud.google.com/maps-platform/terms/maps-service-terms) · [Protocolo de coleta](product_rain.py) · [Agenda e verificações](../.github/workflows/produtos.yml)

A reprodução prospectiva usa o painel, os parâmetros, os carimbos e os critérios indicados. Consultas refeitas depois podem retornar previsões revisadas. Para conferir o cálculo com dados sintéticos sem chave, instale lab/requirements.txt e execute `python3 -m unittest lab.test_product_check lab.test_product_rain lab.test_product_report lab.test_product_gaps`.

Includes data from Google Maps. Cemaden/MCTI. Google DeepMind WeatherNext 3 via [Open-Meteo](https://open-meteo.com/). © 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.
