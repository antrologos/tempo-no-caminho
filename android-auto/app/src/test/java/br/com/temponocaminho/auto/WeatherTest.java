package br.com.temponocaminho.auto;

import org.junit.Test;

import java.io.IOException;
import java.net.URL;
import java.util.List;

import static org.junit.Assert.*;

public class WeatherTest {
    private static final long HOUR = 3_600_000L;
    private static final long START = 1_797_678_000_000L;

    @Test public void onlyApproximateCoordinatesAreSentToOpenMeteo() throws Exception {
        URL url = Weather.endpoint(-23.55431, -46.62845);
        assertEquals("https", url.getProtocol());
        assertEquals("api.open-meteo.com", url.getHost());
        assertEquals("/v1/forecast", url.getPath());
        assertTrue(url.getQuery().startsWith("latitude=-23.55&longitude=-46.63&"));
        assertTrue(url.getQuery().contains("models=best_match"));
        assertTrue(url.getQuery().contains("timezone=UTC&timeformat=unixtime"));
        assertFalse(url.getQuery().contains("key"));
        assertThrows(IOException.class, () -> Weather.endpoint(Double.NaN, 10));
        assertThrows(IOException.class, () -> Weather.endpoint(10, -181));
        assertThrows(IOException.class, () -> Weather.endpoint(91, 0));
    }

    @Test public void readsHourlyInstantsAndAmountsAtDifferentIndices() throws Exception {
        // Exemplo do contrato de best_match para São Paulo. Sem chamadas à rede.
        String json = "{\"hourly_units\":{\"time\":\"unixtime\",\"temperature_2m\":\"°C\","
                + "\"wind_speed_10m\":\"km/h\",\"wind_gusts_10m\":\"km/h\",\"weather_code\":\"wmo code\","
                + "\"visibility\":\"m\",\"precipitation_probability\":\"%\",\"precipitation\":\"mm\"},"
                + "\"hourly\":{\"time\":[1797678000,1797681600,1797685200,1797688800,1797692400],"
                + "\"temperature_2m\":[22.6,24.6,25,26.8,28.1],\"wind_speed_10m\":[10.4,13.1,10.8,15.2,14.6],"
                + "\"wind_gusts_10m\":[24.5,32.8,32.8,38.2,41.8],\"weather_code\":[51,53,51,3,3],"
                + "\"visibility\":[4780,6320,20960,22080,32920],\"precipitation_probability\":[43,47,48,47,51],"
                + "\"precipitation\":[0.2,0.5,0.1,0,0]}}";
        long now = START + HOUR - 1;
        Weather result = Weather.parse(json, now);
        assertEquals(now, result.fetchedAt);
        assertEquals(3, result.hours.size());
        Weather.Hour first = result.hours.get(0);
        assertEquals(START, first.startMs);
        assertEquals("Garoa · 23 °C · Precip. 47% / 0,5 mm", first.headline);
        assertEquals("Vento 10 km/h · rajadas 33 km/h · vis. 4,8 km", first.details);
        assertEquals(START + 2 * HOUR, result.hours.get(2).startMs);
        assertThrows(UnsupportedOperationException.class, result.hours::clear);
        Weather.Hour next = Weather.parse(json, START + HOUR).hours.get(0);
        assertEquals(START + HOUR, next.startMs);
        assertEquals(result.hours.get(1).headline, next.headline);
    }

    @Test public void forecastCrossesMidnightWithoutReusingPreviousEvents() throws Exception {
        String json = "{\"hourly\":{\"time\":[82800,86400,90000,93600],"
                + "\"weather_code\":[48,99,97,75],\"visibility\":[400,50,21000,0],"
                + "\"wind_speed_10m\":[75,15,30,90],\"wind_gusts_10m\":[110,null,80,45]}}";
        List<Weather.Hour> hours = Weather.parse(json, 24 * HOUR - 1).hours;
        assertEquals(3, hours.size());
        assertTrue(hours.get(0).headline.contains("Neblina com gelo · Trovoada com granizo"));
        assertTrue(hours.get(0).details.contains("Vento 75 km/h · rajadas — · vis. 400 m"));
        assertEquals(24 * HOUR, hours.get(1).startMs);
        assertTrue(hours.get(1).headline.startsWith("Trovoada forte"));
        assertTrue(hours.get(1).details.contains("<100 m"));
        assertTrue(hours.get(2).headline.startsWith("Neve forte"));
        assertFalse(hours.get(2).headline.contains("Chuva"));
    }

    @Test public void doesNotShiftHoursOrFillGaps() throws Exception {
        String json = "{\"hourly\":{\"time\":[0,7200,10800,14400],"
                + "\"weather_code\":[1,45,67,97],\"precipitation\":[14,18,0.01,20]}}";
        Weather result = Weather.parse(json, 123);
        assertEquals(1, result.hours.size());
        Weather.Hour h = result.hours.get(0);
        assertEquals(2 * HOUR, h.startMs);
        assertTrue(h.headline.startsWith("Neblina · Chuva congelante"));
        assertTrue(h.headline.contains("<0,1 mm"));
        assertThrows(IOException.class, () -> Weather.parse(json, 5 * HOUR));
    }

    @Test public void invalidAmountsAndUnitsDoNotBecomeDryConditions() throws Exception {
        String json = "{\"hourly_units\":{\"wind_gusts_10m\":\"mph\",\"temperature_2m\":\"°F\"},"
                + "\"hourly\":{\"time\":[0,3600,7200],\"temperature_2m\":[70,50,32],"
                + "\"wind_speed_10m\":[-1,null,0],\"wind_gusts_10m\":[12,20,90],"
                + "\"visibility\":[-1,950,500],\"weather_code\":[95,56,0],"
                + "\"precipitation\":[8,null,0],\"precipitation_probability\":[90,101,0]}}";
        List<Weather.Hour> hours = Weather.parse(json, 0).hours;
        assertEquals("Garoa congelante · Precip. — / —", hours.get(0).headline);
        assertEquals("Vento — · rajadas — · vis. —", hours.get(0).details);
        assertEquals("Precip. 0% / 0,0 mm", hours.get(1).headline);
        assertTrue(hours.get(1).details.contains("950 m"));
    }

    @Test public void rejectsMissingOrAmbiguousData() {
        for (String bad : new String[]{null, "", "{}", "x", "{\"error\":true}",
                "{\"hourly\":{\"time\":[0,3600],\"precipitation\":[3,null]}}",
                "{\"hourly\":{\"time\":[0,3600],\"precipitation\":[0,\"0\"]}}",
                "{\"hourly\":{\"time\":[0,3600],\"wind_speed_10m\":[30]}}",
                "{\"hourly\":{\"time\":[0,3600,3600],\"precipitation\":[0,1,2]}}",
                "{\"hourly\":{\"time\":[100,3700],\"precipitation\":[0,9]}}"}) {
            assertThrows(IOException.class, () -> Weather.parse(bad, 0));
        }
    }
}
