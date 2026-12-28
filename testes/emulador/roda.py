"""Usa o app como um garçom usaria, num Android de teste, e confere se o pop-up aparece com o app fechado."""
import json,re,subprocess,sys,time,urllib.request,pathlib
import websocket
P='app.emfalta.tablet';S=pathlib.Path('fotos');S.mkdir(exist_ok=True);falhas=[]
def adb(*a,q=True):
    r=subprocess.run(['adb',*a],capture_output=True);return r.stdout.decode(errors='replace')
sh=lambda c:adb('shell',c)
def ok(n,v):print(('OK    ' if v else 'FALHA ')+n,flush=True);v or falhas.append(n)
def foto(n):(S/f'{n}.png').write_bytes(subprocess.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout)
def http(m,u,d=None):
    q=urllib.request.Request(u,method=m,data=json.dumps(d).encode() if d is not None else None,headers={'content-type':'application/json','authorization':'Bearer owner'})
    return json.loads(urllib.request.urlopen(q,timeout=20).read() or '{}')
def val(v):
    if isinstance(v,str):return {'stringValue':v}
    if isinstance(v,int):return {'integerValue':str(v)}
    if isinstance(v,list):return {'arrayValue':{'values':[val(x) for x in v]}}
    if isinstance(v,dict):return {'mapValue':{'fields':{k:val(x) for k,x in v.items()}}}
FS='http://127.0.0.1:8080/v1/projects/demo-em-falta/databases/(default)/documents/'
grava=lambda p,d:http('PATCH',FS+p,{'fields':{k:val(v) for k,v in d.items()}})
le=lambda p:http('GET',FS+p)
def aviso(i,item):grava('avisos/'+i,{'item':item,'quem':'Bia','em':int(time.time()*1000),'status':'falta'})
def paginas():
    pid=sh(f'pidof {P}').strip()
    if not pid:return []
    adb('forward','tcp:9333',f'localabstract:webview_devtools_remote_{pid}')
    try:return json.loads(urllib.request.urlopen('http://127.0.0.1:9333/json',timeout=5).read())
    except Exception:return []
def js(arq,cod,t=60):
    fim=time.time()+t;ult=None
    while time.time()<fim:
        for g in paginas():
            if arq in g['url']:
                try:
                    w=websocket.create_connection(g['webSocketDebuggerUrl'],timeout=15,suppress_origin=True)
                    w.send(json.dumps({'id':1,'method':'Runtime.evaluate','params':{'expression':cod,'awaitPromise':True,'returnByValue':True,'userGesture':True}}))
                    while True:
                        r=json.loads(w.recv())
                        if r.get('id')==1:break
                    w.close();ult=r['result'].get('result',{}).get('value')
                    if ult:return ult
                    if 'exceptionDetails' in r['result']:ult=r['result']['exceptionDetails'].get('exception',{}).get('description')
                except Exception as e:ult=repr(e)
        time.sleep(1)
    print('   js sem resposta:',arq,cod[:80],ult);return None
topo=lambda:' '.join(l.strip() for l in sh('dumpsys activity activities').splitlines() if 'ResumedActivity' in l)
def espera_pop(t=30):
    fim=time.time()+t
    while time.time()<fim:
        if 'PopActivity' in topo():return True
        time.sleep(1)
    return False
def abre():sh(f'am start -n {P}/.MainActivity')
def ativa(senha='tablet123'):
    """Como uma pessoa faria: digita, espera e, se a tela reclamar da rede, toca de novo."""
    for n in range(4):
        js('index.html',"(()=>{const i=document.querySelector('#ativa input');if(!i)return document.querySelector('#nomes button')?1:0;i.value='%s';document.querySelector('#ativa form').requestSubmit();return 1})()"%senha)
        fim=time.time()+45
        while time.time()<fim:
            time.sleep(2);m=js('index.html',"(document.querySelector('#ativa p')?.textContent)||(document.querySelector('#nomes button')?'entrou':'espera')",10)
            if m=='entrou':print('   ativou na tentativa',n+1);return
            if m and not re.search('Conferindo|Ligando|espera|Digite',m):break
        print('   ativação:',m,flush=True)
