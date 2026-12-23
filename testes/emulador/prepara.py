"""Só para o teste automático: aponta a cópia do app para um Firebase de mentira. Nunca rode na versão que vai para os tablets."""
import json,pathlib,sys
r=pathlib.Path(__file__).resolve().parents[2]
def troca(f,*pares):
    p=r/f;t=p.read_text()
    for a,b in pares:
        assert t.count(a)==1,(f,a,t.count(a));t=t.replace(a,b)
    p.write_text(t)
J='android/app/src/main/java/app/emfalta/tablet/'
c=json.loads((r/'web/firebase-config.json').read_text());c['projectId']='demo-em-falta';c['apiKey']='teste'
(r/'web/firebase-config.json').write_text(json.dumps(c))
troca('web/firebase.js',('{getAuth,','{connectAuthEmulator,getAuth,'),('{getFirestore,','{connectFirestoreEmulator,getFirestore,'),
 ('fs=getFirestore(app);',"fs=getFirestore(app);connectAuthEmulator(auth,'http://10.0.2.2:9099',{disableWarnings:true});connectFirestoreEmulator(fs,'10.0.2.2',8080);"))
troca(J+'Aplicativo.java',('            Banco.liga(this);','''            com.google.firebase.auth.FirebaseAuth.getInstance().useEmulator("10.0.2.2", 9099);
            com.google.firebase.firestore.FirebaseFirestore.getInstance().useEmulator("10.0.2.2", 8080);
            Banco.liga(this);'''))
troca(J+'Pagina.java',('        s.setAllowFileAccess(false);','        s.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);\n        WebView.setWebContentsDebuggingEnabled(true);\n        s.setAllowFileAccess(false);'))
troca('android/app/src/main/AndroidManifest.xml',('        android:allowBackup="false"','        android:allowBackup="false"\n        android:usesCleartextTraffic="true"'))
p=r/'web/fora.html';t=p.read_text()
for a,b in (('{getAuth,','{connectAuthEmulator,getAuth,'),('{getFirestore,','{connectFirestoreEmulator,getFirestore,'),('fs=getFirestore(app);',"fs=getFirestore(app);connectAuthEmulator(auth,'http://10.0.2.2:9099',{disableWarnings:true});connectFirestoreEmulator(fs,'10.0.2.2',8080);")):
    assert t.count(a)==1,a;t=t.replace(a,b)
p.write_text(t)
if 'quebrado' in sys.argv: # o caminho antigo nunca consegue entrar, como no tablet do restaurante
    troca(J+'Banco.java',('{ entra(email, senha, ++vez); }','{ Log.w("EmFalta", "caminho antigo desligado no teste"); }'))
