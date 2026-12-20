# Calibração de temperatura, umidade e vento no laboratório

O ensaio `surface-emos-2` verifica se uma calibração estatística melhora as previsões nas estações brasileiras do INMET. Há duas perguntas separadas. **O valor típico ficou mais próximo da medição?** **O sistema detectou os extremos sem multiplicar falsos avisos?** Uma melhora da temperatura central ou do erro médio das rajadas pode coexistir com mais eventos perdidos.

A rotina lê o arquivo local, sem chave de API, chamadas de rede ou alteração nos aplicativos. O relatório é exploratório e sempre registra `publish_allowed=false`. Os critérios abaixo servem para monitorar os próximos lotes. O pequeno acervo usado no desenvolvimento já foi examinado e não constitui uma confirmação independente.

## Reprodução

A partir da raiz do código, com as dependências de `lab/requirements.txt`, use a pasta de dados da branch `lab-open-data`. O primeiro comando reproduz o recorte inicial de 20/12/2026. Remova `--as-of` e seu argumento para avaliar até o instante corrente.

```sh
python3 -m lab.science.surface_emos --data "$DATABASE/data" --output "$DATABASE/reports" --as-of 2026-12-20T20:44:00Z
python3 -m unittest lab.science.test_surface_emos
```

Os arquivos `surface-emos.md` e `surface-emos.json` contêm o resumo e os detalhes. O JSON identifica o corte e a versão do protocolo. O campo `inputs_sha256` resume a lista ordenada dos tipos, horários e hashes dos lotes selecionados. Para reproduzir a análise, preserve também as revisões exatas do código e da branch de dados.

## Dados comparáveis

Cada caso pertence a uma estação, uma hora de validade UTC e uma variável. A previsão aberta do Open-Meteo usa ECMWF IFS, GFS Seamless, ICON Seamless e UKMO Seamless. O produto `best_match` é controle separado e pode repetir o IFS. A contagem `best_equals_ifs` mede essa coincidência. Os quatro produtos compartilham informações e têm erros correlacionados. Não há Google Weather ou WeatherNext neste ensaio.

| Variável | Alvo e elegibilidade | Evento de teste |
|---|---|---|
| Temperatura | Ar a 2 m previsto para a hora da medição | ≥ 35 °C |
| Ponto de orvalho | Valor a 2 m previsto para a hora da medição | ≥ 24 °C |
| Umidade relativa | Estimada para cada modelo com temperatura e orvalho por Magnus sobre água líquida. Compara-se à umidade informada pelo INMET | ≤ 30% |
| Vento | Velocidade prevista a 10 m na hora cheia, comparada à média dos dez minutos anteriores. A previsão deve estar disponível antes ou no início dessa média | ≥ 35 km/h |
| Rajada | Máximo da hora anterior, com previsão disponível até o início dessa hora | ≥ 35, ≥ 45 e ≥ 60 km/h |

A unidade dos erros de umidade é o ponto percentual. O suporte temporal do vento de grade difere da média do instrumento. A estação é identificada pelo painel, código WMO, WIGOS e posição, exigindo distância e diferença de altitude registradas iguais a zero. Esse controle verifica a identificação do alvo. Permanece o erro de representatividade da célula da previsão e da exposição local do sensor.

A observação aceita é SYNOP automática do INMET via WIS2, na hora exata. Um boletim parcial só participa pelas variáveis válidas. Ausência, rejeição e retirada não se convertem em zero. Valem os manifestos, verificações de qualidade, horários de obtenção, publicação e integridade de [archive.py](science/archive.py). Somente lotes regulares do painel de estações entram. Uma previsão meteorológica adicional destinada à operação fica fora.

## Separação cronológica

1. O corte diário é 09h UTC. A janela de 24 horas define quais **decisões** entram no teste. As validades e os boletins podem atravessar as 09h seguintes. O relatório móvel abrange até 28 dias de decisões e a fração em curso.
2. Cada previsão deve estar disponível antes da validade e respeitar o início do período observado. O limite do arquivo é 72 horas entre decisão e validade. A última decisão elegível é escolhida antes de consultar a medição ou a completude. Um membro ausente nessa decisão impede o par, sem voltar à rodada anterior.
3. Cada treino exige decisão nos 14 dias imediatamente anteriores ao corte, com validade e disponibilidade do boletim também estritamente anteriores ao corte. Decisões de teste começam no corte. Uma validade às 09h é avaliada no dia da decisão que a previu. Nunca se usa no treino uma medição ou revisão recebida no corte ou depois dele.
4. A referência de teste aceita boletins disponíveis antes do menor entre o instante do relatório e a validade mais 48 horas. A maior sequência BUFR conhecida até esse limite prevalece. Empates usam a recepção mais recente. Uma retirada válida substitui o valor. Revisões posteriores podem alimentar um treino futuro. Uma janela de decisões fecha apenas após as 72 horas máximas de previsão mais as 48 horas de espera pelo boletim. Validades futuras ainda não entram nos denominadores.
5. O painel principal mantém uma decisão por estação, validade e variável. Os painéis independentes em `horizons` mantêm a última decisão **dentro de cada faixa** e treinam ajustes próprios, inclusive para previsões mais antigas que seriam substituídas no painel principal. A mesma medição pode verificar mais de uma faixa. Por isso os totais não se somam. A antecedência vai da decisão ao início do período previsto, pois a hora da rodada de origem pode ser desconhecida. As faixas são 0 a menos de 6 horas, 6 a menos de 24 horas e 24 horas ou mais. Dentro de um painel, `by_lead` apenas estratifica os resultados desse próprio painel.

