# Avisos de chuva antes de sair para uma viagem

Corte exclusivo em 2026-12-20T22:53:32Z. Simulamos saídas a cada hora em 24 percursos com 52 instrumentos. Um aviso exige pelo menos uma parada acima do corte ou no corte. A chuva é o acumulado de pelo menos 0,2 mm na hora de uma passagem e a chuva forte, de pelo menos 6 mm. Não observamos o espaço entre os instrumentos.

Cada linha compara o Caminho aberto com um candidato nas **mesmas viagens completas**. Os conjuntos de viagens podem mudar de uma linha para outra. O traço indica falta de dados.

## Acompanhamento após a definição das regras

Sem viagens encerradas neste período, que começa em 2026-12-21T00:00:00Z.

## Piloto exploratório anterior

Saídas desde 2026-12-19T16:00:00Z. Usamos a versão aberta arquivada antes da partida. Viagens completas com a mesma assinatura do motor atual (e28c3959) · 17.

### Caminho aberto

| Evento | Saídas | Medição completa | Previsão completa | Ambas | Com evento | Acertos | Falsos | Perdas | Evento sem aviso¹ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Chuva | 640 | 403 | 542 | 353 | 42 | 28 | 105 | 14 | 6,4% |
| Forte | 640 | 403 | 542 | 353 | 4 | 0 | 0 | 4 | 1,1% |

¹ Frequência medida entre as saídas completas **sem aviso**. O denominador exclui todas as viagens com aviso.

Dos 28 acertos de chuva na viagem, 3 não tiveram uma única parada com aviso e chuva juntos.

### O que mudaria com outro método?

| Evento | Candidato | Viagens comuns | Com evento | Falsos · Caminho → candidato | Perdas · Caminho → candidato | Evento sem aviso · Caminho → candidato |
|---|---|---:|---:|---:|---:|---:|
| Chuva | Três conjuntos, pesos iguais | 166 | 22 | 68 → 67 | 6 → 4 | 7,3% → 4,9% |
| Chuva | GFS Seamless calibrado | 172 | 23 | 52 → 5 | 10 → 23 | 9,3% → 13,8% |
| Chuva | WeatherNext 3 calibrado | 0 | — | — | — | — |
| Chuva | GFS Seamless + WeatherNext 3 | 0 | — | — | — | — |
| Forte | Três conjuntos, pesos iguais | 166 | 1 | 0 → 0 | 1 → 1 | 0,6% → 0,6% |
| Forte | GFS Seamless calibrado | 172 | 4 | 0 → 0 | 4 → 4 | 2,3% → 2,3% |
| Forte | WeatherNext 3 calibrado | 0 | — | — | — | — |
| Forte | GFS Seamless + WeatherNext 3 | 0 | — | — | — | — |

Maior número de blocos de 14 dias com pares em uma comparação · 1. Ainda não há suporte para intervalos de incerteza.

#### Cobertura de viagens completas para chuva

Cada coluna de candidato inclui somente viagens completas também para o Caminho. As cinco regiões e os 24 trajetos descrevem as mesmas saídas.

| Região | Saídas | Caminho | Pesos iguais | GFS | WN3 | GFS + WN3 |
|---|---:|---:|---:|---:|---:|---:|
| Centro-Oeste | 107 | 46 | 13 | 26 | 0 | 0 |
| Nordeste | 131 | 61 | 32 | 27 | 0 | 0 |
| Norte | 156 | 94 | 43 | 37 | 0 | 0 |
| Sudeste | 109 | 63 | 31 | 32 | 0 | 0 |
| Sul | 137 | 89 | 47 | 50 | 0 | 0 |

