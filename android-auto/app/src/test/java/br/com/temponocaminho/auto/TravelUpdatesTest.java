package br.com.temponocaminho.auto;

import org.junit.Test;
import static org.junit.Assert.*;

public class TravelUpdatesTest {
    private static final long NOW = 1_800_000_000_000L;
    private static final long MIN = 60_000L;
    private static final String DATA = "{\"at\":" + NOW + ",\"rows\":[[" + (NOW+40*MIN) + ",2,90,1]]";
    private static RoutePlan traced() {
        return RoutePlan.parse("TNC2:" + DATA + ",\"path\":[[0,0,0],[0,1800,2000]]}", NOW);
    }

    @Test public void importNeverAuthorizesLocationByItself() {
        assertFalse(traced().automatic);
        assertNull(RoutePlan.parse("TNC2:" + DATA + ",\"automatic\":true,\"path\":[[0,0,0],[0,1800,2000]]}", NOW));
        RoutePlan plain = RoutePlan.parse("TNC1:" + DATA + "}", NOW);
        assertFalse(plain.withMetadata(NOW+MIN, 1, true, false, false).automatic);
    }

    @Test public void arrivalAndPriorDeadlineBothLimitReplacements() {
        RoutePlan earlier = traced().withMetadata(NOW+MIN, 2, true, false, false);
        assertTrue(earlier.automatic);
        assertTrue(earlier.valid(NOW+MIN-1));
        assertFalse(earlier.valid(NOW+MIN));
        RoutePlan later = traced().withMetadata(NOW+60*MIN, 3, true, false, false);
        assertEquals(NOW+40*MIN, later.expiresAt);
    }

    @Test public void weatherImmediatelyFollowsAcceptedGeometry() {
        RoutePlan draft = traced().withMetadata(NOW+20*MIN, 2, true, true, false);
        assertTrue(TravelUpdates.weatherDue(draft, NOW));
        RoutePlan complete = traced().withMetadata(NOW+20*MIN, 3, true, false, false);
        assertFalse(TravelUpdates.weatherDue(complete, NOW+10*MIN-1));
        assertTrue(TravelUpdates.weatherDue(complete, NOW+10*MIN));
    }
}
