// Phone test: Rehearse uses fixed English, accepts variants, offers the Claude check
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ ...devices['Pixel 7'] }); const errs = []; const o = {};
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.addInitScript(() => { window.claude = { use: async n => (n === 'sample' ? async () => ({ text: JSON.stringify({ ok: true, natural: true, note: 'Fine.', better: '' }) }) : null) }; });
  await p.goto('file:///home/user/spanish-trainer/index.html#place-42-reh'); await p.waitForTimeout(500);
  const txt = () => p.evaluate(() => document.body.innerText);
  o.enFixed = await p.evaluate(() => window.CONTENT.places[42].dialogue[9].en);
  const roles = await p.$$('[data-act="rh-role"]'); for (const r of roles) { if ((await r.textContent()).includes('Ken')) await r.click(); }
  await p.waitForTimeout(100); await p.click('[data-act="rh-start"]'); await p.waitForTimeout(150);
  for (let i = 0; i < 30; i++) {
    const t = await txt();
    if (t.includes('What do I do while they arrive?') && await p.$('[data-act="rh-reveal"]')) break;
    const rv = await p.$('[data-act="rh-reveal"]'); if (rv) { await rv.click(); await p.waitForTimeout(60); }
    const nx = await p.$('[data-act="rh-next"]'); if (nx) { await nx.click(); await p.waitForTimeout(60); } else break;
  }
  o.promptShown = (await txt()).includes('What do I do while they arrive?');
  const inp = await p.$('#rh-in'); if (inp) await p.fill('#rh-in', '¿Cuánto falta para que llegue la ambulancia? ¿Qué debo hacer mientras llegan?');
  await p.click('[data-act="rh-reveal"]'); await p.waitForTimeout(200);
  o.checkBtn = !!(await p.$('[data-act="alt-check"]'));
  if (o.checkBtn) { await p.click('[data-act="alt-check"]'); await p.waitForTimeout(300); o.yoursWorks = (await txt()).includes('Yours works too.'); }
  console.log(JSON.stringify({ o, errs }, null, 1)); await b.close();
})();
