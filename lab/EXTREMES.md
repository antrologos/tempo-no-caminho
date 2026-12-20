# Auditoria de chuva por estação e hora

O [placar de chuva](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/extremes.md) pergunta se a previsão do modo aberto avisaria sobre a chuva medida em cada instrumento. O [arquivo de resultados](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/extremes.json) permite inspecionar cada hora com volume de pelo menos 6 mm para a qual existia um registro elegível.

O cálculo usa as fotografias do [ensaio operacional](OPERATIONAL.md), com os dados abertos da Open-Meteo. A auditoria é local, sem novas consultas meteorológicas. Não usa a API do Google, WeatherNext, trajetos reais nem localização de usuários. Os resultados são descritivos. Não ativam ajustes, pesos ou alarmes no aplicativo.

## Três perguntas diferentes

- **Existia previsão?** O calendário cruza 90 instrumentos com todas as horas UTC inteiras encerradas antes do corte. Contamos as previsões disponíveis, inclusive zeros, com e sem medição. A série começa às 16h UTC de 19 de dezembro de 2026, primeiro intervalo após o início dos registros antecipados dentro do prazo. A janela móvel cobre até 30 dias. A disponibilidade no aparelho depende também de conexão, rota, cache e outros fatores.
- **Dá para conferir?** O par exige o volume medido para a mesma estação e o mesmo intervalo, respeitando revisões, rejeições de qualidade e a identidade do instrumento. Aceitamos chuva de 0 até 500 mm na hora. Uma retransmissão via GHCNh da NOAA só pode complementar o INMET na mesma estação e hora, sem suplantar uma decisão de rejeição. Leituras do Cemaden são provisórias. Ausências ficam de fora do cálculo de erros. O campo `without_eligible_snapshot` guarda medições sem uma fotografia utilizável. O campo `events_without_probability` inclui eventos com fotografia mas sem probabilidade para o respectivo limiar.
- **Houve aviso, perda ou falso aviso?** O teste considera dois volumes, pelo menos 0,2 mm e pelo menos 6 mm em uma hora. Uma chance de pelo menos 30% gera aviso experimental para aquele volume. Uma perda é um evento observado sem o aviso correspondente. O falso aviso é um aviso sem a ocorrência correspondente. Uma mesma hora pode ter acerto no primeiro teste e perda no segundo. Essas decisões não reproduzem todas as condições de alerta do celular.

## Cronologia e comparação

Usamos a rodada de decisão mais recente que contém o ponto e a hora e cujo cálculo estava concluído antes do início do intervalo, no máximo 30 minutos após a decisão original. Não há escolha por valor ou desfecho. Se a rodada elegível mais recente tem um campo ausente, preservamos a lacuna. A avaliação abrange também as rodadas anteriores ao início da janela que prevejam intervalos dentro dela, até 72 horas de antecedência. Previsões reconstruídas tardiamente ficam de fora.

Cada estação e hora entra uma única vez no placar geral. O [ensaio de rotas](ROTA.md) congela a previsão antes da saída e pode usar uma rodada mais antiga para o mesmo horário. Já o [ensaio operacional por antecedência](OPERATIONAL.md) permite uma emissão por faixa e conserva a primeira em cada uma. Comparar diretamente as contagens dos três ensaios pode induzir a erro.

`all_app` considera todos os pares válidos do aplicativo. O comparativo `paired_app` e `paired_equal` usa exatamente os mesmos pontos e horas para os quais a chance do aplicativo está disponível e todos os membros de ECMWF, GFS e ICON estão presentes. A referência atribui peso igual a cada família e divide esse peso entre seus membros. O Brier é a média do erro quadrático da probabilidade, com zero para previsão perfeita. A maioria de horas secas pode encobrir perdas de chuva forte. A fração de perdas usa as ocorrências observadas e a fração de falsos avisos usa os avisos emitidos. Denominadores vazios produzem valores nulos.

## O que quer dizer uma previsão de zero

O conjunto é finito, e seus membros têm dependência entre si. Nenhum cenário atingir um volume não exclui a possibilidade de uma pancada intensa naquele local. A seção `zeros` conta os valores exatos de zero e separa os valores estritamente positivos menores que 0,5%, que podem aparecer como zero se arredondados. A frequência de chuva entre os zeros descreve os dados históricos daquela amostra. Não é uma probabilidade para aplicar a uma nova viagem.

O teste `any_signal` avalia o que ocorreria se todo valor estritamente positivo gerasse aviso. A mesma amostra é usada nas duas decisões. Trata-se de uma análise exploratória de sensibilidade, motivada pelas perdas observadas. Não procuramos o melhor corte nessa amostra.

O JSON conserva os casos de chuva forte, a versão, o instante de geração, o identificador da coleta, as medianas e os insumos de cada família. Os máximos dos conjuntos incluem somente os membros válidos na hora e ponto exatos. Os modelos detalhados têm campo próprio. O cálculo do aplicativo também pode atribuir peso a horários vizinhos. A mediana incondicional é diferente da mediana se chover. O erro de volume calculado apenas em horas observadas de chuva forte evidencia a gravidade de casos extremos e não estima o viés geral. Diferentes estações e horas podem registrar o mesmo episódio de chuva.

## Reproduzir a verificação

Depois de executar `lab.operational`, use a pasta do ramo `lab-open-data` como `DATABASE`. A rotina lê as pastas `data` e `benchmarks` e grava somente os dois relatórios.

```sh
python3 -m unittest lab.test_extremes
python3 -m lab.extremes --data "$DATABASE/data" --output "$DATABASE/reports"
```

Para reproduzir o diagnóstico inicial de Canela e Altamira, use o [arquivo congelado](https://github.com/antrologos/tempo-no-caminho/tree/d68364ff8f668a0d10bb0ca764423098e1fe7d4b) com `--as-of 2026-12-20T12:36:39Z`. A opção exige fuso explícito. Os horários abaixo indicam o começo da hora observada.

| Estação | Hora UTC | Versão | Volume observado | Máximo dos conjuntos | Membros ≥ 6 mm / válidos | Máximo dos quatro modelos detalhados |
|---|---|---|---:|---:|---:|---:|
| Canela · IN86980 | 19/12/2026 20h | 5.7.1 | 7,2 mm | 2,8 mm | 0/121 | 0,9 mm |
| Altamira · CM9080 | 20/12/2026 06h | 5.9.0 | 8,6 mm | 4,0 mm | 0/122 | 1,3 mm |

Faltou um membro do ECMWF em Canela. A ocorrência entra no diagnóstico geral de perdas, mas fica fora do comparativo que exige os três conjuntos completos. O arquivo histórico também contém outros casos no mesmo episódio. A janela observada é curta e abrange versões diferentes, o que impede tirar conclusões sobre a precisão da versão atual.
