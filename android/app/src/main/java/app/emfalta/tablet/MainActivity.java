package app.emfalta.tablet;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;

/** A tela do app. É a mesma página web/index.html. */
public class MainActivity extends Activity {
    private static boolean naTela, dentro;
    private WebView pagina;

    /** Verdadeiro quando a página está aberta com alguém dentro: aí ela mesma mostra o pop-up. */
    static boolean cuida() { return naTela && dentro; }

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        dentro = false;
        pagina = Pagina.nova(this, new Ponte(), "index.html");
        setContentView(pagina);
        Servico.liga(this);
        if (!PermissoesActivity.tudoCerto(this)) startActivity(new Intent(this, PermissoesActivity.class));
    }

    @Override protected void onResume() { super.onResume(); naTela = true; Servico.liga(this); }
    @Override protected void onPause() { naTela = false; super.onPause(); }
    @Override protected void onDestroy() { dentro = false; pagina.destroy(); super.onDestroy(); }
    @Override public void onBackPressed() { moveTaskToBack(true); } // voltar não fecha a sessão do garçom

    private final class Ponte {
        /** A tela e a parte que trabalha com o app fechado têm logins separados: a página pergunta se o de fora está valendo. */
        @JavascriptInterface public boolean ligado() { return Fora.ligada() || (Banco.pega() != null && Banco.pega().ativado()); }
        @JavascriptInterface public void ativar(String email, String senha) { naTelaPrincipal(b -> { b.ativa(email, senha); Fora.recomeca(); }); }
        @JavascriptInterface public void entrou(String nome) { runOnUiThread(() -> { dentro = true; naTelaPrincipal(b -> b.nome(nome)); }); }
        @JavascriptInterface public void saiu() { dentro = false; }
        @JavascriptInterface public void esqueceu() { naTelaPrincipal(b -> b.nome(null)); }
        @JavascriptInterface public void tocar() { runOnUiThread(() -> Alerta.toca(MainActivity.this)); }
    }

    private interface ComBanco { void faz(Banco b); }
    private void naTelaPrincipal(ComBanco f) { runOnUiThread(() -> { if (Banco.pega() != null) f.faz(Banco.pega()); }); }
}