def garcom(n):
    js('index.html',"(()=>{const b=[...document.querySelectorAll('#nomes button')].find(b=>b.innerText.includes('%s'));if(!b||document.querySelector('#ativa'))return 0;b.click();return 1})()"%n)
    js('index.html',"(async()=>{const e=document.querySelector('#entrada');if(e.hidden)return 1;for(const d of '1234')[...document.querySelectorAll('#teclas button')].find(b=>b.textContent===d).click();await new Promise(r=>setTimeout(r,2000));return e.hidden})()")
    v=js('index.html',"document.querySelector('#entrada').hidden&&document.querySelector('#nomeEu').textContent",20);ok('entrou no app como '+n,v==n)
def casa():sh('input keyevent KEYCODE_HOME');time.sleep(2)
def entendi():
    js('pop.html',"(()=>{document.querySelector('#popOk').click();return 1})()",15);time.sleep(3)

http('DELETE','http://127.0.0.1:8080/emulator/v1/projects/demo-em-falta/databases/(default)/documents')
for e,s in (('tablet@example.com','tablet123'),('admin@example.com','gerente123')):
    try:http('POST','http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1/accounts:signUp?key=teste',{'email':e,'password':s})
    except Exception as x:print('conta',x)
grava('config/equipe',{'nomes':['Ana','Bia']});grava('config/senhas',{'l':[]});grava('config/cardapio',{'nomes':['Sal']});grava('config/lembrete',{'em':0});grava('config/trocas',{'l':[]})

print('Android',sh('getprop ro.build.version.release').strip(),flush=True)
print(adb('install','-r','-t',sys.argv[1]))
sh(f'appops set {P} SYSTEM_ALERT_WINDOW allow');sh(f'pm grant {P} android.permission.POST_NOTIFICATIONS');sh(f'dumpsys deviceidle whitelist +{P}')
adb('logcat','-c')
if 'normal' in sys.argv:
    tempos=[]
    for n in range(8): # instalado agora, primeira abertura: a tela da senha tem de aparecer
        sh(f'pm clear {P}');time.sleep(3);sh(f'pm grant {P} android.permission.POST_NOTIFICATIONS');sh(f'appops set {P} SYSTEM_ALERT_WINDOW allow');t0=time.time();abre()
        v=js('index.html',"document.querySelector('#ativa input')?1:0",90);tempos.append(round(time.time()-t0) if v else None)
    ok('0. primeira abertura, 8 vezes, segundos: '+str(tempos),None not in tempos)
    sh(f'pm clear {P}');time.sleep(3);sh(f'pm grant {P} android.permission.POST_NOTIFICATIONS');sh(f'appops set {P} SYSTEM_ALERT_WINDOW allow')
abre();time.sleep(6);foto('1-abriu')
ativa();garcom('Ana');foto('2-dentro');time.sleep(5)
casa();aviso('a1','Lagostim');ok('1. pop-up na tela inicial',espera_pop());time.sleep(3);foto('3-inicial')
entendi();ok('   Entendi fecha','PopActivity' not in topo())
v=le('avisos/a1')['fields'].get('vistos',{});ok('   e grava quem viu','Ana' in json.dumps(v))
sh('am start -a android.settings.SETTINGS');time.sleep(3);aviso('a2','Polvo');ok('2. pop-up por cima de outro app',espera_pop());time.sleep(3);foto('4-outro-app');entendi()
sh(f'am force-stop {P}');abre();time.sleep(8);casa();aviso('a3','Lula');ok('3. reaberto, sem ninguém entrar',espera_pop());time.sleep(3);foto('5-reaberto');entendi()
# o caso suspeito: a tela continua ativada, mas a parte de fora perdeu o login
sh(f'am force-stop {P}');print(sh(f"run-as {P} sh -c 'ls shared_prefs; rm -f shared_prefs/com.google.firebase.auth*'"))
abre();time.sleep(8);foto('6-sem-login')
pede=js('index.html',"document.querySelector('#ativa')?'pede':(document.querySelector('#nomes button')?'normal':0)",30);print('   a tela do app diz:',pede)
if pede=='pede':ativa()
garcom('Ana');casa();aviso('a4','Camarão');ok('4. caminho antigo sem login: o aviso chega assim mesmo',espera_pop());time.sleep(3);foto('7-recuperado')
entendi()
ok('5. não precisa digitar a senha de novo',pede=='normal')
pid=sh(f'pidof {P}').strip();sh(f'run-as {P} kill -9 {pid}');time.sleep(12);print('   processo antes e depois:',pid,sh(f'pidof {P}').strip())
aviso('a5','Peixe');ok('6. o Android matou o app e ele voltou sozinho',espera_pop(60));time.sleep(3);foto('8-voltou');entendi()
def textos():
    sh('uiautomator dump /sdcard/u.xml');return re.findall(r'text="([^"]+)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',sh('cat /sdcard/u.xml'))
