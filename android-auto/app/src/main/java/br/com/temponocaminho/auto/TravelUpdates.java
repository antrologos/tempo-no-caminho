package br.com.temponocaminho.auto;

import android.Manifest;
import android.content.Context;
import android.content.pm.PackageManager;
import android.location.Location;
import android.os.Handler;
import android.os.SystemClock;

import java.io.IOException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.function.Supplier;

/** O mapa é o único consumidor. Decisões e gravações ocorrem na thread principal. */
final class TravelUpdates {
    static final long MAX_AGE = 10_000L;
    private final Context context;
    private final Handler main;
    private final Runnable changed;
    private final Supplier<Location> currentFix;
    private final Deviation detector = new Deviation();
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private RouteRefresh request;
    private Future<?> task;
    private boolean routing;
    private boolean failed, uncertain;
    private long tryWeatherAfter;
    private Deviation.State state = Deviation.State.UNKNOWN;
    private RoutePlan plan;

    TravelUpdates(Context context, Handler main, Supplier<Location> currentFix, Runnable changed) {
        this.context = context;
        this.main = main;
        this.currentFix = currentFix;
        this.changed = changed;
    }

    void stop() {
        cancel();
        detector.reset();
        plan = null;
        state = Deviation.State.UNKNOWN;
        failed = uncertain = false;
    }

    void close() {
        stop();
        worker.shutdownNow();
    }

    private void cancel() {
        if (request == null) return;
        task.cancel(true);
        request.cancel();
        request = null;
        task = null;
    }

    private boolean allowed() {
        return plan != null && plan.automatic && plan.valid(System.currentTimeMillis())
                && plan.currentRevision(RoutePlan.store(context))
                && context.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)
                    == PackageManager.PERMISSION_GRANTED;
    }

    boolean paused() {
        return uncertain || state == Deviation.State.OFF
                || plan != null && (plan.pending || plan.away);
    }

    String status() {
        if (plan == null) return "";
        if (state == Deviation.State.SUSPECT) return "Conferindo desvio · previsão em pausa";
        if (state == Deviation.State.UNKNOWN && (plan.automatic || plan.away))
            return "Aguardando GPS preciso para atualizar";
        if (plan.away) {
            if (!plan.automatic) return "Fora do plano fixo · previsão em pausa";
            if (!allowed()) return "Recálculo exige localização precisa";
            if (request != null) return "Recalculando até o destino…";
            return failed ? "Falha na rota · nova tentativa automática" : "Fora da rota · previsão em pausa";
        }
        if (request != null) return plan.pending ? "Rota refeita · buscando previsão…" : "Renovando a previsão…";
        if (failed) return plan.pending ? "Sem previsão · nova tentativa automática"
                : "Previsão anterior · nova tentativa automática";
        if (plan.pending) return "Rota refeita · sem previsão atual";
        if (plan.automatic && !allowed()) return "Recálculo exige localização precisa";
        return "";
    }

    void update(RoutePlan saved, Location fix) {
        if (saved != plan) {
            stop();
            plan = saved;
        }
        long now = SystemClock.elapsedRealtime();
        Deviation.State before = state;
        state = detector.update(plan.path, fix, now);
        if (state != before) failed = false;
        if (state == Deviation.State.SUSPECT) uncertain = true;
        else if (state != Deviation.State.UNKNOWN) uncertain = false;
        if (state == Deviation.State.ON || state == Deviation.State.OFF) {
            plan.suspendForecast(context, state == Deviation.State.OFF);
        }
        boolean off = state == Deviation.State.OFF;
        if (!allowed() || fix == null || (!off && state != Deviation.State.ON)) {
            cancel();
            return;
        }
        if (request != null && routing != off) cancel();
        if (request != null) return;
        if (off) {
            if (!detector.tryStart(now)) return;
        } else {
            if (!weatherDue(plan, System.currentTimeMillis()) || now < tryWeatherAfter) return;
            tryWeatherAfter = now + 10_000L;
        }
        start(fix, off);
    }

    static boolean weatherDue(RoutePlan plan, long now) {
        return plan.pending || now - plan.at >= 10 * ForecastPolicy.MIN;
    }

    private void start(Location fix, boolean newPath) {
        RoutePlan source = plan;
        int[] end = source.path.get(source.path.size()-1);
        double lat = fix.getLatitude(), lon = fix.getLongitude();
        RouteRefresh job = new RouteRefresh();
        request = job;
        routing = newPath;
        failed = false;
        task = worker.submit(() -> {
            RoutePlan next;
            try {
                long now = System.currentTimeMillis();
                next = newPath ? job.route(lat, lon, end[0]/1e5, end[1]/1e5, now)
                        : job.weather(source, now);
            } catch (IOException | RuntimeException error) {
                next = null;
            }
            RoutePlan result = next;
            main.post(() -> finish(job, source, result, newPath));
        });
    }

    private void finish(RouteRefresh job, RoutePlan source, RoutePlan result, boolean newPath) {
        if (request != job) return;
        request = null;
        task = null;
        Location fix = currentFix.get();
        long now = SystemClock.elapsedRealtime();
        // Não reutilizar uma consulta que perdeu posição, autorização ou plano,
        // nem uma rota pedida antes de a pessoa voltar ao trajeto anterior.
        if (plan == source && allowed() && fix != null &&
                detector.update(source.path, fix, now) ==
                        (newPath ? Deviation.State.OFF : Deviation.State.ON)) {
            boolean current = result != null && (!newPath || Deviation.matches(result.path, fix));
            failed = !current || !source.replace(context, result, newPath);
            if (failed) {
                if (newPath) detector.failed(now);
                else tryWeatherAfter = now + 30_000L;
            } else if (newPath) {
                // O mapa abre sem probabilidades antigas. A previsão é a
                // segunda etapa, repetível inclusive após reabrir a central.
                tryWeatherAfter = 0;
            }
        }
        changed.run();
    }
}
