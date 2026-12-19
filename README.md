# Laboratório meteorológico do Tempo no Caminho

Ensaio não comercial de avaliação do software. O painel v1 fixa 30 pontos públicos de dez corredores nas cinco regiões brasileiras. Cada corredor tem uma referência de aeródromo, um contraste geográfico e uma aproximação ao destino. São pontos sentinela e não uma reprodução geométrica de uma viagem. Não inferir o risco da rota inteira por três locais. Não há trajetos de usuários, GPS pessoal, Google Maps Platform, chaves ou alterações de pesos do app neste fluxo.

## Execução

Na raiz da versão do software use Python 3.11 ou posterior. A coleta e a verificação não exigem bibliotecas externas.

```sh
python3 -m unittest lab.test_collect lab.science.test_science
python3 -m lab.collect pilot --compact
python3 -m lab.collect verify
python3 -m lab.science --data lab/data --output lab/reports/latest.json
python3 -m lab.science --data lab/data --train --output lab/reports/training.json
```

O coletor também aceita tarefas individuais `forecasts`, `observations`, `ghcnh` ou `hindcasts`. Use `--data caminho` para escolher o arquivo de dados e `--hours 24` para um ensaio prospectivo menor. Não execute mais de uma coleta ao mesmo tempo no mesmo diretório. Cada tipo grava no máximo uma fotografia por hora UTC de início. Um lote parcial fica registrado, sai com código de falha e não é substituído. Retome na hora seguinte ou, no caso de GHCNh, no próximo dia UTC. O modo `--compact` elimina o texto e os campos originais dos boletins.

O fluxo `.github/workflows/laboratorio.yml` executa no ramo padrão quando o arquivo do fluxo é publicado, manualmente e às 01h17, 07h17, 13h17 e 19h17 UTC, com uma execução por vez. O token efêmero do próprio GitHub precisa apenas de `contents: write` para persistir no ramo dedicado `lab-open-data`. Nenhuma chave meteorológica é necessária. A variável do repositório `LAB_DISABLED=true` suspende o trabalho. Falhas de publicação, cotas e indisponibilidade aparecem em Actions. Verifique a data da última execução. O [cron pode se atrasar ou ser desativado](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) após 60 dias de inatividade em repositório público.

O ramo de dados guarda os lotes públicos em `data/`, os relatórios em `reports/` e a versão atual do painel. Para analisar uma cópia use `--data` apontando para o diretório `data` daquele ramo. Os relatórios são recalculados em cada execução. No dia 1 às 07h UTC o fluxo também tenta treinar candidatos, com bloqueio de amostra insuficiente. Não publica coeficientes no aplicativo. Uma rodada inicial não tem previsões vencidas a pontuar. O relatório sai vazio até haver pares elegíveis.

## Fontes, permissões e escalas

