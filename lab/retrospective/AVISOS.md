# O que mudou em 22 novas datas

20 de dezembro de 2026 · [Protocolo anterior à prova](PROVA-12Z.md) · [Seleção e coeficientes](frozen.json) · [Contagens e intervalos](prova-12z.json) · [Reprodução](README.md#segunda-prova)

**A combinação reduziu quase pela metade os falsos avisos frente ao GFS. Ainda deixou passar cerca de quatro em cada cinco horas de chuva.** A queda nas perdas foi menor e o intervalo de incerteza inclui zero. Somar GFS ao WeatherNext 3 isolado também não mostrou uma vantagem clara. Os avisos dos aplicativos permanecem como estavam.

## Mesmas horas, mesmas estações

O desfecho foi pelo menos 0,2 mm de chuva em uma hora. Cruzamos 44 campos de cada previsão com as observações em solo. Das 28.776 oportunidades em 654 locais, 17.660 tinham os dados exigidos em 506 estações. Houve 1.153 horas com chuva e 16.507 com zero medido. As 11.116 oportunidades restantes ficaram sem leitura utilizável, inclusive após a triagem dos sensores. Todas as oportunidades com medição tinham previsões completas. Cada caso conta uma hora em uma estação, sem ponderação pela população. As linhas abaixo são simulações independentes da interface dos aplicativos.

| Regra | Avisos | Acertos de chuva | Falsos | Perdas | Chuvas detectadas | Avisos falsos | Brier ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|
| GFS anterior, 30% | 492 | 171 | 321 | 982 | 14,8% | 65,2% | 0,05342 |
| Combinação anterior, 42% | 301 | 169 | 132 | 984 | 14,7% | 43,9% | 0,04804 |
| WeatherNext 3 isolado, 45% | 377 | 222 | 155 | 931 | 19,3% | 41,1% | 0,04717 |
| **Nova combinação, 46%** | **404** | **239** | **165** | **914** | **20,7%** | **40,8%** | **0,04701** |
| Nova combinação, 30% | 863 | 431 | 432 | 722 | 37,4% | 50,1% | 0,04701 |
| Nova combinação, mesmo número de avisos por ciclo e prazo | 492 | 258 | 234 | 895 | 22,4% | 47,6% | 0,04701 |

O limite muda quando o aviso é disparado. O Brier mede a qualidade da probabilidade em todas as horas, inclusive as que ficaram sem aviso. Por isso as três últimas linhas têm o mesmo Brier. No corte comum de 30%, a combinação detectou mais 260 horas chuvosas, mas gerou mais 111 falsos avisos. O teste com número fixo de avisos sugere que o novo modelo ordena os riscos melhor. Não seria viável conhecer antecipadamente quantas estações terão medições válidas para impor esse limite aos usuários.

**A decisão depende da referência.** Contra o GFS a 30%, a combinação a 46% evitou 267 falsos e criou 111. Recuperou 153 chuvas e perdeu 85 que o GFS detectava. Contra a combinação anterior a 42%, recuperou 70 chuvas líquidas ao custo de mais 33 falsos. Contra o WeatherNext 3 isolado a 45%, recuperou 17 ao custo de mais 10 falsos.

## Até onde vai o ganho

Diferenças da nova combinação a 46% menos a referência, com intervalos por mil horas avaliadas para falsos e perdas. Menor é melhor. Os intervalos aproximados usam 12 blocos de duas semanas. A prova principal é só a primeira linha. As outras ajudam a interpretar o resultado.

| Comparação | Δ falsos por mil, 97,5% | Δ perdas por mil, 97,5% | Δ Brier, 95% |
|---|---:|---:|---:|
| GFS anterior | −12,13 a −5,42 | −7,53 a **0,00** | −0,00951 a −0,00347 |
| WeatherNext 3 isolado | −0,96 a +2,15 | −3,62 a +1,08 | −0,00062 a +0,00030 |
| Combinação anterior | −0,06 a +3,89 | −7,04 a −1,07 | −0,00219 a +0,00013 |

O limite superior para perdas na prova principal é exatamente zero nas 4.000 réplicas com a semente registrada. O critério exigia que os dois limites ficassem abaixo de zero. Os intervalos não contemplam todos os efeitos de cobertura, revisão dos arquivos, escolha do modelo ou estações vizinhas.

## Onde persistem os erros

| Recorte | Casos | Com chuva | Falsos GFS → nova | Perdas GFS → nova |
|---|---:|---:|---:|---:|
| Norte | 1.819 | 45 | 1 → 3 | 45 → 44 |
| Nordeste | 2.760 | 56 | 1 → 2 | 55 → 54 |
| Centro-Oeste | 3.709 | 172 | 8 → 17 | 171 → 157 |
| Sudeste | 4.992 | 390 | 66 → 52 | 355 → 321 |
| Sul | 4.380 | 490 | 245 → 91 | 356 → 338 |
| Áreas reservadas | 3.758 | 244 | 74 → 32 | 193 → 179 |
| Desde setembro | 10.681 | 875 | 242 → 119 | 742 → 699 |

- O Sul responde por 154 dos 156 falsos evitados em termos líquidos. Sem o Sul, a redução de falsos é de apenas dois, com intervalo de −3,15 a +2,57 por mil. Nesse recorte as perdas caem de 626 para 576. As cinco regiões somam o total. As duas últimas linhas são cortes sobrepostos.
- À noite, entre 18h e meia-noite solares, as perdas **aumentaram** de 208 para 230. Em +12 h passaram de 94 para 111. Horário, data e antecedência variam juntos. Não há como atribuir o efeito isoladamente a um deles.
- Houve 228 horas chuvosas com as duas horas vizinhas secas. A nova regra detectou 10, contra 14 do GFS. Quando choveu também antes ou depois, detectou 222 de 911, contra 155. Faltou algum vizinho em outras 14 horas chuvosas. Em 68 de 163 falsos com vizinhos medidos houve chuva na hora anterior ou posterior. Eles permanecem falsos. A proximidade não demonstra que era a mesma chuva.
- O ajuste ainda subestima parte do risco. Nas 1.142 horas com previsão entre 10% e menos de 20%, previu 14,3% em média e choveu em 20,1%. Nas 64 horas com previsão de 80% ou mais, a média foi 88,2% e choveu em 75%.
- Retirar 441 zeros adicionais por suspeita de falha de medição não alterou as contagens dos dois tipos de erro. Essa verificação, as horas vizinhas, os resultados por UF e o recorte sem o Sul foram explorados depois da abertura da prova. Não reajustamos o corte com esses resultados.

## Chuva forte precisa de outro teste

Em 124 horas com ao menos 6 mm, a regra geral de chuva sinalizou alguma chuva em 49. **Antecipar a intensidade** foi bem mais difícil. Com corte de 30% sobre a probabilidade específica de chuva forte, a combinação detectou 6 das 124 e gerou 6 falsos. Com corte de 5% detectou 58 e gerou 537 falsos. O GFS anterior a 5% detectou 22 e gerou 286 falsos. Apenas baixar o corte traz um custo alto. O [ensaio separado na primeira e na segunda hora](../SHORT_STORM.md) acompanha o que o satélite, o radar e observações recentes podem acrescentar, conforme a disponibilidade.

## Como chegamos a esta regra

O [estudo inicial](WEATHERNEXT.md) usou segundas às 00 UTC. Ajustamos cinco alternativas com 31.494 casos de 2024–2025, incluindo 220 horas fortes. Escolhemos modelo e limite em 14.790 casos de janeiro a junho de 2026. Venceu o GFS com seu pico de cinco horas da mesma rodada e a média do WeatherNext 3. Acrescentar o percentil 90 não melhorou o critério de seleção. Nenhum dado da Weather API do Google Maps entrou na calibração.

A prova usou quintas às 12 UTC entre julho e novembro, em oito prazos entre 12 e 78 horas. Não houve horas-alvo em comum com o painel pareado anterior. É uma reconstrução e há datas anteriores ao lançamento do modelo. A hora de disponibilização de cada previsão não está certificada. As 22 datas são poucas para avaliar sazonalidade. Os dados do verão brasileiro não foram cobertos por esta prova. No [acompanhamento futuro](../CONTRIBUICAO.md) só contam previsões capturadas antecipadamente e confirmadas. A seleção inicial e a aplicação futura são avaliadas separadamente.

## Evidência que orientou a investigação

- [Hamill, Hagedorn e Whitaker](https://doi.org/10.1175/2007MWR2411.1) investigaram calibração logística com séries longas de previsões. Usaram acumulados de 12 horas nos EUA. [Apsitis](https://doi.org/10.1002/met.70255) avaliou chuva horária na Letônia e mostrou que acrescentar preditores pode piorar o Brier. Isso motivou comparar a fonte isolada e as combinações.
- O [manual MET](https://metplus.readthedocs.io/projects/met/en/latest/Users_Guide/appendixC.html) distingue detecção, proporção de falsos avisos e custo da decisão. Aqui não atribuímos um preço universal a cada erro.
- [Bonnet, Evsukoff e Morales Rodriguez](https://doi.org/10.3390/atmos11111157) estudaram ecos de radar em São Paulo. [MetNet](https://arxiv.org/abs/2003.12140) avaliou radar e satélite nos EUA. Nenhum desses resultados mede diretamente este limiar de chuva em pluviômetros brasileiros. Por isso a contribuição de cada fonte precisa de verificação local.

Previsões históricas recortadas e convertidas para milímetros. Google WeatherNext 3 from dynamical.org, [DOI](https://doi.org/10.5281/zenodo.18777399). NOAA NWS NCEP GFS data processed by dynamical.org from NOAA Open Data Dissemination archives. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Medições do [INMET](https://portal.inmet.gov.br/dadoshistoricos).
