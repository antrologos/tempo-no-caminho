package br.com.temponocaminho.auto;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URI;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;

/** Previsão local do Open-Meteo best_match. Consulte fora da thread da interface. */
final class Weather {
    private static final long HOUR_MS = 3_600_000L;
    private static final Locale BR = Locale.forLanguageTag("pt-BR");
    private static final String MISSING = "—";

    final long fetchedAt;
    final List<Hour> hours;

    static final class Hour {
        final long startMs;
        final String headline;
        final String details;

        private Hour(long startMs, String headline, String details) {
            this.startMs = startMs;
            this.headline = headline;
            this.details = details;
        }
    }

    private Weather(long fetchedAt, List<Hour> hours) {
        this.fetchedAt = fetchedAt;
        this.hours = Collections.unmodifiableList(hours);
    }

    static URL endpoint(double lat, double lon) throws IOException {
        if (!(lat >= -90 && lat <= 90 && lon >= -180 && lon <= 180)) {
            throw new IOException("Localização inválida.");
        }
        // Quatro marcas delimitam três horas. A quinta cobre a virada durante o pedido.
        return URI.create(String.format(Locale.ROOT,
                "https://api.open-meteo.com/v1/forecast?latitude=%.2f&longitude=%.2f", lat, lon)
                + "&models=best_match&timezone=UTC&timeformat=unixtime&forecast_hours=5"
                + "&hourly=temperature_2m,wind_speed_10m,wind_gusts_10m,weather_code,visibility,"
                + "precipitation_probability,precipitation"
                + "&temperature_unit=celsius&wind_speed_unit=kmh&precipitation_unit=mm").toURL();
    }

    static Weather load(double lat, double lon) throws IOException {
        HttpURLConnection connection = (HttpURLConnection) endpoint(lat, lon).openConnection();
        try {
            connection.setInstanceFollowRedirects(false);
            connection.setConnectTimeout(6_000);
            connection.setReadTimeout(8_000);
            connection.setUseCaches(false);
            connection.setRequestProperty("Cache-Control", "no-store");
            connection.setRequestProperty("Accept", "application/json");
            int status = connection.getResponseCode();
            if (status != HttpURLConnection.HTTP_OK) {
                throw new IOException("Open-Meteo indisponível (HTTP " + status + ").");
            }
            StringBuilder body = new StringBuilder();
            try (BufferedReader stream = new BufferedReader(new InputStreamReader(
                    connection.getInputStream(), StandardCharsets.UTF_8))) {
                char[] buffer = new char[2048];
                int n;
                while ((n = stream.read(buffer)) != -1) {
                    if (body.length() + n > 65_536) throw new IOException("Resposta muito grande.");
                    body.append(buffer, 0, n);
                }
            }
            return parse(body.toString(), System.currentTimeMillis());
        } finally {
            connection.disconnect();
        }
    }

    static Weather parse(String json, long nowMs) throws IOException {
        if (json == null) throw new IOException("Previsão indisponível.");
        final JSONObject root;
        try {
            root = new JSONObject(json);
        } catch (JSONException e) {
            throw new IOException("Resposta inválida do Open-Meteo.");
        }
        JSONObject data = root.optJSONObject("hourly");
        JSONObject units = root.optJSONObject("hourly_units");
        JSONArray times = data == null ? null : data.optJSONArray("time");
        if (root.optBoolean("error") || times == null || !compatible(units, "time", "unixtime")) {
            throw new IOException("Horários da previsão indisponíveis.");
        }

        long base = nowMs - (nowMs % HOUR_MS);
        int[] indices = {-1, -1, -1, -1};
        for (int i = 0; i < times.length(); i++) {
            Object stamp = times.opt(i);
            if (!(stamp instanceof Number)) continue;
            double seconds = ((Number) stamp).doubleValue();
            for (int k = 0; k < indices.length; k++) {
                if (seconds == (base + k * HOUR_MS) / 1000L) {
                    if (indices[k] >= 0) throw new IOException("Horário duplicado na previsão.");
                    indices[k] = i;
                }
            }
        }
        List<Hour> hours = new ArrayList<>(3);
        for (int k = 0; k < 3; k++) {
            int start = indices[k], end = indices[k + 1];
            if (start < 0 || end < 0) continue;
            Hour hour = describe(data, units, times.length(), start, end, base + k * HOUR_MS);
            if (hour != null) hours.add(hour);
        }
        if (hours.isEmpty()) throw new IOException("Não há previsão para as próximas horas.");
        return new Weather(nowMs, hours);
    }

