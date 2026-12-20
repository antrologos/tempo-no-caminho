# O que o motorista veria e ouviria?

[Placar das viagens](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/live_replay.md) · [Detalhes de cada passagem](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/live_replay.json)

## Como interpretar

O placar de [probabilidades](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/paired.md) usa 30% de chance para estudar chuva a partir de 0,2 mm. O motorista não recebe necessariamente um toque para essa condição. Este ensaio distingue o que o motor indica, o que entra nas primeiras linhas do painel e o que acionaria o som de chuva com áudio habilitado. A previsão por minuto tem uma verificação funcional separada.

## Reconstituição com dados meteorológicos públicos

- Usamos os arquivos abertos registrados antes do início de cada hora, dentro das últimas 12 horas. No máximo sete dias completos de intervalos, desde 19/12/2026 às 16h UTC e com corte anterior a 29/03/2027. A versão do código é a do momento do teste. A hora de coleta atesta disponibilidade no laboratório, sem comprovar publicação pelo fornecedor. O JavaScript nunca recebe as medições usadas para pontuar.
- O código do Caminho executa `computeTrip`, `pointRisks`, `warnings` e `signal`. Reproduzimos o cálculo sobre cada instrumento isoladamente, incluindo horários vizinhos disponíveis. As estações podem ficar a centenas de quilômetros, então não são tratadas como células espaciais adjacentes. Exigimos volumes e códigos válidos dos quatro modelos detalhados. Usamos os membros disponíveis dos três conjuntos. O Ponto usa o mesmo `RainGuide.heavyRain` da versão 1.1.1, copiado em `point_guide.cjs` e comparado byte a byte em `test/paridade.js`. A série do Ponto precisa de código e volume. A precipitação sólida é identificada apenas quando o código informa essa condição.
- O primeiro quadro considera todas as estações com dados comuns. Compara as indicações de intensidade dos dois aplicativos com 6 mm na hora. Uma pancada forte e curta pode produzir menos que isso. Códigos de tempo e acumulado respondem a perguntas diferentes.
- O segundo quadro usa os [24 trajetos de teste](ROTAS_ADICIONAIS.md). Há uma saída por hora cheia e as passagens acontecem no início das horas determinadas pelo painel. A cada dez minutos de viagem, aplicamos o último lote já coletado para aquela passagem. Conservamos a escolha quando falta um campo. Cada estação participa de um único trajeto e deslocamento. Excluímos do quadro comparativo os casos em que faltou medição ou previsão suficiente na partida, na passagem ou em uma atualização. Uma hora sem dados não vira acerto de tempo seco.
- Comparamos os avisos de chuva moderada ou mais forte com 2 mm na hora iniciada na passagem. Um sinal retirado antes da chegada ainda pode ter aparecido no painel ou gerado som. A simulação visual respeita a ordem dos outros riscos meteorológicos e o limite de linhas visíveis. Para atribuir o toque à chuva, simulamos também o áudio desse risco isolado, contando uma passagem uma só vez, com repetições à parte. O relógio mede a antecedência até a passagem. O pluviômetro horário não informa o minuto em que a chuva começou.
- Os cálculos não conhecem o trânsito, a pista, a trajetória entre os instrumentos, dados pessoais, as fontes opcionais do aparelho ou o áudio físico. A simulação da previsão por minuto usa o cliente real com respostas fictícias e GPS ideal. Não inferimos um resultado meteorológico da simulação. O Google Weather real tem [experimento próprio](EXTERNAS.md).

## Reprodução local

Com Node.js 18 ou superior e o ramo de dados em `$DATABASE`, execute na raiz do código.

```sh
python3 -m unittest lab.test_live_replay lab.test_short_verify
python3 -m lab.live_replay --data "$DATABASE/data" --output /tmp/avisos --as-of 2026-12-20T17:13:22Z
```

Para o corte inicial, o ramo de dados estava em [8e18158](https://github.com/antrologos/tempo-no-caminho/tree/8e18158). Arquivos retroativos podem alterar as contagens. Os resultados dependem da prevalência de chuva, da cobertura e das versões. Várias passagens podem pertencer à mesma tempestade.