if 'longo' in sys.argv:
    casa();print('   7 minutos parado na tela inicial...',flush=True);time.sleep(420)
    aviso('a6','Arroz');t0=time.time();ok('6b. depois de 7 minutos parado',espera_pop(60));print('   demorou',round(time.time()-t0),'s');entendi()
    v=le('avisos/a6')['fields'].get('vistos',{});ok('    e grava quem viu','Ana' in json.dumps(v))
# ---------- aviso livre do gerente ----------
casa();grava('avisos/l1',{'item':'Temos somente 2 unidades do Tanterro Chardonnay','quem':'Admin','em':int(time.time()*1000),'status':'aviso','vistos':{}})
ok('A1. aviso livre aparece na tela inicial',espera_pop());time.sleep(3);foto('13-aviso')
v=js('pop.html',"document.querySelector('#pop').className+'|'+document.querySelector('#pop').innerText",15) or '';ok('A2. mostra só o aviso',v.startswith('aviso|') and 'Tanterro' in v and 'Estamos sem' not in v and 'Voltou' not in v);entendi()
v=le('avisos/l1')['fields'].get('vistos',{});ok('A3. grava quem viu','Ana' in json.dumps(v));ok('A4. Entendi fecha e não volta',not espera_pop(20))
grava('avisos/l2',{'item':'Vai sair','quem':'Admin','em':int(time.time()*1000),'status':'aviso','vistos':{}});ok('A5. segundo aviso aparece',espera_pop());grava('avisos/l2',{'item':'Vai sair','quem':'Admin','em':1,'status':'fim','vistos':{}});time.sleep(6);ok('A6. gerente tirou: o pop-up fecha sozinho','PopActivity' not in topo())
# ---------- silenciar ----------
def silencia(*n):http('PATCH',FS+'config/equipe',{'fields':{'nomes':val(['Ana','Bia']),'mudos':val([{'n':x,'t':int(time.time()*1000)} for x in n])}});time.sleep(5)
casa();silencia('Ana');aviso('m1','Sururu');ok('S1. silenciado: nada aparece na tela inicial',not espera_pop(20))
sh(f'am force-stop {P}');abre();time.sleep(10);casa();ok('S2. continua silenciado depois de reabrir o app',not espera_pop(20))
silencia();ok('S3. religado: aparece o que perdeu',espera_pop());entendi()
silencia('Bia');aviso('m2','Caranguejo');ok('S4. silenciar outra pessoa não cala este tablet',espera_pop());entendi()
silencia('Ana');sh(f'am force-stop {P}');abre();garcom('Ana');time.sleep(2);casa();aviso('m3','Ostra');ok('S5. entrou com a senha: volta a receber sozinho',espera_pop());entendi();silencia()
grava('config/equipe',{'nomes':['Ana','Bia']})
# ---------- o aparelho do gerente: mesma instalação, outra conta ----------
grava('config/senhas',{'l':[]})
sh(f'pm clear {P}');time.sleep(3);sh(f'pm grant {P} android.permission.POST_NOTIFICATIONS');sh(f'appops set {P} SYSTEM_ALERT_WINDOW allow');abre()
js('index.html',"(()=>{const b=document.querySelector('#mudaConta');if(!b)return 0;b.click();return 1})()")
ativa('gerente123')
js('index.html',"(()=>{const b=document.querySelector('#adminEntrar');if(!b||b.hidden||document.querySelector('#ativa'))return 0;b.click();return 1})()")
def entra_adm(repete):
    js('index.html',"(async()=>{const e=document.querySelector('#entrada');if(e.hidden)return 1;const a=document.querySelector('#adminEntrar');if(document.querySelector('#codigo').hidden)a.click();document.querySelector('#senhaAdm').value='abcd';document.querySelector('#senhaAdm2').value='abcd';document.querySelector('#formAdm').requestSubmit();await new Promise(r=>setTimeout(r,2500));return e.hidden})()")
