# Como saber se uma previsão melhorou?

O laboratório testa a previsão **antes de a chuva acontecer**. O acerto de uma regra ajustada com a chuva de ontem precisa ser verificado em horas novas. Nenhum aplicativo lê os parâmetros deste ensaio.

- O [placar de previsões futuras](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/shadow.md) mostra os pares já disponíveis e os resultados de cada ajuste. O [arquivo detalhado](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/shadow.json) informa as versões, os motivos de bloqueio, a cobertura, o ganho e a incerteza.
- A [comparação de fontes](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/paired.md) verifica quais dados estavam disponíveis para os mesmos locais e horários. A [auditoria geográfica e temporal](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/sources.md) examina distância à grade, redes, diferenças de horário e concentração de erros.
- Os [métodos](METODOS.md) e os [critérios de verificação](CRITERIOS.md) definem o que foi escolhido antes das próximas medições. Os relatórios de [trajetos](ROTA.md), [chuva intensa](EXTREMES.md) e [experimentos mensais](science/README.md) respondem a perguntas diferentes.

## Dados e controle das versões

O ensaio br-rain-v1 usa os 50 instrumentos do INMET e os 40 pluviômetros do Cemaden do painel original com cálculo antecipado do Caminho. Os 60 pluviômetros adicionais não têm a mesma periodicidade de cálculo e ficam fora desta comparação. Não há rotas, endereços ou GPS de pessoas. As estações têm exposição própria e a previsão representa uma área. Os resultados não garantem a condição de uma estrada entre estações.

A amostra contém três alvos horários. O Caminho usa probabilidades de pelo menos 0,2 mm e de pelo menos 6 mm. O Ponto usa a chance de mais de 0,1 mm informada pelo Open-Meteo. Para cada alvo, recontamos os cenários de acordo com o limiar próprio. A combinação de ECMWF, GFS e ICON exige as três famílias completas. Ausência ou rejeição de uma observação nunca equivale a tempo seco. O corte de 30% é uma regra de comparação. Não reproduz os avisos sonoros do aparelho.

A rotina usa respostas já recebidas, sem ampliar a cota de consultas. O acervo público conserva manifestos, datas e assinaturas dos arquivos. São elegíveis os cálculos operacionais feitos até 30 minutos depois da captura. O ensaio aproveita insumos recebidos há até 12 horas e conserva apenas horas cujo início ainda está pelo menos uma hora à frente da gravação. A antecedência do candidato parte do registro experimental. Horários UTC designam o início da hora nos relatórios e o campo `end` indica o fim do acumulado. Apenas o cálculo aberto dos aplicativos entra nesta comparação.

O primeiro ajuste de cada data UTC usa no máximo 90 dias anteriores, respeitando tanto o fim da hora medida quanto a disponibilidade da observação no corte. A inicialização inclui o acervo elegível desde 19/12/2026 às 16h UTC e termina na virada para 21/12. As previsões anteriores a esse marco servem somente ao treino. A partir daí, a rotina usa as linhas guardadas no próprio ensaio. As primeiras estimativas dependem de poucos dias, identificados em `training`. Não há alegação de ganho nesse período.

O ramo de dados guarda os parâmetros do dia e cada previsão em `trials/br-rain-v1/`. Cada lote remete à assinatura do modelo, ao arquivo operacional de origem, ao motor e à versão do app. A mesma entrada não gera uma segunda previsão. A reavaliação seleciona a emissão elegível de decisão mais recente para cada estação e hora, antes de examinar os resultados. Os resumos nacionais dão preferência prática ao curto prazo. O relatório detalhado indica os horizontes de fato presentes. Não extrapolar para os demais.

A rotina calcula a probabilidade de chuva forte separadamente. Se a correção ultrapassar a chance correspondente de chuva comum, o ensaio limita a primeira à segunda. Referências originais são preservadas. Toda comparação inclui as abstenções no diagnóstico de cobertura. Os dados em tempo real do WeatherNext 3 e os dados do Google Weather seguem o [protocolo privado](PROSPECTIVO.md) e não entram na estimação pública. Dados retrospectivos do WeatherNext 3 têm marcação própria.

## Desenvolvimento e decisão

1. Até 28/03/2027, os métodos são avaliados nas horas seguintes ao ajuste, a partir de 21/12/2026. É permitido investigar falhas e reunir hipóteses para um novo ensaio. Uma nova hipótese requer uma série identificada à parte.
2. O corte do treino confirmatório é 29/03/2027, 00h UTC. Mesmo que o fluxo rode depois, ele usa apenas o que já estava disponível. O modelo permanece fixo durante 26 semanas. As previsões continuam públicas. O relatório comparativo dessa janela só é calculado no fechamento. O arquivo aberto não impede que alguém consulte dados brutos fora do protocolo.
3. A partir de 27/09/2027, o primeiro protocolo encerra as emissões. Há sete dias para receber medições. Em 04/10/2027 às 00h UTC o corte é definitivo. Se a rotina atrasar, a seleção respeita a data estabelecida. A revisão das previsões exploratórias feita em abril é preservada. O arquivo final pode incluir revisões posteriores das observações exploratórias, separadas da confirmação.
4. A decisão exige cobertura, superioridade em previsões futuras, proteção contra múltiplas comparações e ausência de piora nos falsos sinais e perdas. Um método aprovado segue para revisão científica e teste de integração. O software continua com a configuração original até uma decisão explícita. Se o resultado for inconclusivo, registrar outro teste ainda prospectivo, sem alterar os critérios desta rodada.

O protocolo contém uma assinatura dos métodos, regras de avaliação, painel e funções de seleção. Se mudarem, a rotina interrompe esta série. Para registrar a próxima, preserve o código anterior, use outro identificador, escolha novas datas futuras e mantenha os arquivos antigos. Os resumos de integridade detectam corrupção acidental. O histórico de commits complementa as datas locais e não constitui prova independente de horário.

## Repetição e checagens

Na raiz do repositório, usando a cópia do ramo de dados em uma pasta separada, rode os testes e as auditorias. A opção `--freeze` é exclusiva da emissão no instante atual, nunca aceita um corte simulado. Sem essa opção, o relatório lê uma série já registrada. Use um diretório de saída separado ao investigar um corte passado.

```sh
python3 -m unittest discover -s lab -t .
python3 -m lab.source_audit --data "$DATABASE/data" --output "$DATABASE/reports"
python3 -m lab.paired_sources --data "$DATABASE/data" --output "$DATABASE/reports"
python3 -m lab.shadow --data "$DATABASE/data" --output "$DATABASE/reports"
```

O fluxo do GitHub testa as rotinas, grava a coleta e a cota, executa o registro do ensaio e publica os relatórios em etapas separadas. A última etapa sinaliza falhas mesmo quando foi possível gravar resultados parciais. As fontes e os limites são descritos em [FONTES.md](FONTES.md) e [PARES.md](PARES.md).
