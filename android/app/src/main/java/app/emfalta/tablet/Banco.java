package app.emfalta.tablet;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;

import com.google.firebase.auth.FirebaseAuth;
import com.google.firebase.auth.FirebaseAuthInvalidCredentialsException;
import com.google.firebase.firestore.DocumentSnapshot;
import com.google.firebase.firestore.FieldPath;
import com.google.firebase.firestore.FirebaseFirestore;
import com.google.firebase.firestore.ListenerRegistration;
import com.google.firebase.firestore.MetadataChanges;
import com.google.firebase.firestore.Query;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.text.Normalizer;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Ouve os avisos em tempo real, mesmo com a tela do app fechada. Tudo roda na thread principal. */
final class Banco {
    private static Banco unico;
    static Banco liga(Context c) { if (unico == null) unico = new Banco(c.getApplicationContext()); return unico; }
    /** null quando o Firebase ainda não foi configurado */
    static Banco pega() { return unico; }

    interface Ouvinte { void mudou(); }

    private final SharedPreferences guarda;
    private final Handler relogio = new Handler(Looper.getMainLooper());
    private final List<ListenerRegistration> ouvindo = new ArrayList<>();
    private Map<String, Map<String, Object>> falta = new HashMap<>(), geral = new HashMap<>(), volta = new HashMap<>();
    private final Map<String, String> fotos = new HashMap<>(), trocas = new HashMap<>();
    private long lembrete;
    private Regras.Pendente atual;
    private Ouvinte ouvinte;
    /** para a tela "Testar avisos" */
    static long contato; // último contato com o servidor
    static long contatoTela; // idem, pela página sem tela
    static String erro = "";
    private boolean teste;

    private Banco(Context c) {
        guarda = c.getSharedPreferences("tablet", Context.MODE_PRIVATE);
        FirebaseAuth.getInstance().addAuthStateListener(a -> { if (a.getCurrentUser() != null) ouve(); else para(); });
    }

    void aoMudar(Ouvinte o) { ouvinte = o; }
    boolean ativado() { return FirebaseAuth.getInstance().getCurrentUser() != null; }
    String nome() { return guarda.getString("nome", null); }
    void nome(String n) {
        String deQuem = n != null ? n : nome();
        SharedPreferences.Editor e = guarda.edit().putString("nome", n);
        if (deQuem != null) e.putString("ultimo", deQuem); // depois de "Sair" o tablet ainda é dessa pessoa para o silêncio
        e.apply();
        recalcula();
    }

    void ouvir(String t) { guarda.edit().putString("dispensa", t).apply(); }
    private void mudos(JSONArray l) { guarda.edit().putString("mudos", l.toString()).apply(); }

    /** O gerente silenciou a pessoa deste tablet, e ela não entrou no app depois disso. */
    boolean silenciado() {
        String n = nome() != null ? nome() : guarda.getString("ultimo", null);
        try {
            JSONArray l = new JSONArray(guarda.getString("mudos", "[]"));
            for (int i = 0; i < l.length(); i++) if (l.getJSONObject(i).optString("n").equals(n)) return !l.getJSONObject(i).optString("t").equals(guarda.getString("dispensa", "0"));
        } catch (JSONException e) { Log.w("EmFalta", "mudos", e); }
        return false;
    }
    /** No aparelho do gerente, "Sair" silencia: o pop-up só aparece enquanto ele está dentro. */
    void gerente(boolean g) { guarda.edit().putBoolean("gerente", g).apply(); recalcula(); }
    private boolean calado() { return nome() == null && guarda.getBoolean("gerente", false); }
    Regras.Pendente pendente() { return atual; }

    /** Um aviso de mentira, só neste tablet: não grava nada no banco. */
    void testa() { teste = true; recalcula(); }

    private int vez;
    /** Entra na conta dos tablets e insiste de 10 em 10 segundos até conseguir, mesmo se a rede travar sem responder. */
    void ativa(String email, String senha) { entra(email, senha, ++vez); }

    private void entra(String email, String senha, int v) {
        FirebaseAuth.getInstance().signInWithEmailAndPassword(email, senha).addOnFailureListener(e -> {
            Log.w("EmFalta", "ativar", e);
            erro = "login: " + e.getMessage();
            if (e instanceof FirebaseAuthInvalidCredentialsException && v == vez) vez++; // senha errada: não insiste
        });
        relogio.postDelayed(() -> { if (v == vez && !ativado()) entra(email, senha, v); }, 10000);
    }

    private void para() { for (ListenerRegistration r : ouvindo) r.remove(); ouvindo.clear(); }

