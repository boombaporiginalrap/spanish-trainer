const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await (await b.newContext({ ...devices['iPhone 13'] })).newPage();
  const errs=[]; p.on('pageerror',e=>errs.push(e.message));
  const u='file:///home/user/spanish-trainer/index.html';
  await p.goto(u+'#places'); await p.waitForTimeout(300);
  const rows=await p.locator('a.sit').count();
  await p.goto(u+'#place-1'); await p.waitForTimeout(100);
  for(let i=0;i<15;i++) await p.click('[data-act=pnav][data-d="1"]');
  const hearTitle=await p.locator('h2').first().innerText();
  await p.click('[data-act=toggle-en]'); const en=await p.locator('.line .en').count();
  await p.click('[data-act=pnav][data-d="1"]'); const words=await p.locator('h2').first().innerText();
  await p.screenshot({path:'words.png',fullPage:true});
  await p.click('[data-act=pnav][data-d="1"]'); await p.click('[data-act=place-finish]'); await p.waitForTimeout(100);
  const st=await p.locator('a.sit').first().innerText();
  await p.goto(u+'#home'); const cont=await p.locator('.card').nth(1).innerText();
  await p.goto(u+'#map'); const tabs=await p.locator('a[href="#places"]').count();
  await p.goto(u+'#progress'); const prog=await p.locator('h3', {hasText:'Places'}).count();
  const ov=[]; for(const h of ['places','place-2','home','map','progress']){await p.goto(u+'#'+h); await p.waitForTimeout(50); if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1)) ov.push(h);}
  console.log(JSON.stringify({rows,hearTitle,en,words,st,cont:cont.slice(0,60),tabs,prog,ov,errs}));
  await b.close();
})();
