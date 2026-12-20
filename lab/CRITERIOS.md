# Quando uma correção de chuva merece revisão científica?

O ensaio `br-rain-v1` mede se uma correção teria melhorado as probabilidades registradas pelo laboratório antes de cada hora. **Nenhuma pontuação instala pesos nos aplicativos.** Um resultado favorável encaminha o candidato para análise humana. O código de avaliação está em [shadow_review.py](shadow_review.py) e os casos sintéticos em [test_shadow_review.py](test_shadow_review.py).

## Calendário fixado antes da comparação

Todos os limites usam UTC e o início da hora prevista.

| Etapa | Período | Uso dos dados |
|---|---|---|
| Exploração | 21/12/2026 até 28/03/2027, inclusive | Interpretação descritiva. O ajuste usa até 90 dias de dados anteriores a cada corte de treino. |
| Confirmação | 29/03/2027 até 26/09/2027, inclusive | 26 semanas completas. O ajuste fica congelado no início da janela. Nenhum placar parcial entra no relatório. |
| Fechamento | 04/10/2027 às 00h00 | Uma leitura, com sete dias para chegada de medições. Uma execução atrasada usa o mesmo corte. |

O coletor guarda o protocolo e a identificação do código, seleciona as previsões emitidas em tempo hábil, valida os horários e restringe as observações às disponíveis antes do corte. O avaliador recebe datas diárias e depende dessas verificações para a hora exata. A chamada sem corte deixa a confirmação fechada. Um corte posterior ao previsto retorna `requires_frozen_cut`. O responsável pela execução deve reproduzir a foto dos dados do fechamento.

O código permite reproduzir a leitura única com o mesmo acervo congelado. Trocar hipóteses, pesos, período, versão dos métodos ou critérios depois de ver o resultado exige um novo protocolo com dados futuros reservados. Horas de exploração nunca entram na confirmação.

## O que entra na conta

Cada alvo é avaliado separadamente em milímetros acumulados em uma hora.

| Alvo | Observação positiva |
|---|---|
| Tempo no Caminho, chuva | 0,2 mm ou mais |
| Tempo no Caminho, chuva forte | 6 mm ou mais |
| Tempo no Ponto, chuva | Mais de 0,1 mm |

A unidade é uma estação em uma hora. O coletor seleciona uma emissão elegível para cada par, mesmo que a mesma hora tenha sido prevista várias vezes. A avaliação requer a probabilidade original do aplicativo e uma medição válida do evento. Cada unidade elegível tem o mesmo peso. Ausência de medição ou de previsão original fica no inventário de lacunas. Uma estação sem observação jamais conta como hora seca.

O denominador de cobertura de cada candidato é o conjunto dessas unidades elegíveis, incluindo as que o candidato deixou sem resposta. O relatório registra quantas faltaram e quantas dessas faltas coincidiram com o evento. A cobertura é condicional à disponibilidade da medição e da previsão original. Ela não mede a porcentagem de viagens atendidas, a disponibilidade da rede nem o acerto em estradas entre estações.

Os candidatos são o ajuste bayesiano hierárquico, a regressão logística e a combinação ponderada de três famílias. Cada um enfrenta três referências previamente definidas.

- `app` usa a probabilidade operacional para o mesmo alvo.
- `base_rate` usa a frequência histórica suavizada do treino. O treino equilibra dias e regiões.
- `equal` é a média simples das probabilidades de ECMWF, GEFS e ICON, disponível quando as três estão presentes.
- A hipótese `dry` de 0% constante serve apenas para diagnóstico de eventos raros.

Cada contraste usa exatamente as estações e horas nas quais os dois lados responderam. Consulte `n` de cada comparação antes de comparar números de linhas diferentes. A diferença com retorno ao aplicativo, `delta_brier_with_app_fallback`, atribui ganho zero em cada abstenção e divide a soma pelas oportunidades totais. A confirmação exige resposta do candidato em todas as oportunidades.

## Leitura dos resultados

O Brier é a média de `(probabilidade − evento)²`, com probabilidade entre 0 e 1 e evento igual a 0 ou 1. Quanto menor, melhor. `delta_brier` é a pontuação do candidato menos a da referência. Valor negativo favorece o candidato. Denominador vazio gera `null`.

