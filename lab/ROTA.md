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

## Origem dos dados

- Usamos as probabilidades horárias do [cálculo operacional aberto](OPERATIONAL.md) com dados da Open-Meteo. Esta versão do ensaio exclui a API do Google e reconstruções retrospectivas como as do WeatherNext 3. Os resultados foram congelados por lote antes da saída. Verificamos os arquivos contra suas assinaturas e o painel de origem.
- Em cada rede vale o lote elegível mais recente das seis horas anteriores. O cálculo precisa terminar estritamente antes da saída e no máximo 30 minutos após a decisão original. Rodadas anteriores não preenchem lacunas. Se as versões do motor entre redes divergirem, excluímos as previsões daquela saída.
- Pareamos local e hora exatos. Aceitamos medições válidas do INMET e do Cemaden, estas provisórias. O GHCNh da NOAA só complementa o INMET no mesmo instrumento e intervalo conforme as regras operacionais. Preservamos o zero observado e as rejeições de qualidade. Leituras atrasadas podem completar o placar em execuções posteriores.

## Como interpretar

Para cada limiar de chuva, 0,2 mm ou 6 mm em uma hora, testamos uma regra experimental de aviso com probabilidade de pelo menos 30% em algum ponto. Essa regra simplifica os avisos do aplicativo. A ocorrência exige o limiar medido em pelo menos uma passagem. Não calculamos a probabilidade conjunta do trajeto.

- A cobertura considera todas as saídas encerradas no calendário. Para pontuar o percurso exigimos previsão e medição válidas em todos os pontos. As contagens de saídas com lacunas podem se sobrepor. Chuva medida em ponto sem previsão aparece em `unforecast_wet_points`.
- A fração de falsos avisos divide os avisos sem chuva por todos os avisos. A fração de perdas divide as chuvas sem aviso por todas as ocorrências. Um denominador vazio produz valor nulo.
- Em saídas com chuva e aviso, `hits_without_shared_stop` conta aquelas em que nenhum ponto avisado coincidiu com a chuva. `first_encounter` compara a primeira passagem avisada com a primeira passagem chuvosa. Viés positivo indica atraso e negativo indica antecipação. O erro absoluto médio usa essas mesmas saídas. Desconhecemos a hora exata de início da chuva e o que ocorreu entre estações.
- O [JSON](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/routes.json) também mostra os pares individuais em `checkpoints`, inclusive os de viagens incompletas. O Brier é a média do erro quadrático da probabilidade por passagem. O total agrega diferentes versões. O recorte `by_engine` inclui somente saídas com versão identificada em todas as redes envolvidas.

Escolhemos os percursos após conhecer parte do arquivo. A amostra é pequena, sujeita a faltas de dados e a episódios meteorológicos compartilhados. Este ensaio descritivo não permite generalizar para viagens reais, validar a navegação ou concluir que uma versão melhorou. Nenhum resultado muda pesos ou alertas.

## Execução

Na raiz do código, depois de executar `lab.operational`, defina `DATABASE` como a pasta do ramo `lab-open-data` e execute os comandos abaixo.

```sh
python3 -m unittest lab.test_route_eval
python3 -m lab.route_eval --data "$DATABASE/data" --output "$DATABASE/reports"
```

A leitura é local. A opção `--benchmarks` substitui a pasta padrão `$DATABASE/benchmarks`. Os únicos arquivos gravados pelo avaliador são `routes.md` e `routes.json` na pasta de saída.
