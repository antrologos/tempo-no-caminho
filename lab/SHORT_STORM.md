# Chuva forte na primeira e na segunda hora

O ensaio **forte-2h-v1** pergunta se vai chover pelo menos **6 mm em uma hora** no local do sensor. Na reconstituição, o sinal identificou 2 das 13 ocorrências na primeira hora e 1 das 12 na segunda. Houve 11 e 10 falsos avisos, respectivamente. A amostra ainda é pequena e os aplicativos continuam com as regras atuais.

[Resultado integral do ensaio local](short_storm_results.json) · [Relatório atualizado](https://github.com/antrologos/tempo-no-caminho/blob/lab-imediato/reports/nowcast.md) · [Modelo](short_storm.py) · [Projeções e estações](IMEDIATO.md)

## O que aconteceu nas duas horas

Para um início às 16h UTC, a primeira janela vai das 16h às 17h e a segunda, das 17h às 18h. As duas previsões são fechadas juntas antes das 16h. Se cair 4 mm na primeira hora e 5 mm na segunda, nenhuma delas atinge 6 mm. Uma pancada intensa de poucos minutos também pode ficar abaixo desse acumulado.

O teste usou o [acervo de 20/12/2026](https://github.com/antrologos/tempo-no-caminho/tree/8e18158c8735b7c86658a0f793f1cee5331f5ecb) com 50 estações do INMET e 40 pluviômetros do Cemaden. A primeira janela começou em 19/12 às 16h UTC e o corte de verificação foi em 20/12 às 17h13min22s UTC. Havia 25 primeiras horas e 24 segundas horas encerradas. Entre as 2.250 oportunidades da primeira hora, 583 ficaram sem medição. Entre as 2.160 da segunda, faltaram 537. **Não some as duas linhas**, pois uma mesma hora observada pode verificar previsões feitas com antecedências diferentes.

Cada célula com dois números mostra **sinal novo / referência**. Os acertos contam apenas chuvas fortes detectadas. Os falsos são avisos em horas com menos de 6 mm e as perdas, horas com pelo menos 6 mm sem aviso. A linha “Sem advecção” usa só os pares com movimento validado e uma estimativa alternativa disponível.

| Hora | Comparação | Pares | Acertos | Falsos | Perdas |
|---|---|---:|---:|---:|---:|
| 1 | Caminho a 30% | 1667 | 2 / 0 | 11 / 0 | 11 / 13 |
| 1 | Última taxa | 1667 | 2 / 1 | 11 / 10 | 11 / 12 |
| 1 | Sem advecção | 19 | 0 / 0 | 1 / 0 | 2 / 2 |
| 2 | Caminho a 30% | 1623 | 1 / 0 | 10 / 0 | 11 / 12 |
| 2 | Última taxa | 1623 | 1 / 1 | 10 / 8 | 11 / 11 |
| 2 | Sem advecção | 19 | 0 / 0 | 1 / 1 | 0 / 0 |

| Hora | Medição na hora anterior | Pares | Fortes | Acertos | Falsos | Perdas |
|---|---|---:|---:|---:|---:|---:|
| 1 | ≥ 0,2 mm | 74 | 8 | 1 | 5 | 7 |
| 1 | < 0,2 mm | 1349 | 2 | 0 | 6 | 2 |
| 1 | Ausente | 244 | 3 | 1 | 0 | 2 |
| 2 | ≥ 0,2 mm | 72 | 7 | 0 | 4 | 7 |
| 2 | < 0,2 mm | 1307 | 2 | 0 | 6 | 2 |
| 2 | Ausente | 244 | 3 | 1 | 0 | 2 |

A segunda tabela separa o desempenho do sinal novo conforme o acumulado da estação nos 60 minutos encerrados no início de cada janela. Essa divisão (`by_previous_hour`) só ocorre após a previsão. Para a segunda hora, a medição anterior corresponde à primeira hora, ainda futura na decisão. Nos dois horizontes, o sinal perdeu as duas ocorrências fortes precedidas de menos de 0,2 mm. É cedo para medir a capacidade de detectar novas pancadas. Uma hora anterior seca também não garante que o episódio termine na hora seguinte.

Manter a última taxa do satélite identificou uma das chuvas fortes da primeira hora. O sinal novo manteve esse acerto e acrescentou outro. Eliminou dois falsos avisos e criou três. Na segunda hora, manteve o único acerto e acrescentou dois falsos líquidos. A projeção de movimento foi usada em 26 e 23 oportunidades, respectivamente. Nas 19 com medição em cada horizonte, ela não acrescentou detecções. Nenhum desses 19 pares da segunda hora teve chuva forte.

O Caminho usa a chance de 6 mm do cálculo aberto em estação fixa, com corte experimental de 30%. A [seleção](short_storm_reference.py) mantém a previsão mais recente gerada até seis minutos antes da primeira janela, em até 30 minutos após a coleta. Uma revisão posterior não atualiza a segunda hora. A escolha da previsão independe do volume medido.

**Alcance da reconstituição.** Usamos somente 75 imagens do [GOES-19 Enterprise](GOES_RAIN.md) e as respectivas taxas recentes. Não havia séries simultâneas de radar quantitativo, descargas ou pluviômetros de 15 minutos para testar essas contribuições. As medições horárias serviram à verificação. Os eventos já haviam sido examinados. O teste não comprova ganho em dias novos.

## Como o sinal é calculado

1. O laboratório reutiliza o mesmo trio de campos do [ensaio imediato](nowcast.py), sem consultas adicionais. Aceita a taxa do GOES em mm/h apenas com a máscara de qualidade válida. O quadro mais recente precisa ter terminado até a decisão, há no máximo 20 minutos. O [radar quantitativo](RADAR_BR.md) exige fonte local habilitada, recebimento até a decisão, unidade em mm/h, grade compatível e arquivos verificados. Imagens coloridas e refletividade em dBZ ficam de fora.
2. A [advecção](ADVECCAO.md) estima o deslocamento com dois quadros e o valida no terceiro. Usamos o volume projetado pelo radar e, na ausência dele, pelo GOES. Para a segunda hora subtraímos o volume projetado até 60 minutos do volume até 120 minutos **da mesma fonte e emissão**, somente se as duas integrais forem válidas. Nenhuma leitura da primeira hora participa da previsão da segunda.
3. Se não houver movimento validado para a janela, usamos a mediana das três taxas recentes no centro do radar ou, em seguida, do GOES. A mediana reduz a influência de um pico isolado, mas também pode atrasar a identificação de chuva em formação. Exigimos as três leituras e um centro recente válido. Uma janela pode ter advecção e a outra depender da mediana.
4. Em Blumenau, o acumulado dos últimos 15 minutos, registrado e recebido até a decisão, pode contribuir se tiver no máximo 15 minutos de idade. Multiplicamos o valor por quatro para simular sua persistência por uma hora. Com imagem disponível, usamos a média simples das duas estimativas. Sem imagem, fica apenas o pluviômetro. Sem nenhuma estimativa, a previsão fica ausente.
5. A estimativa de pelo menos 6 mm ativa o sinal. Na primeira hora, testamos também sinal a partir de 3 mm se houver pelo menos um flash a até 20 km. O [GLM](LIGHTNING.md) exige 30 arquivos em dez minutos, boletim completo anterior à decisão e idade de até 15 minutos. Um flash sozinho nunca gera aviso. O limiar de 3 mm é uma hipótese de detecção. A verificação sempre exige 6 mm medidos.

## Verificação de novas emissões

O instante de referência é `start` do ensaio imediato. Em cada nova emissão, `short_storm.rows[ponto]["1"]` e `["2"]` contêm a estimativa, o método e o sinal binário antes do fechamento. A assinatura do registro cobre esses campos. Emissões antigas sem essa versão ficam fora do placar. O [JSON dos últimos sete dias](https://github.com/antrologos/tempo-no-caminho/blob/lab-imediato/reports/nowcast.json) separa `short_storm.scores.national` e `short_storm.scores.blumenau`.

No painel nacional só entram janelas iniciadas em hora cheia. Usamos o acumulado de 60 minutos encerrado no fim de cada janela. Em Blumenau, aceitamos o acumulado municipal correspondente ou intervalos completos e disjuntos que o compõem. Uma segunda hora completa pode ser verificada mesmo se faltar a primeira. Falhas de medição nunca viram zero.

O placar mostra oportunidades encerradas, previsões disponíveis, medições e pares. Cada comparação exige o mesmo ponto e hora para os dois sinais. A referência `persistence` mantém a taxa recente do pluviômetro, do GOES ou do radar, nessa ordem. As comparações `without_motion`, `without_glm` e `without_radar` retiram separadamente o componente disponível. Veja `rescued`, `lost`, `avoided_false` e `added_false` para distinguir mudanças opostas que se compensam no total. As janelas se sobrepõem e sensores próximos podem registrar uma mesma tempestade.

## Reprodução

Use Python com as dependências de [requirements.txt](requirements.txt). Na raiz do projeto, prepare `DATABASE` com o ramo de dados no corte acima e `ARCHIVE` com as 25 pastas do acervo Enterprise. O nome de cada pasta é a decisão UTC, por exemplo `20261219T1554`. Cada uma deve conter `enterprise.xml` e os três NetCDF originais. O catálogo permite verificar o instante de publicação além da criação. Os comandos abaixo trabalham inteiramente em disco.

```sh
python3 -m unittest lab.test_short_storm lab.test_short_storm_reference lab.test_nowcast
python3 -m lab.short_storm_replay --data "$DATABASE/data" --archive "$ARCHIVE" --output /tmp/forte-2h.json
cmp lab/short_storm_results.json /tmp/forte-2h.json
```

Sem a cópia local, o [procedimento de captura](BALANCO.md) de `lab.goes_check` baixa os catálogos e os 75 quadros, cerca de 131 MiB. A NOAA pode rever os arquivos ou seus catálogos. O campo `archive_sha256` permite conferir se os bytes coincidem com os usados na reconstituição. O acesso às imagens públicas é independente da atualização dos aplicativos.
