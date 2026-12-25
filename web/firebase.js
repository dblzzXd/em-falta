// Liga a página ao Firebase e entrega as mesmas funções de banco que ela já usava.
import {initializeApp} from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js';
import {getAuth,onAuthStateChanged,signInWithEmailAndPassword} from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js';
import {getFirestore,doc,collection,query,where,orderBy,limit,getDocFromServer,setDoc,updateDoc,deleteDoc,onSnapshot,FieldPath} from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js';

const TABLET='tablet@example.com',GERENTE='admin@example.com'; // os mesmos e-mails de firestore.rules
const noTablet=!!window.Tablet;
const el=(t,p,...k)=>{const e=document.createElement(t);Object.assign(e,p);e.append(...k);return e};

/* ---------- telas que só aparecem na primeira vez ---------- */
document.head.append(el('style',{textContent:`
#ativa{position:fixed;inset:0;z-index:9;overflow:auto;background:var(--red);color:#fff;padding:clamp(24px,6vw,64px) clamp(16px,5vw,64px);display:grid;align-content:center}
#ativa form{display:grid;gap:16px;width:100%;max-width:560px;margin-inline:auto}
#ativa h1{font-size:clamp(44px,9vw,76px)}#ativa p{font-size:19px}#ativa input{color:var(--ink)}#ativa button{min-height:60px;font-size:20px}`}));
let tela;
function telaCheia(titulo,texto,...campos){tela?.remove();const msg=el('p',{textContent:texto});msg.setAttribute('role','status');
  tela=el('section',{id:'ativa'},el('form',{autocomplete:'off'},el('h1',{textContent:titulo}),msg,...campos));document.body.append(tela);return {form:tela.firstChild,msg}}
const fecha=()=>{tela?.remove();tela=null};

/* ---------- banco com a mesma forma que a página espera ---------- */
const traduz=e=>{const c=String(e?.code||'').replace('firestore/','');return {code:c==='permission-denied'?'invalid_argument':c==='resource-exhausted'?'quota_exceeded':c}};
const faz=p=>p.catch(e=>{throw traduz(e)});
// {vistos:{João:1}} vira o caminho vistos > João, para não apagar o "visto" dos outros
function caminhos(o,pre=[]){const r=[];for(const[k,v]of Object.entries(o)){const c=[...pre,k];
  if(v&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).length)r.push(...caminhos(v,c));else r.push(new FieldPath(...c),v)}return r}
const ouve=(alvo,f,e,forma)=>onSnapshot(alvo,{includeMetadataChanges:true},s=>f(forma(s)),x=>e?.(traduz(x)));
const umDoc=s=>({id:s.id,exists:s.exists(),data:()=>s.data(),metadata:{fromCache:s.metadata.fromCache}});
function fazBanco(fs){
  return {
    doc:p=>{const r=doc(fs,p);return {set:d=>faz(setDoc(r,d)),update:d=>faz(updateDoc(r,...caminhos(d))),delete:()=>faz(deleteDoc(r)),onSnapshot:(f,e)=>ouve(r,f,e,umDoc)}},
    collection:p=>{const q={w:null,o:null,n:100,
      where(a,_,v){q.w=[a,v];return q},orderBy(a,d='asc'){q.o=[a,d];return q},limit(n){q.n=n;return q},
      onSnapshot(f,e){const c=[];
        // filtro + ordem juntos pediriam um índice extra no Firebase: ordena lá e filtra aqui
        if(q.o)c.push(orderBy(...q.o));else if(q.w)c.push(where(q.w[0],'==',q.w[1]));
        return ouve(query(collection(fs,p),...c,limit(q.n)),f,e,s=>({docs:s.docs.filter(d=>!q.w||d.data()[q.w[0]]===q.w[1]).map(umDoc),metadata:{fromCache:s.metadata.fromCache}}))}};
      return q}
  };
}

/* ---------- traz equipe, fotos, cardápio e sugestões do app antigo ---------- */
async function trazDados(fs){
  let s;try{s=await getDocFromServer(doc(fs,'config/equipe'))}catch{return}
  if(s.exists())return;
  await new Promise(fim=>{
    const arq=el('input',{type:'file',accept:'.json,application/json'}),bt=el('button',{className:'sun',textContent:'Trazer os dados'}),nao=el('button',{type:'button',className:'line',textContent:'Começar vazio'});
    arq.setAttribute('aria-label','Arquivo dados-iniciais.json');
    const {form,msg}=telaCheia('Trazer os dados','Escolha o arquivo dados-iniciais.json para trazer equipe, fotos, cardápio e sugestões.',arq,bt,nao);
    nao.onclick=async()=>{nao.disabled=true;try{await setDoc(doc(fs,'config/equipe'),{nomes:[]});fecha();fim()}catch{nao.disabled=false;msg.textContent='Não deu para salvar. Confira a internet.'}};
    form.onsubmit=async e=>{e.preventDefault();if(!arq.files[0]){msg.textContent='Escolha o arquivo primeiro.';return}
      bt.disabled=true;msg.textContent='Trazendo…';
      try{const d=JSON.parse(await arq.files[0].text());if(d.app!=='em-falta')throw 0;
        const l=Object.entries(d.docs).filter(([p])=>p.startsWith('config/')&&p!=='config/senhas').sort(([a])=>a==='config/equipe'?1:-1); // a equipe por último: se cair no meio, a tela volta
        for(const[p,v]of l)await setDoc(doc(fs,p),v);fecha();fim()}
      catch{bt.disabled=false;msg.textContent='Não deu certo. Confira o arquivo e a internet e tente de novo.'}};
  });
}

