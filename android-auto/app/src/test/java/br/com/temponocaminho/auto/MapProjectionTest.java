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
}
