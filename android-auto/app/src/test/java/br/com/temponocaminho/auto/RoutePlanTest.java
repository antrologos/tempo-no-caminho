package br.com.temponocaminho.auto;

import org.junit.Test;
import static org.junit.Assert.*;

public class RoutePlanTest {
    private static final long NOW = 1_800_000_000_000L;
    private static final long HOUR = 3_600_000L;
    private static final long END = NOW + HOUR;
    private static final String ROW = "[" + END + ",35,70,31]";

    private static String message(long at, String rows) {
        return "TNC1:{\"at\":" + at + ",\"rows\":[" + rows + "]}";
    }

    private static RoutePlan read(String rows) {
        return RoutePlan.parse(message(NOW, rows), NOW);
    }

    @Test public void preservesAllRisksAndNeverTreatsMissingAsDry() {
        RoutePlan plan = read("[" + NOW + ",0,-1,0]," + ROW);
        assertNotNull(plan);
        assertEquals(2, plan.rows.size());
        assertEquals("Chuva sem estimativa", plan.rows.get(0).rain());
        assertEquals("", plan.rows.get(0).hazards());
        RoutePlan.Point p = plan.rows.get(1);
        assertEquals(35, p.km);
        assertEquals("Chuva 70%", p.rain());
        assertEquals("Trovoada · Vento · Neblina · Baixa visibilidade · Chuva forte", p.hazards());
        assertEquals("Trovoada", new RoutePlan.Point(END, 2, 0, 1).hazards());
        assertEquals("Vento", new RoutePlan.Point(END, 2, 0, 2).hazards());
        assertEquals("Neblina", new RoutePlan.Point(END, 2, 0, 4).hazards());
        assertEquals("Baixa visibilidade", new RoutePlan.Point(END, 2, 0, 8).hazards());
        assertEquals("Chuva forte", new RoutePlan.Point(END, 2, 0, 16).hazards());
    }

    @Test public void skipsPassedCheckpointsAndExpiresExactlyAtArrival() {
        RoutePlan plan = read("[" + (NOW-1000) + ",0,0,0],[" + NOW + ",10,100,1]," + ROW);
        assertNotNull(plan);
        assertEquals(1, plan.next(NOW));
        assertEquals(2, plan.next(NOW + 1));
        assertEquals(END, plan.expiresAt);
        assertTrue(plan.valid(END - 1));
        assertFalse(plan.valid(END));
        assertNull(RoutePlan.parse(message(NOW, ROW), END));
    }

    @Test public void enforcesAgeClockSkewAndHorizon() {
        long latest = NOW + 16 * 24 * HOUR;
        RoutePlan plan = read("[" + latest + ",50000,100,31]");
        assertNotNull(plan);
        assertNull(read("[" + (latest + 1) + ",50000,100,31]"));
        assertEquals(NOW + 3 * HOUR, plan.expiresAt);
        assertTrue(plan.valid(plan.expiresAt - 1));
        assertFalse(plan.valid(plan.expiresAt));
        assertNull(RoutePlan.parse(message(NOW - 3 * HOUR, ROW), NOW));
        assertNotNull(RoutePlan.parse(message(NOW - 3 * HOUR + 1, ROW), NOW));
        assertNotNull(RoutePlan.parse(message(NOW + 60_000, ROW), NOW));
        assertNull(RoutePlan.parse(message(NOW + 60_001, ROW), NOW));
    }

    @Test public void acceptsTiesButNotRegressionsOrMoreThanTwelve() {
        String twelve = ROW + ("," + ROW).repeat(11);
        assertNotNull(read(twelve));
        assertNull(read(twelve + "," + ROW));
        assertNull(read(""));
        assertNull(read(ROW + ",[" + (END - 1) + ",36,40,1]"));
        assertNull(read(ROW + ",[" + END + ",34,40,1]"));
        assertNull(read("[" + END + ",-1,20,0]"));
    }

