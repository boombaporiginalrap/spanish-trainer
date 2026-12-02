// Phone test: journeys with a fake Claude (opener, goal reached, memory carried to the next scene), curveballs in Talk
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ ...devices['Pixel 7'] });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.addInitScript(() => {
    window.__inputs = []; let calls = 0;
    const fake = async input => { window.__inputs.push(input); calls++;
      return { text: JSON.stringify({ reply: calls === 1 ? 'Buenos días. ¿Cuál es el motivo de su viaje?' : 'Muy bien. Bienvenido.', reply_en: 'Good morning.', better: '', tip: '', goal_done: calls >= 2 }) }; };
    window.claude = { use: async n => (n === 'sample' ? fake : null) };
  });
  const go = async h => { await p.evaluate(h => location.hash = h, h); await p.waitForTimeout(200); };
  const txt = () => p.evaluate(() => document.body.innerText);
  await p.goto('file:///home/user/spanish-trainer/index.html#map'); await p.waitForTimeout(500);
  const o = {};
  o.mapTabs = await p.evaluate(() => [...document.querySelectorAll('.seg a')].map(a => a.textContent).join(','));
  await go('#journeys'); o.list = (await p.$$('.sitlist a')).length;
  await go('#journey-arrive'); o.overview = (await txt()).includes('Start: Scene 1');
  await p.click('a.btn.primary.big'); await p.waitForTimeout(200);
  o.sceneSetup = (await txt()).toLowerCase().includes('your goal');
  await p.check('#curve'); await p.click('[data-act="j-start"]'); await p.waitForTimeout(300);
  o.opener = (await txt()).includes('motivo de su viaje');
  o.curveInRules = await p.evaluate(() => window.__inputs[0][0].content.includes('Curveballs are ON'));
  await p.fill('#sim-in', 'Vengo de turismo, por dos semanas.'); await p.click('[data-act="sim-send"]'); await p.waitForTimeout(300);
  o.goalBanner = (await txt()).includes('Goal reached');
  await p.click('[data-act="j-finish"]'); await p.waitForTimeout(200);
  o.nextBtn = (await txt()).includes('Next scene: Taxi');
  await p.click('a.btn.primary.big'); await p.waitForTimeout(200);
  await p.click('[data-act="j-start"]'); await p.waitForTimeout(300);
  o.memoryCarried = await p.evaluate(() => window.__inputs[window.__inputs.length - 1][0].content.includes('Vengo de turismo'));
  await go('#journey-arrive'); o.progress = (await txt()).includes('Continue: Scene 2');
  // every scene page opens
  const bad = [];
  const ids = await p.evaluate(() => window.CONTENT.journeys.map(j => [j.id, j.scenes.length]));
  for (const [id, n] of ids) for (let i = 0; i < n; i++) { await go('#journey-' + id + '-' + i); if (!(await txt()).toLowerCase().includes('your goal')) bad.push(id + i); if (await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)) bad.push(id + i + ':overflow'); }
  o.bad = bad;
  await go('#lesson-1-talk'); o.talkCurve = !!(await p.$('#curve'));
  await go('#home'); o.homeCard = (await txt()).includes('Journeys');
  console.log(JSON.stringify({ o, errs: errs.slice(0, 5) }, null, 1));
  await b.close();
})();
