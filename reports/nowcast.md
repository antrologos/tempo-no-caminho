# Chuva em 15, 30, 60 e 120 minutos

Ensaio experimental sem uso nos aplicativos. Horários em UTC.

De 2026-12-13T20:44:34Z até 2026-12-20T20:44:34Z. Emissões registradas · 3.

Desde 2026-12-20T17:45:00Z, faltaram 9 de 12 janelas. O placar considera só janelas emitidas.

Rodadas com dados disponíveis para o ensaio, antes de validar cada ponto.

- AlertaBlu · 0
- GOES-19 RRQPE · 1
- GOES-19 GLM · 1
- Radar · 0
- AlertaBlu · tempo de resposta excedido · 2
- AlertaBlu · indisponível, sem diagnóstico · 1
- RRQPE · catálogo sem quadros elegíveis · 2

Produto da última rodada · NOAA/NESDIS Enterprise RRQPEF AWIPS G19 v1r1.

Última emissão concluída em 2026-12-20T19:47:58Z. Janelas imediatas a partir de 2026-12-20T19:49:00Z. Janelas para verificação a partir de 2026-12-20T20:00:00Z.

Os acumulados imediatos estão no campo `latest.rows[ponto].immediate` do [JSON](nowcast.json), com a duração em minutos. Confira as datas antes de interpretar os dados.

| Janela | Previsões imediatas / pontos | Movimento validado para a janela de verificação |
|---:|---:|---:|
| 15 min | 98 / 98 | 2 |
| 30 min | 98 / 98 | 2 |
| 60 min | 98 / 98 | 2 |
| 120 min | 98 / 98 | 2 |

A comparação usa janelas completas iniciadas em quartos de hora. Chuva significa pelo menos 0,2 mm no intervalo. Comparamos cada teste à sua referência nos mesmos pares. Os números de cada dupla mostram primeiro o teste e depois a referência. Uma lacuna não equivale a tempo seco.

O movimento de cada campo compete com a taxa inicial mantida. O teste com GLM compara sinais binários com e sem flashes próximos. Sem valor em mm para esse teste.

## Blumenau · oito bairros

Referência da combinação · persistência dos últimos 15 minutos do pluviômetro. As imagens usam o centroide do bairro, com erro de localização possível.

| Min | Teste | Medidos / encerrados | Previsões | Pares | Erro absoluto médio (mm) | Acertos de chuva | Falsos sinais | Perdas |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 15 | Combinação | 0 / 24 | 8 | 0 | — | — | — | — |
| 30 | Combinação | 0 / 24 | 8 | 0 | — | — | — | — |
| 60 | Combinação | 0 / 16 | 0 | 0 | — | — | — | — |
| 120 | Combinação | 0 / 16 | 0 | 0 | — | — | — | — |

## Brasil · 90 estações

Referência da combinação · persistência do GOES. Apenas janelas iniciadas em hora cheia.

| Min | Teste | Medidos / encerrados | Previsões | Pares | Erro absoluto médio (mm) | Acertos de chuva | Falsos sinais | Perdas |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 60 | Combinação | 4 / 90 | 0 | 0 | — | — | — | — |
| 120 | Combinação | 4 / 90 | 0 | 0 | — | — | — | — |

## Chuva forte em cada uma das duas próximas horas

Emissões com o teste forte-2h-v1 · 1. Cada hora exige pelo menos 6 mm. A segunda hora começa 60 minutos após o início da primeira. Os sinais são experimentais.

| Painel | Hora | Medições / encerradas | Pares com sinal calculado | Acertos | Falsos | Perdas | Fortes sem previsão |
|---|---:|---:|---:|---:|---:|---:|---:|
| Blumenau | 1 | 0 / 0 | 0 | — | — | — | 0 |
| Blumenau | 2 | 0 / 0 | 0 | — | — | — | 0 |
| Brasil | 1 | 0 / 0 | 0 | — | — | — | 0 |
| Brasil | 2 | 0 / 0 | 0 | — | — | — | 0 |

O [JSON](nowcast.json) detalha a comparação com a persistência e a contribuição das fontes em `short_storm`. O recorte `by_previous_hour` separa as horas com e sem chuva anterior e as sem medição anterior, somente após a emissão. [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/SHORT_STORM.md)


As janelas se sobrepõem e os bairros são próximos. A contagem de pares não representa tempestades independentes. [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/IMEDIATO.md)