    @Test public void rejectsCoercionOverflowAndOutOfRangeValues() {
        for (String suffix : new String[]{
                "50001,0,0", "4294967296,0,0", "01,1,0", "0,101,0", "0,-2,0", "0,0,-1",
                "0,0,32", "0,0,4294967296", "0,0,0.0", "0,1e1,2", "0,0,\"3\"",
                "1,true,2", "1,0,null", "0,0", "0,0,0,0", "0,0,0,"}) {
            assertNull(suffix, read("[" + END + "," + suffix + "]"));
        }
        assertNull(read("[9223372036854775808,0,0,0]"));
    }

    @Test public void rejectsOtherContentEvenIfJsonParserWouldAcceptIt() {
        String good = message(NOW, ROW);
        assertNotNull(RoutePlan.parse("TNC1:{\"rows\":[" + ROW + "],\"at\":" + NOW + "}", NOW));
        for (String invalid : new String[]{null, "", good.substring(5), "TNC2:" + good.substring(5),
                good + "x", good + "\n", good + good, good.replace("\"at\"", "at"),
                good.replace("{", "{\"extra\":0,"), good.replace("{", "{\"at\":3,"),
                good.replace(":", ":/*comentário*/"), good.replace("\"rows\"", "'rows'"),
                good.replace("" + NOW, "\"" + NOW + "\""), "TNC1:" + "[".repeat(4000)}) {
            assertNull(invalid, RoutePlan.parse(invalid, NOW));
        }
    }

    private static String traced(String rows, String path) {
        return "TNC2:{\"at\":" + NOW + ",\"rows\":[" + rows + "],\"path\":[" + path + "]}";
    }

    @Test public void coordinatesRequireSecondFormatAndExpireWithTheSummary() {
        assertTrue(read(ROW).path.isEmpty());
        String path = "[-2355060,-4663330,0],[-2343010,-4650000,35000]";
        String body = traced(ROW, path);
        RoutePlan plan = RoutePlan.parse(body, NOW);
        assertNotNull(plan);
        assertEquals(2, plan.path.size());
        assertArrayEquals(new int[]{-2355060,-4663330,0}, plan.path.get(0));
        assertArrayEquals(new int[]{-2343010,-4650000,35000}, plan.path.get(1));
        assertNull(RoutePlan.parse(body, END));
        assertNull(RoutePlan.parse(body.replace("TNC2", "TNC1"), NOW));
        assertNull(RoutePlan.parse(message(NOW, ROW).replace("TNC1", "TNC2"), NOW));
        assertNull(RoutePlan.parse(body.replace("}", ",\"path\":[" + path + "]}"), NOW));
        assertNull(RoutePlan.parse(body.replace("}", ",\"name\":123}"), NOW));
        assertNull(RoutePlan.parse(body.replace("TNC2", "TNC3"), NOW));
        assertNull(RoutePlan.parse(body + " ", NOW));
        assertNull(RoutePlan.parse(body + "x".repeat(RoutePlan.MAX_LENGTH), NOW));
        assertNotNull(RoutePlan.parse("TNC2:{\"path\":[" + path + "],\"rows\":[" + ROW
                + "],\"at\":" + NOW + "}", NOW));
    }

