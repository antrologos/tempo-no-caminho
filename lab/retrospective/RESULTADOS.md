# Vale a pena usar mais histórico?

20 de dezembro de 2026 · [Método e reprodução](README.md) · [Resultados detalhados](resultado.json)

**Ainda não há base para trocar a previsão dos aplicativos.** Ao dobrar o treino, o modelo detectou 665 chuvas a mais nos locais conhecidos e provocou 1.641 falsos avisos adicionais. Nas áreas reservadas foram 209 detecções e 691 falsos avisos adicionais. A mudança no erro das probabilidades foi pequena e o intervalo estimado inclui zero. O teste de combinação com WeatherNext 3 é menor e merece ampliação.

**O resultado mais promissor veio da combinação.** Em 1.651 casos nos locais conhecidos, o ajuste com o WeatherNext 3 e o GFS detectou 30 das 120 chuvas, ante 17 com o GFS sozinho. Ambos geraram 37 falsos avisos. O erro de Brier caiu 6,3% em termos relativos. Em áreas reservadas também aumentaram as detecções, com dois falsos avisos a mais. São apenas seis datas de prova e um único horário por data.

## A base da comparação

- O INMET forneceu **9.651.889 medições horárias válidas** entre janeiro de 2024 e novembro de 2026. Dos 654 códigos, 622 têm pelo menos uma leitura após a triagem. Há dados das 27 UFs ao longo do período, com lacunas. Roraima não tem medições aceitas no recorte de 2026.
- Foram recuperadas **126 de 153** rodadas semanais planejadas do GFS. Os acessos ao arquivo público falharam em parte de 2026. Há **4.239.617 pares** de previsão e medição em 610 estações. Uma estação em uma hora vale um par. Eles são correlacionados. O total inclui áreas e datas que ficam fora do ajuste e das provas.
- Para treinar o ajuste de 24 meses usamos 2.832.822 pares de 2024 e 2025. O de 12 meses usou 1.287.728 de 2025. As provas de 2026 têm 21 rodadas com 317 estações conhecidas e 97 estações em áreas reservadas. O calendário é contínuo até 27/04. Depois disso entram somente 18/05, 25/05, 22/06 e 20/07. O [calendário](resultado.json) lista as datas exatas.
- Cada caso é uma previsão de chuva em uma hora, com antecedência de 7 a 96 horas. A primeira prova considera chuva a partir de 0,2 mm. Para simular um aviso, usamos probabilidade de pelo menos 30%. **Os números são simulações em estações. Nenhum aviso foi enviado.**

## Doze ou vinte e quatro meses

| Teste | Ajuste | Horas | Erro de Brier ↓ | Chuvas detectadas | Falsos avisos | Chuvas perdidas |
|---|---|---:|---:|---:|---:|---:|
| Locais conhecidos | Volume nacional · 24 meses | 499.478 | 0,083785 | 3.123 | 6.604 | 46.126 |
| Locais conhecidos | Ajuste · 12 meses | 499.478 | 0,082493 | 4.121 | 6.367 | 45.128 |
| Locais conhecidos | Ajuste · 24 meses | 499.478 | 0,082258 | 4.786 | 8.008 | 44.463 |
| Áreas reservadas | Volume nacional · 24 meses | 133.330 | 0,072798 | 899 | 1.738 | 10.510 |
| Áreas reservadas | Ajuste · 12 meses | 133.330 | 0,071603 | 1.358 | 2.231 | 10.051 |
| Áreas reservadas | Ajuste · 24 meses | 133.330 | 0,071600 | 1.567 | 2.922 | 9.842 |

A pontuação de Brier mede o erro das probabilidades. Menor é melhor. O intervalo de 95% para a diferença entre 24 e 12 meses foi de **-0,000587 a 0,000057** nos locais conhecidos e **-0,000403 a 0,000392** nas áreas reservadas. O cálculo usa apenas 8 blocos de quatro semanas com dados. É uma aproximação, sem garantia de ganho futuro.

### Onde muda o resultado

Na prova temporal, as duas últimas colunas mostram a variação nas contagens ao acrescentar 2024 ao treino. Cada linha usa as mesmas horas para as duas versões.

