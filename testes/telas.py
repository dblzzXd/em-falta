"""Testa as telas sem internet e compara com referencia/original.html, pixel a pixel.
Precisa de: pip install playwright pillow && playwright install chromium"""
import json,re,io,base64,pathlib,sys
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageDraw,ImageFilter
R=pathlib.Path(__file__).resolve().parent.parent;W=R/'web'
falso=(R/'testes/firebase-falso.js').read_text()
cfg='{"apiKey":"x","authDomain":"x","projectId":"x","appId":"x"}'
ruins=[]
def ok(n,v):
    print(('OK  ' if v else 'XX  ')+n)
    if not v:ruins.append(n)
def foto(cor):
    im=Image.new('RGB',(240,240),cor);d=ImageDraw.Draw(im);d.ellipse((78,40,162,130),fill='#e2b48c');d.ellipse((40,140,200,340),fill='#fff');b=io.BytesIO();im.save(b,'JPEG',quality=85);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
NOMES=['Ana','Bruno','Simão','Fabiana','Hugo','Raí','Tânia'];IDS='ana bruno simao fabiana hugo rai tania'.split()
def diferenca(a,z):
    if a.size!=z.size:return a.size
    # a borda suavizada das fotos redondas varia sozinha de uma captura para outra: ignora traço de 1 pixel com diferença fraca
    d=ImageChops.difference(a,z).convert('L').point(lambda v:255 if v>24 else 0).filter(ImageFilter.MinFilter(3));return d.getbbox()
AG=1798000000000 # hora parada, para as duas versões mostrarem o mesmo relógio
def base():
    d={'config/equipe':{'nomes':NOMES},'config/cardapio':{'itens':['COCA ZERO KS','COCA ZERO LATA','ÁGUA DE COCO','STELLA 600 NORMAL','STELLA 600 GOLD','H2O LIMÃO','H2O LIMONETO']},'config/trocas':{'l':[{'i':'agua de coco','t':'ÁGUA SEM GÁS'}]}}
    for i,n in enumerate(IDS):d['config/fotos/pessoas/'+n]={'f':foto(['#d98a1f','#2f8f73','#c45a34','#3f7fb0','#0f4c81','#7a5fb0','#b5485d'][i])}
    return d
