// Phone test: PR/DR layer shows on Learn and Say, accepts the Caribbean answer, hides on Neutral
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ ...devices['Pixel 7'] }); const errs = []; const o = {};
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const go = async h => { await p.evaluate(h => location.hash = h, h); await p.waitForTimeout(200); };
  const txt = () => p.evaluate(() => document.body.innerText);
  await p.goto('file:///home/user/spanish-trainer/index.html#place-15-learn'); await p.waitForTimeout(500);
  o.learn = (await txt()).includes('¿Esta guagua va para...?') && (await txt()).includes('PR & DR');
  o.overflow = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
  await go('#place-15-say'); await p.click('[data-act="say-start"]'); await p.waitForTimeout(150);
  await p.fill('#say-in', 'Esta guagua va para el centro'); await p.click('[data-act="say-reveal"]'); await p.waitForTimeout(200);
  const t = await txt(); o.sayAccepts = t.includes("That's how they say it in Puerto Rico"); o.sayShows = t.includes('¿Esta guagua va para...?');
  await go('#lesson-3-a'); 
  await p.evaluate(() => { const st = window.__trainer.state; st.lessons[3] = st.lessons[3] || { started: true, idx: {}, done: {}, seen: [] }; st.lessons[3].idx.a = 6; }); await go('#map'); await go('#lesson-3-a');
  const t3 = await txt(); o.splitPRDR = t3.includes('¿Qué es la que hay?') && t3.includes('¿Qué lo que?');
  await go('#prefs'); o.prefsCount = (await txt()).includes(Object.keys(await p.evaluate(() => window.CONTENT.carib)).length + ' of them');
  await p.click('[data-act="p-set"][data-v="neutral"]'); await go('#place-15-learn');
  o.neutralHidden = !(await txt()).includes('PR & DR');
  console.log(JSON.stringify({ o, errs }, null, 1)); await b.close();
})();
