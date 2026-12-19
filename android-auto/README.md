# Tempo no Caminho para Android Auto

Piloto Android separado do [site](https://antrologos.github.io/tempo-no-caminho/). Ele usa os modelos de tela da categoria [Weather](https://developer.android.com/training/cars/apps/weather) do Android Auto. É uma extensão meteorológica para o Android do celular. Waze e Google Maps continuam responsáveis por instruções de direção. Não há integração direta com o itinerário ou com a conta desses aplicativos.

## O que funciona em cada tela

- **Celular com o site 5.7** — em **Iniciar acompanhamento**, use **Mapa** e escolha **De cima** ou **Carro**. O segundo modo inclina o mapa e usa a direção do deslocamento. Na ausência de rumo, usa a direção aproximada da estrada se estiver perto dela. A tela e o site precisam ficar ativos.
- **Clima local na central** — o piloto consulta a hora atual e as duas seguintes no Open-Meteo para a posição do aparelho. É uma fonte independente, que pode divergir da previsão do site. O aparelho precisa de internet e autorização para localização.
- **Viagem** — próximos horários de um resumo salvo no telefone. Pode ser consultado sem GPS. O plano mantém os horários previstos, mesmo se houver atraso. Ele expira três horas após a consulta ou na chegada planejada, o que vier antes.
- **Mapa** — aparece se o plano incluir o traçado. Mostra um esquema meteorológico do caminho com probabilidades de chuva do plano. A visão de cima mostra o conjunto. A visão Carro acompanha a posição em perspectiva. A central usa um desenho simplificado, sem ruas adjacentes. Não use o traçado para escolher curvas, faixas, acessos ou desvios. O GPS não recalcula os dados do plano.

## Como usar o piloto após a distribuição de teste

1. Com o veículo estacionado, instale pelo canal de testes do Google Play. O projeto ainda não está publicado na loja. Uma instalação do site ou um APK de depuração avulso não basta para disponibilizar o app na central.
2. No celular, abra o site. Para usar o plano, confirme uma viagem de carro com rota e previsão abertas e partida próxima. No resumo, expanda **Usar no carro**. A previsão do Google pode continuar sendo usada normalmente no site. Rotas Google, dados de previsão Google, dados de exemplo e previsões vencidas não são enviados para a central.
3. Se quiser o mapa, marque **Incluir o traçado no mapa da central**. Toque em **Compartilhar resumo com o piloto** e escolha somente **Tempo no Caminho** no menu do Android. Confira os dados e confirme o salvamento no aplicativo. O compartilhamento exige navegador compatível. Encerre o acompanhamento no site antes de compartilhar.
4. Para ter posição e clima local, abra o aplicativo Android no telefone, toque em **Ativar clima local** e permita localização e notificações. Para o mapa em perspectiva, use a localização precisa. Abra o painel local ou o mapa em até dez minutos. O plano sem GPS independe desse passo.
5. Conecte o telefone ao Android Auto. Abra **Tempo no Caminho** na grade. Use **Mapa** para alternar **Carro** e **De cima** ou **Viagem** para ver os horários. Para abrir outro app, use a [grade de apps ou os atalhos recentes](https://support.google.com/androidauto/answer/6348063?hl=pt-BR).
6. Para encerrar, use a notificação ou **Encerrar clima local** no telefone com o carro estacionado. A sessão termina após 30 minutos fora das telas de clima e mapa ou após 12 horas no total. Se a sessão terminar, estacione antes de reativar.

## Privacidade e limites

A leitura de localização só ocorre nas telas ativas do clima local e do mapa durante uma sessão autorizada. O painel de clima local envia latitude e longitude arredondadas a duas casas decimais ao [Open-Meteo](https://open-meteo.com/en/docs), que também recebe o IP. Usa seleção automática de modelos, sem a chave do site. A consulta busca renovar na virada da hora, após 15 minutos ou 5 km. A exibição depende da atualidade e da qualidade do GPS, da rede, da distância e da idade dos dados. No mapa, a visão em perspectiva requer uma leitura com menos de um minuto, precisão de até 100 m e posição a até 800 m da linha aproximada. Trechos longos e sinuosos podem cair fora dessa aproximação.

A versão 5.7 do site limita o envio quando há previsão de neve, gelo, chuva congelante, precipitação mista ou granizo. Esses fenômenos não cabem no formato atual do resumo. Os atalhos para o Waze e o Google Maps continuam disponíveis. Se já tiver enviado um plano antes de atualizar, confira a previsão atual no celular com o veículo parado.

O resumo contém até 12 registros com hora, quilômetro, probabilidade de chuva e alguns riscos. Pode omitir eventos intermediários. O formato TNC1 não leva coordenadas. O TNC2 adiciona até 420 pontos do trajeto aberto, inclusive partida e chegada, apenas se solicitado. Esse traçado pode revelar locais privados. O aplicativo escolhido na folha de compartilhamento recebe o texto completo. A importação valida a estrutura, sem autenticar a origem. Aceite somente viagens preparadas por você. O piloto guarda um plano local por vez, sem backup automático, e remove o registro na primeira leitura após o vencimento ou quando você o apaga. Não envia o traçado ao laboratório.

Fontes da viagem aberta conforme o [README principal](../README.md). Dados de previsão do [Open-Meteo](https://open-meteo.com/en/terms), CC BY 4.0, com horários, unidades e indicadores adaptados. Traçado derivado de [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL, via OSRM. Siga os alertas oficiais e a sinalização da estrada.

## Compilação e validação

Use JDK 17, plataforma Android 36 e o wrapper Gradle do projeto. No diretório android-auto, execute `./gradlew testDebugUnitTest assembleDebug`. O [workflow](https://github.com/antrologos/tempo-no-caminho/actions/workflows/android-auto.yml) gera um APK de depuração para desenvolvimento por 14 dias. A assinatura de depuração é temporária e pode mudar a cada compilação. Esse APK não é uma versão assinada para a loja.

Antes de distribuir, valide no [Desktop Head Unit](https://developer.android.com/training/cars/testing/dhu) com o telefone Android e Car App API 7 ou superior. Confira tela em modo diurno e noturno, botões rotativos e toque, limite de linhas, tela estreita, localização negada, posição velha, rede indisponível, plano expirado, encerramento pelo telefone e troca com outros aplicativos. Teste depois em veículo estacionado por uma [forma de distribuição aceita](https://developer.android.com/training/cars/testing#real-vehicles). O modo de fontes desconhecidas não libera os apps da Car App Library em centrais reais.

Para o canal interno, o titular da conta de desenvolvedor precisa definir o identificador definitivo e a assinatura, gerar um Android App Bundle de lançamento, informar a política de privacidade e o uso de localização, autorizar testadores e seguir os [requisitos de distribuição](https://developer.android.com/training/cars/distribute) e de [qualidade para carros](https://developer.android.com/docs/quality-guidelines/car-app-quality). O piloto não foi validado em central física. Não inclui Apple CarPlay ou app instalado diretamente no VW Play.
