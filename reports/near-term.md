# Quanto erramos nas duas próximas horas completas?

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-21T00:12:00Z
>
> **Google Weather** · 9 pares no teste de minutos. Comparação com boletins de aeroportos concluída.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 54 blocos de dez locais pendentes e 1945 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

Experimento de curto prazo. Nenhum ajuste deste ensaio está ativo nos aplicativos.

De 2026-12-19T16:00:00Z até 2026-12-20T22:52:39Z (UTC). Estações e horas com medição 226 de 450 encerradas. Pendentes 270.

## Probabilidade de chuva

Corte de 30% para simular um sinal. Brier menor indica menor erro. Somente pares com todos os métodos entram nas contagens. Cada estação pode contribuir em várias horas.

| Evento | Método | Pares | Detectadas | Falsos sinais | Perdas | Brier |
|---|---|---:|---:|---:|---:|---:|
| Caminho · pelo menos 0,2 mm | Original | 226 | 11 | 74 | 7 | 0,1497 |
| Caminho · pelo menos 0,2 mm | Isotônica | 226 | 4 | 19 | 14 | 0,0812 |
| Caminho · pelo menos 0,2 mm | Logística | 226 | 9 | 58 | 9 | 0,1303 |
| Caminho · pelo menos 0,2 mm | Bayes hierárquico | 226 | 11 | 71 | 7 | 0,1325 |
| Caminho · pelo menos 6 mm | Original | 226 | 0 | 0 | 0 | 0,0001 |
| Caminho · pelo menos 6 mm | Isotônica | 226 | 0 | 0 | 0 | 0,0001 |
| Caminho · pelo menos 6 mm | Logística | 226 | 0 | 0 | 0 | 0,0001 |
| Caminho · pelo menos 6 mm | Bayes hierárquico | 226 | 0 | 0 | 0 | 0,0003 |
| Ponto · mais de 0,1 mm | Original | 226 | 15 | 129 | 3 | 0,3183 |
| Ponto · mais de 0,1 mm | Isotônica | 226 | 0 | 0 | 18 | 0,0749 |
| Ponto · mais de 0,1 mm | Logística | 226 | 13 | 105 | 5 | 0,2479 |
| Ponto · mais de 0,1 mm | Bayes hierárquico | 226 | 15 | 122 | 3 | 0,2615 |

## Movimento da chuva estimada pelo satélite GOES-19

Rodadas com os três quadros válidos · 3 de 5. Estimativas emitidas para horas encerradas · 1. Pares comuns com medição · 0.

Usamos apenas a primeira hora completa. Falta de dados ou movimento inconclusivo deixam a extrapolação sem valor. As taxas estimadas por satélite são diferentes das medições na superfície.


Amostra exploratória. As fontes de previsão e as regras dos aplicativos podem mudar. Veja os testes de [Google Weather e WeatherNext 3](external.md) nos respectivos horários. [Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROXIMAS.md) · [Detalhes](near-term.json)
