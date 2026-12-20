# O que muda quando combinamos pluviômetro, chuva estimada por satélite e raios?

Há dois ensaios, com relógios diferentes. Ambos contam chuva a partir de 0,2 mm. Os resultados servem à pesquisa e não alteram os avisos dos aplicativos.

## Antecedência de 15, 30, 60 ou 120 minutos

Em cada hora cheia com início em T, queremos prever se vai chover entre T e T + 60 minutos. Para uma chuva das 13h às 14h UTC, por exemplo, separamos os dados disponíveis às 12h45, 12h30, 12h e 11h. Os quatro cortes permitem avaliar quanto se perde ou se ganha ao esperar por uma observação mais recente. A duração da medição é sempre uma hora.

- **Pluviômetro.** A última hora observada pelo INMET ou Cemaden no ponto, com idade máxima de três horas. Usamos somente lotes fechados antes da decisão. A revisão mais recente é resolvida dentro desse corte. Uma correção publicada à tarde não modifica o sinal da manhã. A persistência repete a presença ou ausência de chuva nessa última hora.
- **GOES-19.** A última estimativa de precipitação RRQPE Enterprise da NOAA, na posição da estação, com idade máxima de 20 minutos. Manter a taxa de 0,2 mm/h durante uma hora equivale ao limiar de 0,2 mm. O teste usa a [leitura com controle de qualidade](GOES_RAIN.md). Uma taxa estimada por satélite pode divergir da chuva que chega ao solo.
- **GLM.** Pelo menos um flash óptico a até 20 km nos dois minutos que terminam um minuto antes da decisão. Os seis segmentos de 20 segundos devem estar presentes e sem degradação. Incorpora os [filtros de qualidade de raios](LIGHTNING.md). Cada arquivo NOAA precisa ter sido gerado e ter data de modificação no catálogo até o corte. A ausência de cobertura não equivale a uma contagem zero. Um flash isolado é uma hipótese de comparação e não fornece um volume.
- **Concordância.** Chuva quando ao menos dois dos três sinais estão presentes. Essa regra fixa dispensa treino. Medimos também cada sinal isoladamente e o efeito de retirar uma fonte por vez do modelo probabilístico.

### O que foi ajustado

Os insumos são reconstituídos a partir do arquivo público. Os 90 locais são os do [painel nacional](shadow.py). Para cada antecedência o treino usa horas iniciadas entre 19/12/2026 às 18 UTC e 20/12 às 04 UTC, inclusive, com verificação já disponível antes das 05 UTC de 20/12. O teste usa horas iniciadas entre 07 e 16 UTC de 20/12 e medições conhecidas antes das 20h44min20s UTC. Os inícios de 05 e 06 UTC ficam de fora para que até a antecedência de 120 minutos respeite o congelamento. As estações podem se repetir em horas diferentes. Os resultados não medem generalização para novas regiões.

O treino calcula uma frequência global com uma ocorrência e uma ausência adicionais. Para cada sinal ligado ou desligado, a frequência de chuva do grupo recebe o peso de 12 exemplos à frequência global. Para combinar fontes, cada estado recebe o mesmo peso de 12 exemplos, agora à média das frequências ajustadas dos sinais individuais presentes no modelo. Isso reduz oscilações dos grupos pequenos. Os pesos e o corte de decisão de 30% são hipóteses fixas. A tabela de oito estados em cada antecedência é calculada sem os rótulos do teste.

O escore de Brier mede o erro quadrático médio da previsão de ocorrência. Quanto menor, melhor. Para as regras binárias, equivale à fração de classificações erradas. Uma probabilidade pode ter Brier menor e ainda perder muitos eventos no corte de 30%. Por isso informamos acertos, falsos alarmes e perdas. Cada comparação usa a interseção de estações e horários com as três fontes e leitura válida. A seção `across_leads` restringe ainda mais a comparação aos mesmos alvos nas quatro antecedências.

É uma separação temporal retrospectiva. O histórico já foi usado em outros estudos do laboratório. A data de modificação do catálogo não comprova que um processo local recebeu os dados a tempo. Uma confirmação prospectiva exige fixar o método antes de novas chuvas e guardar as previsões antes de cada janela.

## Acumulados com duração de 15, 30, 60 ou 120 minutos

O modo `--store` confere os [arquivos selados do ensaio imediato](IMEDIATO.md). Em Blumenau compara a persistência do último acumulado de 15 minutos, projetado para cada duração, com a taxa mantida do GOES, o indicador GLM e a regra de dois votos. O GLM já selado cobre dez minutos. No painel nacional compara a taxa do GOES, o GLM e a exigência de ambos, pois a emissão original não inclui o pluviômetro nacional como entrada. Usa somente horas cheias e acumulados de 60 ou 120 minutos. A medição de duas horas exige duas leituras consecutivas.

