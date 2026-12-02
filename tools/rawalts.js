// Prints raw alternative/related strings that carry a tag "(...)" or a " / " combo, for the given units. Usage: node tools/rawalts.js P5 P6
const { unit } = require('./load')();
for (const k of process.argv.slice(2)) { const T = unit(k); if (!T) continue;
  for (const e of T.expressions) for (const a of [...(e.alternatives || []), ...(e.related || [])]) if (/\(|\s\/\s/.test(a)) console.log(e.id + '\tx ' + a); }
