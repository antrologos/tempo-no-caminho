package br.com.temponocaminho.auto;

import static org.junit.Assert.*;
import java.util.Arrays;
import java.util.List;
import org.junit.Test;

public class MapProjectionTest {
    private final List<int[]> north=Arrays.asList(new int[]{0,0,0},new int[]{10000,0,11000});
    @Test public void northUpAndPerspective(){
        MapProjection m=new MapProjection(north,500,300,0,0,8,Double.NaN,true);
        assertTrue(m.perspective);
        assertEquals(250,m.gps[0],.1);
        assertTrue(m.gps[1]>150);
        assertTrue(m.atKm(5)[1]<m.gps[1]);
        assertTrue(m.vertex(1)[1]<m.atKm(5)[1]);
        m=new MapProjection(north,500,300,.05,0,15,180,false);
        assertFalse(m.perspective);
        assertEquals(5.5,m.km,.01);
        assertEquals(150,m.gps[1],.1);
    }
    @Test public void doNotFollowInvalidPositions(){
        for(double accuracy:new double[]{101,-1,Double.NaN}){
            MapProjection m=new MapProjection(north,500,300,.05,0,accuracy,90,true);
            assertFalse(m.perspective);
            assertNull(m.gps);
        }
        MapProjection m=new MapProjection(north,500,300,.05,.015,15,0,true);
        assertFalse(m.perspective);
        assertNull(m.gps);
    }
    @Test public void curvedAndReverse(){
        MapProjection m=new MapProjection(north,500,300,.05,0,20,180,true);
        assertTrue(m.vertex(0)[1]<m.gps[1]);
        assertNull(m.vertex(1));
        assertNotNull(m.crossing(0,1));
        assertTrue(m.crossing(1,0)[1]>m.gps[1]);
        MapProjection bend=new MapProjection(Arrays.asList(new int[]{0,0,0},new int[]{0,1000,1100},
                new int[]{1000,1000,2200}),500,300,0,0,5,90,true);
        assertEquals(bend.gps[0],bend.vertex(1)[0],.1);
        assertTrue(bend.vertex(2)[0]<bend.vertex(1)[0]);
    }
    @Test public void antimeridian(){
        MapProjection m=new MapProjection(Arrays.asList(new int[]{0,17990000,0},new int[]{0,-17990000,22000}),
                500,300,0,-180,10,90,true);
        assertTrue(m.near);
        assertEquals(11,m.km,.1);
    }

    @Test public void localDistanceUsesLatitudeNearCarAndRejectsInvalidLongitude(){
        List<int[]> longRoute=Arrays.asList(new int[]{8000000,0,0},new int[]{0,0,9000000});
        // Quase 2 km no equador, cerca de 350 m na latitude de partida.
        assertFalse(new MapProjection(longRoute,500,300,.01,.018,20,0,true).near);
        assertTrue(new MapProjection(longRoute,500,300,79.99,.018,20,0,true).near);
        assertFalse(new MapProjection(north,500,300,.05,360,20,0,true).near);
        assertFalse(new MapProjection(north,500,300,.05,Double.NaN,20,0,true).near);
    }

    @Test public void shortRouteKeepsNearbyFixOnScreen(){
        List<int[]> shortRoute=Arrays.asList(new int[]{0,0,0},new int[]{100,0,115});
        MapProjection m=new MapProjection(shortRoute,300,175,.0005,.004,12,0,false);
        assertNotNull(m.gps);
        assertTrue(m.gps[0]>=10 && m.gps[0]<=290);
        assertTrue(m.gps[1]>=10 && m.gps[1]<=165);
        assertTrue(m.vertex(0)[1]>m.vertex(1)[1]);
        assertArrayEquals(m.vertex(0),m.forecastPosition(0,false),.01f);
        assertArrayEquals(m.vertex(1),m.forecastPosition(0,true),.01f);
    }

    @Test public void crossingOppositeMeridianDoesNotDrawRouteThroughMiddle(){
        List<int[]> wrap=Arrays.asList(new int[]{0,0,0},new int[]{0,17990000,20010000},
                new int[]{0,-17990000,20033000});
        MapProjection m=new MapProjection(wrap,500,300,0,-90,10,90,true);
        assertFalse(m.near);
        assertTrue(m.vertex(2)[0]>m.vertex(1)[0]);
        assertTrue(new MapProjection(wrap,500,300,0,-179.95,10,90,true).near);
    }

    @Test public void farAwayLocationCannotDistortTheOverview(){
        List<int[]> diagonal=Arrays.asList(new int[]{0,0,0}, new int[]{1000,1000,1600});
        MapProjection noFix=new MapProjection(diagonal,400,240,0,0,Double.NaN,0,true);
        MapProjection far=new MapProjection(diagonal,400,240,89,130,15,0,true);
        assertArrayEquals(noFix.vertex(1),far.vertex(1),.01f);
        assertArrayEquals(noFix.vertex(0),far.vertex(0),.01f);
    }

    @Test public void nearbyRainMarkerFitsAboveOrBelowCar(){
        for(double lat:new double[]{0,.05,.1}){
            for(boolean perspective:new boolean[]{true,false}){
                MapProjection m=new MapProjection(north,175,143,lat,0,10,0,perspective);
                float y=m.labelY(m.gps[0],m.gps[1],32);
                assertTrue(y>=17 && y<=126);
                assertTrue(Math.abs(y-m.gps[1])>=44);
                assertEquals(75,m.labelY(10,75,20),.01);
            }
        }
    }
}