    /** Se uma escuta cai (sem permissão, por exemplo), recomeça todas em 15 segundos. */
    private void caiu(Exception e) {
        Log.w("EmFalta", "escuta", e);
        erro = "banco: " + (e == null ? "sem resposta" : e.getMessage());
        relogio.removeCallbacks(religa);
        relogio.postDelayed(religa, 15000);
    }
    private final Runnable religa = () -> { if (ativado()) ouve(); };

    private void ouve() {
        para();
        FirebaseFirestore fs = FirebaseFirestore.getInstance();
        ouvindo.add(fs.collection("avisos").whereEqualTo("status", "falta").limit(300).addSnapshotListener((s, e) -> {
            if (e != null || s == null) { caiu(e); return; }
            if (!s.getMetadata().isFromCache()) contato = System.currentTimeMillis(); else if (contatoTela > 0) return;
            falta = mapa(s.getDocuments()); recalcula();
        }));
        ouvindo.add(fs.collection("avisos").orderBy("voltouEm", Query.Direction.DESCENDING).limit(60).addSnapshotListener((s, e) -> {
            if (e != null || s == null) { caiu(e); return; }
            if (s.getMetadata().isFromCache() && contatoTela > 0) return;
            volta = mapa(s.getDocuments()); recalcula();
        }));
        ouvindo.add(fs.collection("avisos").whereEqualTo("status", "aviso").limit(50).addSnapshotListener((s, e) -> {
            if (e != null || s == null) { caiu(e); return; }
            if (s.getMetadata().isFromCache() && contatoTela > 0) return;
            geral = mapa(s.getDocuments()); recalcula();
        }));
        ouvindo.add(fs.document("config/lembrete").addSnapshotListener(MetadataChanges.INCLUDE, (d, e) -> {
            if (e != null || d == null) { caiu(e); return; }
            if (!d.getMetadata().isFromCache()) { contato = System.currentTimeMillis(); erro = ""; }
            lembrete = Regras.numero(d.get("em")); recalcula();
        }));
        ouvindo.add(fs.document("config/equipe").addSnapshotListener(MetadataChanges.INCLUDE, (d, e) -> {
            if (e != null || d == null) { caiu(e); return; }
            if (d.getMetadata().isFromCache()) return; // sem internet vale o último que o tablet guardou
            JSONArray m = new JSONArray();
            Object l = d.get("mudos");
            if (l instanceof List) for (Object o : (List<?>) l) if (o instanceof Map) m.put(new JSONObject((Map<?, ?>) o));
            mudos(m); recalcula();
        }));
        ouvindo.add(fs.document("config/trocas").addSnapshotListener((d, e) -> {
            if (e != null || d == null) { caiu(e); return; }
            trocas.clear();
            Object l = d.get("l");
            if (l instanceof List) for (Object o : (List<?>) l) if (o instanceof Map) trocas.put(String.valueOf(((Map<?, ?>) o).get("i")), String.valueOf(((Map<?, ?>) o).get("t")));
            recalcula();
        }));
        ouvindo.add(fs.collection("config/fotos/pessoas").limit(60).addSnapshotListener((s, e) -> {
            if (e != null || s == null) { caiu(e); return; }
            fotos.clear();
            for (DocumentSnapshot d : s.getDocuments()) { String f = d.getString("f"); if (f != null && f.startsWith("data:image/")) fotos.put(d.getId(), f); }
            recalcula();
        }));
    }

    private static Map<String, Map<String, Object>> mapa(List<DocumentSnapshot> l) {
        Map<String, Map<String, Object>> m = new HashMap<>();
        for (DocumentSnapshot d : l) { Map<String, Object> a = d.getData(); if (a != null) { a.put("id", d.getId()); m.put(d.getId(), a); } }
        return m;
    }

    private Set<String> fechados() { return new HashSet<>(guarda.getStringSet("fechados", new HashSet<>())); }

    private void recalcula() {
        Map<String, Map<String, Object>> todos = new HashMap<>(volta);
        todos.putAll(falta);
        todos.putAll(geral);
        atual = calado() || silenciado() ? null : Regras.pendente(new ArrayList<>(todos.values()), nome(), lembrete, fechados(), System.currentTimeMillis());
        if (teste) {
            Map<String, Object> a = new HashMap<>();
            a.put("id", "teste"); a.put("item", "TESTE"); a.put("quem", nome() == null ? "Teste" : nome()); a.put("em", System.currentTimeMillis()); a.put("status", "falta");
            atual = new Regras.Pendente("falta", new ArrayList<>(java.util.Collections.singletonList(a)));
        }
        if (ouvinte != null) ouvinte.mudou();
    }

