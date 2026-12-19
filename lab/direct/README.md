# WeatherNext 3 histórico no Cloud Storage

Ferramenta local de pesquisa para a precipitação horária em 64 cenários. O aplicativo e o GitHub Actions não executam este comando. A integração com a nuvem ainda precisa de validação após a aprovação da conta. Os testes usam dados sintéticos.

## Conferir o pedido sem custo

Execute na raiz do repositório. Este comando apenas confere os argumentos e não usa a rede.

```bash
python3 -m lab.direct --init 2025-01-01T00:00Z --cell SE1A:24
```

O exemplo seleciona Congonhas, 24 horas após a inicialização. Os códigos vêm de [points.csv](../points.csv). Use `--cell SE1A:24 --cell SE1B:25` para verificar dois pontos da mesma rodada. São permitidos até 24 pares por execução. Escolha uma única série por vez em `--field`.

| Campo | Produto |
|---|---|
| `total_precipitation_1hr` | Nativo, padrão |
| `imerg_tp_1hr` | Calibrado com IMERG |
| `experimental_tp_1hr` | Experimental, treinado com PARDIG |

As três séries pertencem à mesma família do resumo WeatherNext 3 do Open-Meteo. Evite contá-las como previsões independentes e documente a dependência ao validar contra IMERG ou PARDIG.

## Ensaio local

Use um ambiente virtual com Python 3.12. Os testes de arquivos usam Xarray, Zarr v3 e NumPy. Sem os pacotes opcionais, a suíte ainda verifica os limites de tempo, conversões e denominadores.

```bash
python3 -m pip install -r lab/direct/requirements.txt
python3 -m unittest -v lab.direct.test_adapter
```

Uma cópia Zarr local com o grupo `res_0p1` pode ser lida passando `--local PASTA`. Só use `--spatial --local PASTA` com arquivos espaciais já disponíveis em disco. Nesse formato a hora válida soma `init_time`, `lead_time` e `lead_subtime`. No catálogo canônico o prazo já é horário.

## Leitura paga após autorização

1. Obtenha [acesso do DeepMind](https://developers.google.com/weathernext/guides/access-forecast), reveja os [termos](https://developers.google.com/weathernext/guides/disclaimers), configure credenciais de aplicação compatíveis com [obstore](https://developmentseed.org/obstore/latest/api/store/gcs/) e verifique o projeto de faturamento autorizado. Não guarde credenciais no repositório.
2. O catálogo de [conjuntos completos](https://developers.google.com/weathernext/guides/gcs) usa **Requester Pays**. Operações e tráfego de saída podem ser cobrados. Verifique tarifas, permissões e alertas de orçamento. Prefira processamento em `us-east1` se apropriado. O limite de pares não é um teto de gastos.
3. Somente após consentimento, acrescente `--requester-pays ID_DO_PROJETO` ao comando de um ponto. Isso envia o projeto no cabeçalho de cobrança. Confira a fatura e a cobertura do arquivo antes de ampliar o recorte. A leitura remota usa somente o catálogo canônico `weathernext_3_0_0_ensembles`, grupo de superfície de 0,1°, com seleção antes de materializar os valores. O armazenamento pode transferir blocos internos maiores que o ponto escolhido.

## Interpretar o resultado

O comando escreve JSON em `lab/data/direct/`, ignorado pelo Git. O nome é o SHA-256 do conteúdo. O arquivo contém hora inicial, intervalo, hora válida UTC, instante de coleta, origem, unidade, centro da célula, IDs e série de cada membro. Preserva a ordem dos membros, converte metros de precipitação em milímetros e rejeita unidades incompatíveis.

A fração em `any_point` conta membros que alcançam 0,2 mm em pelo menos um dos intervalos indicados. O denominador inclui somente membros válidos em todos os pares. Examine `member_count`, `expected` e `quality`. Sem membros completos a frequência fica nula. Essa fração experimental não é uma probabilidade calibrada de chuva na estrada.

Só são exportados intervalos encerrados há pelo menos uma hora. As rodadas de 00, 06, 12 e 18 UTC têm até 360 horas, as intermediárias até 48 horas. A ferramenta confere `is_processed` e `max_lead_hours` no grupo canônico. O instante de disponibilidade original permanece desconhecido e os dados históricos ficam fora da avaliação prospectiva.

Crédito dos dados históricos oficiais — Google DeepMind, WeatherNext 3, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Recorte e conversão de unidade. Dados sintéticos e arquivos locais precisam de identificação independente. O modelo é experimental e não substitui alertas oficiais.
