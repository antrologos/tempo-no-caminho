# Chuva em 15, 30, 60 e 120 minutos

Ensaio experimental sem uso nos aplicativos. Horários em UTC.

De 2026-12-13T22:03:57Z até 2026-12-20T22:03:57Z. Emissões registradas · 5.

Desde 2026-12-20T17:45:00Z, faltaram 14 de 19 janelas. O placar considera só janelas emitidas.

Rodadas com dados disponíveis para o ensaio, antes de validar cada ponto.

- AlertaBlu · 0
- GOES-19 RRQPE · 3
- GOES-19 GLM · 3
- Radar · 0
- AlertaBlu · tempo de resposta excedido · 4
- AlertaBlu · indisponível, sem diagnóstico · 1
- RRQPE · catálogo sem quadros elegíveis · 2

Produto da última rodada · NOAA/NESDIS Enterprise RRQPEF AWIPS G19 v1r1.

Última emissão concluída em 2026-12-20T22:03:57Z. Janelas imediatas a partir de 2026-12-20T22:05:00Z. Janelas para verificação a partir de 2026-12-20T22:15:00Z.

Os acumulados imediatos estão no campo `latest.rows[ponto].immediate` do [JSON](nowcast.json), com a duração em minutos. Confira as datas antes de interpretar os dados.

| Janela | Previsões imediatas / pontos | Movimento validado para a janela de verificação |
|---:|---:|---:|
| 15 min | 98 / 98 | 2 |
| 30 min | 98 / 98 | 2 |
| 60 min | 98 / 98 | 2 |
| 120 min | 98 / 98 | 0 |

A comparação usa janelas completas iniciadas em quartos de hora. Chuva significa pelo menos 0,2 mm no intervalo. Comparamos cada teste à sua referência nos mesmos pares. Os números de cada dupla mostram primeiro o teste e depois a referência. Uma lacuna não equivale a tempo seco.

O movimento de cada campo compete com a taxa inicial mantida. O teste com GLM compara sinais binários com e sem flashes próximos. Sem valor em mm para esse teste.

## Blumenau · oito bairros

Referência da combinação · persistência dos últimos 15 minutos do pluviômetro. As imagens usam o centroide do bairro, com erro de localização possível.

| Min | Teste | Medidos / encerrados | Previsões | Pares | Erro absoluto médio (mm) | Acertos de chuva | Falsos sinais | Perdas |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 15 | Combinação | 0 / 32 | 16 | 0 | — | — | — | — |
| 15 | Sinal com GLM | 0 / 32 | 8 | 0 | — | — | — | — |
| 30 | Combinação | 0 / 32 | 16 | 0 | — | — | — | — |
| 30 | Sinal com GLM | 0 / 32 | 8 | 0 | — | — | — | — |
| 60 | Combinação | 0 / 32 | 16 | 0 | — | — | — | — |
| 60 | Sinal com GLM | 0 / 32 | 8 | 0 | — | — | — | — |
| 120 | Combinação | 0 / 24 | 8 | 0 | — | — | — | — |

## Previsões antecipadas para atrasos de coleta

Desde 2026-12-20T22:15:00Z, 0 de 1 janelas ficaram sem emissão própria. Em 0 delas já havia previsão para pelo menos um ponto.

| Intervalos de 15 min por ponto | Diretos | Adicionais | Adicionais por persistência | Sem previsão |
|---:|---:|---:|---:|---:|
| 98 | 98 | 0 | 0 | 0 |

Cada previsão adicional foi registrada antes do início. Persistência mantém a última taxa medida pelo sensor. O placar original não incorpora os adicionais.

| Rede | Antecipação extra | Adicionais | Medições / encerrados | Acertos | Falsos | Perdas |
|---|---:|---:|---:|---:|---:|---:|
| Ainda sem casos adicionais | — | — | — | — | — | — |

A conferência da rede nacional usa o relatório do laboratório com medições horárias.


## Chuva forte em cada uma das duas próximas horas

Emissões com o teste forte-2h-v1 · 3. Cada hora exige pelo menos 6 mm. A segunda hora começa 60 minutos após o início da primeira. Os sinais são experimentais.

| Painel | Hora | Medições / encerradas | Pares com sinal calculado | Acertos | Falsos | Perdas | Fortes sem previsão |
|---|---:|---:|---:|---:|---:|---:|---:|
| Blumenau | 1 | 0 / 16 | 0 | — | — | — | 0 |
| Blumenau | 2 | 0 / 8 | 0 | — | — | — | 0 |

O [JSON](nowcast.json) detalha a comparação com a persistência e a contribuição das fontes em `short_storm`. O recorte `by_previous_hour` separa as horas com e sem chuva anterior e as sem medição anterior, somente após a emissão. [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/SHORT_STORM.md)


As janelas se sobrepõem e os bairros são próximos. A contagem de pares não representa tempestades independentes. [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/IMEDIATO.md)
