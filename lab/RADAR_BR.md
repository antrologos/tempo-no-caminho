# Radar quantitativo no Brasil

**Situação em 20/12/2026.** O laboratório analisou 87.535 quadros históricos do SPOL de Ponte Nova e examinou volumes numéricos do CPTEC. Nenhuma fonte examinada reuniu taxa de chuva recente em mm/h, autorização comprovada de uso automatizado, hora final de captura e acesso sem credenciais. A integração de taxa fica desligada por padrão. Falta de cobertura deixa o campo ausente. O aplicativo e o cálculo principal permanecem inalterados.

## Fontes examinadas

| Fonte | Resposta e limite encontrado |
|---|---|
| [CPTEC/INPE, volumes](https://ftp.cptec.inpe.br/nowcasting/DADOS/radar_volumetrico/) | Índice público com 67 NetCDF. O mais recente listado na consulta era de 27/09/2023. Campos CAPPI em dBZ de 2 a 16 km. Hora nominal sem fuso explícito. |
| [CPTEC, dados brutos](https://ftp.cptec.inpe.br/nowcasting/radar/) e [distribuição](https://ftp.cptec.inpe.br/distribuicao/RADAR/) | Amostras RAW de setembro de 2026 e arquivos anuais até 2024. Não confirmamos taxa atual documentada para ingestão. |
| [CPTEC/DECEA, Canguçu](https://dataserver.cptec.inpe.br/dataserver_dissm/radar/decea/cangucu/ppi/ppicz/2026/12/) | Arquivos recentes em PNG e PGW. A georreferência descreve posição e escala geográfica. Nunca inferir mm/h pelas cores. Em [Santiago](https://dataserver.cptec.inpe.br/dataserver_dissm/radar/decea/santiago/ppi/ppicz/2026/) o índice terminava em novembro. |
| [Cemaden](https://mapainterativo.cemaden.gov.br/download/downradares.php) | Três Marias e Natal listam GeoTIFF, inclusive Rain e acumulados. Links direcionam à verificação por CAPTCHA. Sem download automático. O nome Rain por si só não confirma unidade nem hora final. |
| [IPMet/UNESP](https://www.ipmetradar.com.br/2solicdados.php) | Solicitação formal e termos. Item 7 prevê fornecimento em dBZ. |
| [REDEMET](https://ajuda.decea.mil.br/artigos/api-redemet-o-que-e) | API exige cadastro e chave. |
| [Alerta Rio](https://www.sistema-alerta-rio.com.br/dados-meteorologicos/download/) | HTTP 403 na consulta. |
| [SPOL Ponte Nova, São Paulo](https://doi.org/10.7910/DVN/ZADDNQ) | 2015–2019, PPI numérico, CC0 1.0. Verificação local de ecos em quadros futuros abaixo. Horas nominais sem fuso especificado. |
| [TTI-HydroMet, Tamanduateí](https://doi.org/10.5281/zenodo.17654660) | Catálogo [DataCite](https://api.datacite.org/dois/10.5281/zenodo.17654660) descreve QPE do SAISP em mm por 10 minutos, 2015–2025, CC BY 4.0. Zenodo respondeu 403 nesta rede. Para eventual validação, preservar a série bruta e os indicadores de disponibilidade. A série processada preenche lacunas com zero. |
| [SIPAM Manaus, GoAmazon](https://doi.org/10.5439/1459578) | Campanha 2014–2015. Estimativa de taxa por relação Z–R sobre refletividade a 2,5 km. Destino do DOI retornou 503. O acervo cobre duas temporadas históricas. |
| [WIS2, catálogo da OMM](https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata/items?f=json&q=radar&limit=100) | A busca por radar não trouxe produto brasileiro. Os cinco registros [br-inmet](https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata/items?f=json&q=br-inmet&limit=100) descreviam observações de superfície, sondagem ou avisos. A consulta não exclui outras formas de distribuição. |
| [Mendanha, Rio de Janeiro](https://github.com/prefeitura-rio/pipelines_weather_forecast/blob/main/pipelines/precipitation_model/impa/src/data/download_MDN.sh) | O projeto municipal referencia volumes ODIM HDF5. A listagem anônima da coleção retornou 401. O código público não comprova acesso ou licença dos dados. |

## Acompanhamento dos catálogos

A rotina de curto prazo consulta, uma vez por dia UTC em que rodar, os índices do CPTEC e de Canguçu. Lê apenas as duas listagens, até 8 MiB por índice. O [registro do laboratório](https://github.com/antrologos/tempo-no-caminho/blob/lab-imediato/reports/radar_sources.json) guarda a data, o último nome reconhecido, a contagem e a assinatura dos nomes de possíveis arquivos numéricos. O ensaio considera extensões NetCDF, HDF5, TIFF e GRIB. Uma mudança pede conferência manual de unidade, qualidade, autorização, alcance e horário. O nome de um arquivo não prova o conteúdo. A rotina não ativa uma fonte nem converte imagens em valores de precipitação.

Em 20/12/2026 às 22h37 UTC, a consulta encontrou 67 candidatos NetCDF no CPTEC, ainda com o último volume em 27/09/2023. Uma leitura manual do último volume confirmou dBZ. Em Canguçu havia 738 PNG em dezembro, o último com 22h20 no nome, e nenhum candidato numérico nessa listagem. Isso não exclui a existência de outros acervos.

A opção `LAB_RADAR_SCAN_DISABLED=true` desliga a triagem automática. Uma falha de consulta preserva a última assinatura conhecida da fonte e não bloqueia a coleta de chuva. Para conferir localmente, use `python3 -m lab.radar_br --watch /tmp/radar_sources.json`. O mesmo comando reutiliza o registro no restante do dia.

## Reprodução da triagem

A parte numérica usa NumPy e h5py (teste local com h5py 3.16.0). Os testes não consultam a rede. Na ausência dessas dependências, apenas os testes numéricos são pulados. A triagem de rede depende de execução explícita. Não redistribuímos os volumes.

```sh
python3 -m unittest lab.test_radar_br
python3 -m lab.radar_br --probe
python3 -m lab.radar_br --replay R13537460_202309272330.nc R13537460_202309272340.nc R13537460_202309272350.nc
```

O último comando usa três arquivos locais do índice de volumes do CPTEC, na ordem nominal 23h30, 23h40 e 23h50 de 27/09/2023. Imprime os hashes SHA-256, extensão da grade e diagnóstico. No nível de 2.000 m havia respectivamente 44.226, 45.308 e 42.323 pixels válidos em 250.000, excluído o preenchimento −99. A grade de 500 por 500 vai de 21,33° a 25,82° S e de 49,59° a 44,62° O. A extensão retangular não implica cobertura em toda essa área.

O teste desloca os ecos de ao menos 35 dBZ até 16 pixels por eixo e compara a razão entre interseção e união dos ecos sobre os pixels válidos em ambos os campos. Descarta bordas e exige ao menos 100 pixels de união e 60% dos pixels válidos de origem. O melhor encaixe foi 10 colunas para leste no primeiro intervalo e 11 para leste e uma linha para norte no segundo. As sobreposições passaram de 0,245 para 0,465 e de 0,180 para 0,407. São ajustes descritivos entre imagens já conhecidas. O conjunto válido varia com o deslocamento. Crescimento e dissipação das células também afetam o encaixe. Nenhum desses resultados comprova previsão de deslocamento, chuva no solo ou melhoria de alertas.

## Previsão de ecos em Ponte Nova, SP

O [ensaio SPOL](radar_spol.py) usa a versão 2 dos dados de [Suzanna Maria Bonnet e Carlos Augusto Morales Rodriguez, Harvard Dataverse, 2020](https://doi.org/10.7910/DVN/ZADDNQ), CC0 1.0. São matrizes numéricas de refletividade horizontal em varreduras PPI a 0,5°, com 40 × 40 pixels de 4 km. A fonte informa controle de ecos de terreno e propagação anômala por polarimetria. O estudo mede onde haverá eco de pelo menos 35 dBZ no próprio radar. Não estima chuva em milímetros.

### Resultado

O deslocamento superou a persistência nos cinco anos e nos dois prazos. O índice crítico de sucesso (CSI) é a fração de acertos entre todos os pixels-tempo com eco observado ou previsto. A linha total soma acertos, falsos alarmes e omissões antes de calcular o índice. Os [resultados completos](radar_spol_results.json) incluem as contagens, as datas extremas, as perdas de cobertura e os intervalos anuais da diferença de CSI.

| Ano | Sequências +15 min | CSI persistência | CSI deslocamento | Sequências +30 min | CSI persistência | CSI deslocamento |
|---|---:|---:|---:|---:|---:|---:|
| 2015 | 6.098 | 0,216 | 0,346 | 5.154 | 0,104 | 0,187 |
| 2016 | 5.762 | 0,211 | 0,336 | 4.799 | 0,105 | 0,186 |
| 2017 | 4.401 | 0,232 | 0,358 | 3.352 | 0,103 | 0,199 |
| 2018 | 10.059 | 0,250 | 0,336 | 9.044 | 0,114 | 0,173 |
| 2019 | 7.553 | 0,247 | 0,350 | 6.577 | 0,124 | 0,192 |
| **Total** | **33.873** | **0,231** | **0,344** | **28.926** | **0,110** | **0,186** |

### Controle de qualidade

Os dez arquivos contêm 87.535 quadros de março de 2015 a dezembro de 2019. Dos 87.530 pares consecutivos dentro do mesmo ano, só 41.042 têm exatamente 15 minutos de intervalo. O ensaio exige três quadros seguidos para +15 e quatro para +30, sem preencher horários nem juntar anos. A fonte descreve normalização por 60 no intervalo [0, 1]. Há 116 valores acima de 1 em 101 quadros. Foram excluídas sequências com qualquer quadro fora da escala ou com valor não finito, inclusive na verificação. Das 34.015 trincas e 29.077 quartetos com cadência regular, perderam-se respectivamente 142 e 151. Essa escolha pode retirar casos de intensidade extrema.

### Método

Usando apenas os dois primeiros quadros de cada sequência, o teste procura a translação inteira que maximiza a razão interseção/união de ecos ≥20 dBZ na região central de 32 × 32 pixels do segundo quadro. A busca usa raio de quatro pixels (16 km em 15 min). Empates favorecem o menor deslocamento. Com menos de oito pixels de eco nessa região ou sem interseção possível, mantém-se a persistência. Aplica-se ao segundo quadro o vetor uma vez para +15 e duas para +30, sem consultar o terceiro para reajustar a direção. A persistência repete o segundo quadro. A verificação usa a mesma área central de 24 × 24 pixels nos dois métodos, sem envolver bordas. Entram também os casos sem deslocamento. O vetor foi diferente de zero em 17.599 sequências para +15 e 15.132 para +30. A cada ano e prazo, 2.000 reamostragens pareadas dos dias nominais de verificação fornecem os percentis 2,5 e 97,5 da diferença de CSI.

### Limites

Os horários não especificam o fuso, o fim da varredura ou a latência. Os prazos partem do horário nominal do segundo quadro. Os conjuntos de verificação dos dois prazos diferem porque o prazo maior exige um quarto quadro. A seleção por cadência pode favorecer episódios de chuva. Sequências se sobrepõem e uma tempestade pode atravessar mais de um dia. O mesmo instrumento gera preditores e referência. Essa vantagem não demonstra melhoria da previsão de chuva no solo, dos alertas ou das estimativas de rota. Os resultados são locais. O estudo não utiliza a API de taxas nem altera o aplicativo.

### Reprodução do SPOL

A partir da raiz do projeto, use NumPy e os originais do Dataverse. A consulta explícita abaixo usa a [API pública de acesso](https://guides.dataverse.org/en/latest/api/dataaccess.html) com curl e grava cerca de 1,12 GB em pasta temporária. A versão original dos CSV é necessária, pois a tabulação fornecida por padrão tem outro hash. O módulo lê somente arquivos locais, verifica o SHA-256 de cada original e recusa índices desalinhados. A consulta com urllib desta rede recebeu HTTP 403. Os dez arquivos foram obtidos com curl.

```sh
python3 -m unittest lab.test_radar_br lab.test_radar_spol
pasta=$(mktemp -d)
python3 - "$pasta" <<'PY'
from pathlib import Path
import subprocess, sys
from lab.radar_spol import FILES

for year, ((dates, _), (grid, _)) in FILES.items():
    for ext, resource in [('csv', f'{dates}?format=original'), ('npy', str(grid))]:
        subprocess.run(['curl', '--fail', '--location', '--show-error',
                        '--output', str(Path(sys.argv[1]) / f'{year}.{ext}'),
                        'https://dataverse.harvard.edu/api/access/datafile/' + resource], check=True)
PY
python3 -m lab.radar_spol "$pasta" > "$pasta/resultado.json"
diff lab/radar_spol_results.json "$pasta/resultado.json"
```

Para restringir a reprodução a 2019, baixe apenas o par de arquivos desse ano e use `python3 -m lab.radar_spol "$pasta" --years 2019`.

## Entrada futura de taxa medida

O contrato local de `frames(now, sites)` admite apenas arquivos confiáveis de uma origem previamente autorizada e verificada pelo operador. Sem `RADAR_BR_DIR`, devolve lista vazia. A variável aponta para a pasta de um manifesto `frames.json` com `source` e `files`. A lista tem três objetos em ordem temporal, cada um com `file` (nome simples terminado em .nc), `sha256` e `received_at` (hora real de recebimento com fuso). O hash verifica integridade. A procedência e a permissão de uso exigem verificação independente.

Cada arquivo NetCDF4/HDF5 deve conter uma só taxa instantânea, com atributos globais `source`, `time_coverage_start` e `time_coverage_end` com fuso, eixos regulares `lat` e `lon` em graus norte e leste e matriz `rainfall_rate` nessa ordem, `standard_name=rainfall_rate`, `coordinates=lat lon`, unidade mm/h. Escala e deslocamento são aplicados após excluir preenchimento e valores ausentes. Campos corrompidos ou incompatíveis levantam erro. A captura mais recente precisa ter no máximo 20 minutos e as três precisam ter a mesma grade e intervalos iguais de 1 a 15 minutos. Recebimento posterior ao corte, sequência irregular ou fonte desatualizada deixam a série indisponível.

A saída contém três pares de fim de captura UTC e dicionário por ponto comum. Cada ponto usa `latitude` e `longitude` e recebe matriz 101 × 101 com norte no topo, centro [50,50], vizinho mais próximo e passo local aproximado de 2 km. A reamostragem não aumenta a resolução nativa. Valores negativos, inválidos ou externos à grade viram NaN. Zero medido continua zero. A taxa só foi testada com amostras sintéticas. Habilitar uma origem real depende de licença, validação do controle de qualidade e comparação prospectiva com pluviômetros.

O adaptador usa a mesma geometria que o ensaio de deslocamento. Com arquivos locais autorizados, use `lab.near_term.motion(lab.radar_br.frames(now, sites), now, start)` para conferir a próxima hora inteira. A validação de movimento requer 5 a 15 minutos entre os quadros. Não se combinam essas medições com o ensaio GOES.

## Micro-radar e pluviômetro

O [arquivo de Rio Claro, SP](https://doi.org/10.17632/kk3gs8zn4s.1), de dos Santos, Sánchez-Murillo e Gastmans (2024), CC BY 4.0, contém 202 pares de leituras em 13 dias de eventos selecionados. O MRR-2 amostra uma coluna de ar de 150 a 350 metros sobre o solo. A correlação simultânea entre as colunas H e O da planilha é 0,635. Há 41 leituras no máximo observado de 10 mm. O período de integração é incerto e os horários são irregulares. A série permite estudar diferenças entre instrumentos, sem estimar uma taxa nacional de acerto de avisos. O relatório de [Tamanduateí](https://doi.org/10.5281/zenodo.17654660) indica uma grade em mm por dez minutos. O repositório recusou a transferência nesta verificação. A descrição menciona lacunas preenchidas com zero, que exigem uma máscara antes de qualquer teste.
