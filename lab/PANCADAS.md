# Pancadas isoladas na próxima hora

Dos 54 casos de chuva isolada em uma hora, a aproximação detectou **8** e a persistência, **5**. Os três acertos adicionais custaram **18 falsos avisos a mais** nesse recorte. As duas pancadas isoladas de pelo menos 6 mm ficaram sem aviso de chuva forte pelos três métodos. O resultado não justifica mudar os alertas.

[Resultados completos](pulse_results.json) · [Sinal](pulse.py) · [Reconstituição](pulse_replay.py) · [Ensaio imediato](IMEDIATO.md)

## O que conta como pancada isolada

Para a janela das 16h às 17h UTC, exigimos pelo menos **0,2 mm** no pluviômetro nessa hora e menos de 0,2 mm tanto das 15h às 16h quanto das 17h às 18h. Isso identifica uma hora de chuva entre duas horas secas. Não sabemos se choveu cinco minutos ou quase uma hora, se houve convecção nem se as localidades próximas ficaram secas. Uma pancada curta que atravessa a hora cheia pode cair em duas janelas.

As medições entram **somente depois da previsão**, inclusive a anterior. O recorte de **início** exige uma hora anterior seca, mesmo sem leitura seguinte. **Continuação** exige chuva na hora anterior. **Isolada** é parte dos inícios. Não se somam os três recortes. O total também inclui as horas sem leitura anterior. Medição ausente nunca vira zero.

Para contar os falsos avisos, cada recorte inclui também as horas abaixo do limiar com os mesmos vizinhos. Assim, um falso no recorte isolado de 0,2 mm é um sinal em meio a três horas secas. Um falso no limiar de **6 mm** pode ter tido chuva fraca. O limiar das horas vizinhas continua sendo 0,2 mm.

## O que o satélite mostrou antes da chuva

Em **37 das 54** horas isoladas, nenhum pixel chegou a 0,2 mm/h em um raio de 20 km nos três quadros anteriores. Esse foi o caso da maior ocorrência, em **Araguaína, TO**. O pluviômetro do Cemaden em Pedra Alta registrou cerca de 24,6 mm entre 18h e 19h UTC de 18/12, com zero nas duas horas vizinhas. Em Curitiba, PR, o de Novo Mundo registrou 6,2 mm entre 22h e 23h UTC do mesmo dia. Ali os três métodos indicaram chuva, mas perderam a intensidade.

A aproximação acrescentou três detecções à persistência. Em Campo Verde, MT, e em Brasília, DF, choveu 1,4 mm em cada local em 18/12. Em Itajaí, SC, o pluviômetro marcou 5 mm em 19/12. Neste último caso, o núcleo apareceu a 10 km no terceiro quadro. Não havia núcleo no raio de busca nos dois anteriores.

O recorte inclui **38 leituras de exatamente 0,2 mm**. É possível que o satélite não tenha detectado chuva fraca, que a chuva tenha se formado depois ou que tenha vindo de fora do raio. O teste não distingue essas causas. Ampliar o aviso para toda a vizinhança detectou 12 das 54 ocorrências, mas gerou 96 falsos nesse recorte, contra 61 com a aproximação e 43 com a persistência.

## Resultados por período

Cada trio mostra **aproximação / vizinhança / persistência**. As perdas são eventos sem aviso entre os pares comparáveis. No total de todas as horas, a aproximação detectou 68 das 180 chuvas de pelo menos 0,2 mm, com 105 falsos. A persistência detectou 56, com 79 falsos. No limiar de 6 mm ambas detectaram 2 de 26, com 25 e 22 falsos, respectivamente.