/* ---------- versão nova do aplicativo ---------- */
// a página do gerente publica o número da última versão; o tablet compara com a dele na tela de entrada
if(window.Tablet?.versao){
  const confere=async()=>{try{const r=await fetch('https://dblzzxd.github.io/em-falta/versao.json',{cache:'no-store'});if(r.ok)document.getElementById('versao').hidden=!((await r.json()).versao>Tablet.versao())}catch{}};
  confere();setInterval(confere,36e5);
}

/* ---------- entrada do aparelho ---------- */
(async()=>{
  const cfg=await (await fetch('firebase-config.json',{cache:'no-store'})).json();
  if(!cfg.apiKey||cfg.apiKey.includes('COLE')){telaCheia('Falta configurar','Preencha o arquivo web/firebase-config.json com os dados do Firebase.');return}
  const app=initializeApp(cfg),auth=getAuth(app),fs=getFirestore(app);
  let entregue=false;
  // a tela e os avisos por cima dos outros apps têm logins separados; os dois precisam valer
  const foraLigada=()=>!noTablet||Tablet.ligado?.()!==false;
  const esperaFora=async()=>{for(let i=0;i<40&&!foraLigada();i++)await new Promise(r=>setTimeout(r,500));return foraLigada()};
  let semFora=false,ativando=false;
  // no aplicativo entram duas contas: a dos tablets da equipe e a do gerente, no aparelho dele
  let conta=noTablet?TABLET:GERENTE;
  const chegou=async u=>{
    if(ativando)return;
    if(noTablet&&!entregue&&u?.email===GERENTE)conta=GERENTE;
    const certo=conta,ger=certo===GERENTE;
    if(u?.email===certo&&!entregue&&!semFora&&!foraLigada())await esperaFora();
    if(u?.email===certo&&(semFora||foraLigada())){fecha();if(entregue)return;entregue=true;
      if(ger)await trazDados(fs);
      window.__banco({db:fazBanco(fs),user:{isOwner:async()=>ger}});return}
    if(entregue){location.reload();return}
    const s=el('input',{type:'password',maxLength:60,autocomplete:'current-password',placeholder:'Senha'});s.setAttribute('aria-label','Senha');
    const b=el('button',{className:'sun',textContent:ger?'Entrar':'Ativar'});
    const soFora=noTablet&&u?.email===certo;
    const {form,msg}=telaCheia(ger?'Em falta':'Ativar este tablet',soFora?'Falta ligar os avisos por cima dos outros apps. Digite a senha '+(ger?'do gerente.':'dos tablets.'):!ger?'Digite a senha dos tablets. É só na primeira vez.':(noTablet?'Aparelho':'Celular')+' do gerente. Digite a senha do gerente. É só na primeira vez.',s,b,
      ...(noTablet?[el('button',{type:'button',id:'mudaConta',className:'line',textContent:ger?'É um tablet da equipe':'Sou o gerente',onclick:()=>{conta=ger?TABLET:GERENTE;chegou(null)}})]:[]));s.focus();
    form.onsubmit=async e=>{e.preventDefault();if(!s.value||b.disabled)return;b.disabled=true;msg.textContent='Conferindo…';
      const v=s.value;
      ativando=noTablet;
      try{await signInWithEmailAndPassword(auth,certo,v);
        if(noTablet){Tablet.ativar(certo,v);msg.textContent='Ligando os avisos…';
          if(!await esperaFora()){b.disabled=false;msg.textContent='Os avisos por cima dos outros apps não ligaram. Confira o Wi-Fi e toque em '+b.textContent+' de novo.';
            if(!form.querySelector('#semFora'))form.append(el('button',{type:'button',id:'semFora',className:'line',textContent:'Usar sem os avisos por cima',onclick:()=>{semFora=true;ativando=false;chegou(auth.currentUser)}}));return}
          ativando=false;chegou(auth.currentUser)}}
      catch(x){ativando=false;b.disabled=false;const c=x?.code||'';msg.textContent=/network/.test(c)?'Sem internet. Confira o Wi-Fi.':/too-many/.test(c)?'Muitas tentativas. Espere alguns minutos.':/invalid-credential|wrong-password|user-not-found|invalid-login/.test(c)?'Senha errada. Tente de novo.':'Não deu certo ('+c+').'}};
  };
  onAuthStateChanged(auth,u=>{if(noTablet)Tablet.pronta?.();return chegou(u)});
})().catch(()=>telaCheia('Sem conexão','Confira o Wi-Fi e abra o app de novo.'));
