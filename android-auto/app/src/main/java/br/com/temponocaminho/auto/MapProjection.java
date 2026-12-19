package br.com.temponocaminho.auto;

import java.util.List;

/** Projeção local do esquema. O km do plano vem da distância da rota,
 * nunca da distância em linha reta entre dois pontos simplificados. */
final class MapProjection {
    private final double[] x,y;
    private final List<int[]> path;
    private final double w,h;
    private double centerX, centerY, scale, cosine, sine, range;
    final boolean perspective;
    final boolean near;
    final double km;

    MapProjection(List<int[]> path, double width, double height,
                  double lat, double lon, double accuracy, double heading, boolean wantCar) {
        this.path=path;
        w=width; h=height;
        int n=path.size();
        x=new double[n]; y=new double[n];
        double refLat=path.get(0)[0]/1e5, refLon=path.get(0)[1]/1e5;
        double metersPerDeg=111320*Math.max(.01,Math.cos(Math.toRadians(refLat)));
        double gx=wrap(lon-refLon)*metersPerDeg, gy=(lat-refLat)*110540;
        double minX=0,minY=0,maxX=0,maxY=0;
        double best=Double.POSITIVE_INFINITY, along=0, course=0;
        for(int i=0;i<n;i++){
            int[] point=path.get(i);
            x[i]=wrap(point[1]/1e5-refLon)*metersPerDeg;
            y[i]=(point[0]/1e5-refLat)*110540;
            minX=Math.min(minX,x[i]); maxX=Math.max(maxX,x[i]);
            minY=Math.min(minY,y[i]); maxY=Math.max(maxY,y[i]);
            if(i==0) continue;
            double dx=x[i]-x[i-1], dy=y[i]-y[i-1], d2=dx*dx+dy*dy;
            if(d2<1) continue;
            double f=Math.max(0,Math.min(1,((gx-x[i-1])*dx+(gy-y[i-1])*dy)/d2));
            double distance=Math.hypot(gx-x[i-1]-dx*f,gy-y[i-1]-dy*f);
            if(distance<best){
                int initial=path.get(i-1)[2];
                best=distance; course=Math.atan2(dx,dy); along=initial+f*(point[2]-initial);
            }
        }
        near=Double.isFinite(accuracy) && accuracy>=0 && accuracy<=100 && best<=800;
        km=along/1000;
        perspective=near && wantCar;
        if(perspective){
            centerX=gx; centerY=gy;
            if(Double.isFinite(heading)) course=Math.toRadians(heading);
            cosine=Math.cos(course); sine=Math.sin(course);
            range=Math.min(18000,Math.max(3000,path.get(n-1)[2]/5.0));
        }else{
            centerX=(minX+maxX)*.5; centerY=(minY+maxY)*.5;
            scale=.76*Math.min(w/Math.max(30,maxX-minX),h/Math.max(30,maxY-minY));
        }
        gps=near ? project(gx,gy) : null;
    }
    final float[] gps;
    private static double wrap(double a){ return (a+540)%360-180; }
    private float[] project(double east,double north){
        double dx=east-centerX,dy=north-centerY;
        if(!perspective) return new float[]{(float)(w*.5+dx*scale),(float)(h*.5-dy*scale)};
        double right=dx*cosine-dy*sine, forward=dx*sine+dy*cosine;
        // O plano de corte impede que o que ficou atrás reapareça no horizonte.
        if(forward < -.18*range) return null;
        double z=1+forward/range;
        return new float[]{(float)(w*.5+right*h*1.35/(range*z)),(float)(h*(.76-.68*forward/(range*z)))};
    }
    // A aresta que cruza o limite atrás do carro ainda tem uma parte visível.
    float[] crossing(int a,int b){
        if(!perspective) return null;
        double u=(x[a]-centerX)*sine+(y[a]-centerY)*cosine;
        double v=(x[b]-centerX)*sine+(y[b]-centerY)*cosine;
        double cut=-.18*range;
        if((u<cut)==(v<cut)) return null;
        double f=Math.min(1,Math.max(0,(cut+1e-6-u)/(v-u)));
        return project(x[a]+f*(x[b]-x[a]),y[a]+f*(y[b]-y[a]));
    }
    float[] vertex(int i){return project(x[i],y[i]);}
    float[] atKm(int km){
        int d=km*1000;
        for(int i=1;i<path.size();i++){
            int prev=path.get(i-1)[2],end=path.get(i)[2];
            if(d<=end){
                double f=Math.max(0,(d-prev)/(double)(end-prev));
                return project(x[i-1]+f*(x[i]-x[i-1]),y[i-1]+f*(y[i]-y[i-1]));
            }
        }
        return vertex(path.size()-1);
    }
}
