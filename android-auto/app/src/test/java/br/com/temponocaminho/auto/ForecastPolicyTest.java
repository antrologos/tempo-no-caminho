package br.com.temponocaminho.auto;

import org.junit.Test;
import java.io.IOException;
import java.time.Instant;
import java.time.ZoneId;

import static br.com.temponocaminho.auto.ForecastPolicy.*;
import static org.junit.Assert.*;

public class ForecastPolicyTest {
    private static final long T = Instant.parse("2026-11-01T05:59:59Z").toEpochMilli();

    @Test public void locationRequiresKnownAccuracyAndRecentMonotonicTime() {
        assertTrue(validFix(2 * MIN - 1, 5000, -22.9, -43.2));
        assertFalse(validFix(2 * MIN, 5, -22.9, -43.2));
        assertFalse(validFix(-1, 1, 0, 0));
        assertFalse(validFix(100, 5001, 0, 0));
        assertFalse(validFix(100, Float.NaN, 0, 0));
        assertFalse(validFix(100, 2, Double.NaN, 0));
        assertFalse(validFix(100, 2, 0, 181));
    }

    @Test public void refreshOnMovementTimeOrUtcHourBoundary() {
        long base = start(T, 0);
        assertFalse(needsUpdate(base + 15*MIN-1, base, 4999));
        assertTrue(needsUpdate(base + 15*MIN, base, 0));
        assertTrue(needsUpdate(base + 2*MIN, base, 5000));
        assertTrue(needsUpdate(T + 1000, T, 0));
        assertTrue(needsUpdate(T - 1000, T, 0));
    }

    @Test public void oldForecastIsHiddenAfterClockJumpTimeoutOrTravel() {
        assertTrue(usable(29*MIN, 29*MIN, 9999));
        assertFalse(usable(30*MIN, 30*MIN, 100));
        assertFalse(usable(29*MIN+1, 30*MIN, 1));
        assertFalse(usable(12*MIN, 18*MIN, 10));
        assertFalse(usable(-1, 10, 0));
        assertFalse(usable(10, 10, 10000));
    }

    @Test public void repeatedLocalHourNeverReusesEarlierWeather() throws IOException {
        ZoneId zone = ZoneId.of("America/New_York");
        long first = start(T, 0), second = start(T, 1);
        assertEquals("01:00 UTC-04:00–01:00 UTC-05:00", interval(first, zone));
        assertEquals("01:00–02:00", interval(second, zone));
        assertEquals(Instant.ofEpochMilli(first).atZone(zone).toLocalTime(),
                Instant.ofEpochMilli(second).atZone(zone).toLocalTime());
        String json = "{\"hourly\":{\"time\":[" + first / 1000 + "," + second / 1000 + ","
                + (second + HOUR) / 1000 + "],\"temperature_2m\":[20,15,10]}}";
        Weather forecast = Weather.parse(json, T);
        assertTrue(find(forecast, first).headline.contains("20 °C"));
        assertTrue(find(forecast, second).headline.contains("15 °C"));
        assertNull(find(forecast, second + HOUR));
        assertNull(find(null, first));
    }
}
