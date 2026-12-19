package br.com.temponocaminho.auto;

import androidx.car.app.HostException;

import org.junit.Test;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

import static org.junit.Assert.*;

public class CarLifecycleTest {
    @Test public void waitingForProjectionCannotExtendAnExpiredSession() {
        LocationSession.Window window = new LocationSession.Window();
        long minute = ForecastPolicy.MIN;
        window.start(100, false);
        assertEquals(1, window.remaining(100 + 10 * minute - 1));
        window.change(100 + 10 * minute, true);
        assertEquals(0, window.remaining(100 + 10 * minute));
        window.change(100 + 60 * minute, true);
        assertEquals(0, window.remaining(100 + 60 * minute));
    }

    @Test public void swappingScreensAndSleepNeverExtendTheTwelveHourLimit() {
        LocationSession.Window window = new LocationSession.Window();
        long minute = ForecastPolicy.MIN;
        window.start(0, true);
        window.change(10 * minute, false);
        assertEquals(30 * minute, window.remaining(10 * minute));
        window.change(39 * minute, true);
        assertEquals(681 * minute, window.remaining(39 * minute));
        window.change(719 * minute, false);
        assertEquals(minute, window.remaining(719 * minute));
        window.change(730 * minute, true);
        assertEquals(0, window.remaining(730 * minute));
    }

    @Test public void disconnectedHostDoesNotKillTheNextUpdate() {
        CarHost.send(() -> { throw new HostException("central desconectada"); });
        CarHost.send(() -> { throw new SecurityException("sem autorização"); });
        int[] updates = {0};
        CarHost.send(() -> updates[0]++);
        assertEquals(1, updates[0]);
        assertEquals(4, CarHost.paneLimit(() -> { throw new HostException("central"); }));
        assertEquals(4, CarHost.paneLimit(() -> { throw new SecurityException(); }));
        assertEquals(1, CarHost.paneLimit(() -> 0));
        assertEquals(2, CarHost.paneLimit(() -> 2));
        assertThrows(IllegalArgumentException.class, () ->
                CarHost.send(() -> { throw new IllegalArgumentException("template inválido"); }));
    }

    @Test public void gpsCanRecoverWhileNetworkListenerIsStillActive() {
        CarPosition.Providers live = new CarPosition.Providers();
        List<String> calls = new ArrayList<>();
        live.connect(true, name -> {
            calls.add(name);
            return name.equals("network");
        });
        assertTrue(live.listening());
        live.connect(true, calls::add);
        live.connect(true, calls::add);
        assertEquals(Arrays.asList("gps", "network", "gps"), calls);
        live.clear();
        assertFalse(live.listening());
        live.connect(false, calls::add);
        assertEquals(Arrays.asList("gps", "network", "gps", "network"), calls);
    }

    @Test public void gpsDeniedOrMissingIsIndependentOfNetwork() {
        CarPosition.Providers live = new CarPosition.Providers();
        live.connect(true, name -> {
            if (name.equals("gps")) throw new SecurityException();
            throw new IllegalArgumentException("sem rede");
        });
        assertFalse(live.listening());
        live.connect(true, name -> {
            if (name.equals("gps")) throw new IllegalStateException();
            return true;
        });
        assertTrue(live.listening());
    }

    @Test public void mapExpiresInOneMinuteAndWeatherInTwo() {
        assertEquals(100, CarPosition.nextCheck(59_900, 15_000, 60_000));
        assertEquals(15_000, CarPosition.nextCheck(59_900, 15_000, 120_000));
        assertEquals(15_000, CarPosition.nextCheck(60_000, 15_000, 60_000));
        assertEquals(1, CarPosition.nextCheck(119_999, 15_000, 120_000));
    }
}
