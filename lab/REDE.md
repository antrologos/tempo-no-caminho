# Ampliação dos pluviômetros do Cemaden

Em 19/12/2026 o painel passou de 20 a 40 estações do [Cemaden/MCTI](https://mapainterativo.cemaden.gov.br/), com instrumentos nas 27 UFs. Os [20 pontos originais](panels/v1/cemaden.csv) foram conservados no início do [cadastro ampliado](cemaden.csv). Os manifestos distinguem as versões pelo SHA-256 do CSV. Cada instrumento mantém a própria série e as próprias coordenadas de consulta de previsão.

## Critérios de escolha

O recorte original do INMET mostrou menor cobertura horária no Norte e no Nordeste, com ausência de precipitação informada em Feijó, Parintins e Arcoverde. A nova amostra prioriza esses três municípios e as oito UFs sem instrumento do Cemaden no painel anterior. Os pontos adicionais abrangem litoral, interior, áreas de fronteira e diferentes altitudes.

Na leitura do catálogo público do Mapa Interativo, filtrei pluviômetros da rede 11, tipo 1, ativos e com campo de acumulado presente, inclusive zero. Em cada município consultei até três instrumentos na ordem do catálogo. Entre os locais geográficos de interesse, mantive o primeiro com pelo menos 93 das 94 horas elegíveis e todas as últimas 24 horas válidas. Usei Benjamin Constant depois de constatar somente 27 horas válidas em Tabatinga. O critério não dependeu do volume da chuva nem do desempenho dos modelos. Essa seleção favorece instrumentos com transmissão recente e tende a superestimar a disponibilidade da rede inteira.

| Região | Dez municípios acrescentados |
|---|---|
| Norte | Feijó e Cruzeiro do Sul (AC), Parintins e Benjamin Constant (AM), Macapá (AP), Porto Velho e Guajará-Mirim (RO), Araguaína (TO), Pacaraima (RR), Altamira (PA) |
| Nordeste | Arcoverde e Petrolina (PE), Campina Grande (PB), São Luís (MA), Teresina (PI), Palmeira dos Índios (AL), Aracaju (SE), Crato (CE), Mossoró (RN), Vitória da Conquista (BA) |

As distâncias aproximadas entre os novos sensores e as estações do INMET com falhas são 2,73 km em Feijó, 1,45 km em Parintins e 2,71 km em Arcoverde. Essa proximidade permite investigar o comportamento da chuva na vizinhança. Os sensores podem captar células convectivas diferentes. Uma medição do Cemaden nunca preenche a leitura do INMET. Para inferência nacional, cada região e período deve ser explicitado e a dependência espacial entre pontos próximos deve ser considerada.

## Conferência com séries reais

A consulta realizada às 09 UTC de 19/12/2026 abrangeu 96 horas. Com a margem de duas horas para transmissão, os fins de hora elegíveis foram de 15/12 às 10 UTC a 19/12 às 07 UTC. Uma hora-estação conta um instrumento durante uma hora. Os resultados abaixo são da conferência local e podem diferir das rodadas agendadas ou de revisões posteriores.

| Instrumentos | Medições em 94 h | Últimas 24 h | Zero nas 24 h | ≥0,2 mm nas 24 h |
|---|---:|---:|---:|---:|
| 20 originais | 1.880/1.880 | 480/480 | 451 | 29 |
| 20 novos | 1.878/1.880 | 480/480 | 466 | 14 |
| 40 ao todo | 3.758/3.760 | 960/960 | 917 | 43 |

Faltaram uma hora em Pacaraima e uma em Guajará-Mirim. Ambas permaneceram sem valor. A coleta serial intercala o painel antigo com os novos instrumentos do Norte e Nordeste. A cada rodada, ela recupera atrasos na janela de 96 horas e conserva revisões. Falhas transitórias admitem uma nova tentativa. A rotina guarda os resultados parciais e interrompe novas consultas após quatro falhas transitórias consecutivas ou oito minutos, além da espera pela requisição em andamento.

A disponibilidade informa quantas medições passaram pelos filtros básicos. Instrumentos podem apresentar defeitos mesmo ao transmitir zeros regularmente. Estes dados são provisórios e entram em avaliação separada, sem ajustar os pesos do aplicativo.

## Fontes e reprodução

- [Manual do Mapa Interativo do Cemaden, seção 2.4.1](https://mapainterativo.cemaden.gov.br/arquivos/MapaInterativo.pdf) e [exemplo de série horária de Parintins](https://mapservices.cemaden.gov.br/MapaInterativoWS/resources/horario/9723/95). Os horários indicam o fim da hora em UTC. A consulta individual identifica rede, equipamento, município, posição e série. A matriz horária é distinta dos acumulados móveis do mapa.
- [Copernicus DEM GLO-90](https://doi.org/10.5270/ESA-c5d3d65) via [Open-Meteo Elevation API](https://open-meteo.com/en/docs/elevation-api). A altitude é uma estimativa do terreno. A cota efetiva do sensor não está disponível.
- [Testes locais](test_cemaden.py) com `python3 -m unittest lab.test_cemaden`. O [painel de cobertura corrente](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/coverage.md) separa chuva medida, zeros, campos ausentes e falhas de transmissão.
