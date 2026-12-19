package br.com.temponocaminho.auto;

import android.content.SharedPreferences;
import android.os.Handler;
import android.os.Looper;

import androidx.annotation.NonNull;
import androidx.car.app.CarContext;
import androidx.car.app.Screen;
import androidx.car.app.model.Action;
import androidx.car.app.model.Header;
import androidx.car.app.model.Pane;
import androidx.car.app.model.PaneTemplate;
import androidx.car.app.model.Row;
import androidx.car.app.model.Template;
import androidx.lifecycle.DefaultLifecycleObserver;
import androidx.lifecycle.LifecycleOwner;

import java.util.List;

/** Relógio e dados do plano salvo. Esta tela não acompanha a posição do carro. */
final class RouteScreen extends Screen implements DefaultLifecycleObserver,
        SharedPreferences.OnSharedPreferenceChangeListener {
    private final Handler timer = new Handler(Looper.getMainLooper());
    private final int offset;
    private final int page;
    private int first = -1;
    private long shownAt;

    RouteScreen(CarContext context) {
        this(context, 0, 1);
    }

    private RouteScreen(CarContext context, int offset, int page) {
        super(context);
        this.offset = offset;
        this.page = page;
        getLifecycle().addObserver(this);
    }

    @Override public void onStart(@NonNull LifecycleOwner owner) {
        RoutePlan.store(getCarContext()).registerOnSharedPreferenceChangeListener(this);
        CarHost.redraw(this);
    }

    @Override public void onStop(@NonNull LifecycleOwner owner) {
        RoutePlan.store(getCarContext()).unregisterOnSharedPreferenceChangeListener(this);
        timer.removeCallbacksAndMessages(null);
    }

    @Override public void onSharedPreferenceChanged(SharedPreferences prefs, String key) {
        if (key == null || key.equals(RoutePlan.KEY) || key.equals(RoutePlan.REVISION)) {
            timer.post(() -> {
                if (first >= 0) CarHost.close(this);
                else CarHost.redraw(this);
            });
        }
    }

    @NonNull @Override public Template onGetTemplate() {
        timer.removeCallbacksAndMessages(null);
        CarContext context = getCarContext();
        RoutePlan plan = RoutePlan.current(context);
        long now = System.currentTimeMillis();
        Pane.Builder pane = new Pane.Builder();
        String title = "Viagem · sem GPS";
        if (plan == null || !plan.valid(now)) {
            pane.addRow(new Row.Builder().setTitle("Nenhum plano válido")
                    .setImage(CarIcons.status(context))
                    .addText("Com o carro parado, compartilhe a previsão pelo site no celular.").build());
        } else if (plan.away || plan.pending) {
            pane.addRow(new Row.Builder().setTitle("Previsão em pausa")
                    .addText(plan.away ? "Última posição fora da rota." : "Novo trajeto ainda sem previsão.")
                    .addText("Confira a situação no mapa da central.").build());
        } else {
            title += " · consulta " + RoutePlan.local(plan.at, "HH:mm");
            int count = Math.min(3, CarHost.paneLimit(context));
            // O host só considera a atualização do mesmo PaneTemplate se a quantidade
            // e os títulos das linhas não mudarem. Cada página fixa os seus pontos.
            if (first < 0 || plan.at != shownAt) {
                first = Math.max(offset, plan.next(now));
                shownAt = plan.at;
            }
            long refresh = plan.expiresAt;
            List<Integer> selected = plan.visibleIndices(first, count * (5 - page));
            if (selected.size() < plan.rows.size() - first) title += " · parcial";
            int end = Math.min(selected.size(), count);
            if (selected.isEmpty()) {
                pane.addRow(new Row.Builder().setTitle("Plano alterado")
                        .addText("Volte para ver os próximos trechos.").build());
            }
            for (int i = 0; i < end; i++) {
                RoutePlan.Point point = plan.rows.get(selected.get(i));
                if (point.time < now) {
                    pane.addRow(new Row.Builder().setTitle(point.title())
                            .setImage(CarIcons.status(context)).addText("Horário já passou").build());
                    continue;
                }
                refresh = Math.min(refresh, point.time + 1);
                String hazards = point.hazards();
                String icon = hazards.isEmpty() && point.chance > 0 ? "chuva" : hazards;
                Row.Builder row = new Row.Builder().setTitle(point.title()).addText(point.rain())
                        .setImage(CarIcons.weather(context, icon));
                if (!hazards.isEmpty()) row.addText(hazards);
                pane.addRow(row.build());
            }
            // A tela inicial mais quatro painéis atingem o limite de cinco etapas.
            if (end < selected.size() && page < 4) {
                int next = selected.get(end);
                pane.addAction(new Action.Builder().setTitle("Próximos trechos")
                        .setOnClickListener(() -> CarHost.open(this,
                                () -> new RouteScreen(context, next, page + 1))).build());
            }
            timer.postDelayed(() -> {
                if (RoutePlan.current(context) == null) CarHost.close(this);
                else CarHost.redraw(this);
            }, Math.max(1L, refresh - now));
        }
        Header header = new Header.Builder().setTitle(title).setStartHeaderAction(Action.BACK).build();
        return new PaneTemplate.Builder(pane.build()).setHeader(header).build();
    }
}
