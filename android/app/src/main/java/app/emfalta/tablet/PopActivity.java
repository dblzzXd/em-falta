package app.emfalta.tablet;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;

/** O pop-up por cima dos outros apps. Desenha web/pop.html, com o mesmo visual do pop-up do app. */
public class PopActivity extends Activity {
    private static PopActivity aberta;
    private WebView pagina;
    private boolean pronta;

    /** @return falso se o pop-up não está na tela e precisa ser aberto */
    static boolean atualiza() {
        if (aberta == null) return false;
        aberta.desenha();
        return true;
    }
    static void fecha() { if (aberta != null) aberta.finish(); }

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Banco.pega() == null || Banco.pega().pendente() == null) { finish(); return; }
        pagina = Pagina.nova(this, new Ponte(), "pop.html", () -> { pagina = null; pronta = false; finish(); });
        pagina.setBackgroundColor(Color.TRANSPARENT);
        setContentView(pagina);
    }

    @Override protected void onStart() { super.onStart(); aberta = this; Servico.como = "abriu"; desenha(); }
    @Override protected void onStop() { if (aberta == this) aberta = null; super.onStop(); }
    @Override protected void onDestroy() { if (aberta == this) aberta = null; if (pagina != null) pagina.destroy(); super.onDestroy(); }
    @Override public void onBackPressed() {} // só fecha com Entendi

    private void desenha() {
        Banco b = Banco.pega();
        String d = b == null ? null : b.dados();
        if (d == null) { finish(); return; }
        if (pronta && pagina != null) pagina.evaluateJavascript("mostra(" + d.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029") + ")", null);
    }

    private final class Ponte {
        @JavascriptInterface public void pronto() { runOnUiThread(() -> { pronta = true; desenha(); }); }
        @JavascriptInterface public void entendi() { runOnUiThread(() -> { if (Banco.pega() != null) Banco.pega().entendi(); if (Banco.pega() == null || Banco.pega().pendente() == null) finish(); }); }
    }
}