| Região | Horas | Brier 12 meses | Brier 24 meses | Variação nas detecções | Variação nos falsos avisos |
|---|---:|---:|---:|---:|---:|
| N | 67.592 | 0,101957 | 0,101751 | -42 | -120 |
| NE | 65.148 | 0,074817 | 0,074672 | -34 | -116 |
| CO | 84.929 | 0,082883 | 0,082634 | -58 | -196 |
| SE | 186.853 | 0,088478 | 0,087969 | 247 | 556 |
| S | 94.956 | 0,061780 | 0,062012 | 552 | 1.517 |

O Sul concentra 1.517 dos 1.641 falsos avisos adicionais líquidos e apresenta piora no Brier. No Norte, Nordeste e Centro-Oeste caem tanto as detecções como os falsos avisos. A cobertura irregular dos meses frios exige cautela.

A exclusão adicional de 290.944 horas com zeros potencialmente suspeitos no arquivo inteiro resultou em Brier de 0,082712 e 0,082468 nos locais conhecidos. Essa verificação não identifica com certeza se um sensor falhou.

### Pancadas de pelo menos 6 mm em uma hora

No teste temporal de 24 meses, o corte de 30% detectou **0 de 4.779 pancadas**. Baixar a exigência para 5% detectaria 295, com 5.661 falsos avisos. Um erro de probabilidade numericamente baixo é possível quando eventos são raros, mesmo que quase todas as pancadas passem despercebidas.

## WeatherNext 3 em condições comparáveis

Recuperamos 12 rodadas com 24 h de antecedência, sempre para a hora encerrada às 00 UTC. Das 7.848 previsões, 4.438 tinham medição do INMET. Entre essas medições, 168 ficaram acima do percentil 90. A média do modelo não atingiu 6 mm em nenhuma das 34 pancadas. Uma média de cenários pode suavizar extremos.

Na interseção com o GFS havia **2.829 pares em 8 rodadas**. Aqui a regra é comparar diretamente o volume previsto com 0,2 ou 6 mm. Essa regra é diferente da simulação de aviso probabilístico.

| Fonte | Erro absoluto médio em mm ↓ | Chuvas detectadas | Falsos sinais | Chuvas perdidas | Pancadas detectadas de 26 |
|---|---:|---:|---:|---:|---:|
| GFS | 0,342 | 127 | 309 | 129 | 1 |
| WeatherNext 3 · média | 0,307 | 189 | 394 | 67 | 0 |

### Combinar os modelos ajuda?

Após duas datas iniciais, a cada nova data treinamos as duas variantes nos mesmos casos anteriores. O WeatherNext 3 acrescenta a média e o percentil 90. Restaram **6 datas de prova**. Voltamos à regra probabilística de 30% e à chuva de pelo menos 0,2 mm.

| Teste | Ajuste | Horas | Erro de Brier ↓ | Chuvas detectadas | Falsos avisos | Chuvas perdidas |
|---|---|---:|---:|---:|---:|---:|
| Locais conhecidos | GFS | 1.651 | 0,059509 | 17 | 37 | 103 |
| Locais conhecidos | GFS + WeatherNext 3 | 1.651 | 0,055776 | 30 | 37 | 90 |
| Áreas reservadas | GFS | 439 | 0,057644 | 3 | 9 | 26 |
| Áreas reservadas | GFS + WeatherNext 3 | 439 | 0,053963 | 8 | 11 | 21 |

A comparação vale para a hora escolhida. Faltam rodadas em outros horários, prazos e épocas, além de um teste com previsões efetivamente registradas antes da chuva. A Google Weather API é um produto diferente e ficou fora do ajuste. [Verificação independente da API](../EXTERNAS.md).

Observações do INMET. [NOAA NWS NCEP GFS data processed by dynamical.org from NOAA Open Data Dissemination archives.](https://dynamical.org/catalog/noaa-gfs-forecast/) [Google WeatherNext 3 from dynamical.org.](https://doi.org/10.5281/zenodo.18777399) Campos históricos sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), recortados e convertidos para mm.
