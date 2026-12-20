# Onde vale corrigir a chance de chuva?

[Resultados por região, prazo e tipo previsto](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/calibration.md) · [Dados e histórico diário](https://github.com/antrologos/tempo-no-caminho/blob/lab-open-data/reports/calibration.json) · [Ensaio prospectivo separado](ENSAIO.md)

**Uma correção pode reduzir o erro médio e suprimir avisos úteis.** Para cada aplicativo, comparamos o Brier, os falsos sinais e as chuvas perdidas nas mesmas estações e horas. Esta reconstituição serve para formular hipóteses. Nenhum aplicativo lê seus ajustes. A confirmação de `br-rain-v1` fica fora do treino e da avaliação, inclusive depois do fechamento.

## Primeira leitura, em 20/12/2026 às 17h13min22s UTC

Havia 2.250 combinações de estação e hora com previsão em tempo hábil. Destas, 1.667 tinham medição. Para chuva comum, só 1.193 também tinham treino suficiente para todos os métodos. Os 474 casos sem ajuste incluíam **44 chuvas**. O conjunto avaliado tinha 87 estações, 38 ocorrências e apenas dois dias UTC, com mais de uma versão do aplicativo. Os dados já haviam sido examinados. As diferenças abaixo não confirmam ganho futuro.

| Chance por hora | Método | Brier | Falsos a 30% | Perdas a 30% |
|---|---|---:|---:|---:|
| Caminho ≥ 0,2 mm | Original | 0,04620 | 135 | 16 |
| Caminho ≥ 0,2 mm | Bayes hierárquico | 0,04387 | 121 | 17 |
| Caminho ≥ 0,2 mm | Região × prazo × tipo | 0,02824 | 3 | 36 |
| Ponto > 0,1 mm | Original | 0,08412 | 225 | 17 |
| Ponto > 0,1 mm | Bayes hierárquico | 0,06577 | 172 | 17 |
| Ponto > 0,1 mm | Região × prazo × tipo | 0,02946 | 2 | 38 |

- No Caminho, Bayes retirou 14 falsos sinais. A perda adicional ocorreu no Norte, com previsão de garoa entre 6 e 18 horas antes. O Brier piorou no Centro-Oeste e no Nordeste. O Nordeste teve 323 pares sem evento, insuficientes para avaliar a detecção de chuva.
- No Ponto, Bayes retirou 53 falsos sinais sem perder outra ocorrência a 30%. A redução do Brier foi de 0,02360 abaixo de duas horas e de 0,00582 entre 6 e 18 horas. A 50%, as perdas passaram de 21 para 24.
- Acrescentar o tipo à logística por região e prazo mudou o Brier em cerca de −0,00001 no Caminho e +0,00008 no Ponto. Só 838 dos 1.193 pares tinham algum exemplo anterior com a mesma região, prazo e tipo previsto. O código previa pancadas em 19 casos e trovoada em 14. Houve 19 chuvas entre as 923 horas sem indicação de precipitação no código. Ainda há pouca informação sobre os tipos menos frequentes.
- Depois de examinar as perdas, simulamos preservar cada decisão original a 30% ao ajustar as probabilidades. O Brier caiu para 0,03287 no Caminho e 0,03987 no Ponto, mas aumentou no Centro-Oeste nos dois aplicativos. A 50%, essa variante deixou passar as 38 chuvas em ambos.
- Para pelo menos 6 mm no Caminho, apenas 389 pares atendiam aos critérios. Os três eventos ficaram abaixo de 30% em todos os métodos. Outras dez ocorrências ficaram sem ajuste comum.

## Reconstituição temporal

1. Usamos os 50 instrumentos do INMET e os 40 do Cemaden do painel operacional. [A seleção](extremes.py) verifica manifestos, arquivos e horários. Para cada estação e hora iniciada desde 19/12/2026 às 16h UTC, vale a última coleta elegível, com cálculo em até 30 minutos e antes do início da hora. O Ponto usa a probabilidade do Open-Meteo `best_match` do mesmo lote. Falhas não levam à escolha de uma previsão mais antiga. Google Weather e WeatherNext ficam fora do cálculo.
2. O teste considera os lotes coletados na data UTC do corte e nas seis anteriores. A hora medida precisa ter terminado antes do corte, limitado a 29/03/2027 às 00h UTC. Há até quatro ajustes diários, na primeira coleta do painel em cada intervalo de seis horas a partir da meia-noite UTC. Uma atualização que substitua toda a primeira rodada não desloca esse instante.
3. Cada ajuste usa até sete dias anteriores. A hora de treino precisa ter acabado e o lote de observação precisa ter chegado **antes** da primeira coleta do bloco. O programa reabre a seleção de observações naquele corte, considerando revisões, vetos de qualidade e o complemento NOAA-GHCNh. O teste usa o que chegou antes do corte do relatório. A falta de medição é uma lacuna. Uma hora testada hoje pode treinar um ajuste posterior.
4. Cada alvo exige pelo menos 30 pares, cinco exemplos de cada classe e duas probabilidades distintas no treino. Para 6 mm também é preciso um ajuste de chuva comum, que limita a chance corrigida de chuva forte. Mantemos as probabilidades originais como referência. A cobertura divide os pares com todos os métodos pelos pares com medição e probabilidade original.
5. O prazo vai da coleta original ao início da hora. Os limites inferiores das faixas são 0, 2, 6, 18 e 48 horas, até o máximo exclusivo de 72 horas. A escolha da última previsão favorece prazos curtos. A logística e o Bayes do ensaio mantêm a faixa original de 0 a 6 horas no treino.

O tipo representa o **código WMO previsto** pelo Open-Meteo para a hora e o local, inclusive na análise do Caminho. Trata-se de um indicador adicional derivado da previsão. O pluviômetro mede o volume e não identifica o mecanismo atmosférico.

| Código | Grupo |
|---|---|
| 0 a 3, 45, 48 | Sem indicação de precipitação |
| 51, 53, 55, 56, 57 | Garoa |
| 61, 63, 65, 66, 67 | Chuva |
| 80, 81, 82 | Pancadas |
| 95, 96, 99 | Trovoada |
| Demais ou ausente | Outro ou ausente |

## Como isolar o efeito do contexto

As referências são a previsão original e a frequência suavizada do treino. Reaplicamos a [logística e o Bayes hierárquico](METODOS.md) com balanceamento por região e dia. A [isotônica e a segunda logística](isotonic.py) dão o mesmo peso a cada par. Os exemplos são os mesmos. Os pesos e os cortes de treino podem diferir dos placares prospectivos.

A segunda logística é o ponto de partida para dois ajustes independentes. Um usa região e prazo. O outro separa também o tipo previsto. Para cada combinação, mantemos fixo o logito da logística por par e estimamos um deslocamento comum `d` dos logitos locais. A função minimizada é a soma das perdas logarítmicas dos pares dessa combinação mais `4 d²`. A penalização experimental limita a influência de grupos pequenos. Um grupo inédito recebe deslocamento zero. Comparar os dois ajustes ajuda a identificar o efeito de incluir o código de tempo.

O Brier é a média de `(p − evento)²`. O viés é a média de `p − evento`. O corte de 30% inclui a igualdade e simula uma decisão, sem reproduzir as regras do celular. A variante de sensibilidade `preserve` limita a correção por tipo a pelo menos 30% quando já havia sinal e a um valor estritamente inferior quando não havia. A igualdade das contagens a 30% é garantida pelo cálculo. O JSON também mostra as decisões a 10% e 50%.

Em `tasks`, cada alvo tem resultados gerais, lacunas e recortes em `groups`. Consulte `cell` para os cruzamentos, `day` para o histórico diário e `version` para as versões. O campo `regressions` identifica aumentos no Brier, nos falsos ou nas perdas em relação ao original. O total inclui curvas por décimos de probabilidade, sinais acrescentados e removidos. Em `folds` ficam os cortes e as assinaturas dos exemplos de treino. O histórico anterior à janela móvel pode ser consultado nas versões do relatório no ramo de dados.

Dias, estações e eventos ajudam a avaliar a escassez dos dados. Estações vizinhas e horas sucessivas podem medir a mesma tempestade. Os recortes são descritivos e as versões podem mudar. A investigação de uma hipótese selecionada aqui exige novas previsões registradas antes da chuva em um ensaio separado.

## Repetição local

Na raiz do projeto, com o ramo de dados em uma pasta separada, execute os comandos abaixo. Para reproduzir o corte da primeira leitura, use uma cópia daquele acervo e acrescente `--as-of 2026-12-20T17:13:22Z` ao último comando.

```sh
python3 -m unittest lab.test_calibration
python3 -m lab.calibration --data "$DATABASE/data" --output "$DATABASE/reports"
```
