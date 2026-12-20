# Quanto erramos nas duas próximas horas completas?

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T16:48:39Z
>
> **Google Weather** · 0 pares no teste de minutos. Sem chave disponível no GitHub Actions. Nenhuma consulta nesta rodada.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1581 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

Experimento de curto prazo. Nenhum ajuste deste ensaio está ativo nos aplicativos.

De 2026-12-19T16:00:00Z até 2026-12-20T16:48:14Z (UTC). Estações e horas com medição 0 de 0 encerradas. Pendentes 180.

## Probabilidade de chuva

Corte de 30% para simular um sinal. Brier menor indica menor erro. Somente pares com todos os métodos entram nas contagens. Cada estação pode contribuir em várias horas.

| Evento | Método | Pares | Detectadas | Falsos sinais | Perdas | Brier |
|---|---|---:|---:|---:|---:|---:|
| Caminho · pelo menos 0,2 mm | Aguardando pares | 0 | — | — | — | — |
| Caminho · pelo menos 6 mm | Aguardando pares | 0 | — | — | — | — |
| Ponto · mais de 0,1 mm | Aguardando pares | 0 | — | — | — | — |

## Movimento da chuva estimada pelo satélite GOES-19

Rodadas com os três quadros válidos · 0 de 1. Estimativas emitidas para horas encerradas · 0. Pares comuns com medição · 0.

Usamos apenas a primeira hora completa. Falta de dados ou movimento inconclusivo deixam a extrapolação sem valor. As taxas estimadas por satélite são diferentes das medições na superfície.


Amostra exploratória. As fontes de previsão e as regras dos aplicativos podem mudar. Veja os testes de [Google Weather e WeatherNext 3](external.md) nos respectivos horários. [Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROXIMAS.md) · [Detalhes](near-term.json)
