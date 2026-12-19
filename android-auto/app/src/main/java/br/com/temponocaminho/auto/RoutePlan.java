package br.com.temponocaminho.auto;

import android.content.Context;
import android.content.SharedPreferences;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Date;
import java.util.List;
import java.util.Locale;

/** Resumo temporário dos modelos abertos. Só o formato opcional TNC2 inclui a geometria. */
final class RoutePlan {
    static final int MAX_LENGTH = 16_000;
    static final String KEY = "plan";
    private static final long HOUR = 3_600_000L;
    private static final String[] RISKS = {"Trovoada", "Vento", "Neblina", "Baixa visibilidade", "Chuva forte"};

    final long at;
    final long expiresAt;
    final List<Point> rows;
    /** [latitude E5, longitude E5, distância acumulada em metros]. Vazio no TNC1. */
    final List<int[]> path;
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

    private RoutePlan(long at, List<Point> rows, List<int[]> path, String text) {
        this.at = at;
        this.rows = Collections.unmodifiableList(rows);
        this.path = Collections.unmodifiableList(path);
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

    // Uma central pode admitir só uma ou duas linhas por painel. Distribua os
    // pontos pelas telas restantes, com prioridade aos riscos e à chegada.
    List<Integer> visibleIndices(int first, int capacity) {
        List<Integer> result = new ArrayList<>();
        int last = rows.size() - 1;
        if (first > last || capacity <= 0) return result;
        if (capacity >= rows.size() - first) {
            for (int i = first; i <= last; i++) result.add(i);
            return result;
        }
        if (capacity > 1) result.add(first);
        int middle = last - first - 1;
        for (int i = 0; i < capacity - 2; i++) {
            int from = first + 1 + i * middle / (capacity - 2);
            int end = first + 1 + (i + 1) * middle / (capacity - 2);
            int chosen = from;
            for (int j = from + 1; j < end; j++) {
                if (priority(rows.get(j)) > priority(rows.get(chosen))) chosen = j;
            }
            result.add(chosen);
        }
        result.add(last);
        return result;
    }

    private static int priority(Point point) {
        return (point.risks == 0 ? 0 : 200) + point.chance;
    }

    boolean valid(long now) {
        return at <= now + 60_000L && now < expiresAt;
    }

    static RoutePlan parse(String text, long now) {
        if (text == null || text.length() > MAX_LENGTH) return null;
        try {
            return new Reader(text).read(now);
        } catch (IllegalArgumentException malformed) {
            return null;
        }
    }

    // Leitor iterativo do subconjunto compacto. O JSON do Android também aceita
    // comentários e números octais. Nenhuma entrada externa controla a recursão.
    private static final class Reader {
        private final String text;
        private int index;

        Reader(String text) {
            this.text = text;
        }

        private boolean take(String token) {
            if (!text.startsWith(token, index)) return false;
            index += token.length();
            return true;
        }

        private void expect(String token) {
            if (!take(token)) throw new IllegalArgumentException();
        }

        private long integer(long min, long max) {
            boolean negative = take("-");
            int start = index;
            long value = 0;
            while (index < text.length()) {
                char c = text.charAt(index);
                if (c < '0' || c > '9') break;
                if (index - start >= 16) throw new IllegalArgumentException();
                value = value * 10 + (c - '0');
                index++;
            }
            if (start == index || (text.charAt(start) == '0' && (negative || index - start > 1))) {
                throw new IllegalArgumentException();
            }
            long result = negative ? -value : value;
            if (result < min || result > max) throw new IllegalArgumentException();
            return result;
        }

        private List<Point> forecast(long now) {
            List<Point> points = new ArrayList<>();
            long time = 1;
            int km = 0;
            expect("[");
            do {
                if (points.size() == 12) throw new IllegalArgumentException();
                expect("[");
                time = integer(time, now + 16 * 24 * HOUR);
                expect(",");
                km = (int) integer(km, 50_000);
                expect(",");
                int chance = (int) integer(-1, 100);
                expect(",");
                int risks = (int) integer(0, 31);
                expect("]");
                points.add(new Point(time, km, chance, risks));
            } while (take(","));
            expect("]");
            return points;
        }

        // A estrada pode ser maior que a distância geodésica, nunca muito menor.
        // Folga para vértices E5, arredondamento em metros e distâncias do roteador.
        private static boolean possibleSegment(int[] from, int lat, int lon, int metres) {
            double a = Math.toRadians(from[0] / 1e5);
            double b = Math.toRadians(lat / 1e5);
            double y = Math.sin((b - a) / 2);
            double x = Math.sin(Math.toRadians((lon - from[1]) / 1e5) / 2);
            double h = y * y + Math.cos(a) * Math.cos(b) * x * x;
            double arc = 12_742_000 * Math.asin(Math.sqrt(Math.min(1, h)));
            return arc <= (metres - from[2]) * 1.05 + 5;
        }

        private List<int[]> geometry() {
            List<int[]> points = new ArrayList<>();
            int metres = -1;
            boolean distinct = false;
            expect("[");
            do {
                if (points.size() == 420) throw new IllegalArgumentException();
                expect("[");
                int lat = (int) integer(-9_000_000, 9_000_000);
                expect(",");
                int lon = (int) integer(-18_000_000, 18_000_000);
                expect(",");
                metres = (int) integer(metres + 1, points.isEmpty() ? 0 : 50_000_000);
                expect("]");
                if (!points.isEmpty()) {
                    int[] from = points.get(points.size() - 1);
                    if (!possibleSegment(from, lat, lon, metres)) throw new IllegalArgumentException();
                    if (from[0] != lat || Math.abs(from[1] - lon) % 36_000_000 != 0) distinct = true;
                }
                points.add(new int[]{lat, lon, metres});
            } while (take(","));
            expect("]");
            if (!distinct) throw new IllegalArgumentException();
            return points;
        }

        RoutePlan read(long now) {
            boolean traced = take("TNC2:");
            if (!traced) expect("TNC1:");
            expect("{");
            long at = 0;
            List<Point> rows = null;
            List<int[]> path = null;
            do {
                if (at == 0 && take("\"at\":")) {
                    at = integer(Math.max(1, now - 3 * HOUR + 1), now + 60_000L);
                } else if (rows == null && take("\"rows\":")) {
                    rows = forecast(now);
                } else if (traced && path == null && take("\"path\":")) {
                    path = geometry();
                } else {
                    throw new IllegalArgumentException();
                }
            } while (take(","));
            expect("}");
            if (index != text.length() || at == 0 || rows == null || (traced && path == null)) return null;
            if (traced) {
                int length = path.get(path.size() - 1)[2];
                int km = rows.get(rows.size() - 1).km;
                if (Math.abs(km * 1000 - length) > 500) return null;
            }
            RoutePlan result = new RoutePlan(at, rows, traced ? path : Collections.emptyList(), text);
            return result.valid(now) ? result : null;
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
