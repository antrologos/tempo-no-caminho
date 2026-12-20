# Vale a pena adaptar a previsão de chuva a cada região?

20/12/2026 · [Plano anterior à prova](PROTOCOLO-06Z.md) · [Ajuste congelado](regional-frozen.json) · [Resultados completos](prova-06z.json)

**O ajuste regional do WeatherNext 3 recuperou 36 chuvas líquidas e acrescentou 12 falsos avisos.** A combinação nacional com o GFS ficou à frente do WeatherNext 3 nacional isolado nos dois tipos de erro. Em todas as alternativas persistem muitas perdas. A regra pública dos dois aplicativos continua igual.

## Sábados às 06 UTC

A prova cruzou 22 ciclos de 04/07 a 28/11/2026 com oito antecedências nominais de 12 a 78 horas, dois prazos por ciclo. Dos 28.776 pares possíveis, 17.751 em 506 estações tinham medições e previsões utilizáveis. Nas 1.186 horas com ao menos 0,2 mm, cada aviso ausente conta como perda. Uma estação com vários episódios produz vários casos. Os horários da prova não se repetem nas amostras pareadas das segundas ou das quintas. Dias e tempestades podem ser correlacionados.

| Modelo e limite | Acertos | Falsos | Perdas | Detecção | Brier ↓ |
|---|---:|---:|---:|---:|---:|
| GFS de referência, 30% | 197 | 311 | 989 | 16,6% | 0,054658 |
| WeatherNext 3 nacional, 45% | 276 | 187 | 910 | 23,3% | 0,047584 |
| WeatherNext 3 regional, 45% | 312 | 199 | 874 | 26,3% | 0,047122 |
| GFS e WeatherNext 3 nacionais, 46% | 300 | 172 | 886 | 25,3% | 0,047015 |
| GFS e WeatherNext 3 regionais, 45% | 324 | 197 | 862 | 27,3% | 0,046729 |

**Resultado principal.** Na comparação entre as duas versões do WeatherNext 3 isolado, o regional recuperou 46 chuvas e deixou escapar 10 que o nacional captava. Evitou 31 falsos e introduziu 43. As diferenças por mil casos ficaram entre −3,17 e −0,83 para perdas e entre −1,01 e +1,65 para falsos. Os intervalos bilaterais de 97,5% vêm de 4.000 reamostragens de 12 blocos de duas semanas. O segundo intervalo inclui aumento. O critério de reduzir ambos os erros falhou.

O Brier é o erro quadrático médio da probabilidade. Melhorou em 0,000462, com intervalo de 95% para a diferença regional menos nacional de −0,000877 a −0,000062. Quando o número de avisos é igualado em cada ciclo e prazo, o regional evita apenas cinco falsos e cinco perdas, com intervalo incluindo zero. Parte do ganho de detecção vem de emitir mais avisos.

## Distribuição do efeito

| Região | Chuva medida | Falsos nacional → regional | Perdas nacional → regional |
|---|---:|---:|---:|
| Norte | 51 | 8 → 2 | 48 → 51 |
| Nordeste | 83 | 3 → 5 | 79 → 77 |
| Centro-Oeste | 176 | 42 → 17 | 153 → 160 |
| Sudeste | 418 | 37 → 58 | 378 → 357 |
| Sul | 458 | 97 → 117 | 252 → 229 |

**No Norte, o regional deixou passar as 51 chuvas.** No Sudeste, uma chuva detectada a mais por falso adicional, em termos líquidos. Os recortes são exploratórios e não justificam mudar os cortes conforme o resultado de cada lugar. Nas áreas geográficas reservadas desde o treino, a versão regional evitou nove perdas com um falso a mais.

## Outras perguntas

- **Qual fonte usar?** A combinação nacional produziu 15 falsos e 24 perdas a menos que o WeatherNext 3 nacional isolado. No [teste das quintas](AVISOS.md), a mesma combinação teve dez falsos a mais e 17 perdas a menos. Não há indicação consistente para substituir a combinação pela fonte isolada. A avaliação dos aplicativos depende de [previsões capturadas antecipadamente](../CONTRIBUICAO.md).
- **E se baixar o corte?** Com 30% nas duas versões do WeatherNext 3, o ajuste regional passou de 459 para 440 falsos e de 726 para 718 perdas. As contagens de falsos continuam muito acima das obtidas com o corte fixado. Essa comparação é exploratória.
- **Pancadas.** Entre 236 horas isoladas com vizinhos secos, o WeatherNext 3 nacional detectou 7, o regional 9. Para chuva forte de pelo menos 6 mm houve 115 casos. Com limite específico de 30%, as duas versões isoladas não avisaram nenhuma vez. As combinações detectaram seis cada. O [ensaio com GOES](../PANCADAS.md) verifica uma fonte distinta nas horas mais próximas.
- **Validade.** O arquivo inclui datas anteriores ao lançamento da versão, sem confirmação da disponibilidade de cada previsão em tempo real. A amostra é de julho a novembro. O painel tem perdas de cobertura. Estas simulações não reproduzem os trajetos dos usuários.

## Reprodução

Siga a [preparação da segunda prova](README.md#segunda-prova) para os arquivos das segundas, os três ZIPs do INMET e os pacotes Python. O treino tem 31.494 casos em 2024–2025 e a definição dos limites usa 14.790 de janeiro a junho de 2026. A primeira etapa abaixo não abre os mapas de sábado. A segunda parte exige os dois NPZ completos. Se tiver os recortes, pule as duas coletas de rede, que juntas leem cerca de 1,24 GB além dos metadados.

```sh
mkdir -p "$D/reserva"
python3 -m lab.retrospective.regional freeze "$D" "$D/reserva/ajuste.json"
python3 -m lab.retrospective.wn_series --saturdays --stations "$D/stations.csv" \
  --output "$D/reserva/wn.npz" --cache "$D/reserva/wn-cache"
python3 -m lab.retrospective.gfs --start 2026-07-04 --end 2026-11-28 --weekday 5 --cycle 6 \
  --snapshot PZ7PP2KEKZEYXKE2QHE0 --stations "$D/stations.csv" \
  --output "$D/reserva/gfs.npz" --cache "$D/reserva/gfs-cache"
python3 -m lab.retrospective.regional test "$D" "$D/reserva/prova-06z.json"
python3 -m unittest lab.retrospective.test_regional lab.retrospective.test_wn_saturdays
```

[INMET](https://portal.inmet.gov.br/dadoshistoricos). Google WeatherNext 3 from dynamical.org, [DOI](https://doi.org/10.5281/zenodo.18777399). NOAA NWS NCEP GFS data processed by dynamical.org from NOAA Open Data Dissemination archives. Recortes históricos convertidos em mm, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
