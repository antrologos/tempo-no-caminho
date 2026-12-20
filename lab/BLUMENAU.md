# Leituras dos oito pluviômetros de Blumenau

A primeira tentativa usa a [tabela municipal](https://defesacivil.blumenau.sc.gov.br/d/).
Em caso de timeout, falha de rede ou HTTP 502, 503 ou 504, a segunda usa o
[JSON](https://defesacivil.blumenau.sc.gov.br/static/data/chuva.json) do
[mapa público da Defesa Civil](https://defesacivil.blumenau.sc.gov.br/m/monitora).
As duas páginas dependem do mesmo servidor municipal. A alternativa pode ajudar
quando o problema afeta a tabela dinâmica. Se o servidor estiver inacessível,
a leitura continua ausente. A rotina mantém o limite de duas tentativas por emissão.

O [código do mapa](https://defesacivil.blumenau.sc.gov.br/static/mapas/monitora/monitora_station.js?v=3)
identifica os campos `dados.Variance.m15`, `m30` e `h01` como acumulados de
15, 30 e 60 minutos em mm. O [leitor](blu.py) confere o código, nome, região,
rede `alertablu` e tipo `plv`. Usa a hora local de `horaLeitura`, ignora valores
nulos e preserva os [critérios de idade e de pareamento](IMEDIATO.md).
As coordenadas do mapa não alteram os centroides já fixados pelo ensaio.

Em 20/12/2026, a tabela recebida às 21h53min12s UTC e o mapa recebido às
21h53min29s UTC coincidiram nos oito horários e nos 24 acumulados. Todos
os acumulados eram zero. Seis leituras terminaram às 21h45 e duas às 21h40.
Só as seis primeiras coincidiram com um quarto de hora. Essa verificação local
não demonstra cobertura no GitHub Actions nem equivalência durante chuva.
