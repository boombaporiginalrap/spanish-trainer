const fs=require('fs'),vm=require('vm');const dir='/home/user/spanish-trainer';
const ctx={window:{}};vm.createContext(ctx);const run=f=>vm.runInContext(fs.readFileSync(f,'utf8'),ctx,{filename:f});
run(dir+'/content.js');fs.readdirSync(dir+'/lessons').sort().forEach(f=>run(dir+'/lessons/'+f));
run(dir+'/places/p-meta.js');fs.readdirSync(dir+'/places').sort().filter(f=>f!=='p-meta.js').forEach(f=>run(dir+'/places/'+f));
const C=ctx.window.CONTENT,out=[];let n=0;
const add=(k,T)=>{out.push('## '+k+' '+T.title);(T.dialogue||[]).forEach((l,i)=>{n++;out.push(k+'.'+i+' '+l.speaker+': '+l.es+' = '+l.en);});};
Object.keys(C.lessons).sort((a,b)=>a-b).forEach(k=>add(k,C.lessons[k]));Object.keys(C.places).sort((a,b)=>a-b).forEach(k=>add('P'+k,C.places[k]));
fs.writeFileSync(process.argv[2],out.join('\n'));console.log(n);
