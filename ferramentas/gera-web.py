"""Gera web/index.html e web/pop.html a partir de referencia/original.html.
As telas e as regras vêm do original; aqui só entram as trocas listadas em TROCAS."""
import re,pathlib
R=pathlib.Path(__file__).resolve().parent.parent
s=(R/'referencia/original.html').read_text(encoding='utf8')
s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s)
i=s.index('<script type="module">const h=self.claude');s=s[:i]+s[s.index('</script>',i)+10:]
# aviso livre do gerente (status "aviso"): o mesmo pop-up, em vermelho, sem "Estamos sem" nem "Voltou"
POPUP=[
 ("tipo==='falta'?(l.every(a=>visto(a,n))?'Ainda estamos sem':'Estamos sem'):","tipo==='aviso'?(itens.length>1?'Avisos':'Aviso'):tipo==='falta'?(l.every(a=>visto(a,n))?'Ainda estamos sem':'Estamos sem'):"),
 ("if(tipo==='falta')for(const a of [...l]","if(tipo!=='volta')for(const a of [...l]"),
 ("const cara=JSON.stringify([gente,fotosV]);","const de=tipo==='aviso'?'De ':'Aviso de ',cara=JSON.stringify([tipo,gente,fotosV]);"),
 ("el('span',{textContent:'Aviso de '+gente[0]})","el('span',{textContent:de+gente[0]})"),
 ("el('small',{textContent:'Aviso de '+q})","el('small',{textContent:de+q})"),
 ("$('popFim').textContent=tipo==='falta'?'Atenção!!!':'Pode vender de novo';","$('popFim').textContent=tipo==='falta'?'Atenção!!!':'Pode vender de novo';$('popFim').hidden=tipo==='aviso';"),
 ("'Desde '+hora(tipo==='falta'?l[0].em:l[0].voltouEm)","(tipo==='aviso'?'Enviado ':'Desde ')+hora(tipo==='volta'?l[0].voltouEm:l[0].em)"),
]
ESTILO_AVISO='''#pop.aviso{background:#b3170d;color:#fff}
#pop.aviso #popItens{color:#fff;font-size:clamp(38px,8vw,68px);line-height:1.04;text-wrap:balance}
#pop.aviso #popItens.muitos{font-size:clamp(30px,6vw,48px)}
#pop.aviso #popItens small{color:#fff}
#pop.aviso #popItens.muitos>*+*{border-top:3px solid #ffffff66;margin-top:16px;padding-top:16px}
#pop.aviso #popTopo{color:var(--sun)}
#pop.aviso #popOk{background:var(--sun);color:var(--sunink)}
'''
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
 ("function entra(q){eu=q;","function entra(q){eu={...q,bar:!q.admin&&ehBar(q.nome)};dispensa=eu.bar?0:mudo(q.nome)?.t||0;window.Tablet?.ouvir?.(String(dispensa));window.Tablet?.entrou(q.nome);$('app').classList.toggle('bar',eu.bar);"),
 ("function sai(){eu=null;","function sai(){eu=null;window.Tablet?.saiu();"),
 ("$('sair').onclick=sai;","$('sair').onclick=()=>{window.Tablet?.esqueceu();sai()};"),
 # painel do gerente num tablet em pé: com três colunas os botões cobriam os nomes
 ('@media(min-width:760px){#gestao{grid-template-columns:repeat(3,minmax(0,1fr))}}','@media(min-width:760px){#gestao{grid-template-columns:repeat(2,minmax(0,1fr))}}\n  @media(min-width:1100px){#gestao{grid-template-columns:repeat(3,minmax(0,1fr))}}'),
 # silenciar: o gerente escolhe de quem é o tablet que fica quieto. Vale até ele religar ou até a pessoa entrar no app
 # (no Bar o silêncio não sai sozinho). Fica junto da equipe, em config/equipe: mudos=[{n:nome,t:quando}]
 ("let equipeOk=false,","let mudos=[],dispensa=0;\nconst mudo=n=>mudos.find(m=>m.n===n),calado=()=>{const m=eu&&!eu.admin&&mudo(eu.nome);return !!m&&m.t!==dispensa};\nlet equipeOk=false,"),
 ("function popup(){\n  if(!eu||!confirmado)return;","function popup(){\n  if(!eu||!confirmado)return;\n  $('app').classList.toggle('mudo',calado());if(calado()){popAtual=null;caraSig='';if($('pop').open)$('pop').close();return}"),
 ("if(s===assinatura)return;assinatura=s;","if(s+JSON.stringify(mudos)===assinatura)return;assinatura=s+JSON.stringify(mudos);"),
 ("devem=equipe.filter(n=>!autores.includes(n))","devem=equipe.filter(n=>!autores.includes(n)&&(!mudo(n)||viu(n)))"),
 ("equipe=[...(s.data()?.nomes||[])];","equipe=[...(s.data()?.nomes||[])];mudos=[...(s.data()?.mudos||[])];"),
 ("const salvaEquipe=nomes=>grava(()=>db.doc('config/equipe').set({nomes}));","const salvaEquipe=(nomes,m=mudos)=>{mudos=m.filter(x=>nomes.includes(x.n));return grava(()=>db.doc('config/equipe').set({nomes,mudos}))};"),
 ('  <section id="gestao" hidden>\n','''  <section id="gestao" hidden>
    <div id="silencio"><h2>Silenciar tablets</h2><p>Toque em quem não vai trabalhar. O tablet dessa pessoa não toca nem mostra o aviso. Volta quando você tocar de novo, ou quando ela entrar no app.</p><div id="mudos"></div></div>
'''),
 ("  if(!sujo)$('cardapio').value=","""  $('mudos').replaceChildren(...equipe.map(n=>el('button',{textContent:n+(mudo(n)?': silenciado':''),ariaPressed:String(!!mudo(n)),onclick:()=>{const antes=mudos,m=mudo(n);
    salvaEquipe(equipe,m?mudos.filter(x=>x.n!==n):[...mudos,{n,t:Date.now()}]).then(ok=>ok&&diga(m?n+' volta a receber os avisos.':n+' não recebe mais os avisos.',()=>salvaEquipe(equipe,antes)));tudo()}})));
  if(!sujo)$('cardapio').value="""),
 ('<section id="entrada">\n','<section id="entrada">\n  <div id="versao" hidden><span>Tem versão nova do app</span><button class="sun" onclick="Tablet.atualizar()">Atualizar</button></div>\n'),
 # avisos livres: só o gerente manda e tira; todos veem no pop-up e na lista até ele tirar
 ('    <section id="lancar">\n','''    <section id="recados" hidden><h2>Avisos</h2>
      <form id="formRecado" autocomplete="off"><input id="recado" maxlength="140" placeholder="Ex.: só temos 2 unidades do vinho" aria-label="Aviso para a equipe" enterkeyhint="send"><button id="mandaRecado" class="sun" disabled>Avisar todos</button></form>
      <ul id="listaRecados"></ul></section>
    <section id="lancar">
'''),
 ("/* ---------- quadro ---------- */","""/* ---------- avisos livres ---------- */
let gerais=[],recadosSig='';
function recados(){
  const l=[...gerais].sort((a,b)=>b.em-a.em),s=JSON.stringify([l,equipe,mudos,eu,new Date().toDateString()]);
  $('recados').hidden=!eu.admin&&!l.length;$('formRecado').hidden=!eu.admin;if(s===recadosSig)return;recadosSig=s;
  $('listaRecados').replaceChildren(...l.map(a=>{const li=el('li',{},el('span',{},el('b',{textContent:a.item}),el('small',{textContent:'De '+a.quem+', '+hora(a.em)})));
    if(eu.admin){const devem=equipe.filter(n=>!mudo(n)||visto(a,n)),faltam=devem.filter(n=>!visto(a,n));
      if(devem.length)li.firstChild.append(el('small',{textContent:faltam.length?'Viram '+(devem.length-faltam.length)+' de '+devem.length+'. Ainda não: '+faltam.join(', ')+'.':'Toda a equipe já viu.'}));
      li.append(el('button',{className:'line',textContent:'Tirar',ariaLabel:'Tirar aviso: '+a.item,onclick:()=>tiraRecado(a)}))}
    return li}));
}
async function tiraRecado(a){if(await grava(()=>db.doc('avisos/'+a.id).update({status:'fim',fimEm:Date.now()})))diga('Aviso retirado.',()=>grava(()=>db.doc('avisos/'+a.id).update({status:'aviso'})))}
$('recado').addEventListener('input',()=>$('mandaRecado').disabled=!limpa($('recado').value));
$('formRecado').onsubmit=async e=>{e.preventDefault();const item=limpa($('recado').value);if(!item||!eu?.admin)return;
  $('recado').value='';$('recado').blur();$('mandaRecado').disabled=true;
  const demora=setTimeout(()=>diga('Ainda enviando. Confira a internet deste aparelho.'),6000),em=Date.now(),id=em.toString(36)+Math.random().toString(36).slice(2,8);
  const foi=await grava(()=>db.doc('avisos/'+id).set({item,quem:eu.nome,em,status:'aviso',vistos:{}}));clearTimeout(demora);
  if(foi)diga('Aviso enviado para a equipe.',()=>tiraRecado({id}));else if(!$('recado').value){$('recado').value=item;$('mandaRecado').disabled=false}};

/* ---------- quadro ---------- */"""),
 ("  const tipo=f.length?'falta':v.length?'volta':null,l=tipo==='falta'?f:v;","  const g=gerais.filter(a=>!visto(a,n)&&novo('aviso',a)),tipo=f.length?'falta':g.length?'aviso':v.length?'volta':null,l=tipo==='falta'?f:tipo==='aviso'?g:v;"),
 ("const marca=(tipo,a)=>tipo+a.id+(tipo==='volta'?","const marca=(tipo,a)=>tipo+a.id+(tipo==='aviso'?a.rev||'':tipo==='volta'?"),
 ("{[p.tipo==='falta'?'vistos':'vistosVolta']:{[n]:Math.max(Date.now(),p.tipo==='falta'?lembrete:p.l[0].voltouEm)}}","{[p.tipo==='volta'?'vistosVolta':'vistos']:{[n]:Math.max(Date.now(),p.tipo==='falta'?lembrete:p.l[0].voltouEm||0)}}"),
 ("  db.collection('avisos').where('status','==','voltou')","  db.collection('avisos').where('status','==','aviso').limit(50).onSnapshot(s=>{gerais=le(s);tudo()},caiu);\n  db.collection('avisos').where('status','==','voltou')"),
 # acesso do bar: quem se chama "Bar" na equipe é um garçom que também diz o que voltou e o que não voltou
 ("const idFoto=n=>","const ehBar=n=>/(^| )bar( |$)/.test(chave(n));\nconst idFoto=n=>"),
 ('@media(max-width:759px){.admin #quadro{order:-1}}','@media(max-width:759px){.admin #quadro,.bar #quadro{order:-1}}'),
 ('</style>\n<div id="app" hidden>',ESTILO_AVISO+"""#recados{grid-column:1/-1;padding:24px clamp(16px,3vw,36px);border-bottom:1px solid var(--line)}
@media(min-width:760px){#palco:has(#recados:not([hidden])){grid-template-rows:auto 1fr}}
@media(max-width:759px){#recados{order:-2}}
#recados h2{font-size:clamp(28px,4vw,36px);margin-bottom:10px}
#formRecado{display:grid;gap:10px}
@media(min-width:760px){#formRecado{grid-template-columns:minmax(0,1fr) auto}}
#recadoMsg{color:var(--soft);font-size:16px;margin:8px 0 0}
#listaRecados{list-style:none;margin:0;padding:0}
.admin #listaRecados:not(:empty){margin-top:18px}
#listaRecados li{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:12px 0;border-top:1px solid var(--line)}
#listaRecados li:first-child{border-top:0}
#listaRecados b{display:block;font:800 26px/1.1 var(--big);overflow-wrap:anywhere}
#listaRecados small{display:block;font-size:15px;color:var(--soft);margin-top:4px}
#listaRecados button{flex:none;min-height:48px}
#silencio{grid-column:1/-1}
#mudos{display:flex;flex-wrap:wrap;gap:10px}
#mudos button{background:light-dark(#f4e7e3,#33241f);font-weight:600;font-size:18px}
#mudos button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
.mudo #vivo::after{content:". Silenciado pelo gerente"}
#versao{position:fixed;inset:0 0 auto;z-index:2;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:8px 20px;padding:12px 16px;background:#1b1210;color:#fff;font-size:20px;font-weight:600}
#versao[hidden]{display:none}
#jaVoltou{margin-top:36px}
#jaVoltou h2{font-size:30px}
#jaVoltou ul{list-style:none;margin:10px 0 0;padding:0}
#jaVoltou li{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:12px 0;border-top:2px solid #ffffff59}
#jaVoltou b{display:block;font:800 28px/1.05 var(--big);overflow-wrap:anywhere}
#jaVoltou li button{flex:none}
</style>
<div id="app" hidden>"""),
 ('<ul id="lista"></ul></section>','<ul id="lista"></ul><div id="jaVoltou" hidden><h2>Já voltaram</h2><ul id="voltaram"></ul></div></section>'),
 ("    return li}));\n}\n$('lembrar')","""    if(eu.bar)li.append(el('div',{className:'acoes'},el('button',{className:'sun',textContent:'Voltou',ariaLabel:a.item+' voltou',onclick:()=>voltou(as)})));
    return li}));
}
// só no bar: o que voltou nas últimas 12 horas, para corrigir se foi engano
let voltaramSig='';
function voltaram(){
  const fora=new Set(emFalta().map(a=>chave(a.item))),m=new Map();
  if(eu.bar)for(const a of avisos)if(a.status==='voltou'&&a.voltouEm>Date.now()-12*36e5&&!fora.has(chave(a.item))){const k=chave(a.item);if(!(m.get(k)?.voltouEm>=a.voltouEm))m.set(k,a)}
  const l=[...m.values()].sort((a,b)=>b.voltouEm-a.voltouEm),s=JSON.stringify([l,new Date().toDateString()]);
  $('jaVoltou').hidden=!l.length;if(s===voltaramSig)return;voltaramSig=s;
  $('voltaram').replaceChildren(...l.map(a=>el('li',{},el('span',{},el('b',{textContent:a.item}),'Voltou '+hora(a.voltouEm)+(a.voltouPor?', por '+a.voltouPor:'')),el('button',{className:'line',textContent:'Não voltou',ariaLabel:a.item+' não voltou',onclick:()=>naoVoltou(a)}))));
}
async function naoVoltou(a){const t=Date.now(),n=eu.nome,{id,voltouEm,voltouPor,vistosVolta,checado,...d}=structuredClone(a);
  if(await grava(()=>db.doc('avisos/'+id).set({...d,quem:n,em:t,rev:t,status:'falta',vistos:{[n]:t}})))
    diga(a.item+' continua em falta. Todos serão avisados.',async()=>{const v=Date.now(),{id,...o}=structuredClone(a);await grava(()=>db.doc('avisos/'+id).set({...o,voltouEm:v,voltouPor:n,vistosVolta:{[n]:v}}))})}
$('lembrar')"""),
 ("botao();atalhos();quadro();gestao();popup();checa()}","botao();atalhos();recados();quadro();voltaram();gestao();popup();checa()}"),
 # quem disse que voltou
 ("update({status:'voltou',voltouEm:t,","update({status:'voltou',voltouEm:t,voltouPor:eu.nome,"),
 ("'. Voltou '+hora(a.voltouEm)+'.'","'. Voltou '+hora(a.voltouEm)+(a.voltouPor&&a.voltouPor!==ADMIN?', por '+a.voltouPor:'')+'.'"),
 ("'Senha própria':'Senha 1234'})","'Senha própria':'Senha 1234'}),...(ehBar(n)?[el('small',{textContent:'Também diz o que voltou'})]:[])"),
 # item que acabou de novo não pode aparecer como "Pode vender de novo" (a mesma regra está em Regras.java)
 ("  const v=avisos.filter(a=>a.status==='voltou'&&","  const fora=new Set(emFalta().map(a=>chave(a.item))),v=avisos.filter(a=>a.status==='voltou'&&!fora.has(chave(a.item))&&"),
]
for a,b in TROCAS+POPUP:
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
for a,b in POPUP:
    assert corpo.count(a)==1,(corpo.count(a),a[:70]);corpo=corpo.replace(a,b)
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
{foto}{salta}{css}{ESTILO_AVISO}</style>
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
