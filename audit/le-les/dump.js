const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file:///home/user/spanish-trainer/index.html#home');await p.waitForTimeout(1000);
const out=await p.evaluate(()=>{
 const rows=[];const isS=x=>typeof x==='string';
 function add(loc,es,en,parts){if(isS(es)&&isS(en))rows.push([loc,es,en,parts||'']);}
 function walk(o,loc,depth){ if(!o||typeof o!=='object'||depth>8)return;
  if(Array.isArray(o)){ if(o.length>=2&&isS(o[0])&&isS(o[1])&&/\b(the|you|I|to|is|it|of|and)\b/.test(o[1])&&!/[ñ¿¡áéíóú]/.test(o[1].split('(=')[0])) add(loc,o[0],o[1]);
    o.forEach((x,i)=>walk(x,loc+'.'+i,depth+1));return;}
  if(isS(o.es)&&isS(o.en)) add(loc+(o.id?'#'+o.id:''),o.es,o.en,o.parts);
  if(Array.isArray(o.examples)&&Array.isArray(o.exEn)) o.examples.forEach((e,i)=>add(loc+(o.id?'#'+o.id:'')+'.ex'+i,e,o.exEn[i]));
  if(o.altInfo&&typeof o.altInfo==='object') for(const [k,v] of Object.entries(o.altInfo)) if(v&&isS(v.en)) add(loc+(o.id?'#'+o.id:'')+'.alt',k,v.en);
  for(const [k,v] of Object.entries(o)) if(v&&typeof v==='object'&&k!=='altInfo') walk(v,loc+'.'+k,depth+1);
 }
 for(const [k,L] of Object.entries(LESSONS)) walk(L,'L'+k,0);
 for(const [k,P] of Object.entries(PLACES)) walk(P,'P'+k,0);
 return rows;});
require('fs').writeFileSync('all.json',JSON.stringify(out));console.log(out.length);await b.close();})();
