package br.com.temponocaminho.auto;

import android.content.SharedPreferences;
import android.os.Handler;
import android.os.Looper;

import androidx.annotation.NonNull;
import androidx.car.app.CarContext;
import androidx.car.app.Screen;
import androidx.car.app.constraints.ConstraintManager;
import androidx.car.app.model.Action;
import androidx.car.app.model.Header;
import androidx.car.app.model.Pane;
import androidx.car.app.model.PaneTemplate;
import androidx.car.app.model.Row;
import androidx.car.app.model.Template;
import androidx.lifecycle.DefaultLifecycleObserver;
import androidx.lifecycle.LifecycleOwner;

/** Relógio e dados do plano salvo. Esta tela não acompanha a posição do carro. */
final class RouteScreen extends Screen implements DefaultLifecycleObserver,
        SharedPreferences.OnSharedPreferenceChangeListener {
    private final Handler timer = new Handler(Looper.getMainLooper());
    private final int offset;
    private final int page;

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
        invalidate();
    }

    @Override public void onStop(@NonNull LifecycleOwner owner) {
        RoutePlan.store(getCarContext()).unregisterOnSharedPreferenceChangeListener(this);
        timer.removeCallbacksAndMessages(null);
    }

    @Override public void onSharedPreferenceChanged(SharedPreferences prefs, String key) {
        if (key == null || key.equals(RoutePlan.KEY)) timer.post(this::invalidate);
    }

    @NonNull @Override public Template onGetTemplate() {
        timer.removeCallbacksAndMessages(null);
        CarContext context = getCarContext();
        RoutePlan plan = RoutePlan.current(context);
        long now = System.currentTimeMillis();
        Pane.Builder pane = new Pane.Builder();
        String title = "Plano fixo · sem GPS";
        if (plan == null || !plan.valid(now)) {
            pane.addRow(new Row.Builder().setTitle("Nenhum plano válido")
                    .setImage(CarIcons.status(context))
                    .addText("Com o carro parado, compartilhe a previsão pelo site no celular.").build());
        } else {
            title += " · consulta " + RoutePlan.local(plan.at, "HH:mm");
            int limit = context.getCarService(ConstraintManager.class)
                    .getContentLimit(ConstraintManager.CONTENT_LIMIT_TYPE_PANE);
            int count = Math.max(1, Math.min(3, limit));
            int next = plan.next(now);
            int first = Math.max(offset, next);
            int end = Math.min(plan.rows.size(), first + count);
            if (first >= end) {
                pane.addRow(new Row.Builder().setTitle("Plano alterado")
                        .addText("Volte para ver os próximos trechos.").build());
            }
            for (int i = first; i < end; i++) {
                RoutePlan.Point point = plan.rows.get(i);
                String hazards = point.hazards();
                String icon = hazards.isEmpty() && point.chance > 0 ? "chuva" : hazards;
                Row.Builder row = new Row.Builder().setTitle(point.title() + " · " + point.rain())
                        .setImage(CarIcons.weather(context, icon));
                if (!hazards.isEmpty()) row.addText(hazards);
                pane.addRow(row.build());
            }
            // A tela inicial mais quatro painéis atingem o limite de cinco etapas.
            if (end < plan.rows.size() && page < 4) {
                pane.addAction(new Action.Builder().setTitle("Próximos trechos")
                        .setOnClickListener(() -> getScreenManager().push(
                                new RouteScreen(context, end, page + 1))).build());
            }
            long refresh = plan.expiresAt;
            if (first < end) refresh = Math.min(refresh, plan.rows.get(first).time + 1);
            timer.postDelayed(this::invalidate, Math.max(1L, refresh - now));
        }
        Header header = new Header.Builder().setTitle(title).setStartHeaderAction(Action.BACK).build();
        return new PaneTemplate.Builder(pane.build()).setHeader(header).build();
    }
}
