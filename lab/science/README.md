# Avaliação prospectiva das previsões no Brasil

O relatório mede as previsões recebidas nos pontos de `lab/points.csv`. Um aeroporto representa aquele local e momento. Mesmo com bons resultados ali, o laboratório ainda precisa validar a estrada, o horário de passagem e cada aviso durante a navegação.

## Como reproduzir

Use Python 3.10 ou posterior, na raiz do repositório, com os lotes coletados e seus manifestos. A análise funciona sem rede ou chave.

```sh
python3 -m unittest lab.science.test_science -v
python3 -m lab.science --data lab/data --output lab/reports/latest.json
python3 -m lab.science --data lab/data --train --as-of 2026-12-01T00:00:00Z \
  --holdout-corridor "Manaus–Presidente Figueiredo" --output lab/reports/reservado.json
```

O corte é exclusivo e aceita ISO 8601 com fuso. Sem corte explícito vale o instante de execução. Para reproduzir uma análise guarde a versão do código, os mesmos lotes, o painel, o corte e a escolha do corredor. O parâmetro `--train` é opcional. Sem `--holdout-corridor`, o teste é temporal em todos os corredores. Repita em cortes sucessivos e reserve cada corredor por vez para testar transferência geográfica. Testes sobrepostos compartilham evidência.

## Integridade, tempo e cobertura

* Cada lote tem JSONL comprimido, manifesto, tipo, contagem e SHA-256 do conteúdo e do painel. Divergências interrompem a análise. Um arquivo sem manifesto é contado e ignorado. A lista de fontes permite apenas os produtos previstos de Open-Meteo, NOAA-AWC, NOAA-GHCNh e INMET. Mantenha material do Google Maps Platform, incluindo Weather API, fora deste arquivo e do treino.
* `inventory` descreve os campos presentes nas capturas prospectivas, inclusive futuras. `pending` ainda aguarda a validade. `scores` separa fonte de observação, variável, região, horizonte e modelo. `opportunities` conta linhas elegíveis já vencidas. `forecasts`, `observations` e `n` contam valores previstos, observados e pares válidos. `coverage` é n dividido pelas oportunidades registradas. Lotes inteiros perdidos devem ser auditados na agenda de coleta. Ausência, falha de qualidade e denominador zero nunca viram tempo seco ou acerto.
* O instante de decisão é o fechamento do lote, depois da recuperação. Quando fornecidas, emissão e disponibilidade precisam anteceder ou coincidir com a recuperação. A antecedência vai da decisão ao início da hora de acúmulo ou ao instante da variável pontual. Os limites inferiores das faixas em horas são 0, 1, 6, 24, 72 e 168. Um intervalo já iniciado fica de fora. Sem emissão conhecida a comparação é do produto entregue, sem atribuir um ciclo de modelo.
* Pareamento dentro de 5 km e até 100 m de desnível absoluto. METAR/SPECI usa o boletim a até dez minutos da hora cheia, preferindo o mais próximo no tempo, depois em distância, com a última revisão disponível no corte. Cada ponto e hora tem no máximo um rótulo por fonte. Previsões feitas em decisões diferentes podem compartilhar esse rótulo. A distância, o relevo e a exposição ainda limitam a representatividade.
* Para a chuva são elegíveis os acumulados de 60 minutos do NOAA GHCNh ou da importação local autorizada do INMET, com início e fim alinhados à previsão. As duas redes podem retransmitir a mesma estação. O campo `source` identifica a rede em cada avaliação, inclusive retrospectiva. Os experimentos de chuva do GHCNh têm prefixo `NOAA-GHCNh/` e são ajustados separadamente dos do INMET. Nunca some as amostras das redes como observações independentes. A avaliação de rajadas usa apenas o INMET.
* A menção RA em METAR é instantânea. O indicador indireto `rain_present_wmo` compara RA aos códigos 61, 63, 65, 66, 67, 80, 81 e 82. Trovoadas 95, 96 e 99 ficam indeterminadas para esse indicador. Ele nunca entra na calibração horária. Temperatura, ponto de orvalho, vento e visibilidade usam METAR/SPECI. A censura de visibilidade só resolve limiares inequívocos. Neblina e trovoada por código WMO contra boletim de aeroporto são indicadores indiretos, insuficientes para certificar alertas de raio, rajadas ou duração de um episódio.

## Leitura das métricas

| Medição | Interpretação |
|---|---|
| MAE e viés | Erro absoluto médio e média de previsão menos observação na unidade do campo |
| Brier e confiabilidade | Erro quadrático para eventos binários e frequência observada por faixa de 10 pontos percentuais. Menor Brier é melhor. O diagnóstico por faixas inclui resolução e erro de confiabilidade |
| POD, FAR e CSI | Fração de eventos detectados, fração dos avisos que foram falsos, e acertos divididos por acertos mais falsos avisos mais perdas |
| CRPS | Perda da distribuição empírica de membros completos, em mm. Menor é melhor. O tamanho do conjunto influencia a estimativa. A variante twCRPS aplica piso de 6 mm a cada membro e observação, incluindo horas secas para penalizar falsos extremos |
| Pinball | Perda de cada quantil disponível, em mm. Restrita neste piloto ao diagnóstico retrospectivo |

