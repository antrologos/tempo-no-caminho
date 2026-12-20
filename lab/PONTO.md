# Quanto a previsão do Tempo no Ponto acerta?

[Relatório por rede e região](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/point.md) · [Resultados em JSON](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/latest.json) · [Protocolo completo](science/README.md)

O laboratório guarda a previsão principal do Open-Meteo (`best_match`) em pontos públicos fixos no Brasil. Quando o horário passa, procura uma medição compatível no arquivo. A consulta a um lugar no aplicativo não cria um ponto de coleta. A avaliação usa apenas os painéis do laboratório.

Para ler o relatório, escolha a rede e o painel e abra **Ver resultados por região e antecedência**. Comece pela cobertura. Se há 12 pares entre 60 oportunidades, os erros descrevem somente essas 12 comparações. Pode ter faltado previsão, medição ou ambas nas demais horas.

## O que conta como chuva

A [documentação horária do Open-Meteo](https://open-meteo.com/en/docs) define `precipitation_probability` como a chance de **mais de 0,1 mm de precipitação na hora anterior**. Para o intervalo das 13h às 14h, a tela identifica 13h como início. O arquivo usa 14h como fim e compara a previsão ao acumulado medido nessa mesma hora. A precipitação total prevista inclui o equivalente em água da neve.

O alvo `provider_gt_0.1mm` de `scores` vale 1 quando o instrumento registra mais de 0,1 mm e 0 quando registra de zero até 0,1 mm inclusive. Falta de leitura fica sem classificação. O coletor converte a chance percentual em fração entre 0 e 1 e a guarda em `provider_probability`. Uma chance ausente ou inválida fica sem previsão para esse alvo, mesmo que exista volume.

O diagnóstico mantém o limite estrito do fornecedor. Um registro de 0,15 mm é positivo nesse teste e negativo no teste de 0,2 mm ou mais dos modelos do trajeto. A resolução dos instrumentos influencia a frequência desses casos. O indicador de chuva presente em boletins de aeroporto não fornece o volume horário.

## Como interpretar os resultados

| Coluna | Leitura |
|---|---|
| Brier | Média do quadrado da diferença entre a chance em fração e o resultado 0 ou 1. Zero é o melhor valor. Uma chuva com previsão de 70% contribui com 0,09. Uma hora seca com essa previsão contribui com 0,49. |
| Viés | Média de previsão menos observação. Na chance, uma média prevista de 40% e frequência medida de 30% resultam em +10 pontos percentuais. Para volume, temperatura, vento e rajada, o viés usa a unidade da variável. |
| Desvio de calibração | Em faixas de dez pontos percentuais, compara a chance média com a frequência medida. Faz a média das diferenças absolutas, ponderada pelo número de pares. O JSON mostra cada faixa em `reliability`. |
| Erro absoluto médio | Média das diferenças em módulo. Uma previsão 2 °C acima e outra 2 °C abaixo têm erro absoluto médio de 2 °C e viés zero. |
| Alarmes | Há acerto quando o aviso simulado coincide com um evento, falso alarme quando o evento falta e perda quando o evento ocorre sem aviso. Detecção divide acertos por eventos. A fração de falsos entre avisos divide alarmes falsos pelo total de avisos. Um denominador zero aparece como traço. |

O laboratório simula três avisos separados. Uma chance de pelo menos 30% aciona o teste para precipitação acima de 0,1 mm. Os outros testes aplicam o mesmo corte físico à previsão e à medição, de pelo menos 6 mm na hora ou rajada de pelo menos 45 km/h. Esses critérios servem para a análise. Eles não disparam notificações nem alteram pesos.

## Quais medições entram

- **INMET** fornece precipitação e rajada da hora. Em `stations.csv`, também fornece temperatura pontual e vento médio dos dez minutos finais. Comparar essa média com o vento previsto na hora cheia é uma aproximação.
- **Cemaden** fornece precipitação nos painéis provisórios `cemaden.csv` e `extra.csv`. Cada previsão é feita nas coordenadas do instrumento.
- **NOAA-GHCNh** pode retransmitir a precipitação da mesma estação usada pelo INMET. As redes ficam em tabelas separadas. Somá-las poderia contar o mesmo evento duas vezes.
- **NOAA-AWC** fornece temperatura e vento de aeródromos em boletins METAR ou SPECI a até dez minutos da hora nominal.

O pareamento aceita até 5 km de distância e 100 m de desnível, com a regra específica de coincidência de coordenadas para o Cemaden quando falta cota oficial. O filtro de qualidade pode retirar medições. Uma revisão recebida até o corte pode mudar o diagnóstico. A primeira captura em cada faixa de antecedência fixa a previsão, mesmo quando uma captura posterior tem mais variáveis. Para acumulados, o lote precisa estar disponível até o início do intervalo. A antecedência é medida a partir do fechamento do lote.

## Limites

O relatório é descritivo. As faixas de antecedência podem usar as mesmas horas e vários instrumentos podem registrar a mesma tempestade. Poucas estações, horas secas em excesso e falhas de transmissão podem distorcer a leitura. As oportunidades exigem ao menos uma linha de previsão para o ponto e a hora. Uma coleta inteira perdida fica fora desse denominador. Consulte também o [painel de cobertura](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/coverage.md).

O resultado se aplica ao produto entregue nos locais, datas e antecedências disponíveis no arquivo. O provedor escolhe modelos por variável e local, e a rodada disponível na consulta do usuário pode ser outra. Não há garantia de desempenho em uma rua, viagem ou evento extremo. A verificação não avalia as faixas P10–P90 do GFS na tela, o WeatherNext 3, as reanálises históricas ou a tendência climática. O laboratório mantém ensaios separados para conjuntos e comparações trimestrais.

## Reprodução

Execute na raiz do repositório com os lotes e manifestos em `lab/data`.

```sh
python3 -m lab.science --data lab/data --output lab/reports/latest.json --seasonal-output lab/reports/seasonal.md
```

O comando grava `lab/reports/point.md` junto de `latest.json` nas execuções sem treino. A janela padrão cobre as decisões dos últimos 30 dias. Para repetir uma execução, preserve a versão dos dados e do código e informe o mesmo corte exclusivo em `--as-of` e a mesma janela em `--days`.
