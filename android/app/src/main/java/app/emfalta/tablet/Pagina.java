package app.emfalta.tablet;

import android.annotation.SuppressLint;
import android.content.Context;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import androidx.webkit.WebViewAssetLoader;

/** Abre as páginas que vêm dentro do aplicativo, e nenhuma outra. */
final class Pagina {
    static final String ENDERECO = "https://appassets.androidplatform.net/assets/";
    private Pagina() {}

    @SuppressLint({"SetJavaScriptEnabled", "JavascriptInterface"})
    static WebView nova(Context c, Object ponte, String arquivo) { return nova(c, ponte, arquivo, null); }

    /** @param sumiu o que fazer se o Android encerrar a página para liberar memória */
    @SuppressLint({"SetJavaScriptEnabled", "JavascriptInterface"})
    static WebView nova(Context c, Object ponte, String arquivo, Runnable sumiu) {
        WebView w = new WebView(c);
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setTextZoom(100); // o tamanho de letra do tablet não desmonta a tela
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        WebViewAssetLoader arquivos = new WebViewAssetLoader.Builder().addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(c)).build();
        w.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return arquivos.shouldInterceptRequest(r.getUrl()); }
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
                android.util.Log.w("EmFalta", "pagina encerrada: " + arquivo + ", travou=" + d.didCrash());
                if (sumiu == null) return false;
                v.destroy();
                sumiu.run();
                return true;
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !r.getUrl().toString().startsWith(ENDERECO); }
        });
        w.addJavascriptInterface(ponte, "Tablet");
        w.loadUrl(ENDERECO + arquivo);
        return w;
    }
}
