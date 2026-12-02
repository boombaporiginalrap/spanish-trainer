// Phone smoke test for Level 2 (lessons + places)
const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({...devices['iPhone 13']});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
const go=async h=>{await p.evaluate(h=>location.hash=h,h);await p.waitForTimeout(150);};
await p.goto('file:///home/user/spanish-trainer/index.html#home');await p.waitForTimeout(400);
const out={};
const lessons=(process.argv[2]||'1,2,11').split(',');const places=(process.argv[3]||'').split(',').filter(Boolean);
for(const n of lessons){await go('#lesson-'+n);out['ov'+n]=await p.evaluate(()=>!!document.querySelector('a[href$="-x"]'));
 await go('#lesson-'+n+'-x');let pages=0;
 for(let i=0;i<8;i++){pages++;const t=await p.evaluate(()=>document.body.innerText);if(t.includes('Other ways to say'))break;const nx=await p.$('[data-act="xnav"][data-d="1"]');if(!nx)break;await nx.click();await p.waitForTimeout(80);}
 out['pages'+n]=pages;const fin=await p.$('[data-act="x-finish"]');if(fin){await fin.click();await p.waitForTimeout(150);}
 out['done'+n]=await p.evaluate(()=>document.body.innerText.includes('Level 2 · Expand')&&location.hash);
 out['ov'+n+'ok']=await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth);}
for(const n of places){await go('#place-'+n);out['plink'+n]=await p.evaluate(()=>!!document.querySelector('a[href$="-x"]'));
 await go('#place-'+n+'-x');out['ptext'+n]=(await p.evaluate(()=>document.querySelector('.es')?document.querySelector('.es').textContent:document.body.innerText.slice(0,80)));}
await go('#home');out.home=await p.evaluate(()=>document.querySelector('.card .eyebrow')?.textContent);
console.log(JSON.stringify({out,errs:errs.slice(0,5)}));await b.close();})();
