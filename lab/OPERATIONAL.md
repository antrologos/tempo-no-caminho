# Como medimos a previsão do aplicativo

O [placar em estações fixas](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/operational.md) mostra separadamente o que foi calculado antes do intervalo e o que foi reconstruído depois. O [JSON](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/operational.json) traz também chuva forte, viés, calibração, perdas e falsos avisos. As medições do Cemaden são provisórias.

## O que estamos testando

O adaptador Node.js `lab/operational.cjs` executa as funções de produção `computeTrip` e `ensAt` em um ponto de cada vez, no centro da hora de chuva, com o relógio da coleta. São os quatro modelos detalhados ECMWF, GFS, ICON e UKMO e os conjuntos ECMWF, GFS e ICON da Open-Meteo. Vizinhos temporais disponíveis vêm da mesma consulta, inclusive nas bordas das janelas a partir da introdução deste protocolo. Se mudarem os modelos, o limiar de chuva ou a ativação da calibração, o adaptador exige revisão.

É um teste do cálculo de chuva do modo aberto em local fixo. Não mede as condições vividas por usuários, risco acumulado da viagem, horários de navegação, vento ou neblina. Ficam fora API do Google, vizinhos espaciais, centros extras e rodadas defasadas. Uma estação periférica a uma célula convectiva pode divergir muito da média da grade. Não há coleta de GPS, dados de conta nem novas consultas meteorológicas.

## Cronologia e seleção

1. O placar usa os últimos 30 dias de 50 estações do INMET e 40 pluviômetros do Cemaden. Os 60 pluviômetros complementares recebem apenas previsões determinísticas e aparecem na [avaliação científica](science/README.md) em grupo próprio. Verifica assinaturas dos dados, painel, procedência e tempo de disponibilidade. Toda chuva é um acumulado de uma hora UTC. Uma previsão já iniciada pode fornecer contexto temporal, mas fica fora da avaliação.
2. O processo JS recebe apenas previsões. Antes de consultar observações, fechamos uma fotografia por lote em `benchmarks/AAAA/MM/DD/`, com a versão do app, assinatura do código, instante original, hora de cálculo e assinatura do resultado. A próxima execução reutiliza essa fotografia mesmo após uma mudança de versão.
3. Só conta como prospectivo o cálculo encerrado antes do início da hora e em até 30 minutos da decisão original. Atrasos maiores, inclusive o primeiro processamento do acervo, vão para a reconstrução separada. Em ambos os casos todas as referências abertas vêm da mesma rodada. A antecedência vai do fechamento do cálculo ao início da hora, ou da decisão original ao início da hora para a reconstrução.
4. Para cada rede, local, hora, faixa de antecedência e tipo de avaliação, vale a primeira rodada elegível. O pareamento usa o próprio local e a mesma hora, respeita a revisão do instrumento disponível no corte e rejeita falhas de qualidade. Ausência ou rejeição de medida nunca vira zero. Uma hora pode aparecer em faixas distintas. A contagem de pares não equivale a observações independentes.
5. Quando falta a chuva do INMET, aceitamos o mesmo boletim retransmitido pelo GHCNh da NOAA se coincidirem estação, código WMO e intervalo. Valem os filtros de posição e qualidade. Zero medido tem prioridade e uma reprovação impede a substituição. O campo `from_ghcnh` conta previsões avaliadas com esse complemento. A chegada tardia da medição pode ampliar o placar sem recalcular a previsão.

## Como ler as medidas

- `app_all` mostra a cobertura do aplicativo inclusive com insumos incompletos. `paired` compara somente horas medidas com todos os modelos e todos os membros dos três conjuntos. `equal` dá um terço a cada conjunto, independentemente do número de membros. O valor de cada conjunto é a proporção de membros acima ou no limiar. Modelos determinísticos, inclusive `best_match`, entram como decisões de 0 ou 1 pelo volume previsto. A chance do provedor pode usar outra definição de chuva.
- Avaliamos chuva ≥0,2 mm e chuva forte ≥6 mm. Brier é a média do quadrado da diferença entre chance e ocorrência. Menor é melhor. Para comparar decisões aplicamos o mesmo corte experimental de 30% a todas as probabilidades. Os falsos avisos e perdas são relativos a esse corte. Eles não reproduzem todas as regras de notificação do celular.
- `paired_volume_mm` compara a mediana incondicional dos quatro detalhados com cada previsão de volume em horas secas e chuvosas. O aplicativo também estima o volume **se chover**. `conditional_on_wet_mm` mede essa previsão separadamente em horas com chuva observada ≥0,2 mm e mantém as ausências no denominador da cobertura.
- `retrospective_only` compara a mediana incondicional ao P50 do WeatherNext 3 de Google DeepMind disponível via Open-Meteo. Só aceita dados históricos recuperados pelo menos uma hora após a validade. Compara local e hora na mesma amostra de volumes e mede perda quantílica por percentil disponível. A emissão do WeatherNext é desconhecida. A faixa de antecedência nesta coluna é a do aplicativo. Não inferimos probabilidade de chuva de percentis nem presumimos que os produtos estavam disponíveis na mesma rodada.

O placar é descritivo. A sazonalidade, a concentração por instrumento e a correlação entre horas podem distorcer diferenças pequenas. Não há promoção automática de modelos ou de pesos. As [regras do ensaio de calibração](science/README.md) continuam independentes.

## Reproduzir sem rede

Com o código em `main`, uma cópia do ramo de dados e Node.js e Python instalados, execute na raiz do projeto. Use uma cópia de trabalho para conservar o arquivo original.

```sh
python3 -m unittest lab.test_operational lab.test_delayed
python3 -m lab.operational --data /tmp/painel/data --output /tmp/painel/reports
```

Preserve `/tmp/painel/benchmarks` ao lado de `data` para reler os cálculos originais. Sem as fotografias anteriores, o programa registra a hora efetiva da reconstrução.