| Dezembro de 2026 | mm | Recorte | Pares | Eventos | Acertos | Falsos | Perdas |
|---|---:|---|---:|---:|---:|---:|---:|
| 19 e 20/12 | 0,2 | Total | 1667 | 82 | 24 / 38 / 18 | 32 / 51 / 24 | 58 / 44 / 64 |
| 19 e 20/12 | 0,2 | Início | 1349 | 31 | 8 / 10 / 6 | 21 / 35 / 15 | 23 / 21 / 25 |
| 19 e 20/12 | 0,2 | Isolada | 1095 | 15 | 3 / 4 / 2 | 15 / 26 / 9 | 12 / 11 / 13 |
| 19 e 20/12 | 0,2 | Continuação | 74 | 37 | 14 / 23 / 11 | 6 / 10 / 6 | 23 / 14 / 26 |
| 19 e 20/12 | 6 | Total | 1667 | 13 | 1 / 2 / 1 | 13 / 18 / 10 | 12 / 11 / 12 |
| 19 e 20/12 | 6 | Início | 1349 | 2 | 0 / 0 / 0 | 6 / 10 / 5 | 2 / 2 / 2 |
| 19 e 20/12 | 6 | Isolada | 1095 | 0 | 0 / 0 / 0 | 3 / 5 / 2 | 0 / 0 / 0 |
| 19 e 20/12 | 6 | Continuação | 74 | 8 | 1 / 1 / 1 | 5 / 6 / 5 | 7 / 7 / 7 |
| 18/12 | 0,2 | Total | 1913 | 98 | 44 / 53 / 38 | 73 / 115 / 55 | 54 / 45 / 60 |
| 18/12 | 0,2 | Início | 1770 | 57 | 17 / 21 / 11 | 55 / 87 / 41 | 40 / 36 / 46 |
| 18/12 | 0,2 | Isolada | 1625 | 39 | 5 / 8 / 3 | 46 / 70 / 34 | 34 / 31 / 36 |
| 18/12 | 0,2 | Continuação | 97 | 38 | 26 / 31 / 26 | 13 / 20 / 11 | 12 / 7 / 12 |
| 18/12 | 6 | Total | 1913 | 13 | 1 / 1 / 1 | 12 / 12 / 12 | 12 / 12 / 12 |
| 18/12 | 6 | Início | 1770 | 7 | 1 / 1 / 1 | 7 / 7 / 7 | 6 / 6 / 6 |
| 18/12 | 6 | Isolada | 1625 | 2 | 0 / 0 / 0 | 4 / 4 / 4 | 2 / 2 / 2 |
| 18/12 | 6 | Continuação | 97 | 6 | 0 / 0 / 0 | 3 / 3 / 3 | 6 / 6 / 6 |

Usamos 50 estações do INMET e 40 pluviômetros do Cemaden. O [período já examinado](SHORT_STORM.md) teve 25 janelas com início de 19/12 às 16h até 20/12 às 16h UTC. Das 2.250 oportunidades, 1.667 tinham medição e previsão. Houve 15 horas isoladas em 14 pontos. Em 11 delas o satélite ficou abaixo de 0,2 mm/h no raio de 20 km. Faltou a leitura seguinte em 5 dos 31 inícios medidos.

O outro bloco cobre as 24 janelas com início em 18/12 UTC, com imagens adicionais e as mesmas regras. Das 2.160 oportunidades, 1.914 tinham medição e 1.913 também tinham previsão. O caso medido sem previsão ficou abaixo de 0,2 mm. Houve 39 horas isoladas em 32 pontos. Em 26 delas o satélite ficou abaixo de 0,2 mm/h no raio de 20 km. Faltou a leitura seguinte em 5 dos 57 inícios comparáveis.

Escolhemos o dia adicional pela cobertura das medições. Não ajustamos raios, taxas ou regras aos desfechos. Os dois blocos são retrospectivos e próximos no tempo. Estações diferentes podem ter registrado a mesma tempestade. A confirmação exige novas emissões e outros períodos de chuva.

## Três sinais nos mesmos locais e horários

1. **Persistência** mantém a última taxa no centro por uma hora. Sinaliza a partir de 0,2 ou 6 mm/h, conforme o alvo.
2. **Vizinhança** conserva todos os sinais da persistência e acrescenta um sinal quando há um núcleo a até 12 km no último quadro. Para um alvo de 0,2 mm, o núcleo deve atingir 0,4 mm/h no pixel e em pelo menos cinco dos nove pixels ao redor, incluindo o próprio. Para 6 mm, exige-se 12 mm/h. Essa taxa, se sustentada por meia hora, atingiria o limiar. A duração é desconhecida.
3. **Aproximação** também conserva a persistência. Para acrescentar um sinal, exige o núcleo a até 12 km e que a distância ao núcleo mais próximo não aumente de um quadro para o próximo e diminua pelo menos 4 km no total. A busca vai até 20 km. Na ausência de núcleo, usamos 20 km como limite inferior. Assim, um núcleo que surge perto também pode disparar o sinal. Uma aproximação forte implica sinal de chuva mesmo dentro de uma área fraca estacionária.

