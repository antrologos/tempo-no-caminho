package br.com.temponocaminho.auto;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import org.json.JSONTokener;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URI;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** Uma operação cancelável. A central pode mostrar o traçado antes da previsão. */
final class RouteRefresh {
    private static final String ROUTER = "https://routing.openstreetmap.de/routed-car/route/v1/driving/";
    private static final String FORECAST = "https://api.open-meteo.com/v1/forecast?";
    private static final long HOUR = 3_600_000L;
    private static final Gate ROUTES = new Gate(), WEATHER = new Gate();
    private volatile HttpURLConnection active;
    private volatile boolean cancelled;

    // Também vale entre sessões da central. O chamador decide quando tentar de novo.
    static final class Gate {
        private long last;
        private boolean sent;

        synchronized boolean acquire(long nanos) {
            if (sent && nanos - last < 10_000_000_000L) return false;
            last = nanos;
            sent = true;
            return true;
        }
    }

    void cancel() {
        cancelled = true;
        HttpURLConnection connection = active;
        if (connection != null) connection.disconnect();
    }

    private void check() throws IOException {
        if (cancelled || Thread.currentThread().isInterrupted()) throw new IOException("Consulta cancelada.");
    }

    private String request(URL url, Gate gate, int limit) throws IOException {
        check();
        if (!gate.acquire(System.nanoTime())) throw new IOException("Consulta recente.");
        HttpURLConnection connection = (HttpURLConnection) url.openConnection();
        active = connection;
        try {
            check();
            connection.setConnectTimeout(4_000);
            connection.setReadTimeout(6_000);
            connection.setInstanceFollowRedirects(false);
            connection.setUseCaches(false);
            connection.setRequestProperty("User-Agent",
                    "TempoNoCaminho (+https://github.com/antrologos/tempo-no-caminho)");
            connection.setRequestProperty("Cache-Control", "no-store");
            connection.setRequestProperty("Accept", "application/json");
            if (connection.getResponseCode() != HttpURLConnection.HTTP_OK
                    || connection.getContentLengthLong() > limit) throw new IOException();
            StringBuilder text = new StringBuilder();
            try (InputStream stream = connection.getInputStream();
                 InputStreamReader reader = new InputStreamReader(stream, StandardCharsets.UTF_8)) {
                char[] buffer = new char[8192];
                int count;
                while ((count = reader.read(buffer)) != -1) {
                    check();
                    if (text.length() + count > limit) throw new IOException();
                    text.append(buffer, 0, count);
                }
            }
            return text.toString();
        } catch (IOException | RuntimeException failure) {
            // A exceção de transporte pode conter a URL com coordenadas.
            throw new IOException("Serviço indisponível.");
        } finally {
            active = null;
            connection.disconnect();
        }
    }

    static URL routeUrl(double lat, double lon, double destLat, double destLon) throws IOException {
        if (!valid(lat, lon) || !valid(destLat, destLon)) throw new IOException("Posição inválida.");
        return URI.create(ROUTER + String.format(Locale.ROOT, "%.5f,%.5f;%.5f,%.5f", lon, lat, destLon, destLat)
                + "?overview=full&geometries=geojson&steps=false&annotations=duration,distance").toURL();
    }

    static boolean valid(double lat, double lon) {
        return lat >= -90 && lat <= 90 && lon >= -180 && lon <= 180;
    }

    RoutePlan route(double lat, double lon, double destLat, double destLon, long now) throws IOException {
        String response = request(routeUrl(lat, lon, destLat, destLon), ROUTES, 3_000_000);
        check();
        RoutePlan result = RouteShape.parse(response, lat, lon, destLat, destLon, now);
        check();
        return result;
    }

