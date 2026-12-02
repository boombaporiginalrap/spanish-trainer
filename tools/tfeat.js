// Phone test: accent setting, phone mode (Talk + journeys), Retell, My story (with fake Claude and without)
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch(); const errs = []; const o = {};
  const mk = async (fake) => {
    const p = await b.newPage({ ...devices['Pixel 7'] });
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.addInitScript(fake => {
      window.__inputs = [];
      const f = async input => { window.__inputs.push(input); const c = input[input.length - 1].content;
        if (c.includes('"story_en"')) return { text: JSON.stringify({ story: 'Fíjate que ayer conocí a Inés.', story_en: 'So yesterday I met Inés.', fixes: [{ you: 'yo conocer', better: 'conocí' }] }) };
        if (c.includes('personal questions')) return { text: JSON.stringify({ es: 'Soy de Chicago, pero vivo aquí desde hace dos meses.', en: "I'm from Chicago...", note: 'desde hace = for (time)' }) };
        return { text: JSON.stringify({ reply: '¿Aló? Buenas, ¿en qué le puedo ayudar?', reply_en: 'Hello?', better: '', tip: '' }) }; };
      if (fake) window.claude = { use: async n => (n === 'sample' ? f : null) };
    }, fake);
    await p.goto('file:///home/user/spanish-trainer/index.html#prefs'); await p.waitForTimeout(500);
    return p;
  };
  const p = await mk(true);
  const go = async h => { await p.evaluate(h => location.hash = h, h); await p.waitForTimeout(200); };
  const txt = () => p.evaluate(() => document.body.innerText);
  const ov = async tag => { if (await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)) (o.overflow = o.overflow || []).push(tag); };
  o.accentDefault = await p.evaluate(() => window.__trainer.state.settings.accent);
  o.accentUI = (await txt()).includes('Caribbean (PR & DR)'); await ov('prefs');
  // My story with Claude
  await go('#story'); o.storyList = (await txt()).includes('The questions everyone asks you'); await ov('story');
  await go('#story-name'); await p.fill('#st-raw', "I'm from Chicago, moved here two months ago");
  await p.click('[data-act="st-native"]'); await p.waitForTimeout(300);
  o.nativeFilled = await p.evaluate(() => document.getElementById('st-es').value);
  o.storyPromptCarib = await p.evaluate(() => window.__inputs[0][0].content.includes('Dominican'));
  await p.click('[data-act="st-save"]'); await p.waitForTimeout(200);
  o.afterSave = await p.evaluate(() => location.hash);
  o.saved = await p.evaluate(() => window.__trainer.state.story.name && window.__trainer.state.story.name.es);
  o.inPool = await p.evaluate(() => window.__trainer.speakPool().includes('S-name'));
  await go('#home'); o.homeStory = (await txt()).includes('1 of 13 ready');
  await go('#story-practice'); o.practiceQ = (await txt()).includes('¿Cómo te llamas y de dónde eres?'); await ov('practice');
  await p.click('[data-act="say-reveal"]'); await p.waitForTimeout(150);
  o.practiceAnswer = (await txt()).includes('Soy de Chicago');
  await p.click('[data-act="say-rate"][data-r="got"]'); await p.waitForTimeout(150);
  o.practiceRated = await p.evaluate(() => !!window.__trainer.state.speak['S-name']);
  // Phone mode in Talk
  await go('#lesson-2-talk'); o.phoneCheck = !!(await p.$('#phone'));
  await p.check('#phone'); await p.click('[data-act="live-start"]'); await p.waitForTimeout(300);
  const t2 = await txt();
  o.phoneHidden = t2.includes('Play again') && !t2.includes('¿Aló? Buenas');
  const rules = await p.evaluate(() => window.__inputs[window.__inputs.length - 1][0].content);
  o.rules = { phone: rules.includes('PHONE CALL'), accent: rules.includes('Puerto Rico or the Dominican Republic'), facts: rules.includes('Soy de Chicago') };
  await p.click('[data-act="ph-show"]'); await p.waitForTimeout(150);
  o.phoneShown = (await txt()).includes('¿Aló? Buenas'); await ov('phone');
  await go('#journey-arrive-0'); o.journeyPhone = !!(await p.$('#phone'));
  // Retell
  await go('#lesson-2'); o.retellLink = (await txt()).includes('Extra: Retell');
  await go('#lesson-2-retell'); o.retellIntro = (await txt()).includes('Tell a friend what happened'); await ov('retell');
  await p.click('[data-act="rt-start"]'); await p.waitForTimeout(400);
  o.timer = await p.evaluate(() => document.getElementById('rt-time').textContent);
  for (let r = 0; r < 3; r++) { await p.click('[data-act="rt-stop"]'); await p.waitForTimeout(250); if (r < 2) { await p.click('[data-act="rt-start"]'); await p.waitForTimeout(250); } }
  o.retellEnd = (await txt()).includes('Three rounds done');
  await p.click('[data-act="rt-native"]'); await p.waitForTimeout(300);
  o.retellNative = (await txt()).includes('Fíjate que ayer conocí a Inés.');
  await go('#lesson-2'); o.retellCount = (await txt()).includes('1×');
  // Neutral accent removes the Caribbean rule
  await go('#prefs'); await p.click('[data-act="p-set"][data-v="neutral"]'); await go('#lesson-3-talk'); await p.check('#phone'); await p.click('[data-act="live-start"]'); await p.waitForTimeout(300);
  o.neutralNoCarib = await p.evaluate(() => !window.__inputs[window.__inputs.length - 1][0].content.includes('Puerto Rico or the Dominican Republic'));
  // Without Claude
  const q = await mk(false);
  await q.evaluate(() => location.hash = '#story-why'); await q.waitForTimeout(200);
  o.noClaudeTpl = (await q.evaluate(() => document.body.innerText)).includes('Start from a template') && !(await q.$('[data-act="st-native"]'));
  await q.click('[data-act="st-tpl"]'); await q.waitForTimeout(150);
  await q.click('[data-act="st-save"]'); await q.waitForTimeout(150);
  o.blanksBlocked = await q.evaluate(() => !(window.__trainer.state.story || {}).why);
  await q.evaluate(() => location.hash = '#lesson-5-retell'); await q.waitForTimeout(200);
  await q.click('[data-act="rt-start"]'); await q.waitForTimeout(150);
  for (let r = 0; r < 3; r++) { await q.click('[data-act="rt-stop"]'); await q.waitForTimeout(200); if (r < 2) { await q.click('[data-act="rt-start"]'); await q.waitForTimeout(200); } }
  o.noClaudeRetell = (await q.evaluate(() => document.body.innerText)).includes('Compare your story with the original');
  console.log(JSON.stringify({ o, errs: errs.slice(0, 5) }, null, 1)); await b.close();
})();
