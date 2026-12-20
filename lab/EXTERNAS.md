# Google Weather e WeatherNext 3 no laboratório

[Placar atualizado](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/external.md) · [Dados agregados](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/external.json) · [Execuções](https://github.com/antrologos/tempo-no-caminho/actions/workflows/laboratorio.yml)

Em cada execução do laboratório, os dois serviços aparecem no resumo dos relatórios. A tabela distingue os seguintes testes.

| Teste | O que se verifica | Referência |
|---|---|---|
| Google Weather por minuto | Havia precipitação no aeroporto no horário nominal do boletim? | METAR da NOAA/AWC |
| WeatherNext 3 consultado antecipadamente | Qual volume o modelo forneceu antes da hora, nos blocos que pudemos confirmar? | Medições horárias das estações |
| WeatherNext 3 retrospectivo | O volume disponível no arquivo posterior é próximo da medição? | Mesmas estações e horas do Caminho e do Ponto abertos |

Uma chuva breve pode ter parado quando saiu o boletim. Um acumulado de 0,2 mm durante uma hora pode significar garoa ou uma pancada muito curta. Cada pergunta exige uma medição diferente. O laboratório não soma os três resultados nem mistura os sinais do teste com notificações de usuários. Nenhum desses dados alimenta o treinamento, a validação ou a escolha automática de modelos de inteligência artificial.

## Arquivo de previsões por rodada

O [estudo retrospectivo](retrospective/RESULTADOS.md) usa um arquivo público independente de WeatherNext 3 em dynamical.org, com ciclo de origem conhecido. Os dados históricos seguem a licença da fonte. A [leitura direta das estatísticas no Google Cloud](direct/ESTATISTICAS.md) é opcional. Nenhum dos dois exige a chave da Weather API.

A [seção 3.2.3(c)(vii)](https://cloud.google.com/maps-platform/terms) restringe o uso de conteúdo do Google Maps para melhorar, treinar, testar ou validar modelos de aprendizado de máquina. A [seção 22](https://cloud.google.com/maps-platform/terms/maps-service-terms) também restringe a retenção e a reprodução de um serviço climático, inclusive em apps dedicados ao tempo. O conteúdo da Weather API fica fora dos experimentos de calibração. Para guardar previsões emitidas ou ampliar o uso em aplicativos, [consulte o Google](https://cloud.google.com/contact-maps) sobre um acordo escrito que cubra finalidade, retenção, publicação de métricas e uso em modelos.

## Ativação do Google Weather

A chave de navegador pertence ao perfil que a cadastrou. O servidor não lê o celular. Para participar da avaliação, o responsável pelo projeto deve autorizar as consultas e configurar **uma chave dedicada ao laboratório**. O cadastro do segredo indicado abaixo ativa o teste nas próximas rodadas. Sem o segredo o custo de chamadas ao Google é zero.

1. No [Google Cloud](https://console.cloud.google.com/apis/credentials), escolha o projeto do laboratório, verifique faturamento e habilite apenas a [Weather API](https://console.cloud.google.com/apis/library/weather.googleapis.com) para a nova chave. Mantenha as restrições da chave dos aplicativos. Uma chave limitada aos endereços dos sites não funciona no servidor.
2. Aplique as [restrições de API e de aplicativo compatíveis](https://developers.google.com/maps/api-security-best-practices). Os executores públicos do GitHub não têm IP de saída fixo. Para restringir por IP, use um executor controlado com saída fixa. Confira [preços e cotas](https://developers.google.com/maps/documentation/weather/usage-and-billing) antes de habilitar o teste. A franquia pode ser compartilhada com outros usos. O limite do código não é uma garantia de gratuidade.
3. Em [New repository secret](https://github.com/antrologos/tempo-no-caminho/settings/secrets/actions/new), use o nome `LAB_GOOGLE_WEATHER_KEY`. Cole a chave em **Secret** e salve. Nunca coloque a chave no código, em variáveis públicas, relatórios, capturas ou mensagens.
4. Consulte o [placar](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/external.md) após a próxima execução automática ou execute **Laboratório meteorológico** em **Actions** na main. Uma reserva pendente, uma falha de API e um resultado verificado são estados diferentes. Para suspender, remova o segredo ou defina a variável `LAB_GOOGLE_DISABLED=true`. Uma mudança de configuração só afeta novas execuções. Revogue a chave no Google se necessário.

### Como funciona a verificação de minutos

Usamos [forecast/minutes:lookup](https://developers.google.com/maps/documentation/weather/minute-forecast). O painel em [google_minutes.py](google_minutes.py) é fixo. SBEG, SBRF, SBBR, SBGL e SBCT representam cinco aeroportos, um por macrorregião. As coordenadas estão em [points.csv](points.csv). Não há dados de pessoas ou de viagens. O resultado não permite inferir o desempenho médio de todo o Brasil, do Google Clima em um telefone ou dos volumes da API horária.

- A execução reserva no ramo de dados até uma rodada por faixa UTC de seis horas do horário avaliado. Cada rodada permite uma página por aeroporto, sem repetição. São até 20 requisições por dia de horários avaliados. O programa grava a reserva antes de consultar. Falhas e novas execuções mantêm a reserva. Se a execução for interrompida entre a reserva e o resultado, o contador público de chamadas pode ficar abaixo do uso faturado.
- O alvo é a primeira hora cheia UTC estritamente posterior a 23 minutos da reserva. A consulta começa 32 minutos antes do alvo ou depois, se a execução estiver atrasada. A previsão fecha no mínimo 20 minutos antes dele. O verificador recebe um segmento único que contenha o instante, com início incluso e fim exclusivo. RAIN, HAIL e SNOW indicam precipitação, NONE coerente indica ausência. Falta de cobertura, resposta inconclusiva e sobreposição ficam sem valor. Este teste avalia o tipo categórico, sem transformar a probabilidade de um segmento em probabilidade horária.
- À hora nominal mais 12 minutos, solicitamos à [NOAA](https://aviationweather.gov/data/api/) as últimas duas horas dos cinco aeroportos. [metar_now.py](metar_now.py) exige o METAR da hora exata, identificação, posição, controle de qualidade, recebimento a partir de 15 minutos antes do alvo e texto coerente. Isso deixa ao menos cinco minutos entre a previsão e a primeira recepção elegível. O instante real da observação pode diferir do nominal. Fenômenos só nas proximidades, boletins ausentes ou ambíguos não servem como tempo seco.
- Só divulgamos a matriz de acertos e erros de rodadas com ao menos dois pares. O placar acumula até 30 dias de alvos e mostra a disponibilidade. A reserva e as contagens podem ser auditadas em [experiments/google-minutes-v1](https://github.com/antrologos/tempo-no-caminho/tree/lab-open-data/experiments/google-minutes-v1) depois de ativadas. O campo run identifica execução e tentativa do GitHub, permitindo localizar a revisão do código. O protocolo é reproduzível em novas janelas. A API não reconstitui a previsão de minuto antiga para uma repetição exata.

O conteúdo do Google fica somente na memória do processo. A comparação expira em 55 minutos pelo relógio de parede ou pelo monotônico. O processo termina depois de agregar, sem exportar resposta, chave ou classificação individual. A espera pelo boletim só ocorre com a consulta ativada e pode prolongar a execução do Actions. A publicação dos dados das demais fontes ocorre antes da espera.

### Disponibilidade em 15, 30, 60 e 120 minutos

Para cada aeroporto, o relógio começa quando recebemos a resposta. Na mesma página verificamos se existe um único segmento válido em cada um dos quatro instantes futuros. Por exemplo, uma resposta recebida às 14h28min10s UTC tem como primeiro alvo 14h43min10s UTC. Vale o início do segmento e fica de fora o instante final. Um segmento seco e um com precipitação contam da mesma forma. Uma lacuna, uma sobreposição ou uma categoria incoerente deixa o instante sem cobertura. Não há novas consultas, páginas adicionais ou espera por esses horizontes.

O relatório divide o número de segmentos válidos por horizonte pelo total de tentativas das rodadas que já medem disponibilidade, inclusive falhas de consulta. As rodadas antigas continuam no placar METAR. Uma rodada sem boletim ainda pode informar cobertura. **Disponibilidade não mede acerto meteorológico.** A única comparação com a observação continua sendo a da hora nominal do METAR.

Em `external.json`, `google_weather.availability.requests` é o denominador e `valid` contém os quatro totais por horizonte em minutos. `failures` soma apenas as categorias observadas, como HTTP 400, 401, 403, 404, 429, outros 4xx, 5xx, outros códigos HTTP, rede, configuração, resposta inválida ou fora da janela. Uma página válida pode não cobrir todos os horizontes. Nenhum diagnóstico contém o endereço da consulta, cabeçalhos, corpo da resposta, mensagens de erro, previsão ou identificação de aeroporto.

Os [termos específicos, seção 22](https://cloud.google.com/maps-platform/terms/maps-service-terms) limitam a uma hora o cache de valores de minuto e de previsão horária. Se consultarmos a previsão antes do início de uma hora completa, o prazo termina antes de podermos medir a hora inteira. O histórico de condições passadas não recupera previsões antigas. A avaliação horária integral requer condições de uso que permitam essa retenção. Há um [ensaio diário privado](PROSPECTIVO.md) distinto, sem ativação automática. Observe [os termos gerais, inclusive a seção 3.2.4](https://cloud.google.com/maps-platform/terms) e as [regras de atribuição](https://developers.google.com/maps/documentation/weather/policies). Includes data from Google Maps.

## Como verificamos WeatherNext 3

O [Open-Meteo](https://open-meteo.com/en/docs/ensemble-api) fornece o resumo `google_weathernext3_ensemble_mean`. O painel tem 50 pontos do INMET e 40 do Cemaden. Na rodada nacional normal, o coletor inclui as próximas horas nas mesmas consultas do histórico. Não há requisições adicionais para esse registro regular. As janelas de seis horas podem sofrer atrasos. As linhas gravadas no arquivo meteorológico continuam limitadas a dados com pelo menos uma hora de atraso.

Para cada uma das próximas seis horas completas, calculamos uma assinatura SHA-256 do bloco de dez posições, coordenadas de grade, horário, modelo e oito valores por local, sem publicar valores futuros. O bloco fica sem recibo se incompleto ou tardio. A consulta inaugural de dez locais em [1731fdc](https://github.com/antrologos/tempo-no-caminho/commit/1731fdc) usou uma chamada adicional em 20/12/2026 e debitou dez unidades estimadas. As alterações da série são verificadas em [wn_commit.py](wn_commit.py) e [wn_verified.py](wn_verified.py).

1. Selecionamos a última tentativa antecipada do bloco, sem olhar as observações. Verificamos a hora de fechamento da coleta. O relógio do coletor não certifica o instante de publicação pelo fornecedor.
2. Depois de uma hora do fim do intervalo, procuramos o primeiro retorno histórico elegível. A assinatura de todo o bloco precisa coincidir. Mudanças, lacunas e ausência de histórico são contabilizadas separadamente. Não se tenta outro retorno para obter um resultado favorável.
3. Para o bloco confirmado, usamos a última fotografia do mesmo painel com decisão a até 30 minutos do registro e processamento antes da hora avaliada. A precipitação em mm é acumulada nos 60 minutos anteriores ao horário de fim. Exigimos volume medido elegível e previsões comparáveis. Calculamos o erro absoluto médio, os falsos sinais e as perdas nos limiares de 0,2 e 6 mm. As versões, os critérios de cobertura e a seleção dos instrumentos podem afetar os resultados.
4. **A amostra confirmada pode favorecer situações meteorológicas estáveis.** Qualquer mudança em um dos 80 valores pode eliminar todo o bloco. As taxas de confirmação e os eventos nas horas excluídas ajudam a diagnosticar o viés. O [piloto privado](PROSPECTIVO.md) preserva valores antecipados em uma amostra menor, mesmo se sofrerem revisão. O quadro retrospectivo em [wn_reference.py](wn_reference.py) mede uma série histórica mais ampla, sem exigir identidade com a emissão original.

O P50 é a mediana. Não significa 50% de chance de chover. A média e o P50 pertencem ao mesmo produto. O placar horário acompanha até 30 dias e respeita a reserva de 29/03/2027 do protocolo original. Os resultados podem mudar com correções tardias das observações.

### Conferência sem rede

Use uma cópia de `lab-open-data` que inclua `data`, `benchmarks` e `experiments`. Execute na raiz do código. A opção de modo descreve o estado do coletor e não faz consultas.

```sh
python3 -B -m unittest discover -s lab -t .
python3 -B -m lab.external --data "$DATABASE/data" --output /tmp/relatorio-externo --mode no_key
```

Medições do INMET, Cemaden/MCTI e NOAA. Open-Meteo e Google DeepMind WeatherNext 3 via Open-Meteo. Volumes históricos com horários alinhados e erros agregados, sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

© 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.
