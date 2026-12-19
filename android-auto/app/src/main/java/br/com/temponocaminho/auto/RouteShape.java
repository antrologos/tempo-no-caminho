package br.com.temponocaminho.auto;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.IOException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.PriorityQueue;
import java.util.TreeSet;

/** OSRM sem trânsito. As durações das arestas determinam o km de cada horário. */
final class RouteShape {
    private static final int MAX_VERTICES = 420;

    static double meters(double lat, double lon, double otherLat, double otherLon) {
        double a = Math.sin(Math.toRadians(otherLat - lat) / 2);
        double b = Math.sin(Math.toRadians(otherLon - lon) / 2);
        double s = a * a + Math.cos(Math.toRadians(lat)) * Math.cos(Math.toRadians(otherLat)) * b * b;
        return 12_742_000 * Math.asin(Math.sqrt(Math.min(s, 1)));
    }

    private static double finite(Object raw) throws IOException {
        if (!(raw instanceof Number)) throw new IOException("Traçado incompleto.");
        double result = ((Number) raw).doubleValue();
        if (!Double.isFinite(result)) throw new IOException("Traçado inválido.");
        return result;
    }

    static RoutePlan parse(String json, double lat, double lon, double destLat, double destLon, long now)
            throws IOException {
        try {
            JSONObject root = new JSONObject(json);
            if (!"Ok".equals(root.optString("code"))) throw new IOException("Rota indisponível.");
            JSONObject route = root.getJSONArray("routes").getJSONObject(0);
            JSONObject line = route.getJSONObject("geometry");
            JSONArray coords = line.getJSONArray("coordinates");
            JSONObject annotation = route.getJSONArray("legs").getJSONObject(0).getJSONObject("annotation");
            JSONArray distance = annotation.getJSONArray("distance"), duration = annotation.getJSONArray("duration");
            int n = coords.length();
            double length = finite(route.get("distance")), seconds = finite(route.get("duration"));
            if (n < 2 || n > 75_000 || !"LineString".equals(line.getString("type"))
                    || distance.length() != n - 1 || duration.length() != n - 1
                    || length < 1 || length > 50_000_000 || seconds <= 0 || seconds > 16 * 86400)
                throw new IOException("Dimensões de rota inválidas.");
            int[][] path = new int[n][3];
            double[] elapsed = new double[n];
            double d = 0;
            for (int i = 0; i < n; i++) {
                JSONArray xy = coords.getJSONArray(i);
                double x = finite(xy.get(0)), y = finite(xy.get(1));
                if (!RouteRefresh.valid(y, x) || (i == 0 && meters(y, x, lat, lon) > 200)
                        || (i == n - 1 && meters(y, x, destLat, destLon) > 200))
                    throw new IOException("Rota distante da posição ou do destino.");
                if (i > 0) {
                    double ds = finite(distance.get(i - 1)), dt = finite(duration.get(i - 1));
                    int[] prev = path[i - 1];
                    if (ds < 0 || dt < 0 || meters(y, x, prev[0] / 1e5, prev[1] / 1e5) > ds * 1.05 + 5)
                        throw new IOException("Aresta de rota inválida.");
                    d += ds;
                    elapsed[i] = elapsed[i - 1] + dt;
                }
                path[i][0] = (int) Math.round(y * 1e5);
                path[i][1] = (int) Math.round(x * 1e5);
                path[i][2] = (int) Math.round(d);
            }
            double sum = elapsed[n - 1];
            if (Math.abs(d - length) > Math.max(2, length * 0.01) || sum <= 0 || !Double.isFinite(sum))
                throw new IOException("Distâncias ou tempos incompatíveis.");

            // Os tempos de aresta não incluem todos os custos de conversão.
            // Ajuste a escala ao tempo total devolvido pelo roteador.
            int count = Math.max(1, Math.min(12, (int) Math.ceil(seconds / 300)));
            List<RoutePlan.Point> rows = new ArrayList<>();
            int j = 1;
            for (int i = 1; i <= count; i++) {
                // Reserve a primeira amostra para os próximos cinco minutos,
                // mesmo que o percurso restante dure várias horas.
                double first = Math.min(300 / seconds, 1.0 / count);
                double f = i == count ? 1 : first + (1 - first) * (i - 1) / (count - 1);
                double target = f * sum;
                while (j < n - 1 && elapsed[j] < target) j++;
                double part = elapsed[j] > elapsed[j - 1] ? (target - elapsed[j - 1]) / (elapsed[j] - elapsed[j - 1]) : 1;
                double dist = i == count ? d : path[j - 1][2] + (path[j][2] - path[j - 1][2]) * part;
                rows.add(new RoutePlan.Point(now + Math.round(f * seconds * 1000), (int) Math.round(dist / 1000), -1, 0));
            }
            return RouteRefresh.plan(now, rows, simplify(path));
        } catch (JSONException | IllegalArgumentException e) {
            throw new IOException("Resposta de rota inválida.");
        }
    }

    // Douglas-Peucker por prioridade, com orçamento fixo. O traçado segue
    // as curvas e recebe maior resolução nos quilômetros perto do carro.
    private static List<int[]> simplify(int[][] path) {
        List<int[]> vertices = new ArrayList<>();
        int last = path.length - 1;
        int previous = -1;
        for (int i = 0; i <= last; i++) {
            if (path[i][2] <= previous || (i < last && path[i][2] == path[last][2])) continue;
            vertices.add(path[i]);
            previous = path[i][2];
        }
        if (vertices.size() <= MAX_VERTICES) return vertices;
        PriorityQueue<Split> pending = new PriorityQueue<>(Comparator.comparingDouble(s -> -s.score));
        TreeSet<Integer> keep = new TreeSet<>();
        last = vertices.size() - 1;
        keep.add(0);
        keep.add(last);
        pending.add(new Split(vertices, 0, last));
        while (keep.size() < MAX_VERTICES && !pending.isEmpty()) {
            Split split = pending.remove();
            int index = split.index;
            keep.add(index);
            if (index - split.first > 1) pending.add(new Split(vertices, split.first, index));
            if (split.last - index > 1) pending.add(new Split(vertices, index, split.last));
        }
        List<int[]> result = new ArrayList<>();
        for (int i : keep) result.add(vertices.get(i));
        return result;
    }

    private static final class Split {
        final int first, last;
        int index;
        double score = -1;
        Split(List<int[]> path, int i, int j) {
            first = i;
            last = j;
            int[] a = path.get(i), b = path.get(j);
            double cos = Math.cos(Math.toRadians(a[0] / 1e5));
            double dx = Math.IEEEremainder(b[1] - a[1], 36_000_000) * cos, dy = b[0] - a[0];
            double dd = dx * dx + dy * dy;
            for (int k = i + 1; k < j; k++) {
                int[] p = path.get(k);
                double x = Math.IEEEremainder(p[1] - a[1], 36_000_000) * cos, y = p[0] - a[0];
                double f = dd == 0 ? 0 : Math.max(0, Math.min(1, (x * dx + y * dy) / dd));
                double gap = Math.min(p[2] - a[2], b[2] - p[2]);
                double weight = 1 + 8.0 / (1 + p[2] / 5000.0);
                double priority = weight * (Math.hypot(x - dx * f, y - dy * f) + 0.003 * gap);
                if (priority > score) { index = k; score = priority; }
            }
        }
    }
}