    // Passa pelo mesmo filtro de limites, monotonia e geometria do plano compartilhado.
    static RoutePlan plan(long at, List<RoutePlan.Point> rows, List<int[]> path) throws IOException {
        StringBuilder s = new StringBuilder("TNC2:{\"at\":").append(at).append(",\"rows\":[");
        for (int i = 0; i < rows.size(); i++) {
            RoutePlan.Point row = rows.get(i);
            if (i != 0) s.append(',');
            s.append('[').append(row.time).append(',').append(row.km).append(',')
                    .append(row.chance).append(',').append(row.risks).append(']');
        }
        s.append("],\"path\":[");
        for (int i = 0; i < path.size(); i++) {
            if (i != 0) s.append(',');
            int[] p = path.get(i);
            s.append('[').append(p[0]).append(',').append(p[1]).append(',').append(p[2]).append(']');
        }
        RoutePlan result = RoutePlan.parse(s.append("]}").toString(), at);
        if (result == null) throw new IOException("Traçado inválido ou vencido.");
        return result;
    }

    // TNC2 guarda o quilômetro arredondado. Perto da chegada e em viagens
    // curtas, ancore o último ponto no destino exato.
    private static int[] location(RoutePlan plan, int row) {
        int[] last = plan.path.get(plan.path.size() - 1);
        if (row == plan.rows.size() - 1) return last;
        int meters = plan.rows.get(row).km * 1000;
        if (meters <= 0) return plan.path.get(0);
        for (int j = 1; j < plan.path.size(); j++) {
            int[] a = plan.path.get(j - 1), b = plan.path.get(j);
            if (meters > b[2]) continue;
            double f = (meters - a[2]) / (double) (b[2] - a[2]);
            int lat = (int) Math.round(a[0] + (b[0] - a[0]) * f);
            int lon = (int) Math.round(a[1] + Math.IEEEremainder(b[1] - a[1], 36_000_000) * f);
            return new int[]{lat, (int) Math.IEEEremainder(lon, 36_000_000)};
        }
        return last;
    }

    static URL weatherUrl(RoutePlan plan, long now) throws IOException {
        if (plan == null || !plan.valid(now) || plan.path.isEmpty()) throw new IOException("Sem traçado.");
        StringBuilder lat = new StringBuilder(), lon = new StringBuilder();
        // Não retransmitir ao serviço as passagens de horários já vencidos.
        int first = plan.next(now);
        for (int i = first; i < plan.rows.size(); i++) {
            int[] p = location(plan, i);
            if (i > first) { lat.append(','); lon.append(','); }
            lat.append(String.format(Locale.ROOT, "%.2f", p[0] / 1e5));
            lon.append(String.format(Locale.ROOT, "%.2f", p[1] / 1e5));
        }
        // Uma marca adicional para os acumulados no fim da hora e outra
        // para a virada de hora entre o pedido e a resposta.
        long arrival = plan.rows.get(plan.rows.size() - 1).time;
        long hours = Math.min(384, arrival / HOUR - now / HOUR + 3);
        return URI.create(FORECAST + "latitude=" + lat + "&longitude=" + lon
                + "&models=best_match&timezone=UTC&timeformat=unixtime&forecast_hours=" + hours
                + "&hourly=weather_code,precipitation_probability,precipitation,wind_speed_10m,"
                + "wind_gusts_10m,visibility,snowfall").toURL();
    }

    RoutePlan weather(RoutePlan draft, long now) throws IOException {
        String response = request(weatherUrl(draft, now), WEATHER, 650_000);
        check();
        RoutePlan result = parseWeather(response, draft, now);
        check();
        return result;
    }

