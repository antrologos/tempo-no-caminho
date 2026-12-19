package br.com.temponocaminho.auto;

import android.Manifest;
import android.annotation.SuppressLint;
import android.content.Context;
import android.content.pm.PackageManager;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.os.Bundle;
import android.os.Looper;
import android.os.SystemClock;
import java.util.function.Predicate;

/** Uma assinatura por tela. O serviço precisa já ter sido autorizado no telefone. */
final class CarPosition implements LocationListener {
    private final Context context;
    private final LocationManager manager;
    private final Runnable changed;
    private final long interval;
    private Location fix;
    private final Providers providers = new Providers();

    /** Se a rede foi ativada primeiro, uma atualização ainda deve tentar assinar o GPS. */
    static final class Providers {
        private boolean gps, network;
        boolean listening() { return gps || network; }
        void clear() { gps = network = false; }

        void connect(boolean precise, Predicate<String> subscribe) {
            if (precise && !gps) gps = attempt(subscribe, LocationManager.GPS_PROVIDER);
            if (!network) network = attempt(subscribe, LocationManager.NETWORK_PROVIDER);
        }

        private static boolean attempt(Predicate<String> subscribe, String provider) {
            try {
                return subscribe.test(provider);
            } catch (SecurityException | IllegalArgumentException | IllegalStateException unavailable) {
                return false; // O outro provedor pode continuar disponível.
            }
        }
    }

    CarPosition(Context context, Runnable changed) {
        this(context, changed, 15_000);
    }

    CarPosition(Context context, Runnable changed, long interval) {
        this.interval = interval;
        this.context = context;
        this.changed = changed;
        manager = (LocationManager) context.getSystemService(Context.LOCATION_SERVICE);
    }

    boolean authorized() {
        return LocationSession.enabled() && LocationSession.permitted(context);
    }

    boolean listening() { return providers.listening(); }

    @SuppressLint("MissingPermission") // Verificação antes da assinatura, após ativar o serviço.
    void start() {
        if (!authorized()) {
            stop();
            return;
        }
        if (manager == null) return;
        boolean precise = context.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)
                == PackageManager.PERMISSION_GRANTED;
        if (!precise && providers.gps) stop();
        providers.connect(precise, provider -> {
            if (!manager.isProviderEnabled(provider)) return false;
            manager.requestLocationUpdates(provider, interval, 0, this, Looper.getMainLooper());
            return true;
        });
    }

    void stop() {
        if (manager != null && listening()) {
            try { manager.removeUpdates(this); }
            catch (SecurityException | IllegalArgumentException | IllegalStateException ignored) { }
        }
        providers.clear();
        fix = null;
    }

    private boolean valid(Location p) {
        return p != null && p.hasAccuracy() && ForecastPolicy.validFix(
                SystemClock.elapsedRealtime() - p.getElapsedRealtimeNanos() / 1_000_000,
                p.getAccuracy(), p.getLatitude(), p.getLongitude());
    }

    Location current() { return current(2 * ForecastPolicy.MIN); }

    Location current(long limit) {
        if (!listening() || !authorized() || !valid(fix)) return null;
        long age = SystemClock.elapsedRealtime() - fix.getElapsedRealtimeNanos() / 1_000_000;
        return age < limit ? new Location(fix) : null;
    }

    long checkAfter(long interval) { return checkAfter(interval, 2 * ForecastPolicy.MIN); }
    long checkAfter(long interval,long limit) {
        if (fix == null) return interval;
        long age = SystemClock.elapsedRealtime() - fix.getElapsedRealtimeNanos() / 1_000_000;
        return nextCheck(age, interval, limit);
    }

    static long nextCheck(long age, long interval, long limit) {
        return age >= limit ? interval : Math.min(limit - age, interval);
    }

    @Override public void onLocationChanged(Location location) {
        if (!listening() || !authorized() || !valid(location)) return;
        if (fix != null && location.getElapsedRealtimeNanos() <= fix.getElapsedRealtimeNanos()) return;
        // Uma posição de rede pouco precisa não substitui um GPS recente.
        if (valid(fix) && fix.getAccuracy() <= 100 && location.getAccuracy() > 100) return;
        if (fix != null && interval <= 1000 && fix.getAccuracy() <= 30
                && location.getAccuracy() > 30
                && location.getElapsedRealtimeNanos() - fix.getElapsedRealtimeNanos() < 3_000_000_000L) return;
        fix = new Location(location);
        changed.run();
    }

    @Override public void onProviderDisabled(String provider) {
        if (!listening()) return;
        stop();
        changed.run();
    }
    @Override public void onProviderEnabled(String provider) { if (listening()) changed.run(); }
    @Override public void onStatusChanged(String provider, int status, Bundle extras) { }
}
