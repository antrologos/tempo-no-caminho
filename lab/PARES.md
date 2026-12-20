# Chuva nas mesmas estações, horas e rodadas

O [comparativo aberto](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/paired.md) responde a duas perguntas. Quando a simulação do Caminho erra, a fonte principal do Ponto dá o mesmo sinal? E, nas horas que todas as fontes cobrem, quanto cada uma se aproxima da chuva medida? O [JSON](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/paired.json) detalha os resultados por fonte e por par de fontes.

Cada caso representa uma hora em um instrumento fixo. A simulação desconhece a viagem, o GPS e os avisos que uma pessoa viu. Chuva em uma rua pode não atingir um pluviômetro próximo. As comparações são descritivas e deixam `publish_allowed` em falso. Nenhum peso, aviso ou modelo de produção muda aqui.

## Como formamos os pares

Seguimos a [auditoria de chuva por estação](EXTREMES.md). Em uma janela de até 30 dias, `extremes.selected` escolhe a rodada mais recente para cada estação e hora inteira encerrada antes do corte. O cálculo precisa ter terminado antes da hora de chuva e até 30 minutos após a decisão. A seleção independe do resultado medido. Os arquivos, os instantes de disponibilidade e os valores de referência são conferidos antes da comparação. Um campo faltante na rodada escolhida continua ausente, mesmo que uma previsão anterior o contenha.

O [protocolo de observações](OPERATIONAL.md) exige o acumulado do mesmo instrumento na mesma hora UTC. O INMET pode ser complementado por retransmissão da NOAA na mesma estação. As medições do Cemaden são provisórias. Só entram valores válidos de 0 a 500 mm. A ausência de medição não conta como hora seca.

- `selected` conta registros antecipados elegíveis. `measured` conta quantos deles têm medição. A disponibilidade de cada fonte aparece em `available`, dentro desse segundo grupo.
- `common` só avalia horas em que **todas as fontes da tabela** tinham valor. Cada tabela tem sua própria interseção. Se faltou um membro do ECMWF, por exemplo, a comparação de todos os conjuntos perde a hora. A avaliação dos volumes pode conservá-la.
- `paired` compara cada alternativa com o Caminho nas horas comuns a esses dois cálculos. Em `rain.paired.point`, as duas linhas usam exatamente as mesmas medições. As bases de pares diferentes podem mudar. A comparação de sinais de chuva forte usa `heavy.intensity_pair`.
- `native` mantém a definição e a cobertura disponíveis para cada cálculo. `overlap` examina só os falsos avisos simulados do Caminho, separando os que tinham o dado do Ponto. Para avaliar o total de acertos e perdas, é preciso olhar também as outras horas.

## O que se compara

| Cálculo | Dado arquivado | Interpretação |
|---|---|---|
| Caminho aberto | `app.pop` e `app.p6` | Chance de pelo menos 0,2 mm e de pelo menos 6 mm em uma hora, calculadas na época da coleta para uma estação fixa. |
| Ponto principal | `best_match.provider_probability` | A [chance da Open-Meteo](https://open-meteo.com/en/docs) é de **mais de 0,1 mm** na hora. A [avaliação do Ponto](PONTO.md) preserva essa definição. A comparação comum também testa a chance original contra o limite de 0,2 mm, sem ajustá-la. Uma medição de 0,15 mm distingue esses critérios. |
| Conjuntos ECMWF, GFS e ICON | Fração de membros que atingem o volume | Exigimos, respectivamente, 51, 31 e 40 membros válidos. A média simples só entra com os três conjuntos completos e dá um terço a cada família. |
| Volumes | Mediana incondicional dos quatro detalhados do Caminho, ECMWF, GFS, ICON, UKMO e `best_match` | Precipitação da hora em milímetros, incluindo horas secas. Cada volume é testado também como decisão binária nos dois limites físicos. Um volume isolado não fornece uma probabilidade. |

A chance de pelo menos 30% define um aviso **simulado** no teste principal. Um aviso seguido de medição abaixo do limite é um falso aviso. Uma ocorrência abaixo do corte de chance é uma perda. O JSON inclui testes de sensibilidade a 10%, 25%, 30% e 60%. No Ponto, 25% e 60% separam frases sobre a chance. O resumo também pode priorizar outros riscos e levar em conta o volume.

Para chuva forte, o sinal do Ponto considera volume de pelo menos 6 mm ou código de tempo 65, 67 ou 82. Por cautela, essa análise exige ambos os campos. É uma aproximação do aviso de intensidade, avaliada contra a medição de pelo menos 6 mm. Os códigos são qualitativos. A contagem de cenários GFS dos detalhes permanece separada. Nenhum cenário acima do limite ainda permite que o instrumento registre chuva forte.

## Como ler as métricas

- **Brier** é a média do erro quadrático entre a chance em fração e a ocorrência 0 ou 1. Quanto menor, melhor na mesma amostra. Usamos como referência sempre prever tempo seco, sempre prever chuva e prever a frequência observada da própria amostra. A última depende das medições futuras e só serve de referência retrospectiva.
- **Calibração** compara chance média e frequência medida em faixas de dez pontos percentuais. O limite inferior entra na faixa, o superior entra na seguinte e 100% entra na última. O desvio absoluto médio pondera cada faixa pelo número de casos. O campo `zero` também separa os zeros exatos. Medir calibração não recalibra o modelo.
- **Área ROC** mede com que frequência a chance de uma hora chuvosa supera a de uma hora seca, com meio crédito nos empates. **Precisão média** pondera a fração de acertos entre avisos pelo ganho em detecção ao baixar o corte, agrupando os empates. Compare-a com a frequência do evento. Sem as duas classes, essas métricas ficam ausentes.
- **Erro absoluto médio** mede a distância média em milímetros. O viés usa previsão menos medição. Prever sempre zero é uma referência importante quando muitas horas são secas.

Horas e instrumentos próximos podem registrar a mesma tempestade. As fontes têm modelos em comum, e `best_match` pode inclusive repetir o volume de uma fonte individual. A cobertura desigual pode selecionar dias e locais diferentes. Estes dados por si sós não demonstram uma vantagem futura nem justificam mudar limiares ou treinar pesos.

## O que fica fora

O [WeatherNext 3 retrospectivo](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/operational.md) de Google DeepMind usa volumes históricos com emissão desconhecida. Seu P50 não é uma chance de chuva. A Weather API do Google é outro produto e não está no arquivo aberto. O [protocolo privado](PROSPECTIVO.md) descreve as condições de coleta e comparação prospectiva. O comando abaixo não consulta serviços nem usa chaves.

## Reprodução

Na raiz do projeto, defina `DATABASE` como uma cópia local do ramo `lab-open-data` com as pastas `data` e `benchmarks`. Para repetir a primeira conferência, use [esta revisão do arquivo](https://github.com/antrologos/tempo-no-caminho/tree/2377d24e5ba4d5bee2386ec45721c5ce0f9b89eb) e acrescente `--as-of 2026-12-20T14:13:41Z` ao segundo comando. Esse corte exclui registros no próprio instante e depois dele. O comparativo deve reproduzir os 1.456 pares medidos e os 221 falsos avisos simulados do Caminho a 30% daquele recorte. O relatório corrente muda com novas coletas e revisões.

```sh
python3 -m unittest lab.test_paired_sources lab.test_extremes
python3 -m lab.paired_sources --data "$DATABASE/data" --output "$DATABASE/reports"
```
