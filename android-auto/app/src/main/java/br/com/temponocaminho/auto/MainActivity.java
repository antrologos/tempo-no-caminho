package br.com.temponocaminho.auto;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationManager;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.graphics.Typeface;
import android.location.LocationManager;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.text.method.LinkMovementMethod;
import android.text.util.Linkify;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** A autorização não persiste entre sessões do serviço. */
public final class MainActivity extends Activity {
    private static final int REQUEST = 1;
    private TextView status;
    private Button activate;
    private LinearLayout body;
    private boolean startRequested;
    private final Runnable update = this::showState;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        ScrollView page = new ScrollView(this);
        page.setOnApplyWindowInsetsListener((view, insets) -> {
            view.setPadding(insets.getSystemWindowInsetLeft(), insets.getSystemWindowInsetTop(),
                    insets.getSystemWindowInsetRight(), insets.getSystemWindowInsetBottom());
            return insets;
        });
        body = new LinearLayout(this);
        body.setOrientation(LinearLayout.VERTICAL);
        int gap = dp(22);
        body.setPadding(gap, gap, gap, gap);
        page.addView(body);
        setContentView(page);
        text("Tempo no Caminho", 29, true);
        text("Android Auto · versão piloto", 17, true);
        text("Configure com o veículo estacionado. Ao dirigir, use apenas a central.", 17, false);
        status = text("", 17, true);
        status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        text("Ao ativar, o celular usa sua localização só no clima local e no mapa do plano "
                + "da central. O clima local envia ao Open-Meteo a posição arredondada a duas casas decimais. "
                + "O serviço recebe seu IP. Se você autorizou a atualização automática do plano, o mapa da central também pode enviar posição precisa e destino ao roteador e pontos aproximados da viagem ao Open-Meteo.", 16, false);
        activate = button("", v -> {
            if (LocationSession.enabled()) LocationSession.end();
            else ask();
        });
        button("Previsão da viagem", v -> startActivity(new Intent(this, RouteActivity.class)));
        text("Como funciona", 20, true);
        text("Abra o clima local ou o mapa no Android Auto em até 10 minutos. A leitura para ao sair dessas telas. "
                + "A sessão termina após 30 minutos fora delas ou 12 horas no total. "
                + "Para encerrar antes, use o botão acima ou a notificação.", 16, false);
        text("Até três horas de previsão valem para sua posição atual, no relógio do celular. "
                + "A fonte é o Open-Meteo em seleção automática. A previsão do site pode usar outras fontes, "
                + "inclusive o Google. Um traço indica dado ausente.", 16, false);
        text("Privacidade", 20, true);
        text("O clima local não grava seu histórico de posições e não usa a chave do site. "
                + "O plano compartilhado fica separado e pode ser apagado em Previsão da viagem. "
                + "Consulte também os alertas oficiais.", 16, false);
        TextView credit = text("Dados do Open-Meteo · CC BY 4.0\nhttps://open-meteo.com/\nhttps://open-meteo.com/en/terms", 15, false);
        Linkify.addLinks(credit, Linkify.WEB_URLS);
        credit.setMovementMethod(LinkMovementMethod.getInstance());
        button("Permissões do aplicativo", v -> {
            try {
                startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                        android.net.Uri.parse("package:" + getPackageName())));
            } catch (ActivityNotFoundException | SecurityException unavailable) {
                status.setText("Abra Configurações › Aplicativos › Tempo no Caminho › Permissões.");
            }
        });
    }

    private int dp(int v) { return Math.round(v * getResources().getDisplayMetrics().density); }

    private TextView text(String message, int size, boolean bold) {
        TextView view = new TextView(this);
        view.setText(message);
        view.setTextSize(size);
        view.setLineSpacing(0, 1.12f);
        view.setTextColor(Color.rgb(21, 26, 32));
        if (bold) view.setTypeface(Typeface.DEFAULT_BOLD);
        view.setPadding(0, dp(bold ? 12 : 5), 0, dp(10));
        body.addView(view);
        return view;
    }

    private Button button(String label, View.OnClickListener listener) {
        Button b = new Button(this);
        b.setText(label);
        b.setAllCaps(false);
        b.setTextSize(17);
        b.setTextColor(Color.WHITE);
        b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(26,70,110)));
        b.setMinHeight(dp(56));
        b.setOnClickListener(listener);
        body.addView(b, -1, -2);
        return b;
    }

    private void ask() {
        if (LocationSession.permitted(this)) {
            startSession();
        } else {
            String[] permissions = Build.VERSION.SDK_INT >= 33
                    ? new String[]{Manifest.permission.ACCESS_COARSE_LOCATION, Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.POST_NOTIFICATIONS}
                    : new String[]{Manifest.permission.ACCESS_COARSE_LOCATION, Manifest.permission.ACCESS_FINE_LOCATION};
            requestPermissions(permissions, REQUEST);
        }
    }

    @Override public void onRequestPermissionsResult(int code, String[] permissions, int[] results) {
        super.onRequestPermissionsResult(code, permissions, results);
        if (code != REQUEST) return;
        if (!LocationSession.permitted(this)) {
            status.setText("A localização foi negada. A previsão da viagem continua disponível.");
            return;
        }
        startRequested = true;
        if (hasWindowFocus()) startSession();
    }

    @Override public void onWindowFocusChanged(boolean focused) {
        super.onWindowFocusChanged(focused);
        if (focused && startRequested) startSession();
    }

    private void startSession() {
        startRequested = false;
        try {
            LocationManager lm = getSystemService(LocationManager.class);
            if (lm == null || (Build.VERSION.SDK_INT >= 28 && !lm.isLocationEnabled())) {
                status.setText("Ative a localização do aparelho e tente novamente.");
                return;
            }
            boolean precise = checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)
                    == PackageManager.PERMISSION_GRANTED;
            if (!lm.isProviderEnabled(LocationManager.NETWORK_PROVIDER)
                    && !(precise && lm.isProviderEnabled(LocationManager.GPS_PROVIDER))) {
                status.setText(precise ? "Nenhuma fonte de localização disponível no aparelho."
                        : "Localização aproximada indisponível. Confira a localização precisa nas permissões.");
                return;
            }
            startForegroundService(new Intent(this, LocationSession.class));
        } catch (SecurityException | IllegalStateException | IllegalArgumentException e) {
            status.setText("Não foi possível ativar. Confira a localização e as permissões.");
        }
    }

    private void showState() {
        boolean active = LocationSession.enabled();
        String state = active ? "Clima local ativado para esta viagem" : "Clima local desligado";
        if (!active && LocationSession.startupFailed()) {
            state = "O Android não iniciou a sessão. Confira as permissões e tente novamente.";
        } else if (active) {
            NotificationManager manager = getSystemService(NotificationManager.class);
            if (manager == null || !manager.areNotificationsEnabled()) {
                state += ". Notificações desativadas. Encerre pelo botão abaixo.";
            }
        }
        status.setText(state);
        activate.setText(active ? "Encerrar clima local" : "Ativar clima local");
    }

    @Override protected void onStart() {
        super.onStart();
        LocationSession.listen(update);
        showState();
    }

    @Override protected void onStop() {
        LocationSession.remove(update);
        super.onStop();
    }
}
