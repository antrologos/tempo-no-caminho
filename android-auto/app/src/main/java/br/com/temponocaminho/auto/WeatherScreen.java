package br.com.temponocaminho.auto;

import android.location.Location;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;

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

import java.io.IOException;
import java.time.ZoneId;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static br.com.temponocaminho.auto.ForecastPolicy.MIN;

/** O telefone autoriza a sessão. Só esta tela visível consulta o Open-Meteo. */
final class WeatherScreen extends Screen implements DefaultLifecycleObserver {
    private static final String[] TITLES = {"Hora atual", "Próxima hora", "Hora seguinte"};
    private final Handler main = new Handler(Looper.getMainLooper());
    private final ExecutorService network = Executors.newSingleThreadExecutor();
    private final CarPosition position;
    private final Runnable sessionChange = this::sessionChanged;
    private final Runnable timer = this::refresh;
    private boolean visible, failed;
    private Location origin;
    private Weather data;
    private Future<?> task;
    private long revision, nextRequest, fetchedElapsed;

    WeatherScreen(CarContext context) {
        super(context);
        position = new CarPosition(context, this::refresh);
        getLifecycle().addObserver(this);
    }

    @Override public void onStart(LifecycleOwner owner) {
        visible = true;
        LocationSession.listen(sessionChange);
        LocationSession.screenVisible(true);
        sessionChanged();
    }

    @Override public void onStop(LifecycleOwner owner) {
        visible = false;
        LocationSession.remove(sessionChange);
        LocationSession.screenVisible(false);
        clear();
    }

    @Override public void onDestroy(LifecycleOwner owner) {
        network.shutdownNow();
    }

    private boolean authorized() {
        return visible && position.authorized();
    }

    private void clear() {
        main.removeCallbacks(timer);
        revision++;
        if (task != null) task.cancel(true);
        task = null;
        position.stop();
        failed = false;
        nextRequest = 0;
        origin = null;
        data = null;
    }

    private void sessionChanged() {
        clear();
        refresh();
    }

    private boolean usable(long now) {
        Location fix = position.current();
        return fix != null && data != null && origin != null
                && ForecastPolicy.usable(now - data.fetchedAt,
                SystemClock.elapsedRealtime() - fetchedElapsed, fix.distanceTo(origin));
    }

    private void refresh() {
        main.removeCallbacks(timer);
        if (!visible) return;
        if (!authorized()) {
            clear();
        } else {
            position.start();
            Location fix = position.current();
            long now = System.currentTimeMillis();
            long elapsed = SystemClock.elapsedRealtime();
            if (fix != null && task == null && elapsed >= nextRequest &&
                    (!usable(now) || ForecastPolicy.needsUpdate(now, data.fetchedAt, fix.distanceTo(origin)))) {
                fetch(new Location(fix));
            }
        }
        invalidate();
        long untilMinute = MIN - System.currentTimeMillis() % MIN;
        main.postDelayed(timer, position.checkAfter(Math.min(15_000, untilMinute)));
    }

    private void fetch(Location point) {
        long token = ++revision;
        nextRequest = SystemClock.elapsedRealtime() + MIN;
        task = network.submit(() -> {
            try {
                if (Thread.currentThread().isInterrupted()) return;
                Weather result = Weather.load(point.getLatitude(), point.getLongitude());
                main.post(() -> complete(token, point, result));
            } catch (IOException | RuntimeException e) {
                main.post(() -> complete(token, point, null));
            }
        });
    }

    private void complete(long token, Location point, Weather result) {
        if (token != revision || !visible) return;
        task = null;
        if (authorized()) {
            failed = result == null;
            if (failed) nextRequest = SystemClock.elapsedRealtime() + 2 * MIN;
            else {
                data = result;
                origin = point;
                fetchedElapsed = SystemClock.elapsedRealtime();
            }
        }
        refresh();
    }

    private String status(long now) {
        if (!authorized()) return "Ative no celular só com o carro estacionado.";
        if (!position.listening()) return "Sem localização. Confira o celular só com o carro parado.";
        if (position.current() == null) return "Aguardando posição recente do celular.";
        if (!usable(now)) {
            if (failed) return "Consulta falhou. Tentaremos de novo.";
            return task == null ? "Sem previsão recente para esta posição." : "Consultando previsão local…";
        }
        long age = (now - data.fetchedAt) / MIN;
        String stamp = age == 0 ? "agora" : "há " + age + " min";
        return (failed ? "Falha ao renovar · dados de " : "Consulta ") + stamp;
    }

    @Override public Template onGetTemplate() {
        CarContext car = getCarContext();
        long now = System.currentTimeMillis();
        Weather shown = usable(now) ? data : null;
        ZoneId zone = ZoneId.systemDefault();
        int limit = car.getCarService(ConstraintManager.class)
                .getContentLimit(ConstraintManager.CONTENT_LIMIT_TYPE_PANE);
        Pane.Builder pane = new Pane.Builder();
        // Quantidade e títulos fixos: mudar hora, posição ou estado é um refresh do PaneTemplate.
        if (limit > 1) {
            pane.addRow(new Row.Builder().setTitle("Clima local")
                    .setImage(CarIcons.status(car)).addText(status(now))
                    .addText("Open-Meteo · horário do celular").build());
        }
        int count = Math.max(1, Math.min(TITLES.length, limit - 1));
        for (int i = 0; i < count; i++) {
            long start = ForecastPolicy.start(now, i);
            Weather.Hour hour = ForecastPolicy.find(shown, start);
            String interval = ForecastPolicy.interval(start, zone);
            String summary = hour == null ? "Sem previsão" : hour.headline;
            Row.Builder row = new Row.Builder().setTitle(TITLES[i])
                    .setImage(CarIcons.weather(car, summary)).addText(interval + " · " + summary);
            if (limit <= 1) row.addText(status(now) + " · Open-Meteo");
            else if (hour != null) row.addText(hour.details);
            pane.addRow(row.build());
        }
        RoutePlan plan = RoutePlan.current(car);
        if (plan != null) {
            pane.addAction(new Action.Builder().setTitle("Viagem").setOnClickListener(
                    () -> getScreenManager().push(new RouteScreen(car))).build());
            if (!plan.path.isEmpty()) {
                pane.addAction(new Action.Builder().setTitle("Mapa").setOnClickListener(
                        () -> getScreenManager().push(new WeatherMapScreen(car))).build());
            }
        }
        return new PaneTemplate.Builder(pane.build())
                .setHeader(new Header.Builder().setTitle("Tempo no Caminho")
                        .setStartHeaderAction(Action.APP_ICON).build()).build();
    }
}
