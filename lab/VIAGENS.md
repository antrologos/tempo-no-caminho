# Qual método avisaria melhor antes da viagem?

[Placar atualizado](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/journey-skill.md) · [Contagens completas](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/journey-skill.json) · [Trajetos e horários](ROTA.md)

A pergunta é se outro método evitaria falsos avisos e perdas nas **mesmas viagens completas**. A comparação é descritiva. Cada viagem simulada reúne duas ou três passagens em instrumentos públicos. Não há GPS, trajetos pessoais, tráfego, som, API paga ou modificação dos avisos nos aplicativos.

## Separação temporal

- Simulamos uma saída em cada hora UTC nos [dez percursos originais](ROTA.md) e nos [14 adicionais](ROTAS_ADICIONAIS.md). Os 52 instrumentos e os deslocamentos de zero a cinco horas permanecem fixos. A observação de uma parada em +2 h cobre o intervalo de +2 h a +3 h. Só entram saídas cujo último intervalo terminou estritamente antes do corte. Não avaliamos o espaço entre instrumentos.
- O piloto começa em 19/12/2026 às 16h UTC, primeira partida horária após a disponibilidade das fotografias das duas redes. As saídas anteriores a **21/12/2026 às 00h UTC** permanecem exploratórias. A partir desse marco, também exigimos decisão da previsão e registro do recibo desde o marco. A última data de análise é o corte exclusivo de 29/03/2027 às 00h UTC. A série é cumulativa até esse limite.
- Em cada passagem usamos o mesmo lote selecionado para o Caminho aberto em [route_eval.py](route_eval.py). A fotografia deve ter sido gerada em até 30 minutos da decisão, antes da próxima partida regular e antes da saída efetiva. A rodada principal tem até seis horas de idade. A reserva compatível pode chegar a 12 horas, conservando hora, instrumento e versão do motor. Um zero válido não ativa a reserva. Se as redes principais têm versões incompatíveis, a viagem não é pontuada. Uma rodada recebida durante o percurso fica de fora mesmo em passagens posteriores.
- Em `pilot` e `forward`, o Caminho usa as probabilidades arquivadas na ocasião. Uma seção separada, `current_replay`, reexecuta [o cálculo aberto atual](operational.cjs) somente nos insumos do piloto e com o relógio da rodada original. Essa reconstrução pode mudar conforme o código. Ela não comprova um aviso real. As mesmas viagens podem aparecer no piloto e na reexecução, por isso não some as contagens.
- As medições usam a mesma estação e o fim exato da hora, com as regras do INMET, do complemento GHCNh da NOAA e do Cemaden. Os dados do Cemaden são provisórios. Correções tardias podem alterar resultados. Faltas e leituras rejeitadas não são zeros.

## Regras fixas

| Fonte | Entrada por passagem | Corte para pelo menos 0,2 mm | Corte para pelo menos 6 mm |
|---|---|---:|---:|
| Caminho aberto | Probabilidades do motor no ponto | 30% | 30% |
| Pesos iguais | Média das probabilidades de três conjuntos completos, ECMWF, GFS e ICON | 30% | 30% |
| GFS Seamless | Volume horário e pico da janela de cinco previsões | 33% | 30% |
| WeatherNext 3 | Média e P90 | 45% | 30% |
| GFS Seamless e WeatherNext 3 | Entradas do GFS e média do WeatherNext 3 | 46% | 30% |

Os três últimos usam os [ajustes nacionais congelados](retrospective/frozen.json). Para chuva forte, multiplicamos a probabilidade de chuva pela probabilidade condicional de atingir 6 mm se chover. O GFS Seamless fornecido pelo Open-Meteo pode divergir do GFS NOAA do treino. A janela de duas horas antes a duas depois exige cinco previsões válidas na mesma estação e no mesmo lote. Todas devem começar depois da decisão aberta. Isso pode excluir saídas próximas à coleta.

O WeatherNext 3 exige o último recibo anterior à **partida** para cada hora de passagem. A decisão da previsão aberta deve estar a até 30 minutos desse registro. Conferimos os dez locais e oito campos do bloco com o primeiro retorno histórico elegível, recebido pelo menos uma hora após o término. Um bloco alterado, incompleto ou sem confirmação não é trocado por uma revisão posterior. A confirmação pode favorecer tempo estável. A janela de seis horas dos [recibos](EXTERNAS.md) limita a cobertura dos percursos longos. O horário do fornecedor é desconhecido.

