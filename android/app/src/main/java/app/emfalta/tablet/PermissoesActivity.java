package app.emfalta.tablet;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.NotificationManager;
import android.content.Context;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.PowerManager;
import android.provider.Settings;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** Só aparece enquanto faltar liberar alguma coisa no tablet. */
public class PermissoesActivity extends Activity {
    static boolean porCima(Context c) { return Settings.canDrawOverlays(c); }
    static boolean notifica(Context c) { return c.getSystemService(NotificationManager.class).areNotificationsEnabled(); }
    static boolean bateria(Context c) { return c.getSystemService(PowerManager.class).isIgnoringBatteryOptimizations(c.getPackageName()); }
    static boolean tudoCerto(Context c) { return porCima(c) && notifica(c) && bateria(c); }

    @Override protected void onResume() {
        super.onResume();
        if (tudoCerto(this)) { finish(); return; }
        desenha();
    }

    private void desenha() {
        int m = (int) (24 * getResources().getDisplayMetrics().density);
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setGravity(Gravity.CENTER);
        l.setPadding(m, m, m, m);
        texto(l, "Preparar o tablet", 34, true);
        texto(l, "Toque em cada botão amarelo e libere. É só na primeira vez.", 19, false);
        botao(l, "1. Aparecer sobre outros apps", porCima(this), () -> abre(Settings.ACTION_MANAGE_OVERLAY_PERMISSION));
        botao(l, "2. Mostrar notificações", notifica(this), this::pedeNotificacao);
        botao(l, "3. Bateria sem restrição", bateria(this), this::pedeBateria);
        Button depois = new Button(this);
        depois.setText("Deixar para depois");
        depois.setAllCaps(false);
        depois.setTextColor(0xFFFFFFFF);
        depois.setBackgroundColor(0);
        depois.setOnClickListener(v -> finish());
        l.addView(depois);
        ScrollView s = new ScrollView(this);
        s.setFillViewport(true);
        s.addView(l);
        setContentView(s);
    }

    private void texto(LinearLayout l, String t, int tam, boolean forte) {
        TextView v = new TextView(this);
        v.setText(t);
        v.setTextSize(tam);
        v.setTextColor(0xFFFFFFFF);
        v.setGravity(Gravity.CENTER);
        if (forte) v.setTypeface(v.getTypeface(), android.graphics.Typeface.BOLD);
        v.setPadding(0, 0, 0, 32);
        l.addView(v);
    }

    private void botao(LinearLayout l, String t, boolean feito, Runnable r) {
        Button b = new Button(this);
        b.setText(feito ? t + ": pronto" : t);
        b.setAllCaps(false);
        b.setTextSize(20);
        b.setTextColor(feito ? 0xFFFFFFFF : 0xFF1B1110);
        b.setBackgroundTintList(ColorStateList.valueOf(feito ? 0xFF1E6B3A : 0xFFFFD91A));
        b.setMinHeight((int) (64 * getResources().getDisplayMetrics().density));
        b.setOnClickListener(v -> { if (!feito) r.run(); });
        l.addView(b, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT));
    }

    private void abre(String acao) {
        try { startActivity(new Intent(acao, Uri.parse("package:" + getPackageName()))); }
        catch (Exception e) { startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + getPackageName()))); }
    }

    private void pedeNotificacao() {
        if (Build.VERSION.SDK_INT >= 33 && (shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS) || !getPreferences(MODE_PRIVATE).getBoolean("pediu", false))) {
            getPreferences(MODE_PRIVATE).edit().putBoolean("pediu", true).apply();
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1);
        } else {
            startActivity(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName()));
        }
    }

    @SuppressLint("BatteryLife")
    private void pedeBateria() { abre(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS); }
}