    @Test public void rejectsInvalidShapeCoordinatesDistancesAndMismatchedEnds() {
        String head = "[1,2,0],";
        for (String path : new String[]{"", "[0,0,0]", "[0,0,1],[1,1,35000]",
                "[1,2,0],[3,4,0],[5,6,35000]", head + "[2,3,36000],[5,6,35000]",
                head + "[0,0,34999],[0,0,34999]", head + "[5,6,35501]", head + "[5,6,34499]",
                head + "[9000001,1,35000]", head + "[-9000001,1,35000]",
                head + "[0,-18000001,35000]", head + "[0,18000001,35000]",
                head + "[0,0,4295002296]", head + "[0,0,-35000]", head + "[0,0,3.5e4]",
                head + "[0,0,\"35000\"]", head + "[0,0,35000,5]", head + "[0,35000]",
                head + "[0,0,35000],", head + "[".repeat(15_000)}) {
            assertNull(RoutePlan.parse(traced(ROW, path), NOW));
        }
        for (int length : new int[]{34500,35500}) {
            assertNotNull(RoutePlan.parse(traced(ROW, head + "[1,1," + length + "]"), NOW));
        }
        String far = "[" + END + ",50000,70,0]";
        String path = "[9000000,-18000000,0],[-9000000,18000000,50000000]";
        assertNotNull(RoutePlan.parse(traced(far, path), NOW));
        assertNull(RoutePlan.parse(traced(far, path.replace("50000000", "50000001")), NOW));
    }

    @Test public void fullSizePlanParsesIterativelyWithUpTo420Vertices() {
        String rows = ROW + ("," + ROW).repeat(11);
        org.json.JSONArray path = new org.json.JSONArray();
        for (int i = 0; i < 420; i++) {
            path.put(new org.json.JSONArray().put(-2355060 + i).put(-4663330 + i).put(i * 35000 / 419));
        }
        String vertices = path.toString();
        String raw = traced(rows, vertices.substring(1, vertices.length() - 1));
        RoutePlan plan = RoutePlan.parse(raw, NOW);
        assertNotNull(plan);
        assertEquals(420, plan.path.size());
        assertEquals(12, plan.rows.size());
        assertNull(RoutePlan.parse(raw.replace(",35000]]", ",34999],[0,0,35000]]"), NOW));
        assertNull(RoutePlan.parse(raw.replace(",35000]]", ",35000],[0,0,35001]]"), NOW));
        for (int size = 0; size < 200; size++) assertNull(RoutePlan.parse(raw.substring(0, size), NOW));
    }

    @Test public void rejectsImpossibleDistanceAndUnusableGeometry(){
        assertNull(RoutePlan.parse(traced(ROW, "[0,0,0],[9000000,0,35000]"), NOW));
        assertNull(RoutePlan.parse(traced(ROW, "[0,0,0],[0,0,35000]"), NOW));
        assertNull(RoutePlan.parse(traced(ROW, "[0,0,0],[0,12000,20],[0,20000,35000]"), NOW));
        assertNotNull(RoutePlan.parse(traced(ROW, "[0,17990000,0],[0,-17990000,35000]"), NOW));
    }

    @Test public void smallHeadUnitsPreserveUpcomingRisksAndArrivalInFourPages() {
        StringBuilder rows = new StringBuilder();
        for (int i = 0; i < 12; i++) {
            if (i > 0) rows.append(',');
            rows.append("[").append(END + i).append(',').append(i)
                    .append(i == 4 || i == 8 ? ",-1,1]" : ",60,0]");
        }
        RoutePlan plan = read(rows.toString());
        assertEquals(java.util.Arrays.asList(0, 4, 8, 11), plan.visibleIndices(0, 4));
        assertTrue(plan.visibleIndices(12, 12).isEmpty());
        for (int limit = 1; limit <= 3; limit++) {
            for (int start = 0; start < 12; start++) {
                int first = start, previous = start - 1;
                for (int page = 1; page <= 4; page++) {
                    java.util.List<Integer> indices = plan.visibleIndices(first, limit * (5 - page));
                    if (page == 1) assertEquals(start, indices.get(0).intValue());
                    for (int i = 0; i < Math.min(limit, indices.size()); i++) {
                        assertTrue(indices.get(i) > previous);
                        if (limit == 3) assertEquals(previous + 1, indices.get(i).intValue());
                        previous = indices.get(i);
                    }
                    if (indices.size() <= limit) break;
                    first = indices.get(limit);
                }
                assertEquals(11, previous);
            }
        }
    }
}
