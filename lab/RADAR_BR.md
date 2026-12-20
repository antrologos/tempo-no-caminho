# Radar quantitativo no Brasil

**Situação em 20/12/2026.** A triagem encontrou refletividade histórica do CPTEC em valores numéricos. Nenhuma fonte examinada reuniu taxa de chuva recente em mm/h, autorização comprovada de uso automatizado, hora final de captura e acesso sem credenciais. A integração de taxa fica desligada por padrão. Falta de cobertura deixa o campo ausente. O aplicativo e o cálculo principal permanecem inalterados.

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

## Reprodução da triagem

A parte numérica usa NumPy e h5py (teste local com h5py 3.16.0). Os testes não consultam a rede. Na ausência dessas dependências, apenas os testes numéricos são pulados. A triagem de rede depende de execução explícita. Não redistribuímos os volumes.

```sh
python3 -m unittest lab.test_radar_br
python3 -m lab.radar_br --probe
python3 -m lab.radar_br --replay R13537460_202309272330.nc R13537460_202309272340.nc R13537460_202309272350.nc
```

O último comando usa três arquivos locais do índice de volumes do CPTEC, na ordem nominal 23h30, 23h40 e 23h50 de 27/09/2023. Imprime os hashes SHA-256, extensão da grade e diagnóstico. No nível de 2.000 m havia respectivamente 44.226, 45.308 e 42.323 pixels válidos em 250.000, excluído o preenchimento −99. A grade de 500 por 500 vai de 21,33° a 25,82° S e de 49,59° a 44,62° O. A extensão retangular não implica cobertura em toda essa área.

O teste desloca os ecos de ao menos 35 dBZ até 16 pixels por eixo e compara a razão entre interseção e união dos ecos sobre os pixels válidos em ambos os campos. Descarta bordas e exige ao menos 100 pixels de união e 60% dos pixels válidos de origem. O melhor encaixe foi 10 colunas para leste no primeiro intervalo e 11 para leste e uma linha para norte no segundo. As sobreposições passaram de 0,245 para 0,465 e de 0,180 para 0,407. São ajustes descritivos entre imagens já conhecidas. O conjunto válido varia com o deslocamento. Crescimento e dissipação das células também afetam o encaixe. Nenhum desses resultados comprova previsão de deslocamento, chuva no solo ou melhoria de alertas.

## Entrada futura de taxa medida

O contrato local de `frames(now, sites)` admite apenas arquivos confiáveis de uma origem previamente autorizada e verificada pelo operador. Sem `RADAR_BR_DIR`, devolve lista vazia. A variável aponta para a pasta de um manifesto `frames.json` com `source` e `files`. A lista tem três objetos em ordem temporal, cada um com `file` (nome simples terminado em .nc), `sha256` e `received_at` (hora real de recebimento com fuso). O hash verifica integridade. A procedência e a permissão de uso exigem verificação independente.

Cada arquivo NetCDF4/HDF5 deve conter uma só taxa instantânea, com atributos globais `source`, `time_coverage_start` e `time_coverage_end` com fuso, eixos regulares `lat` e `lon` em graus norte e leste e matriz `rainfall_rate` nessa ordem, `standard_name=rainfall_rate`, `coordinates=lat lon`, unidade mm/h. Escala e deslocamento são aplicados após excluir preenchimento e valores ausentes. Campos corrompidos ou incompatíveis levantam erro. A captura mais recente precisa ter no máximo 20 minutos e as três precisam ter a mesma grade e intervalos iguais de 1 a 15 minutos. Recebimento posterior ao corte, sequência irregular ou fonte desatualizada deixam a série indisponível.

A saída contém três pares de fim de captura UTC e dicionário por ponto comum. Cada ponto usa `latitude` e `longitude` e recebe matriz 101 × 101 com norte no topo, centro [50,50], vizinho mais próximo e passo local aproximado de 2 km. A reamostragem não aumenta a resolução nativa. Valores negativos, inválidos ou externos à grade viram NaN. Zero medido continua zero. A taxa só foi testada com amostras sintéticas. Habilitar uma origem real depende de licença, validação do controle de qualidade e comparação prospectiva com pluviômetros.

O adaptador usa a mesma geometria que o ensaio de deslocamento. Com arquivos locais autorizados, use `lab.near_term.motion(lab.radar_br.frames(now, sites), now, start)` para conferir a próxima hora inteira. A validação de movimento requer 5 a 15 minutos entre os quadros. Não se combinam essas medições com o ensaio GOES.
