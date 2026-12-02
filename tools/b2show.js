// node tools/b2show.js N [full] : headlines (and with "full", all Spanish strings) for rewriting.
const fs=require('fs'),path=require('path');global.window={CONTENT:{}};
eval(fs.readFileSync(path.join(__dirname,'../b2/b2-lib.js'),'utf8'));global.B2=window.B2;
const n=+process.argv[2],full=process.argv[3];eval(fs.readFileSync(path.join(__dirname,'../b2',`b2-${String(n).padStart(3,'0')}.js`),'utf8'));
const L=window.CONTENT.b2[n];console.log(n,L.title,'| learner',L.learner,'|',L.mixTask||'');
(L.grammar||[]).forEach(g=>console.log('G',g.es));
L.expressions.forEach((e,i)=>{console.log(String(i+1).padStart(2),e.es);if(full){e.examples.forEach(x=>console.log('    e',x));e.alternatives.forEach(x=>console.log('    a',x));}});
if(full){L.speakingTopics.forEach(t=>console.log('T',t.es));}
