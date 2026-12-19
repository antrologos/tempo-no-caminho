package br.com.temponocaminho.auto;

import android.Manifest;
import android.annotation.SuppressLint;
import android.content.Context;
import android.content.pm.PackageManager;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;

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

import java.io.IOException;
import java.time.Instant;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static br.com.temponocaminho.auto.ForecastPolicy.MIN;
import static br.com.temponocaminho.auto.ForecastPolicy.HOUR;

/** O telefone autoriza uma sessão. Só esta tela visível solicita as coordenadas. */
final class WeatherScreen extends Screen implements DefaultLifecycleObserver, LocationListener {
    private static final String[] TITLES = {"Hora atual", "Próxima hora", "Hora seguinte"};
    private final Handler main = new Handler(Looper.getMainLooper());
    private final ExecutorService network = Executors.newSingleThreadExecutor();
    private final LocationManager manager;
    private final Runnable sessionChange = this::sessionChanged;
    private final Runnable timer = this::refresh;
    private boolean visible, listening, failed;
    private Location fix, origin;
    private Weather data;
    private Future<?> task;
    private long revision, nextRequest, fetchedElapsed;

    WeatherScreen(CarContext context) {
        super(context);
        manager = (LocationManager) context.getSystemService(Context.LOCATION_SERVICE);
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
        return visible && LocationSession.enabled() && LocationSession.permitted(getCarContext());
    }

    private void clear() {
        main.removeCallbacks(timer);
        revision++;
        if (task != null) task.cancel(true);
        task = null;
        if (manager != null && listening) {
            try { manager.removeUpdates(this); } catch (SecurityException ignored) { }
        }
        listening = failed = false;
        nextRequest = 0;
        fix = origin = null;
        data = null;
    }

    private void sessionChanged() {
        clear();
        refresh();
    }

    @SuppressLint("MissingPermission") // FGS iniciado pelo usuário e verificação antes da assinatura
    private void subscribe() {
        if (manager == null || !authorized()) return;
        for (String provider : new String[]{LocationManager.GPS_PROVIDER, LocationManager.NETWORK_PROVIDER}) {
            if (LocationManager.GPS_PROVIDER.equals(provider) &&
                    getCarContext().checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)
                            != PackageManager.PERMISSION_GRANTED) continue;
            try {
                if (!manager.isProviderEnabled(provider)) continue;
                manager.requestLocationUpdates(provider, 15_000, 0, this, Looper.getMainLooper());
                listening = true;
            } catch (SecurityException | IllegalArgumentException ignored) {
                // O outro provedor pode existir e ter permissão.
            }
        }
    }

    private boolean valid(Location p) {
        return p != null && p.hasAccuracy() && ForecastPolicy.validFix(
                SystemClock.elapsedRealtime() - p.getElapsedRealtimeNanos() / 1_000_000,
                p.getAccuracy(), p.getLatitude(), p.getLongitude());
    }

    @Override public void onLocationChanged(Location location) {
        if (!authorized() || !valid(location)) return;
        if (fix != null && location.getElapsedRealtimeNanos() <= fix.getElapsedRealtimeNanos()) return;
        fix = new Location(location);
        refresh();
    }

    @Override public void onProviderDisabled(String provider) {
        if (visible) sessionChanged();
    }
    @Override public void onProviderEnabled(String provider) { if (visible) refresh(); }
    @Override public void onStatusChanged(String provider, int status, Bundle extras) { }

    private boolean usable(long now) {
        return authorized() && valid(fix) && data != null && origin != null
                && ForecastPolicy.usable(now - data.fetchedAt,
                SystemClock.elapsedRealtime() - fetchedElapsed, fix.distanceTo(origin));
    }

    private void refresh() {
        main.removeCallbacks(timer);
        if (!visible) return;
        if (!authorized()) {
            clear();
        } else {
            if (!listening) subscribe();
            long now = System.currentTimeMillis();
            long elapsed = SystemClock.elapsedRealtime();
            if (valid(fix) && task == null && elapsed >= nextRequest &&
                    (!usable(now) || ForecastPolicy.needsUpdate(now, data.fetchedAt, fix.distanceTo(origin)))) {
                fetch(new Location(fix));
            }
        }
        invalidate();
        main.postDelayed(timer, 15_000);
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
        if (!listening) return "Localização indisponível. Confira o celular estacionado.";
        if (!valid(fix)) return "Aguardando posição recente do celular.";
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
        DateTimeFormatter clock = DateTimeFormatter.ofPattern("HH:mm", Locale.ROOT)
                .withZone(ZoneId.systemDefault());
        Pane.Builder pane = new Pane.Builder();
        // Quantidade e títulos fixos: mudar hora, posição ou estado é um refresh do PaneTemplate.
        pane.addRow(new Row.Builder().setTitle("Clima local")
                .setImage(CarIcons.status(car)).addText(status(now))
                .addText("Open-Meteo · horário do celular").build());
        for (int i = 0; i < TITLES.length; i++) {
            long start = ForecastPolicy.start(now, i);
            Weather.Hour hour = ForecastPolicy.find(shown, start);
            String interval = clock.format(Instant.ofEpochMilli(start)) + "–"
                    + clock.format(Instant.ofEpochMilli(start + HOUR));
            String summary = hour == null ? "Sem previsão" : hour.headline;
            Row.Builder row = new Row.Builder().setTitle(TITLES[i])
                    .setImage(CarIcons.weather(car, summary)).addText(interval + " · " + summary);
            if (hour != null) row.addText(hour.details);
            pane.addRow(row.build());
        }
        if (RoutePlan.current(car) != null) {
            pane.addAction(new Action.Builder().setTitle("Viagem").setOnClickListener(
                    () -> getScreenManager().push(new RouteScreen(car))).build());
        }
        return new PaneTemplate.Builder(pane.build())
                .setHeader(new Header.Builder().setTitle("Tempo no Caminho")
                        .setStartHeaderAction(Action.APP_ICON).build()).build();
    }
}
