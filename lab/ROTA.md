# Chuva em passagens simuladas

O [placar](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/routes.md) pergunta se haveria aviso antes de sair para uma sequência de passagens em locais com pluviômetros. Cada passagem corresponde a uma hora de chuva acumulada, com o horário de referência no meio dessa hora. Nenhuma rota de usuário, posição GPS ou chave é coletada.

## Calendário e locais

Desde 19 de dezembro de 2026 às 06h UTC, simulamos saídas às 00h, 06h, 12h e 18h UTC. Avaliamos as saídas dos últimos 30 dias somente depois do fim da última hora. As horas abaixo são deslocamentos fixos em relação à saída. Por exemplo, +2 em uma saída às 12h corresponde a 14h–15h UTC. Não modelamos trânsito ou velocidade real.

| Região | Percurso | Estações e início de cada hora |
|---|---|---|
| Norte | Boa Vista → Pacaraima | CM9741 (+0) → CM18271 (+3) |
| Norte | Belém → Tomé-Açu | IN81680 (+0) → IN81711 (+4) |
| Nordeste | Campina Grande → Cabaceiras → Arcoverde | CM6816 (+0) → IN81915 (+1) → IN81953 (+4) |
| Nordeste | Salvador → Lauro de Freitas → Itabaianinha | IN86678 (+0) → CM3249 (+1) → IN86638 (+4) |
| Centro-Oeste | Brasília → Alexânia → Morrinhos | IN86715 (+0) → CM6761 (+1) → IN86755 (+5) |
| Centro-Oeste | Águas Emendadas → Cidade Estrutural → Luziânia | IN86716 (+0) → CM7876 (+1) → IN86736 (+2) |
| Sudeste | Petrópolis → Nova Friburgo | CM3321 (+0) → IN86889 (+2) |
| Sudeste | Vitória → Linhares | CM6208 (+0) → IN86805 (+2) |
| Sul | Curitiba → Paranaguá | IN86933 (+0) → CM6358 (+2) |
| Sul | Porto Alegre → Canela | IN86988 (+0) → IN86980 (+2) |

Mantemos as dez sequências da tabela para comparar as regras nos mesmos percursos. O [grupo adicional](ROTAS_ADICIONAIS.md) inclui 14 percursos, com 28 instrumentos diferentes em 15 estados. São 24 percursos e 52 instrumentos ao todo, sem repetição entre as rotas. Cada dia completo gera 40 saídas de referência e outras 56 no grupo adicional. A lista permanece fixa mesmo se um instrumento deixar de reportar.

A seleção adicional considerou a disponibilidade das medições. Os percursos novos têm só dois pontos, o que também facilita completar uma saída. Por isso cada grupo tem um placar próprio. A avaliação até a definição das novas regras é exploratória. O recorte `prospective` começa nas saídas de 20/12/2026 às 18h UTC.

### Outros horários e início de operação

Além dos quatro horários regulares, avaliamos em separado as outras 20 horas UTC de cada dia. São até 200 saídas nos percursos originais e 280 nos adicionais, sem consultas extras. A cada dia completo, as duas grades juntas cobrem 24 horas distintas em cada um dos 52 instrumentos. Cada ponto pertence a apenas um percurso e tem deslocamento fixo. Assim, duas saídas nunca usam o mesmo par de estação e hora. Ainda assim, horas consecutivas e locais vizinhos podem compartilhar uma tempestade ou uma previsão de origem. A contagem de pares não é uma contagem de episódios independentes.

O esquema 3 de `routes.json` mantém o calendário regular na raiz e em `expanded`. Os demais horários ficam em `other_hours.original` e `other_hours.expanded`. Cada um desses quatro grupos oferece três recortes que se sobrepõem e não devem ser somados.

