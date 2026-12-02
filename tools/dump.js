const fs=require('fs'),vm=require('vm');const dir='/home/user/spanish-trainer';
const ctx={window:{}};vm.createContext(ctx);vm.runInContext(fs.readFileSync(dir+'/content.js','utf8'),ctx);
for(const f of fs.readdirSync(dir+'/lessons').sort())vm.runInContext(fs.readFileSync(dir+'/lessons/'+f,'utf8'),ctx);
const L=ctx.window.CONTENT.lessons;const out={};
for(const n of Object.keys(L).map(Number).sort((a,b)=>a-b)){const l=L[n];let s=`## ${n} ${l.title}\n`;
 l.expressions.forEach(e=>{s+=`${e.id} [${e.tier}${e.tier==='B'?':'+e.tierNote:''}|${e.register}] ${e.es}`+(Object.keys(e.variants).length?` {${Object.entries(e.variants).map(([k,v])=>k+':'+v).join('; ')}}`:'')+(e.alternatives.length?` ALT: ${e.alternatives.join(' / ')}`:'')+`\n   ${e.examples.join(' | ')}\n`;});
 s+='DLG: '+l.dialogue.map(d=>d.es).join(' ¶ ')+'\n';
 const chunk=Math.ceil(n/25);(out[chunk]=out[chunk]||[]).push(s);}
for(const k in out)fs.writeFileSync(`review/part${k}.txt`,out[k].join('\n'));