entra_adm(True);v=js('index.html',"document.querySelector('#entrada').hidden&&!document.querySelector('#gestao').hidden&&document.querySelector('#nomeEu').textContent",20);ok('G1. gerente entra no app e vê o painel',v=='Admin');time.sleep(2);foto('11-gerente')
casa();aviso('g1','Ostra');ok('G2. pop-up no aparelho do gerente, por cima da tela inicial',espera_pop());time.sleep(3);foto('12-gerente-pop');entendi()
v=le('avisos/g1')['fields'].get('vistos',{});ok('    e grava que o gerente viu','Admin' in json.dumps(v))
sh(f'am force-stop {P}');abre();v=js('index.html',"document.querySelector('#ativa')?'pede':(!document.querySelector('#adminEntrar').hidden&&document.querySelector('#nomes button')?'gerente':0)",40);ok('G3. ao reabrir continua na conta do gerente',v=='gerente')
entra_adm(False);js('index.html',"(()=>{document.querySelector('#sair').click();return 1})()");casa();aviso('g2','Siri');ok('G4. depois de Sair, o aparelho do gerente fica quieto',not espera_pop(20))
abre();time.sleep(3);entra_adm(False);v=js('index.html',"document.querySelector('#pop').open&&document.querySelector('#popItens').innerText",20);ok('G5. ao entrar de novo, vê o que perdeu',bool(v) and 'siri' in v.lower())
js('index.html',"(()=>{document.querySelector('#popOk').click();return 1})()");time.sleep(2)
adb('root');time.sleep(4);adb('wait-for-device');sh(f'am start -n {P}/.TesteActivity');time.sleep(5)
x=textos();diag=next((a[0] for a in x if 'Recebendo avisos' in a[0]),'');print('   diagnóstico:',diag.replace('&#10;',' | '));foto('9-diagnostico')
ok('7. a tela de teste mostra tudo certo',diag.count('SIM')==5 and 'contato com o banco: nunca' not in diag)
bt=next((a for a in x if 'pop-up de teste' in a[0]),None)
if bt:sh('input tap %d %d'%((int(bt[1])+int(bt[3]))//2,(int(bt[2])+int(bt[4]))//2))
time.sleep(4);ok('   foi para a tela inicial',P not in topo());ok('8. pop-up de teste na tela inicial',espera_pop(20));time.sleep(3);foto('10-teste');entendi();time.sleep(2)
ok('   Entendi fecha o teste','PopActivity' not in topo());ok('   o teste não grava nada no banco','avisos/teste' not in json.dumps(http('GET',FS+'avisos')))
import base64,io
from PIL import Image
if sys.argv[-1]=='mostra':
    for n in ('13-aviso',):
        i=Image.open(S/f'{n}.png').convert('RGB');i.thumbnail((900,900));q=io.BytesIO();i.save(q,'JPEG',quality=55);b=base64.b64encode(q.getvalue()).decode()
        for k in range(0,len(b),3000):print(f'IMG {n} '+b[k:k+3000])
quedas=[l for l in adb('logcat','-b','crash','-d').splitlines() if l.strip()];print('--- quedas');print('\n'.join(quedas)[:5000])
print('\n'.join(l for l in adb('logcat','-d').splitlines() if 'pagina encerrada' in l or ('emfalta' in l and re.search('has died|Killing|Force stopping|ANR in|crash',l)))[:5000])
ok('9. o app não caiu nenhuma vez',not any('app.emfalta' in l for l in quedas))
print('--- registro');print('\n'.join(l for l in adb('logcat','-d').splitlines() if 'EmFalta' in l or 'AndroidRuntime' in l or ('Background activity' in l and P in l))[-6000:])
print('--- servico');print(sh(f'dumpsys activity services {P}')[:1500])
print('RESULTADO:','tudo certo' if not falhas else falhas);sys.exit(bool(falhas))
