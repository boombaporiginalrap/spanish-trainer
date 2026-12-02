// Phone test: new situations 101-110 and places 46-56 open on every step; map/progress show them
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ ...devices['Pixel 7'] });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file:///home/user/spanish-trainer/index.html#home'); await p.waitForTimeout(500);
  const go = async h => { await p.evaluate(h => location.hash = h, h); await p.waitForTimeout(120); };
  const txt = () => p.evaluate(() => document.body.innerText);
  const bad = [];
  const hrefs = [];
  for (let n = 101; n <= 110; n++) for (const s of ['', '-a', '-say', '-reh', '-x']) hrefs.push('#lesson-' + n + s);
  for (let n = 46; n <= 56; n++) for (const s of ['', '-learn', '-say', '-reh', '-x']) hrefs.push('#place-' + n + s);
  for (const h of hrefs) { await go(h); const t = await txt(); if (t.length < 80 || /undefined|NaN/.test(t)) bad.push(h); if (await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)) bad.push(h + ':overflow'); }
  const o = { bad };
  await go('#map'); { const m = (await txt()).toLowerCase(); o.map = m.includes('life abroad') && m.includes('110 situations') && m.includes('talking with kids'); }
  await go('#places'); const mt = (await txt()).toLowerCase(); o.places = ['corner store', 'work & study', 'tailor and shoe repair'].map(s => mt.includes(s));
  await go('#progress'); o.progress = (await txt()).includes('All 110 situations');
  o.x101 = await p.evaluate(() => { location.hash = '#lesson-101-x'; return true; }); await p.waitForTimeout(150); o.x101t = (await txt()).includes('Me muero por invitarte');
  console.log(JSON.stringify({ o, errs: errs.slice(0, 5) }, null, 1)); await b.close();
})();
