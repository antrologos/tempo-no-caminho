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

O próximo horário de conferência corresponde ao primeiro turno que já tem previsões em comum e aguarda medição. Se nenhum estiver nessa situação, o placar indica a primeira oportunidade condicionada ao sucesso de uma nova coleta. Uma reserva ou falha não cria uma nova tentativa para aquele turno.

Um turno iniciado sem registro indica uma lacuna de coleta. A disponibilidade dos produtos nesse turno é desconhecida. O placar conta essas lacunas desde o início de cada turno e só inclui os locais no denominador da comparação quando chega a hora de conferência.

A referência de chuva zero usa exatamente os pares pontuados. Seu erro absoluto médio é o total medido nesses pares dividido pelo número de pares, inclusive quando a medição fica abaixo de 0,2 mm. O relatório guarda apenas a soma por turno elegível. Se faltar a soma em algum turno pontuado, o erro da referência fica indisponível. A contagem de perdas continua verificável pelas ocorrências observadas. Essa referência não participa da contagem de vitórias dos dois produtos.

## Limites e proteção

Em 23/12/2026, depois de duas manhãs sem execução na janela de coleta, os disparos de reserva de 09h13 e 21h13 UTC passaram para 05h43 e 17h43 UTC. Os outros seis horários permanecem iguais. A última oportunidade programada passa a ter 2h27 de margem até o limite de consulta, em vez de 27 minutos. A entrega pelo GitHub pode atrasar ou faltar. A primeira tentativa elegível continua valendo para os dois produtos. Mantivemos os mesmos limites de antecedência, datas, locais e critérios. A conferência de cada turno usa o horário real da consulta para calcular o vencimento.

A distribuição das antecedências reais pode mudar. Para avaliar esse efeito, compare os horários de início e de consulta registrados por turno antes e depois da mudança. O fluxo também confere mudanças de calendário quando não há trabalho de coleta. Uma atualização que só alteraria a hora impressa no relatório não gera publicação.

Só a primeira tentativa de uma execução agendada pode reservar um turno e consultar as previsões. Uma execução manual, uma repetição ou uma publicação do próprio fluxo pode conferir turnos já coletados com os dados do Cemaden, sem fazer novas consultas aos produtos. A conferência é permitida a partir de 14 horas após o início do turno e deve terminar antes de completar 23 horas desde o início da coleta. Se esse prazo já venceu, o fluxo registra a expiração sem baixar o pacote. Os horários previstos e as regras de pontuação permanecem iguais.

O teste usa somente o segredo do Actions LAB_GOOGLE_WEATHER_KEY. O código limita as consultas a cinco por turno, até dez por dia de coleta mais uma checagem única de até cinco. Não há nova tentativa faturável de uma reserva, mesmo com falha. Uma interrupção pode deixar uma reserva sem contagem final. A cota de faturamento é compartilhada com outros usos. LAB_GOOGLE_DISABLED=true suspende o ensaio. A coleta de previsões se encerra após 30 dias.

Usamos só os valores do dia do início do turno e uma janela operacional de no máximo 23 horas após a captura. O pacote temporário é cifrado, com autenticação por turno, fora do Git, e expira no Actions em um dia. As respostas brutas não são gravadas. A branch lab-google só contém horários, disponibilidade e resultados agregados. Com a previsão horária da Weather API, o prazo de cache de uma hora termina antes de uma hora futura completa ser medida e publicada. Por isso usamos o período diurno ou noturno fornecido pela API.

[Condições do Google Maps Platform, seção 3.2.4](https://cloud.google.com/maps-platform/terms) · [Restrições e retenção, seção 22](https://cloud.google.com/maps-platform/terms/maps-service-terms) · [Protocolo de coleta](product_rain.py) · [Agenda e verificações](../.github/workflows/produtos.yml)

A reprodução prospectiva usa o painel, os parâmetros, os carimbos e os critérios indicados. Consultas refeitas depois podem retornar previsões revisadas. Para conferir o cálculo com dados sintéticos sem chave, instale lab/requirements.txt e execute `python3 -m unittest lab.test_product_check lab.test_product_rain lab.test_product_report`.

Includes data from Google Maps. Cemaden/MCTI. Google DeepMind WeatherNext 3 via [Open-Meteo](https://open-meteo.com/). © 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.
