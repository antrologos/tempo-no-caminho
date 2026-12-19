package br.com.temponocaminho.auto;

import android.location.Location;
import java.util.List;

/** Evidência do GPS para o mapa meteorológico. Todos os tempos são monotônicos. */
final class Deviation {
    enum State { ON, SUSPECT, OFF, UNKNOWN }

    private static final long MAX_AGE = 10_000L;
    private static final long MIN_INTERVAL = 10_000L;
    private static final double PER_DEG = Math.PI * 6_371_008.8 / 180;
    private List<int[]> route;
    private Reading last, peak, first;
    private State state = State.UNKNOWN;
    private boolean reversing;
    private int observations, failures;
    private long nextAttempt;

    void reset() {
        route = null;
        last = peak = first = null;
        observations = failures = 0;
        state = State.UNKNOWN;
        // Nem a troca de plano nem uma interrupção de GPS eliminam o intervalo.
    }

    State update(List<int[]> path, Location fix, long elapsedMs) {
        if (fix == null || !fix.hasAccuracy()) {
            reset();
            return state;
        }
        return sample(path, fix.getLatitude(), fix.getLongitude(), fix.getAccuracy(),
                fix.hasSpeed() ? fix.getSpeed() : Double.NaN,
                fix.hasBearing() ? fix.getBearing() : Double.NaN,
                fix.getElapsedRealtimeNanos() / 1_000_000L, elapsedMs);
    }

    boolean tryStart(long elapsedMs) {
        if (state != State.OFF || last == null || elapsedMs < nextAttempt
                || elapsedMs < last.time || elapsedMs - last.time >= MAX_AGE) return false;
        nextAttempt = elapsedMs + MIN_INTERVAL;
        return true;
    }

    void failed(long elapsedMs) {
        long delay = Math.min(60_000L, 5_000L << failures);
        failures = Math.min(4, failures + 1);
        nextAttempt = Math.max(nextAttempt, elapsedMs + delay);
    }

    // O chamador verifica também a idade da posição e se a consulta ainda é válida.
    static boolean matches(List<int[]> path, Location fix) {
        return fix != null && fix.hasAccuracy()
                && matches(path, fix.getLatitude(), fix.getLongitude(), fix.getAccuracy());
    }

    static boolean matches(List<int[]> path, double lat, double lon, double accuracy) {
        Reading point = project(path, lat, lon, accuracy, 0);
        return point != null && point.off < Math.max(50, 2 * accuracy);
    }

    State sample(List<int[]> path, double lat, double lon, double accuracy, double speed,
                 double bearing, long time, long now) {
        if (route != path) reset();
        if (last != null && now - last.time >= MAX_AGE) reset();
        if (last != null && time <= last.time) return state;
        Reading point = project(path, lat, lon, accuracy, time);
        if (point == null || time < 0 || time > now || now - time >= MAX_AGE) {
            reset();
            return state;
        }
        route = path;
        Reading prev = last;
        last = point;
        // Um salto incompatível com uma viagem rodoviária não confirma saída nem retorno.
        if (prev != null && point.gap(prev) > (time-prev.time)*.08 + accuracy + prev.accuracy + 10) {
            reset();
            return state;
        }
        double uncertainty = Math.max(8, accuracy);
        double enter = Math.max(50, uncertainty * 2);
        double leave = Math.max(28, Math.min(65, uncertainty * 1.25));
        boolean lateral = point.off >= enter || (first != null && !reversing && point.off > leave);
        double retreat = peak == null ? 0 : peak.along - point.along;
        boolean reverse = !lateral && retreat > Math.max(40, uncertainty * 2)
                && peak.gap(point) > Math.max(30, uncertainty * 1.5);

        if (!lateral && !reverse) {
            if (peak == null || first != null || point.along >= peak.along
                    || time - peak.time > 60_000) peak = point;
            first = null;
            failures = 0;
            return state = State.ON;
        }
        if (first == null || reverse != reversing) {
            reversing = reverse;
            first = point;
            observations = 1;
            return state = State.SUSPECT;
        }
        if (state == State.OFF || ++observations < 3) return state;
        Reading base = reverse ? peak : first;
        double distance = point.gap(base);
        boolean moving = !(Double.isFinite(speed) && speed < 1.2)
                && distance >= Math.max(30, 1.5 * Math.max(accuracy, base.accuracy));
        if (reverse) {
            if (moving && retreat >= 110 && distance >= 70 && point.along < prev.along) {
                state = State.OFF;
            }
        } else {
            double angle = bearing >= 0 && bearing < 360 && speed >= 2
                    ? Math.abs(wrap(bearing - point.heading)) : 0;
            boolean departing = point.off - first.off >= 25 || (angle >= 35 && angle <= 145);
            double threshold = Math.max(departing ? 100 : 160, uncertainty * 3);
            // Ao reabrir longe da rota, o destino pode ter sido consultado antes da partida.
            // Permanecer em um posto próximo ou repetir uma única leitura não é suficiente.
            boolean farStart = peak == null && first.off >= 300 && point.off >= 300
                    && accuracy <= 35 && time-first.time >= 6000 && distance < 35;
            // Uma via paralela pode continuar indefinidamente abaixo do limiar
            // normal. Exigir deslocamento real e precisão nas duas pontas.
            boolean parallel = accuracy <= 25 && first.accuracy <= 25 && distance >= 200
                    && point.off >= Math.max(60, uncertainty * 3);
            if (farStart || (moving && (point.off >= threshold || parallel)
                    && point.off >= prev.off-uncertainty)) {
                state = State.OFF;
            }
        }
        return state;
    }

