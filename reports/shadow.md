# As correções melhoram as próximas previsões?

<!-- external-comparison -->
> [Google Weather e WeatherNext 3 · resultados e cobertura](external.md) · 2026-12-20T16:48:39Z
>
> **Google Weather** · 0 pares no teste de minutos. Sem chave disponível no GitHub Actions. Nenhuma consulta nesta rodada.
>
> **WeatherNext 3** · 0 pares com consulta antecipada confirmada, 6 blocos de dez locais pendentes e 1581 pares históricos. Os testes usam alvos diferentes.
<!-- /external-comparison -->

Corte de 2026-12-20T16:48:12Z · Horários em UTC · Ensaio br-rain-v1.

**Os aplicativos continuam com as previsões originais.** As alternativas ficam registradas antes de cada hora. Um candidato só entra na comparação se houver medição correspondente.

Há **4500** combinações de estação e hora aguardando o fim do intervalo. Uma estação pode contribuir em várias horas. Reedições da mesma hora não multiplicam os acertos.

O treino usa somente informações anteriores à emissão. As linhas de treino nunca contam como acertos do ajuste que as usou.

## Dados do ajuste com corte em 2026-12-20T14:44:46Z

| Alvo por hora | Pares | Ocorrências | Dias | Estações |
|---|---:|---:|---:|---:|
| Caminho · pelo menos 0,2 mm | 1456 | 75 | 2 | 87 |
| Caminho · pelo menos 6 mm | 1456 | 12 | 2 | 87 |
| Ponto · mais de 0,1 mm | 1456 | 75 | 2 | 87 |

## Acompanhamento exploratório

De 21/12/2026 a 28/03/2027. O erro de Brier menor indica probabilidades melhores. Cada linha compara exatamente as mesmas estações e horas com a previsão original. As duas últimas colunas mostram candidato / original segundo um corte experimental de 30%. Esses sinais não são notificações do celular.

O placar só abrange as versões e antecedências representadas. Para cada estação e hora, vale a rodada mais recente disponível em tempo hábil. Confira a distribuição no arquivo JSON.

### Caminho · pelo menos 0,2 mm

0 pares, 0 ocorrências e 0 dias com dados.

Ainda sem horas futuras verificadas nesta janela.

### Caminho · pelo menos 6 mm

0 pares, 0 ocorrências e 0 dias com dados.

Ainda sem horas futuras verificadas nesta janela.

### Ponto · mais de 0,1 mm

0 pares, 0 ocorrências e 0 dias com dados.

Ainda sem horas futuras verificadas nesta janela.

## Teste reservado

O ajuste de confirmação fica fixo a partir de 29/03/2027. As 26 semanas seguintes têm uma leitura única com corte em 04/10/2027. O resultado pode solicitar revisão científica. Nenhum peso é ativado automaticamente.

- Caminho · pelo menos 0,2 mm · aguardando o corte
- Caminho · pelo menos 6 mm · aguardando o corte
- Ponto · mais de 0,1 mm · aguardando o corte

[Critérios, referências, falhas e intervalos por bloco](shadow.json) · [Protocolo](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ENSAIO.md) · [Comparação das fontes](paired.md) · [Auditoria espacial e temporal](sources.md)

Dados abertos de Open-Meteo, INMET, Cemaden e NOAA. Leituras do Cemaden são provisórias. Google Weather e WeatherNext 3 em tempo real ficam fora deste treino.
