# Laboratório meteorológico do Tempo no Caminho

> **Atualização de 20/12/2026.** A nova [comparação direta](PRODUTOS.md) substitui os ensaios automáticos anteriores. [Ver placar](https://github.com/antrologos/tempo-no-caminho/tree/lab-google). A prova de 84 dias foi suspensa antes do início. O material abaixo documenta a pesquisa anterior. As rotinas de medições continuam ativas.

[Os avisos já estão melhores?](DECISAO.md) · [Viagens completas](VIAGENS.md) · [Próximos minutos](IMMEDIATE_SKILL.md) · [Temperatura e vento](EMOS.md) · [Critérios da prova de chuva](PROVA_CONJUNTA.md)

[O que a combinação acrescenta, atraso do radar e testes de temperatura, umidade e vento](VALIDACAO.md) · Evidências, nove artigos e próximos testes

[Calibração regional e WeatherNext 3 em 22 sábados](retrospective/REGIOES.md) · [Pancadas isoladas](PANCADAS.md) · [Radar no Brasil](RADAR_BR.md) · [Lacunas de coleta](IMEDIATO.md#como-reduzir-as-lacunas-sem-inventar-medições)

[O que mudou nos avisos em 22 novas datas](retrospective/AVISOS.md) · [Chuva forte nas próximas duas horas](SHORT_STORM.md) · [Acompanhamento com previsões registradas antes da chuva](CONTRIBUICAO.md)

[O que melhorou e o que ainda falha na previsão de chuva](BALANCO.md) · Comparação de 20/12/2026 com os mesmos dados e instruções para reprodução.

[Combinar o GFS e o WeatherNext 3 reduz falsos avisos e perdas?](retrospective/WEATHERNEXT.md) · [Plano de análise](retrospective/PROTOCOLO-WN3.md) · [Dados da comparação](retrospective/comparacao-wn3.json)

[Dois anos de treino ajudam a prever a chuva?](retrospective/RESULTADOS.md) · [Método e reprodução](retrospective/README.md) · [Comparações por região e prazo](retrospective/resultado.json)

## O que está sendo testado nos dois aplicativos

| Pergunta | Resultados | Método |
|---|---|---|
| O aviso apareceria ou tocaria na estrada? | [Viagens simuladas](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/live_replay.md) | [Navegação](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/NAVEGACAO.md) |
| Conseguimos prever pancadas fortes? | [Detecções e falhas](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/storm.md) | [Condições de tempestade](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/TEMPESTADES.md) |
| A chuva pode chegar em 15, 30, 60 ou 120 minutos? | [Últimas emissões](https://github.com/antrologos/tempo-no-caminho/blob/lab-imediato/reports/nowcast.md) · [Verificação nacional](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/nowcast.md) | [Curto prazo](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/IMEDIATO.md) |
| O ajuste funciona em outra data ou região? | [Ganho e regressões](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/calibration.md) | [Calibração](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/CALIBRACAO.md) |
| Quais chuvas o WeatherNext 3 acrescentaria? | [Acertos e falsos sinais adicionais](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/wn_skill.md) | [Distribuição de volumes](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/CONTRIBUICAO.md) |
| O Google conseguiu prever o horário do boletim? | [Precipitação no aeroporto](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/external.md) | [API por minuto](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/EXTERNAS.md) |

As análises não alteram os pesos das previsões dos aplicativos. Os relatórios distinguem reconstituições e previsões registradas antes da medição.

[Placar do Google Weather e WeatherNext 3](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/external.md) · [Método e ativação da chave do laboratório](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/EXTERNAS.md)

[Próximas duas horas](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/near-term.md) · [Simplificar ou atualizar?](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/simplicity.md) · [Método de curto prazo](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROXIMAS.md)

[Ensaio de previsões futuras](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/shadow.md) · [Fontes nas mesmas horas](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/paired.md) · [Grades e horários](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/sources.md) · [Método e critérios](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ENSAIO.md)

[Chuva forte, falsos avisos e perdas](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/extremes.md) · [Método e exemplos](EXTREMES.md) · [Comparação privada de fontes](PROSPECTIVO.md)

[Avaliação mundial do GFS em aeródromos](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/world.md) · [Método e custos da amostra mundial](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/WORLD.md)

[Cobertura de chuva por região, UF e estação](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/coverage.md) · [Última avaliação](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/latest.json) · [Por que Castanhal concentrou o primeiro lote](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/AUDITORIA.md)

Com o laboratório original sob demanda, o relatório de cobertura publicado pode ser anterior às últimas medições. Para conferir uma [cópia pública](https://github.com/antrologos/tempo-no-caminho/tree/lab-open-data) local, execute `python3 -B -m lab.coverage --data "$DATABASE/data" --output "$SAIDA"` com uma pasta de saída separada. O campo `cemaden_collection` distingue os lotes do painel original e da ampliação nas últimas 24 horas até a geração. As consultas interrompidas ficam separadas das respostas sem leitura recente. Somente um zero medido conta como tempo seco com volume zero.

[Placar sazonal e critérios mínimos](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/seasonal.md) · [Seleção e ampliação da rede](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/REDE.md)

[24 percursos simulados nas cinco regiões](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/routes.md) · [Como interpretá-los](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ROTA.md)

[Previsão do Tempo no Ponto](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/point.md) · [Experimentos mensais por região](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/training.json)

[Aplicativo em estações fixas](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/operational.md) · [Método, reprodução e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/OPERATIONAL.md)

O laboratório acompanha **180 pontos fixos** nas cinco regiões. O relatório de cobertura de chuva reúne **150 instrumentos** nas 27 UFs, com dez estações do INMET e vinte pluviômetros do Cemaden por região. Os outros 30 pontos são referências de corredores rodoviários.

| Grupo | Pontos | Previsões programadas |
|---|---:|---|
| Corredores | 30 | Até 72 h, com conjuntos, a cada seis horas |
| INMET e Cemaden do painel original | 50 + 40 | Fins de intervalo de 1–24, 43–48 e 67–72 h, com conjuntos, a cada seis horas |
| Cemaden complementar | 60 | Até 72 h, somente séries determinísticas, no máximo uma rodada por 24 h |

O placar do aplicativo usa os 90 instrumentos do painel original. A avaliação científica descreve os 60 novos locais separadamente. Para avaliar chuva, a decisão precisa anteceder o início da hora observada.

Nos 90 instrumentos originais, cada lote novo conserva até 36 das 72 horas já consultadas. As horas 13 a 18, contadas desde a hora cheia UTC em que a coleta começou, ficam reservadas à avaliação operacional. Isso permite avaliar mais partidas quando uma rodada atrasa ou falha. A ampliação não recupera previsões descartadas no passado. Com cinco séries determinísticas e três conjuntos, são até 25.920 registros de previsão por rodada nesses instrumentos, acréscimo de 4.320 registros por rodada e até 17.280 por dia nas quatro rodadas previstas. O número de consultas e o orçamento são os mesmos.

Ensaio não comercial de avaliação do software. O painel v1 fixa 30 pontos públicos de dez corredores nas cinco regiões brasileiras. Cada corredor tem uma referência de aeródromo, um contraste geográfico e uma aproximação ao destino. São pontos sentinela e não uma reprodução geométrica de uma viagem. Não inferir o risco da rota inteira por três locais. Não há trajetos de usuários, GPS pessoal, Google Maps Platform, chaves ou alterações de pesos do app neste fluxo.

O [piloto prospectivo do WeatherNext 3](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROSPECTIVO.md) é local e privado. O fluxo público mantém a análise retrospectiva separada.

## Execução

Na raiz da versão do software use Python 3.11 ou posterior e Node.js 20 ou posterior. Use um ambiente virtual para as dependências do painel nacional.

```sh
python3 -m venv /tmp/tempo-lab
. /tmp/tempo-lab/bin/activate
python3 -m pip install -r lab/requirements.txt
python3 -m unittest discover -s lab -t .
python3 -m lab.collect network --expanded
python3 -m lab.coverage
python3 -m lab.point_obs
python3 -m lab.collect verify
python3 -m lab.operational
python3 -m lab.science --data lab/data --output lab/reports/latest.json --seasonal-output lab/reports/seasonal.md
python3 -m lab.science --data lab/data --train --output lab/reports/training.json
```

Em `network`, `--expanded` inclui os 60 pluviômetros complementares e a rodada de previsões correspondente quando houver cota. Sem essa opção a coleta fica nos 120 pontos originais. O coletor também aceita tarefas individuais `forecasts`, `observations`, `ghcnh` ou `hindcasts`. Use `--data caminho` para escolher o arquivo de dados e `--hours 24` para um ensaio prospectivo menor. Não execute mais de uma coleta ao mesmo tempo no mesmo diretório. Cada tipo grava no máximo uma fotografia por hora UTC de início. Um lote parcial fica registrado, sai com código de falha e não é substituído. Retome na hora seguinte ou, no caso de GHCNh, no próximo dia UTC. O modo `--compact` elimina o texto e os campos originais dos boletins.

O fluxo `.github/workflows/laboratorio.yml` agenda coletas instrumentais **a cada duas horas**, aos 37 minutos das horas ímpares UTC. Também aceita execução manual e roda ao publicar alterações no próprio fluxo no ramo padrão. Os períodos da previsão principal começam às 01h37, 07h37, 13h37 e 19h37 UTC. A automação sempre usa `--expanded` e acrescenta `--skip-core` quando a rodada principal já está completa ou falta cota para os três painéis. Assim, as medições continuam e o lote complementar mantém seu próprio intervalo, respeitando a cota compartilhada.

A recuperação usa o horário real da nova consulta. Atrasos podem ser cobertos nas séries de observação até o limite de retenção de cada serviço. Previsões perdidas não são reconstruídas como se tivessem sido capturadas antes do evento. O token efêmero do próprio GitHub precisa apenas de `contents: write` para persistir no ramo dedicado `lab-open-data`. Nenhuma chave meteorológica é necessária. A variável do repositório `LAB_DISABLED=true` suspende o trabalho. Falhas de publicação, cotas e indisponibilidade aparecem em Actions. Verifique a data da última execução. O [cron pode se atrasar ou ser desativado](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) após 60 dias de inatividade em repositório público.

O ramo de dados guarda os lotes públicos em `data/`, os relatórios em `reports/` e a versão atual do painel. Para analisar uma cópia use `--data` apontando para o diretório `data` daquele ramo. Os relatórios são recalculados em cada execução. Em rodadas principais do dia 1 a partir das 07h UTC o fluxo também tenta treinar candidatos, com bloqueio de amostra insuficiente. Não publica coeficientes no aplicativo. Quando uma consulta histórica do WeatherNext falha por transporte ou erro temporário do provedor, `lab.recover` verifica as últimas 24 horas. Recupera somente valores ainda ausentes em um suplemento com o horário de recebimento real e vínculo ao manifesto inicial. Bloqueio de acesso ou cota do provedor interrompe a recuperação. A rotina preserva a falha original e não retroage a disponibilidade de nenhuma previsão.

Na fila de previsões, cada painel admite uma tentativa adicional para um único lote com falha transitória. As duas consultas consomem cota. A repetição exige saldo para o restante da rodada, respeita os limites por minuto, hora e dia e exclui recusas de acesso e HTTP 429. Quando funciona, o manifesto registra o motivo em `retry_after`. O horário de decisão continua sendo o fechamento real do lote.

Na automação, só uma falha transitória de transporte do histórico do WeatherNext pode ficar pendente até a etapa de recuperação. O fluxo exige um suplemento do mesmo painel vinculado ao manifesto original. Confere o arquivo, o modelo, a qualidade e cada par de ponto e hora. Só a reposição completa gera aviso de recuperação em vez de falha. Outra fonte com erro, acesso recusado, cota excedida, dados incompletos no suplemento ou verificação indisponível continuam gerando falha. Na execução manual de `lab.collect network` sem o arquivo de pendências, um lote com erros sempre falha.

Nos 120 pontos originais, a consulta histórica normalmente busca as últimas seis horas encerradas há pelo menos uma hora. Se o agendamento atrasar, a consulta pode abranger até 24 horas para cobrir o intervalo desde o último lote do painel. O horário da requisição e o tamanho da janela ficam registrados nos erros mesmo quando a resposta cruza a hora cheia. Para ser pontuado, um valor histórico ainda depende de observação disponível. Esses dados não entram na avaliação prospectiva.

Uma rodada inicial não tem previsões vencidas a pontuar. O relatório sai vazio até haver pares elegíveis.

## Medições do Tempo no Ponto

O fluxo prepara `reports/point-observations.json` no ramo `lab-open-data` a partir das coletas existentes. Para reproduzir, execute `python3 -m lab.point_obs --data caminho/data --output caminho/reports/point-observations.json`. Se houver lotes em `caminho/world`, o extrato inclui as observações brasileiras desses arquivos. O programa não consulta serviços externos. Se o arquivo estiver vazio ou ultrapassar 3 MB em JSON ou 1 MB com gzip, a publicação anterior fica preservada.

O extrato reúne até 720 horas por variável nas estações brasileiras com medições válidas. O app baixa o mesmo arquivo público para qualquer ponto do Brasil e o mantém em memória por até 30 minutos. No aparelho, escolhe para cada hora e variável a estação mais próxima em um raio de 5 km. Quando a altitude do ponto está disponível, admite até 100 m de desnível. Para o Cemaden, usa a cota estimada do terreno. Chuva, relevo e outras condições locais podem variar mesmo dentro desses limites.

No esquema 1, `generated_at` indica a geração do arquivo em UTC. Cada item de `stations` identifica a estação, fonte, coordenadas e altitude em metros. Cada vetor de `series` começa pelo número de horas desde 1970-01-01 00 UTC. Seguem as medições em ordem horária, com `null` nas lacunas internas e zero apenas quando medido. O início e o fim podem variar entre campos.

- `rain` é o volume em mm e `gust` a rajada máxima em km/h na hora **iniciada** no horário indicado. A chuva vem do INMET, de retransmissões elegíveis pelo NOAA/GHCNh ou dos pluviômetros provisórios do Cemaden. Só o INMET fornece a rajada horária.
- `temp` e `dew` são temperatura do ar e ponto de orvalho em °C. Essas leituras e `humid` em % correspondem ao instante do boletim. `wind` em km/h é o vento sustentado, com média de dez minutos no INMET.
- Dos aeroportos NOAA/AWC entram temperatura e vento na hora UTC exata e, nos corredores, ponto de orvalho. A duração da média do vento depende da rede. Os aeródromos adicionais do lote mundial têm no máximo duas coletas diárias. A indicação de chuva no METAR não informa o volume da hora.

## Fontes, permissões e escalas

- [Open-Meteo](https://open-meteo.com/en/docs) fornece as séries horárias de ECMWF IFS, GFS, ICON, UKMO e best_match (mistura automática). A coluna provider_probability é a probabilidade informada pelo provedor dividida por 100. Ela fica separada do evento do projeto de 0,2 mm. Termos de uso [não comercial](https://open-meteo.com/en/terms), dados [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Créditos Open-Meteo, ECMWF, NOAA, DWD e Met Office. O painel usa altitude do terreno, em metros, obtida via [Open-Meteo Elevation, Copernicus DEM](https://open-meteo.com/en/docs/elevation-api).
- [Conjuntos do Open-Meteo](https://open-meteo.com/en/docs/ensemble-api) trazem 51 cenários ECMWF, 31 GFS/GEFS e 40 ICON. O controle ocupa a primeira posição de members_mm. Mantemos as famílias separadas. A fração com chuva de pelo menos 0,2 mm na hora exige todos os membros válidos. Falha parcial gera nulo. A frequência de cenários ainda requer validação de calibração.
- [WeatherNext 3 via Open-Meteo](https://open-meteo.com/en/docs/google-weathernext3-api) fornece média e percentis 10, 25, 50, 75 e 90, temperatura e ponto de orvalho. O fluxo público consulta apenas o histórico, de 6 a 24 h nos 120 pontos originais e 24 h nos 60 adicionais. Exclui instantes de menos de uma hora atrás. [Licença histórica CC BY 4.0 do Google DeepMind](https://developers.google.com/weathernext/guides/disclaimers). Não constitui emissão prospectiva nem acesso aos 64 membros. Não deduzir probabilidade exata dos percentis. Não usar no treino prospectivo.
- [NOAA Aviation Weather Center](https://aviationweather.gov/data/api/) fornece METAR e SPECI em lotes sobrepostos de oito horas nos aeródromos definidos. No fluxo de medições, atrasos entre lotes podem ampliar a janela da mesma consulta até doze horas. Isso reduz lacunas entre execuções, sem garantir a leitura de cada aeroporto. Respostas com 400 ou mais registros são rejeitadas por risco de truncamento. Uma consulta por execução, com uma segunda tentativa se houver falha transitória. Quando uma nova execução encontra o lote horário vazio por falha de transporte, grava um suplemento separado, vinculado ao original e com horário real de recebimento. Os registros normalizados são uma transformação local, sem endosso da NOAA. O texto bruto não é publicado. Vento em nós convertido para km/h, visibilidade métrica lida do boletim ou convertida de milhas terrestres. CAVOK e 9999 indicam limite inferior de 10 km, 0000 indica visibilidade abaixo de 50 m. VCTS é registrado à parte. Boletim sem rajada não dá rajada zero. Chuva no boletim não mede o acumulado horário. Respeitar intervalos de funcionamento, limites de 100 chamadas/minuto e 400 registros por resposta.

### Precipitação medida no solo

- [INMET via WIS2](https://registry.opendata.aws/wis2-global-cache/), nó br-inmet, distribuição do Met Office e NOAA, política Core. Boletins SYNOP BUFR4 decodificados com ecCodes. Conferimos a identidade WMO/WIGOS, origem, localização, hora, unidades e duração. Chuva e rajada máxima da hora anterior, média de vento de dez minutos e temperatura, umidade e ponto de orvalho no instante do boletim. Um campo pode faltar apesar dos outros estarem presentes. A primeira rodada tenta 26 horas. As seguintes buscam de 3 a 26 horas, somando três horas de sobreposição ao intervalo desde o último boletim do lote completo mais recente. Quando há sobreposição, o coletor conserva as duas horas mais recentes, o último horário já consultado e a primeira revisita a boletins incompletos. Pode trocar as demais repetições por buscas de lacunas no mesmo instrumento, sem aumentar o número de consultas programadas. Prioriza horários sem arquivo durante o acompanhamento, inclusive os que ficaram sem consulta. Se já houver pelo menos um dia de histórico, procura também arquivos anteriores à primeira rodada. A retenção anunciada é de 24 h. O coletor aproveita arquivos ainda disponíveis desde a meia-noite UTC de dois dias antes, sem repetir um 404 fora da retenção. Não há garantia de disponibilidade adicional. O relatório de cobertura distingue tentativas de recuperação, arquivos ausentes, erros e medidas válidas na última revisão (`from_recovery`). Essas medidas já entram nos totais.
- [Cemaden/MCTI](https://mapainterativo.cemaden.gov.br/), pluviômetros automáticos da série horária do Mapa Interativo. Série pública provisória, atribuição conforme [Decreto 8.777/2016, art. 4º](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm). Recuperação de até 96 h, margem de duas horas, revisões com data de coleta. A altitude cadastrada é de terreno [Copernicus DEM GLO-90](https://doi.org/10.5270/ESA-c5d3d65), sem cota oficial do sensor. A previsão é solicitada nas coordenadas do instrumento. Os 40 pluviômetros originais participam dos ensaios experimentais de calibração. Os 60 complementares ficam fora desses ajustes.
- Das 50 estações do INMET, 38 têm vínculo confirmado com o GHCNh da NOAA. Para recuperar chuva ausente, o laboratório consulta esses arquivos Parquet uma vez por dia UTC. Revê até 30 dias nos arquivos anuais já consultados, sem repetir medições idênticas. A retransmissão do mesmo SYNOP com chuva já medida ou qualidade rejeitada no INMET não entra como nova observação.
- O painel público usa janelas de 24 e 720 horas completas, encerradas duas horas antes da hora cheia de início da coleta. Separa os 90 instrumentos originais dos 60 novos para comparar períodos de cobertura equivalentes. Para cada rede há um alerta de disponibilidade quando faltam medições em pelo menos metade dos instrumentos no mesmo horário. Esse alerta é exclusivo do laboratório. A etapa de disponibilidade falha em caso de região inteira sem chuva **medida**, inclusive zeros válidos, e avisa abaixo de 50% da cobertura regional esperada.
- Os cadastros são versionados pela assinatura dos CSV. Para mudar o conjunto, preservar as versões anteriores e registrar a nova assinatura em `lab/science/archive.py`. A rodada mantém os arquivos originais e a avaliação tem [critérios próprios de elegibilidade](https://github.com/antrologos/tempo-no-caminho/tree/main/lab/science).

O painel antigo, mantido na tarefa `pilot` e dentro de `network`, consulta uma vez por dia UTC o [GHCNh do NOAA NCEI via AWS, CC0 1.0](https://registry.opendata.aws/noaa-ghcnh/). A primeira execução do dia recupera uma janela de 30 dias para absorver atrasos e revisões. As três estações com volume horário encontrado no recorte inicial foram Castanhal (BRM00081682), Goiânia (BRM00086734) e Cuiabá (BRM00086705). São observações de estações de superfície normalizadas pelo projeto, sem endosso da NOAA. A data de ingestão pode estar dias atrás do momento da coleta, e a cobertura pode ser muito esparsa. O volume medido é independente da previsão. A mesma estação pode também reportar ao INMET, portanto não conte as fontes como instrumentos independentes.

O filtro lê a coluna horária `precipitation` em mm dos [arquivos PSV, seções VI e IX](https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/doc/ghcnh_DOCUMENTATION.pdf). Exige estação WMO correspondente, fonte 412, boletim FM94_1 em hora cheia UTC, distância até 5 km e diferença de altitude até 100 m. Descarta traços, sinalizadores de qualidade, valores ausentes, não finitos, negativos ou acima de 500 mm. Rejeita duplicatas por hora no mesmo arquivo. Não reparte acumulados de 3, 6 ou 24 h e não interpreta lacunas como zero. A ausência de um sinalizador não garante que o pluviômetro passou por todos os testes de qualidade. Avalie o viés da cobertura antes de inferir desempenho.

O importador privado também aceita arquivo anual de estação automática do [INMET](https://portal.inmet.gov.br/dadoshistoricos) baixado legitimamente. O portal de históricos é separado do serviço horário WIS2. O download dos ZIPs anuais é opcional e fica fora do Actions. Para uma estação candidata de `points.csv`, use o arquivo CSV original extraído do ZIP anual. Verifique cadastro, coordenadas e qualidade do instrumento. Dados de estações distantes podem ficar sem pares elegíveis.

```sh
python3 -m lab.collect inmet --file caminho/estacao.csv
python3 -m lab.inmet_archive --file caminho/ano.zip --points lab/stations.csv
python3 -m lab.inmet_archive --download --year 2025 --points lab/stations.csv
python3 -m lab.collect verify
python3 -m lab.operational
```

O importador espera cabeçalho WMO, latitude, longitude, altitude e data/hora UTC, separador ponto e vírgula, coluna de precipitação total horária em mm. Os registros ficam em `private/inmet` dentro do arquivo local. A mesma fonte com conteúdo diferente gera nova revisão. Faltas e códigos inválidos não viram zeros. Sem pluviômetros elegíveis não haverá avaliação de volume ou treino de pesos de chuva. Somente cadastros com ID alfanumérico INMET confirmado podem receber a série do ZIP. O fluxo atual não coleta radar ou GLM.

## Integridade e orçamento

JSONL gzip por família e hora UTC e manifesto de mesmo nome. O manifesto é gravado por último e contém data da decisão, versões do painel e do coletor, SHA-256, URL pública e horário das respostas, qualidade e faltas de lote. issued_at fica nulo porque o serviço consultado não identifica inequivocamente cada rodada. retrieved_at é a primeira evidência local de disponibilidade. decision_at é o corte da fotografia, após todas as consultas da família. valid_at é o instante UTC ou o fim da hora acumulada de precipitação. A temperatura e a visibilidade são instantâneas. Os arquivos são ignorados no ramo do código.

Os dez locais por consulta custam, por estimativa, 45 unidades de séries principais, 122 de conjuntos e dez da série histórica. Quatro rodadas principais de 2.124 unidades somam 8.496. O lote complementar soma 330 unidades por dia, em seis grupos de dez pontos com séries determinísticas e histórico. Com as cinco rodadas completas, a estimativa é de **8.826 unidades por dia** antes de novas tentativas. Limite interno de 9.000 por dia UTC e nas últimas 24 h, 4.700/hora e pausa antes de ultrapassar 500/minuto. HTTP 429 interrompe o produto. Monitorar cotas agregadas de IP e aplicação, uso mensal e [preços](https://open-meteo.com/en/pricing). A medição do fornecedor prevalece sobre a estimativa. Esta automação não faz parte da navegação do motorista.

O ramo dedicado serve ao piloto. Verificar semanalmente os custos, latência e crescimento, restaurar de cópia externa testada e migrar antes de escalar. Para exportação opcional em armazenamento privado use DuckDB, validado com a versão 1.4.4. O JSON continua sendo a fonte de auditoria.

```sh
python3 -m pip install duckdb==1.4.4
python3 -m lab.archive --data lab/data --output caminho/privado
```


## Observações atuais no aplicativo

A rotina [Observações recentes de visibilidade e raios](https://github.com/antrologos/tempo-no-caminho/actions/workflows/agora.yml) solicita a cada dez minutos o [GOES-19 nas Américas](LIGHTNING.md) e os [boletins METAR e SPECI mundiais](VISIBILITY.md). O GitHub pode atrasar ou omitir execuções. Cada rodada do laboratório chama também o mesmo coletor em paralelo, independentemente da reserva do Open-Meteo. Um único grupo de concorrência e a verificação por fonte em `lab.agora` evitam consultas duplicadas. A renovação é devida após oito minutos desde a gravação ou, para o GOES, dez minutos desde o fim do último intervalo válido.

Se a nova leitura de uma fonte vier vazia, inválida, vencida ou mais antiga, o ramo `meteo-agora` preserva os bytes anteriores dessa fonte, sem alterar os horários. O aplicativo verifica a validade novamente e pode consultar as fontes diretas enquanto a tela está aberta. O ramo de cache só contém o último par de arquivos e exige marcador e autor conhecidos. O arquivo de pesquisa `lab-open-data` fica separado. A variável `AGORA_DISABLED=true` pausa as coletas de observações no GitHub. `LAB_DISABLED=true` pausa ambos os fluxos. As opções do celular controlam as consultas feitas pelo próprio navegador.
