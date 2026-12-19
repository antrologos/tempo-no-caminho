package br.com.temponocaminho.auto;

import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Rect;
import android.graphics.RectF;
import android.location.Location;
import android.os.SystemClock;
import android.view.Surface;
import androidx.car.app.AppManager;
import androidx.car.app.CarContext;
import androidx.car.app.SurfaceCallback;
import androidx.car.app.SurfaceContainer;
import java.util.ArrayList;
import java.util.List;

/** Superfície de clima em coordenadas do plano. Não usa mapas remotos, instruções,
 * animação ou extrapolação de uma leitura GPS. */
final class WeatherMap implements SurfaceCallback {
    private final CarContext car;
    private final Runnable changed;
    private final Rect area=new Rect(), stable=new Rect();
    private Surface surface;
    private boolean running, wantCar, perspective, error, paused;
    private RoutePlan plan;
    private Location fix;
    private float density=1f;

    WeatherMap(CarContext car,Runnable changed){
        this.car=car;
        this.changed=changed;
    }
    void start(){
        running=true;
        car.getCarService(AppManager.class).setSurfaceCallback(this);
    }
    void stop(){
        running=false;
        plan=null; fix=null;
        area.setEmpty(); stable.setEmpty();
        release();
        car.getCarService(AppManager.class).setSurfaceCallback(null);
    }
    void update(RoutePlan plan,Location fix,boolean carMode){
        update(plan,fix,carMode,false);
    }
    void update(RoutePlan plan,Location fix,boolean carMode,boolean paused){
        this.paused=paused;
        this.plan=plan;
        this.fix=fix==null?null:new Location(fix);
        wantCar=carMode;
        draw();
    }
    boolean inPerspective(){return hasSurface() && perspective;}
    boolean hasSurface(){return !error && surface!=null && surface.isValid();}
    private void release(){
        if(surface!=null) surface.release();
        surface=null; perspective=false;
    }
    @Override public void onSurfaceAvailable(SurfaceContainer c){
        Surface next=c.getSurface();
        if(surface!=next) release();
        if(!running){if(next!=null) next.release();return;}
        surface=next; density=Math.max(1f,c.getDpi()/160f); draw();
        changed.run();
    }
    @Override public void onSurfaceDestroyed(SurfaceContainer c){
        if(c.getSurface()!=null && c.getSurface()!=surface) c.getSurface().release();
        release(); area.setEmpty(); stable.setEmpty();
        if(running) changed.run();
    }
    private void resize(Rect destination,Rect value){
        if(!running) return;
        boolean wasAvailable=hasSurface();
        destination.set(value);
        draw();
        if(wasAvailable!=hasSurface()) changed.run();
    }
    @Override public void onVisibleAreaChanged(Rect r){resize(area,r);}
    @Override public void onStableAreaChanged(Rect r){resize(stable,r);}
    private void draw(){
        perspective=false;
        if(!running || surface==null || !surface.isValid()) return;
        Canvas c=null;
        try{
            c=surface.lockCanvas(null);
            error=false;
            render(c);
        }catch(RuntimeException e){
            error=true;
        }finally{
            if(c!=null){
                try{surface.unlockCanvasAndPost(c);}catch(RuntimeException e){error=true;}
            }
        }
    }
    private void render(Canvas c){
        boolean night=car.isDarkMode();
        int bg=night?0xff112130:0xffedf4f4, ink=night?0xfff4f8fc:0xff132d3c;
        c.drawColor(bg);
        Rect r=new Rect(0,0,c.getWidth(),c.getHeight());
        if((!stable.isEmpty() && !r.intersect(stable)) || (!area.isEmpty() && !r.intersect(area))
                || r.width()<90 || r.height()<90){
            error=true; // A tela de texto deve informar que o mapa não está disponível.
            return;
        }
        float dp=Math.min(density,Math.min(r.height()/165f,r.width()/175f));
        c.save(); c.clipRect(r); c.translate(r.left,r.top); c.scale(dp,dp);
        float w=r.width()/dp,h=r.height()/dp-22;
        Paint pen=new Paint(Paint.ANTI_ALIAS_FLAG);
        pen.setColor(ink); pen.setTextSize(13);pen.setTextAlign(Paint.Align.CENTER);
        c.drawText("© OpenStreetMap",w/2,h+16,pen);
        long now=System.currentTimeMillis();
        if(plan==null || !plan.valid(now) || plan.path.isEmpty()){
            c.drawText("Sem plano válido",w/2,h/2,pen); c.restore();return;
        }
        c.clipRect(0,0,w,h);
        long age=fix==null?-1:SystemClock.elapsedRealtimeNanos()-fix.getElapsedRealtimeNanos();
        boolean fresh=age>=0 && age<10_000_000_000L && fix.hasAccuracy();
        MapProjection m=new MapProjection(plan.path,w,h,fresh?fix.getLatitude():0,fresh?fix.getLongitude():0,
                fresh?fix.getAccuracy():Double.NaN,
                fresh && fix.hasSpeed() && fix.getSpeed()>1.5 && fix.hasBearing()?fix.getBearing():Double.NaN,wantCar);
        perspective=m.perspective;
        Path path=new Path();
        boolean move=true;
        for(int i=0;i<plan.path.size();i++){
            float[] p=m.vertex(i);
            float[] edge=i>0 ? m.crossing(i-1,i) : null;
            if(p==null){
                if(!move && edge!=null) path.lineTo(edge[0],edge[1]);
                move=true;continue;
            }
            if(move && edge!=null){path.moveTo(edge[0],edge[1]);move=false;}
            if(move) path.moveTo(p[0],p[1]);else path.lineTo(p[0],p[1]);
            move=false;
        }
        pen.setStyle(Paint.Style.STROKE);pen.setStrokeWidth(11);
        pen.setStrokeCap(Paint.Cap.ROUND);pen.setStrokeJoin(Paint.Join.ROUND);
        pen.setColor(ink);c.drawPath(path,pen);
        pen.setColor(night?0xff436483:0xffb4c9da);pen.setStrokeWidth(6);c.drawPath(path,pen);
        pen.setStyle(Paint.Style.FILL);pen.setTextSize(16);pen.setFakeBoldText(true);
        List<RectF> taken=new ArrayList<>();
        int count=0;
        for(RoutePlan.Point point:plan.rows){
            if(paused || plan.away || plan.pending) break;
            if(point.time<now || (perspective && point.km+.5<m.km)) continue;
            float[] p=m.forecastPosition(point.km,point==plan.rows.get(plan.rows.size()-1));
            if(p==null || p[0]<0 || p[0]>w || p[1]<0 || p[1]>h) continue;
            String label=point.chance<0?"Sem dado":point.chance+"%";
            float half=pen.measureText(label)*.5f+10;
            float x=Math.max(half,Math.min(w-half,p[0]));
            float y=m.labelY(x,p[1],half);
            RectF bounds=new RectF(x-half,y-16,x+half,y+16);
            boolean clash=false;
            for(RectF other:taken) if(RectF.intersects(bounds,other)){clash=true;break;}
            if(clash) continue;
            if(Math.abs(y-p[1])>16){
                pen.setColor(ink); pen.setStrokeWidth(2);
                c.drawLine(p[0],p[1],x,y,pen);
            }
            pen.setColor(point.chance<0?0xff465562:point.chance>=60?0xff003b7e:0xff04688a);
            c.drawRoundRect(bounds,9,9,pen);
            pen.setColor(Color.WHITE);c.drawText(label,x,y+5,pen);
            bounds.inset(-6,-5);taken.add(bounds);
            if(++count==4) break;
        }
        if(m.gps!=null){
            float x=m.gps[0],y=m.gps[1];
            if(perspective) vehicle(c,pen,x,y);
            else{pen.setColor(Color.WHITE);c.drawCircle(x,y,10,pen);
                pen.setColor(0xff095fd2);c.drawCircle(x,y,7,pen);}
        }
        c.restore();
    }
    private static void vehicle(Canvas c,Paint p,float x,float y){
        c.save();c.translate(x,y);
        p.setColor(0xff102136);c.drawRoundRect(-16,8,16,17,3,3,p);
        p.setColor(Color.WHITE);c.drawRoundRect(-20,-10,20,14,6,6,p);
        c.drawRoundRect(-15,-20,15,1,5,5,p);
        p.setColor(0xff1567d1);c.drawRoundRect(-18,-8,18,12,5,5,p);
        c.drawRoundRect(-13,-18,13,0,5,5,p);
        p.setColor(0xff132b46);c.drawRoundRect(-11,-14,11,-6,2,2,p);
        p.setColor(0xffff554c);c.drawRect(-16,0,-8,5,p);c.drawRect(8,0,16,5,p);
        p.setColor(Color.WHITE);c.drawRect(-5,4,5,8,p);
        c.restore();
    }
}
