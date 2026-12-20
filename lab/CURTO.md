# Chuva na próxima hora durante a viagem

Execute na raiz com Python 3 e Node.js 18 ou superior.

```sh
python3 -B -m lab.short_verify
python3 -B -m unittest lab.test_short_verify
node test/google55.js
```

O ensaio usa o código de produção de `src/app.1e.js` e `src/short.js`. O relógio, o GPS, o armazenamento e as respostas são fictícios. Todas as solicitações terminam no simulador em memória. O programa não lê chaves, não aceita dados do aparelho, não grava previsões e não usa a rede.

## O que o relatório mede

- `cases` contém controles de instante, lugar, granizo, paginação, perda de GPS, falta de mapa, tela oculta, limite mensal e expiração. `pages` conta páginas de minutos simuladas. `billed_counter` é o contador local simulado. Uma viagem de ida e volta pode ter tanto um trecho seco quanto outro com alerta nas mesmas coordenadas. A chegada é reavaliada sem repetir a consulta.
- `sweep` desloca um único episódio de chuva forte, uniforme em todo o percurso, por todos os minutos de início em que cabe na primeira hora. A rota tem uma amostra por minuto. Cada episódio dura um ou dez minutos. O início pertence ao intervalo e o fim fica de fora. O trajeto atravessa meia-noite UTC.
- `initial` conta episódios com alerta na partida. `with_refresh` conta os que geraram algum alerta durante a viagem, inclusive na partida, com novas consultas pontuais a cada dez minutos, GPS contínuo e resposta instantânea. Um alerta durante o episódio não garante aviso antecipado. Esses números **não medem a precisão do Google**.
- `findings` destaca lacunas e casos de robustez. A simulação de dois segmentos contraditórios no mesmo intervalo testa uma resposta anômala. Não há evidência aqui de que o provedor a tenha enviado.

No carro, o aplicativo escolhe os pontos de passagem mais próximos de agora e de 10, 30 e 60 minutos à frente, limitados pelo destino. Avalia a chuva no horário esperado em cada local. Um período de chuva entre amostras pode escapar. O teste não transfere um alerta de outro local ou horário para preencher lacunas. A opção de chuva por minuto exige ativação, mapa Google disponível e acompanhamento ativo. O WeatherNext 3 do piloto é horário e não verifica essas previsões de minutos.

## Cobertura, custo e retenção

A [tabela de cobertura](https://developers.google.com/maps/documentation/weather/coverage) inclui o Brasil. A [documentação por minuto](https://developers.google.com/maps/documentation/weather/minute-forecast) descreve segmentos com início, fim e volume no intervalo ao longo de seis horas. Uma resposta pode conter várias páginas. A cobertura nacional não garante que cada ponto ou minuto tenha dados.

A [categoria Weather Usage Pro](https://developers.google.com/maps/billing-and-pricing/sku-details/environment) inclui `forecast.minutes`. A [tabela de preços](https://developers.google.com/maps/billing-and-pricing/pricing) consultada prevê 5.000 eventos mensais gratuitos nessa faixa. O limite local de 4.500 páginas por navegador não controla o restante da conta. Com quatro pontos distintos, seis rodadas por hora e uma página por ponto são 24 páginas por hora. Mais páginas, mudanças de rota e outros aparelhos podem elevar o consumo.

Os [termos da Weather API, seção 22](https://cloud.google.com/maps-platform/terms/maps-service-terms), incluem atribuição, restrições de finalidade e exclusão dos valores por minuto após uma hora de cache. Este ensaio não arquiva nem processa conteúdo real do Google. Os dados horários de estações não indicam o minuto exato da chuva. Para medir acerto meteorológico seriam necessárias observações independentes compatíveis no espaço e no tempo e um uso autorizado dos dados.