O método mede a distância até a borda de uma área estimada pelo satélite. Núcleos distintos podem se alternar, crescer ou dissipar. Não se estabelece uma trajetória. A [advecção validada](ADVECCAO.md) e o [ensaio de chuva forte em duas horas](SHORT_STORM.md) continuam separados.

Usamos os três quadros do [GOES-19 Enterprise](GOES_RAIN.md), com 9 a 11 minutos entre eles, o último encerrado no máximo 20 minutos antes da decisão. A reconstituição fixa a decisão seis minutos antes da hora cheia e verifica fim da varredura, criação e publicação. Exigimos a grade local de 2 km e os três recortes centrais completos de 23 × 23 pixels, com margem para o filtro de vizinhança. Se faltar suporte, os três sinais ficam ausentes. A resolução efetiva varia com a geometria do satélite.

## Próximas emissões

O [ensaio imediato](nowcast.py) registra `pulse` antes de cada janela nacional que começa em hora cheia UTC. Reutiliza os mesmos quadros, sem consulta extra. Cada ponto sem previsão fica com valor nulo. A verificação espera o encerramento da hora seguinte e usa apenas registros assinados com a versão `pancada-1h-v1`. O sinal cobre a primeira hora. Esperar duas horas permite conferir se a chuva foi isolada.

O [relatório](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/nowcast.md) mostra os três métodos. O [JSON](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/nowcast.json) traz o placar em `pulse` quando há acesso à base nacional de medições. O teste não modifica os avisos dos aplicativos.

## Reprodução

Use as dependências de [requirements.txt](requirements.txt) e o [acervo de medições](https://github.com/antrologos/tempo-no-caminho/tree/8e18158c8735b7c86658a0f793f1cee5331f5ecb) do ramo `lab-open-data` até 20/12/2026 às 17h13min22s UTC. Na raiz do repositório, com o commit disponível localmente, prepare as pastas. Se já tiver os arquivos GOES, indique as pastas existentes em `ARCHIVE` e `EARLY_ARCHIVE`.

```sh
DATABASE=$(mktemp -d)
git archive 8e18158c8735b7c86658a0f793f1cee5331f5ecb data | tar -x -C "$DATABASE"
export ARCHIVE="$DATABASE/original" EARLY_ARCHIVE="$DATABASE/early"
```

Só a etapa abaixo consulta a NOAA. Ela reutiliza os arquivos presentes. O período original ocupa 136,1 MB. Os 72 novos quadros e 24 catálogos de 18/12 ocupam 126,9 MB. Os catálogos da NOAA podem mudar. Cada bloco guarda em `archive_sha256` a assinatura dos arquivos lidos em ordem.

```sh
python3 - <<'PY'
import os
from pathlib import Path
from lab.goes_check import FIRST, HOUR, replay_hour
from lab.pulse_replay import EARLY

for path, first, hours in (("ARCHIVE", FIRST, 25), ("EARLY_ARCHIVE", EARLY, 24)):
    for i in range(hours):
        replay_hour(Path(os.environ[path]), first + i*HOUR, capture=True)
PY
```

A conferência roda em disco. O JSON inclui a lista de horas isoladas, os acumulados horários em mm e as distâncias dos núcleos em cada imagem. Em `scores`, `missing_previous` reúne as horas sem leitura anterior e `missing_following` os inícios sem leitura seguinte. `silent_events` conta os eventos com cobertura completa e nenhuma taxa de pelo menos 0,2 mm/h em até 20 km nos três quadros.

```sh
python3 -m unittest lab.test_pulse
python3 -m lab.pulse_replay --data "$DATABASE/data" --archive "$ARCHIVE" \
  --early-archive "$EARLY_ARCHIVE" --output "$DATABASE/pancadas.json"
cmp lab/pulse_results.json "$DATABASE/pancadas.json"
```
