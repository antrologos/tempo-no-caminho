# Chuva nos próximos 15, 30, 60 e 120 minutos

O ensaio `imediato-v1` estima o acumulado em mm em 90 locais do [painel nacional](shadow.py) e oito bairros de Blumenau. É experimental. Não muda os alertas, não treina modelos com previsões externas e não atribui probabilidade aos acumulados. O [teste da previsão por minuto do Google](EXTERNAS.md) permanece separado.

## Duas janelas para cada duração

- **Imediata.** Depois de reunir os dados, reservamos de 60 a 120 segundos até um minuto inteiro futuro. No JSON, `latest.immediate` indica o início UTC e `latest.rows[ponto].immediate["15"]` dá o acumulado dos 15 minutos seguintes a esse início. As outras chaves são `30`, `60` e `120`. Confira os horários. Uma rodada arquivada não representa o tempo atual.
- **Verificável.** O mesmo cálculo usa o próximo quarto de hora UTC, registrado em `start`, para coincidir com os intervalos dos sensores. `combined` contém os quatro acumulados dessa janela. Apenas esses valores entram no placar. O erro medido não se transfere automaticamente para a janela imediata.
- **Emissão.** O instante de referência dos insumos é `decision`. A leitura das imagens pode terminar depois dele. O registro guarda o fim do cálculo em `sealed`. Se o cálculo ultrapassar o início imediato ou faltar menos de um minuto para a janela de verificação, descartamos a emissão. Cada quarto de hora admite uma só emissão com SHA-256. A assinatura detecta mudanças acidentais. A hora do commit pode ser posterior à emissão. O leitor verifica o painel, os horários e a integridade. Mudanças futuras de método ou cadastro devem ganhar outra versão sem reescrever o histórico.

## Fontes e regra a testar

1. A [Defesa Civil de Blumenau](https://defesacivil.blumenau.sc.gov.br/d/) publica acumulados de 15, 30 e 60 minutos e [descreve a rede](https://defesacivil.blumenau.sc.gov.br/c/meteorologia/estacao). Lemos a hora local em America/Sao_Paulo e aceitamos apenas horários de leitura em múltiplos de cinco minutos com até 15 minutos de idade. O insumo de superfície é o último acumulado de 15 minutos. A referência mantém essa taxa pelos próximos 15, 30, 60 e 120 minutos. Os demais acumulados servem para verificação. Os oito nomes e regiões ficam em [nowcast.py](nowcast.py). Para recortar as imagens usamos os centroides dos bairros homônimos da [malha municipal](https://defesacivil.blumenau.sc.gov.br/static/bairros/bairros.geojson), aproximados a quatro casas decimais. A localização exata dos pluviômetros não consta da tabela. A diferença espacial limita o teste.
2. Os três quadros de [GOES-19 RRQPE](GOES_RAIN.md) e, quando existir uma origem local autorizada, de [radar em mm/h](RADAR_BR.md) passam separadamente pelos [controles de movimento](ADVECCAO.md). Estimamos direção de destino em graus horários desde o norte e velocidade em km/h. Validamos a previsão do terceiro quadro antes de extrapolar a taxa por integração numérica ao longo do deslocamento. O tempo desde o último quadro até cada início é incluído. A trajetória precisa permanecer inteira na grade, sem lacunas. Uma trajetória de 15 minutos pode ser válida mesmo quando a de 120 sai da grade. O satélite estima precipitação e não observa diretamente a chuva no solo. O radar fica ausente sem `RADAR_BR_DIR`.
3. Usamos o movimento validado do radar e, se faltar, o do GOES. Com leitura local recente, calculamos a média simples entre o volume extrapolado e a persistência do pluviômetro. Sem movimento validado, preferimos a persistência do pluviômetro, depois a taxa mantida de radar, depois a do GOES. Sem dados, o valor fica nulo. Essa ordem e esses pesos são hipóteses.
4. O teste binário com [GLM](LIGHTNING.md) usa o cache existente `meteo-agora/lightning.json`. Exige janela completa de dez minutos encerrada há até 15 minutos. Conta flashes a até 20 km, inclusive os intranuvem. Compara o corte de 0,2 mm com a hipótese de baixá-lo a 0,05 mm na presença de flashes. As decisões ficam em `immediate_glm` e `combined_glm`. Não inferimos chuva só de um flash nem segurança pela falta dele. Preservamos a contagem de falsos sinais e perdas que essa hipótese produzir. Visibilidade de METAR não mede o acumulado.

## Conferência prospectiva

O relatório dos últimos sete dias mantém apenas intervalos encerrados. Para Blumenau buscamos o acumulado publicado com início e fim exatos ou somamos dois meios intervalos completos e disjuntos, recursivamente até 15 minutos. Os 120 minutos exigem ao menos duas leituras. Conflitos no mesmo período anulam a medição. Não repartimos uma hora em minutos, não deslocamos o horário e não completamos ausências com zeros. As leituras de 15 minutos podem terminar fora de um quarto de hora. Atraso do agendador e desencontro de relógios podem restringir muito o pareamento.

Com `--data`, o bloco nacional usa os mesmos filtros de qualidade das observações do laboratório. Compara 60 e 120 minutos só em hora cheia, com uma ou duas horas observadas consecutivas. A referência nacional é a persistência da taxa do GOES. Cada método compete com a própria referência exclusivamente na interseção de pares válidos. O relatório separa cobertura, erro absoluto médio, chuva detectada, falsos sinais e perdas. As estações próximas e as janelas sobrepostas não são independentes.

**Primeiros testes locais em 20/12/2026.** Às 17h26 UTC a consulta municipal trouxe oito leituras de 17h20. O boletim GLM do ramo local era do dia anterior. Os catálogos GOES consultados não tinham quadros recentes. Nenhuma dessas ausências prova tempo seco. Na reprodução de 12 sequências reais de 01/11/2026, a cada duas horas, corte no minuto 04 e início no minuto 15, o movimento passou pelos controles em 49 de 1.176 casos para 15 e 30 minutos, 42 para 60 e 22 para 120. Esse teste mede disponibilidade de trajetória. Ainda não há demonstração de ganho.

## Operação

A [rotina](../.github/workflows/imediato.yml) preserva emissões no ramo `lab-imediato`. A cada 15 minutos previstos pelo agendador, uma consulta municipal de até 256 KiB e, com `--goes`, dois catálogos de até 64 KiB e três arquivos de até 5 MiB cada. Sem repetição automática. No máximo 96 rodadas programadas por dia, até 576 solicitações externas e cerca de 1,45 GiB diários se todas atingirem o teto. Não há chamada paga nem chave de previsão. Há uso de rede, armazenamento e tempo dos executores. O GLM é reutilizado localmente. `LAB_NOWCAST_DISABLED=true` desliga a rotina e `LAB_GOES_RAIN_DISABLED=true` desliga a consulta RRQPE.

Use Python com NumPy e h5py nas versões de [requirements.txt](requirements.txt). O primeiro e o último comando não usam rede. Para a emissão, aponte `CACHE` para uma pasta com o boletim de raios e `STORE` para `experiments/imediato-v1` no arquivo persistente. O relatório nacional opcional usa a pasta `data` do ramo `lab-open-data`.

```sh
python3 -m unittest lab.test_nowcast lab.test_advection
python3 -m lab.nowcast --store "$STORE" --cache "$CACHE" --freeze --goes --output "$REPORTS"
python3 -m lab.nowcast --store "$STORE" --data "$DATA" --output "$REPORTS"
```
