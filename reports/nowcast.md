# Chuva em 15, 30, 60 e 120 minutos

Ensaio experimental sem uso nos aplicativos. Horários em UTC.

De 2026-12-13T22:53:14Z até 2026-12-20T22:53:14Z. Emissões registradas · 7.

Desde 2026-12-20T17:45:00Z, faltaram 14 de 21 janelas. O placar considera só janelas emitidas.

Rodadas com dados disponíveis para o ensaio, antes de validar cada ponto.

- AlertaBlu · 0
- GOES-19 RRQPE · 5
- GOES-19 GLM · 3
- Radar · 0
- AlertaBlu · tempo de resposta excedido · 6
- AlertaBlu · indisponível, sem diagnóstico · 1
- GLM · boletim vencido · 4
- GLM · prazo insuficiente para recuperar · 1
- Radar · sem fonte de taxa configurada · 1
- Radar · sem sequência válida ou recente · 6
- RRQPE · catálogo sem quadros elegíveis · 2

## Idade dos dados e cobertura imediata

As idades em minutos contam desde o fim da última imagem ou da janela observada pelo GLM. Esses intervalos não permitem medir a demora da rede. Cada emissão com fonte disponível conta uma vez.

| Fonte | Disponíveis / emissões | Idade mediana no fechamento | Máxima no fechamento | Mediana no início imediato | Mediana no início para verificação |
|---|---:|---:|---:|---:|---:|
| GOES-19 RRQPE | 5 / 7 | 5,6 | 9,8 | 7,1 | 15,1 |
| GOES-19 GLM | 3 / 7 | 8,7 | 14,4 | 10,0 | 17,3 |
| Radar | 0 / 7 | — | — | — | — |

Para obter a idade ao fim da janela imediata, some a duração à idade no início. O [JSON](nowcast.json) mostra os tempos em segundos em `latency`.

O tempo mediano entre o fechamento e o início imediato foi de 1,5 min. Cada ponto conta uma vez por janela agendada. Zero mm é uma previsão válida.

| Duração | Com previsão / total de oportunidades | Sem valor nas emissões | Sem emissão | Emissões sem nenhum ponto |
|---:|---:|---:|---:|---:|
| 15 min | 489 / 2058 | 197 | 1372 | 2 |
| 30 min | 489 / 2058 | 197 | 1372 | 2 |
| 60 min | 489 / 2058 | 197 | 1372 | 2 |
| 120 min | 489 / 2058 | 197 | 1372 | 2 |


Produto da última rodada · NOAA/NESDIS Enterprise RRQPEF AWIPS G19 v1r1.

Última emissão concluída em 2026-12-20T22:43:05Z. Janelas imediatas a partir de 2026-12-20T22:45:00Z. Janelas para verificação a partir de 2026-12-20T22:45:00Z.

Os acumulados imediatos estão no campo `latest.rows[ponto].immediate` do [JSON](nowcast.json), com a duração em minutos. Confira as datas antes de interpretar os dados.

| Janela | Previsões imediatas / pontos | Movimento validado para a janela de verificação |
|---:|---:|---:|
| 15 min | 98 / 98 | 0 |
| 30 min | 98 / 98 | 0 |
| 60 min | 98 / 98 | 0 |
| 120 min | 98 / 98 | 0 |

A comparação usa janelas completas iniciadas em quartos de hora. Chuva significa pelo menos 0,2 mm no intervalo. Comparamos cada teste à sua referência nos mesmos pares. Os números de cada dupla mostram primeiro o teste e depois a referência. Uma lacuna não equivale a tempo seco.

O movimento de cada campo compete com a taxa inicial mantida. O teste com GLM compara sinais binários com e sem flashes próximos. Sem valor em mm para esse teste.

## Blumenau · oito bairros

Referência da combinação · persistência dos últimos 15 minutos do pluviômetro. As imagens usam o centroide do bairro, com erro de localização possível.

| Min | Teste | Medidos / encerrados | Previsões | Pares | Erro absoluto médio (mm) | Acertos de chuva | Falsos sinais | Perdas |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 15 | Combinação | 0 / 48 | 32 | 0 | — | — | — | — |
| 15 | Sinal com GLM | 0 / 48 | 16 | 0 | — | — | — | — |
| 30 | Combinação | 0 / 40 | 24 | 0 | — | — | — | — |
| 30 | Sinal com GLM | 0 / 40 | 16 | 0 | — | — | — | — |
| 60 | Combinação | 0 / 32 | 16 | 0 | — | — | — | — |
| 60 | Sinal com GLM | 0 / 32 | 8 | 0 | — | — | — | — |
| 120 | Combinação | 0 / 24 | 8 | 0 | — | — | — | — |