    private static final class Reading {
        final double lat, lon, accuracy;
        final long time;
        double along, heading, off = Double.POSITIVE_INFINITY;

        Reading(double lat, double lon, double accuracy, long time) {
            this.lat = lat;
            this.lon = lon;
            this.accuracy = accuracy;
            this.time = time;
        }

        double gap(Reading other) {
            return PER_DEG * Math.hypot(lat-other.lat,
                    wrap(lon-other.lon)*Math.cos(Math.toRadians(lat)));
        }
    }

    private static double wrap(double delta) {
        return delta - 360 * Math.floor((delta+180) / 360);
    }

    /** A linha compartilhada tem no máximo 420 amostras. Um segmento simplificado de
     * comprimento L na estrada e corda C pode esconder uma curva de até
     * sqrt(L² - C²)/2 de afastamento lateral. A margem evita confundir a curva com
     * uma saída. O avanço continua em metros da estrada, não da corda no mapa. */
    private static Reading project(List<int[]> path, double lat, double lon, double accuracy, long time) {
        if (path == null || path.size() < 2 || !(accuracy >= 0 && accuracy <= 65)
                || !(lat >= -90 && lat <= 90 && lon >= -180 && lon <= 180)) return null;
        Reading point = new Reading(lat, lon, accuracy, time);
        double east = PER_DEG * Math.cos(Math.toRadians(lat));
        double best = Double.POSITIVE_INFINITY;
        for (int i = 1; i < path.size(); i++) {
            int[] a = path.get(i-1), b = path.get(i);
            double dx = wrap((b[1]-a[1])/1e5), dy = (b[0]-a[0])/1e5 * PER_DEG;
            double x = (wrap(a[1]/1e5 + dx/2 - lon) - dx/2) * east;
            dx *= east;
            double y = (a[0]/1e5-lat)*PER_DEG;
            double squared = dx*dx + dy*dy;
            double f = squared == 0 ? 0 : Math.max(0, Math.min(1, -(x*dx+y*dy)/squared));
            double distance = Math.hypot(x+dx*f, y+dy*f);
            double length = b[2] - a[2];
            // Arredondamento E5 e distâncias cumulativas em metros inteiros.
            double tolerance = .5 * Math.sqrt(Math.max(0, (length+2)*(length+2)-squared));
            point.off = Math.min(point.off, Math.max(0, distance - tolerance));
            if (distance < best) {
                best = distance;
                point.along = a[2] + f*length;
                point.heading = Math.toDegrees(Math.atan2(dx, dy));
            }
        }
        return point;
    }
}
