// Phone test: Start over + Speak drill
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ ...devices['Pixel 7'] });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const go = async h => { await p.evaluate(h => location.hash = h, h); await p.waitForTimeout(200); };
  const txt = () => p.evaluate(() => document.body.innerText);
  await p.goto('file:///home/user/spanish-trainer/index.html#home');
  await p.waitForTimeout(400);
  const o = {};
  o.tabs = await p.evaluate(() => [...document.querySelectorAll('#tabs a span')].map(s => s.textContent).join(','));
  o.homeHero = (await txt()).includes('Speak drill');
  // step A: go 3 pages, start over
  await go('#lesson-2-a');
  for (let i = 0; i < 3; i++) { await p.click('[data-act="nav"][data-d="1"]'); await p.waitForTimeout(80); }
  o.restartBtn = !!(await p.$('[data-act="restart"]'));
  await p.click('[data-act="restart"]'); await p.waitForTimeout(100);
  o.afterRestart = await p.evaluate(() => [...document.querySelectorAll('.num')].map(x => x.textContent).find(t => /of/.test(t)));
  // go to end and finish A -> reopening starts at page 1
  for (let i = 0; i < 16; i++) { const n = await p.$('[data-act="nav"][data-d="1"]'); if (!n || await p.$('[data-act="finish-a"]')) break; await n.click(); await p.waitForTimeout(50); }
  o.finishBtn = !!(await p.$('[data-act="finish-a"]'));
  if (o.finishBtn) { await p.click('[data-act="finish-a"]'); await p.waitForTimeout(150); }
  await go('#lesson-2-a');
  o.reopenPage = await p.evaluate(() => [...document.querySelectorAll('.num')].map(x => x.textContent).find(t => /of/.test(t)));
  // speak home + session
  await go('#speak');
  o.speakHome = (await txt()).slice(0, 160).replace(/\n/g, ' | ');
  await go('#speak-go');
  o.card = (await txt()).includes('Show the answer');
  await p.fill('#sp-in', '¿Y qué te trae por aquí?');
  await p.click('[data-act="sp-reveal"]'); await p.waitForTimeout(150);
  o.verdict = await p.evaluate(() => document.querySelector('.verdict')?.textContent);
  o.rates = await p.evaluate(() => [...document.querySelectorAll('[data-act="sp-rate"]')].map(b => b.textContent).join(' / '));
  await p.click('[data-act="sp-rate"][data-r="miss"]'); await p.waitForTimeout(100);
  o.saidCount = await p.evaluate(() => document.querySelector('h1')?.textContent);
  // countdown auto-reveal
  await p.evaluate(() => { __trainer.state.settings.spTimer = 3; });
  await go('#speak-l-50'); await p.waitForTimeout(3600);
  o.autoReveal = (await txt()).includes('Got it');
  await go('#speak-pick');
  o.pickSections = (await p.$$('details')).length;
  await go('#speak-p-17');
  o.placeDrill = (await txt()).includes('P17');
  o.speakCards = await p.evaluate(() => Object.keys(__trainer.state.speak).length);
  o.overflow = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
  console.log(JSON.stringify({ o, errs: errs.slice(0, 5) }, null, 1));
  await b.close();
})();
