# O que melhorou e o que ainda falha na previsão de chuva

**20 de dezembro de 2026 · Caminho 5.16.2 e Ponto 1.1.1**

Corrigimos a entrega do aviso por minuto no Caminho e a interpretação da intensidade no Ponto. Ainda não há evidência suficiente de que os aplicativos estejam prevendo melhor as pancadas fortes. Os ajustes científicos rodam em paralelo, sem alterar os pesos dos aplicativos.

O corte de dados é [8e18158](https://github.com/antrologos/tempo-no-caminho/tree/8e18158c8735b7c86658a0f793f1cee5331f5ecb), às 17h13min22s UTC. Os [relatórios atualizados](README.md) podem ter outros números. Uma estação por uma hora conta como um caso. Uma tempestade pode gerar vários casos. Nenhuma lacuna conta como tempo seco.

## Onde há possibilidade de reduzir erros

Comparamos a chance atual com um ajuste bayesiano que permite diferenças por região e antecedência. Usamos somente medições disponíveis antes do início de cada bloco de teste. Para comparar decisões, simulamos um aviso a partir de 30% de chance de chuva. Esse limite serve para a avaliação e não representa o som da navegação.

| Aplicativo e regra | Chuvas detectadas entre 38 | Falsos avisos | Chuvas perdidas | Erro das probabilidades¹ |
|---|---:|---:|---:|---:|
| Ponto atual | 21 | 225 | 17 | 0,08412 |
| Ponto com ajuste | 21 | 172 | 17 | 0,06577 |
| Caminho atual | 22 | 135 | 16 | 0,04620 |
| Caminho com ajuste | 21 | 121 | 17 | 0,04387 |

¹ Escore de Brier. Quanto menor, melhor. O Ponto considera mais de 0,1 mm na hora e o Caminho, pelo menos 0,2 mm. Compare cada app com sua própria versão ajustada.

No Ponto, a simulação retirou 53 falsos avisos sem aumentar o total de perdas. No Caminho, retirou 14 e perdeu uma chuva a mais. Entre 2.250 combinações de estação e hora, faltavam 583 medições. Dos 1.667 pares restantes, 474 ainda não permitiam calcular todos os ajustes, incluindo 44 casos com chuva. Restaram 1.193 pares em 87 estações, com chuva em apenas dois dias. A seleção muda o resultado. Precisamos repetir o teste com dias novos e verificar se a melhora persiste por região, antecedência e intensidade antes de adotar uma regra.

## A maior falha está na intensidade

Em 1.667 pares, houve 13 horas com pelo menos 6 mm em sete estações. Na reconstrução com fontes abertas, o sinal de chuva forte do Caminho identificou zero delas. O Ponto identificou uma e deu quatro sinais falsos. O acumulado horário pode esconder uma pancada curta e forte.

- **Umidade, instabilidade e previsão de pancadas.** Exigir esses três indícios em pelo menos dois modelos acrescentou 17 falsos avisos e nenhuma detecção. Retirar a exigência de umidade recuperou duas horas com 28 falsos avisos. Retirar a de pancadas ou trovoadas recuperou seis com 620 falsos avisos.
- **WeatherNext 3.** Em 1.621 pares, aceitar também o cenário de volume alto do modelo (percentil 90 de pelo menos 6 mm) recuperou duas das 13 e criou sete falsos avisos. A faixa entre os percentis 10 e 90 incluiu 93,8% das medições, mas nenhum dos 13 volumes fortes. Prever que a chuva ultrapassa 6 mm difere de acertar o volume. Essa consulta ao histórico foi feita depois dos eventos. O laboratório separa esse resultado das previsões registradas antecipadamente.
- **Google Weather.** O teste por minuto compara a indicação de precipitação no horário do boletim de um aeroporto. Não equivale à medição de milímetros acumulados na hora. A [avaliação separada](EXTERNAS.md) identifica cobertura, recusas e pendências. A API também não comprova o que o aplicativo do Google mostrou em um celular.

## O satélite recuperado teria ajudado?

O [produto atualizado da NOAA](GOES_RAIN.md) permitiu recuperar 75 imagens. Reconstituímos 25 horas seguidas para os 90 locais do painel nacional. Para cada hora só entraram imagens já publicadas seis minutos antes do início. Usamos movimento quando validado e, nos demais casos com taxa válida, mantivemos essa taxa até o fim da hora. Comparamos a nova indicação com o sinal de 30% de probabilidade do Caminho aberto já registrado antes de cada hora. A comparação tem 1.667 pares, incluindo mais horas do que o ensaio bayesiano.

| Chuva na hora | Ocorrências | Acertos atuais | Falsos atuais | Acertos adicionais ao aceitar também o satélite | Falsos adicionais | Ainda perdidas |
|---|---:|---:|---:|---:|---:|---:|
| Pelo menos 0,2 mm | 82 | 54 | 276 | 2 | 14 | 26 |
| Pelo menos 6 mm | 13 | 0 | 0 | 1 | 11 | 12 |

Houve movimento validado em 26 das 2.250 combinações, 19 delas com medição e previsão original. Nessas 19, o erro absoluto médio foi de 2,24 mm ao deslocar a chuva e 1,69 mm ao manter a taxa. Esses resultados desaconselham adicionar automaticamente o sinal aos avisos. A análise é retrospectiva, tem só dois dias e compara medições pontuais com estimativas de área. As perdas do satélite e do WeatherNext podem coincidir. Não some os acertos.

## O que mudaria na viagem

Em 520 saídas simuladas por 24 trajetos, havia previsão e medição em 851 de 1.125 passagens. Em 15 dessas 851, a estação mediu pelo menos 2 mm na hora seguinte. Doze tinham chance de chuva comum de pelo menos 30% e sete mostraram trovoada, só uma com antecedência. Nenhum dos 15 casos acionou o aviso específico de intensidade pela previsão horária aberta. Os sinais podem coincidir. A simulação usa o código dos aplicativos, GPS e áudio simulados, sem histórico pessoal ou respostas reais por minuto.

O Caminho passou a tocar também quando a previsão por minuto, se ativada, já indica risco na passagem. O Ponto explica como uma pancada forte e curta pode gerar um acumulado baixo. Essas correções evitam perder ou contradizer informações já disponíveis.

### O intervalo entre consultas importa

Em um percurso fictício de uma hora, deslocamos uma pancada minuto a minuto e simulamos a atualização a cada dez minutos. As duas configurações consumiram 20 páginas simuladas por viagem. Entre parênteses está o total de toques antes da chuva.

| Minutos à frente consultados | Chuva de 1 min | Chuva de 5 min | Chuva de 10 min |
|---|---:|---:|---:|
| 0, 10, 30, 60 · atual | 6/60 (5) | 26/56 (25) | 51/51 (50) |
| 0, 15, 30, 60 · teste | 11/60 (8) | 51/56 (40) | 51/51 (45) |

O segundo arranjo detectou mais pancadas breves, mas perdeu cinco avisos antecipados para episódios de dez minutos. Precisamos conferir velocidades, desvios e chuvas localizadas antes de mudar a navegação. Esse teste mede o funcionamento do aplicativo com uma previsão fictícia perfeita.

## O que agora fica registrado

O [ensaio de 15, 30, 60 e 120 minutos](IMEDIATO.md) reserva intervalos futuros. Há 90 locais nacionais e oito bairros de Blumenau. Só os sensores com intervalos compatíveis permitem verificar os primeiros 15 e 30 minutos. A disponibilidade de satélite, raios, pluviômetro e radar é registrada separadamente. O radar quantitativo exige uma fonte local autorizada em mm/h e ainda não está ativo no fluxo público. Um ponto cadastrado pode ficar sem previsão ou sem medição.

Veja os métodos de [calibração](CALIBRACAO.md), [chuva forte](TEMPESTADES.md), [WeatherNext 3](CONTRIBUICAO.md) e [navegação](NAVEGACAO.md). Para reproduzir o corte, use o código desta edição, Python com as dependências do laboratório e Node.js 18 ou superior. Execute na raiz do repositório.

```sh
git fetch origin lab-open-data
amostra=$(mktemp -d)
git archive 8e18158c8735b7c86658a0f793f1cee5331f5ecb data benchmarks experiments trials panels | tar -x -C "$amostra"
for estudo in calibration storm wn_skill live_replay
do
  python3 -m lab."$estudo" --data "$amostra/data" --output "$amostra/reports" --as-of 2026-12-20T17:13:22Z
done
python3 -m lab.short_verify --spacing
```

Para reproduzir o ensaio adicional do satélite, o comando abaixo baixa os catálogos e quadros públicos da NOAA, cerca de 131 MiB. Retire `--capture` para repetir o teste com a cópia local. A reprodução usa o horário de publicação dos arquivos disponíveis no catálogo consultado. Uma eventual substituição de arquivos pela NOAA pode alterar a amostra.

```sh
python3 -m lab.goes_check --data "$amostra/data" --archive "$amostra/enterprise" --capture
```
