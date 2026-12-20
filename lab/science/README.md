# Avaliação prospectiva das previsões no Brasil

O relatório mede previsões recebidas para os painéis de corredores (`lab/points.csv`), estações (`lab/stations.csv`) e pluviômetros (`lab/cemaden.csv` e `lab/extra.csv`). São 180 pontos de previsão, dos quais 150 integram a rede de medição de chuva. Um aeroporto representa aquele local e momento. Mesmo com bons resultados ali, o laboratório ainda precisa validar a estrada, o horário de passagem e cada aviso durante a navegação.

## Como reproduzir

Use Python 3.10 ou posterior, na raiz do repositório, com os lotes coletados e seus manifestos. A análise funciona sem rede ou chave.

```sh
python3 -m unittest discover -s lab/science -t .
python3 -m lab.science --data lab/data --output lab/reports/latest.json --seasonal-output lab/reports/seasonal.md
python3 -m lab.science --data lab/data --train --as-of 2026-12-01T00:00:00Z \
  --holdout-corridor "Manaus–Presidente Figueiredo" --output lab/reports/reservado.json
```

Por padrão o relatório usa os últimos 30 dias de decisões e o treino usa 240. A opção `--days` altera esse alcance, com mínimo de 240 dias para treinar. Use `--days 0` para reavaliar todo o arquivo. O corte é exclusivo e aceita ISO 8601 com fuso. Sem corte explícito vale o instante de execução. Para reproduzir uma análise guarde a versão do código, os mesmos lotes, o painel, o corte e a escolha do corredor. O parâmetro `--train` é opcional. Sem `--holdout-corridor`, o teste é temporal em todos os corredores. Repita em cortes sucessivos e reserve cada corredor por vez para testar transferência geográfica. Testes sobrepostos compartilham evidência.

Ao gravar `latest.json` sem treino, o comando também gera `point.md` no mesmo diretório. O [diagnóstico do Tempo no Ponto](../PONTO.md) acompanha a previsão principal por rede, painel, região e antecedência.

## Integridade, tempo e cobertura