    private static boolean compatible(JSONObject units, String name, String expected) {
        return units == null || !units.has(name) || expected.equalsIgnoreCase(units.optString(name));
    }

    private static Double value(JSONObject data, JSONObject units, int count, int index,
                                String name, String unit, double min, double max) {
        JSONArray series = data.optJSONArray(name);
        if (series == null || series.length() != count || !compatible(units, name, unit)) return null;
        Object raw = series.opt(index);
        if (!(raw instanceof Number)) return null;
        double x = ((Number) raw).doubleValue();
        return x >= min && x <= max ? x : null;
    }

    private static int code(Double wmo) {
        return wmo != null && wmo == Math.rint(wmo) ? wmo.intValue() : -1;
    }

    private static Hour describe(JSONObject data, JSONObject units, int n, int start, int end, long ms) {
        // https://open-meteo.com/en/docs — instantes no início, acumulados e máximos no fim.
        Double temp = value(data, units, n, start, "temperature_2m", "°C", -273.15, Double.MAX_VALUE);
        Double wind = value(data, units, n, start, "wind_speed_10m", "km/h", 0, Double.MAX_VALUE);
        Double vis = value(data, units, n, start, "visibility", "m", 0, Double.MAX_VALUE);
        Double gust = value(data, units, n, end, "wind_gusts_10m", "km/h", 0, Double.MAX_VALUE);
        Double pop = value(data, units, n, end, "precipitation_probability", "%", 0, 100);
        Double mm = value(data, units, n, end, "precipitation", "mm", 0, Double.MAX_VALUE);
        int current = code(value(data, units, n, start, "weather_code", "wmo code", 0, 99));
        int interval = code(value(data, units, n, end, "weather_code", "wmo code", 0, 99));
        String condition = condition(current, interval, mm != null && mm > 0);
        if (condition.isEmpty() && temp == null && wind == null && gust == null
                && vis == null && pop == null && mm == null) return null;

        String prob = pop == null ? MISSING : Math.round(pop) + "%";
        String amount = mm == null ? MISSING : (mm > 0 && mm < 0.1 ? "<0,1" : decimal(mm)) + " mm";
        String headline = (condition.isEmpty() ? "" : condition + " · ")
                + (temp == null ? "" : Math.round(temp) + " °C · ")
                + "Precip. " + prob + " / " + amount;
        String distance = vis == null ? MISSING : vis < 100 ? "<100 m"
                : vis < 1000 ? Math.round(vis) + " m" : decimal(vis / 1000) + " km";
        String details = "Vento " + speed(wind) + " · rajadas " + speed(gust) + " · vis. " + distance;
        return new Hour(ms, headline, details);
    }

    private static String decimal(double value) {
        return String.format(BR, "%.1f", value);
    }

    private static String speed(Double speed) {
        return speed == null ? MISSING : Math.round(speed) + " km/h";
    }

    // No WMO, nuvens e neblina são instantâneas. Precipitação e trovoadas
    // referem-se à hora anterior, inclusive em uma virada de data UTC.
    private static String condition(int current, int interval, boolean wet) {
        String event;
        switch (interval) {
            case 51: case 53: case 55: event = "Garoa"; break;
            case 56: case 57: event = "Garoa congelante"; break;
            case 61: event = "Chuva fraca"; break;
            case 63: event = "Chuva moderada"; break;
            case 65: event = "Chuva forte"; break;
            case 66: case 67: event = "Chuva congelante"; break;
            case 71: case 73: case 77: case 85: event = "Neve"; break;
            case 75: case 86: event = "Neve forte"; break;
            case 80: case 81: event = "Pancadas"; break;
            case 82: event = "Pancadas fortes"; break;
            case 95: event = "Trovoada"; break;
            case 97: event = "Trovoada forte"; break;
            case 96: case 99: event = "Trovoada com granizo"; break;
            default: event = "";
        }
        if (current == 45 || current == 48) {
            String fog = current == 48 ? "Neblina com gelo" : "Neblina";
            return event.isEmpty() ? fog : fog + " · " + event;
        }
        if (!event.isEmpty() || wet) return event;
        switch (current) {
            case 0: return "Céu limpo";
            case 1: return "Poucas nuvens";
            case 2: return "Parcialmente nublado";
            case 3: return "Encoberto";
            default: return "";
        }
    }
}
