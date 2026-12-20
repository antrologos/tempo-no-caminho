# Percursos complementares do laboratório

Este grupo acrescenta 14 percursos em 15 UFs às dez sequências iniciais. Os 28 instrumentos são distintos dos usados nos percursos originais e aparecem uma única vez no grupo novo. São 17 pluviômetros do Cemaden e 11 estações do INMET. O laboratório já coleta esses pontos. Simular os horários usa os arquivos existentes e dispensa chamadas adicionais às APIs.

## Como ler os horários

Cada ponto representa a chuva acumulada durante uma hora. Se a saída ocorre às 06h UTC, um ponto marcado com +3 h corresponde à chuva das 09h às 10h UTC. Os intervalos foram definidos para simular deslocamentos rodoviários. A distância é a separação em linha reta entre os instrumentos, arredondada para o quilômetro. A duração real depende da estrada e do trânsito. Os dois instrumentos de cada sequência informam o que aconteceu nas extremidades. Pode ter havido chuva entre elas.

| Região | UFs | Percurso | Partida | Chegada | Linha reta |
|---|---|---|---|---|---:|
| Norte | TO | Araguaína → Araguatins | CM9481 (+0 h) | IN81821 (+3 h) | 172 km |
| Norte | PA | Altamira → Pacajá | CM9080 (+0 h) | IN81742 (+4 h) | 189 km |
| Norte | AC | Feijó → Cruzeiro do Sul | CM17602 (+0 h) | CM17595 (+5 h) | 262 km |
| Norte | RO | Porto Velho → Guajará-Mirim | CM3151 (+0 h) | CM17352 (+5 h) | 274 km |
| Nordeste | PI → MA | Teresina → Caxias | CM8066 (+0 h) | IN81792 (+2 h) | 71 km |
| Nordeste | PE → RN | Camaragibe → Tibau do Sul | CM2997 (+0 h) | CM19735 (+4 h) | 199 km |
| Nordeste | PE → CE | Petrolina → Crato | CM8213 (+0 h) | CM3592 (+5 h) | 263 km |
| Centro-Oeste | MT | Campo Verde → Chapada dos Guimarães | IN86707 (+0 h) | CM7889 (+2 h) | 61 km |
| Centro-Oeste | MS | Campo Grande → Dourados | IN86810 (+0 h) | CM7919 (+4 h) | 199 km |
| Sudeste | MG | Belo Horizonte → São João del-Rei | CM3064 (+0 h) | IN86849 (+3 h) | 141 km |
| Sudeste | SP | Itapira → Santos | IN86869 (+0 h) | CM3886 (+4 h) | 177 km |
| Sul | SC | Itajaí → Florianópolis | IN86948 (+0 h) | CM6291 (+2 h) | 88 km |
| Sul | RS | Santo Augusto → Passo Fundo | IN86952 (+0 h) | IN86963 (+3 h) | 142 km |
| Sul | RS → SC | Caxias do Sul → São Joaquim | CM17784 (+0 h) | IN86969 (+4 h) | 155 km |

## Critérios de escolha e interpretação

Partimos dos cadastros [INMET](stations.csv) e [Cemaden](cemaden.csv) usados pelo cálculo operacional. Excluímos os pontos da referência inicial e buscamos pares ligados por estrada, com pelo menos dois percursos por região. A seleção considerou a disponibilidade de medições em cada ponto. A ocorrência e a intensidade da chuva, as previsões e os acertos ficaram fora da escolha.

Na [janela de 24 horas encerrada às 09h UTC de 20/12/2026](https://github.com/antrologos/tempo-no-caminho/blob/c0d166e20db93c7d094279211640e5f373a919e4/reports/coverage.json), cada instrumento selecionado tinha entre 14 e 24 horas válidas. Juntos somavam 587 de 672 horas possíveis. Esses números descrevem o período usado na seleção. A disponibilidade pode mudar. A lista fica fixa mesmo quando faltam dados nas novas rodadas.

A avaliação desse grupo sobre o período já conhecido é exploratória. A escolha favoreceu instrumentos com dados disponíveis e todos os novos trajetos têm apenas duas passagens. É mais fácil obter duas medições do que três. Por isso acompanhamos separadamente o painel original. As regiões também têm números diferentes de percursos. A taxa de trajetos completos mede a cobertura, sem estabelecer precisão nacional nem independência entre eventos próximos.
