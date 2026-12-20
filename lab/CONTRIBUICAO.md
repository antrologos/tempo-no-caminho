# O que o WeatherNext 3 acrescenta à previsão de chuva?

[Relatório atualizado](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/wn_skill.md) · [Resultados detalhados](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/wn_skill.json) · [Como funcionam os recibos](EXTERNAS.md)

Quando a previsão aberta deixa passar uma chuva, o WeatherNext 3 também a perde? Se o volume sinaliza uma pancada, até que ponto acerta a intensidade? O laboratório compara acumulados de uma hora nos mesmos instrumentos e horários. Cada par vale uma vez. Os resultados são descritivos. Este relatório não ajusta pesos nem muda os avisos do aplicativo. A calibração experimental usa o arquivo histórico licenciado do WeatherNext 3 via dynamical.org. A Weather API do Google Maps fica fora dela.

## Regras escolhidas antes das novas medições

A partir das 20 UTC de 20/12/2026, o laboratório passa a testar os coeficientes [congelados](retrospective/frozen.json) na [segunda prova histórica](retrospective/AVISOS.md). Entram na avaliação futura somente previsões com recibo confirmado e uma previsão aberta contemporânea, ambas registradas depois desse marco. Os registros anteriores formam um piloto separado. A falta de uma observação ou confirmação deixa o caso de fora. O relatório continua mostrando a cobertura dos recibos.

- O WeatherNext 3 isolado usa média e percentil 90. O corte para sinalizar pelo menos 0,2 mm em uma hora é 45%. A referência de 30% usa a chance de chuva do Caminho aberto. Para 6 mm há dois limites experimentais, 5% e 30%. Reproduzimos também os sinais de chuva forte do código dos aplicativos com a fotografia aberta da mesma rodada. Eles podem envolver códigos de tempo e outras condições. A versão do Caminho que usa Google Weather fica fora da comparação.
- O ensaio de combinação exige as cinco horas do mesmo lote GFS Seamless, da mesma estação, centradas na previsão de interesse e todas iniciadas após a coleta. Aplica a média do WeatherNext 3 e o corte de 46% junto ao volume do GFS e seu pico de cinco horas. A comparação com o WeatherNext 3 isolado usa a mesma interseção. É um teste de transferência. O GFS Seamless pode reunir rodadas diferentes do arquivo NOAA, e o fornecedor não informa o ciclo exato de cada valor.
- O arquivo usou prazos de 12 a 78 horas desde a inicialização. A aplicação experimental considera no máximo seis horas entre a disponibilidade da previsão e o início do intervalo avaliado. A confirmação seleciona registros sem revisão. Os efeitos de prazo, fonte e cobertura impedem tratar os dois resultados como uma só amostra. A análise prospectiva original mantém seus prazos e critérios.

## Cinco previsões para as mesmas horas de chuva

Em **21/12/2026 às 00h UTC** começa uma comparação adicional, registrada em `verified.shadow.direct`. A pergunta é se o WeatherNext 3 isolado ou combinado evita falsos avisos e perdas em relação aos dois aplicativos abertos e ao GFS isolado. Cada método usa exatamente os mesmos pares de estação e hora. O desfecho comum é chuva de pelo menos 0,2 mm em uma hora. Os cortes incluem a igualdade.

| Método | Previsão de entrada | Corte para sinalizar chuva |
|---|---|---:|
| Caminho aberto | Chance de chuva arquivada na fotografia do aplicativo | 30% |
| Ponto aberto | Chance original de `best_match` no mesmo lote da fotografia | 30% |
| GFS Seamless isolado | Volume da hora e máximo das cinco horas centradas nela | 33% |
| WeatherNext 3 isolado | Média e percentil 90 | 45% |
| Combinação nacional | Entradas do GFS isolado e média do WeatherNext 3 | 46% |

O [Ponto](PONTO.md) informa a chance de **mais de 0,1 mm**. Na comparação comum testamos a transferência dessa chance, sem recalibração. Em separado, `point_native` avalia os mesmos pares e o mesmo corte de 30% com a definição original. Uma medição de 0,1 mm não atende a nenhum critério, 0,15 mm atende apenas ao do Ponto e 0,2 mm atende aos dois. O relatório conta as discordâncias. As diferenças entre métodos usam apenas o desfecho comum.

Os três ajustes logísticos vêm de [frozen.json](retrospective/frozen.json), nas entradas `gfs`, `wn3` e `mean`. O corte de 33% foi escolhido para a regressão logística simples do GFS com dados do primeiro semestre de 2026. A referência hierárquica a 30% da [prova histórica](retrospective/AVISOS.md) usava outros preditores. O fornecedor, a antecedência e a exigência de recibos inalterados continuam limitando a transferência.

