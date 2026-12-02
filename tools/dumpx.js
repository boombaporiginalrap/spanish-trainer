// Prints a unit with Spanish + current exact English, for the word-for-word (v2) pass. Usage: node tools/dumpx.js 1 2
const fs = require('fs'), vm = require('vm');
const { C, EXPR, unit } = require('./load')();
const ctx = { window: { CONTENT: {} } }; vm.createContext(ctx); vm.runInContext(fs.readFileSync(__dirname + '/../content/exact.js', 'utf8'), ctx);
const X = ctx.window.CONTENT.exact;
for (const k of process.argv.slice(2)) {
  const T = unit(k); const u = X.u[k] || { D: {}, H: {}, W: {} };
  console.log('## ' + k + ' ' + T.title);
  for (const e of T.expressions) {
    const p = X.p[e.id] || { alts: [], ex: [] };
    console.log('@' + e.id + ' ' + (p.es || e.es) + ' == ' + p.en + (e.variants && Object.keys(e.variants).length ? '  [v ' + JSON.stringify(e.variants) + ']' : ''));
    p.alts.forEach(a => console.log('  ' + (a[3] ? '+' : '-') + ' ' + a[0] + ' == ' + a[1] + (a[2] ? ' | ' + a[2] : '')));
    (e.examples || []).forEach((x, i) => console.log('  e' + i + ' ' + x + ' == ' + (p.ex[i] || '')));
    const c = (C.carib || {})[e.id]; if (c) console.log('  c ' + JSON.stringify({ both: c.both, pr: c.pr, dr: c.dr }) + ' == ' + JSON.stringify(p.c));
  }
  (T.dialogue || []).forEach((d, i) => console.log('D' + i + ' ' + d.es + ' == ' + (u.D[i] || '')));
  (T.hear || []).forEach((d, i) => console.log('H' + i + ' ' + d.es + ' == ' + (u.H[i] || '')));
  (T.words || []).forEach((d, i) => console.log('W' + i + ' ' + d.es + ' == ' + (u.W[i] || d.en) + (d.regional ? ' | ' + d.regional : '')));
}
