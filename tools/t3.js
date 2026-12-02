const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await (await b.newContext({ ...devices['iPhone 13'] })).newPage();
  const errs=[]; p.on('pageerror',e=>errs.push(e.message));
  const u='file:///home/user/spanish-trainer/index.html';
  await p.goto(u+'#map'); await p.waitForTimeout(300);
  const open=await p.locator('a.sit').count(), coming=await p.locator('.sit.coming').count();
  const stats=await p.evaluate(()=>{const L=window.CONTENT.lessons;let core=0,a=0,b=0,expr=0,lines=0;for(const k in L){L[k].expressions.forEach(e=>{expr++;if(e.level==='core'){core++;e.tier==='A'?a++:b++;}});lines+=L[k].dialogue.length;}return {core,tierA:a,tierB:b,pctA:(a/core*100).toFixed(1),expr,lines};});
  const bad=[];
  for(let n=1;n<=100;n++){ await p.goto(u+'#lesson-'+n+'-a'); await p.waitForTimeout(15); const t=await p.locator('.es').count(); if(!t) bad.push(n); }
  await p.goto(u+'#lesson-50'); const steps=await p.locator('.step').count();
  await p.goto(u+'#progress'); await p.goto(u+'#home');
  const ov=await p.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth+1);
  console.log(JSON.stringify({open,coming,stats,bad,steps,ov,errs}));
  await b.close();
})();