Cortes de chuva de 0,2, 2, 6 e 15 mm na hora, visibilidade abaixo de 1 e 2 km e rajadas de pelo menos 35, 45 e 60 km/h. Para os conjuntos completos calcula-se a fração dos membros que alcança cada limiar. A probabilidade avulsa do fornecedor usa outra definição e fica de fora. Para uma previsão determinística, 0 e 1 indicam simples classificação. O corte experimental de aviso é 30%. Todos esses cortes são hipóteses pré-fixadas para teste. O aplicativo não recebe nenhuma configuração deste módulo.

## Ensaios de calibração

As comparações em `experiments` usam as mesmas oportunidades com todas as famílias disponíveis para cada painel. As tabelas gerais em `scores` podem ter coberturas distintas e não sustentam rankings diretos. Há três tipos de ensaio, repetidos por fonte de observação elegível.

1. Chuva ≥ 0,2 mm nas quatro saídas determinísticas de ECMWF, GFS, ICON e UKMO.
2. Mesmo alvo com os três conjuntos de membros de ECMWF, GFS e ICON.
3. Visibilidade < 1 km em ECMWF, GFS e UKMO. O painel piloto não recebeu visibilidade do ICON. O inventário permite acompanhar essa ausência.

`best_match` participa apenas do diagnóstico individual. Cada variante determinística e seu conjunto ficam em ensaios separados para evitar contar duas vezes a mesma família.

A partir do corte, reservam-se 120 dias para ajuste, depois 60 para combinação e os 60 finais para teste. Cada janela exige decisão, validade e recebimento da observação nela própria, com dois dias finais excluídos para validade. Revisões tardias não substituem as disponíveis no ajuste. Um CSV histórico importado hoje pode servir ao diagnóstico e ainda ser inelegível para simular o que se sabia meses atrás. Em cada janela exige-se um mínimo de 300 pares distintos de ponto e hora, 42 dias, 12 dias com evento e 12 com ausência. Dias podem conter ambas as classes. São travas exploratórias, sem garantia de independência ou poder estatístico. Amostra fraca gera `insufficient_support`, sem pesos.

| Referência | Método |
|---|---|
| R0 | Frequência conjunta e frequência por local e hora UTC suavizada com 30 observações equivalentes à média geral, ainda sem ciclo anual |
| R1 | Cada família como recebida, com os eventos definidos acima |
| R2 | Média das probabilidades após calibração logística individual, repetida retirando uma família por vez |
| R3 | Regressão logística aplicada à média dos valores brutos |
| R4 | Combinação hierárquica bayesiana experimental das probabilidades calibradas |

R2 e R3 usam regressões univariadas com penalização L2 de intensidade 2. Em R4 a distribuição nacional a priori dá metade da massa a pesos iguais e divide o restante entre candidatos que transferem 40% ou 80% da média uniforme para uma família. Por região e horizonte, a distribuição condicional copia o padrão nacional com probabilidade 0,7 ou retoma a priori com 0,3. A atualização soma a média diária do escore logarítmico em cada contexto, reduzindo a influência das repetições. A marginalização é exata nesta grade finita. A saída traz média e desvio padrão dos pesos. Contextos novos usam a média nacional. O método é uma posterior generalizada experimental com hipóteses fixas. A dispersão dos pesos cobre apenas a grade escolhida.

`paired_R4_vs_R2` reamostra 1.000 vezes blocos de sete dias com todos os pontos juntos. Intervalos exploratórios de 95% medem ganho relativo no Brier (1 − Brier R4 / Brier R2), mudança de POD e mudança de FAR. Favorecem R4 ganho positivo, aumento de POD e redução de FAR. Com menos de oito blocos ou menos de 95% de estimativas definidas, o intervalo fica nulo. Examine também as perdas por região e horizonte em `paired_by_region_horizon`. Há dependência entre contextos, episódios que atravessam blocos e múltiplas comparações.

## WeatherNext 3 e limites de implantação

O caminho via Open-Meteo atualmente arquiva resumos históricos de WeatherNext 3 como `hindcast`. Quantis ordenados com observação horária compatível aparecem só em `retrospective_only`. Sem prova de disponibilidade na decisão, esse histórico não participa de ajuste, teste prospectivo ou estimativa de ganho.

O [adaptador local para arquivos históricos](../direct/README.md) é independente. Para avaliar futuramente o acesso prospectivo direto autorizado, registre licença, versão, ciclo, disponibilidade, recebimento real, grade, unidades e janela por membro. Se o produto fornecer 64 membros, valide 64 identificadores distintos do mesmo ciclo e alinhe o acumulado de cada membro à mesma hora. Use uma única distribuição para calcular CRPS, quantis e frequências de excedência. Coloque essa distribuição como **uma família** em um novo painel prospectivo, sem repetir a média nem os resumos do mesmo produto como votos. Membros compartilham condições e não multiplicam o tamanho da amostra observada. Séries de outra duração exigem outro alvo e observações compatíveis. Essa integração direta ainda depende de acesso e de validação do contrato de dados.

Mesmo com amostra suficiente o estado permanece `exploratory_only` e `publish_allowed` é sempre falso. O módulo gera JSON local e não possui mecanismo de promoção. Antes de alterar o aplicativo, ainda são necessários comparador com a versão realmente em uso, testes em novas estações do ano e novos corredores, avaliação por episódios e horário de chegada, verificação de lacunas por região e revisão humana independente. Melhoria média com mais eventos graves perdidos exige investigação.
