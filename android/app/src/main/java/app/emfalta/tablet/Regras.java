package app.emfalta.tablet;

import java.text.Normalizer;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/** Decide quais avisos este tablet ainda precisa ver. São as mesmas contas de popup() em web/index.html. */
final class Regras {
    static final long DOZE_HORAS = 12L * 60 * 60 * 1000;

    static final String ADMIN = "Admin";

    private Regras() {}

    static long numero(Object o) { return o instanceof Number ? ((Number) o).longValue() : 0; }

    static long doMapa(Object mapa, String nome) { return mapa instanceof Map && nome != null ? numero(((Map<?, ?>) mapa).get(nome)) : 0; }

    static long visto(Map<String, Object> a, String nome) {
        long seu = nome != null && nome.equals(a.get("quem")) && numero(a.get("rev")) == 0 ? numero(a.get("em")) : 0;
        return Math.max(seu, doMapa(a.get("vistos"), nome));
    }

    static boolean lembrou(Map<String, Object> a, long lembrete) { return lembrete > numero(a.get("em")); }

    static boolean precisa(Map<String, Object> a, String nome, long lembrete) {
        long v = visto(a, nome);
        return v == 0 || (!ADMIN.equals(nome) && lembrou(a, lembrete) && v < lembrete); // o lembrete é do gerente para a equipe
    }

    /** Identifica cada vez que um aviso deve aparecer: um lembrete ou um "desfazer" conta como outra vez. */
    static String marca(String tipo, Map<String, Object> a, long lembrete) {
        if (tipo.equals("aviso")) return "aviso" + a.get("id") + (numero(a.get("rev")) == 0 ? "" : numero(a.get("rev")));
        if (tipo.equals("volta")) return "volta" + a.get("id") + numero(a.get("voltouEm"));
        return "falta" + a.get("id") + (numero(a.get("rev")) == 0 ? "" : numero(a.get("rev"))) + (lembrou(a, lembrete) ? "L" + lembrete : "");
    }

    /** O mesmo item escrito com ou sem acento, em maiúscula ou minúscula. Igual a chave() na página. */
    static String chave(Object item) {
        return Normalizer.normalize(String.valueOf(item).replaceAll("\\s+", " ").trim(), Normalizer.Form.NFD).replaceAll("[\u0300-\u036f]", "").toLowerCase(Locale.ROOT);
    }

    static final class Pendente {
        final String tipo;
        final List<Map<String, Object>> avisos;
        Pendente(String tipo, List<Map<String, Object>> avisos) { this.tipo = tipo; this.avisos = avisos; }
    }

    /** @param nome quem está usando o tablet, ou null se ninguém entrou ainda
     *  @param fechados marcas que já receberam "Entendi" neste tablet
     *  @return o que mostrar agora, ou null. Falta vem antes de aviso, e aviso antes de volta, como na página. */
    static Pendente pendente(List<Map<String, Object>> avisos, String nome, long lembrete, Set<String> fechados, long agora) {
        List<Map<String, Object>> falta = new ArrayList<>(), geral = new ArrayList<>(), volta = new ArrayList<>();
        // o que acabou de novo não pode aparecer como "Pode vender de novo"
        Set<String> fora = new HashSet<>();
        for (Map<String, Object> a : avisos) if ("falta".equals(a.get("status"))) fora.add(chave(a.get("item")));
        for (Map<String, Object> a : avisos) {
            if (a.get("item") == null || numero(a.get("em")) == 0) continue;
            if ("falta".equals(a.get("status"))) {
                // sem ninguém no tablet não há "visto" gravado: vale só o que é do dia
                boolean recente = nome != null || Math.max(numero(a.get("em")), lembrou(a, lembrete) ? lembrete : 0) > agora - DOZE_HORAS;
                if (recente && precisa(a, nome, lembrete) && !fechados.contains(marca("falta", a, lembrete))) falta.add(a);
            } else if ("aviso".equals(a.get("status"))) { // aviso livre do gerente
                if ((nome != null || numero(a.get("em")) > agora - DOZE_HORAS) && visto(a, nome) == 0 && !fechados.contains(marca("aviso", a, lembrete))) geral.add(a);
            } else if ("voltou".equals(a.get("status")) && !fora.contains(chave(a.get("item")))) {
                long em = numero(a.get("voltouEm"));
                boolean dele = nome != null && (nome.equals(a.get("quem")) || doMapa(a.get("vistos"), nome) > 0);
                if (dele && em > agora - DOZE_HORAS && doMapa(a.get("vistosVolta"), nome) < em && !fechados.contains(marca("volta", a, lembrete))) volta.add(a);
            }
        }
        if (!falta.isEmpty()) return new Pendente("falta", falta);
        if (!geral.isEmpty()) return new Pendente("aviso", geral);
        if (!volta.isEmpty()) return new Pendente("volta", volta);
        return null;
    }
}
