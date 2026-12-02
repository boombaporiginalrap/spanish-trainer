// Phone test: the four-step path end to end, for a situation and a place, plus home and daily review
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ ...devices['Pixel 7'] });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.addInitScript(() => {
    const fake = async () => ({ text: JSON.stringify({ reply: '¡Mucho gusto! ¿De dónde eres?', reply_en: 'Nice to meet you! Where are you from?', better: '', tip: '' }) });
    window.claude = { use: async n => (n === 'sample' ? fake : null) };
  });
  const go = async h => { await p.evaluate(h => location.hash = h, h); await p.waitForTimeout(150); };
  const txt = () => p.evaluate(() => document.body.innerText);
  const shot = async name => p.screenshot({ path: '/tmp/claude-0/-home-user/2bd1d2f6-0f90-5112-92da-27dcfd45da5f/scratchpad/' + name + '.png', fullPage: false });
  await p.goto('file:///home/user/spanish-trainer/index.html#home'); await p.waitForTimeout(500);
  const o = {};
  o.tabs = await p.evaluate(() => [...document.querySelectorAll('#tabs a span')].map(s => s.textContent).join(','));
  o.home = (await txt()).slice(0, 200).replace(/\n/g, ' | ');
  await shot('home');
  await go('#lesson-3');
  o.lessonPage = (await txt()).replace(/\n/g, ' | ').slice(0, 400);
  o.noOldSteps = !(await txt()).includes('Substitution') && !(await txt()).includes('Review test');
  await shot('lesson');
  // Step 1 Learn: click through to finish
  await p.click('.btn.primary.big'); await p.waitForTimeout(150);
  for (let i = 0; i < 20; i++) { if (await p.$('[data-act="finish-a"]')) break; await p.click('[data-act="nav"][data-d="1"]'); await p.waitForTimeout(40); }
  await p.click('[data-act="finish-a"]'); await p.waitForTimeout(150);
  o.afterLearn = location = await p.evaluate(() => location.hash);
  o.sayIntro = (await txt()).includes('Say the phrases out loud');
  await shot('say-intro');
  await p.click('[data-act="say-start"]'); await p.waitForTimeout(100);
  await shot('say-card');
  o.sayCard = (await txt()).replace(/\n/g, ' | ').slice(0, 300);
  let n = 0;
  for (let i = 0; i < 40; i++) {
    const rv = await p.$('[data-act="say-reveal"]'); if (!rv) break;
    await rv.click(); await p.waitForTimeout(40);
    if (i === 0) await shot('say-revealed');
    await p.click('[data-act="say-rate"][data-r="got"]'); await p.waitForTimeout(40); n++;
  }
  o.saidN = n; o.sayEnd = (await txt()).includes('Next: Rehearse');
  await p.click('a.btn.primary.big'); await p.waitForTimeout(150);
  o.rehIntro = (await txt()).replace(/\n/g, ' | ').slice(0, 260);
  await p.click('[data-act="rh-start"]'); await p.waitForTimeout(100);
  for (let i = 0; i < 40; i++) {
    const rv = await p.$('[data-act="rh-reveal"]'); if (rv) { await rv.click(); await p.waitForTimeout(40); }
    const nx = await p.$('[data-act="rh-next"]'); if (!nx) break; await nx.click(); await p.waitForTimeout(40);
  }
  o.rehEnd = (await txt()).includes('Next: Talk');
  await p.click('a.btn.primary.big'); await p.waitForTimeout(150);
  o.talkSetup = (await txt()).includes('free conversation');
  await p.click('[data-act="live-start"]'); await p.waitForTimeout(150);
  await p.fill('#sim-in', 'Hola, mucho gusto.'); await p.click('[data-act="sim-send"]'); await p.waitForTimeout(250);
  await p.click('[data-act="live-finish"]'); await p.waitForTimeout(150);
  await go('#lesson-3');
  o.allDone = (await txt()).includes('Do it again');
  o.mapPill = await p.evaluate(() => { location.hash = '#map'; return true; });
  await p.waitForTimeout(150);
  o.mapDone = (await txt()).includes('Done');
  // place path
  await go('#places'); await p.click('a[href="#place-1"]'); await p.waitForTimeout(150);
  o.placeHome = (await txt()).replace(/\n/g, ' | ').slice(0, 300);
  await go('#place-1-say'); o.placeSay = (await txt()).includes('Say the phrases out loud');
  // home continue + daily review
  await go('#home'); o.homeAfter = (await txt()).replace(/\n/g, ' | ').slice(0, 300);
  await go('#review-say'); o.daily = (await txt()).replace(/\n/g, ' | ').slice(0, 160);
  await go('#lesson-11-b'); o.oldStepRedirect = (await txt()).includes('Four steps');
  await go('#speak'); o.speakGone = (await txt()).includes('Buenas');
  await go('#progress'); o.progress = (await txt()).includes('phrases said');
  await go('#prefs'); o.prefsSpeaking = (await txt()).includes('Countdown');
  o.overflow = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
  console.log(JSON.stringify({ o, errs: errs.slice(0, 5) }, null, 1));
  await b.close();
})();