O denominador inicial cobre dez estações por recibo já verificável e registrado desde o marco. A decisão da coleta aberta e a geração da fotografia também devem ocorrer a partir dele. Mantemos as regras de verificação, os 30 minutos entre decisões, o corte anterior à hora e a janela móvel de 30 dias. Em `excluded`, cada caso recebe a primeira causa aplicável entre falta de confirmação, falta de fotografia contemporânea, fotografia anterior ao marco, falta de medição, chance ausente no Caminho, chance ausente no Ponto e janela incompleta do GFS. As duas primeiras horas podem ficar de fora porque as cinco horas de previsão precisam começar depois da coleta aberta. Nenhuma rodada posterior preenche uma falta.

O JSON inclui acertos, falsos, perdas, secos corretos e Brier por método em `scores`. Em `comparisons` registramos resgates, perdas de acertos, falsos adicionais e evitados e diferenças do candidato menos a referência. A combinação também é comparada ao WeatherNext 3 isolado. Diferenças negativas favorecem o candidato nos falsos, nas perdas e no Brier. Horas vizinhas podem pertencer à mesma tempestade. O resultado é descritivo e não altera os avisos. A comparação usa exclusivamente arquivos já coletados e preserva os demais ensaios e seus denominadores.

## Duas amostras separadas

- **Consulta antecipada confirmada** (`verified`). Usamos a última tentativa anterior ao início da hora, mesmo que não tenha gerado recibo. A primeira resposta histórica recebida ao menos uma hora após o fim precisa coincidir com a assinatura dos dez locais e oito campos. A verificação em [wn_verified.py](wn_verified.py) fixa esse primeiro retorno. Para recuperar os percentis, conferimos de novo o mesmo bloco, inclusive instante de recebimento, fechamento e arquivo. Uma alteração em outra estação elimina o bloco. Isso pode favorecer situações estáveis. O relógio do coletor não certifica a emissão do fornecedor nem a publicação antecipada do recibo.
- **Histórico retrospectivo** (`retrospective`). A primeira resposta elegível com P50 e percentis disponíveis em ordem vem de [wn_reference.py](wn_reference.py). Exigimos também os outros quatro percentis da mesma resposta. Se faltou um, uma revisão posterior não preenche a lacuna. A emissão é desconhecida. Uma série recuperada depois do evento pode diferir muito daquela disponível antecipadamente.

As duas amostras podem se sobrepor. Não some suas contagens. A janela tem até 30 dias, com corte exclusivo limitado a 29/03/2027 às 00h UTC. A retrospectiva exclui as horas anteriores à implantação das fotografias em 19/12/2026 às 16h UTC. O registro aberto deve ter sido gerado antes do início da hora e até 30 minutos após a decisão. Usamos a última fotografia elegível. Para os recibos, também exigimos o mesmo painel e diferença de até 30 minutos entre as decisões. Uma rodada mais recente fora dessa vizinhança não substitui a contemporânea. O código não refaz previsões antigas.

O campo `measured` conta medições válidas do INMET, do complemento NOAA GHCNh e do Cemaden, cujos dados são provisórios. Nos recibos, o denominador se restringe às tentativas com prazo vencido, inclusive as sem assinatura. Na retrospectiva, inclui as medições da janela, mesmo sem fotografia. `common` exige medição, mediana do Caminho, volume best_match do Ponto e cinco percentis. `outside` e `excluded` mostram perdas de cobertura, inclusive de chuvas fortes. Cada exclusão recebe a primeira causa aplicável na ordem fotografia, volumes abertos, produto WeatherNext 3 e percentis incompletos. Leituras ausentes nunca contam como tempo seco.

## Detecção e custo dos sinais adicionais

A chuva começa em 0,2 mm na hora e a chuva forte em 6 mm, inclusive. Cada um desses limites se aplica diretamente à média, ao percentil ou ao volume escolhido. O Caminho também tem um contraste com a chance arquivada para cada evento a partir de 30%. O Ponto usa o volume da previsão principal. Em `either_app`, basta um sinal do Caminho a 30% ou do volume do Ponto, exigindo ambos os dados disponíveis. Essas comparações não reproduzem todas as regras do celular.

Cada linha de `events.*.contrasts` mantém apenas os pares com ambos os sinais definidos. `reference` e `wn3` incluem as duas matrizes de acertos e erros.