* Cada lote tem JSONL comprimido, manifesto, tipo, contagem e SHA-256 do conteúdo e do painel. O SHA-256 seleciona o painel, inclusive nos manifestos antigos sem nome do CSV. Divergências interrompem a análise. A contagem e o conteúdo são conferidos para os lotes dentro da janela escolhida. Um arquivo sem manifesto é contado e ignorado. A lista de fontes permite apenas os produtos previstos de Open-Meteo, NOAA-AWC, NOAA-GHCNh, INMET e Cemaden. Mantenha material do Google Maps Platform, incluindo Weather API, fora deste arquivo e do treino.
* `inventory` descreve os campos presentes nas capturas prospectivas, inclusive futuras. `pending` ainda aguarda a validade. `scores` separa painel, fonte de observação, variável, região, horizonte e modelo. `opportunities` conta oportunidades vencidas por fonte prevista no cadastro. Se ao menos uma família tiver linha naquela hora e local, a falta das outras entra no denominador, inclusive no CRPS. `forecasts`, `observations` e `n` contam valores previstos, observados e pares válidos. `coverage` é n dividido pelas oportunidades registradas. `forecast_coverage`, `observation_coverage` e `missing_both` permitem separar as falhas. Pontos e horários sem nenhuma linha de previsão, assim como lotes inteiros perdidos, devem ser auditados no controle de cobertura e na agenda de coleta. Ausência, falha de qualidade e denominador zero nunca viram tempo seco ou acerto.
* O instante de decisão é o fechamento do lote, depois da recuperação. Quando fornecidas, emissão e disponibilidade precisam anteceder ou coincidir com a recuperação. A antecedência vai da decisão ao início da hora de acúmulo ou ao instante da variável pontual. Os limites inferiores das faixas em horas são 0, 1, 6, 12, 18, 24, 42, 48, 66, 72 e 168. A primeira captura disponível de cada faixa fixa a decisão para todas as famílias do mesmo ponto, hora e tipo de variável. Não se escolhe uma rodada posterior para preencher uma ausência anterior. Um intervalo já iniciado fica de fora. Sem emissão conhecida a comparação é do produto entregue, sem atribuir um ciclo de modelo.
* Pareamento dentro de 5 km e até 100 m de desnível absoluto. METAR/SPECI usa o boletim a até dez minutos da hora cheia, preferindo o mais próximo no tempo, depois em distância, com a última revisão disponível no corte. Por fonte, uma estação e hora só pode servir a um ponto, priorizando a menor distância, sem olhar o valor observado. Capturas diárias sobrepostas são deduplicadas. Cada ponto e hora tem no máximo um rótulo por fonte. Diferentes faixas de antecedência podem compartilhar esse rótulo. A distância, o relevo e a exposição ainda limitam a representatividade.
* Uma revisão suspeita de METAR/SPECI retira o boletim da mesma estação e instante exato até surgir uma correção válida. Outro boletim dentro da tolerância da hora cheia pode continuar elegível. A revisão só afeta cortes posteriores ao fechamento do lote.
* Chuva observada deve estar entre 0 e 500 mm na hora. Um volume fora desse intervalo deixa a chuva sem valor, preservando os demais campos válidos. Uma reprovação do instrumento pelo controle de qualidade retira o boletim inteiro. A retransmissão GHCNh também precisa passar por sua própria verificação.
* Para a chuva, use acumulados de 60 minutos do INMET (SYNOP via WIS2 ou importação local autorizada) e NOAA GHCNh com início e fim alinhados à previsão. As duas redes podem retransmitir a mesma estação. O campo `source` identifica a rede em cada avaliação, inclusive retrospectiva. Os experimentos de chuva do GHCNh têm prefixo `NOAA-GHCNh/`. O treino dá prioridade à chuva disponível do INMET quando coincidem códigos de estação, WMO ou ponto e hora. Uma reprovação de qualidade no instrumento impede usar sua retransmissão. Nunca some as amostras das redes como observações independentes. Os vínculos antigos BRM00086705/CO2A e BRM00086734/CO1C ficam excluídos mesmo se um arquivo anterior os considerar válidos.
* O INMET permite avaliar a rajada máxima da hora. No painel de estações, temperatura e ponto de orvalho se referem ao instante do boletim. O vento médio dos dez minutos finais é uma comparação aproximada com o vento previsto para a hora cheia. Exige janela ainda não iniciada e indicação explícita da média de dez minutos.
* O Cemaden tem dois painéis provisórios. Os 40 locais originais usam previsões com conjuntos. Nos 60 de `extra.csv` comparamos apenas as saídas determinísticas, em rodada de até 72 h no máximo uma vez por 24 h. A falta de conjuntos nesse grupo é prevista pelo protocolo. A ausência de cota oficial é aceita apenas no Cemaden, com coordenadas coincidentes e distância zero. Nenhum dos dois grupos treina pesos.
* A menção RA em METAR é instantânea. O indicador indireto `rain_present_wmo` compara RA aos códigos 61, 63, 65, 66, 67, 80, 81 e 82. Trovoadas 95, 96, 97 e 99 ficam indeterminadas para esse indicador. Ele nunca entra na calibração horária. Temperatura, ponto de orvalho, vento e visibilidade usam METAR/SPECI. A censura de visibilidade só resolve limiares inequívocos. Neblina e trovoada por código WMO contra boletim de aeroporto são indicadores indiretos, insuficientes para certificar alertas de raio, rajadas ou duração de um episódio.

## Leitura das métricas

| Medição | Interpretação |
|---|---|
| MAE e viés | Erro absoluto médio e média de previsão menos observação na unidade do campo |
| Brier e confiabilidade | Erro quadrático para eventos binários e frequência observada por faixa de 10 pontos percentuais. Menor Brier é melhor. O diagnóstico inclui resolução, erro quadrático de confiabilidade por faixa, diferença absoluta média ponderada pela ocupação de cada faixa e viés médio de probabilidade |
| POD, FAR e CSI | Fração de eventos detectados, fração dos avisos que foram falsos, e acertos divididos por acertos mais falsos avisos mais perdas |
| CRPS | Perda da distribuição empírica de membros completos, em mm. Menor é melhor. O tamanho do conjunto influencia a estimativa. A variante twCRPS aplica piso de 6 mm a cada membro e observação, incluindo horas secas para penalizar falsos extremos |
| Pinball | Perda de cada quantil disponível, em mm. Restrita neste piloto ao diagnóstico retrospectivo |

