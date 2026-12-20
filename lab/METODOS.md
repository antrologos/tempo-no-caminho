# Candidatos de previsão no laboratório

O laboratório avalia se o histórico de acertos e erros ajuda a melhorar as probabilidades futuras. Cada candidato produz uma previsão em paralelo com a do aplicativo. **Nenhum deles altera os avisos ou os pesos usados nas viagens.** O campo `publish_allowed` permanece falso inclusive quando já há muitas observações.

A unidade de avaliação é uma hora de chuva em uma estação. Os ajustes são separados para chuva de pelo menos 0,2 mm no Caminho, chuva de pelo menos 6 mm no Caminho e chuva acima de 0,1 mm no Ponto. Os limiares são diferentes. Uma passagem com 0,15 mm, por exemplo, conta como chuva no último caso e fica abaixo dos dois primeiros.

| Candidato | Pergunta que ajuda a responder |
|---|---|
| `base_rate` | Quanto se consegue acertar sabendo só a frequência passada do evento? |
| `logistic` | Um ajuste geral da escala de probabilidades já ajuda? |
| `bayes` | Vale adaptar a chance à região, à antecedência e à faixa da previsão? |
| `stack` | Dar pesos diferentes aos três conjuntos de previsão melhora a combinação? |

## O que entra no ajuste

O [protocolo de emissão](shadow.py) escolhe as previsões elegíveis, as observações já disponíveis e os cortes temporais. O [módulo dos candidatos](shadow_models.py) recebe somente essas linhas. Não tem acesso ao relógio, ao aplicativo ou à rede.

- `fit(rows)` recebe o dia UTC do início da hora avaliada (`day`), identificador do instrumento (`point`), macrorregião (`region`), antecedência (`lead`), probabilidade de referência (`p`), resultado medido (`y`, 0 ou 1) e as probabilidades opcionais de ECMWF, GFS e ICON nessa ordem (`members`). As probabilidades variam de 0 a 1. A antecedência pertence a uma de quatro faixas, de 0 a 6, de 6 a 18, de 18 a 48 e de 48 a 72 horas, incluindo só o extremo inferior.
- `predict(fitted, x)` usa os mesmos preditores sem precisar do resultado. A estação e o dia servem ao balanceamento do treino. A previsão para uma nova linha não consulta sua medição, seu dia ou seu identificador.
- Uma probabilidade ausente, uma medição ausente ou um evento incompatível ficam fora do respectivo ajuste. Sem qualquer exemplo elegível, a função de previsão devolve um dicionário vazio. Sem os três conjuntos completos para o mesmo evento no ajuste ou na consulta, só `stack` é omitido.
- O ajuste é determinístico e pode ser serializado em JSON. Em `metadata` ficam as contagens de linhas, instrumentos, regiões, dias, dias com ou sem evento e combinações de região e dia. Um dia pode ter os dois tipos de caso. `metadata.stack` repete as contagens só para as linhas com os três conjuntos válidos.

O estado `empty` indica ausência de dados. O estado `limited` indica menos de 30 dias de dados ou menos de cinco dias com exemplos de alguma das duas classes. Nos demais casos o estado é `experimental`. São sinais descritivos de volume. Não demonstram precisão suficiente para uso público.

## Como evitar que um único temporal domine o ajuste

Cada combinação de região e dia UTC recebe massa total 1. Dividimos essa massa igualmente entre as faixas de antecedência presentes. Dentro de cada faixa, cada estação recebe a mesma parcela, dividida igualmente entre suas linhas. Assim, repetir várias horas da mesma estação não multiplica seu peso. Para `stack`, calculamos a divisão dentro do conjunto de linhas completas.

Esse critério reduz o peso de séries muito repetidas. Uma tempestade ainda pode atingir várias regiões ou atravessar a meia-noite. A massa é uma escolha de ponderação. Ela não mede o número de tempestades independentes. Uma comparação de desempenho deve usar as mesmas horas para o candidato e a referência e quantificar a incerteza por blocos temporais.

## Frequência de base e regressão logística

Se a soma dos pesos é W e a soma dos pesos de eventos é S, a frequência de base suavizada vale `(S + 0,5) / (W + 1)`. É uma referência global para o evento em questão. Em amostras pequenas, essa suavização pode ter peso considerável.

