const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({...devices['iPhone 13']});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('file:///home/user/spanish-trainer/index.html#places');await p.waitForTimeout(500);
const bad=[];
for(let n=1;n<=56;n++){await p.evaluate(n=>location.hash='#place-'+n+'-learn',n);await p.waitForTimeout(120);
 let pages=0,last='';
 for(let i=0;i<25;i++){const t=await p.evaluate(()=>document.body.innerText);if(t===last)break;last=t;pages++;
  const ov=await p.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth);if(ov)bad.push(n+':overflow');
  const nx=await p.$('[data-act="pnav"][data-dir="1"], button:has-text("Next")');if(!nx)break;await nx.click().catch(()=>{});await p.waitForTimeout(60);}
 if(pages<5)bad.push(n+':pages'+pages);}
console.log(JSON.stringify({bad,errs:errs.slice(0,5)}));await b.close();})();
