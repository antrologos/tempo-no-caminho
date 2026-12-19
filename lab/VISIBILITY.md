# Visibilidade observada em aeródromos próximos

A opção **Visibilidade em aeroportos próximos** exibe a leitura de uma estação ao lado da previsão da viagem. O METAR é um boletim de rotina. O SPECI registra mudanças relevantes entre horários de rotina. Mesmo em aeroportos muito próximos, a visibilidade na estrada pode ser diferente. O painel não altera probabilidades, não suprime avisos e não declara o trajeto seguro.

## Origem, atribuição e frequência

A cada execução, o coletor lê os dois arquivos públicos recomendados pela [NOAA Aviation Weather Center](https://aviationweather.gov/data/api/). O [cadastro de estações](https://aviationweather.gov/data/cache/stations.cache.json.gz) é atualizado diariamente e o [arquivo de boletins](https://aviationweather.gov/data/cache/metars.cache.csv.gz) a cada minuto. A periodicidade do arquivo depende da transmissão dos aeroportos. Pode haver uma hora de intervalo ou falta de boletim. O agendamento deste aplicativo é de dez minutos e pode atrasar.

As orientações de acesso da NOAA pedem identificação do cliente, até 100 consultas por minuto e preferência pelos arquivos agregados para lotes grandes. As duas consultas do coletor têm identificação do projeto. Não há credencial ou acesso direto do navegador à API da NOAA, que restringe consultas entre origens. O arquivo publicado contém somente uma extração de medidas factuais, códigos e metadados, com atribuição à NOAA/AWC. Ele não reproduz o texto original dos boletins, logotipos ou mapas. É uma transformação experimental do projeto, sem endosso oficial. Consulte os [termos do NWS](https://www.weather.gov/disclaimer) antes de redistribuir o material de origem. A documentação da API não especifica uma licença Creative Commons para os boletins internacionais.

O aplicativo solicita um único extrato internacional somente com a opção habilitada e uma viagem atual ou próxima. O filtro por proximidade e hora de passagem roda no aparelho. Se o próximo trecho estiver dentro do retângulo de cobertura do Brasil (inclusive áreas fronteiriças) e não houver observação aplicável na fonte primária, o aplicativo pode consultar o [cadastro](https://mesonet.agron.iastate.edu/geojson/network/BR__ASOS.geojson) e os [boletins](https://mesonet.agron.iastate.edu/api/1/currents.geojson?network=BR__ASOS) do Iowa Environmental Mesonet (IEM). Essas duas consultas de contingência se limitam ao cadastro brasileiro. Nenhuma das consultas envia coordenadas da viagem. Uma estação retransmitida pela IEM continua sendo o mesmo instrumento. Para evitar duplicação, a tela prioriza a NOAA quando há medição aplicável e exibe uma fonte por vez.

## Controle de qualidade

- Cadastro internacional com código de país ou território AWC, identificador aeronáutico de quatro caracteres, tipo METAR, coordenadas e altitude entre −500 e 6.000 m. Foram admitidos também os códigos norte-americanos com dígitos. Os indicadores de controle e a exigência do cadastro excluem parte dos boletins. Um país ou território pode ficar sem nenhuma leitura elegível em determinada rodada. A posição da observação deve diferir do cadastro em até 0,001 grau por eixo e a altitude em até 3 m.
- A hora deve ter fuso explícito, coincidir com a hora do boletim e não estar no futuro. Uma correção para a mesma estação e hora tem prioridade. Empates contraditórios, boletins NIL, indicadores de manutenção ou falta de sinal e grupos de visibilidade inválidos não entram. Uma revisão sem valor retira a leitura anterior.
- A visibilidade em metros é lida depois do vento. CAVOK e 9999 indicam pelo menos 10 km. 0000 significa menos de 50 m. O código FG indica nevoeiro, MIFG nevoeiro raso, BCFG bancos, PRFG nevoeiro parcial, FZFG nevoeiro congelante e BR névoa úmida. VCFG indica a vizinhança, sem confirmar ocorrência no aeroporto. Tendências e comentários são excluídos. Visibilidade baixa também pode decorrer de chuva, fumaça ou poeira.
- Para boletins em milhas terrestres, usamos 1.609,344 m por milha. A leitura admite frações e grupos mistos, como `1 1/2SM`. Em `M1/4SM`, o limite superior é arredondado para cima e a tela mostra menos de 403 m. Em `P6SM`, o limite inferior é arredondado para baixo e a tela mostra mais de 9.656 m. Em `10SM` automático, apresentamos pelo menos 16.093 m. Um limite inferior não aciona a indicação de baixa visibilidade. Não interpretamos código de visibilidade incerto como pista livre.
- A janela usa a passagem calculada para os próximos 60 minutos e a parte ainda não percorrida do perfil de altitude. Para cada estação escolhemos o ponto do perfil mais próximo em distância horizontal antes de testar a altitude. Uma cota mais parecida em outro trecho não substitui o ponto mais próximo.
- No terreno comum os limites são 5 km de distância, 100 m de desnível e idade máxima de 60 minutos. Em serra ou a até 1 km de uma transição de serra ou desnível local de pelo menos 50 m, os limites caem para 2 km, 50 m e 30 minutos. Assim, a comparação é mais restrita também no fundo de um vale próximo a uma encosta. A medição precisa continuar dentro da idade permitida na hora prevista de passagem. Sem altitude, sem posição confiável durante o acompanhamento ou com horários pausados, a comparação é suspensa.
- Os limites são filtros conservadores de proximidade, ainda sem calibração empírica na pista. Não detectam todas as vertentes, barreiras ou inversões térmicas. A elevação do perfil é uma aproximação do terreno.

## Reprodução

Na raiz do projeto com Python 3.11 ou posterior e Node.js, execute os testes locais e, para consultar a fonte pública, a última linha.

```sh
python3 -m unittest lab.test_visibility
node test/visibility5.js
node test/nearby.js
python3 -m lab.visibility --output /tmp/visibility.json
```

O JSON preserva a versão 1 para os clientes brasileiros já instalados. O campo `stations` mantém a lista de objetos para o Brasil, e `international` adiciona os demais aeródromos como linhas compactas com 11 posições, em ordem fixa.

| Posição | Campo |
|---|---|
| 0 e 1 | Código da estação e código de país ou território AWC |
| 2, 3 e 4 | Latitude e longitude em graus e altitude em metros |
| 5 e 6 | Instante observado em segundos Unix UTC e tipo METAR ou SPECI |
| 7 e 8 | Visibilidade em metros e indicação de limite |
| 9 e 10 | Código de nevoeiro e indicador de névoa úmida |

A fonte é `NOAA-AWC`. O arquivo inclui geração em UTC, uma entrada por estação, contadores e assinaturas dos arquivos recebidos. Um erro de acesso ou ausência total de leituras recentes gera um extrato vazio e sinaliza falha. A interface aplica seu próprio corte de validade, inclusive ao sair do modo de suspensão.

Em teste de 19/12/2026, às 09h12 UTC, a consulta recuperou 73 estações com visibilidade recente entre 139 elegíveis no cadastro. Em Ipatinga (SBIP), o SPECI das 09h06 informava 1.100 m com névoa úmida. A cobertura varia com o horário, o atraso das transmissões e a distribuição geográfica dos aeroportos. A proporção de estações ativas não mede a fração de estradas cobertas.


## Conferência da ampliação internacional

Na leitura de 19/12/2026 às 10h14min25 UTC, 3.334 estações em 148 códigos de país ou território satisfizeram os critérios. Destas, 84 estavam no Brasil. O cliente decodificou todas as linhas do extrato de 262.882 bytes (51.436 em teste local de gzip, sem garantia de compressão pelo servidor). Depois de 61 minutos, o mesmo arquivo foi descartado por completo. Um SPECI de KMOD, na Califórnia, com `M1/4SM FG`, foi reconhecido como nevoeiro e visibilidade inferior a 403 m.

Nesse recorte, o Uruguai tinha nove medições, a Argentina 44 e o Paraguai três. Guiana, Suriname e Equador não tinham leituras elegíveis. Essa disponibilidade muda entre rodadas e não demonstra cobertura contínua de um país. O extrato atende exclusivamente à comparação opcional ao longo da viagem. O laboratório prospectivo e seus pontos de avaliação continuam separados.
