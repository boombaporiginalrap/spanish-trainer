// Phone test: freeze kit, Help me, scripted rehearsal across every dialogue
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ ...devices['Pixel 7'] });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const go = async h => { await p.evaluate(h => location.hash = h, h); await p.waitForTimeout(150); };
  const txt = () => p.evaluate(() => document.body.innerText);
  await p.goto('file:///home/user/spanish-trainer/index.html#speak');
  await p.waitForTimeout(400);
  const o = {};
  o.speakCards = await p.evaluate(() => [...document.querySelectorAll('.card h3')].map(h => h.textContent).join(','));
  await go('#kit'); o.kitSections = (await p.$$('section.card')).length;
  await go('#speak-kit'); o.kitDrill = (await txt()).includes('Freeze kit');
  await go('#talk'); o.talkSections = (await p.$$('details')).length;
  // full rehearsal of lesson 11
  await go('#rehearse-l-11'); o.setup = (await txt()).includes('Your role');
  await p.click('[data-act="rh-start"]'); await p.waitForTimeout(100);
  let steps = 0, helpSeen = false;
  for (let i = 0; i < 40; i++) {
    if (await p.$('[data-act="rh-help"]')) { await p.click('[data-act="rh-help"]'); await p.waitForTimeout(60); helpSeen = (await txt()).includes('Phrases that fit'); }
    if (await p.$('#rh-in')) { await p.fill('#rh-in', 'Desde mi punto de vista'); await p.click('[data-act="rh-reveal"]'); await p.waitForTimeout(60); }
    const n = await p.$('[data-act="rh-next"]'); if (!n) break;
    await n.click(); await p.waitForTimeout(60); steps++;
  }
  o.steps = steps; o.helpSeen = helpSeen; o.end = (await txt()).includes('Conversation done');
  // every lesson and place dialogue opens and starts without errors
  const bad = [];
  const units = await p.evaluate(() => [...Object.keys(window.CONTENT.lessons).map(n => 'l-' + n), ...Object.keys(window.CONTENT.places).map(n => 'p-' + n)]);
  for (const u of units) {
    await go('#rehearse-' + u);
    const st = await p.$('[data-act="rh-start"]');
    if (!st) { bad.push(u + ':nostart'); continue; }
    await st.click(); await p.waitForTimeout(40);
    const ok = await p.evaluate(() => !!document.querySelector('[data-act="rh-next"], [data-act="rh-reveal"]'));
    if (!ok) bad.push(u + ':noline');
    const ov = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    if (ov) bad.push(u + ':overflow');
  }
  o.units = units.length; o.bad = bad.slice(0, 10);
  console.log(JSON.stringify({ o, errs: errs.slice(0, 5) }, null, 1));
  await b.close();
})();
