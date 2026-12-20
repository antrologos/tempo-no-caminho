# Segunda prova do WeatherNext 3, ciclos de 12 UTC

Protocolo fixado em 20/12/2026, antes de calcular os resultados das quintas. O objetivo é reduzir **em números absolutos** os dois tipos de erro nas mesmas horas e estações. Cada caso é uma hora com pluviômetro válido. Uma perda é uma hora chuvosa que ficou sem aviso.

## Separação das amostras

1. Treinar nas segundas às 00 UTC de 2024 e 2025 do [painel anterior](WEATHERNEXT.md). Manter de fora os blocos geográficos reservados.
2. Escolher modelo e regra apenas nas segundas de janeiro a junho de 2026, antes de 1º de julho UTC, fora da reserva e com triagem de zeros até junho. Os resultados anteriores de julho a novembro nas segundas já eram conhecidos e ficam fora desta seleção.
3. Provar uma vez em 22 quintas às 12 UTC, de 2 de julho a 26 de novembro de 2026. Duas antecedências por ciclo, alternando (12,48), (18,57), (30,69), (39,78) horas. Exigir as 44 combinações e cruzar pela mesma inicialização, estação e fim da hora de chuva. Manter as exclusões de qualidade do painel INMET. Não preencher lacunas com zeros. Incluir a reserva e mostrá-la em separado.

Há separação das horas de verificação em relação à amostra pareada anterior. É uma reanálise do desempenho em arquivo, com parte das datas conhecida por outros estudos. Não há garantia de que cada mapa esteve disponível no momento da decisão.

## Escolha sem usar os resultados de quinta

Reproduzir como referências os três modelos hierárquicos anteriores. Estimar regressões logísticas simples com penalização L2 de 10 nos coeficientes e intercepto livre. Transformar cada volume em log(1 + 5 × mm). Avaliar GFS e pico previsto em ±2 h, WeatherNext 3 com média e percentil 90, GFS com a média, GFS com média e percentil 90, e média com pesos iguais das probabilidades dos dois modelos individuais. O pico usa só a mesma rodada de previsão.

Estimar separadamente a chance de ao menos 0,2 mm em uma hora e, **entre as horas com chuva**, a chance de 6 mm ou mais. Multiplicar as duas para obter o risco de chuva forte. Escolher um único candidato pela menor soma das duas razões de Brier frente ao GFS hierárquico no período de seleção. Para cada candidato escolher o corte de chuva em passos de 1 a 100% que minimiza o maior dos dois quocientes de falsos avisos e de perdas em relação ao GFS hierárquico a 30%. Desempatar pela menor soma dos quocientes e depois pelo maior corte.

## Decisão e limites

A única comparação principal é o candidato e corte escolhidos contra GFS hierárquico a 30% para 0,2 mm, em todas as quintas. Repetir a reamostragem pareada de blocos de 14 dias, com 4.000 réplicas e âncora em 05/01/2026. Exigir limite superior abaixo de zero para **ambas** as diferenças por mil, cada uma com intervalo de 97,5%. Para o Brier, usar 95%. Poucos blocos limitam a precisão.

Todas as demais leituras são exploratórias. Comparar também com a combinação anterior a 42%, manter o corte comum de 30%, igualar o número de avisos por ciclo e prazo e separar por região, reserva, horário solar, prazo e publicação do modelo. Para 6 mm comparar a 5% e 30%, inclusive se o modelo não avisar nenhuma vez. Uma comparação com número fixo de avisos mede ordenação, sem impor uma cota no aplicativo. Nenhum corte vai automaticamente para o público. O protocolo prospectivo anterior permanece independente.
