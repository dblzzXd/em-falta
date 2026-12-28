package app.emfalta.tablet;

import java.util.*;

/** Confere quem recebe cada pop-up. Rodar: javac -d /tmp/r android/app/src/main/java/app/emfalta/tablet/Regras.java testes/RegrasTeste.java && java -cp /tmp/r app.emfalta.tablet.RegrasTeste */
public class RegrasTeste {
    static int ruins;
    static final long T = 1_800_000_000_000L, H = 3600_000L;
    static Map<String, Object> a(Object... kv) { Map<String, Object> m = new HashMap<>(); for (int i = 0; i < kv.length; i += 2) m.put((String) kv[i], kv[i + 1]); return m; }
    static String quem(List<Map<String, Object>> l, String n, long lem, Set<String> f) { Regras.Pendente p = Regras.pendente(l, n, lem, f, T); if (p == null) return "nada"; TreeSet<String> s = new TreeSet<>(); for (Map<String, Object> x : p.avisos) s.add("" + x.get("id")); return p.tipo + s; }
    static void ok(String o, String veio, String certo) { boolean b = veio.equals(certo); if (!b) ruins++; System.out.println((b ? "OK  " : "XX  ") + o + (b ? "" : " (veio " + veio + ", esperado " + certo + ")")); }

    public static void main(String[] z) {
        Set<String> nada = new HashSet<>();
        Map<String, Object> coco = a("id", "1", "item", "COCO", "quem", "Hugo", "em", T - 1000, "status", "falta", "vistos", new HashMap<>());
        ok("outro garçom recebe", quem(List.of(coco), "Simão", 0, nada), "falta[1]");
        ok("quem avisou não recebe", quem(List.of(coco), "Hugo", 0, nada), "nada");
        ok("tablet sem ninguém também recebe", quem(List.of(coco), null, 0, nada), "falta[1]");
        ok("Entendi fecha neste tablet", quem(List.of(coco), "Simão", 0, Set.of(Regras.marca("falta", coco, 0))), "nada");
        ok("lembrete do gerente abre de novo", quem(List.of(coco), "Simão", T - 10, Set.of(Regras.marca("falta", coco, 0))), "falta[1]");
        ok("lembrete chega também a quem avisou", quem(List.of(coco), "Hugo", T - 10, nada), "falta[1]");
        Map<String, Object> visto = a("id", "2", "item", "GELO", "quem", "Bruno", "em", T - 5000, "status", "falta", "vistos", Map.of("Simão", T - 3000));
        ok("quem já viu não recebe", quem(List.of(visto), "Simão", 0, nada), "nada");
        ok("visto depois do lembrete não repete", quem(List.of(visto), "Simão", T - 4000, nada), "nada");
        Map<String, Object> volta = a("id", "3", "item", "GELO", "quem", "Bruno", "em", T - H, "status", "voltou", "voltouEm", T - 500, "vistos", Map.of("Simão", T - 3000), "vistosVolta", Map.of("Admin", T - 500));
        ok("volta avisa quem lançou", quem(List.of(volta), "Bruno", 0, nada), "volta[3]");
        ok("volta avisa quem tinha visto a falta", quem(List.of(volta), "Simão", 0, nada), "volta[3]");
        ok("volta não incomoda quem não sabia", quem(List.of(volta), "Raí", 0, nada), "nada");
        ok("falta vem antes da volta", quem(List.of(volta, coco), "Simão", 0, nada), "falta[1]");
        Map<String, Object> rev = a("id", "4", "item", "SAL", "quem", "Hugo", "em", T - H, "rev", T - 100, "status", "falta", "vistos", Map.of("Admin", T - 100));
        ok("desfazer avisa todos de novo", quem(List.of(rev), "Hugo", 0, nada), "falta[4]");
        Map<String, Object> velho = a("id", "5", "item", "SAL", "quem", "Hugo", "em", T - 20 * H, "status", "falta", "vistos", new HashMap<>());
        ok("aviso de ontem não toca em tablet sem ninguém", quem(List.of(velho), null, 0, nada), "nada");
        ok("mas aparece para quem ainda não viu", quem(List.of(velho), "Raí", 0, nada), "falta[5]");
        ok("dois itens num pop-up só", quem(List.of(coco, velho), "Raí", 0, nada), "falta[1, 5]");
        Map<String, Object> deNovo = a("id", "6", "item", "gelo ", "quem", "Bar", "em", T - 100, "status", "falta", "vistos", Map.of("Simão", T - 50));
        ok("acabou de novo: não diz que voltou", quem(List.of(volta, deNovo), "Simão", 0, nada), "nada");
        ok("voltou de novo: aí diz", quem(List.of(volta, a("id", "7", "item", "GELO", "quem", "Bar", "em", T - 100, "status", "voltou", "voltouEm", T - 10, "vistos", Map.of("Simão", T - 50))), "Simão", 0, nada), "volta[3, 7]");
        ok("bar disse que não voltou: avisa quem já tinha visto", quem(List.of(a("id", "3", "item", "GELO", "quem", "Bar", "em", T - 5, "rev", T - 5, "status", "falta", "vistos", Map.of("Bar", T - 5))), "Simão", 0, Set.of(Regras.marca("falta", volta, 0))), "falta[3]");
        Map<String, Object> viuAdm = a("id", "8", "item", "LULA", "quem", "Bruno", "em", T - 5000, "status", "falta", "vistos", Map.of("Admin", T - 3000));
        ok("gerente no app: recebe a falta", quem(List.of(coco), "Admin", 0, nada), "falta[1]");
        ok("gerente no app: o lembrete dele não volta para ele", quem(List.of(viuAdm), "Admin", T - 10, nada), "nada");
        Map<String, Object> livre = a("id", "20", "item", "Só temos 2 unidades do vinho", "quem", "Admin", "em", T - 100, "status", "aviso", "vistos", Map.of("Raí", T - 50));
        ok("aviso livre: aparece para quem não viu", quem(List.of(livre), "Simão", 0, nada), "aviso[20]");
        ok("aviso livre: não volta para quem já viu, nem com lembrete", quem(List.of(livre), "Raí", T, nada), "nada");
        ok("aviso livre: não aparece para quem mandou", quem(List.of(livre), "Admin", 0, nada), "nada");
        ok("aviso livre: Entendi vale neste tablet", quem(List.of(livre), "Simão", 0, Set.of(Regras.marca("aviso", livre, 0))), "nada");
        ok("aviso livre: a falta vem primeiro", quem(List.of(livre, coco), "Raíssa", 0, nada), "falta[1]");
        ok("aviso retirado some", quem(List.of(a("id", "21", "item", "X", "quem", "Admin", "em", T - 100, "status", "fim")), "Simão", 0, nada), "nada");
        System.out.println(ruins == 0 ? "TUDO CERTO" : ruins + " FALHAS");
        if (ruins > 0) System.exit(1);
    }
}