    /** Dados vindos da página sem tela. Vale sempre o que chegou por último, por qualquer um dos dois caminhos. */
    void recebe(String qual, String json) {
        try {
            if (qual.equals("falta") || qual.equals("volta") || qual.equals("geral")) {
                Map<String, Map<String, Object>> m = new HashMap<>();
                JSONArray l = new JSONArray(json);
                for (int i = 0; i < l.length(); i++) m.put(l.getJSONObject(i).getString("id"), comoMapa(l.getJSONObject(i)));
                if (qual.equals("falta")) falta = m; else if (qual.equals("geral")) geral = m; else volta = m;
            } else if (qual.equals("lembrete")) {
                lembrete = new JSONObject(json).optLong("em");
            } else if (qual.equals("equipe")) {
                mudos(new JSONObject(json).getJSONArray("mudos"));
            } else if (qual.equals("trocas")) {
                trocas.clear();
                JSONArray l = new JSONArray(json);
                for (int i = 0; i < l.length(); i++) trocas.put(l.getJSONObject(i).optString("i"), l.getJSONObject(i).optString("t"));
            } else if (qual.equals("fotos")) {
                fotos.clear();
                JSONArray l = new JSONArray(json);
                for (int i = 0; i < l.length(); i++) { String f = l.getJSONObject(i).optString("f"); if (f.startsWith("data:image/")) fotos.put(l.getJSONObject(i).getString("id"), f); }
            }
            contato = contatoTela = System.currentTimeMillis();
            erro = "";
            recalcula();
        } catch (JSONException e) {
            Log.w("EmFalta", "recebe " + qual, e);
            erro = "dados: " + e.getMessage();
        }
    }

    private static Map<String, Object> comoMapa(JSONObject o) throws JSONException {
        Map<String, Object> m = new HashMap<>();
        for (java.util.Iterator<String> i = o.keys(); i.hasNext(); ) {
            String k = i.next();
            Object v = o.get(k);
            if (v != JSONObject.NULL) m.put(k, v instanceof JSONObject ? comoMapa((JSONObject) v) : v);
        }
        return m;
    }

    /** "Entendi": fecha neste tablet na hora e avisa o gerente que a pessoa viu. */
    void entendi() {
        Regras.Pendente p = atual;
        if (p == null) return;
        if (teste) { teste = false; recalcula(); return; }
        String n = nome();
        Set<String> f = fechados();
        if (f.size() > 400) f.clear();
        boolean ehFalta = p.tipo.equals("falta");
        JSONArray vistos = new JSONArray();
        for (Map<String, Object> a : p.avisos) {
            f.add(Regras.marca(p.tipo, a, lembrete));
            if (n == null) continue;
            long quando = Math.max(System.currentTimeMillis(), ehFalta ? lembrete : Regras.numero(a.get("voltouEm")));
            try { vistos.put(new JSONObject().put("id", a.get("id")).put("campo", p.tipo.equals("volta") ? "vistosVolta" : "vistos").put("nome", n).put("quando", quando)); } catch (JSONException e) { Log.w("EmFalta", "visto", e); }
        }
        if (vistos.length() > 0 && !Fora.visto(vistos)) for (int i = 0; i < vistos.length(); i++) {
            JSONObject v = vistos.optJSONObject(i);
            FirebaseFirestore.getInstance().collection("avisos").document(v.optString("id"))
                    .update(FieldPath.of(v.optString("campo"), n), v.optLong("quando"))
                    .addOnFailureListener(e -> Log.w("EmFalta", "visto", e));
        }
        guarda.edit().putStringSet("fechados", f).apply();
        recalcula();
    }

    static String chave(String s) {
        return Normalizer.normalize(s == null ? "" : s.trim().replaceAll("\\s+", " "), Normalizer.Form.NFD).replaceAll("[\\u0300-\\u036f]", "").toLowerCase(java.util.Locale.ROOT);
    }

    static String idFoto(String n) { String i = chave(n).replaceAll("[^a-z0-9]+", "-"); return i.isEmpty() ? "x" : i; }

    /** O que web/pop.html precisa para desenhar o pop-up. */
    String dados() {
        Regras.Pendente p = atual;
        if (p == null) return null;
        try {
            JSONArray l = new JSONArray();
            JSONObject f = new JSONObject(), t = new JSONObject();
            for (Map<String, Object> a : p.avisos) {
                l.put(new JSONObject(a));
                String quem = a.get("quem") == null ? "Admin" : String.valueOf(a.get("quem")), id = idFoto(quem);
                if (fotos.containsKey(id)) f.put(id, fotos.get(id));
                String k = chave(String.valueOf(a.get("item")));
                if (trocas.containsKey(k)) t.put(k, trocas.get(k));
            }
            return new JSONObject().put("tipo", p.tipo).put("n", nome() == null ? "" : nome()).put("l", l).put("fotos", f).put("trocas", t).toString();
        } catch (Exception e) {
            Log.e("EmFalta", "dados", e);
            return null;
        }
    }
}
