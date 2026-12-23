package app.emfalta.tablet;

import android.content.Context;
import android.os.Handler;
import android.os.Looper;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;

import org.json.JSONArray;

/** Ouve os avisos com o app fechado por uma página sem tela (web/fora.html), com o mesmo login e a mesma conexão da tela do app. */
final class Fora {
    private static Fora unica;
    private static final Handler principal = new Handler(Looper.getMainLooper());
    private final Context c;
    private WebView pagina;
    private boolean ligada;
    private int espera;

    private Fora(Context c) { this.c = c; }

    static void liga(Context c) {
        if (unica != null) return;
        unica = new Fora(c);
        // se a tela do app também está abrindo, ela vai primeiro e chama pronta(); sem a tela, abre em 20 segundos
        Fora f = unica;
        principal.postDelayed(() -> { if (unica == f && f.pagina == null) f.abre(); }, MainActivity.abrindo() ? 20000 : 0);
    }

    static void desliga() {
        if (unica != null && unica.pagina != null) unica.pagina.destroy();
        unica = null;
    }

    /** A tela do app terminou de ler o login. */
    static void pronta() { if (unica != null && unica.pagina == null) unica.abre(); }

    static boolean ligada() { return unica != null && unica.ligada; }

    /** O tablet acabou de receber a senha: lê o login de novo. */
    static void recomeca() { if (unica != null) unica.abre(); }

    /** @return falso se a página não está ligada e o "visto" precisa ir pelo outro caminho */
    static boolean visto(JSONArray l) {
        if (!ligada()) return false;
        unica.pagina.evaluateJavascript("visto(" + l + ")", null);
        return true;
    }

    /** Chamado de 15 em 15 segundos: se a página não conseguiu ligar em um minuto, tenta de novo. */
    static void confere() { if (unica != null && unica.pagina != null && !unica.ligada && ++unica.espera >= 4) unica.abre(); }

    private void abre() {
        WebView velha = pagina;
        ligada = false;
        espera = 0;
        pagina = Pagina.nova(c, new Ponte(), "fora.html", () -> { if (unica == this) { pagina = null; abre(); } });
        // o Android não pode descartar esta página por ela não ter tela
        pagina.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, false);
        if (velha != null) velha.destroy();
    }

    private final class Ponte {
        @JavascriptInterface public void recebe(String qual, String json) { principal.post(() -> { ligada = true; if (Banco.pega() != null) Banco.pega().recebe(qual, json); }); }
        @JavascriptInterface public void semLogin() { principal.post(() -> { ligada = false; espera = -1000000; }); } // só volta quando digitarem a senha
        @JavascriptInterface public void falhou(String e) { principal.post(() -> { ligada = false; espera = 0; Banco.erro = "tela: " + e; }); }
    }
}