O corte experimental de 30% inclui a igualdade. Um alarme falso ocorre quando se atinge o corte e o evento não acontece. Uma perda ocorre quando a previsão fica abaixo do corte e o evento acontece. A fração de alarmes falsos usa os alertas emitidos como denominador. A taxa de perdas usa todas as ocorrências observadas. Essas contagens simulam uma decisão comum a todos os métodos. Os alertas reais do celular têm regras próprias.

O intervalo de incerteza usa reamostragem com reposição de semanas UTC inteiras, da segunda-feira ao domingo. Todas as estações e horas de uma semana são sorteadas juntas, preservando dependências dentro do bloco. Cada réplica divide a soma das diferenças de erros pela quantidade de pares sorteados. A semente é 20261221. Abaixo de oito blocos pareados, o intervalo fica ausente. Os recortes por região e antecedência são diagnósticos sem testes adicionais.

A exploração usa 2.000 réplicas e percentis de 95%. A confirmação usa 40.000 réplicas por contraste principal e apresenta o intervalo de 95% e o ajustado. A correção de Bonferroni divide 0,05 por **27 contrastes** (três alvos × três candidatos × três referências), em duas caudas. O número de contrastes permanece fixo mesmo se faltarem dados. Os percentis são aproximados. Reamostrar milhares de vezes não cria novas semanas independentes. Sistemas meteorológicos podem persistir além de uma semana e as estações do ano têm distribuições diferentes.

## Condições para solicitar revisão

São salvaguardas pré-definidas para este ensaio. Não equivalem a um cálculo de poder estatístico.

| Critério | Conjunto nacional | Cada região e cada faixa de antecedência com dados |
|---|---:|---:|
| Pares originais com medição | ≥ 1.000 | ≥ 100 |
| Dias com dados | ≥ 56 | ≥ 20 |
| Semanas com dados | ≥ 8 | ≥ 4 |
| Estações com dados | ≥ 10 | ≥ 2 |
| Estações com eventos | ≥ 5 | ≥ 2 |
| Ocorrências e não ocorrências, separadamente | ≥ 50 de cada | ≥ 10 de cada |
| Dias com ocorrências e dias com não ocorrências | ≥ 12 de cada | ≥ 4 de cada |
| Fração máxima de pares de uma estação | 25% | 65% |
| Fração máxima de ocorrências de uma estação | 35% | 80% |

O conjunto nacional precisa incluir as cinco regiões brasileiras. A confirmação também exige cinco dias ou mais com dados em **cada uma das 26 semanas**. As faixas de antecedência vão de 0 a 6, de 6 a 18, de 18 a 48 e de 48 a 72 horas, com limite superior exclusivo. A última emissão elegível tende a concentrar casos nas primeiras faixas. Uma faixa ausente não recebe conclusão.

No fechamento, todas as condições abaixo precisam valer simultaneamente para o mesmo candidato e alvo.

1. Superar os mínimos de dados nacionais, regionais e por antecedência.
2. Responder a 100% das oportunidades e dispor de pares com cada referência em pelo menos 95% das oportunidades.
3. Manter o limite superior do intervalo ajustado da diferença de Brier estritamente abaixo de zero frente a cada uma das três referências.
4. Evitar qualquer aumento no Brier, no número de alarmes falsos e no número de perdas em relação ao aplicativo, tanto no agregado quanto em cada região e faixa representadas.

`blocked_by` registra os motivos de bloqueio. `insufficient_support` indica insuficiência nacional. Uma amostra nacional suficiente pode mesmo assim ter bloqueios regionais ou dos candidatos. `descriptive_only` identifica o acompanhamento exploratório. A confirmação fechada mostra `locked`. A confirmação aberta pode ser insuficiente, inconclusiva (`inconclusive`) ou pedir análise (`scientific_review`). Em todos os casos `publish_allowed` permanece falso.

Antes de decidir sobre qualquer alteração, a revisão científica deve examinar a disponibilidade das medições, a representatividade dos locais, a dependência entre semanas, a estabilidade por estação do ano, a sensibilidade ao corte de alerta e o tamanho prático do benefício. Contagens regionais sem piora observada não provam equivalência. O ensaio não autoriza extrapolação para outros países, outras variáveis meteorológicas ou trechos de estrada sem medições.
