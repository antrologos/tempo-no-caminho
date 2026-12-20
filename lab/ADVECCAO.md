# Movimento de precipitação no curto prazo

Este ensaio testa se deslocar uma área de chuva já observada oferece uma estimativa melhor do que manter a última intensidade local durante toda a hora. O resultado é um acumulado experimental em milímetros. A comparação com os pluviômetros ainda precisa demonstrar sua utilidade. O módulo não altera a previsão do aplicativo.

## Entrada e horário

[forecast(frames, start)](advection.py) é uma função NumPy sem acesso ao relógio ou à rede. Os três quadros contêm o horário UTC de fim da observação e uma matriz de 101 × 101 taxas em mm/h. Cada pixel ocupa 2 km no recorte local, com norte acima, leste à direita e o ponto na posição [50, 50]. O coletor deve reprojetar as três imagens na mesma grade. Reamostrar uma fonte de menor resolução mantém a limitação da fonte.

O coletor deve verificar que cada quadro já estava disponível na decisão, que o mais recente tem no máximo 30 minutos e que a hora civil começa até 60 minutos depois da decisão. O avaliador recebe apenas a hora-alvo e os horários dos quadros. Por isso verifica a diferença combinada entre o início da hora UTC exata e o último quadro, de 0 a 90 minutos. O fim do intervalo pode ficar até 150 minutos após a observação. Esse extremo exige cautela especial. A confirmação de movimento entre quadros próximos oferece pouca garantia para o fim da segunda hora.

A cadência aceita intervalos de 5 a 15 minutos, com razão máxima de 1,2 entre os dois intervalos. Horários repetidos ou invertidos são inválidos. NaN, máscara, infinito, taxa negativa e valores acima de 500 mm/h ficam sem dado. O limite superior é uma salvaguarda de entrada. Os controles de qualidade específicos do produto continuam sendo responsabilidade do coletor.

## Como o ensaio pode recusar uma extrapolação

1. **Persistência.** Se o centro e pelo menos oito dos nove pixels de sua vizinhança imediata forem válidos, a taxa central mais recente mantida por uma hora fornece a referência em mm. Um zero observado conta como zero. Uma lacuna no centro permanece sem estimativa. A persistência pode existir mesmo com menos de três quadros.
2. **Movimento.** Apenas o primeiro e o segundo quadros determinam a velocidade usada na previsão. Uma correlação por transformada de Fourier procura translações que minimizem a diferença quadrática de `log(1 + taxa)` dividida pela soma das energias dos dois campos. A janela central de 51 × 51 pixels tem margem suficiente para todos os deslocamentos pesquisados. A busca exige 90% de suporte espacial e de energia do alvo sobre pixels válidos. O zero interno à transformada em regiões mascaradas é excluído pelo cálculo de sobreposição.
3. **Identificação.** O alvo precisa de ao menos 16 pixels com 0,5 mm/h ou mais e desvio padrão logarítmico de pelo menos 0,05. O erro normalizado deve ser no máximo 0,25. Outro deslocamento a três pixels ou mais do melhor e com diferença de custo de até 0,01 torna o movimento ambíguo. O algoritmo rejeita soluções no limite da busca, deslocamentos menores que meio pixel e velocidades acima de 120 km/h. Uma parábola local estima frações de pixel.
4. **Validação no último quadro.** O movimento estimado projeta o segundo quadro sobre o terceiro. A advecção e a persistência competem nos mesmos pixels observados. É necessária cobertura mínima de 90% da área e de 90% da união das áreas de chuva de pelo menos 0,5 mm/h. O erro absoluto médio da advecção em mm/h precisa cair mais de 15% frente à persistência. Na janela local de 11 × 11 pixels, o centro precisa ser comparável, a cobertura precisa atingir 90% e o erro não pode piorar. Esse teste impede que uma célula distante domine o resultado local.
5. **Estabilidade.** A translação entre o segundo e o terceiro quadros serve somente para controle e sensibilidade. A mudança de direção deve ser inferior a 90 graus e a diferença entre deslocamentos no segundo intervalo precisa ficar dentro do maior valor entre um pixel e 35% do deslocamento previsto. O algoritmo mantém a velocidade do primeiro par após a validação.
6. **Acumulado.** Traça-se no último quadro a origem da chuva que chegaria ao ponto a cada minuto da hora futura. A integral usa 60 pontos médios com interpolação bilinear. Os dois extremos também precisam de suporte. Se qualquer amostra sair da grade ou um vizinho de peso positivo estiver ausente, a hora inteira fica sem extrapolação. Nenhum preenchimento estende a borda.
7. **Sensibilidade.** Além da trajetória central, quatro perturbações da velocidade testam um desvio para cada direção cardinal. A magnitude equivale à maior entre a divergência medida e meio pixel por segundo intervalo observado. Só se mostram os extremos das cinco simulações quando todas têm suporte. Essa faixa descreve sensibilidade ao deslocamento. Ela não mede probabilidade nem possui nível de confiança.

## Resultados e limites

| Campo | Interpretação |
|---|---|
| `status` | `ok` identifica um acumulado experimental. Outro valor registra o motivo da abstenção. |
| `mm` | Precipitação acumulada na hora UTC solicitada ou `null`. |
| `persistence_mm` | Acumulado de referência, com `null` se faltar suporte. |
| `diagnostics` | Tempo de extrapolação, cadência, deslocamentos, coberturas, erros no terceiro quadro e cenários disponíveis até o ponto de interrupção. |

A validação é retrospectiva em uma única imagem da mesma fonte. Acompanhar o deslocamento de um erro do satélite também pode reduzir esse erro retrospectivo. A formação e a dissipação de células, a intensificação orográfica, as mudanças de direção, os movimentos simultâneos e a evolução vertical das nuvens limitam a hipótese de translação uniforme. A avaliação prospectiva deve comparar os acumulados com medições independentes nas mesmas estações e horas, separar os prazos e contabilizar as abstenções e as chuvas ocorridas nelas. Os limites são escolhas experimentais sujeitas à validação.

Os [testes sintéticos](test_advection.py) podem ser executados com `python3 -m unittest lab.test_advection`. Cobrem deslocamentos conhecidos, integração de uma hora, horários, lacunas e máscaras, sinal fraco, velocidades extremas, ambiguidade, persistência, mudanças de movimento e piora local apesar de ganhos na área maior.
