package br.com.temponocaminho.auto;

import static br.com.temponocaminho.auto.Deviation.State.*;
import static org.junit.Assert.*;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import org.junit.Test;

public class DeviationTest {
    private static final double METRE = 1.0/111195;
    private final Deviation detector = new Deviation();
    private final List<int[]> north = new ArrayList<>();

    public DeviationTest() {
        for (int i = 0; i <= 30; i++) north.add(new int[]{90*i, 0, i*100});
    }

    private Deviation.State fix(long time, double x, double y, double speed, double heading) {
        return detector.sample(north, y*METRE, x*METRE, 6, speed, heading, time, time);
    }

    private void depart(long start) {
        assertEquals(ON, fix(start, 0, 500, 22, 90));
        assertEquals(SUSPECT, fix(start+3000, 68, 500, 22, 90));
        assertEquals(SUSPECT, fix(start+4000, 90, 500, 22, 90));
        assertEquals(OFF, fix(start+5000, 112, 500, 22, 90));
    }

    @Test public void threeIndependentPositionsAllowImmediateRequestAndCancelOnReturn() {
        depart(0);
        assertTrue(detector.tryStart(5000));
        assertFalse(detector.tryStart(5000));
        assertEquals(ON, fix(9000, 9, 500, 22, 270));
        assertFalse(detector.tryStart(30_000));
    }

    @Test public void duplicatesStaleFixesAndProviderJumpDoNotAuthorizeRequests() {
        assertEquals(SUSPECT, fix(1, 150, 600, 17, 90));
        for (int i=0;i<50;i++) assertEquals(SUSPECT, fix(1, 220, 600, 17, 90));
        assertEquals(SUSPECT, fix(1001, 190, 600, 17, 90));
        assertEquals(UNKNOWN, fix(1200, 490, 600, 17, 90));
        assertEquals(SUSPECT, fix(2100, 220, 600, 17, 90));
        assertEquals(UNKNOWN, detector.sample(north, 0, .002, 6, 17, 90, 3000, 13_000));
        assertEquals(UNKNOWN, detector.sample(north, 0, .002, 6, 17, 90, 14_000, 13_000));
        assertFalse(detector.tryStart(13_000));
    }

    @Test public void stationaryFuelStopAndAdjacentStreetDoNotReroute() {
        for (int t=0;t<=50;t++) assertEquals(ON, fix(t*1000, 40, t*10, 10, 0));
        for (int t=51;t<=100;t++) assertEquals(SUSPECT, fix(t*1000, 65, t*10, 10, 0));
        for (int t=101;t<=200;t++) {
            assertEquals(SUSPECT, fix(t*1000, 100+t%5, 1000, 0, 95));
            assertFalse(detector.tryStart(t*1000));
        }
        assertEquals(ON, fix(204000, 15, 1000, 17, 270));
    }

    @Test public void sustainedParallelDepartureUsesDisplacementNotTime() {
        // Cerca de 70 m de afastamento mesmo descontada a margem da simplificação.
        for (int i=0;i<=7;i++) assertEquals(SUSPECT, fix(i*1000, 80, 500+25*i, 25, 0));
        assertEquals(SUSPECT, fix(8000, 80, 699, 24, 0));
        assertFalse(detector.tryStart(8000));
        assertEquals(OFF, fix(9000, 80, 701, 2, 0));
        assertTrue(detector.tryStart(9000));
    }

    @Test public void parallelDepartureNeedsPreciseStartAndEndAndEnoughSeparation() {
        for (double[] conditions : new double[][]{{26,6,100},{6,26,100},{6,25,80}}) {
            detector.reset();
            for (int t=0;t<=12;t++) {
                double acc=t==0 ? conditions[0] : conditions[1];
                assertEquals(SUSPECT, detector.sample(north, (500+t*20)*METRE, conditions[2]*METRE,
                        acc, 20, 0, t*1000, t*1000));
            }
            assertFalse(detector.tryStart(12000));
        }
        detector.reset();
        for (int i=0;i<10;i++) detector.sample(north, (500+i*20)*METRE, 100*METRE,
                25, 20, 0, i*1000, i*1000);
        assertEquals(OFF, detector.sample(north, 701*METRE, 100*METRE, 25, 20, 0, 10000, 10000));
    }

    @Test public void noRequestWhenReturningFromParallelRoad() {
        for (int i=0;i<10;i++) assertEquals(SUSPECT, fix(i*1000, 100, 500+20*i, 20, 0));
        assertEquals(SUSPECT, fix(10000, 80, 701, 20, 315));
        assertFalse(detector.tryStart(10000));
        assertEquals(ON, fix(13000, 10, 740, 25, 315));
    }

    @Test public void noHeadingAcceptsClearMotionAndParallelOffsetNeedsMoreSpace() {
        assertEquals(SUSPECT, fix(0, 65, 1300, Double.NaN, Double.NaN));
        assertEquals(SUSPECT, fix(1000, 88, 1300, Double.NaN, Double.NaN));
        assertEquals(OFF, fix(2000, 115, 1300, Double.NaN, Double.NaN));
        detector.reset();
        for (int i=0;i<4;i++) assertEquals(SUSPECT, fix(i*1000, 135, 500+25*i, 25, 0));
        detector.reset();
        for (int i=0;i<2;i++) assertEquals(SUSPECT, fix(i*1000, 175, 500+25*i, 25, 0));
        assertEquals(OFF, fix(2000, 175, 550, 25, 0));
    }