| Trajeto | Saídas | Caminho | Pesos iguais | GFS | WN3 | GFS + WN3 |
|---|---:|---:|---:|---:|---:|---:|
| Altamira → Pacajá | 26 | 15 | 14 | 6 | 0 | 0 |
| Araguaína → Araguatins | 27 | 16 | 7 | 7 | 0 | 0 |
| Belo Horizonte → São João del-Rei | 27 | 15 | 7 | 6 | 0 | 0 |
| Belém → Tomé-Açu | 26 | 7 | 4 | 3 | 0 | 0 |
| Boa Vista → Pacaraima | 27 | 22 | 7 | 11 | 0 | 0 |
| Brasília → Alexânia → Morrinhos | 25 | 7 | 1 | 3 | 0 | 0 |
| Camaragibe → Tibau do Sul | 26 | 20 | 13 | 8 | 0 | 0 |
| Campina Grande → Cabaceiras → Arcoverde | 26 | 0 | 0 | 0 | 0 | 0 |
| Campo Grande → Dourados | 26 | 14 | 3 | 6 | 0 | 0 |
| Campo Verde → Chapada dos Guimarães | 28 | 15 | 4 | 10 | 0 | 0 |
| Caxias do Sul → São Joaquim | 26 | 16 | 11 | 6 | 0 | 0 |
| Curitiba → Paranaguá | 28 | 16 | 10 | 11 | 0 | 0 |
| Feijó → Cruzeiro do Sul | 25 | 17 | 6 | 5 | 0 | 0 |
| Itajaí → Florianópolis | 28 | 15 | 8 | 10 | 0 | 0 |
| Itapira → Santos | 26 | 14 | 1 | 6 | 0 | 0 |
| Petrolina → Crato | 25 | 17 | 15 | 5 | 0 | 0 |
| Petrópolis → Nova Friburgo | 28 | 17 | 10 | 10 | 0 | 0 |
| Porto Alegre → Canela | 28 | 22 | 9 | 13 | 0 | 0 |
| Porto Velho → Guajará-Mirim | 25 | 17 | 5 | 5 | 0 | 0 |
| Salvador → Lauro de Freitas → Itabaianinha | 26 | 7 | 0 | 4 | 0 | 0 |
| Santo Augusto → Passo Fundo | 27 | 20 | 9 | 10 | 0 | 0 |
| Teresina → Caxias | 28 | 17 | 4 | 10 | 0 | 0 |
| Vitória → Linhares | 28 | 17 | 13 | 10 | 0 | 0 |
| Águas Emendadas → Cidade Estrutural → Luziânia | 28 | 10 | 5 | 7 | 0 | 0 |

## Reexecução do piloto com o Caminho 5.16.2

Aplicamos retrospectivamente o código atual aos mesmos lotes que o Caminho tinha antes de sair. As comparações abaixo reutilizam viagens do piloto. Não some os dois resultados. A reexecução não comprova que o aplicativo já emitia esses avisos.

| Evento | Saídas | Medição completa | Previsão completa | Ambas | Com evento | Acertos | Falsos | Perdas | Evento sem aviso¹ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Chuva | 640 | 403 | 542 | 353 | 42 | 28 | 105 | 14 | 6,4% |
| Forte | 640 | 403 | 542 | 353 | 4 | 0 | 0 | 4 | 1,1% |

¹ Frequência medida entre as saídas completas **sem aviso**. O denominador exclui todas as viagens com aviso.

Dos 28 acertos de chuva na viagem, 3 não tiveram uma única parada com aviso e chuva juntos.

| Evento | Candidato | Viagens comuns | Com evento | Falsos · Caminho → candidato | Perdas · Caminho → candidato | Evento sem aviso · Caminho → candidato |
|---|---|---:|---:|---:|---:|---:|
| Chuva | Três conjuntos, pesos iguais | 166 | 22 | 68 → 67 | 6 → 4 | 7,3% → 4,9% |
| Chuva | GFS Seamless calibrado | 172 | 23 | 52 → 5 | 10 → 23 | 9,3% → 13,8% |
| Chuva | WeatherNext 3 calibrado | 0 | — | — | — | — |
| Chuva | GFS Seamless + WeatherNext 3 | 0 | — | — | — | — |
| Forte | Três conjuntos, pesos iguais | 166 | 1 | 0 → 0 | 1 → 1 | 0,6% → 0,6% |
| Forte | GFS Seamless calibrado | 172 | 4 | 0 → 0 | 4 → 4 | 2,3% → 2,3% |
| Forte | WeatherNext 3 calibrado | 0 | — | — | — | — |
| Forte | GFS Seamless + WeatherNext 3 | 0 | — | — | — | — |

Maior número de blocos de 14 dias com pares em uma comparação · 1. Ainda não há suporte para intervalos de incerteza.

## Como ler este teste

Para chuva, os cortes são 30% para o Caminho e para a média de três conjuntos, 33% para o GFS, 45% para o WeatherNext 3 e 46% para a combinação. Para chuva forte todos usam 30% do risco específico. As regras simuladas não representam todas as notificações do celular.

O GFS exige uma janela completa de cinco previsões. O WeatherNext 3 exige recibo anterior à partida, confirmado pelo primeiro histórico elegível. Uma revisão pode excluir dez estações. Restringir a comparação às viagens completas pode favorecer certos trajetos e tipos de tempo.

A incerteza usa blocos pareados de 14 dias, com mínimo de seis blocos e quatro mil réplicas. O teste é descritivo. Os dados do Cemaden são provisórios. Fontes abertas do INMET, Cemaden, NOAA, Open-Meteo e Google DeepMind WeatherNext 3.

[Detalhes por rota, região e versão](journey-skill.json) · [Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/VIAGENS.md)
