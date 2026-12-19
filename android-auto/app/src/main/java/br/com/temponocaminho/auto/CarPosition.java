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

/** Uma assinatura por tela. O serviço precisa já ter sido autorizado no telefone. */
final class CarPosition implements LocationListener {
    private final Context context;
    private final LocationManager manager;
    private final Runnable changed;
    private Location fix;
    private boolean listening;

    CarPosition(Context context, Runnable changed) {
        this.context = context;
        this.changed = changed;
        manager = (LocationManager) context.getSystemService(Context.LOCATION_SERVICE);
    }

    boolean authorized() {
        return LocationSession.enabled() && LocationSession.permitted(context);
    }

    boolean listening() { return listening; }

    @SuppressLint("MissingPermission") // Verificação antes da assinatura, após ativar o serviço.
    void start() {
        if (!authorized()) {
            stop();
            return;
        }
        if (manager == null || listening) return;
        for (String provider : new String[]{LocationManager.GPS_PROVIDER, LocationManager.NETWORK_PROVIDER}) {
            if (LocationManager.GPS_PROVIDER.equals(provider) &&
                    context.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)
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

    void stop() {
        if (manager != null && listening) {
            try { manager.removeUpdates(this); } catch (SecurityException ignored) { }
        }
        listening = false;
        fix = null;
    }

    private boolean valid(Location p) {
        return p != null && p.hasAccuracy() && ForecastPolicy.validFix(
                SystemClock.elapsedRealtime() - p.getElapsedRealtimeNanos() / 1_000_000,
                p.getAccuracy(), p.getLatitude(), p.getLongitude());
    }

    Location current() { return listening && authorized() && valid(fix) ? new Location(fix) : null; }

    long checkAfter(long interval) {return checkAfter(interval,120000);}
    long checkAfter(long interval,long limit) {
        if (fix == null) return interval;
        long age = SystemClock.elapsedRealtime() - fix.getElapsedRealtimeNanos() / 1_000_000;
        long left = limit - age;
        return left <= 0 ? interval : Math.min(left, interval);
    }

    @Override public void onLocationChanged(Location location) {
        if (!listening || !authorized() || !valid(location)) return;
        if (fix != null && location.getElapsedRealtimeNanos() <= fix.getElapsedRealtimeNanos()) return;
        // Uma posição de rede pouco precisa não substitui um GPS recente.
        if (valid(fix) && fix.getAccuracy() <= 100 && location.getAccuracy() > 100) return;
        fix = new Location(location);
        changed.run();
    }

    @Override public void onProviderDisabled(String provider) {
        if (!listening) return;
        stop();
        changed.run();
    }
    @Override public void onProviderEnabled(String provider) { if (listening) changed.run(); }
    @Override public void onStatusChanged(String provider, int status, Bundle extras) { }
}