As observações municipais devem ter início e fim exatos. O leitor admite somar blocos menores completos e disjuntos. Nunca divide um acumulado horário para fabricar medidas de 15 ou 30 minutos. Esse relatório verifica regras aplicadas a insumos arquivados. Ele não atribui a uma regra nova uma emissão anterior à sua criação.

## Execução

Para a rotina nacional, após o relatório de `lab.nowcast`, o comando abaixo apenas lê os arquivos locais e grava `immediate_skill.json` e `immediate_skill.md` em `reports`. Sem `--data`, a verificação se restringe a Blumenau. A opção `--cutoff` aceita um instante UTC para reproduzir um corte.

```sh
python3 -m unittest lab.test_immediate_skill
python3 -m lab.immediate_skill --store "$NOWCAST/experiments/imediato-v1" --data "$DATABASE/data" --output "$DATABASE/reports"
```

A reprodução histórica é separada. O primeiro comando abaixo baixa um recorte fixo dos [produtos GOES](https://registry.opendata.aws/noaa-goes/) e do [RRQPE Enterprise](https://noaa-enterprise-rainrate-pds.s3.amazonaws.com/). Use uma pasta privativa fora do repositório. O segundo usa apenas arquivos locais, incluindo os lotes de estações do ramo `lab-open-data`. As dependências NumPy e h5py constam de [requirements.txt](requirements.txt).

```sh
python3 -m lab.immediate_skill_replay --archive "$ARCHIVE"
python3 -m lab.immediate_skill --archive "$ARCHIVE" --data "$DATABASE/data" --output "$REPORTS"
```

O arquivo `immediate_skill_sources.json` contém as assinaturas dos insumos. O relatório `immediate_skill_replay.json` traz cobertura, ajuste e teste. A tabela `immediate_skill_pairs.jsonl` permite auditar os horários das leituras, as origens dos sinais e as previsões de cada comparação. A reprodução não consulta fornecedores pagos.

## Resultado do recorte de dezembro

No teste de 20/12/2026, os quatro prazos tinham 900 oportunidades cada. O pluviômetro limitou o número de pares. As colunas dos métodos indicam **acertos com chuva / falsos alarmes**. Cada linha compara os métodos em exatamente os mesmos pares. Para comparar os prazos entre si, use a interseção descrita a seguir.

| Antecedência | Pares de treino | Pares de teste | Pares com chuva | Persistência do pluviômetro | Taxa do GOES | GLM | Dois de três |
|---|---:|---:|---:|---:|---:|---:|---:|
| 15 min | 134 | 366 | 11 | 5 / 8 | 5 / 1 | 4 / 1 | 5 / 1 |
| 30 min | 133 | 283 | 10 | 5 / 6 | 5 / 2 | 3 / 1 | 4 / 1 |
| 60 min | 138 | 362 | 10 | 5 / 7 | 6 / 2 | 3 / 1 | 5 / 1 |
| 120 min | 137 | 276 | 10 | 3 / 8 | 4 / 2 | 2 / 1 | 3 / 1 |

**Ao exigir os mesmos pontos e horários nas quatro antecedências**, sobraram 156 alvos de 47 locais em quatro horas distintas. Só cinco tiveram chuva. Em cada prazo a regra de dois votos acertou três, perdeu dois e deu um falso alarme. A persistência do pluviômetro também acertou três e perdeu dois. Ela gerou três falsos alarmes aos 15, 30 e 120 minutos e dois aos 60 minutos. Na amostra maior de cada prazo, a regra de dois votos perdeu uma chuva a mais que o GOES aos 30, 60 e 120 minutos. O recorte não sustenta uma recomendação para ativar a regra.

O modelo probabilístico conjunto teve Brier de 0,02745, 0,03201, 0,02446 e 0,03546 nos pares de cada linha. A frequência do treino obteve 0,02961, 0,03436, 0,02736 e 0,03908. **O modelo conjunto não alcançou 30% em nenhum par de teste** e, nesse corte, perdeu todas as chuvas. O treino teve apenas seis chuvas nos três primeiros prazos e treze no último. Aos 15 minutos não houve um único sinal positivo do GLM nos pares de treino. Não reajustamos o limiar após ver o resultado.

O relatório das seis emissões arquivadas até 22h30 UTC de 20/12 não teve pares completos. Os dados disponíveis não permitem afirmar que o teste melhorou o acumulado de 15 ou 30 minutos em Blumenau.