| Pergunta | Contagem |
|---|---|
| O que ganharia aceitando qualquer um dos sinais? | `rescued` chuvas só com sinal do WeatherNext 3, ao custo de `extra_false` falsos adicionais. |
| E se a referência fosse substituída? | Além dos efeitos anteriores, `lost` acertos exclusivos da referência seriam perdidos e `avoided_false` falsos exclusivos seriam evitados. |
| Quanto os dois cobrem? | `both` acertos conjuntos e `neither` perdas conjuntas. |

`heavy_cases` traz horário final UTC, estação, medição e sinais de 6 mm. P90 pode superar 6 mm e ainda ficar muito abaixo do que choveu. A detecção pelo limiar e a inclusão do volume observado na faixa P10–P90 respondem a perguntas distintas. `breakdown` separa o contraste P90 com o Caminho a 30% por rede, região, versão e antecedência da fotografia aberta até o início da hora. Essa antecedência não data a emissão do WeatherNext 3. Estações vizinhas e horas consecutivas podem medir a mesma tempestade.

## Volumes, conjuntos e faixas

- `intensity_support` exige a média do WeatherNext 3 e as quatro previsões determinísticas abertas além dos pares comuns. `intensity` mostra erro absoluto médio e viés em mm, geral e condicionado às ocorrências medidas. `gains` compara o erro do WeatherNext 3 menos o da referência em cada par. Diferença média negativa indica menor erro na amostra. Uma previsão sempre seca pode ter bom erro geral quando há pouca chuva. Escolher apenas as horas chuvosas também distorce a comparação se o custo dos falsos avisos for ignorado.
- `ensemble_support` exige os três conjuntos completos, ECMWF com 51 membros, GFS com 31 e ICON com 40. Calculamos quantis empíricos de cada família e de uma mistura com um terço de massa por família, repartida igualmente entre seus membros. O quantil é o primeiro valor cuja massa acumulada alcança o nível. O máximo de qualquer membro serve de comparação exploratória. Os 122 membros não são observações independentes. Para o WeatherNext 3 só temos a média e os percentis divulgados.
- `distributions` compara a perda quantílica média (*pinball*) nos níveis 10, 25, 50, 75 e 90. Menor perda é preferível para o mesmo nível nos mesmos pares. As faixas inclusivas P10–P90 e P25–P75 mostram largura média, cobertura, medições acima e abaixo e cobertura entre chuvas fortes. Muitos zeros podem aumentar a cobertura mesmo quando os volumes fortes ficam fora. `wn3` repete essas métricas em todos os pares comuns.
- `events.*.bounds` agrupa ocorrências por intervalos nominais de excedência. Sob quantis exatos, se P75 fica abaixo de 6 mm e P90 alcança 6 mm, a fração correspondente a 6 mm ou mais fica entre 10% e 25%. Se até P90 fica abaixo, a faixa vai de 0% a 10%. Se P10 já alcança o limite, vai de 90% a 100%. Arredondamento e convenções de interpolação podem deslocar esses limites. Mostramos a frequência observada em cada grupo. Os intervalos não são chances calibradas nem intervalos de confiança. Não usamos pontos médios, Brier ou membros artificiais para o WeatherNext 3.

## Reprodução local

Use uma cópia de `lab-open-data` com `data`, `benchmarks` e `experiments`. O programa lê somente o arquivo local. Para repetir um corte, acrescente `--as-of` com data e hora ISO 8601 com fuso.

```sh
python3 -m unittest lab.test_wn_skill lab.test_wn_direct
python3 -m lab.wn_skill --data "$DATABASE/data" --output "$DATABASE/reports"
```

Medições do INMET, Cemaden/MCTI e NOAA. Google DeepMind WeatherNext 3 via [Open-Meteo](https://open-meteo.com/). Dados históricos sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), com horários alinhados e métricas calculadas pelo laboratório.

© 2024-6 Google LLC, whose machine learning models were used to create the experimental data made available under the following licence terms https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended for experimental modelling only and is not intended, validated, or approved for real world use.

## Comparação futura por região

Desde as 23 UTC de 20/12/2026, o relatório reserva uma seção para os [coeficientes regionais](retrospective/regional-frozen.json) fixados antes da [prova dos sábados](retrospective/REGIOES.md). Só são elegíveis recibos e previsões abertas registrados a partir desse instante. O WeatherNext 3 isolado tem o mesmo limite de 45% nas duas versões. Na combinação com GFS Seamless o limite é 46% na versão nacional e 45% na regional. A janela temporal e a máscara de verificação são as mesmas dentro de cada comparação. O JSON registra as diferenças de falsos avisos, perdas e Brier no total e por região em `verified.shadow.regional`. A comparação continua experimental.
