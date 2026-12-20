# Sinais de chuva intensa

O [placar do laboratório](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/storm.md) testa se um sinal de convecção permite reconhecer horas com **pelo menos 6 mm** mesmo quando os quatro modelos detalhados indicam menos. A [tabela de casos e lacunas](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/storm.json) inclui as medições e os campos de cada modelo nas ocorrências com registro.

Trata-se de uma previsão experimental de ocorrência ou ausência. Poucas horas de chuva forte não sustentam uma calibração local de probabilidades. Nenhuma saída modifica os aplicativos. Não há ajuste de pesos, acesso a chaves, uso de previsões do Google nem nova consulta meteorológica.

## Como se forma o sinal

O ponto de partida é a previsão do modo aberto do Tempo no Caminho, na [fotografia operacional](OPERATIONAL.md) de cada estação. A referência simula um aviso ao atingir 30% de chance de pelo menos 6 mm na hora. As regras do celular podem diferir.

O candidato mantém esse aviso e acrescenta um quando **ao menos dois dos quatro modelos** satisfazem todas as condições abaixo. Cada modelo precisa atendê-las individualmente, na mesma rodada e no horário final do intervalo.

| Campo da Open-Meteo | Condição experimental | Interpretação |
|---|---|---|
| CAPE | ≥ 1.000 J/kg | Energia potencial disponível para a convecção, indicador de instabilidade |
| Temperatura e ponto de orvalho a 2 m | Ponto de orvalho ≥ 16 °C e umidade relativa ≥ 70% | Ar úmido próximo à superfície |
| Código do tempo | 80, 81, 82, 95, 96 ou 99 | Pancadas de chuva ou trovoada, inclusive com granizo |

A umidade relativa em fração usa a aproximação de Magnus sobre água líquida. Com temperatura T e ponto de orvalho D em °C, calculamos `exp(17,625 × [D/(243,04+D) − T/(243,04+T)])`. Limitamos o resultado a 100% e toleramos até 0,2 °C de excesso de D sobre T por arredondamento. Esses dados representam o ambiente previsto na hora. A CAPE pode diminuir depois que a convecção começa. Umidade à superfície não descreve toda a coluna atmosférica.

ECMWF, GFS, ICON e UKMO compartilham informações. O número de modelos que concordam não fornece uma chance. O produto automático `best_match` poderia duplicar um dos quatro e fica fora da contagem. Os códigos de pancadas disponíveis na coleta identificam o tipo de tempo previsto. Eles não fornecem um volume separado de chuva convectiva. O ensaio reutiliza as nove variáveis já pedidas e conserva as cotas da [coleta](README.md).

Os limiares são hipóteses de trabalho. Uma atmosfera favorável pode não gerar chuva e uma célula pode passar longe do instrumento. A medição de 6 mm em uma hora inclui também chuva de outras origens. Este ensaio não certifica ocorrência de tempestade elétrica.

## Raios e evolução da chuva estimada pelo satélite

O cálculo adicional cruza os sinais anteriores com o ensaio imediato `imediato-v1` nas **horas cheias**, para o mesmo instrumento e intervalo de 60 minutos. A regra combinada está no arquivo [storm_model.py](storm_model.py). Cada emissão do ensaio de chuva intensa guarda o resumo SHA-256 dessa regra. As duas fontes são registradas antes do início do intervalo. A combinação é calculada posteriormente para comparação e fica separada do resultado principal.

Mantemos o sinal principal. Se apenas um modelo satisfizer as três exigências, a combinação também indica risco quando **ambas** as condições locais ocorrerem.

- Pelo menos um flash óptico detectado pelo GLM em até 20 km na janela de dez minutos do boletim completo e recente. Um flash pode ser intranuvem.
- O [deslocamento validado](ADVECCAO.md) entre três imagens do GOES-19 projeta pelo menos 1 mm na hora e supera a projeção de taxa local constante. O sinal procura precipitação em aproximação. O produto [RRQPE](GOES_RAIN.md) estima chuva sob as nuvens. Ocorre aí uma limitação importante, pois a evolução direta da altura ou temperatura do topo das nuvens permanece sem avaliação.

A tabela conjunta também retira uma exigência de cada vez. Todos os métodos usam apenas os pares com as duas fontes do GOES-19 disponíveis, movimento validado e persistência calculável. Um arquivo ausente, um boletim parcial ou um cálculo de movimento inconclusivo não indica céu limpo. O sinal principal continua disponível de forma independente.

