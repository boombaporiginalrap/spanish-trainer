// Phone test: live conversation with a fake Claude (normal reply, then a usage-limit error), plus no-Claude fallback
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const o = {};
  const errs = [];
  const run = async withClaude => {
    const p = await b.newPage({ ...devices['Pixel 7'] });
    p.on('pageerror', e => errs.push(e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    if (withClaude) await p.addInitScript(() => {
      let calls = 0;
      window.__inputs = [];
      const fake = async (input, opts) => {
        window.__inputs.push(input); calls++;
        if (calls === 3) { const e = new Error('limit'); e.code = 'rate_limited'; throw e; }
        return { text: JSON.stringify({ reply: '¡Claro! ¿Y desde cuándo vive aquí?', reply_en: 'Sure! And how long have you lived here?', better: calls === 1 ? 'Mucho gusto, me llamo Ana.' : '', tip: calls === 1 ? 'Use "me llamo" for your name.' : '' }), truncated: false };
      };
      window.claude = { use: async n => (n === 'sample' ? fake : null) };
    });
    await p.goto('file:///home/user/spanish-trainer/index.html#lesson-1-talk');
    await p.waitForTimeout(500);
    return p;
  };
  const p = await run(true);
  const txt = () => p.evaluate(() => document.body.innerText);
  o.setup = (await txt()).includes('Difficulty');
  await p.click('[data-act="live-diff"][data-d="2"]');
  await p.click('[data-act="live-start"]'); await p.waitForTimeout(150);
  o.opener = await p.evaluate(() => document.querySelector('#live-log .line .es-sm')?.textContent);
  await p.click('[data-act="live-help"]'); await p.waitForTimeout(80);
  o.help = (await txt()).includes('Phrases that fit');
  await p.fill('#sim-in', 'Mucho gusto, mi nombre Ana.'); await p.click('[data-act="sim-send"]'); await p.waitForTimeout(300);
  o.reply = (await txt()).includes('desde cuándo vive');
  o.better = (await txt()).includes('More native');
  o.firstTurnHasRules = await p.evaluate(() => window.__inputs[0][0].content.includes('Return ONLY JSON'));
  await p.fill('#sim-in', 'Vivo aquí desde hace un año.'); await p.click('[data-act="sim-send"]'); await p.waitForTimeout(300);
  o.alternates = await p.evaluate(() => window.__inputs[1].map(t => t.role).join(','));
  await p.fill('#sim-in', 'Me encanta la ciudad.'); await p.click('[data-act="sim-send"]'); await p.waitForTimeout(300);
  o.limitMsg = (await txt()).includes('usage limit');
  o.fallbackBtn = !!(await p.$('a[href="#lesson-1-reh"]'));
  await p.click('[data-act="live-finish"]'); await p.waitForTimeout(150);
  o.summary = (await txt()).slice(0, 200).replace(/\n/g, ' | ');
  o.overflow = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
  const q = await run(false);
  await q.waitForTimeout(200);
  o.noClaude = (await q.evaluate(() => document.body.innerText)).includes("isn't available");
  console.log(JSON.stringify({ o, errs: errs.slice(0, 5) }, null, 1));
  await b.close();
})();
