"""Só para o teste automático: aponta a cópia do app para um Firebase de mentira. Nunca rode na versão que vai para os tablets."""
import json,pathlib,re
r=pathlib.Path(__file__).resolve().parents[2]
def troca(f,*pares):
    p=r/f;t=p.read_text()
    for a,b in pares:
        assert t.count(a)==1,(f,a,t.count(a));t=t.replace(a,b)
    p.write_text(t)
J='android/app/src/main/java/app/emfalta/tablet/'
c=json.loads((r/'web/firebase-config.json').read_text());real=dict(c);c['projectId']='demo-em-falta';c['apiKey']='teste'
(r/'web/firebase-config.json').write_text(json.dumps(c))
troca('web/firebase.js',('{getAuth,','{connectAuthEmulator,getAuth,'),('{getFirestore,','{connectFirestoreEmulator,getFirestore,'),
 ('fs=getFirestore(app);',"fs=getFirestore(app);connectAuthEmulator(auth,'http://10.0.2.2:9099',{disableWarnings:true});connectFirestoreEmulator(fs,'10.0.2.2',8080);"))
q=lambda s:json.dumps(s)
troca(J+'Aplicativo.java',('            Banco.liga(this);','''            com.google.firebase.auth.FirebaseAuth.getInstance().useEmulator("10.0.2.2", 9099);
            com.google.firebase.firestore.FirebaseFirestore.getInstance().useEmulator("10.0.2.2", 8080);
            // sonda: o servidor de verdade aceita conversar com o app? (e-mail que não existe, nada é criado)
            FirebaseApp real = FirebaseApp.initializeApp(this, new FirebaseOptions.Builder().setApiKey(%s).setApplicationId(%s).setProjectId(%s).build(), "real");
            com.google.firebase.auth.FirebaseAuth.getInstance(real).signInWithEmailAndPassword("ninguem-sonda@example.com", "nao-existe-1").addOnCompleteListener(t -> Log.w("EmFalta", "SONDA " + t.getException()));
            Banco.liga(this);'''%(q(real['apiKey']),q(real['appId']),q(real['projectId']))))
troca(J+'Pagina.java',('        s.setAllowFileAccess(false);','        s.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);\n        WebView.setWebContentsDebuggingEnabled(true);\n        s.setAllowFileAccess(false);'))
troca('android/app/src/main/AndroidManifest.xml',('        android:allowBackup="false"','        android:allowBackup="false"\n        android:usesCleartextTraffic="true"'))