- `totals` inclui todas as saídas encerradas desde o início do calendário dentro da janela móvel, inclusive as sem qualquer previsão elegível.
- `operational` começa na primeira geração a tempo das duas redes, em 19/12/2026 às 15h15min11s UTC no [acervo congelado](https://github.com/antrologos/tempo-no-caminho/tree/d68364f/benchmarks/2026/12/19). Os lotes anteriores foram calculados com mais de meia hora de atraso. A primeira saída regular posterior foi às 18h UTC. O marco permanece fixo quando a janela se desloca, mesmo que haja novas interrupções.
- `prospective` usa o início do protocolo da respectiva grade. Para os 20 outros horários, o marco é 21/12/2026 às 00h UTC, com primeira partida à 01h UTC. As simulações anteriores à definição da grade são exploratórias, mesmo com previsões já congeladas.

## Origem dos dados

- Usamos as probabilidades horárias do [cálculo operacional aberto](OPERATIONAL.md) com dados da Open-Meteo. Esta versão do ensaio exclui a API do Google e reconstruções retrospectivas como as do WeatherNext 3. Os resultados foram congelados por lote antes da saída. Verificamos os arquivos contra suas assinaturas e o painel de origem.
- A regra original, disponível em `strict_totals`, utiliza o último lote elegível de cada rede nas seis horas anteriores à saída. O cálculo deve ter terminado em até 30 minutos da decisão, antes da primeira saída regular após ela e antes da saída avaliada. Uma previsão gerada exatamente à hora da partida ainda fica de fora. Essa restrição também vale para a reserva. Excluímos previsões recriadas posteriormente. Se as versões dos lotes principais das redes divergirem, a saída fica sem previsão.
- Em `totals`, quando falta uma probabilidade válida, procuramos a mais recente para o mesmo ponto, hora e limiar, com idade máxima de 12 horas entre a decisão e a saída. Só aceitamos a versão e o motor da rodada elegível mais recente das redes envolvidas. Uma probabilidade de zero é válida. As medições nunca participam da seleção. `recovered` separa as viagens que se completaram graças à reserva.
- O limite de 12 horas corresponde a duas janelas de saída e vale apenas para este ensaio. Para uma partida com 12 horas de antecedência e última passagem em +5, precisamos do acumulado que termina na hora 18 do lote. A coleta conserva também os fins de intervalo de 13 a 18 horas dos 90 instrumentos originais. Os dados já vêm na resposta da API. Essas linhas ficam fora do treinamento e da comparação científica histórica. Horas descartadas antes da mudança continuam ausentes.
- Pareamos local e hora exatos. Aceitamos medições válidas do INMET e do Cemaden, estas provisórias. O GHCNh da NOAA só complementa o INMET no mesmo instrumento e intervalo conforme as regras operacionais. Preservamos o zero observado e as rejeições de qualidade. Leituras atrasadas podem completar o placar em execuções posteriores.

## Como interpretar

Para cada limiar de chuva, 0,2 mm ou 6 mm em uma hora, testamos uma regra experimental de aviso com probabilidade de pelo menos 30% em algum ponto. Essa regra simplifica os avisos do aplicativo. A ocorrência exige o limiar medido em pelo menos uma passagem. Não calculamos a probabilidade conjunta do trajeto.

- A cobertura considera todas as saídas encerradas no calendário. Para pontuar o percurso exigimos previsão e medição válidas em todos os pontos. As categorias `complete`, `partial` e `no_pairs` são exclusivas e somam o total programado. As parciais exigem pelo menos um par válido. O desempenho dessas passagens aparece em `partial_checkpoints`. Os motivos também são separados em falta de previsão, de medição ou de ambas. Os contadores antigos `missing_forecast` e `missing_observation` ainda incluem o grupo que teve ambas as lacunas. Chuva medida em ponto sem previsão aparece em `unforecast_wet_points`.
- `forecast_complete` conta as saídas com previsão em todos os pontos, mesmo quando não há medição. `observation_complete` faz o mesmo para as medições. `complete` é a interseção. As respectivas frações usam todas as saídas encerradas como denominador. No nível de passagem, `forecasts`, `observations` e `n` usam `opportunities` como denominador. Apenas os pares válidos permitem dizer se houve erro.
- `timeline` separa os horários UTC de partida e informa a disponibilidade, as reservas e os motivos das lacunas. `by_departure_hour` reúne a mesma hora de partida de dias diferentes e compara a série inteira com o recorte operacional. As últimas saídas podem estar representadas apenas pelos trajetos curtos já encerrados. A cronologia reflete as revisões disponíveis no corte.
- `forecast_gaps` separa, por limiar, falta de lote elegível (`no_eligible_batch`), conflito entre versões das redes (`mixed_versions`), reserva incompatível (`incompatible_version`), ausência do ponto ou hora (`unavailable_hour`) e probabilidade ausente ou inválida (`missing_probability`). Um lote pode faltar por atraso ou falta de registro. A classificação não atribui falha ao fornecedor.
- Nos pares válidos, `zero_mm` conta medições de 0 mm, `zero_probability` conta previsões de exatamente 0% e `zero_misses` conta ocorrências no limiar avaliado previstas com 0%. Uma chance muito baixa arredondada na interface não entra como zero. `heavy_errors` lista falsos avisos e perdas para 6 mm ou mais em uma hora, inclusive nos pontos válidos de viagens parciais. O campo `partial` usa a completude desse mesmo limiar.
- A fração de falsos avisos divide os avisos sem chuva por todos os avisos. A fração de perdas divide as chuvas sem aviso por todas as ocorrências. Um denominador vazio produz valor nulo.
- Em saídas com chuva e aviso, `hits_without_shared_stop` conta aquelas em que nenhum ponto avisado coincidiu com a chuva. `first_encounter` compara a primeira passagem avisada com a primeira passagem chuvosa. Viés positivo indica atraso e negativo indica antecipação. O erro absoluto médio usa essas mesmas saídas. Desconhecemos a hora exata de início da chuva e o que ocorreu entre estações.
- O [JSON](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/routes.json) também mostra os pares individuais em `checkpoints`, inclusive os de viagens incompletas. O Brier é a média do erro quadrático da probabilidade por passagem. O total agrega diferentes versões. O recorte `by_engine` inclui somente saídas com versão identificada em todas as redes envolvidas.
- `coverage` descreve a disponibilidade por região, rede, combinação de ambas, instrumento e dia UTC da saída por região e rede. Os campos `forecasts`, `fallback` e `n` usam o limiar de 0,2 mm. Os campos correspondentes com prefixo `heavy_` usam 6 mm. O denominador é a quantidade de passagens de saídas já encerradas. A NOAA pode retransmitir uma medição do INMET e fica identificada em `channels`. Cada passagem conta somente uma vez por limiar.
- Em `missing_reasons`, `empty` indica boletim vazio, `missing_field` indica boletim sem a quantidade de chuva e `pending` indica ausência de boletim há menos de duas horas. `no_report` indica que a espera já chegou a duas horas. `rejected` e `invalid` separam controle de qualidade de inconsistências. `unknown` preserva os casos sem diagnóstico. Um boletim vazio não prova falha do sensor.

O [CSV de auditoria](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/routes-audit.csv) tem uma linha por passagem e limiar. Filtre `event` por `rain` (≥ 0,2 mm) ou `heavy` (≥ 6 mm) antes de contar. As colunas `departure`, `start` e `end` identificam a saída e a hora prevista. `decision` e `generated` identificam a rodada original e o término do cálculo. `age_h` mede a idade na partida. `fallback` indica uso da reserva. `probability` vai de 0 a 1 e `mm` é o volume observado. Campo numérico vazio representa ausência.

Os [demais horários](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/routes-hourly.csv.gz) usam o mesmo formato em CSV comprimido. `schedule` identifica a grade. `operational` e `prospective` indicam os recortes temporais. `forecast_gap` explica a falta de previsão. `missing` explica a falta de medição. `outcome` só é preenchido nos pares válidos.

Escolhemos os percursos após conhecer parte do arquivo. A amostra é pequena, sujeita a faltas de dados e a episódios meteorológicos compartilhados. Este ensaio descritivo não permite generalizar para viagens reais, validar a navegação ou concluir que uma versão melhorou. Nenhum resultado muda pesos ou alertas.

## Execução

Na raiz do código, depois de executar `lab.operational`, defina `DATABASE` como a pasta do ramo `lab-open-data` e execute os comandos abaixo.

```sh
python3 -m unittest lab.test_route_eval lab.test_route_observations lab.test_route_panel
python3 -m lab.route_eval --data "$DATABASE/data" --output "$DATABASE/reports"
```

A leitura é local. A opção `--benchmarks` substitui a pasta padrão `$DATABASE/benchmarks`. O avaliador grava `routes.md`, `routes.json`, `routes-audit.csv` e `routes-hourly.csv.gz` na pasta de saída. Para reproduzir a comparação original de 49 saídas, use o [arquivo congelado](https://github.com/antrologos/tempo-no-caminho/tree/c0d166e20db93c7d094279211640e5f373a919e4) e acrescente `--as-of 2026-12-20T11:11:08Z`. O corte é exclusivo e exige fuso horário.
