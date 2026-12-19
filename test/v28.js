/* Verifica o alerta de saída, a nova rota e a retomada após atualizar o tempo
   com Google Routes e Weather simulados. Usa os limites reais do aplicativo. */
require('./desvio58').check(true).catch(e=>{ console.error(e);process.exitCode=1; });
