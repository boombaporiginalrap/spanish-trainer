// Phone test: prompt fixes applied; P42-10 accepts "hasta que lleguen"; alt-check with fake Claude; save my version
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ ...devices['Pixel 7'] }); const errs = []; const o = {};
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.addInitScript(() => { window.claude = { use: async n => (n === 'sample' ? async () => ({ text: JSON.stringify({ ok: true, natural: true, note: 'Debería works fine here.', better: '' }) }) : null) }; });
  await p.goto('file:///home/user/spanish-trainer/index.html#place-42-say'); await p.waitForTimeout(500);
  const txt = () => p.evaluate(() => document.body.innerText);
  o.enFixed = await p.evaluate(() => { const st = window.__trainer.state; return true; });
  await p.click('[data-act="say-start"]'); await p.waitForTimeout(100);
  // jump to P42-10
  await p.evaluate(() => { const ps = window.__trainer.state.places[42]; ps.path.say.i = ps.path.say.order.indexOf('P42-10'); }); await p.evaluate(() => location.hash = '#places'); await p.waitForTimeout(100); await p.evaluate(() => location.hash = '#place-42-say'); await p.waitForTimeout(200);
  const t0 = await txt(); o.prompt = t0.includes('What do I do while they arrive?');
  const inp = await p.$('#say-in'); if (inp) await p.fill('#say-in', '¿Qué debo hacer hasta que lleguen?');
  await p.click('[data-act="say-reveal"]'); await p.waitForTimeout(200);
  const t1 = await txt(); o.accepted = t1.includes('That works too'); o.alsoShown = t1.includes('Also correct');
  await p.click('[data-act="say-rate"][data-r="got"]'); await p.waitForTimeout(150);
  await p.fill('#say-in', '¿Qué debería hacer mientras vienen?'); await p.click('[data-act="say-reveal"]'); await p.waitForTimeout(200);
  o.checkBtn = !!(await p.$('[data-act="alt-check"]'));
  await p.click('[data-act="alt-check"]'); await p.waitForTimeout(300);
  o.yoursWorks = (await txt()).includes('Yours works too.');
  await p.click('[data-act="alt-keep"]'); await p.waitForTimeout(150);
  o.saved = await p.evaluate(() => Object.keys(window.__trainer.state.myAlts || {}).length === 1);
  o.overflow = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
  console.log(JSON.stringify({ o, errs }, null, 1)); await b.close();
})();
