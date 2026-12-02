// node tools/showp.js N : base place N phrases, hear, dialogue, stretch (to avoid repeats)
const fs=require('fs'),path=require('path');global.window={CONTENT:{}};const R=d=>path.join(__dirname,'..',d);
eval(fs.readFileSync(R('places/p-meta.js'),'utf8'));fs.readdirSync(R('places')).filter(f=>f!=='p-meta.js').forEach(f=>eval(fs.readFileSync(R('places/'+f),'utf8')));
fs.readdirSync(R('stretch')).filter(f=>/^ps-/.test(f)).forEach(f=>eval(fs.readFileSync(R('stretch/'+f),'utf8')));
for(const n of process.argv.slice(2)){const P=window.CONTENT.places[n];console.log('== P'+n+' '+P.title+(P.seeAlso?' ('+P.seeAlso+')':''));
console.log('PH: '+P.expressions.map(e=>e.es).join(' | '));console.log('ST: '+((window.CONTENT.stretch||{})['P'+n]||[]).map(e=>e.es).join(' | '));
console.log('HEAR: '+P.hear.map(h=>h.es).join(' | '));console.log('DLG: '+P.dialogue.map(l=>l.speaker+': '+l.es).join(' / '));}
