# A chuva nas próximas duas horas completas

[Placar do Google Weather e WeatherNext 3](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/external.md) · [Método e ativação da chave do laboratório](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/EXTERNAS.md)

[Resultados por aplicativo](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/near-term.md) · [Registro de cada emissão](https://github.com/antrologos/tempo-no-caminho/tree/lab-open-data/experiments/curto-v1) · [Efeito de simplificar ou atualizar](SIMPLICIDADE.md)

O objetivo é reduzir sinais falsos sem perder chuvas. Este ensaio exploratório, identificado por `curto-v1`, não muda os pesos dos aplicativos. É separado do [ensaio confirmatório](ENSAIO.md). O teste público usa o modo aberto do Caminho e a fonte principal Open-Meteo do Ponto. O [teste de integração por minuto do Google](CURTO.md) é sintético e o [piloto WeatherNext 3](PROSPECTIVO.md) é privado.

## Como comparar

1. Usamos as 50 estações do INMET e 40 do Cemaden do painel original. Cada execução elegível do laboratório registra até duas horas UTC completas por estação. Às 13h35 são os intervalos de 14h a 15h e de 15h a 16h. Não estimamos o restante da hora atual.
2. Para cada hora, a entrada é a última rodada original com coleta e fotografia disponíveis à decisão, coletada nas últimas 24 horas. O prazo do modelo é contado desde a coleta original. Uma nova avaliação de uma previsão antiga não a torna mais recente. O arquivo guarda a coleta, a versão do motor, a assinatura do lote, a decisão e o fechamento. O cálculo precisa terminar pelo menos cinco minutos antes do início da primeira hora. O registro usa o relógio do executor e não certifica a hora de publicação pelo GitHub.
3. As curvas isotônicas agrupam probabilidades empatadas, dão peso igual aos pares e unem patamares que violam a ordem crescente. São exigidos 30 pares, cinco observações por classe e duas chances distintas. A interpolação é linear somente nos vãos entre patamares, com extremos limitados de 0,5% a 99,5%. A logística regularizada e o ajuste bayesiano hierárquico usam o modelo diário do ensaio original, que equilibra regiões e dias. Comparamos os procedimentos inteiros, incluindo suas ponderações. O programa confere a assinatura dos mesmos exemplos de treino passados para as três alternativas. Não ajusta parâmetros aos resultados do dia avaliado.
4. O alvo é chuva de pelo menos 0,2 mm por hora no Caminho, acima de 0,1 mm no Ponto e, separadamente, pelo menos 6 mm no Caminho. Para as alternativas, a chance de atingir 6 mm não pode ultrapassar a de 0,2 mm. Ausência de previsão ou de observação continua como lacuna.
5. Quando rodadas consecutivas abrangem a mesma hora vale a emissão mais recente anterior ao intervalo. A escolha vale para todos os métodos, inclusive quando algum se abstém. Os placares comparam pares simultâneos e indicam cobertura. A referência de 30% é um corte de avaliação. Os avisos dos aplicativos consideram informações adicionais.
6. Acompanhamos até 30 dias móveis de horas iniciadas antes de 29/03/2027 UTC, com sete dias adicionais para medições atrasadas. Os resultados são descritivos. Horas próximas e instrumentos atingidos pela mesma tempestade não são observações independentes. Consultar resultados repetidamente pode favorecer achados casuais. Nenhum método é promovido automaticamente.

## O que diz a imagem

O [leitor GOES-19](GOES_RAIN.md) verifica três quadros já publicados à decisão. Para a primeira hora, o [estimador de movimento](ADVECCAO.md) calcula o deslocamento nos dois primeiros quadros e verifica o resultado no terceiro. Comparamos o volume transportado, a manutenção da última taxa, a mediana dos quatro modelos detalhados do Caminho e o volume da fonte do Ponto. Medimos o erro absoluto em mm e as decisões para 0,2 e 6 mm. Uma condição de tempo seco não pode ser inferida da falta de imagem ou de movimento confiável. Uma taxa de chuva estimada por satélite difere de uma medição na estrada.

O ensaio pode consultar até dois índices e três arquivos NOAA por execução. Defina `LAB_GOES_RAIN_DISABLED=true` nas variáveis do repositório para suspender apenas essa consulta. Os motivos de abstenção e horários dos quadros ficam no JSON. O [radar brasileiro](RADAR_BR.md) tem uma rotina própria de inspeção e um adaptador local de taxas. Não há integração de radar ao vivo no placar. Refletividade em dBZ e cores de mosaicos não são lidas como mm/h.

## Conferência local

Execute em uma cópia do ramo de dados, com o ambiente de `lab/requirements.txt` e Node.js. Sem `--freeze` o comando apenas produz os relatórios a partir das emissões existentes. Na automação, o modelo diário precisa ter sido registrado antes pelo comando de `lab.shadow`. A opção `--goes` só consulta a rede junto com `--freeze`.

```sh
python3 -m unittest discover -s lab -t .
python3 -m lab.near_term --data "$DATABASE/data" --output "$DATABASE/reports"
python3 -m lab.simplicity --data "$DATABASE/data" --output "$DATABASE/reports"
```

## Ensaios iniciais, fora do placar prospectivo

- Reconstituição do arquivo público [b26b821](https://github.com/antrologos/tempo-no-caminho/tree/b26b82165a30efe86c86a1d9a118a855897bc334). Usamos 394 medições disponíveis antes de 20/12/2026 às 00h UTC e 808 pares posteriores em 12 horários, com 25 chuvas. A regressão logística reduziu os falsos sinais de 59 para 37 no Caminho e de 110 para 57 no Ponto, mas elevou as perdas de 10 para 11 em ambos. A isotônica perdeu 24 e 25 chuvas, respectivamente. Nenhum dos métodos atingiu 30% para as seis chuvas fortes. Essa amostra já havia sido examinada e não é confirmação independente.
- Satélite e INMET em 01/11/2026. Foram 12 decisões simuladas às horas pares mais quatro minutos UTC, 36 quadros NOAA para a hora completa seguinte e 515 medições válidas de um total de 600. Das 515, 167 usaram identificadores já ligados ao painel e 348 usaram correspondências exploratórias de nome, UF, coordenadas e altitude no ZIP anual. O movimento forneceu oito pares verificáveis, dos quais quatro com chuva. A comparação em oito pares dá dois acertos com chuva, zero falsos e duas perdas, contra um acerto, um falso e três perdas ao manter a taxa. O ganho desaparece no subconjunto com identificador direto. O método não produziu estimativa nas cinco chuvas fortes. Esta cobertura é insuficiente para uso no aplicativo.

Dados meteorológicos de Open-Meteo e modelos identificados nos lotes, NOAA/NESDIS GOES-19, INMET e Cemaden. As leituras do Cemaden estão sujeitas a revisão.