## Como interpretar

Cada método sinaliza uma viagem se **qualquer parada** atingir ou superar seu corte. O evento exige o volume medido em pelo menos uma parada. Não somamos probabilidades nem supomos independência entre pontos. As regras simplificam o comportamento da interface.

Para cada evento e candidato, exigimos as duas previsões e a medição em **todas** as passagens. A interseção pode variar por candidato. O JSON separa a interseção simultânea dos cinco métodos em `all_common`. As seções `by_route`, `by_region`, `by_panel`, `by_schedule`, `by_release` e `by_engine` são recortes sobrepostos. O painel adicional foi escolhido considerando a disponibilidade dos instrumentos. Diferenças de cobertura e de quantidade de paradas podem influenciar a comparação.

- A cobertura divide viagens comuns pelas saídas encerradas. A disponibilidade de medição e de cada previsão é mostrada em separado. `stop_gaps` contabiliza motivos de falta por passagem. Uma janela incompleta de GFS pode coincidir com a falta de recibo.
- O risco observado sem aviso divide as perdas pelas viagens sem sinal. Pode variar quando o candidato altera quais viagens ficam sem sinal. O Brier avalia as probabilidades **por passagem** nas viagens completas.
- Um aviso em outro ponto ainda pode acertar a ocorrência na viagem. `hits_without_shared_stop` revela esses casos. `changes` contabiliza chuvas resgatadas, acertos perdidos, falsos acrescentados e evitados.
- Para cada contraste nacional, reamostramos blocos de 14 dias UTC de partida ancorados no marco de dezembro. Todas as rotas, métodos e passagens do bloco permanecem juntos. Fazemos 4.000 sorteios com reposição e semente 20261221. Cada réplica divide a diferença de contagens do candidato menos o Caminho pelo total de viagens comuns sorteadas e multiplica por mil. Os intervalos percentis bilaterais de 97,5% separam os dois erros. Exigimos seis blocos com pares e, para o respectivo erro, pelo menos dois blocos com viagens chuvosas ou dois com viagens secas. A correção para os dois erros não controla todas as comparações entre candidatos e recortes. Horas vizinhas podem compartilhar tempestades ou rodadas. A análise não declara vencedor nem autoriza promover um candidato.

## Reprodução sem rede

Use uma cópia do ramo de dados com `data`, `benchmarks` e `experiments`. Os arquivos de saída são `journey-skill.md` e `journey-skill.json`. Para reproduzir o primeiro corte do [acervo ba6c6a4](https://github.com/antrologos/tempo-no-caminho/tree/ba6c6a4) acrescente `--as-of 2026-12-20T20:44:25Z`. A assinatura do motor identifica a versão usada na reexecução.

```sh
python3 -B -m unittest lab.test_journey_skill
python3 -B -m lab.journey_skill --data "$DATABASE/data" --output "$DATABASE/reports"
```

Dados da Open-Meteo, ECMWF, NOAA, DWD, Met Office, INMET e Cemaden/MCTI. Estatísticas históricas do Google DeepMind WeatherNext 3 via Open-Meteo. [Atribuição e limites de uso](EXTERNAS.md).


## Quando a decisão ajuda

O [guia internacional de verificação de previsões](https://jwgfvr.github.io/forecastverification/) separa qualidade e valor da decisão. Para a tabela de chuva usamos o modelo simples de custo e perda. Se uma ação protege a viagem toda, custa C e evita uma perda L, seguir o aviso custa C vezes o número de avisos mais L vezes as perdas de chuva. Agir sempre custa C vezes o total de viagens. Nunca agir custa L vezes as viagens chuvosas. Para ganhar das duas políticas fixas, C/L precisa superar a frequência de chuva nas viagens sem aviso e ficar abaixo da frequência nas viagens com aviso. Os pontos de igualdade são empates e os valores apresentados são arredondados.

Se todos ou nenhum recebem sinal, não existe vantagem estrita sobre as duas políticas. Não estimamos os custos de uma pessoa, a eficácia de uma ação ou os benefícios de um desvio. Um aviso no trecho errado ainda pode ajudar quem leva uma capa para a viagem inteira, mas pode ser inútil para quem precisa mudar a velocidade em um trecho. O diagnóstico vale só para a amostra com dados completos.