Para `logistic` e `bayes`, transformamos a probabilidade de referência p em `q = 0,005 + 0,99 p` e calculamos `z = log(q / (1 − q))`. Uma chance informada de 0% ou 100% gera uma entrada finita. Essa transformação é exclusiva dos candidatos e não modifica os dados originais.

A regressão logística usa intercepto a e inclinação b na escala `a + b z / 4`. Minimiza a perda logarítmica ponderada mais `a² + (b − 4)²`. A penalização favorece a curva original suavizada e limita a influência de um erro isolado nos extremos. Se o ótimo livre inverter a ordem das probabilidades, ajustamos só o intercepto com b fixado em zero. O JSON armazena a e b/4.

## Calibração bayesiana hierárquica

O candidato `bayes` estima um deslocamento d na escala da chance relativa. A probabilidade condicional é `1 / (1 + exp(−z − d))`. Os quatro níveis são nacional, macrorregião, antecedência dentro da região e faixa de p dentro da antecedência. Os limites internos das faixas são 5%, 15%, 30% e 60%. O valor exato de cada limite pertence à faixa superior. Preservamos o p original dentro de cada faixa.

A grade nacional é simétrica. A massa inicial vale 39,6% em zero e, para cada sinal, 24% em 1, 5% em 2, 1% em 3, 0,19% em 4 e 0,01% em 6. Cada nível seguinte herda o deslocamento do pai com probabilidade de 75% ou sorteia da distribuição inicial com os 25% restantes. Os parâmetros são escolhas fixas deste experimento.

Cada resultado medido contribui uma única vez, na folha, pela verossimilhança de Bernoulli elevada ao seu peso. A soma sobre todos os deslocamentos possíveis propaga a evidência de baixo para cima e, em seguida, as distribuições marginais de cima para baixo. A integração é exata nessa grade discreta. Um contexto ainda sem dados herda a distribuição preditiva de seu pai. A estimativa final é a média das probabilidades sobre a distribuição dos deslocamentos.

`uncertainty(fitted, x)` devolve média, desvio padrão e quantis 5% e 95% da chance calibrada. Eles descrevem a incerteza sob a grade, a ponderação e as hipóteses do modelo. Não são intervalos para milímetros de chuva e não têm cobertura empírica garantida. Os limites da grade restringem correções extremas e uma troca de faixa pode gerar um salto. A avaliação futura precisa verificar essas limitações.

## Combinação dos três conjuntos

`stack` reaproveita [a combinação hierárquica do laboratório](science/models.py). A probabilidade é uma média ponderada das três chances originais do mesmo evento. Os pesos são positivos e somam 1. Quando os três conjuntos indicam 0% ou os três indicam 100%, a combinação preserva esse valor. Um ganho sobre a média simples decorre da ponderação.

Há sete vetores possíveis. A média simples recebe metade da massa inicial. Os seis restantes favorecem cada um dos três centros, deslocando 40% ou 80% do caminho da média simples até o peso exclusivo nesse centro. Cada contexto de região e antecedência herda o vetor nacional com probabilidade de 70% ou usa a distribuição inicial nos 30% restantes. A verossimilhança usa a previsão combinada e os pesos diários descritos acima. Um piso de 10⁻¹⁵ no argumento do logaritmo evita valores infinitos durante o ajuste.

O arquivo guarda as médias e os desvios dos pesos nacionais e de cada contexto observado. Um contexto novo usa a distribuição preditiva condicionada ao nível nacional. Os pesos pertencem às famílias de previsão. Uma família com mais membros não ganha peso por esse motivo.

A estratégia se inspira na literatura de [combinação de distribuições preditivas de Yao e colaboradores (2018)](https://doi.org/10.1214/17-BA1091) e na extensão hierárquica de Yao, Pirš, Vehtari e Gelman (2022). Nossa implementação usa uma grade finita, uma distribuição posterior generalizada por pesos e previsões externas já emitidas. A validade para chuva no Brasil precisa ser demonstrada com resultados futuros, inclusive em episódios raros e nos diferentes horizontes.

## Verificação local

Execute `python3 -m unittest lab.test_shadow_models` na raiz do projeto. Os testes incluem uma solução analítica de referência, amostras de uma só classe, previsão de 0% ou 100%, repetição de observações, ausência de conjuntos, contextos inéditos, ordem de entrada e reprodução após serialização.
