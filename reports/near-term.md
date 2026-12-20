# Quanto erramos nas duas próximas horas completas?

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T20:44:42Z
>
> **Google Weather** · 4 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 4 blocos de dez locais pendentes e 1621 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

Experimento de curto prazo. Nenhum ajuste deste ensaio está ativo nos aplicativos.

De 2026-12-19T16:00:00Z até 2026-12-20T20:44:15Z (UTC). Estações e horas com medição 52 de 270 encerradas. Pendentes 270.

## Probabilidade de chuva

Corte de 30% para simular um sinal. Brier menor indica menor erro. Somente pares com todos os métodos entram nas contagens. Cada estação pode contribuir em várias horas.

| Evento | Método | Pares | Detectadas | Falsos sinais | Perdas | Brier |
|---|---|---:|---:|---:|---:|---:|
| Caminho · pelo menos 0,2 mm | Original | 52 | 1 | 27 | 0 | 0,2087 |
| Caminho · pelo menos 0,2 mm | Isotônica | 52 | 0 | 8 | 1 | 0,0544 |
| Caminho · pelo menos 0,2 mm | Logística | 52 | 1 | 23 | 0 | 0,1730 |
| Caminho · pelo menos 0,2 mm | Bayes hierárquico | 52 | 1 | 27 | 0 | 0,1759 |
| Caminho · pelo menos 6 mm | Original | 52 | 0 | 0 | 0 | 0,0001 |
| Caminho · pelo menos 6 mm | Isotônica | 52 | 0 | 0 | 0 | 0,0001 |
| Caminho · pelo menos 6 mm | Logística | 52 | 0 | 0 | 0 | 0,0002 |
| Caminho · pelo menos 6 mm | Bayes hierárquico | 52 | 0 | 0 | 0 | 0,0004 |
| Ponto · mais de 0,1 mm | Original | 52 | 1 | 37 | 0 | 0,4021 |
| Ponto · mais de 0,1 mm | Isotônica | 52 | 0 | 0 | 1 | 0,0325 |
| Ponto · mais de 0,1 mm | Logística | 52 | 1 | 30 | 0 | 0,3134 |
| Ponto · mais de 0,1 mm | Bayes hierárquico | 52 | 1 | 33 | 0 | 0,3284 |

## Movimento da chuva estimada pelo satélite GOES-19

Rodadas com os três quadros válidos · 2 de 4. Estimativas emitidas para horas encerradas · 1. Pares comuns com medição · 0.

Usamos apenas a primeira hora completa. Falta de dados ou movimento inconclusivo deixam a extrapolação sem valor. As taxas estimadas por satélite são diferentes das medições na superfície.


Amostra exploratória. As fontes de previsão e as regras dos aplicativos podem mudar. Veja os testes de [Google Weather e WeatherNext 3](external.md) nos respectivos horários. [Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROXIMAS.md) · [Detalhes](near-term.json)
