package br.com.temponocaminho.auto;

import android.Manifest;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ServiceInfo;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.SystemClock;
import java.util.LinkedHashSet;
import java.util.Set;

/**
 * A projeção não torna o telefone visível para as permissões do Android.
 * Só a atividade no telefone inicia este serviço. A tela da central faz e
 * interrompe as leituras, no mesmo processo. Todo o estado vive na thread principal.
 */
public final class LocationSession extends Service {
    private static final String CHANNEL = "clima_local";
    private static final String STOP = "br.com.temponocaminho.auto.STOP";
    private static final int ID = 7;
    private static final long MINUTE = 60_000L;
    private static final Set<Runnable> listeners = new LinkedHashSet<>();
    private static LocationSession active;
    private static int visibleScreens;
    private final Handler timer = new Handler(Looper.getMainLooper());
    private final Runnable expire = this::finishSession;
    private long idleLimit, sessionLimit;

    static boolean permitted(Context context) {
        return context.checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)
                == PackageManager.PERMISSION_GRANTED;
    }

    static boolean enabled() {
        // Handler não conta o sono profundo. Confira o prazo também ao acordar.
        if (active == null) return false;
        long now = SystemClock.elapsedRealtime();
        if (now < active.sessionLimit && now < active.idleLimit && permitted(active)) return true;
        active.timer.post(active.expire);
        return false;
    }

    static void listen(Runnable observer) { listeners.add(observer); }
    static void remove(Runnable observer) { listeners.remove(observer); }

    private static void changed() {
        for (Runnable listener : new LinkedHashSet<>(listeners)) listener.run();
    }

    static void screenVisible(boolean visible) {
        visibleScreens += visible ? 1 : -1;
        if (!enabled()) return;
        active.timer.removeCallbacks(active.expire);
        active.idleLimit = visibleScreens > 0 ? Long.MAX_VALUE : SystemClock.elapsedRealtime() + 30 * MINUTE;
        if (visibleScreens == 0) active.timer.postDelayed(active.expire, 30 * MINUTE);
    }

    static void end() {
        if (active != null) active.finishSession();
    }

    private void finishSession() {
        timer.removeCallbacksAndMessages(null);
        if (active == this) {
            active = null;
            changed();
        }
        stopForeground(STOP_FOREGROUND_REMOVE);
        stopSelf();
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent == null || STOP.equals(intent.getAction()) || !permitted(this)) {
            finishSession();
            return START_NOT_STICKY;
        }
        int options = PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT;
        PendingIntent open = PendingIntent.getActivity(this, 1,
                new Intent(this, MainActivity.class), options);
        PendingIntent stop = PendingIntent.getService(this, 2,
                new Intent(this, LocationSession.class).setAction(STOP), options);
        NotificationManager manager = getSystemService(NotificationManager.class);
        manager.createNotificationChannel(new NotificationChannel(CHANNEL,
                "Clima no Android Auto", NotificationManager.IMPORTANCE_LOW));
        Notification notification = new Notification.Builder(this, CHANNEL)
                .setSmallIcon(R.drawable.ic_cloud)
                .setContentTitle("Clima local ativado")
                .setContentText("Localização só no clima e no mapa da central.")
                .setContentIntent(open).setOngoing(true).setOnlyAlertOnce(true)
                .addAction(new Notification.Action.Builder(null, "Encerrar", stop).build()).build();
        try {
            if (Build.VERSION.SDK_INT >= 29) {
                startForeground(ID, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION);
            } else {
                startForeground(ID, notification);
            }
        } catch (SecurityException | IllegalStateException e) {
            finishSession();
            changed();
            return START_NOT_STICKY;
        }
        active = this;
        timer.removeCallbacksAndMessages(null);
        sessionLimit = SystemClock.elapsedRealtime() + 12 * 60 * MINUTE;
        idleLimit = visibleScreens > 0 ? Long.MAX_VALUE : SystemClock.elapsedRealtime() + 10 * MINUTE;
        if (visibleScreens == 0) timer.postDelayed(expire, 10 * MINUTE);
        timer.postDelayed(this::finishSession, 12 * 60 * MINUTE);
        changed();
        return START_NOT_STICKY;
    }

    @Override public void onDestroy() {
        timer.removeCallbacksAndMessages(null);
        if (active == this) {
            active = null;
            changed();
        }
        super.onDestroy();
    }

    @Override public IBinder onBind(Intent intent) { return null; }
}
