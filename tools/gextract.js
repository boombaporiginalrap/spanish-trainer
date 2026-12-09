/* Collect every Spanish line the app can display (phrases, alternatives, examples, dialogue, "what you'll hear"),
   under tú/usted and male/female settings, into $GTAG_WORK/all.json for tools/gparse.py. */
const {chromium}=require('playwright');const fs=require('fs');
const WORK=process.env.GTAG_WORK||'/tmp/gtag';fs.mkdirSync(WORK,{recursive:true});
(async()=>{const b=await chromium.launch();const S=new Set();
for(const f of ['tu','usted'])for(const g of ['m','f']){const p=await b.newPage();
 await p.goto('file://'+__dirname.replace(/\/tools$/,'')+'/index.html');await p.waitForTimeout(700);
 const r=await p.evaluate(([f,g])=>{state.settings.formality=f;state.settings.gender=g;if(typeof applyFormality==='function')applyFormality();
  const out=[];const push=s=>{if(s&&typeof s==='string')out.push(s.trim());};
  for(const M of [LESSONS,PLACES])for(const k in M){const T=M[k];(T.expressions||[]).forEach(e=>{push(display(e));push(e.es);(e.alternatives||[]).forEach(push);(e.examples||[]).forEach(x=>{push(x);push(displayEx(e,x));});});(T.dialogue||[]).forEach(l=>push(l.es));(T.hear||[]).forEach(h=>push(h.es));}
  return out;},[f,g]);r.forEach(s=>S.add(s));await p.close();}
fs.writeFileSync(WORK+'/all.json',JSON.stringify([...S].map(s=>[s,''])));console.log(S.size,'lines');await b.close();})();