## Cronologia, lacunas e comparação

1. O laboratório lê a rodada mais recente elegível para cada estação e hora antes de consultar medições. Reutiliza as [verificações de extremos](EXTREMES.md) para o lote, a fotografia, as três famílias de conjuntos e a data de geração. A fotografia precisa ter sido produzida em até 30 minutos após a decisão.
2. A rotina fecha as previsões para as duas próximas horas completas, pelo menos cinco minutos antes da primeira. Grava uma única emissão por janela em `experiments/storm/storm-v1/issues`. Quando há sobreposição, a última emissão substitui a anterior por inteiro para aquela hora, inclusive nas lacunas.
3. A reconstrução inicial termina na primeira hora experimental ou às 00h UTC de 21/12/2026, o que ocorrer antes. Essa reconstrução usa os sinais arquivados antes da hora, com regra formulada posteriormente. O placar prospectivo usa apenas previsões efetivamente registradas. Ambos cobrem até 30 dias. A verificação para no início da [confirmação reservada](CRITERIOS.md), em 29/03/2027.
4. Uma hora só pontua depois de encerrada e com medição válida do INMET ou do Cemaden no próprio instrumento. Valem as regras operacionais de revisão, rejeição, intervalo e complemento pela NOAA na mesma estação. Os dados do Cemaden são provisórios. A falta de medição não equivale a tempo seco. Uma previsão pendente não conta como perda.
5. Cada tabela compara a interseção dos métodos nela exibidos. A retirada de uma exigência preserva a mesma amostra completa dos quatro modelos. O recorte de volumes abaixo de 6 mm seleciona as horas pelos volumes previstos antes de conhecer o desfecho. Assim também entram os falsos avisos. A comparação adicional com a média dos três conjuntos requer todos os membros das três famílias.

Em `storm.json`, `calendar` mostra o universo de estações e horas, `gaps` contabiliza ausências, `agreement` reúne frequências por grau de concordância e `cases` permite inspecionar episódios. `primary`, `below_threshold`, `ablation`, `equal`, `joint` e `joint_below_threshold` têm denominadores próprios. A detecção divide acertos pelas ocorrências, a fração de falsos avisos divide alarmes falsos pelos avisos emitidos e o índice de sucesso crítico divide acertos pela soma de acertos, perdas e alarmes falsos. Sem denominador o indicador fica nulo. Estações e horas próximas podem representar o mesmo episódio.

## O que mostrou a reconstrução inicial

No arquivo disponível em 20/12/2026 às 17h27min38s UTC, 1.667 das 2.250 combinações de estação e hora tinham medição pareada. Houve 13 ocorrências de pelo menos 6 mm em sete estações, distribuídas em dois dias UTC. O corte experimental do Caminho e o candidato combinado perderam todas as 13. O sinal adicional gerou 17 falsos avisos.

Em 1.660 pares nenhum dos quatro modelos detalhados chegou a 6 mm. Nesse recorte houve 12 ocorrências, todas perdidas pelo candidato, e 16 falsos avisos. Na amostra completa, retirar a exigência de umidade recuperou duas ocorrências e produziu 28 falsos avisos. Retirar a exigência de pancadas ou trovoadas recuperou seis e produziu 620 falsos avisos.

Essa leitura inicial não demonstra benefício. A regra ficou inalterada para o teste com novas horas. O cruzamento com o GOES-19 requer registros futuros e não participou dessa reconstrução.

## Reprodução

Use o ramo de dados `lab-open-data` em `DATABASE`. O fluxo normal, depois de `lab.operational`, registra previsões novas e atualiza os relatórios. A opção `--nowcast` recebe a pasta do experimento imediato no ramo `lab-imediato` e pode ser omitida quando indisponível.

```sh
python3 -m unittest lab.test_storm
python3 -m lab.storm --data "$DATABASE/data" --output "$DATABASE/reports" \
  --nowcast "$NOWCAST/experiments/imediato-v1"
```

Para apenas avaliar sem emitir, acrescente `--as-of` com instante ISO 8601 e fuso. O histórico experimental é procurado em `experiments` ao lado do diretório de relatórios. A rotina verifica as assinaturas dos registros e rejeita mudanças da regra congelada. Uma alteração científica requer outra versão do ensaio.
