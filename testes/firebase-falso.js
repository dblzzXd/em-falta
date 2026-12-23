// Imita o Firebase para testar as telas sem internet: mesmo comportamento de set, update por caminho, filtros e regras.
const K='FS',ch=new BroadcastChannel('fs'),subs=new Set(),espera=()=>new Promise(r=>setTimeout(r,5));
const ler=()=>JSON.parse(localStorage.getItem(K)||'{}'),avisa=()=>subs.forEach(f=>f()),grava=o=>{localStorage.setItem(K,JSON.stringify(o));avisa();ch.postMessage(1)};
ch.onmessage=()=>{avisa();setTimeout(avisa,80)};
const SENHAS={'tablet@example.com':'tablet123','admin@example.com':'gerente123'};
// a página carrega este arquivo três vezes (app, auth, firestore): o login fica num lugar comum
const CH='eu-'+new URLSearchParams(location.search).get('ap'),quem=()=>JSON.parse(localStorage.getItem(CH)||'null'),donos=[];
export const initializeApp=()=>({}),getAuth=()=>({get currentUser(){return quem()}}),getFirestore=()=>({});
export const onAuthStateChanged=(a,f)=>{donos.push(f);setTimeout(()=>f(quem()))};
export const signInWithEmailAndPassword=async(a,e,s)=>{await espera();if(SENHAS[e]!==s)throw{code:'auth/invalid-credential'};localStorage.setItem(CH,JSON.stringify({email:e}));donos.forEach(f=>f(quem()))};
const ger=()=>quem()?.email==='admin@example.com',eq=()=>ger()||quem()?.email==='tablet@example.com';
const pode=(p,op)=>{const ok=op==='ler'?eq():p.startsWith('config/')?ger():op==='apagar'?ger():eq();if(!ok)throw{code:'permission-denied'}};
export class FieldPath{constructor(...p){this.p=p}}
export const doc=(f,p)=>{if(p.split('/').length%2)throw Error('caminho de documento errado: '+p);return {p,doc:1}},collection=(f,p)=>{if(!(p.split('/').length%2))throw Error('caminho de coleção errado: '+p);return {p,c:[]}};
export const query=(c,...x)=>({p:c.p,c:x}),where=(a,o,v)=>({w:[a,v]}),orderBy=(a,d)=>({o:[a,d]}),limit=n=>({n});
const snap=(p,d)=>({id:p.split('/').pop(),exists:()=>d!==undefined,data:()=>structuredClone(d),metadata:{fromCache:false}});
export const getDocFromServer=async r=>{await espera();pode(r.p,'ler');return snap(r.p,ler()[r.p])};
export const setDoc=async(r,d)=>{pode(r.p,'gravar');if(window.FALHA)throw{code:'unknown'};const o=ler();o[r.p]=structuredClone(d);grava(o);await espera()};
export const updateDoc=async(r,...a)=>{pode(r.p,'gravar');const o=ler();if(!o[r.p])throw{code:'not-found'};
  for(let i=0;i<a.length;i+=2){let x=o[r.p];const p=a[i].p;p.slice(0,-1).forEach(k=>x=x[k]&&typeof x[k]==='object'?x[k]:(x[k]={}));x[p.at(-1)]=a[i+1]}grava(o);await espera()};
export const deleteDoc=async r=>{pode(r.p,'apagar');const o=ler();delete o[r.p];grava(o);await espera()};
export const onSnapshot=(r,op,f,e)=>{const g=()=>{try{pode(r.p,'ler')}catch(x){return e(x)}const o=ler();if(r.doc)return f(snap(r.p,o[r.p]));
  const w=r.c.find(x=>x.w)?.w,od=r.c.find(x=>x.o)?.o,n=r.c.find(x=>x.n)?.n||1e9;if(w&&od)return e({code:'failed-precondition'}); // no Firebase de verdade pediria um índice
  let l=Object.keys(o).filter(k=>k.startsWith(r.p+'/')&&k.split('/').length===r.p.split('/').length+1);
  if(w)l=l.filter(k=>o[k][w[0]]===w[1]);if(od)l=l.filter(k=>o[k][od[0]]!==undefined).sort((a,b)=>(o[b][od[0]]-o[a][od[0]])*(od[1]==='desc'?1:-1));
  f({docs:l.slice(0,n).map(k=>snap(k,o[k])),metadata:{fromCache:false}})};subs.add(g);setTimeout(g);return()=>subs.delete(g)};
