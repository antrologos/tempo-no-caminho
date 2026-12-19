package br.com.temponocaminho.auto;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Typeface;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** Recebe somente o resumo textual. Nenhum dado recebido é salvo sem confirmação. */
public final class RouteActivity extends Activity {
    private static final int INK = 0xff151a20;
    private static final int BLUE = 0xff1a466e;
    private final Handler timer = new Handler(Looper.getMainLooper());
    private LinearLayout body;
    private RoutePlan incoming;
    private String notice = "";

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        Intent intent = getIntent();
        if (state != null && state.getBoolean("handled")) {
            forgetShare();
        } else if (Intent.ACTION_SEND.equals(intent.getAction())) {
            if ("text/plain".equals(intent.getType())) {
                try {
                    CharSequence raw = intent.getCharSequenceExtra(Intent.EXTRA_TEXT);
                    if (raw != null && raw.length() <= RoutePlan.MAX_LENGTH) {
                        incoming = RoutePlan.parse(raw.toString(), System.currentTimeMillis());
                    }
                } catch (RuntimeException invalidExtra) {
                    // Não reproduzir texto externo, dados anexos ou mensagens de erro.
                    incoming = null;
                }
            }
            if (incoming == null) {
                notice = "O resumo recebido é inválido ou já venceu. Faça uma nova consulta no site.";
                forgetShare();
            }
        }
    }

    @Override protected void onSaveInstanceState(Bundle state) {
        state.putBoolean("handled", incoming == null);
        super.onSaveInstanceState(state);
    }

    @Override protected void onResume() {
        super.onResume();
        render();
    }

    @Override protected void onPause() {
        timer.removeCallbacksAndMessages(null);
        super.onPause();
    }

    private void forgetShare() {
        incoming = null;
        setIntent(new Intent(this, RouteActivity.class));
    }

    private void render() {
        timer.removeCallbacksAndMessages(null);
        long now = System.currentTimeMillis();
        RoutePlan saved = RoutePlan.current(this);
        if (incoming != null && !incoming.valid(now)) {
            forgetShare();
            notice = "A previsão recebida venceu. Faça uma nova consulta no site.";
        }
        RoutePlan plan = incoming != null ? incoming : saved;
        ScrollView page = new ScrollView(this);
        page.setFitsSystemWindows(true);
        page.setBackgroundColor(0xfff6f7f9);
        body = new LinearLayout(this);
        body.setOrientation(LinearLayout.VERTICAL);
        body.setPadding(dp(24), dp(24), dp(24), dp(32));
        page.addView(body);
        setContentView(page);
        text(incoming == null ? "Previsão da viagem" : "Conferir antes de salvar", 26, true);
        if (!notice.isEmpty()) text(notice, 17, false);
        if (plan == null) {
            text("Nenhum plano válido neste aparelho.", 18, true);
            text("Consulte uma viagem no site Tempo no Caminho com os modelos abertos. "
                    + "Compartilhe o resumo com este aplicativo e confirme aqui antes de sair.", 17, false);
            button("Voltar", false, v -> finish());
            return;
        }
        text("Plano fixo, sem GPS, trânsito ou alertas. Os horários seguem o fuso deste aparelho.", 16, false);
        text("Consulta de " + RoutePlan.local(plan.at, "dd/MM HH:mm") + " · expira em "
                + RoutePlan.local(plan.expiresAt, "dd/MM HH:mm"), 17, true);
        if (incoming != null) {
            text("Salve somente se você reconhece esta viagem. O resumo contém horários, "
                    + "quilômetros, chance de chuva e riscos. Fica neste aparelho por até 3 horas."
                    + (saved == null ? "" : " O plano anterior será substituído."), 16, false);
        }
        for (int i = plan.next(now); i < plan.rows.size(); i++) {
            RoutePlan.Point point = plan.rows.get(i);
            text(point.title() + " · " + point.rain(), 17, true);
            if (point.risks != 0) text(point.hazards(), 16, false);
        }
        text("Dados meteorológicos do Open-Meteo. Síntese do Tempo no Caminho.", 14, false);
        if (incoming != null) {
            button(saved == null ? "Salvar neste aparelho" : "Substituir plano salvo", true, v -> {
                notice = plan.save(this) ? "Plano salvo para consulta no Android Auto."
                        : "O plano venceu antes da confirmação.";
                forgetShare();
                render();
            });
            button("Cancelar", false, v -> {
                forgetShare();
                finish();
            });
        } else {
            button("Excluir plano", false, v -> {
                RoutePlan.clear(this);
                notice = "Plano excluído.";
                render();
            });
            button("Voltar", true, v -> finish());
        }
        timer.postDelayed(this::render, Math.max(1L, plan.expiresAt - System.currentTimeMillis()));
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private void text(String value, int size, boolean bold) {
        TextView field = new TextView(this);
        field.setText(value);
        field.setTextSize(size);
        field.setTextColor(bold ? BLUE : INK);
        if (bold) field.setTypeface(Typeface.DEFAULT_BOLD);
        field.setPadding(0, dp(bold ? 14 : 6), 0, dp(6));
        body.addView(field);
    }

    private void button(String label, boolean primary, View.OnClickListener listener) {
        Button button = new Button(this);
        button.setText(label);
        button.setAllCaps(false);
        button.setTextSize(17);
        button.setMinHeight(dp(52));
        button.setBackgroundColor(primary ? BLUE : 0xffe3ecf4);
        button.setTextColor(primary ? 0xffffffff : BLUE);
        button.setOnClickListener(listener);
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        params.topMargin = dp(16);
        body.addView(button, params);
    }
}
