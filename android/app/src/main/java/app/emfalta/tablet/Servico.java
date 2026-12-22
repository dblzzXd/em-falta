package app.emfalta.tablet;

import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.provider.Settings;
import android.util.Log;

import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** Fica ligado o tempo todo. Quando chega um aviso, abre o pop-up por cima do que estiver na tela. */
public class Servico extends Service {
    private static final int LIGADO = 1, AVISO = 2;
    private static final long INTERVALO = 15000;
    private static final int VEZES = 40; // insiste por 10 minutos, de 15 em 15 segundos, até tocarem em Entendi

    private final Handler relogio = new Handler(Looper.getMainLooper());
    private Set<String> mostrados = new HashSet<>();
    private int repete;

    static void liga(Context c) {
        try { c.startForegroundService(new Intent(c, Servico.class)); } catch (Exception e) { Log.w("EmFalta", "servico", e); }
    }

    @Override public void onCreate() {
        super.onCreate();
        PendingIntent abre = PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
        Notification n = new Notification.Builder(this, Aplicativo.CANAL_LIGADO).setSmallIcon(R.drawable.aviso_peq)
                .setContentTitle("Em falta está ligado").setContentText("Os avisos aparecem por cima dos outros apps.").setContentIntent(abre).setOngoing(true).build();
        if (Build.VERSION.SDK_INT >= 34) startForeground(LIGADO, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE);
        else startForeground(LIGADO, n);
        if (Banco.pega() != null) Banco.pega().aoMudar(this::confere);
        confere();
        relogio.postDelayed(tique, INTERVALO);
    }

    @Override public int onStartCommand(Intent i, int f, int id) { return START_STICKY; }
    @Override public IBinder onBind(Intent i) { return null; }

    @Override public void onDestroy() {
        relogio.removeCallbacksAndMessages(null);
        if (Banco.pega() != null) Banco.pega().aoMudar(null);
        super.onDestroy();
    }

    private final Runnable tique = new Runnable() {
        @Override public void run() {
            relogio.postDelayed(this, INTERVALO);
            Banco b = Banco.pega();
            // se alguém saiu do pop-up sem tocar em Entendi, ele volta
            if (b != null && b.pendente() != null && repete > 0 && !MainActivity.cuida()) { repete--; mostra(b.pendente().tipo.equals("falta")); }
        }
    };

    private void confere() {
        Banco b = Banco.pega();
        Regras.Pendente p = b == null ? null : b.pendente();
        if (p == null) {
            mostrados.clear();
            repete = 0;
            getSystemService(NotificationManager.class).cancel(AVISO);
            PopActivity.fecha();
            return;
        }
        Set<String> agora = new HashSet<>();
        for (Map<String, Object> a : p.avisos) agora.add(p.tipo + a.get("id") + a.get("rev") + a.get("em"));
        boolean novo = !mostrados.containsAll(agora);
        mostrados = agora;
        if (novo) repete = VEZES;
        if (MainActivity.cuida()) { PopActivity.fecha(); return; } // a própria tela do app já mostra o pop-up
        if (novo || !PopActivity.atualiza()) mostra(novo);
    }

    private void mostra(boolean comSom) {
        if (comSom) Alerta.toca(this);
        if (PopActivity.atualiza()) return;
        Intent i = new Intent(this, PopActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_NO_ANIMATION);
        if (Settings.canDrawOverlays(this)) {
            try { startActivity(i); return; } catch (Exception e) { Log.w("EmFalta", "pop", e); }
        }
        // sem a permissão "aparecer sobre outros apps", cai numa notificação comum
        PendingIntent pi = PendingIntent.getActivity(this, 1, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        Regras.Pendente p = Banco.pega().pendente();
        StringBuilder itens = new StringBuilder();
        for (Map<String, Object> a : p.avisos) itens.append(itens.length() == 0 ? "" : ", ").append(a.get("item"));
        getSystemService(NotificationManager.class).notify(AVISO, new Notification.Builder(this, Aplicativo.CANAL_AVISO).setSmallIcon(R.drawable.aviso_peq)
                .setContentTitle(p.tipo.equals("falta") ? "Estamos sem " + itens : "Voltou: " + itens).setContentText("Toque para ver.")
                .setCategory(Notification.CATEGORY_ALARM).setContentIntent(pi).setFullScreenIntent(pi, true).setAutoCancel(true).build());
    }
}