- [Open-Meteo](https://open-meteo.com/en/docs) fornece as séries horárias de ECMWF IFS, GFS, ICON, UKMO e best_match (mistura automática). A coluna provider_probability é a probabilidade informada pelo provedor dividida por 100. Ela fica separada do evento do projeto de 0,2 mm. Termos de uso [não comercial](https://open-meteo.com/en/terms), dados [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Créditos Open-Meteo, ECMWF, NOAA, DWD e Met Office. O painel usa altitude do terreno, em metros, obtida via [Open-Meteo Elevation, Copernicus DEM](https://open-meteo.com/en/docs/elevation-api).
- [Conjuntos do Open-Meteo](https://open-meteo.com/en/docs/ensemble-api) trazem 51 cenários ECMWF, 31 GFS/GEFS e 40 ICON. O controle ocupa a primeira posição de members_mm. Mantemos as famílias separadas. A fração com chuva de pelo menos 0,2 mm na hora exige todos os membros válidos. Falha parcial gera nulo. A frequência de cenários ainda requer validação de calibração.
- [WeatherNext 3 via Open-Meteo](https://open-meteo.com/en/docs/google-weathernext3-api) fornece média e percentis 10, 25, 50, 75 e 90, temperatura e ponto de orvalho. O laboratório consulta exclusivamente seis horas passadas, sem valores futuros. Filtra qualquer instante há menos de uma hora. [Licença histórica CC BY 4.0 do Google DeepMind](https://developers.google.com/weathernext/guides/disclaimers). Não constitui emissão prospectiva nem acesso aos 64 membros. Não deduzir probabilidade exata dos percentis. Não usar no treino prospectivo.
- [NOAA Aviation Weather Center](https://aviationweather.gov/data/api/) fornece METAR e SPECI em lotes sobrepostos de oito horas nos aeródromos definidos. Uma consulta por execução. Os registros normalizados são uma transformação local, sem endosso da NOAA. O texto bruto não é publicado. Vento em nós convertido para km/h, visibilidade métrica lida do boletim ou convertida de milhas terrestres. CAVOK e 9999 indicam limite inferior de 10 km, 0000 indica visibilidade abaixo de 50 m. VCTS é registrado à parte. Boletim sem rajada não dá rajada zero. Chuva no boletim não mede o acumulado horário. Respeitar intervalos de funcionamento, limites de 100 chamadas/minuto e 400 registros por resposta.

### Precipitação medida no solo

A tarefa `pilot` consulta uma vez por dia UTC o [GHCNh do NOAA NCEI via AWS, CC0 1.0](https://registry.opendata.aws/noaa-ghcnh/). A primeira execução do dia recupera uma janela de 30 dias para absorver atrasos e revisões. As três estações com volume horário encontrado no recorte inicial foram Castanhal (BRM00081682), Goiânia (BRM00086734) e Cuiabá (BRM00086705). São observações de estações de superfície normalizadas pelo projeto, sem endosso da NOAA. A data de ingestão pode estar dias atrás do momento da coleta, e a cobertura pode ser muito esparsa. O volume medido é independente da previsão. A mesma estação pode também reportar ao INMET, portanto não conte as fontes como instrumentos independentes.

O filtro lê a coluna horária `precipitation` em mm dos [arquivos PSV, seções VI e IX](https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/doc/ghcnh_DOCUMENTATION.pdf). Exige estação WMO correspondente, fonte 412, boletim FM94_1 em hora cheia UTC, distância até 5 km e diferença de altitude até 100 m. Descarta traços, sinalizadores de qualidade, valores ausentes, não finitos, negativos ou acima de 500 mm. Rejeita duplicatas por hora no mesmo arquivo. Não reparte acumulados de 3, 6 ou 24 h e não interpreta lacunas como zero. A ausência de um sinalizador não garante que o pluviômetro passou por todos os testes de qualidade. Avalie o viés da cobertura antes de inferir desempenho.

O piloto aceita arquivo horário de estação automática do [INMET](https://portal.inmet.gov.br/dadoshistoricos) baixado legitimamente. A disponibilidade da interface automática não foi confirmada e o serviço não é acionado no Actions. Para uma estação candidata de `points.csv`, use o arquivo CSV original extraído do ZIP anual. Verifique cadastro, coordenadas e qualidade do instrumento. Dados de estações distantes podem ficar sem pares elegíveis.

```sh
python3 -m lab.collect inmet --file caminho/estacao.csv
python3 -m lab.collect verify
```

O importador espera cabeçalho WMO, latitude, longitude, altitude e data/hora UTC, separador ponto e vírgula, coluna de precipitação total horária em mm. Os registros ficam em `private/inmet` dentro do arquivo local. A mesma fonte com conteúdo diferente gera nova revisão. Faltas e códigos inválidos não viram zeros. Sem pluviômetros elegíveis não haverá avaliação de volume ou treino de pesos de chuva. O Cemaden requer credencial, o radar requer autorização e o GLM precisa de orçamento separado. Não coletamos esses produtos pelo fluxo aberto.

## Integridade e orçamento

JSONL gzip por família e hora UTC e manifesto de mesmo nome. O manifesto é gravado por último e contém data da decisão, versões do painel e do coletor, SHA-256, URL pública e horário das respostas, qualidade e faltas de lote. issued_at fica nulo porque o serviço consultado não identifica inequivocamente cada rodada. retrieved_at é a primeira evidência local de disponibilidade. decision_at é o corte da fotografia, após todas as consultas da família. valid_at é o instante UTC ou o fim da hora acumulada de precipitação. A temperatura e a visibilidade são instantâneas. Os arquivos são ignorados no ramo do código.

Os dez locais por consulta custam, por estimativa, 45 unidades de séries principais, 122 de conjuntos e dez da série histórica. São aproximadamente 531 unidades por captura e 2.124 por dia. Limite interno de 3.000/dia UTC e pausa antes de ultrapassar 500/minuto. HTTP 429 interrompe o produto. Monitorar cotas agregadas de IP e aplicação, uso mensal e [preços](https://open-meteo.com/en/pricing). A medição do fornecedor prevalece sobre a estimativa. Esta automação não faz parte da navegação do motorista.

O ramo dedicado serve ao piloto. Verificar semanalmente os custos, latência e crescimento, restaurar de cópia externa testada e migrar antes de escalar. Para exportação opcional em armazenamento privado use DuckDB, validado com a versão 1.4.4. O JSON continua sendo a fonte de auditoria.

```sh
python3 -m pip install duckdb==1.4.4
python3 -m lab.archive --data lab/data --output caminho/privado
```
