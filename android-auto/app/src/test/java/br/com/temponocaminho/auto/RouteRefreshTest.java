package br.com.temponocaminho.auto;

import static org.junit.Assert.*;

import org.json.JSONArray;
import org.json.JSONObject;
import org.junit.Test;

import java.io.IOException;
import java.util.Arrays;
import java.util.Collections;

public class RouteRefreshTest {
    private static final long NOW = 1_800_000_000_000L; // hora cheia UTC
    private static final String RESPONSE = "{\"code\":\"Ok\",\"routes\":[{"
            + "\"distance\":22240,\"duration\":1200,\"geometry\":{\"type\":\"LineString\","
            + "\"coordinates\":[[0,0],[0.1,0],[0.2,0]]},\"legs\":[{\"annotation\":{"
            + "\"distance\":[11120,11120],\"duration\":[900,300]}}]}]}";

    private static RoutePlan route(String text) throws IOException {
        return RouteShape.parse(text, 0, 0, 0, 0.2, NOW);
    }

    @Test public void carEndpointUsesOnlyTwoCoordinatesAndRejectsInvalidGps() throws Exception {
        String url = RouteRefresh.routeUrl(-22.901234, -44.420007, -22, -44).toString();
        assertTrue(url.startsWith("https://routing.openstreetmap.de/routed-car/route/v1/driving/"
                + "-44.42001,-22.90123;-44.00000,-22.00000?"));
        assertTrue(url.contains("annotations=duration,distance"));
        assertThrows(IOException.class, () -> RouteRefresh.routeUrl(Double.NaN, 0, 0, 0));
        assertThrows(IOException.class, () -> RouteRefresh.routeUrl(0, 181, 0, 0));
        assertThrows(IOException.class, () -> RouteRefresh.routeUrl(0, 0, 91, 0));
    }

    @Test public void noNetworkAfterCancellationAndNoBurst() throws Exception {
        RouteRefresh refresh = new RouteRefresh();
        refresh.cancel();
        assertThrows(IOException.class, () -> refresh.route(0,0,0,0.2,NOW));
        assertThrows(IOException.class, () -> refresh.weather(route(RESPONSE), NOW));
        RouteRefresh.Gate gate = new RouteRefresh.Gate();
        assertTrue(gate.acquire(0));
        assertFalse(gate.acquire(9_999_999_999L));
        assertTrue(gate.acquire(10_000_000_000L));
    }

    @Test public void orderedForecastTimesComeFromLegsAndNoOldRainSurvives() throws Exception {
        RoutePlan draft = route(RESPONSE);
        assertEquals(4, draft.rows.size());
        assertEquals(3, draft.path.size());
        assertEquals(NOW + 300_000, draft.rows.get(0).time);
        assertEquals(4, draft.rows.get(0).km);
        assertEquals(11, draft.rows.get(2).km);
        assertEquals(NOW + 1_200_000, draft.rows.get(3).time);
        for (RoutePlan.Point p : draft.rows) {
            assertEquals(-1, p.chance);
            assertEquals(0, p.risks);
        }
        RoutePlan longTrip = route(RESPONSE.replace("1200,", "7200,"));
        assertEquals(12, longTrip.rows.size());
        assertEquals(NOW + 300_000, longTrip.rows.get(0).time);
        assertEquals(NOW + 7_200_000, longTrip.rows.get(11).time);
    }

    @Test public void badOrUnrelatedGeometryRejected() {
        for (String bad : Arrays.asList("{}", RESPONSE.replace("Ok","NoRoute"),
                RESPONSE.replace("900,300","900"), RESPONSE.replace("900,300","-1,300"),
                RESPONSE.replace("22240","99999"), RESPONSE.replace("0.1,0","0.19,0"),
                RESPONSE.replace("0.2,0","0.14,0"), RESPONSE.replace("0.1,0","0.1,91"))) {
            assertThrows(IOException.class, () -> route(bad));
        }
    }

    @Test public void compressionKeepsBendAndEndsWithMonotoneMeters() throws Exception {
        JSONObject root = new JSONObject(RESPONSE);
        JSONObject trip = root.getJSONArray("routes").getJSONObject(0);
        JSONArray coords = new JSONArray(), ds = new JSONArray(), ts = new JSONArray();
        for (int i = 0; i <= 600; i++) {
            coords.put(new JSONArray().put(Math.min(i, 300) * 0.0002).put(Math.max(0, i - 300) * 0.0002));
            if (i > 0) { ds.put(22.25); ts.put(1); }
        }
        trip.put("distance", 13350);
        trip.getJSONObject("geometry").put("coordinates", coords);
        trip.getJSONArray("legs").getJSONObject(0).getJSONObject("annotation")
                .put("distance",ds).put("duration",ts);
        RoutePlan p = RouteShape.parse(root.toString(),0,0,.06,.06,NOW);
        assertEquals(420, p.path.size());
        boolean bend = false;
        int previous = -1;
        for (int[] v : p.path) {
            assertTrue(v[2] > previous);
            bend |= v[0] == 0 && v[1] == 6000;
            previous = v[2];
        }
        assertTrue(bend);
        assertArrayEquals(new int[]{6000,6000,13350}, p.path.get(419));
    }

