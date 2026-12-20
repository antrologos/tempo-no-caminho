# A previsão melhora com mais modelos ou com uma nova rodada?

O [relatório aberto](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/simplicity.md) e o [JSON](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/simplicity.json) usam as medições de chuva de estações fixas. Seguimos a [auditoria por hora](EXTREMES.md), com as verificações de procedência, integridade, prazo e qualidade. Cada estação e hora com medição válida pesa uma vez. Usamos até 30 dias, sempre a partir de 19/12/2026 às 16h UTC, e congelamos o corte antes da confirmação em 29/03/2027 às 00h UTC. Esse limite também vale para a chegada das observações.

## Retirar uma família da média

Em cada tabela, preservamos a mesma estação, a mesma hora UTC, a mesma rodada e o mesmo limite de chuva. A última rodada precisa conter a probabilidade do aplicativo e todos os membros dos três conjuntos da Open-Meteo. Se uma família tem uma lacuna, a hora sai de todas as linhas daquela tabela, até da simulação que retira essa família. Uma hora sem medição nunca vira tempo seco.

- No Caminho aberto, a ocorrência exige pelo menos 0,2 mm na hora. Há outra avaliação independente para pelo menos 6 mm.
- No Ponto, o alvo de `best_match` exige **mais de 0,1 mm**. Aplicamos essa condição estrita também aos membros de cada conjunto.
- Para ECMWF, GFS e ICON, contamos a fração dos 51, 31 e 40 membros, respectivamente, que atingem o critério. Cada família tem peso de um terço na média. Ao retirar uma, as outras duas recebem metade cada.

**A ablação é da média simples dos conjuntos.** A previsão original entra intacta, ao lado da referência que sempre prevê 0%. O teste não executa uma versão modificada do cálculo de produção. A vantagem de uma dupla em determinado recorte não comprova que eliminar uma fonte do aplicativo vá produzir o mesmo efeito.

## Primeira e última rodada

Ordenamos os lotes pela hora de decisão, antes de exigir chance válida. A geração precisa ter terminado antes do intervalo de chuva e no máximo 30 minutos depois da decisão. Exigimos dias e estações medidos, duas decisões e instantes de geração crescentes. Se falta a chance de uma ponta, não buscamos outra rodada para substituí-la. A antecedência vai da geração ao começo da hora. O ensaio compara as rodadas arquivadas, sem presumir que o celular tenha recebido as duas.

O campo `tasks` traz os testes por aplicativo e limite. Cada `updates` usa as chances originais mesmo se algum conjunto tiver lacunas. O campo `common_updates` exige as duas chances dos dois aplicativos e usa a mesma observação de pelo menos 0,2 mm, preservando a probabilidade original do Ponto. O recorte `recent_updates` compara as duas últimas rodadas geradas com até três horas de diferença. O recorte `same_engine` exige que a assinatura do código do Caminho coincida nas duas pontas. Essa assinatura também cobre o adaptador e a coleta. Uma mudança de assinatura por si só não comprova alteração da fórmula. O fornecedor pode ter atualizado os próprios modelos durante o período.

O Brier é o erro quadrático médio da chance entre 0 e 1. Menor é melhor no mesmo grupo. Sempre prever zero pode dar erro baixo em uma amostra muito seca e perder todas as chuvas. Por isso mostramos também acertos, falsos avisos e perdas com o mesmo corte experimental de 30%. Quando um sinal passa a atingir esse corte, contabilizamos uma chuva recuperada ou um novo falso aviso. Quando deixa de atingi-lo, contamos uma chuva perdida ou um falso removido. Essas simulações não medem notificações recebidas.

Locais e horas vizinhos podem representar o mesmo evento. Os resultados são exploratórios. Eles não alteram pesos, limites ou frequência de atualização. Não há consultas externas.

## Reproduzir

Defina `DATABASE` como o diretório local do ramo `lab-open-data`, com as pastas `data` e `benchmarks`. Para repetir a primeira conferência, use a [revisão de 20 de dezembro](https://github.com/antrologos/tempo-no-caminho/tree/2377d24e5ba4d5bee2386ec45721c5ce0f9b89eb) e acrescente `--as-of 2026-12-20T14:13:41Z` ao segundo comando.

```sh
python3 -m unittest lab.test_simplicity
python3 -m lab.simplicity --data "$DATABASE/data" --output "$DATABASE/reports"
```