    static RoutePlan parseWeather(String text, RoutePlan draft, long now) throws IOException {
        if (!draft.valid(now) || draft.path.isEmpty()) throw new IOException("Plano vencido.");
        try {
            Object root = new JSONTokener(text).nextValue();
            JSONArray list = root instanceof JSONArray ? (JSONArray) root : new JSONArray().put(root);
            int first = draft.next(now);
            int size = draft.rows.size() - first;
            if (list.length() != size) throw new IOException("Quantidade de pontos incorreta.");
            JSONObject[] cells = new JSONObject[size];
            boolean tagged = false;
            for (int i = 0; i < size; i++) tagged |= list.getJSONObject(i).has("location_id");
            for (int i = 0; i < size; i++) {
                JSONObject cell = list.getJSONObject(i);
                Object id = cell.has("location_id") ? cell.get("location_id") : (tagged ? 0 : i);
                if (!(id instanceof Number)) throw new IOException("Localização desconhecida.");
                int index = ((Number) id).intValue();
                if (index < 0 || index >= size || ((Number) id).doubleValue() != index || cells[index] != null)
                    throw new IOException("Localização ambígua.");
                cells[index] = cell;
            }
            List<RoutePlan.Point> rows = new ArrayList<>();
            boolean usable = false;
            for (int i = first; i < draft.rows.size(); i++) {
                RoutePlan.Point row = describe(cells[i - first], draft.rows.get(i), location(draft, i));
                rows.add(row);
                usable |= row.chance >= 0 || row.risks != 0;
            }
            if (usable) return plan(now, rows, draft.path);
        } catch (JSONException | IllegalArgumentException failure) {
            throw new IOException("Previsão inválida.");
        }
        throw new IOException("Sem previsão para o restante da viagem.");
    }

    private static double number(Object raw) {
        return raw instanceof Number ? ((Number) raw).doubleValue() : Double.NaN;
    }

    private static double value(JSONObject data, JSONObject units, int count, int i, String key, String unit) {
        JSONArray values = data.optJSONArray(key);
        if (values == null || values.length() != count || !unit.equalsIgnoreCase(units.optString(key))) return Double.NaN;
        double v = number(values.opt(i));
        return Double.isFinite(v) && v >= 0 ? v : Double.NaN;
    }

    private static RoutePlan.Point describe(JSONObject cell, RoutePlan.Point row, int[] point) {
        RoutePlan.Point absent = new RoutePlan.Point(row.time, row.km, -1, 0);
        JSONObject data = cell.optJSONObject("hourly"), units = cell.optJSONObject("hourly_units");
        JSONArray times = data == null ? null : data.optJSONArray("time");
        double lat = number(cell.opt("latitude")), lon = number(cell.opt("longitude"));
        if (units == null || times == null || !"unixtime".equals(units.optString("time"))
                || number(cell.opt("utc_offset_seconds")) != 0 || !valid(lat, lon)
                || RouteShape.meters(lat, lon, point[0] / 1e5, point[1] / 1e5) > 75_000) return absent;
        int n = times.length(), start = -1;
        long target = row.time / HOUR * 3600L;
        for (int i = 0; i < n; i++) {
            if (number(times.opt(i)) == target) {
                if (start >= 0) return absent;
                start = i;
            }
        }
        int end = start + 1;
        if (start < 0 || end >= n || number(times.opt(end)) != target + 3600) return absent;
        double current = value(data, units, n, start, "weather_code", "wmo code");
        double code = value(data, units, n, end, "weather_code", "wmo code");
        double probability = value(data, units, n, end, "precipitation_probability", "%");
        double amount = value(data, units, n, end, "precipitation", "mm");
        double snow = value(data, units, n, end, "snowfall", "cm");
        double gust = value(data, units, n, end, "wind_gusts_10m", "km/h");
        double wind = value(data, units, n, start, "wind_speed_10m", "km/h");
        double visibility = value(data, units, n, start, "visibility", "m");
        // A máscara do piloto não distingue neve, gelo e granizo de chuva.
        boolean ice = snow > 0 || code == 56 || code == 57 || code == 66 || code == 67
                || (code >= 71 && code <= 77) || code == 85 || code == 86 || code == 96 || code == 99
                || current == 48;
        int chance = !ice && probability <= 100 ? (int) Math.round(probability) : -1;
        int flags = 0;
        if (code == 95 || code == 96 || code == 97 || code == 99) flags |= 1;
        if (gust >= 60 || wind >= 60) flags |= 2;
        if (current == 45 || current == 48) flags |= 4;
        if (visibility <= 1000) flags |= 8;
        if (!ice && amount >= 6) flags |= 16;
        return new RoutePlan.Point(row.time, row.km, chance, flags);
    }
}