    private static RoutePlan oldPlan() throws Exception {
        return RouteRefresh.plan(NOW, Arrays.asList(
                new RoutePlan.Point(NOW + 1_000, 0, 42, 31),
                new RoutePlan.Point(NOW + 3_600_000, 1, 71, 31)),
                Arrays.asList(new int[]{0,0,0}, new int[]{0,1000,1112}));
    }

    private static JSONObject cell(int id) throws Exception {
        JSONObject c = new JSONObject("{\"latitude\":0,\"longitude\":0,\"utc_offset_seconds\":0,"
                + "\"hourly_units\":{\"time\":\"unixtime\",\"weather_code\":\"wmo code\","
                + "\"precipitation_probability\":\"%\",\"precipitation\":\"mm\","
                + "\"visibility\":\"m\",\"wind_speed_10m\":\"km/h\",\"wind_gusts_10m\":\"km/h\"},"
                + "\"hourly\":{\"time\":[1800000000,1800003600,1800007200],"
                + "\"weather_code\":[45,97,0],\"precipitation_probability\":[0,80,4],"
                + "\"precipitation\":[0,8,0],\"wind_speed_10m\":[2,5,70],"
                + "\"wind_gusts_10m\":[0,63,12],\"visibility\":[900,4000,4000]}}");
        if (id != 0) c.put("location_id", id);
        return c;
    }

    private static RoutePlan weather(JSONObject a, JSONObject b) throws Exception {
        return RouteRefresh.parseWeather(new JSONArray().put(a).put(b).toString(), oldPlan(), NOW + 10);
    }

    @Test public void utcHourBoundariesAndLocationIdsMatchActualPassage() throws Exception {
        JSONObject second = cell(1);
        second.getJSONObject("hourly").getJSONArray("precipitation_probability").put(2, 7);
        RoutePlan p = weather(second,cell(0));
        assertEquals(NOW + 10, p.at);
        assertEquals(80, p.rows.get(0).chance);
        assertEquals(31, p.rows.get(0).risks);
        assertEquals(7, p.rows.get(1).chance);
        assertEquals(0, p.rows.get(1).risks);
    }

    @Test public void absentHourWrongUnitOrIceCannotInventRain() throws Exception {
        JSONObject first = cell(0);
        first.getJSONObject("hourly").getJSONArray("time").put(1,1800003800);
        RoutePlan p = weather(first, cell(1));
        assertEquals(-1,p.rows.get(0).chance);
        assertEquals(0,p.rows.get(0).risks);
        first = cell(0);
        first.getJSONObject("hourly_units").put("precipitation_probability","mm");
        assertEquals(-1,weather(first,cell(1)).rows.get(0).chance);
        for (int code : new int[]{56,67,71,86,96,99}) {
            first = cell(0);
            first.getJSONObject("hourly").getJSONArray("weather_code").put(1, code);
            RoutePlan.Point row = weather(first, cell(1)).rows.get(0);
            assertEquals(-1,row.chance);
            assertEquals(0,row.risks & 16);
            if (code == 96 || code == 99) assertEquals(1,row.risks & 1);
        }
        assertThrows(IOException.class, () -> weather(cell(1),cell(1)));
        assertThrows(IOException.class, () -> weather(cell(0).put("latitude", 40), cell(1).put("latitude",40)));
    }

    @Test public void refreshDropsPassedRowsAndAcceptsSingleLocationObject() throws Exception {
        RoutePlan p = oldPlan();
        long later = NOW + 5_000;
        String url = RouteRefresh.weatherUrl(p, later).toString();
        assertTrue(url.contains("latitude=0.00&longitude=0.01&"));
        RoutePlan next = RouteRefresh.parseWeather(cell(0).toString(), p, later);
        assertEquals(1, next.rows.size());
        assertEquals(4, next.rows.get(0).chance);
        assertEquals(p.rows.get(1).time, next.rows.get(0).time);
        assertEquals(later, next.at);
    }

    @Test public void roundedWeatherCoordinatesAndArrivalOnShortRoute() throws Exception {
        RoutePlan p = RouteRefresh.plan(NOW,
                Collections.singletonList(new RoutePlan.Point(NOW + 10_000,0,-1,0)),
                Arrays.asList(new int[]{0,490,0},new int[]{0,610,134}));
        String url = RouteRefresh.weatherUrl(p,NOW).toString();
        assertTrue(url.startsWith("https://api.open-meteo.com/v1/forecast?latitude=0.00&longitude=0.01&"));
        assertTrue(url.contains("forecast_hours=3&"));
        assertThrows(IOException.class, () -> RouteRefresh.weatherUrl(p,NOW+10001));
    }
}
