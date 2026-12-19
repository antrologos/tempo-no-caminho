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
        boolean valid = accuracy >= 0 && accuracy <= 100 && lat >= -90 && lat <= 90
                && lon >= -180 && lon <= 180;
        // A escala para testar o afastamento é a do GPS, mesmo se a origem
        // ficar milhares de quilômetros ao norte ou ao sul do carro.
        double metersPerDeg=111320*Math.max(.000001,Math.cos(Math.toRadians(valid?lat:refLat)));
        double gy=(lat-refLat)*110540, gx=0;
        double minX=0,minY=0,maxX=0,maxY=0;
        double best=Double.POSITIVE_INFINITY, along=0, course=0;
        double previousLon=refLon;
        for(int i=0;i<n;i++){
            int[] point=path.get(i);
            // Desembrulhar a longitude trecho a trecho, sem desenhar saltos de 360°.
            double currentLon=previousLon+wrap(point[1]/1e5-previousLon);
            x[i]=(currentLon-refLon)*metersPerDeg;
            y[i]=(point[0]/1e5-refLat)*110540;
            minX=Math.min(minX,x[i]); maxX=Math.max(maxX,x[i]);
            minY=Math.min(minY,y[i]); maxY=Math.max(maxY,y[i]);
            double midLon=.5*(currentLon+previousLon);
            previousLon=currentLon;
            if(i==0 || !valid) continue;
            double dx=x[i]-x[i-1], dy=y[i]-y[i-1], d2=dx*dx+dy*dy;
            if(d2<1e-8) continue;
            double localX=(midLon-refLon+wrap(lon-midLon))*metersPerDeg;
            double f=Math.max(0,Math.min(1,((localX-x[i-1])*dx+(gy-y[i-1])*dy)/d2));
            double distance=Math.hypot(localX-x[i-1]-dx*f,gy-y[i-1]-dy*f);
            if(distance<best){
                int initial=path.get(i-1)[2];
                gx=localX; best=distance; course=Math.atan2(dx,dy); along=initial+f*(point[2]-initial);
            }
        }
        near=valid && best<=800;
        km=along/1000;
        perspective=near && wantCar;
        if(perspective){
            centerX=gx; centerY=gy;
            if(Double.isFinite(heading)) course=Math.toRadians(heading);
            cosine=Math.cos(course); sine=Math.sin(course);
            range=Math.min(18000,Math.max(3000,path.get(n-1)[2]/5.0));
        }else{
            // Fora da rota, uma leitura distante não deve deformar o esquema.
            double middleLat=refLat+.5*(minY+maxY)/110540;
            double factor=111320*Math.max(.000001,Math.cos(Math.toRadians(middleLat)))/metersPerDeg;
            for(int i=0;i<n;i++) x[i]*=factor;
            minX*=factor; maxX*=factor; gx*=factor;
            if(near){
                minX=Math.min(minX,gx); maxX=Math.max(maxX,gx);
                minY=Math.min(minY,gy); maxY=Math.max(maxY,gy);
            }
            centerX=(minX+maxX)*.5; centerY=(minY+maxY)*.5;
            scale=.76*Math.min(w/Math.max(30,maxX-minX),h/Math.max(30,maxY-minY));
        }
        gps=near ? project(gx,gy) : null;
    }
    final float[] gps;
    private static double wrap(double a){ return a-360*Math.floor((a+180)/360); }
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
    // Em rotas curtas a chegada e o carro podem ocupar quase o mesmo pixel.
    // Reserve espaço para o marcador do carro sem esconder a previsão inteira.
    float labelY(float x,float y,float halfWidth){
        float center=Math.max(17,Math.min((float)h-17,y));
        if(gps!=null && Math.abs(gps[0]-x)<26+halfWidth && Math.abs(gps[1]-center)<44){
            center=gps[1]>=66 ? gps[1]-49 : gps[1]+49;
        }
        return center;
    }
    float[] forecastPosition(int km,boolean arrival){
        // O último km é arredondado. Na chegada temos o vértice exato,
        // inclusive em trajetos de menos de 500 m com km final igual a zero.
        return arrival ? vertex(path.size()-1) : atKm(km);
    }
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