Cortes de chuva de 0,2, 2, 6 e 15 mm na hora, visibilidade abaixo de 1 e 2 km e rajadas de pelo menos 35, 45 e 60 km/h. Para os conjuntos completos calcula-se a fração dos membros que alcança cada limiar. A chance do fornecedor tem avaliação própria em `scores`, exclusivamente para `best_match` no alvo `provider_gt_0.1mm` (mais de 0,1 mm na hora). Ela fica fora dos demais alvos, do treino e da comparação trimestral. Para uma previsão determinística, 0 e 1 indicam simples classificação. O corte experimental de aviso é 30%. Todos esses cortes são hipóteses pré-fixadas para teste. O aplicativo não recebe nenhuma configuração deste módulo.

## Comparação por trimestre meteorológico

[Relatório sazonal](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/seasonal.md) · [Dados por modelo](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/latest.json)

O campo `seasonal` separa ano, trimestre, painel, fonte da observação, região, antecedência e alvo. DJF 2027 inclui dezembro de 2026 e janeiro e fevereiro de 2027. MAM, JJA e SON completam o calendário. Usamos o fuso do instrumento na validade nominal da previsão pontual e no centro do intervalo de precipitação ou rajada. O intervalo das 23h até a meia-noite pertence ao dia anterior à virada. Esses trimestres facilitam a comparação, mas não descrevem sozinhos o regime seco ou chuvoso de cada parte do Brasil.

A comparação exige a observação e todas as famílias previstas para o mesmo local e hora de decisão. A referência `equal` dá a cada família a mesma massa. A frequência dos membros de um conjunto é uma previsão de uma família. Uma saída determinística contribui com um indicador binário, de modo que a média é uma fração de classificações positivas. A referência externa `best_match` recebe o mesmo limiar físico aplicado às demais previsões. Assim, a comparação de um conjunto com o produto automático compara uma probabilidade contra uma classificação 0 ou 1. O percentual de chuva sem limiar compatível fica de fora.

* Em chuva de pelo menos 0,2 e 6 mm na hora, as três famílias de conjuntos e as quatro saídas determinísticas ficam em grupos separados.
* Rajada a partir de 45 km/h, trovoada e nevoeiro comparam as quatro saídas determinísticas. Visibilidade abaixo de 1 km usa as três fontes elegíveis do treino. Trovoada e nevoeiro por código WMO continuam sendo indicadores indiretos.
* `opportunities` conta as horas previstas vencidas, `observations` as que têm medição para o alvo e `complete_forecasts` as que têm todos os concorrentes. `n` é a interseção. Há contagens de eventos, alarmes falsos e perdas, Brier, viés e desvio absoluto de calibração por faixas. Os mesmos eventos podem servir a várias antecedências. Não some amostras entre linhas.

Antes de exibir a comparação descritiva e calcular o ganho relativo em Brier, exigimos 300 pares comuns, cobertura de ao menos 50% das oportunidades, 14 dias em cada mês do trimestre, 12 dias por classe e duas estações com eventos. Nenhum instrumento pode concentrar mais de 65% dos pares ou mais de 80% dos eventos. O estado `insufficient_support` identifica os recortes parciais e `blocked_by` informa os motivos. Contagens e métricas brutas permanecem no JSON para inspeção. O ganho relativo fica indefinido se o erro da referência é zero. `descriptive_only` não estabelece superioridade estatística.

A janela móvel de 30 dias é sempre parcial. O fluxo mensal de 240 dias grava também `seasonal-history.md` e `training.json`. Para reproduzir o histórico inteiro use `--days 0`. Mesmo um trimestre completo requer repetição em outros anos e avaliação independente de episódios extremos.

## Ensaios de calibração

As comparações em `experiments` usam as mesmas oportunidades com todas as famílias disponíveis para cada painel. As tabelas gerais em `scores` podem ter coberturas distintas e não sustentam rankings diretos. Há oito painéis, repetidos por fonte de observação elegível.

1. Chuva ≥ 0,2 mm nas quatro saídas determinísticas de ECMWF, GFS, ICON e UKMO.
2. Mesmo alvo com os três conjuntos de membros de ECMWF, GFS e ICON.
3. Visibilidade < 1 km em ECMWF, GFS e UKMO. O painel piloto não recebeu visibilidade do ICON. O inventário permite acompanhar essa ausência.
4. Chuva ≥ 6 mm na hora nas quatro saídas determinísticas.
5. Chuva ≥ 6 mm na hora nos três conjuntos.
6. Rajadas ≥ 60 km/h nas quatro saídas determinísticas, com referência do INMET.
7. Indicação de trovoada nas quatro saídas determinísticas contra boletins de aeroporto.
8. Indicação de nevoeiro nas quatro saídas determinísticas contra boletins de aeroporto.

