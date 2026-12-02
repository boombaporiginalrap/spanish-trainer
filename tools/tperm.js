// Phone test: Claude declined -> Allow button + do-without-Claude path that still advances the journey; skip; no-Claude view
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const errs = [];
  const o = {};
  const page = async (mode) => {
    const p = await b.newPage({ ...devices['Pixel 7'] });
    p.on('pageerror', e => errs.push(e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.addInitScript(mode => {
      window.__perm = { requested: 0, managed: 0 };
      const fake = async () => { const e = new Error('no'); e.code = 'not_granted'; throw e; };
      const perm = { state: async () => 'prompt', request: async () => { window.__perm.requested++; return { sample: 'denied' }; }, manage: async () => { window.__perm.managed++; } };
      if (mode === 'declined') window.claude = { use: async n => (n === 'sample' ? fake : n === 'permissions' ? perm : null) };
    }, mode);
    await p.goto('file:///home/user/spanish-trainer/index.html#journey-arrive-0'); await p.waitForTimeout(600);
    return p;
  };
  const p = await page('declined');
  const txt = () => p.evaluate(() => document.body.innerText);
  await p.click('[data-act="j-start"]'); await p.waitForTimeout(300);
  o.allowShown = (await txt()).includes('Claude needs your permission');
  await p.click('[data-act="allow-claude"]'); await p.waitForTimeout(300);
  o.permCalls = await p.evaluate(() => window.__perm);
  // do without Claude -> scripted -> next scene
  await p.click('a[href="#journey-arrive-0-reh"]'); await p.waitForTimeout(200);
  o.scriptedTitle = (await txt()).includes('without Claude');
  await p.click('[data-act="rh-start"]'); await p.waitForTimeout(100);
  for (let i = 0; i < 40; i++) {
    const rv = await p.$('[data-act="rh-reveal"]'); if (rv) { await rv.click(); await p.waitForTimeout(40); }
    const nx = await p.$('[data-act="rh-next"]'); if (!nx) break; await nx.click(); await p.waitForTimeout(40);
  }
  o.nextSceneBtn = (await txt()).includes('Next scene: Taxi to the hotel');
  await p.click('a.btn.primary.big'); await p.waitForTimeout(200);
  o.onTaxi = await p.evaluate(() => location.hash);
  o.taxiHasWays = (await txt()).includes('Skip this scene') && (await txt()).includes('Do this scene without Claude');
  await p.click('[data-act="j-skip"]'); await p.waitForTimeout(200);
  o.afterSkip = await p.evaluate(() => location.hash);
  await p.evaluate(() => { location.hash = '#journey-arrive'; }); await p.waitForTimeout(200);
  o.overview = (await txt()).includes('Continue: Scene 3');
  const q = await page('none');
  const qt = await q.evaluate(() => document.body.innerText);
  o.noClaudeView = qt.includes('Do this scene without Claude');
  o.overflow = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
  console.log(JSON.stringify({ o, errs: errs.slice(0, 5) }, null, 1));
  await b.close();
})();