## Brasil · 90 estações

Referência da combinação · persistência do GOES. Apenas janelas iniciadas em hora cheia.

| Min | Teste | Medidos / encerrados | Previsões | Pares | Erro absoluto médio (mm) | Acertos de chuva | Falsos sinais | Perdas |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 60 | Combinação | 138 / 270 | 179 | 94 | 0,419 / 0,412 | 5 / 5 | 4 / 4 | 6 / 6 |
| 60 | Movimento GOES | 138 / 270 | 2 | 2 | 3,192 / 2,850 | 0 / 0 | 1 / 1 | 1 / 1 |
| 60 | Sinal com GLM | 138 / 270 | 89 | 47 | — | 2 / 2 | 1 / 1 | 2 / 2 |
| 120 | Combinação | 91 / 180 | 90 | 47 | 1,081 / 1,132 | 4 / 3 | 3 / 3 | 4 / 5 |
| 120 | Movimento GOES | 91 / 180 | 2 | 2 | 4,205 / 5,400 | 1 / 0 | 1 / 1 | 0 / 1 |

## Previsões antecipadas para atrasos de coleta

Desde 2026-12-20T22:15:00Z, 0 de 3 janelas ficaram sem emissão própria. Em 0 delas já havia previsão para pelo menos um ponto.

| Intervalos de 15 min por ponto | Diretos | Adicionais | Adicionais por persistência | Sem previsão |
|---:|---:|---:|---:|---:|
| 294 | 294 | 0 | 0 | 0 |

Cada previsão adicional foi registrada antes do início. Persistência mantém a última taxa medida pelo sensor. O placar original não incorpora os adicionais.

| Rede | Antecipação extra | Adicionais | Medições / encerrados | Acertos | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Ainda sem casos adicionais | — | — | — | — | — | — |

A conferência da rede nacional usa o relatório do laboratório com medições horárias.


## Pancadas na próxima hora

Ensaio pancada-1h-v1 em horas cheias UTC. Cada trio compara **aproximação / vizinhança / persistência** nos mesmos pontos e horários. O recorte isolado exige duas horas vizinhas medidas abaixo de 0,2 mm e está contido nos inícios.

| Limiar | Recorte | Medições / encerradas | Pares | Acertos | Falsos | Perdas | Eventos sem previsão |
|---|---|---:|---:|---:|---:|---:|---:|
| 0,2 mm | Total | 0 / 0 | 0 | — | — | — | 0 |
| 0,2 mm | Início | 0 / 0 | 0 | — | — | — | 0 |
| 0,2 mm | Isolada | 0 / 0 | 0 | — | — | — | 0 |
| 0,2 mm | Continuação | 0 / 0 | 0 | — | — | — | 0 |
| 6 mm | Total | 0 / 0 | 0 | — | — | — | 0 |
| 6 mm | Início | 0 / 0 | 0 | — | — | — | 0 |
| 6 mm | Isolada | 0 / 0 | 0 | — | — | — | 0 |
| 6 mm | Continuação | 0 / 0 | 0 | — | — | — | 0 |

Horas vizinhas só entram na verificação. O acumulado horário não informa a duração da chuva. [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PANCADAS.md)


## Chuva forte em cada uma das duas próximas horas

Emissões com o teste forte-2h-v1 · 5. Cada hora exige pelo menos 6 mm. A segunda hora começa 60 minutos após o início da primeira. Os sinais são experimentais.

| Painel | Hora | Medições / encerradas | Pares com sinal calculado | Acertos | Falsos | Perdas | Fortes sem previsão |
|---|---:|---:|---:|---:|---:|---:|---:|
| Blumenau | 1 | 0 / 16 | 0 | — | — | — | 0 |
| Blumenau | 2 | 0 / 8 | 0 | — | — | — | 0 |
| Brasil | 1 | 94 / 180 | 94 | 0 | 1 | 0 | 0 |
| Brasil | 2 | 47 / 90 | 47 | 0 | 1 | 0 | 0 |

O [JSON](nowcast.json) detalha a comparação com a persistência e a contribuição das fontes em `short_storm`. O recorte `by_previous_hour` separa as horas com e sem chuva anterior e as sem medição anterior, somente após a emissão. [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/SHORT_STORM.md)


As janelas se sobrepõem e os bairros são próximos. A contagem de pares não representa tempestades independentes. [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/IMEDIATO.md)