O fluxo mensal roda `python3 -m lab.science --train --regions` com o diretório de dados e a saída configurados. O campo `outside_region` reserva cada uma das cinco macrorregiões para o teste final, em rodadas independentes. As estações reservadas não entram no ajuste nem no cálculo dos pesos. O teste fora da região avalia a transferência dos parâmetros nacionais. Se faltarem exemplos, cada rodada registra as janelas insuficientes.

Na chuva, o treino conserva as janelas originais dos painéis de corredores e estações do INMET, com fins de intervalo de 1 a 12, 19 a 24, 43 a 48 e 67 a 72 horas após a hora UTC de referência. A hora já iniciada continua excluída.

O coletor marca com `operational_only: true` as horas 13 a 18 adicionais das 50 estações do INMET e dos 40 pluviômetros originais do Cemaden. O relatório científico registra a quantidade em `counts.operational_only` e as exclui antes de escolher a primeira emissão de cada faixa de antecedência. Assim, uma previsão adicional não desloca uma previsão do desenho original no treino, no inventário nem nos diagnósticos. As janelas dos corredores e do painel complementar permanecem iguais.

`best_match` serve de referência no placar individual e nas comparações pareadas. A estimação de pesos exclui esse agregador. Cada variante determinística e seu conjunto ficam em ensaios separados para evitar contar duas vezes a mesma família.

A partir do corte, reservam-se 120 dias para ajuste, depois 60 para combinação e os 60 finais para teste. Cada janela exige decisão, validade e recebimento da observação nela própria, com dois dias finais excluídos para validade. Uma revisão só se torna disponível ao fechamento de seu lote e não substitui retroativamente o dado disponível no corte de ajuste. Ao reservar um corredor, estações compartilhadas com ele ficam fora do treino. Um CSV histórico importado hoje pode servir ao diagnóstico e ainda ser inelegível para simular o que se sabia meses atrás. Os critérios abaixo são salvaguardas exploratórias. Não garantem independência, poder estatístico ou representatividade nacional.

Em `experiments.*.windows`, `valid_until_exclusive` indica o início dos dois dias excluídos. `embargoed_site_hours` conta quantas horas-estação distintas teriam pares completos na janela se esse intervalo fosse incluído. A janela de teste pode mostrar `n = 0` mesmo com muitos pares recentes. Cada alvo mede seu próprio conjunto de horas, com possível sobreposição entre modelos e fenômenos. `blocked_by` lista os critérios ainda não atendidos. Consulte também `after_context_filter` quando disponível, pois remover contextos frágeis pode reduzir o suporte.

1. Cada janela exige 300 pares distintos de estação e hora, 30 horas em cada classe e 12 dias com cada classe. Um dia pode conter ambas. A janela de ajuste deve cobrir 80 dias, com 14 dias em cada quarto de duração. As janelas de combinação e teste exigem 42 dias, com sete dias em cada quarto. Os cortes e os dias do ajuste são UTC.
2. Exigem-se duas regiões com pelo menos 60 horas por região, duas estações e 12 horas de evento em cada região elegível. Nenhuma região pode concentrar mais de 80% das horas ou dos eventos. O limite por instrumento é 60% tanto para pares quanto para eventos. No teste de corredor reservado vale a regra temporal e o suporte de um contexto regional, incluindo pelo menos duas estações com eventos.
3. Cada contexto de região e antecedência exige 100 horas, duas estações com eventos, 20 dias e quatro dias de cada classe. A participação máxima de cada estação é de 70% nas horas e 80% nos eventos. Contextos frágeis são removidos antes do ajuste. O empilhamento só usa contextos com suporte no ajuste e na combinação. Os critérios gerais são aplicados novamente aos dados restantes, em `after_context_filter`. A falha em qualquer janela bloqueia a estimação com `insufficient_support`, sem publicar pesos. Os exemplos de teste permanecem no diagnóstico, inclusive para contextos sem parâmetros locais.

| Referência | Método |
|---|---|
| R0 | Frequência conjunta e frequência por local e hora UTC suavizada com 30 observações equivalentes à média geral, ainda sem ciclo anual |
| R1 | Cada família como recebida e a média bruta das famílias no mesmo painel |
| R2 | Média das probabilidades após calibração logística individual, repetida retirando uma família por vez |
| R3 | Regressão logística da média bruta e, em separado, média ponderada dos valores calibrados |
| R4 | Combinação hierárquica bayesiana experimental das probabilidades calibradas |

