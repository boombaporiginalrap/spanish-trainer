// Compiles exact-src/*.txt (exact-English pass) into content/exact.js and validates coverage.
// Usage: node tools/buildexact.js        (build + report)
const fs = require('fs'), dir = '/home/user/spanish-trainer', src = dir + '/exact-src';
const { C, EXPR, unit } = require('./load')();
const norm = s => s.normalize('NFC').replace(/\s+/g, ' ').trim();
const OUT = { p: {}, u: {} }, problems = [], done = [], v2 = new Set();
const files = fs.readdirSync(src).filter(f => f.endsWith('.txt')).sort();
for (const f of files) {
  let U = null, P = null, ln = 0, V2 = false;
  for (const raw of fs.readFileSync(src + '/' + f, 'utf8').split('\n')) {
    ln++; const line = raw.trim(); if (!line || line.startsWith('//')) continue;
    const bad = m => problems.push(f + ':' + ln + ' ' + m + ' → ' + line);
    let m;
    if ((m = line.match(/^## (\S+)( v2)?/))) { U = m[1]; P = null; if (m[2]) v2.add(U); if (!unit(U)) bad('unknown unit'); OUT.u[U] = OUT.u[U] || { D: {}, H: {}, W: {} }; done.push(U); continue; }
    if (!U) { bad('line before unit header'); continue; }
    if ((m = line.match(/^@(\S+)\s*=\s*(.+)$/))) { P = m[1]; if (!EXPR[P]) bad('unknown phrase'); OUT.p[P] = { en: m[2].trim(), alts: [], ex: [], drop: [] }; continue; }
    if ((m = line.match(/^([DHW])(\d+)\s*=\s*(.+)$/))) { OUT.u[U][m[1]][m[2]] = m[3].trim(); continue; }
    if (!P) { bad('line before phrase'); continue; }
    const p = OUT.p[P];
    if ((m = line.match(/^p\s*=\s*(.+)$/))) { p.parts = m[1].trim(); continue; }
    if ((m = line.match(/^es\s+(.+)$/))) { p.es = m[1].trim(); continue; }
    if ((m = line.match(/^v(usted|fem|usted_fem)\s+(.+)$/))) { (p.v = p.v || {})[m[1]] = m[2].trim() === '-' ? null : m[2].trim(); continue; }
    if ((m = line.match(/^e(\d+)\s*=\s*(.+)$/))) { p.ex[+m[1]] = m[2].trim(); continue; }
    if ((m = line.match(/^c(pr|dr)?\s*=\s*(.+)$/))) { (p.c = p.c || {})[m[1] || 'all'] = m[2].trim(); continue; }
    if ((m = line.match(/^x\s+(.+)$/))) { p.drop.push(norm(m[1])); continue; }
    if ((m = line.match(/^([+-])\s+(.+?)\s*=\s*(.+?)(?:\s*\|\s*(.+))?$/))) { p.alts.push([norm(m[2]), m[3].trim(), (m[4] || '').trim(), m[1] === '+' ? 1 : 0]); continue; }
    bad('unparsed');
  }
}
// Coverage: every phrase, alternative, example, dialogue/hear/word line of each unit in the sources must be accounted for.
for (const U of done) {
  const T = unit(U); if (!T) continue;
  for (const e of T.expressions) {
    const p = OUT.p[e.id]; if (!p) { problems.push(U + ' missing phrase ' + e.id); continue; }
    const have = new Set([...p.alts.map(a => a[0]), ...p.drop]);
    [...(e.alternatives || []), ...(e.related || [])].forEach(a => { if (!have.has(norm(a))) problems.push(e.id + ' alt not covered: ' + a); });
    (e.examples || []).forEach((x, i) => { if (!p.ex[i]) problems.push(e.id + ' e' + i + ' missing'); });
    if (p.ex.length > (e.examples || []).length) problems.push(e.id + ' too many examples');
    if ((C.carib || {})[e.id] && !p.c) problems.push(e.id + ' carib English missing');
    if (v2.has(U) && !p.parts) problems.push(e.id + ' word breakdown missing');
    if (p.es && e.variants && Object.keys(e.variants).length && !p.v) problems.push(e.id + ' es changed but variants not restated');
  }
  ['D', 'H', 'W'].forEach(k => { const list = T[{ D: 'dialogue', H: 'hear', W: 'words' }[k]] || []; list.forEach((_, i) => { if (!OUT.u[U][k][i]) problems.push(U + ' ' + k + i + ' missing'); }); });
}
fs.writeFileSync(dir + '/content/exact.js', '/* Exact-English pass: each phrase, alternative and example carries English that says exactly what the Spanish says. Built from exact-src/ by tools/buildexact.js. */\nwindow.CONTENT.exact = ' + JSON.stringify(OUT) + ';\n');
console.log('units done: ' + done.length + ' · word-for-word v2: ' + v2.size + ' (' + [...v2].join(' ') + ')');
console.log(problems.length ? 'PROBLEMS ' + problems.length + ':\n' + problems.join('\n') : 'ALL COVERED');
