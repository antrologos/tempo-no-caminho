package br.com.temponocaminho.auto;

import android.content.Context;
import android.content.SharedPreferences;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Date;
import java.util.List;
import java.util.Locale;
import java.util.regex.Pattern;

/** Resumo explícito e temporário do conjunto aberto, sem endereços ou coordenadas. */
final class RoutePlan {
    static final int MAX_LENGTH = 1024;
    static final String KEY = "plan";
    private static final long HOUR = 3_600_000L;
    private static final String PREFIX = "TNC1:";
    // O leitor JSON do Android também aceita comentários, chaves repetidas e notação octal.
    // Antes de usá-lo, limitar o texto ao protocolo compacto, inclusive a profundidade.
    private static final String INT = "(?:0|-?[1-9][0-9]{0,15})";
    private static final String ROW = "\\[" + INT + "(?:," + INT + "){3}\\]";
    private static final String ROWS = "\"rows\":\\[" + ROW + "(?:," + ROW + "){0,11}\\]";
    private static final String AT = "\"at\":" + INT;
    private static final Pattern FORMAT = Pattern.compile(PREFIX + "\\{(?:" + AT + "," + ROWS
            + "|" + ROWS + "," + AT + ")\\}");
    private static final String[] RISKS = {"Trovoada", "Vento", "Neblina", "Visão reduzida", "Chuva forte"};

    final long at;
    final long expiresAt;
    final List<Point> rows;
    private final String text;

    static final class Point {
        final long time;
        final int km;
        final int chance;
        final int risks;

        Point(long time, int km, int chance, int risks) {
            this.time = time;
            this.km = km;
            this.chance = chance;
            this.risks = risks;
        }

        String title() {
            return local(time, "dd/MM HH:mm") + " · km " + km;
        }

        String rain() {
            return chance < 0 ? "Chuva sem estimativa" : "Chuva " + chance + "%";
        }

        String hazards() {
            StringBuilder labels = new StringBuilder();
            for (int i = 0; i < RISKS.length; i++) {
                if ((risks & (1 << i)) == 0) continue;
                if (labels.length() > 0) labels.append(" · ");
                labels.append(RISKS[i]);
            }
            return labels.toString();
        }
    }

    private RoutePlan(long at, ArrayList<Point> rows, String text) {
        this.at = at;
        this.rows = Collections.unmodifiableList(rows);
        expiresAt = Math.min(at + 3 * HOUR, rows.get(rows.size() - 1).time);
        this.text = text;
    }

    static String local(long time, String format) {
        return new SimpleDateFormat(format, Locale.forLanguageTag("pt-BR")).format(new Date(time));
    }

    int next(long now) {
        int i = 0;
        while (i < rows.size() && rows.get(i).time < now) i++;
        return i;
    }

    boolean valid(long now) {
        return at <= now + 60_000L && now < expiresAt;
    }

    static RoutePlan parse(String text, long now) {
        if (text == null || text.length() > MAX_LENGTH || !FORMAT.matcher(text).matches()) return null;
        try {
            JSONObject object = new JSONObject(text.substring(PREFIX.length()));
            long at = object.getLong("at");
            if (at <= 0 || at > now + 60_000L || now >= at + 3 * HOUR) return null;
            JSONArray entries = object.getJSONArray("rows");
            ArrayList<Point> rows = new ArrayList<>();
            long previousTime = 0;
            long previousKm = 0;
            for (int i = 0; i < entries.length(); i++) {
                JSONArray row = entries.getJSONArray(i);
                long time = row.getLong(0), km = row.getLong(1);
                long chance = row.getLong(2), risks = row.getLong(3);
                if (time <= 0 || time < previousTime || time > now + 16 * 24 * HOUR
                        || km < previousKm || km > 50_000 || chance < -1 || chance > 100
                        || risks < 0 || risks > 31) return null;
                rows.add(new Point(time, (int) km, (int) chance, (int) risks));
                previousTime = time;
                previousKm = km;
            }
            RoutePlan plan = new RoutePlan(at, rows, text);
            return plan.valid(now) ? plan : null;
        } catch (JSONException e) {
            return null;
        }
    }

    static SharedPreferences store(Context context) {
        return context.getSharedPreferences("tnc_route_v1", Context.MODE_PRIVATE);
    }

    static RoutePlan current(Context context) {
        SharedPreferences prefs = store(context);
        String raw = prefs.getString(KEY, null);
        if (raw == null) return null;
        RoutePlan plan = parse(raw, System.currentTimeMillis());
        if (plan == null) clear(context);
        return plan;
    }

    boolean save(Context context) {
        if (!valid(System.currentTimeMillis())) return false;
        store(context).edit().putString(KEY, text).apply();
        return true;
    }

    static void clear(Context context) {
        store(context).edit().remove(KEY).apply();
    }
}
