package br.com.temponocaminho.auto;

import java.time.Instant;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Locale;

/** Intervalos UTC, com o relógio monotônico para a idade da localização e as tentativas. */
final class ForecastPolicy {
    static final long MIN = 60_000L;
    static final long HOUR = 60 * MIN;
    private ForecastPolicy() {}
    private static final DateTimeFormatter CLOCK = DateTimeFormatter.ofPattern("HH:mm", Locale.ROOT);
    private static final DateTimeFormatter OFFSET = DateTimeFormatter.ofPattern("HH:mm 'UTC'xxx", Locale.ROOT);

    static String interval(long start, ZoneId zone) {
        ZonedDateTime a = Instant.ofEpochMilli(start).atZone(zone), b = a.plusHours(1);
        if (!a.getOffset().equals(b.getOffset())) {
            // Uma hora real pode começar e terminar com os mesmos dígitos no relógio.
            return OFFSET.format(a) + "–" + OFFSET.format(b);
        }
        return CLOCK.format(a) + "–" + CLOCK.format(b);
    }

    static boolean validFix(long age, float accuracy, double lat, double lon) {
        return age >= 0 && age < 2 * MIN && accuracy >= 0 && accuracy <= 5000
                && lat >= -90 && lat <= 90 && lon >= -180 && lon <= 180;
    }

    static boolean usable(long age, long elapsedAge, float distance) {
        return age >= 0 && age < 30 * MIN && elapsedAge >= 0 && elapsedAge < 30 * MIN
                && Math.abs(age - elapsedAge) < MIN && distance >= 0 && distance < 10000;
    }

    static boolean needsUpdate(long now, long fetchedAt, float metres) {
        return now < fetchedAt || now - fetchedAt >= 15 * MIN || metres >= 5000
                || now / HOUR != fetchedAt / HOUR;
    }

    static long start(long now, int slot) {
        return (now / HOUR + slot) * HOUR;
    }

    static Weather.Hour find(Weather data, long start) {
        if (data != null) {
            for (Weather.Hour hour : data.hours) if (hour.startMs == start) return hour;
        }
        return null;
    }
}