    @Test public void reverseRequiresRealMovementAgainstOrderOfRoute() {
        assertEquals(ON, fix(1000, 0, 1800, 20, 180));
        assertEquals(ON, fix(2000, 0, 1770, 20, 180));
        assertEquals(SUSPECT, fix(3000, 0, 1740, 25, 180));
        assertEquals(SUSPECT, fix(4000, 0, 1710, 25, 180));
        assertEquals(OFF, fix(5000, 0, 1680, 25, 180));
    }

    @Test public void inaccurateOrOldReadingsNeverDispatch() {
        depart(0);
        assertFalse(detector.tryStart(15000));
        for (double acc:new double[]{66,100,Double.NaN,Double.POSITIVE_INFINITY,-1}) {
            assertEquals(UNKNOWN, detector.sample(north, 0, .004, acc, 17, 90, 18000, 18000));
            assertFalse(Deviation.matches(north, 0, .004, acc));
        }
        assertFalse(Deviation.matches(north, 0, 190, 10));
        assertEquals(UNKNOWN, detector.update(north, null, 20_000));
    }

    @Test public void simplifyingBendDoesNotTurnItIntoExit() {
        List<int[]> bend = Arrays.asList(new int[]{0,0,0}, new int[]{900,0,1250});
        // Uma estrada de 1250 m com pontas a 1001 m pode passar 370 m ao lado da corda.
        assertTrue(Deviation.matches(bend, .0045, 370*METRE, 5));
        assertFalse(Deviation.matches(bend, .0045, 500*METRE, 5));
        assertFalse(Deviation.matches(north, .0045, 120*METRE, 5));
    }

    @Test public void wrapLongitudeUseLocalLatitudeAndIgnoreIncompletePaths() {
        List<int[]> crossing = Arrays.asList(new int[]{0,17999900,0}, new int[]{0,-17999900,223});
        assertTrue(Deviation.matches(crossing, 0, 180, 4));
        assertTrue(Deviation.matches(crossing, 0, -180, 4));
        assertFalse(Deviation.matches(crossing, 0, 0, 4));
        List<int[]> arctic = Arrays.asList(new int[]{8000000,0,0}, new int[]{8000100,0,111});
        assertTrue(Deviation.matches(arctic, 80, .002, 4));
        assertFalse(Deviation.matches(arctic, 80, .01, 4));
        assertFalse(Deviation.matches(null, 0, 0, 0));
        assertFalse(Deviation.matches(new ArrayList<>(), 0, 0, 0));
    }

    @Test public void requestAsSoonAsThreeReliableObservationsAndDistancePermit() {
        // Um GPS a 1 Hz, saída perpendicular, 6 m de precisão, estrada reta amostrada a cada 100 m.
        for (int speed : new int[]{10,15,22,30}) {
            detector.reset();
            int second = 0;
            while (second<=15 && fix(1000L*second, speed*second, 500, speed, 90)!=OFF) second++;
            assertEquals("m/s "+speed, (int)Math.ceil(110.0/speed), second);
        }
    }

    @Test public void remoteStationaryStartRequiresSeveralPreciseReadings() {
        assertEquals(SUSPECT, fix(0, 400, 500, 0, 0));
        assertEquals(SUSPECT, fix(1000, 403, 500, 0, 0));
        assertEquals(SUSPECT, fix(5000, 402, 500, 0, 0));
        assertEquals(OFF, fix(6000, 401, 500, 0, 0));
        detector.reset();
        for (int i=0;i<=10;i++) {
            assertEquals(SUSPECT, detector.sample(north, 500*METRE, 400*METRE, 45,
                    0, 0, i*1000, i*1000));
        }
    }

    @Test public void newPathAndSignalLossDiscardPriorEvidence() {
        depart(0);
        assertEquals(ON, detector.sample(Arrays.asList(new int[]{0,101,0},new int[]{900,101,1000}),
                500*METRE,112*METRE,6,22,0,5500,5500));
        assertFalse(detector.tryStart(5500));
        assertEquals(SUSPECT, fix(6000, 120, 500, 22, 90));
        assertEquals(SUSPECT, fix(7000, 145, 500, 22, 90));
        detector.update(north,null,7500);
        assertEquals(SUSPECT, fix(8000, 168, 500, 22, 90));
        assertFalse(detector.tryStart(8000));
    }

    @Test public void noFixedCapButBackoffPersistsThroughReset() {
        depart(0);
        assertTrue(detector.tryStart(5000));
        detector.reset();
        depart(6000);
        assertFalse(detector.tryStart(11000));
        assertTrue(detector.tryStart(15000));
        long now = 15000;
        for (long delay : new long[]{10000,10000,20000,40000,60000,60000,60000,60000,60000,60000}) {
            detector.failed(now);
            for (long dt=2000;dt<=delay;dt+=2000) {
                assertEquals(OFF, fix(now+dt, 112, 500+(now+dt-11000)*.004, 4, 0));
                if (dt<delay) assertFalse(detector.tryStart(now+dt));
            }
            now+=delay;
            assertTrue(detector.tryStart(now));
        }
    }
}
