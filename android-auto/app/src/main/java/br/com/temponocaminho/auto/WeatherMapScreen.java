package br.com.temponocaminho.auto;

import android.content.Context;
import android.content.SharedPreferences;
import android.location.Location;
import android.os.Handler;
import android.os.Looper;

import androidx.car.app.CarContext;
import androidx.car.app.HostException;
import androidx.car.app.Screen;
import androidx.car.app.model.Action;
import androidx.car.app.model.Header;
import androidx.car.app.model.Pane;
import androidx.car.app.model.PaneTemplate;
import androidx.car.app.model.Row;
import androidx.car.app.model.Template;
import androidx.car.app.navigation.model.MapWithContentTemplate;
import androidx.lifecycle.DefaultLifecycleObserver;
import androidx.lifecycle.LifecycleOwner;

/** Mapa meteorológico de um plano compartilhado. Só o mapa autorizado pode atualizar o plano. */
final class WeatherMapScreen extends Screen implements DefaultLifecycleObserver,
        SharedPreferences.OnSharedPreferenceChangeListener {
    private static final String CAMERA = "camera_carro";
    private final WeatherMap map;
    private final CarPosition position;
    private final SharedPreferences preferences;
    private final TravelUpdates updates;
    private String lastStatus;
    private int lastIndex;
    private boolean lastPerspective;
    private final Handler clock = new Handler(Looper.getMainLooper());
    private final Runnable timer = this::refresh;
    private boolean visible, carMode, mapError, tracking;
    private RoutePlan plan;

    WeatherMapScreen(CarContext car) {
        super(car);
        // A superfície pode sumir sem onStop. Não espere o próximo ponto do GPS.
        map = new WeatherMap(car, () -> {
            if (visible) clock.post(timer);
        });
        position = new CarPosition(car, timer, 1000);
        updates = new TravelUpdates(car, clock, this::usableFix, timer);
        preferences = car.getSharedPreferences("tnc_map_view", Context.MODE_PRIVATE);
        carMode = preferences.getBoolean(CAMERA, false);
        plan = RoutePlan.current(car);
        if (plan != null && plan.path.isEmpty()) plan = null;
        getLifecycle().addObserver(this);
    }

    @Override public void onStart(LifecycleOwner owner) {
        visible = true;
        lastStatus = null;
        LocationSession.listen(timer);
        RoutePlan.store(getCarContext()).registerOnSharedPreferenceChangeListener(this);
        mapError = false;
        try {
            map.start();
        } catch (HostException | SecurityException | IllegalStateException e) {
            mapError = true;
        }
        refresh();
    }

    @Override public void onStop(LifecycleOwner owner) {
        visible = false;
        clock.removeCallbacksAndMessages(null);
        RoutePlan.store(getCarContext()).unregisterOnSharedPreferenceChangeListener(this);
        LocationSession.remove(timer);
        track(false);
        plan = null;
        try {
            map.stop();
        } catch (HostException | IllegalStateException | SecurityException ignored) {
            // A central já pode ter encerrado a conexão.
        }
    }

    @Override public void onDestroy(LifecycleOwner owner) {
        updates.close();
    }

    private Location usableFix() {
        return visible && tracking && !mapError && map.hasSurface()
                ? position.current(TravelUpdates.MAX_AGE) : null;
    }

    @Override public void onSharedPreferenceChanged(SharedPreferences prefs, String key) {
        if (key == null || RoutePlan.KEY.equals(key) || RoutePlan.REVISION.equals(key)) clock.post(timer);
    }

    private void track(boolean enable) {
        if (enable != tracking) {
            tracking = enable;
            LocationSession.screenVisible(enable);
        }
        if (enable) position.start();
        else {
            position.stop();
            updates.stop();
        }
    }

    private void refresh() {
        clock.removeCallbacks(timer);
        if (!visible) return;
        long now = System.currentTimeMillis();
        // Manter o mesmo traçado entre leituras preserva o histórico do detector.
        if (plan == null || !plan.valid(now) || !plan.currentRevision(RoutePlan.store(getCarContext()))) {
            plan = RoutePlan.current(getCarContext());
            if (plan != null && plan.path.isEmpty()) plan = null;
            lastStatus = null;
        }
        track(plan != null && !mapError && map.hasSurface());
        Location fix = usableFix();
        if (tracking) updates.update(plan, fix);
        if (!mapError) map.update(plan, fix, carMode, updates.paused());
        if (!map.hasSurface() && tracking) track(false);
        int index = plan == null ? -1 : plan.next(now);
        String status = updates.status() + "|" + (fix == null) + "|" + map.hasSurface() + "|" + carMode;
        // Só a superfície precisa acompanhar cada ponto. O painel textual
        // muda quando há nova informação ou troca do modo de exibição.
        if (!status.equals(lastStatus) || index != lastIndex || lastPerspective != map.inPerspective()) {
            lastStatus = status;
            lastIndex = index;
            lastPerspective = map.inPerspective();
            CarHost.redraw(this);
        }
        if (plan == null) return;
        long next = plan.expiresAt;
        if (index < plan.rows.size()) next = Math.min(next, plan.rows.get(index).time + 1);
        long interval = tracking ? 2_000 : 3_000;
        clock.postDelayed(timer, Math.max(1, Math.min(
                position.checkAfter(interval, TravelUpdates.MAX_AGE), next - now)));
    }

    private void changeMode() {
        if (!visible) return;
        carMode = !carMode;
        preferences.edit().putBoolean(CAMERA, carMode).apply();
        refresh();
    }

    @Override public Template onGetTemplate() {
        CarContext car = getCarContext();
        long now = System.currentTimeMillis();
        boolean valid = plan != null && plan.valid(now);
        String view;
        if (!valid) view = "Plano removido ou vencido. Volte.";
        else if (mapError || !map.hasSurface()) view = "Mapa indisponível na central.";
        else if (!updates.status().isEmpty()) view = updates.status();
        else if (carMode && map.inPerspective()) view = "Carro · posição aproximada";
        else if (position.current(TravelUpdates.MAX_AGE) == null) view = "De cima · sem posição recente";
        else view = "De cima · caminho aproximado";

        Pane.Builder pane = new Pane.Builder();
        pane.addRow(new Row.Builder().setTitle("Mapa de chuva (%)").addText(view)
                .addText(valid && plan.automatic ? "Até o destino, sem paradas · Open-Meteo"
                        : "Plano fixo · sem recálculo automático").build());
        int limit = CarHost.paneLimit(car);
        if (limit > 1) {
            int index = valid && !plan.away && !plan.pending && !updates.paused() ? plan.next(now) : -1;
            RoutePlan.Point point = index >= 0 && index < plan.rows.size() ? plan.rows.get(index) : null;
            String hazards = point == null ? "" : point.hazards();
            Row.Builder row = new Row.Builder().setTitle("Próximo horário do plano")
                    .setImage(CarIcons.weather(car, hazards.isEmpty() && point != null && point.chance > 0
                            ? "chuva" : hazards))
                    .addText(point == null ? "Sem previsão" : point.title() + " · " + point.rain());
            if (!hazards.isEmpty()) row.addText(hazards);
            pane.addRow(row.build());
        }
        if (valid && !mapError) {
            pane.addAction(new Action.Builder().setTitle(carMode ? "De cima" : "Carro")
                    .setOnClickListener(this::changeMode).build());
        }
        Header header = new Header.Builder().setTitle("Tempo · mapa da viagem")
                .setStartHeaderAction(Action.BACK).build();
        return new MapWithContentTemplate.Builder().setContentTemplate(
                new PaneTemplate.Builder(pane.build()).setHeader(header).build()).build();
    }
}
