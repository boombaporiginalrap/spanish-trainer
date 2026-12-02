// Prints everything learner-facing in the given units, for the exact-English pass. Usage: node dumpunit.js 1 2 P3
const { C, unit } = require('./load')();
process.argv.slice(2).forEach(k => {
  const T = unit(k); if (!T) return;
  console.log('## ' + k + ' ' + T.title);
  T.expressions.forEach(e => {
    console.log('@' + e.id + ' ' + e.es + ' = ' + e.en + (e.cue ? '   [cue: ' + e.cue + ']' : '') + (e.variants && Object.keys(e.variants).length ? '   [variants: ' + JSON.stringify(e.variants) + ']' : ''));
    (e.alternatives || []).forEach(a => console.log('  +? ' + a));
    (e.related || []).forEach(a => console.log('  -? ' + a));
    (e.examples || []).forEach((x, i) => console.log('  e' + i + ' ' + x));
    const c = (C.carib || {})[e.id]; if (c) console.log('  c ' + JSON.stringify(c));
  });
  (T.dialogue || []).forEach((d, i) => console.log('D' + i + ' ' + d.speaker + ': ' + d.es + ' = ' + d.en));
  (T.hear || []).forEach((h, i) => console.log('H' + i + ' ' + h.es + ' = ' + h.en));
  (T.words || []).forEach((w, i) => console.log('W' + i + ' ' + w.es + ' = ' + w.en + (w.regional ? ' [' + w.regional + ']' : '')));
});