# o app original precisa do banco do Claude: aqui ele recebe um banco imitado
ORIG='''<script>{const K='FS',ch=new BroadcastChannel('fs'),S=new Set(),rd=()=>JSON.parse(localStorage.getItem(K)||'{}'),av=()=>S.forEach(f=>f()),wr=o=>{localStorage.setItem(K,JSON.stringify(o));av();ch.postMessage(1)};ch.onmessage=()=>{av();setTimeout(av,80)};
const mg=(a,b)=>{for(const k in b)a[k]=b[k]&&typeof b[k]=='object'&&!Array.isArray(b[k])?mg({...(a[k]||{})},b[k]):b[k];return a},dono=location.search.includes('dono'),s=f=>{S.add(f);setTimeout(f)};
const doc=p=>({set:async d=>{const o=rd();o[p]=d;wr(o)},update:async d=>{const o=rd();mg(o[p],d);wr(o)},delete:async()=>{const o=rd();delete o[p];wr(o)},onSnapshot:f=>s(()=>{const d=rd()[p];f({exists:!!d,data:()=>d,metadata:{fromCache:false}})})});
const db={doc,collection:c=>({where(a,b,v){this.w=[a,v];return this},orderBy(a){this.o=a;return this},limit(){return this},onSnapshot(f){const q=this;s(()=>{const o=rd();f({docs:Object.keys(o).filter(k=>k.startsWith(c+'/')).map(k=>({id:k.slice(c.length+1),data:()=>o[k]})).filter(d=>!q.w||d.data()[q.w[0]]===q.w[1]).sort((a,b)=>q.o?b.data()[q.o]-a.data()[q.o]:0),metadata:{fromCache:false}})})}})};
window.claude={use:async n=>n=='db'?db:n=='user'?{isOwner:async()=>dono}:null}}</script>'''
PONTE='window.Tablet={x:[],ativar(e){this.x.push("ativar "+e)},entrou(n){this.x.push("entrou "+n)},saiu(){this.x.push("saiu")},esqueceu(){this.x.push("esqueceu")},tocar(){this.x.push("tocar")},entendi(){this.x.push("entendi")},pronto(){}};'
# Silenciar tablets e Avisos são partes novas, não existem no original: ficam fora só da comparação de telas
CALMA='#silencio,#recados{display:none!important}*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}'
with sync_playwright() as pw:
    b=pw.chromium.launch();erros=[]
    def mundo(novo,tema,dados):
        c=b.new_context(color_scheme=tema,timezone_id='America/Maceio',locale='pt-BR')
        def rota(r):
            u=r.request.url
            if 'gstatic.com/firebasejs' in u:return r.fulfill(body=falso,content_type='text/javascript',headers={'access-control-allow-origin':'*'})
            if 'app.test' not in u:return r.abort()
            p=u.split('app.test/')[1].split('?')[0] or 'index.html'
            if p=='firebase-config.json':return r.fulfill(body=cfg,content_type='application/json')
            if not novo:return r.fulfill(body=(R/'referencia/original.html').read_text().replace('<head>','<head>'+ORIG,1),content_type='text/html')
            f=W/p
            return r.fulfill(body=f.read_bytes(),content_type={'.html':'text/html','.js':'text/javascript','.png':'image/png'}.get(f.suffix,'application/json')) if f.exists() else r.fulfill(status=404)
        c.route('**/*',rota);p=c.new_page();p.goto('https://app.test/?vazio');p.evaluate('d=>{localStorage.clear();localStorage.setItem("FS",d)}',json.dumps(dados));p.close();return c
    n=[0]
    def aparelho(c,novo,gerente,tam,parado=True):
        n[0]+=1;p=c.new_page();p.set_viewport_size({'width':tam[0],'height':tam[1]});p.on('pageerror',lambda e:erros.append(str(e)))
        if parado:p.clock.set_fixed_time(AG/1000)
        if novo and not gerente:p.add_init_script(PONTE)
        p.goto('https://app.test/?ap=%d%s'%(n[0],'&dono' if gerente else ''))
        if novo:
            p.wait_for_selector('#ativa');p.ativa=p.inner_text('#ativa')
            p.fill('#ativa input','gerente123' if gerente else 'tablet123');p.click('#ativa .sun');p.wait_for_selector('#ativa',state='detached')
        p.add_style_tag(content=CALMA);p.wait_for_function("document.querySelectorAll('#nomes img').length==7&&[...document.querySelectorAll('#nomes img')].every(i=>i.complete&&i.naturalWidth)");p.wait_for_timeout(150);return p
    def pin(p,nome,x='1234'):
        p.click(f'#nomes >> text={nome}')
        for d in x:p.click(f'#teclas >> text="{d}"')
        p.wait_for_selector('#app:not([hidden])')
    # ---------- 1. mesmas telas? ----------
    print('--- telas iguais às do app original')
    def roteiro(novo,tema):
        t={};c=mundo(novo,tema,base())
        def f(p,nome):
            if nome!='tablet: aviso enviado':p.wait_for_selector('#aviso',state='hidden') # a mensagem some sozinha em 5 a 9 segundos
            # espera as fotos e a pintura assentarem: três capturas seguidas iguais
            p.evaluate("()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>0)))");p.wait_for_timeout(200);ant=None;iguais=0
            for _ in range(15):
                x=p.screenshot();iguais=iguais+1 if x==ant else 0;ant=x
                if iguais==2:break
                p.wait_for_timeout(120)
            t[nome]=Image.open(io.BytesIO(ant)).convert('RGB')
        H=aparelho(c,novo,False,(600,960));D=aparelho(c,novo,False,(600,960));G=aparelho(c,novo,True,(390,844))
        f(H,'tablet: escolha do nome');f(G,'celular do gerente: entrada')
        H.click('#nomes >> text=Hugo');f(H,'tablet: senha');H.click('#teclas >> text="1"');f(H,'tablet: um número digitado');H.click('text=Voltar');pin(H,'Hugo');pin(D,'Simão')
        f(H,'tablet: nada em falta');G.click('#adminEntrar');f(G,'gerente: criar senha');G.fill('#senhaAdm','abcd');G.fill('#senhaAdm2','abcd');G.click('#entrarAdm');G.wait_for_selector('#app:not([hidden])');f(G,'gerente: painel')
        t['gerente: painel inteiro']=Image.open(io.BytesIO(G.screenshot(full_page=True))).convert('RGB')
        H.click('#atalhos >> text=ÁGUA DE COCO');f(H,'tablet: item escolhido');H.click('#avisar');D.wait_for_selector('#pop[open]');f(D,'tablet: pop-up');f(H,'tablet: aviso enviado');f(G,'gerente: pop-up')
        G.click('#popOk');D.click('#popOk');f(D,'tablet: quadro vermelho');f(G,'gerente: quem avisou e quem viu')
        G.click('text=Mudar sugestão');f(G,'gerente: sugestão');G.click('#trocaNao');G.click('[aria-label="Mudar a senha de Bruno"]');f(G,'gerente: trocar senha');G.click('#senhaNao');G.click('[aria-label="Foto de Bruno"]');f(G,'gerente: trocar foto');G.click('#fotoNao')
        G.click('#lista >> text=Voltou');H.wait_for_selector('#pop[open]');f(H,'tablet: voltou');H.click('#popOk');f(G,'gerente: já voltaram')
        H.fill('#item','sal, gelo');H.click('#avisar');D.wait_for_selector('#pop[open]');D.wait_for_function("document.querySelectorAll('#popItens>span').length==2");f(D,'tablet: pop-up com dois itens')
        c.close();return t
    for tema in ('dark','light'):
        a,z=roteiro(False,tema),roteiro(True,tema);mesmos=soltas=0
        for k in a:
            d=diferenca(a[k],z[k])
            if d:ok(f'{k} ({tema}) difere em {d}',False);a[k].save('/tmp/a.png');z[k].save('/tmp/z.png')
            else:
                mesmos+=1;exatas=ImageChops.difference(a[k],z[k]).getbbox() is None;soltas=soltas+(not exatas)
        ok(f'{mesmos} de {len(a)} telas idênticas, tema {"escuro" if tema=="dark" else "claro"} ({mesmos-soltas} até o último pixel)',mesmos==len(a))
        if tema=='dark' and len(sys.argv)>1:
            for k in z:z[k].save(pathlib.Path(sys.argv[1])/(re.sub(r'[^a-z0-9]+','-',k)+'.png'))
    # ---------- 2. funcionamento, com vários aparelhos ----------
    print('--- funcionamento')
    c=mundo(True,'dark',{})
    p=c.new_page();p.goto('https://app.test/?ap=ger');p.wait_for_selector('#ativa');p.fill('#ativa input','errada');p.click('#ativa .sun');p.wait_for_timeout(150);ok('senha do gerente errada é barrada','Senha errada' in p.inner_text('#ativa'))
    p.fill('#ativa input','gerente123');p.click('#ativa .sun');p.wait_for_selector('#ativa input[type=file]');ok('banco vazio pede os dados',True)
    dados=pathlib.Path('/tmp/dados.json');dados.write_text(json.dumps({'app':'em-falta','docs':base()}));p.set_input_files('#ativa input','/tmp/dados.json');p.click('#ativa .sun');p.wait_for_selector('#nomes button');ok('dados trazidos: 7 nomes e 7 fotos',p.locator('#nomes button').count()==7 and p.locator('#nomes img').count()==7)
    p.reload();p.wait_for_selector('#nomes button');ok('o celular não pede a senha de ativação de novo',p.locator('#ativa').count()==0);G=p
    H=aparelho(c,True,False,(600,960),False);D=aparelho(c,True,False,(600,960),False)
    ok('tablet pede a senha dos tablets','Ativar este tablet' in H.ativa);ok('tablet não tem botão de admin',H.is_hidden('#adminEntrar'))
    pin(H,'Hugo');pin(D,'Simão');G.click('#adminEntrar');G.fill('#senhaAdm','abcd');G.fill('#senhaAdm2','abcd');G.click('#entrarAdm');G.wait_for_selector('#app:not([hidden])')
    ok('Android recebe a senha e o nome',H.evaluate('Tablet.x.join()').startswith('ativar tablet@example.com,entrou Hugo'))
    r=H.evaluate("claude.use('db').then(d=>d.doc('config/senhas').set({l:[]})).then(()=>'gravou',e=>e.code)");ok('tablet não muda senhas',r=='invalid_argument')
    H.click('#atalhos >> text=ÁGUA DE COCO');H.click('#avisar');D.wait_for_selector('#pop[open]');G.wait_for_selector('#pop[open]');ok('chega no outro tablet e no celular do gerente',True)
    ok('pop-up traz foto, nome e sugestão','Aviso de Hugo' in D.inner_text('#pop') and 'Ofereça: ÁGUA SEM GÁS' in D.inner_text('#pop') and D.locator('#popQuem img').count()==1);ok('Android toca o alerta','tocar' in D.evaluate('Tablet.x.join()'))
    D.click('#popOk');G.click('#popOk');G.wait_for_timeout(300);v=G.evaluate("Object.entries(JSON.parse(localStorage.FS)).find(([k])=>k.startsWith('avisos/'))[1].vistos");ok('um "visto" não apaga o do outro',set(v)=={'Simão','Admin'})
    ok('gerente vê quem avisou e quem viu','Avisado por Hugo' in G.inner_text('#lista') and 'Viram 1 de 6' in G.inner_text('#lista'));ok('garçom não vê quem avisou no quadro','Avisado por' not in D.inner_text('#lista'))
    G.click('#lembrar');D.wait_for_selector('#pop[open]');ok('lembrete abre de novo no tablet',True);D.click('#popOk');H.wait_for_selector('#pop[open]');H.click('#popOk')
    G.click('#lista >> text=Voltou');H.wait_for_selector('#pop[open]');ok('voltou avisa quem lançou','Pode vender de novo' in H.inner_text('#pop'));H.click('#popOk');G.click('#avisoBt');D.wait_for_function("document.querySelector('#lista').innerText.includes('COCO')");ok('desfazer funciona',True)
    for q in (H,D,G):
        q.wait_for_timeout(200)
        if q.is_visible('#pop'):q.click('#popOk')
    H.evaluate('window.FALHA=1');H.fill('#item','picanha');H.click('#avisar');H.wait_for_timeout(200);ok('sem conseguir enviar, o item volta ao campo','icanha' in H.input_value('#item'));H.evaluate('window.FALHA=0');H.fill('#item','')
    G.click('#lista >> text=Apagar');G.wait_for_timeout(150);ok('gerente apaga',G.locator('#lista li').count()==0)
    G.click('[aria-label="Mudar a senha de Hugo"]');G.fill('#senhaPin','4821');G.click('#formSenha .sun');G.wait_for_timeout(300);H.click('#sair');H.click('#nomes >> text=Hugo')
    for d in '1234':H.click(f'#teclas >> text="{d}"')
    H.wait_for_timeout(300);ok('senha trocada pelo gerente vale na hora',H.is_hidden('#app') and 'errada' in H.inner_text('#codMsg'));ok('Sair avisa o Android',"esqueceu,saiu" in H.evaluate('Tablet.x.join()'));c.close()
    # a tela está ativada, mas a parte que mostra o pop-up fora do app perdeu o login
    c=mundo(True,'dark',{**base()});F=c.new_page();F.add_init_script("window.LIGA=1;window.Tablet={f:sessionStorage.fora==='1',ligado(){return this.f},ativar(){if(window.LIGA){this.f=true;sessionStorage.fora='1'}},entrou(){},saiu(){},esqueceu(){},tocar(){}}")
    F.goto('https://app.test/?ap=77');F.fill('#ativa input','tablet123');F.click('#ativa .sun');F.wait_for_selector('#nomes button');ok('ativar liga a tela e a parte de fora',F.locator('#ativa').count()==0)
    F.reload();F.wait_for_selector('#nomes button');F.wait_for_timeout(300);ok('tablet ligado não pede a senha de novo',F.locator('#ativa').count()==0)
    F.evaluate("sessionStorage.fora='0'");F.reload();F.wait_for_selector('#ativa');ok('parte de fora sem login: o app pede a senha em vez de ficar mudo','Falta ligar os avisos' in F.inner_text('#ativa'))
    F.evaluate('window.LIGA=0');F.fill('#ativa input','tablet123');F.click('#ativa .sun');F.wait_for_selector('#semFora',timeout=25000);ok('se não ligar, avisa na tela','não ligaram' in F.inner_text('#ativa'))
    F.evaluate('window.LIGA=1');F.click('#ativa .sun');F.wait_for_selector('#ativa',state='detached');ok('tentar de novo funciona',True);c.close()
    # ---------- o gerente dentro do aplicativo ----------
    print('--- gerente no aplicativo')
    c=mundo(True,'dark',base());q=c.new_page();q.set_viewport_size({'width':800,'height':1280});q.on('pageerror',lambda e:erros.append(str(e)));q.add_init_script(PONTE);q.goto('https://app.test/?ap=50');q.wait_for_selector('#ativa')
    ok('o app abre pedindo a senha dos tablets','Digite a senha dos tablets' in q.inner_text('#ativa'))
    if len(sys.argv)>1:q.wait_for_timeout(400);q.screenshot(path=str(pathlib.Path(sys.argv[1])/'app-primeira-vez.png'))
    q.click('#mudaConta');ok('Sou o gerente troca para a senha do gerente','Digite a senha do gerente' in q.inner_text('#ativa'))
    q.fill('#ativa input','tablet123');q.click('#ativa .sun');q.wait_for_timeout(200);ok('senha dos tablets não abre a conta do gerente','Senha errada' in q.inner_text('#ativa'))
    q.fill('#ativa input','gerente123');q.click('#ativa .sun');q.wait_for_selector('#adminEntrar:not([hidden])');ok('Android recebe a conta do gerente','ativar admin@example.com' in q.evaluate('Tablet.x.join()'))
    q.wait_for_function("document.querySelectorAll('#nomes img').length==7");q.click('#adminEntrar');q.fill('#senhaAdm','abcd');q.fill('#senhaAdm2','abcd');q.click('#entrarAdm');q.wait_for_selector('#app:not([hidden])');ok('painel completo do gerente no app',q.is_visible('#gestao') and q.evaluate("Tablet.x.at(-1)")=='entrou Admin')
    if len(sys.argv)>1:q.wait_for_timeout(400);q.screenshot(path=str(pathlib.Path(sys.argv[1])/'app-gerente.png'))
    def cobre(): # algum botão por cima de um nome da equipe?
        return q.evaluate("[...document.querySelectorAll('#equipe li')].some(l=>{const r=document.createRange();r.selectNodeContents(l.querySelector('span:not(.foto)'));const d=Math.max(...[...r.getClientRects()].map(x=>x.right));return d>l.querySelector('.line').getBoundingClientRect().left})")
    ruim=[]
    for w,h in ((600,960),(800,1280),(820,1180),(960,600),(1100,700),(1280,800),(1340,800)):
        q.set_viewport_size({'width':w,'height':h});q.wait_for_timeout(100)
        if cobre():ruim.append(w)
    ok('no tablet em pé e deitado, nenhum botão cobre os nomes '+str(ruim or ''),not ruim);q.set_viewport_size({'width':800,'height':1280})
    q.add_init_script("sessionStorage.x=1");q.reload();q.wait_for_selector('#adminEntrar:not([hidden])');ok('ao reabrir, continua na conta do gerente',q.locator('#ativa').count()==0);c.close()
    c=mundo(True,'dark',base());q=c.new_page();q.add_init_script(PONTE);q.goto('https://app.test/?ap=51');q.click('#mudaConta');q.click('#mudaConta');ok('dá para voltar para a senha dos tablets','Digite a senha dos tablets' in q.inner_text('#ativa'));c.close()
    # ---------- avisos livres do gerente ----------
    print('--- avisos livres')
    c=mundo(True,'dark',base())
    def ap(gerente,i,tam=(600,960)):
        q=c.new_page();q.set_viewport_size({'width':tam[0],'height':tam[1]});q.on('pageerror',lambda e:erros.append(str(e)))
        if not gerente:q.add_init_script(PONTE)
        q.goto('https://app.test/?ap=livre%d'%i);q.fill('#ativa input','gerente123' if gerente else 'tablet123');q.click('#ativa .sun');q.wait_for_selector('#nomes button');q.wait_for_timeout(300);return q
    def tira(q,nome):
        if len(sys.argv)>1:q.wait_for_timeout(400);q.screenshot(path=str(pathlib.Path(sys.argv[1])/nome))
    TXT='Temos somente 2 unidades do Tanterro Chardonnay'
    G,H,S=ap(True,1,(390,844)),ap(False,2),ap(False,3,(1280,800))
    G.click('#adminEntrar');G.fill('#senhaAdm','abcd');G.fill('#senhaAdm2','abcd');G.click('#entrarAdm');G.wait_for_selector('#app:not([hidden])');pin(H,'Hugo');pin(S,'Simão')
    ok('garçom sem avisos não vê parte nova nenhuma',H.is_hidden('#recados') and S.is_hidden('#recados'));ok('botão só liga com texto',G.is_disabled('#mandaRecado'))
    G.fill('#recado',TXT);G.click('#mandaRecado');H.wait_for_selector('#pop[open]');S.wait_for_selector('#pop[open]')
    t=H.inner_text('#pop');ok('pop-up mostra só o aviso',TXT in t and 'De Admin' in t and 'Enviado' in t and not any(x in t for x in ('Estamos sem','Atenção','Voltou','vender','Ofereça')))
    ok('o tablet toca',any(x=='tocar' for x in H.evaluate('Tablet.x')));tira(H,'aviso-pop.png');tira(S,'aviso-pop-deitado.png')
    for q in (H,S):ok('o pop-up cabe na tela',q.evaluate("(()=>{const r=document.querySelector('#pop').getBoundingClientRect(),d=document.querySelector('#pop');return r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth&&d.scrollHeight<=d.clientHeight+1&&d.scrollWidth<=d.clientWidth+1})()"))
    ok('quem mandou não recebe pop-up',G.is_hidden('#pop'));H.click('#popOk');H.wait_for_timeout(300)
    ok('Entendi fecha e o texto continua na lista, sem botões',H.is_hidden('#pop') and TXT in H.inner_text('#recados') and H.is_hidden('#formRecado') and H.locator('#recados button:visible').count()==0)
    ok('gerente vê quem viu','Viram 1 de 7' in G.inner_text('#listaRecados'));tira(G,'aviso-painel.png');tira(H,'aviso-lista.png')
    ok('não entra na lista do que falta, nem vira botão',H.locator('#lista li').count()==0 and 'Tanterro' not in H.inner_text('#atalhos') and 'Nada em falta' in H.inner_text('#quadroTit'))
    H.click('#sair');pin(H,'Hugo');H.wait_for_timeout(400);ok('não aparece de novo para quem já viu',H.is_hidden('#pop'))
    G.click('#listaRecados >> text=Tirar');S.wait_for_selector('#pop',state='hidden');G.wait_for_timeout(300);ok('Tirar fecha o pop-up e some da lista de todos',S.is_hidden('#recados') and H.is_hidden('#recados'))
    G.click('#avisoBt');S.wait_for_selector('#pop[open]');ok('Desfazer traz de volta só para quem não viu',H.is_hidden('#pop') and H.is_visible('#recados'))
    # aviso e falta juntos: um pop-up de cada vez, a falta primeiro
    S.click('#popOk');H.click('#atalhos >> text=STELLA 600 GOLD');H.click('#avisar');S.wait_for_selector('#pop.falta[open]');G.wait_for_selector('#pop[open]');G.click('#popOk')
    longo='Hoje a casa fecha às 22h. Confirme com o cliente antes de lançar prato quente, sobremesa e café depois das 21h30, por favor. Obrigado, equipe';longo=longo[:140]
    G.fill('#recado',longo);G.press('#recado','Enter');G.wait_for_timeout(300);G.fill('#recado','Vinho da casa em promoção');G.press('#recado','Enter');H.wait_for_selector('#pop.aviso[open]');H.wait_for_timeout(300)
    ok('com falta aberta, o aviso espera',S.get_attribute('#pop','class')=='falta');S.click('#popOk');S.wait_for_selector('#pop.aviso[open]');ok('depois do Entendi vem o aviso, dois num pop-up só',S.inner_text('#popTopo')=='Avisos' and S.locator('#popItens span').count()==2);tira(S,'aviso-dois.png')
    for q in (H,S):ok('texto longo cabe, com Entendi à vista',q.evaluate("(()=>{const r=document.querySelector('#popOk').getBoundingClientRect(),d=document.querySelector('#pop');return r.bottom<=innerHeight&&r.top>0&&d.scrollWidth<=d.clientWidth+1})()"))
    r=H.evaluate("claude.use('db').then(d=>d.doc('avisos/zz').delete()).then(()=>'conseguiu',e=>e.code)");ok('garçom não apaga',r=='invalid_argument');c.close()
    # ---------- silenciar tablets ----------
    print('--- silenciar tablets')
    d=base();d['config/equipe']={'nomes':['Bar',*NOMES]};c=mundo(True,'dark',d)
    def ap(gerente,i):
        q=c.new_page();q.set_viewport_size({'width':390,'height':844} if gerente else {'width':600,'height':960});q.on('pageerror',lambda e:erros.append(str(e)))
        if not gerente:q.add_init_script(PONTE.replace('pronto(){}','pronto(){},ouvir(t){this.x.push("ouvir "+t)}'))
        q.goto('https://app.test/?ap=mudo%d'%i);q.fill('#ativa input','gerente123' if gerente else 'tablet123');q.click('#ativa .sun');q.wait_for_selector('#nomes button');q.wait_for_timeout(300);return q
    G,H,S,B=ap(True,1),ap(False,2),ap(False,3),ap(False,4)
    G.click('#adminEntrar');G.fill('#senhaAdm','abcd');G.fill('#senhaAdm2','abcd');G.click('#entrarAdm');G.wait_for_selector('#app:not([hidden])')
    pin(H,'Hugo');pin(S,'Simão');pin(B,'Bar');B.evaluate('Tablet.x=[]');S.evaluate('Tablet.x=[]')
    for quem in ('Simão','Bar','Ana'):G.click(f'#mudos >> text=/^{quem}$/')
    ok('na linha do Bar os textos não se cobrem',G.evaluate("(()=>{const l=document.querySelector('[aria-label=\"Foto de Bar\"]').closest('li'),s=[...l.querySelectorAll('small')].map(x=>x.getBoundingClientRect());return s.length==2&&s[0].bottom<=s[1].top+1&&s[1].right<=l.querySelector('.line').getBoundingClientRect().left})()"))
    G.wait_for_timeout(300);ok('três toques seguidos silenciam os três',G.locator('#mudos [aria-pressed=true]').all_inner_texts()==['Bar: silenciado','Ana: silenciado','Simão: silenciado'])
    if len(sys.argv)>1:
        G.wait_for_selector('#aviso',state='hidden',timeout=15000);G.locator('#silencio').scroll_into_view_if_needed();G.wait_for_timeout(300);G.screenshot(path=str(pathlib.Path(sys.argv[1])/'silenciar.png'))
    ok('o tablet silenciado mostra que está silenciado','Silenciado' in S.evaluate("getComputedStyle(document.querySelector('#vivo'),'::after').content") and H.evaluate("getComputedStyle(document.querySelector('#vivo'),'::after').content")=='none')
    H.click('#atalhos >> text=ÁGUA DE COCO');H.click('#avisar');G.wait_for_selector('#pop[open]');G.click('#popOk');S.wait_for_selector('#lista >> text=ÁGUA DE COCO');S.wait_for_timeout(500)
    ok('silenciado não recebe pop-up nem som, mas vê a lista',S.is_hidden('#pop') and B.is_hidden('#pop') and 'tocar' not in S.evaluate('Tablet.x.join()') and 'tocar' not in B.evaluate('Tablet.x.join()'))
    ok('silenciado não conta como quem falta ver','Simão' not in G.inner_text('#lista') and 'Viram 0 de 4' in G.inner_text('#lista'))
    G.click('#mudos >> text=Simão');S.wait_for_selector('#pop[open]');ok('ao religar, recebe o que perdeu','ÁGUA DE COCO' in S.inner_text('#pop').upper());S.click('#popOk');G.wait_for_timeout(300);ok('e volta a contar','Viram 1 de 5' in G.inner_text('#lista'))
    G.click('#mudos >> text=Simão');G.wait_for_timeout(300);S.click('#sair');pin(S,'Simão');ok('quem chega e entra com a senha volta a receber',S.evaluate("Tablet.x.filter(x=>x.startsWith('ouvir ')).at(-1)")!='ouvir 0' and 'mudo' not in S.get_attribute('#app','class').split())
    if S.is_visible('#pop'):S.click('#popOk')
    H.click('#atalhos >> text=COCA ZERO KS');H.click('#avisar');S.wait_for_selector('#pop[open]');ok('e recebe o próximo aviso',True)
    B.click('#sair');pin(B,'Bar');B.wait_for_timeout(400);ok('o bar continua sem barulho mesmo entrando de novo',B.is_hidden('#pop') and 'tocar' not in B.evaluate('Tablet.x.join()') and B.evaluate("Tablet.x.filter(x=>x.startsWith('ouvir ')).at(-1)")=='ouvir 0')
    if G.is_visible('#pop'):G.click('#popOk')
    G.fill('#novoNome','Eric');G.click('#formNome button');G.wait_for_timeout(300);ok('incluir alguém não religa ninguém',G.locator('#mudos [aria-pressed=true]').count()==3)
    G.click('[aria-label="Tirar Ana"]');G.wait_for_timeout(300);ok('tirar da equipe tira do silêncio',G.locator('#mudos [aria-pressed=true]').count()==2);c.close()
    # ---------- aviso de versão nova ----------
    for v,mostra in ((7,True),(6,False)):
        c=mundo(True,'dark',base());corpo='{"versao":%d}'%v;c.route('**/versao.json',lambda r:r.fulfill(body=corpo,content_type='application/json',headers={'access-control-allow-origin':'*'}))
        q=c.new_page();q.set_viewport_size({'width':600,'height':960});q.add_init_script(PONTE.replace('pronto(){}','pronto(){},versao(){return 6},atualizar(){this.x.push("atualizar")}'));q.goto('https://app.test/?ap=60');q.fill('#ativa input','tablet123');q.click('#ativa .sun');q.wait_for_selector('#nomes button');q.wait_for_timeout(500)
        ok('versão nova: aparece o aviso' if mostra else 'versão igual: não aparece',q.is_visible('#versao')==mostra)
        if mostra:
            if len(sys.argv)>1:q.wait_for_timeout(300);q.screenshot(path=str(pathlib.Path(sys.argv[1])/'versao-nova.png'))
            q.click('#versao button');ok('Atualizar chama o Android',q.evaluate('Tablet.x.at(-1)')=='atualizar')
        c.close()
    # ---------- acesso do bar ----------
    print('--- acesso do bar')
    d=base();d['config/equipe']={'nomes':['Bar','Barbosa',*NOMES[:5]]};c=mundo(True,'dark',d)
    def ap(gerente,i):
        q=c.new_page();q.set_viewport_size({'width':600,'height':960});q.on('pageerror',lambda e:erros.append(str(e)))
        if not gerente:q.add_init_script(PONTE)
        q.goto('https://app.test/?ap=bar%d'%i);q.fill('#ativa input','gerente123' if gerente else 'tablet123');q.click('#ativa .sun');q.wait_for_selector('#nomes button');q.wait_for_timeout(300);return q
    G,B,H,D=ap(True,1),ap(False,2),ap(False,3),ap(False,4)
    G.click('#adminEntrar');G.fill('#senhaAdm','abcd');G.fill('#senhaAdm2','abcd');G.click('#entrarAdm');G.wait_for_selector('#app:not([hidden])')
    B.click('#nomes >> text=/^Bar$/')
    for x in '1234':B.click(f'#teclas >> text="{x}"')
    B.wait_for_selector('#app:not([hidden])');pin(H,'Hugo');pin(D,'Barbosa')
    ok('gerente vê qual nome é o do bar',G.locator('#equipe >> text=Também diz o que voltou').count()==1)
    ok('bar não vê a parte do gerente',B.is_hidden('#gestao') and B.is_hidden('#lembrar'))
    H.click('#atalhos >> text=ÁGUA DE COCO');H.click('#avisar')
    for q in (B,D,G):q.wait_for_selector('#pop[open]');q.click('#popOk')
    B.wait_for_selector('#lista >> text=Voltou');ok('bar tem o botão Voltou, sem Apagar nem sugestão',B.locator('#lista button').count()==1)
    ok('garçom não tem o botão, nem a Barbosa',H.locator('#lista button').count()==0 and D.locator('#lista button').count()==0)
    if len(sys.argv)>1:B.wait_for_timeout(400);B.screenshot(path=str(pathlib.Path(sys.argv[1])/'bar-em-falta.png'))
    B.click('#lista >> text=Voltou');H.wait_for_selector('#pop[open]');D.wait_for_selector('#pop[open]');ok('bar marca que voltou e a equipe é avisada','Pode vender de novo' in H.inner_text('#pop'));H.click('#popOk');D.click('#popOk')
    if G.is_visible('#pop'):G.click('#popOk')
    ok('gerente vê que foi o bar',', por Bar.' in G.inner_text('#historico'));ok('garçom não vê a lista Já voltaram',H.is_hidden('#jaVoltou') and D.is_hidden('#jaVoltou'))
    if len(sys.argv)>1:B.wait_for_selector('#aviso',state='hidden');B.screenshot(path=str(pathlib.Path(sys.argv[1])/'bar-ja-voltaram.png'))
    B.click('#voltaram >> text=Não voltou');H.wait_for_selector('#pop[open]');D.wait_for_selector('#pop[open]');ok('bar diz que não voltou: todos veem Estamos sem, em nome do bar','Estamos sem' in H.inner_text('#pop') and 'Aviso de Bar' in H.inner_text('#pop'))
    H.click('#popOk');D.click('#popOk');H.wait_for_timeout(400);ok('e ninguém recebe Voltou por engano',H.is_hidden('#pop') and D.is_hidden('#pop') and B.is_hidden('#jaVoltou'))
    B.click('#avisoBt');H.wait_for_selector('#pop[open]');ok('Desfazer do bar funciona','Pode vender de novo' in H.inner_text('#pop'))
    # voltou e acabou de novo antes de o garçom ler: só pode aparecer a falta
    B.fill('#item','ÁGUA DE COCO, caju');B.click('#avisar');H.wait_for_function("document.querySelector('#popTopo').textContent=='Estamos sem'");ok('bar lança itens, até um que não estava na lista','Caju' in H.inner_text('#pop'))
    H.click('#popOk');H.wait_for_timeout(500);ok('acabou de novo: não aparece Pode vender',H.is_hidden('#pop'))
    ok('o item novo vira botão depois de voltar',(lambda:(B.click('[aria-label="Caju voltou"]'),B.wait_for_selector('#atalhos >> text=Caju'),True)[2])())
    c.close()
    # ---------- 3. o pop-up por cima dos outros apps ----------
    print('--- pop-up do Android')
    for tam in ((600,960),(960,600),(800,1280)):
        for nomeC,l in {'um item':[('ÁGUA DE COCO','Hugo')],'dois itens':[('ÁGUA DE COCO','Hugo'),('GELO','Hugo')],'duas pessoas':[('ÁGUA DE COCO','Hugo'),('GELO','Bruno')]}.items():
            d=base();av=[{'id':'a%d'%i,'item':x,'quem':q,'em':AG-60000*(i+1),'status':'falta','vistos':{}} for i,(x,q) in enumerate(l)]
            for a in av:d['avisos/'+a['id']]={k:v for k,v in a.items() if k!='id'}
            c=mundo(True,'dark',d);P=aparelho(c,True,False,tam);pin(P,'Simão');P.wait_for_selector('#pop[open]');P.wait_for_timeout(200);cx=P.locator('#pop').bounding_box()
            Q=c.new_page();Q.set_viewport_size({'width':tam[0],'height':tam[1]});Q.on('pageerror',lambda e:erros.append(str(e)));Q.clock.set_fixed_time(AG/1000);Q.add_init_script(PONTE);Q.goto('https://app.test/pop.html');Q.add_style_tag(content=CALMA)
            Q.evaluate('d=>mostra(d)',{'tipo':'falta','n':'Simão','l':av,'trocas':{'agua de coco':'ÁGUA SEM GÁS'},'fotos':{i:d['config/fotos/pessoas/'+i]['f'] for i in IDS}});Q.wait_for_timeout(200)
            A,B=[Image.open(io.BytesIO(x.locator('#pop').screenshot())).convert('RGB') for x in (P,Q)]
            if nomeC=='um item' and len(sys.argv)>1 and tam[0]==600:
                Q.evaluate("document.body.style.background='#7a8b99'");Q.screenshot(path=str(pathlib.Path(sys.argv[1])/'pop-por-cima.png'));Q.evaluate("document.body.style.background=''")
            dif=ImageChops.difference(A,B) if A.size==B.size else None
            # os cantos arredondados deixam ver o fundo, que é outro app: compara só o cartão
            igual=dif is not None and cx==Q.locator('#pop').bounding_box() and dif.crop((16,16,A.width-16,A.height-16)).getbbox() is None
            ok(f'igual ao pop-up do app: {nomeC}, tela {tam[0]}x{tam[1]}',igual)
            Q.click('#popOk');ok('Entendi avisa o Android',Q.evaluate('Tablet.x.join()')=='entendi') if nomeC=='um item' and tam[0]==600 else None;c.close()
    ok('nenhum erro nas páginas',not erros)
    if erros:print(erros[:5])
    b.close()
print('TUDO CERTO' if not ruins else f'{len(ruins)} FALHAS: '+'; '.join(ruins));sys.exit(bool(ruins))
