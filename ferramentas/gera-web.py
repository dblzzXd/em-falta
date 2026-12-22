"""Gera web/index.html e web/pop.html a partir de referencia/original.html.
As telas e as regras vêm do original; aqui só entram as trocas listadas em TROCAS."""
import re,pathlib
R=pathlib.Path(__file__).resolve().parent.parent
s=(R/'referencia/original.html').read_text(encoding='utf8')
s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s)
i=s.index('<script type="module">const h=self.claude');s=s[:i]+s[s.index('</script>',i)+10:]
TROCAS=[
 ('<title>Em falta</title>','''<title>Em falta</title>
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icone.png"><link rel="apple-touch-icon" href="icone.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Em falta"><meta name="robots" content="noindex">'''),
 # o banco: firebase.js entrega as mesmas funções que a página usava dentro do Claude
 ('<script>\n{\nconst $=','<script>{let ok;const p=new Promise(r=>ok=r);window.claude={use:n=>p.then(b=>b[n]??null)};window.__banco=ok}</script>\n<script type="module" src="firebase.js"></script>\n<script>\n{\nconst $='),
 ('Esta conta só consegue ver. Peça ao admin para convidá-la como Editor.','Este aparelho não tem permissão para enviar. Fale com o admin.'),
 ('Atualize o app do Claude.','Atualize o tablet.'),
 ('Confira o Wi-Fi e se este aparelho está logado no Claude.','Confira o Wi-Fi.'),
 ('Abra esta página pelo Claude para usar os avisos.','Não consegui abrir os avisos. Reabra o app.'),
 ('Entre em uma conta do Claude neste aparelho para usar os avisos.','Não consegui abrir os avisos. Reabra o app.'),
 ('Desconectado. Reabra a página.','Desconectado. Reabra o app.'),
 ('Não consegui abrir os avisos. Reabra a página.','Não consegui abrir os avisos. Reabra o app.'),
 # conversa com a parte Android (window.Tablet só existe dentro do aplicativo)
 ("function toca(){if(Date.now()-ultimoSom<1500)return;ultimoSom=Date.now();","function toca(){if(Date.now()-ultimoSom<1500)return;ultimoSom=Date.now();if(window.Tablet){if(!document.hidden)Tablet.tocar();return}"),
 ("function entra(q){eu=q;","function entra(q){eu=q;window.Tablet?.entrou(q.nome);"),
 ("function sai(){eu=null;","function sai(){eu=null;window.Tablet?.saiu();"),
 ("$('sair').onclick=sai;","$('sair').onclick=()=>{window.Tablet?.esqueceu();sai()};"),
]
for a,b in TROCAS:
    assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
(R/'web/index.html').write_text(s,encoding='utf8')

# pop.html: o mesmo pop-up, para aparecer por cima dos outros apps
o=(R/'referencia/original.html').read_text(encoding='utf8')
base=re.search(r'<style>\n(:root.*?)</style>',o,re.S)[1]
foto=re.search(r'\.foto\{.*?\}\n',o)[0]
salta=re.search(r'@keyframes salta.*?\n',o)[0]
css=re.search(r'<style>\n(#pop\{.*?)</style>',o,re.S)[1]
css=''.join(l+'\n' for l in css.split('\n') if l.startswith('#pop') or l.startswith('@keyframes bate'))
fontes=re.search(r'<link rel="preconnect".*?display=swap">',o,re.S)[0]
dlg=re.search(r'<dialog id="pop".*?</dialog>',o,re.S)[0]
def linhas(ini,fim):
    a=o.index(ini);return o[a:o.index(fim,a)]
util=linhas("const $=i=>","const SEP=")
hora=linhas("const hora=t=>","const faz=")
corpo=linhas("  const itens=[...new Map(l.map","  popAtual={tipo,l};")+linhas("  $('pop').className=tipo;","  if(l.some(a=>!tocados")
js=f'''{util}const ADMIN='Admin';
{hora}let fotos=new Map(),trocas=new Map(),fotosV=0,caraSig='';
const oferece=i=>limpa(trocas.get(chave(i)));
const idFoto=n=>chave(n).replace(/[^a-z0-9]+/g,'-')||'x';
const rosto=(n,f=fotos.get(idFoto(n)))=>f?el('img',{{className:'foto',src:f,alt:''}}):el('span',{{className:'foto',textContent:n[0].toUpperCase(),ariaHidden:'true'}});
const visto=(a,n)=>Math.max(a.quem===n&&!a.rev?a.em:0,a.vistos?.[n]||0);
// d vem do Android: tipo, n (quem está no tablet), l (avisos), trocas e fotos
function mostra(d){{
  const tipo=d.tipo,n=d.n,l=d.l;trocas=new Map(Object.entries(d.trocas||{{}}));fotos=new Map(Object.entries(d.fotos||{{}}));fotosV++;
{corpo}}}
$('pop').addEventListener('cancel',e=>e.preventDefault());
$('popOk').onclick=()=>window.Tablet?.entendi();
window.Tablet?.pronto();'''
(R/'web/pop.html').write_text(f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aviso</title>
{fontes}
<style>
{base}html,body{{background:transparent}}
#popOk:focus{{outline:none}}
{foto}{salta}{css}</style>
</head>
<body>
{dlg}
<script>
{js}
</script>
</body>
</html>
''',encoding='utf8')
print('ok')
