package app.emfalta.tablet;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Typeface;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Segurar o dedo no ícone do app > "Testar avisos". Mostra em que ponto o aviso está parando. */
public class TesteActivity extends Activity {
    private final Handler relogio = new Handler(Looper.getMainLooper());
    private TextView lista;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        Servico.liga(this);
        int m = (int) (24 * getResources().getDisplayMetrics().density);
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(m, m, m, m);
        l.setGravity(Gravity.CENTER_VERTICAL);
        TextView t = new TextView(this);
        t.setText("Testar avisos");
        t.setTextSize(30);
        t.setTextColor(0xFFFFFFFF);
        t.setTypeface(t.getTypeface(), Typeface.BOLD);
        l.addView(t);
        lista = new TextView(this);
        lista.setTextSize(18);
        lista.setTextColor(0xFFFFFFFF);
        lista.setLineSpacing(0, 1.25f);
        lista.setPadding(0, m / 2, 0, m);
        l.addView(lista);
        Button bt = new Button(this);
        bt.setText("Mostrar um pop-up de teste em 10 segundos");
        bt.setAllCaps(false);
        bt.setTextSize(20);
        bt.setMinHeight(m * 3);
        bt.setOnClickListener(v -> {
            new Handler(Looper.getMainLooper()).postDelayed(() -> { if (Banco.pega() != null) Banco.pega().testa(); }, 10000);
            Intent casa = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(casa); // vai para a tela inicial sozinho
        });
        l.addView(bt);
        ScrollView s = new ScrollView(this);
        s.setFillViewport(true);
        s.addView(l);
        setContentView(s);
    }

    @Override protected void onResume() { super.onResume(); atualiza.run(); }
    @Override protected void onPause() { relogio.removeCallbacks(atualiza); super.onPause(); }

    private final Runnable atualiza = new Runnable() { @Override public void run() { lista.setText(texto()); relogio.postDelayed(this, 1000); } };

    private static String sim(boolean v) { return v ? "SIM" : "NÃO"; }
    private static String hora(long t) { return t == 0 ? "nunca" : new SimpleDateFormat("HH:mm:ss", new Locale("pt", "BR")).format(new Date(t)); }

    private String texto() {
        Banco b = Banco.pega();
        Regras.Pendente p = b == null ? null : b.pendente();
        String versao = "?";
        try { versao = getPackageManager().getPackageInfo(getPackageName(), 0).versionName; } catch (Exception ignored) { }
        return "1. Pode aparecer sobre outros apps: " + sim(PermissoesActivity.porCima(this))
                + "\n2. Pode mostrar notificações: " + sim(PermissoesActivity.notifica(this))
                + "\n3. Bateria sem restrição: " + sim(PermissoesActivity.bateria(this))
                + "\n4. Trabalhando com o app fechado: " + (Servico.desde == 0 ? "NÃO" : "SIM, desde " + hora(Servico.desde))
                + "\n5. Recebendo avisos: " + (Fora.ligada() ? "SIM" : b != null && b.ativado() ? "SIM, pelo caminho reserva" : "NÃO")
                + "\n6. Último contato com o banco: " + hora(Banco.contato)
                + "\n7. Garçom neste tablet: " + (b == null || b.nome() == null ? "ninguém" : b.nome())
                + "\n8. Avisos esperando: " + (p == null ? 0 : p.avisos.size())
                + "\n9. Último pop-up: " + (Servico.tentou == 0 ? "" : hora(Servico.tentou) + ", ") + Servico.como
                + "\n10. Silenciado pelo gerente: " + sim(b != null && b.silenciado())
                + (Banco.erro.isEmpty() ? "" : "\nErro: " + Banco.erro)
                + "\n\nVersão " + versao + ", Android " + Build.VERSION.RELEASE + ", " + Build.MODEL + ", agora " + hora(System.currentTimeMillis());
    }
}