A alternativa `R3_weighted` minimiza o Brier balanceado na janela de combinação com pesos não negativos de soma um. A penalização é 0,01 vezes a soma dos desvios quadráticos dos pesos em relação à média uniforme. O relatório guarda os pesos em `convex_weights` e compara R4 à média bruta e à ponderada nos mesmos blocos de teste. Nenhum resultado ativa pesos no aplicativo.

A calibração de R2 e a variante logística de R3 usam regressões univariadas com penalização L2 de intensidade 2. O ajuste distribui massa por região, estação e hora, dividindo a massa de uma mesma hora entre seus horizontes. Estações com menos de 60 horas têm massa reduzida proporcionalmente. O teste mostra o Brier bruto e o balanceado (`balanced_brier`). Ambos são necessários para identificar ganhos concentrados onde a instrumentação é mais densa.

A calibração individual de R2 e R4 permite um ajuste por região e horizonte com penalização L2 de intensidade 20 em torno do ajuste global. Para prever um caso fora dos contextos aprovados no ajuste, usa-se a calibração global. Os pesos de R4 também exigem esse suporte na janela de combinação, com retorno à média nacional quando insuficiente. `regional_test_support` indica o suporte de cada recorte no teste e quais ajustes foram usados.

Em R4 a distribuição nacional a priori dá metade da massa a pesos iguais e divide o restante entre candidatos que transferem 40% ou 80% da média uniforme para uma família. Por região e horizonte, a distribuição condicional copia o padrão nacional com probabilidade 0,7 ou retoma a priori com 0,3. A atualização distribui uma unidade de evidência por região e dia entre os horizontes e dá o mesmo peso às estações dentro de cada horizonte para calcular o escore logarítmico. A marginalização é exata nesta grade finita. A saída traz média e desvio padrão dos pesos. Contextos novos usam a média nacional. O método é uma posterior generalizada experimental com hipóteses fixas. A dispersão dos pesos cobre apenas a grade escolhida.

`paired_R4_vs_R2` reamostra 1.000 vezes blocos de sete dias com todos os pontos juntos. Intervalos exploratórios de 95% medem ganho relativo no Brier (1 − Brier R4 / Brier R2), mudança de POD e mudança de FAR. Favorecem R4 ganho positivo, aumento de POD e redução de FAR. Com menos de oito blocos ou menos de 95% de estimativas definidas, o intervalo fica nulo. `paired_balanced_R4_vs_R2` repete o cálculo usando os pesos de equilíbrio por região, estação, hora e antecedência, fixos na reamostragem. `paired_R4_vs_best_match` refaz as verificações de suporte no subconjunto do teste com o modelo automático disponível. Examine também as perdas por região e horizonte em `paired_by_region_horizon`. Há dependência entre contextos, episódios que atravessam blocos e múltiplas comparações.

## WeatherNext 3 e limites de implantação

O caminho via Open-Meteo atualmente arquiva resumos históricos de WeatherNext 3 como `hindcast`. Quantis ordenados com observação horária compatível aparecem só em `retrospective_only`. Sem prova de disponibilidade na decisão, esse histórico não participa de ajuste, teste prospectivo ou estimativa de ganho.

O [adaptador local para arquivos históricos](../direct/README.md) é independente. Para avaliar futuramente o acesso prospectivo direto autorizado, registre licença, versão, ciclo, disponibilidade, recebimento real, grade, unidades e janela por membro. Se o produto fornecer 64 membros, valide 64 identificadores distintos do mesmo ciclo e alinhe o acumulado de cada membro à mesma hora. Use uma única distribuição para calcular CRPS, quantis e frequências de excedência. Coloque essa distribuição como **uma família** em um novo painel prospectivo, sem repetir a média nem os resumos do mesmo produto como votos. Membros compartilham condições e não multiplicam o tamanho da amostra observada. Séries de outra duração exigem outro alvo e observações compatíveis. Essa integração direta ainda depende de acesso e de validação do contrato de dados.

Mesmo com amostra suficiente o estado permanece `exploratory_only` e `publish_allowed` é sempre falso. O módulo gera JSON local e não possui mecanismo de promoção. Antes de alterar o aplicativo, ainda são necessários comparador com a versão realmente em uso, testes em novas estações do ano e novos corredores, avaliação por episódios e horário de chegada, verificação de lacunas por região e revisão humana independente. Melhoria média com mais eventos graves perdidos exige investigação.
