# Por que 236 das 242 medições vieram de Castanhal

Revisão de 19 de dezembro de 2026. [Lote original preservado](https://github.com/antrologos/tempo-no-caminho/tree/dfc0433/data/2026/12/19) · [Cobertura da rede atual](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/coverage.md)

## O que estava sendo contado

O ensaio inicial consultou 30 pontos de previsão, dez aeródromos para METAR e somente três vínculos com séries de precipitação horária GHCNh. O METAR identifica fenômenos locais e visibilidade. Em geral ele não fornece a altura de chuva acumulada na hora completa. Uma hora-estação é uma medição de um instrumento durante uma hora. Dois instrumentos podem medir no mesmo horário.

| Arquivo original | Linhas | Sem precipitação informada | Zero explícito | Chuva positiva | Volume horário válido |
|---|---:|---:|---:|---:|---:|
| Castanhal (PA) | 243 | 7 | 233 | 3 | 236 |
| Goiânia (GO) | 243 | 241 | 2 | 0 | 2 |
| Cuiabá (MT) | 244 | 240 | 4 | 0 | 4 |

Castanhal respondeu por 97,52% dos valores. As únicas três horas positivas registraram 4,8, 0,2 e 0,4 mm. O domínio de Castanhal refletia a pequena seleção e a disponibilidade desigual do campo de chuva. As séries não permitem saber se a lacuna ocorreu no sensor, na transmissão ou no processamento. Classificar todas as lacunas como horas secas premiaria previsões sem chuva. Além disso, as medições passadas antecedem a coleta prospectiva e, sozinhas, não validam os modelos.

## Outra falha descoberta no recorte

O código antigo voltava trinta dias e arredondava para a meia-noite UTC. Isso admitia cinco fins de hora adicionais na consulta das 04 UTC. Reaplicando o intervalo aberto à esquerda e fechado à direita de 720 horas, com fins entre 19/11/2026 às 05 UTC e 19/12/2026 às 04 UTC, restam 239 valores antes da validação espacial. O cálculo usa as linhas dos arquivos de origem consultados nessa auditoria. `python3 -m lab.ghcnh --data caminho/data` também funciona em lotes legados, nos quais os contadores de descarte ainda não eram armazenados.

| Estação | Sem boletim | Boletim sem volume | Zero explícito | Chuva positiva | Medições |
|---|---:|---:|---:|---:|---:|
| Castanhal | 479 | 7 | 231 | 3 | 234 |
| Goiânia | 479 | 239 | 2 | 0 | 2 |
| Cuiabá | 479 | 238 | 3 | 0 | 3 |

O [OSCAR/Surface da OMM](https://oscar.wmo.int/surface/) indicava 11,919 km entre a referência de Cuiabá e o ponto CO2A, além do limite de 5 km. Em Goiânia, o estado declarado e o avaliado divergiam. Os dois vínculos antigos ficam apenas para diagnóstico, inclusive na releitura de arquivos antigos. A exclusão vale para os pares específicos, sem invalidar a rede das duas cidades.

## Como ampliamos a cobertura

1. Cruzamos as estações do [nó INMET na rede WIS2](https://registry.opendata.aws/wis2-global-cache/) com o cadastro OSCAR. Foram encontrados 454 códigos na busca e 426 boletins decodificados para a hora das 03 UTC. Só 318 continham a medida horária de chuva, incluindo zero. A identificação das estações selecionadas usou os códigos WMO e WIGOS, posição a menos de 1 km e diferença de até 30 m entre os cadastros, além do estado operacional. Houve seleção geográfica e inspeção de disponibilidade. Uma leitura isolada não garante continuidade.
2. Fixamos [dez estações do INMET por região](stations.csv), distribuídas em 26 UFs. Nos 50 boletins da hora de teste havia 47 volumes de chuva, 49 temperaturas e 49 rajadas. Mantivemos locais com falhas pontuais para acompanhar a recuperação. Em 38 estações com série correspondente no [GHCNh](https://registry.opendata.aws/noaa-ghcnh/), o arquivo pode complementar lacunas, respeitando identidade, período, localização e controle de qualidade. A primeira leitura separada recuperou 5.944 horas-estação antes do cruzamento com a série ao vivo.
3. Acrescentamos [quatro pluviômetros do Cemaden por região](cemaden.csv) em 19 UFs, incluindo Roraima. A leitura piloto trouxe 1.880 valores em 20 instrumentos após a margem de transmissão, com 206 valores de pelo menos 0,2 mm. São dados provisórios sujeitos a revisão. A escolha de instrumentos com transmissão recente tende a superestimar a disponibilidade de toda a rede.
4. Passamos a solicitar as previsões nas coordenadas dos instrumentos. O relatório mostra a cobertura por variável e a concentração por estação. A avaliação [separa as redes, limita concentração no treino e respeita a antecedência](science/README.md). O placar e o treinamento não alteram o aplicativo automaticamente.

## Primeira coleta operacional ampliada

Na [execução de 19/12/2026](https://github.com/antrologos/tempo-no-caminho/actions/runs/50444858879), o [painel congelado](https://github.com/antrologos/tempo-no-caminho/blob/26881ffb9e024c81e5e44c3864fcac6c5f33148b/reports/coverage.md) recebeu 1.435 das 1.680 horas-estação possíveis entre os fins de hora de 18/12 às 03 UTC e 19/12 às 02 UTC. Foram 1.346 zeros e 89 medições de pelo menos 0,2 mm. A maior participação individual foi 1,67%. A janela, os instrumentos e o denominador diferem dos do piloto de três estações.

| Região | Instrumentos com chuva medida, inclusive zero | Horas válidas | Cobertura |
|---|---:|---:|---:|
| Norte | 12/14 | 255/336 | 75,89% |
| Nordeste | 13/14 | 274/336 | 81,55% |
| Centro-Oeste | 14/14 | 297/336 | 88,39% |
| Sudeste | 14/14 | 293/336 | 87,20% |
| Sul | 14/14 | 316/336 | 94,05% |

As 27 UFs tiveram pelo menos uma medição válida de chuva. Os 20 instrumentos do Cemaden contribuíram com 480 horas. O INMET forneceu 955 em 47 estações. Parintins (AM) veio sem nenhuma das variáveis monitoradas durante 24 horas. Feijó (AC) e Arcoverde (PE) vieram com 21 temperaturas cada, sem chuva informada. Juntas, as 50 estações tiveram 180 boletins sem qualquer das seis variáveis e 65 com outros dados mas sem volume. Nos fins das 18 e 23 UTC de 18/12 e de 00 UTC de 19/12, 42 das 50 não informaram nenhuma das seis variáveis em cada horário. Isso pode refletir uma falha comum de aquisição ou transmissão. A origem não ficou determinada.

A primeira execução conservou 34.080 registros de previsão por ponto, modelo e hora, todos ainda futuros no corte. Nenhum deles permitia concluir qual modelo venceu. O histórico de 30 dias já tinha 8.779 medições de precipitação no painel nacional, com concentração máxima de 2,98% e cobertura de 17,42% das horas potenciais. O painel começou durante essa janela e não há retrospectiva completa.

## Reforço no Norte e no Nordeste

Acrescentamos dez pluviômetros do Cemaden em cada uma dessas duas regiões. Cada instrumento tem a sua própria previsão. Uma estação próxima não preenche a série de outra. Na [janela de 24 horas encerrada às 07 UTC de 19/12/2026](https://github.com/antrologos/tempo-no-caminho/blob/0b135db/reports/coverage.md), foram 1.870 de 2.160 horas-estação, incluindo 1.762 zeros e 108 medições de pelo menos 0,2 mm. A maior participação individual caiu para 1,28%. O Norte teve 487 de 576 horas e o Nordeste, 505 de 576. As 290 lacunas continuam sinalizadas. O período e a rede diferem dos da rodada anterior.

## O que ainda exige investigação

Os 90 instrumentos não representam todas as estradas, serras ou áreas urbanas. Células convectivas podem atingir a estrada sem alcançar a estação. Nevoeiro observado em aeroporto, trovoada nas proximidades e precipitação no pluviômetro respondem a perguntas distintas. A ausência de observação de relâmpago não comprova ausência de trovoada. Reforçar a amostragem em áreas com baixa cobertura, validar visibilidade em trechos de serra e medir falsos avisos em viagens reais continuam prioridades. Qualquer ampliação deve preservar o cadastro histórico e impedir que a escolha de estações dependa do desempenho dos modelos.

O painel mede disponibilidade. O acerto exige previsões guardadas antes do evento, observações posteriores, comparação em horas comuns, incerteza por blocos de tempo e repetição em períodos e regiões reservados. Um lote inicial não demonstra ganho de previsão.