## Modelo e referências

Variante parcimoniosa de [Gneiting et al. (2005)](https://doi.org/10.1175/MWR2904.1) com quatro parâmetros por variável. Para a média M dos quatro membros e a variância amostral V com divisor três, a normal latente tem localização a + bM e variância c + dV. O ajuste nacional minimiza o CRPS médio do treino. Exige b e d não negativos e c de pelo menos 0,01 na unidade ao quadrado. Cada estação-hora vale um. O procedimento estima calibração e dispersão mantendo simetria entre os membros. Não estima pesos bayesianos nem preserva a dependência conjunta entre variáveis.

Vento e rajada usam censura em zero. Umidade usa censura em 0 e 100. A massa das caudas acumula nos limites, inclusive no cálculo do CRPS e dos quantis. O código integra a diferença quadrática entre a distribuição prevista e o degrau da medição, eliminando as integrais das caudas fora do suporte. A otimização BFGS projetada usa gradiente analítico e busca de Armijo. Em caso de degeneração ou falha de convergência a rotina se abstém.

- **Centro.** MAE, viés assinado como previsão menos observação e raiz do erro quadrático médio. O centro EMOS é a mediana após censura. Os controles incluem a mediana dos quatro, `best_match`, a média e o extremo conservador dos membros.
- **Distribuição.** O CRPS compara EMOS à distribuição discreta equiprovável e à normal sem ajuste com M e V, sob os mesmos limites físicos. Variância nula no controle equivale a uma massa pontual. Quanto menor o CRPS, melhor. A diferença relatada no JSON é EMOS menos controle.
- **Faixa.** Medem-se cobertura inclusiva P10–P90, largura, falhas acima e abaixo, e o escore de intervalo, igual à largura mais dez vezes a distância da observação à faixa. P10 e P90 brutos são o mínimo e o máximo. Com apenas quatro membros, mesmo a hipótese ideal de valores contínuos intercambiáveis com a medição daria cobertura de 3/5. O alvo nominal de 80% não serve como garantia.
- **Extremos.** Cada limiar é uma hipótese de estudo. Uma probabilidade de pelo menos 30% dispara o aviso simulado. Nas referências pontuais, atingir o limiar físico já dispara. O envelope usa o mínimo na baixa umidade e o máximo nos demais eventos. Medem-se acertos, falsos avisos, perdas, negativos corretos e, só para probabilidades, Brier médio. Denominadores vazios produzem `null`. Os avisos do aparelho dependem de outras regras.

## Proteções e incerteza

Ajustam-se apenas treinos com ao menos 200 pares, 12 horários distintos, três decisões e 20 estações, com variação na média, dispersão dos membros e alvo. Todos os controles compartilham o mesmo teste. `inventory` conta oportunidades, previsões completas, medições e pares mesmo quando não houve ajuste. `fitted` restringe a contagem às janelas efetivamente avaliadas.

As tabelas mostram os mesmos pares divididos pelas oportunidades das janelas avaliadas e, separadamente, pelas oportunidades totais. A proteção de amostra usa o segundo denominador. Amostras com menos de 14 dias fechados avaliados, 1.500 pares fechados, 20 estações nesses dias ou 60% de cobertura das oportunidades são sinalizadas. Dias em curso e oportunidades pareadas sem ajuste também ficam marcados. Extremos exigem adicionalmente 30 ocorrências, 30 ausências e sete dias com evento em janelas encerradas. Esses mínimos operacionais não demonstram significância.

O JSON discrimina regiões, cortes, horizontes, dias encerrados e horas com pelo menos 40 estações. Havendo dois ou mais dias fechados, informa o intervalo de diferenças médias de CRPS ao omitir um dia de teste por vez, mantendo os ajustes já realizados. Essa sensibilidade descreve a dependência de dias individuais. Para inferência será preciso um teste futuro independente, com muitas situações meteorológicas, blocos de tempo e espaço e controle das múltiplas comparações. O placar móvel por si só nunca autoriza mudanças na previsão ou nos alertas.
