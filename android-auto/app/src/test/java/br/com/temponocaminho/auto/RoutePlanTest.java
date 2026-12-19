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
        assertEquals("Trovoada · Vento · Neblina · Visão reduzida · Chuva forte", p.hazards());
        assertEquals("Trovoada", new RoutePlan.Point(END, 2, 0, 1).hazards());
        assertEquals("Vento", new RoutePlan.Point(END, 2, 0, 2).hazards());
        assertEquals("Neblina", new RoutePlan.Point(END, 2, 0, 4).hazards());
        assertEquals("Visão reduzida", new RoutePlan.Point(END, 2, 0, 8).hazards());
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
}
