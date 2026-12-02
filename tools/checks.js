// Level 2 stretch checker. Usage: node checks.js            -> validate all stretch files
//                                node checks.js dump 2 11    -> print core phrases for situations 2..11
//                                node checks.js dump P1 P10  -> same for places
const fs=require('fs'),vm=require('vm');const dir='/home/user/spanish-trainer';
const ctx={window:{}};vm.createContext(ctx);const run=f=>vm.runInContext(fs.readFileSync(f,'utf8'),ctx,{filename:f});
run(dir+'/content.js');fs.readdirSync(dir+'/lessons').sort().forEach(f=>run(dir+'/lessons/'+f));
run(dir+'/places/p-meta.js');fs.readdirSync(dir+'/places').sort().filter(f=>f!=='p-meta.js').forEach(f=>run(dir+'/places/'+f));
if(fs.existsSync(dir+'/stretch'))fs.readdirSync(dir+'/stretch').sort().forEach(f=>run(dir+'/stretch/'+f));
const C=ctx.window.CONTENT,S=C.stretch||{};
const norm=s=>(' '+String(s).normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[^a-z0-9\s]/g,' ')+' ').replace(/ del /g,' de el ').replace(/ al /g,' a el ').replace(/\s+/g,' ').trim();
const segs=f=>f.split(/\.\.\.|…/).map(norm).filter(Boolean);
const match=(inp,f)=>{const h=' '+norm(inp)+' ';let p=0;for(const s of segs(f)){const i=h.indexOf(' '+s+' ',p);if(i<0)return false;p=i+s.length+1;}return true;};
const title=k=>k[0]==='P'?C.places[k.slice(1)].title:(C.lessons[k]&&C.lessons[k].title);
if(process.argv[2]==='dump'){const a=process.argv[3],b=process.argv[4],isP=a[0]==='P',lo=+a.replace('P',''),hi=+b.replace('P','');
 for(let n=lo;n<=hi;n++){const T=isP?C.places[n]:C.lessons[n];if(!T)continue;
  console.log((isP?'P':'')+n+' '+T.title+(T.seeAlso?' ['+T.seeAlso+']':'')+': '+T.expressions.filter(e=>e.level!=='stretch').map(e=>e.es).join(' | '));}
 process.exit(0);}
if(process.argv[2]==='find'){const all=[];allTpre().forEach(([k,T])=>T.expressions.forEach(e=>all.push(e)));Object.values(S).forEach(l=>l.forEach(e=>all.push(e)));
 for(const q of process.argv.slice(3)){const A=new Set(norm(q).split(' ').filter(w=>w.length>2));const hits=all.filter(e=>{const B=new Set(norm(e.es).split(' ').filter(w=>w.length>2));const i=[...A].filter(w=>B.has(w)).length;return norm(e.es)===norm(q)||(A.size>=2&&i/Math.max(A.size,B.size)>=0.6);});
  if(hits.length)console.log('HIT '+q+' -> '+hits.map(e=>e.id+' '+e.es).join(' | '));}
 console.log('find done');process.exit(0);}
function allTpre(){return [...Object.keys(C.lessons).map(n=>[n,C.lessons[n]]),...Object.keys(C.places).map(n=>['P'+n,C.places[n]])];}
const req=['id','level','es','en','function','cue','examples','alternatives','tier','register','variants'];
const fns=['state','qualify','agree','disagree','clarify','respond','ask','close'],regs=['neutral','formal','informal'];
const seen={};const probs=[];const warns=[];
const allT=[...Object.keys(C.lessons).map(n=>[n,C.lessons[n]]),...Object.keys(C.places).map(n=>['P'+n,C.places[n]])];
allT.forEach(([k,T])=>T.expressions.forEach(e=>seen[norm(e.es)]=e.id));
let total=0;
for(const k of Object.keys(S)){const list=S[k],isP=k[0]==='P',n=+k.replace('P','');
 const T=isP?C.places[n]:C.lessons[n];if(!T){probs.push(k+' no such lesson/place');continue;}
 if(T.expressions.some(e=>e.level==='stretch'))probs.push(k+' already has built-in stretch');
 if(list.length!==5)probs.push(k+' count '+list.length);
 list.forEach((e,i)=>{total++;req.forEach(f=>{if(e[f]===undefined||e[f]==='')probs.push(e.id+' missing '+f)});
  const want=(isP?'P':'')+n+'-'+(16+i);if(e.id!==want)probs.push(e.id+' id, want '+want);
  if(isP?e.place!==n:e.situation!==n)probs.push(e.id+' situation/place field');
  if(e.level!=='stretch')probs.push(e.id+' level');
  if(!Array.isArray(e.examples)||e.examples.length!==2)probs.push(e.id+' examples');
  if(!e.alternatives||!e.alternatives.length)probs.push(e.id+' no alternative');
  if(!fns.includes(e.function))probs.push(e.id+' fn '+e.function);
  if(!regs.includes(e.register))probs.push(e.id+' register '+e.register);
  if(e.tier==='B'&&!e.tierNote)probs.push(e.id+' tierNote');
  (e.examples||[]).forEach(x=>{if(![e.es,...Object.values(e.variants||{})].some(f=>match(x,f)))probs.push(e.id+' example lacks expr: '+x)});
  const kk=norm(e.es);if(seen[kk])probs.push('DUPLICATE '+e.id+' = '+seen[kk]+' ('+e.es+')');else seen[kk]=e.id;
  (e.alternatives||[]).forEach(a=>{const ka=norm(a.replace(/\(.*?\)/g,''));if(seen[ka]&&seen[ka]!==e.id)warns.push('ALT DUP '+e.id+' alt = '+seen[ka]+' ('+a+')');});
 });
 list.forEach(e=>{const A=new Set(norm(e.es).split(' ').filter(w=>w.length>2));if(A.size<2)return;
  for(const [k2,T2] of allT)for(const f of T2.expressions){if(f.id===e.id)continue;const B=new Set(norm(f.es).split(' ').filter(w=>w.length>2));const inter=[...A].filter(w=>B.has(w)).length;const j=inter/Math.max(A.size,B.size);if(j>=0.75)warns.push('NEAR '+e.id+' '+e.es+' ~ '+f.id+' '+f.es);}
  for(const k2 of Object.keys(S))for(const f of S[k2]){if(f.id===e.id)continue;const B=new Set(norm(f.es).split(' ').filter(w=>w.length>2));const inter=[...A].filter(w=>B.has(w)).length;if(inter/Math.max(A.size,B.size)>=0.75)warns.push('NEAR '+e.id+' '+e.es+' ~ '+f.id+' '+f.es);}});
 const tierB=list.filter(e=>e.tier==='B').length;if(tierB>2)probs.push(k+' too many tier B: '+tierB);
}
const sitsMissing=[];for(let n=1;n<=110;n++){const L=C.lessons[n];if(L&&!L.expressions.some(e=>e.level==='stretch')&&!S[n])sitsMissing.push(n);}
const plMissing=Object.keys(C.places).filter(n=>!S['P'+n]);
console.log('stretch groups:',Object.keys(S).length,'| phrases:',total,'| situations still missing:',sitsMissing.length,'| places still missing:',plMissing.length);
if(warns.length)console.log('warnings (ok):',warns.length);warns.filter(w=>w.startsWith('NEAR')).forEach(w=>console.log(w));
console.log(probs.length?probs.join('\n'):'ALL STRETCH CHECKS PASS');
