# Chuva estimada pelo GOES-19

O laboratório lê o [produto NOAA ABI-L2-RRQPEF no AWS Open Data](https://registry.opendata.aws/noaa-goes/) como fonte auxiliar ao radar. Cada pixel representa uma taxa estimada de precipitação em mm/h no instante da varredura. O satélite observa nuvens e pode errar na identificação e posição da chuva à superfície. A validação exige pluviômetros independentes. Somar três taxas não fornece o acumulado da hora.

## Uso

Na raiz, com Python 3, NumPy e h5py (ensaio com NumPy 2.5.5 e h5py 3.16.0), execute:

```sh
python -m unittest lab.test_goes_rain
python -m lab.goes_rain
python -m lab.goes_rain --replay DIRETORIO_LOCAL --as-of 2026-11-01T16:04:00Z
```

A primeira linha usa apenas arquivos sintéticos. A segunda consulta o servidor oficial e mostra a cobertura por quadro nas 150 estações de `stations.csv`, `cemaden.csv` e `extra.csv`. O ensaio prospectivo usa apenas as 90 dos dois primeiros painéis, definidos em `shadow.SITES`. A última lê arquivos NetCDF originais em disco, sem rede. A reprodução das rodadas de hora cheia aceita um catálogo S3 original `catalog.xml` da hora UTC anterior. Sem catálogo só é possível verificar o instante de criação do arquivo, sem garantia de que já estava publicado no corte. A reprodução nunca entra automaticamente na coleta atual.

`frames(now, sites)` e `replay(directory, now, sites)` recebem instante com fuso e dicionário por identificador de estação com `latitude` e `longitude` em graus. Retornam três pares em ordem crescente com fim da captura em UTC e dicionário de matrizes float32 por estação. O fim da captura é uma referência comum para o disco, cujas linhas são observadas ao longo de cerca de dez minutos.

- A grade local tem 101 × 101 posições, norte acima e leste à direita. O centro [50, 50] corresponde à estação, com passo nominal de 2 km em plano tangente. A posição mais próxima é obtida na [projeção geoestacionária NOAA](https://www.star.nesdis.noaa.gov/atmospheric-composition-training/satellite_data_goes_imager_projection.php), usando o elipsoide e os ângulos do arquivo. Perto da borda, pixels nativos maiores podem aparecer repetidos.
- Somente RRQPE em mm/h dentro do intervalo válido, sem preenchimento e com DQF igual a zero é convertido com a escala e o deslocamento declarados. Falhas locais e pontos fora do disco resultam em NaN. A matriz inteira pode estar sem valores mesmo com serviço funcionando. Zero válido continua zero.
- A coleta descarta criações e publicações posteriores ao corte. Exige a última captura concluída há no máximo 20 minutos e dois intervalos consecutivos de 9 a 11 minutos. Falha de serviço, idade excessiva ou incompatibilidade gera `Unavailable` e a CLI termina com código 1.
- Cada coleta solicita dois catálogos de até 64 KiB e três arquivos de até 5 MiB cada, sem repetição automática, com timeout de 15 s por operação de rede. O número de estações não altera o tráfego. Os arquivos são lidos em memória, sem publicação ou gravação automática.

No ensaio de 01/11/2026 às 16:04 UTC, os três arquivos somaram 5.141.472 bytes. O replay local levou cerca de quatro segundos para 150 estações. Os 150 centros eram válidos em cada quadro e 1, 2 e 3 tiveram taxa positiva, respectivamente. Isso mede disponibilidade do produto, sem provar acerto da previsão. A consulta de 20/12/2026 às 16:09 UTC não encontrou quadros recentes no catálogo acessível no ambiente de teste.
