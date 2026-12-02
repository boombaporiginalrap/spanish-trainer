// Loads all content the way index.html does (stretch merge + fixes/dlgfix/hwfix overlays). Returns { C, EXPR, unit(key) }.
const fs = require('fs'), vm = require('vm'), dir = '/home/user/spanish-trainer';
module.exports = function load(opts = {}) {
  const ctx = { window: {} }; vm.createContext(ctx);
  const run = f => vm.runInContext(fs.readFileSync(f, 'utf8'), ctx, { filename: f });
  run(dir + '/content.js');
  fs.readdirSync(dir + '/lessons').sort().forEach(f => run(dir + '/lessons/' + f));
  run(dir + '/places/p-meta.js');
  fs.readdirSync(dir + '/places').sort().filter(f => f !== 'p-meta.js').forEach(f => run(dir + '/places/' + f));
  fs.readdirSync(dir + '/stretch').sort().forEach(f => run(dir + '/stretch/' + f));
  ['freeze', 'journeys', 'carib', 'fixes', 'dlgfix', 'hwfix'].forEach(n => run(dir + '/content/' + n + '.js'));
  const C = ctx.window.CONTENT, L = C.lessons, P = C.places;
  Object.entries(C.stretch || {}).forEach(([k, list]) => { const t = k[0] === 'P' ? P[k.slice(1)] : L[k]; if (t && !t.expressions.some(e => e.level === 'stretch')) t.expressions.push(...list); });
  const EXPR = {};
  Object.values(L).forEach(T => T.expressions.forEach(e => EXPR[e.id] = e));
  Object.values(P).forEach(T => T.expressions.forEach(e => EXPR[e.id] = e));
  Object.entries(C.fixes || {}).forEach(([id, f]) => { const e = EXPR[id]; if (!e) return; if (f.en) e.en = f.en; if (f.add) e.alternatives = [...(e.alternatives || []), ...f.add.filter(a => !(e.alternatives || []).includes(a))]; if (f.rel) { e.related = f.rel.slice(); e.alternatives = (e.alternatives || []).filter(a => !f.rel.includes(a)); } });
  Object.entries(C.hwfix || {}).forEach(([k, f]) => { const T = P[k]; if (!T) return; Object.entries(f.hear || {}).forEach(([i, en]) => { if (T.hear[+i]) T.hear[+i].en = en; }); Object.entries(f.words || {}).forEach(([i, r]) => { if (T.words[+i]) T.words[+i].regional = r; }); });
  Object.entries(C.dlgfix || {}).forEach(([k, m]) => { const T = k[0] === 'P' ? P[k.slice(1)] : L[k]; if (!T) return; Object.entries(m).forEach(([i, en]) => { if (T.dialogue[+i]) T.dialogue[+i].en = en; }); });
  const unit = k => k[0] === 'P' ? P[k.slice(1)] : L[k];
  return { C, EXPR, unit };
};
