// Checks B2 topic files: node tools/checkb2.js [n...]
const fs = require('fs'), path = require('path');
global.window = { CONTENT: {} };
eval(fs.readFileSync(path.join(__dirname, '../b2/b2-lib.js'), 'utf8'));
const U = () => window.CONTENT.usted;
const files = fs.readdirSync(path.join(__dirname, '../b2')).filter(f => /^b2-\d+/.test(f) && f !== 'b2-001.js').sort();
global.B2 = window.B2;
files.forEach(f => eval(fs.readFileSync(path.join(__dirname, '../b2', f), 'utf8')));
const tu = /(^|[^\p{L}])(tú|ti|tu|tus|te|contigo|eres|estás|tienes|puedes|quieres|sabes|vas|haces|dices|crees|has|hiciste|dijiste|fuiste|tuviste|viste|mira|oye|ven|dime|perdona|disculpa|espera|\p{L}*[áéí]\p{L}*(me|te|nos|lo|la|le|melo|telo)|\p{L}+(aste|iste))(?![\p{L}])/iu;
const wc = s => (s.match(/[\p{L}]+/gu) || []).length;
const only = process.argv.slice(2).map(Number);
let bad = 0;
const normH = x => x.toLowerCase().replace(/[¿¡?!.,…;:]/g, '').replace(/\s+/g, ' ').trim();
const EXIST = new Set(fs.readFileSync(path.join(__dirname, '../levels/existing-heads.txt'), 'utf8').split('\n').map(normH));
const SEEN = {};
Object.entries(window.CONTENT.b2).forEach(([n, L]) => {
  if (only.length && !only.includes(+n)) return;
  const errs = [], warn = [];
  const need = (s, where, has) => { if (tu.test(s) && !has && !U()[s]) warn.push('tú? ' + where + ': ' + s); };
  if (L.expressions.length !== 12) errs.push('phrases ' + L.expressions.length);
  L.expressions.forEach(e => {
    if (!e.parts || !e.cue || e.examples.length < 2 || e.exEn.length !== e.examples.length) errs.push('incomplete ' + e.id);
    need(e.es, e.id, e.variants && e.variants.usted);
    if (EXIST.has(normH(e.es))) warn.push('already in app: ' + e.es);
    if (SEEN[normH(e.es)]) warn.push('duplicate of ' + SEEN[normH(e.es)] + ': ' + e.es); SEEN[normH(e.es)] = e.id;
    e.examples.forEach((x, i) => need(x, e.id + 'e' + i));
    e.alternatives.forEach((x, i) => need(x, e.id + 'a' + i));
  });
  L.dialogue.forEach((l, i) => need(l.es, 'D' + i));
  if (L.read) L.read.sentences.forEach((x, i) => { if (/(^|[^\p{L}])(tú|te|ti|tu|tus|contigo)(?![\p{L}])/iu.test(x[0])) warn.push('reading uses tú R' + i + ': ' + x[0]); });
  const lw = L.dialogue.filter(l => l.speaker === L.learner).map(l => wc(l.es));
  if (!L.learner || !lw.length) errs.push('learner role');
  if (!L.read || L.read.sentences.length < 10 || L.read.questions.length < 3) errs.push('reading');
  const rw = L.read ? L.read.sentences.reduce((a, s) => a + wc(s[0]), 0) : 0;
  if (L.speakingTopics.length < 3) errs.push('topics');
  // Size must match topic 1 (13-line dialogue, ~300-word reading, 4 questions).
  if (L.dialogue.length < 13) errs.push('dialogue ' + L.dialogue.length + ' lines (need 13)');
  if (L.read && rw < 280) errs.push('reading ' + rw + ' words (need ~300)');
  if (L.read && L.read.questions.length < 4) errs.push('questions ' + L.read.questions.length + ' (need 4)');
  // Latin American Spanish only.
  const texts = [];
  (L.grammar || []).forEach(g => texts.push(g.es));
  L.expressions.forEach(e => { texts.push(e.es, ...e.examples, ...e.alternatives); if (e.variants) Object.values(e.variants).forEach(v => texts.push(v)); });
  L.dialogue.forEach(l => texts.push(l.es));
  if (L.read) { L.read.sentences.forEach(x => texts.push(x[0])); L.read.questions.forEach(q => texts.push(q.q, ...q.opts)); }
  L.speakingTopics.forEach(t => texts.push(t.es));
  texts.slice().forEach(t => { if (U()[t]) texts.push(U()[t]); });
  const SPAIN = /(^|[^\p{L}])(vosotros|vosotras|vuestro|vuestra|vuestros|vuestras|os|\p{L}+áis|\p{L}+(?<!s)éis|hace ilusión|ech\p{L}* de menos|haría ilusión|hacía ilusión|hizo ilusión|haría mucha ilusión|hace mucha ilusión|pasad|venid|poneos|quedaos|sentaos|id|dejad|dadme|coged|mirad|escuchad|perdonad|esperad|decidme|avisadme|escribidme|miradlo|servíos|móvil|móviles|coger|coge|coges|cogí|cogemos|cogen|coja|cojan|cojo|ordenador|ordenadores|zumo|coche|coches|conducir|conduzco|conduce|aparcar|aparcado|gafas|patatas|tarta|enfad\p{L}*|guay|currar|curro|mola|flip\p{L}*|liad\p{L}*|ostras|majo|maja|chaval\p{L}*|jersey|frigorífico|grifo|freg\p{L}*|tirita|chándal|bocadillo|cacahuete|judías|gambas?|camarero|camarera|camareros|aseo|euros?|España|españoles|Madrid|Sevilla|Barcelona|Valencia|Galicia|Andalucía|Asturias|Bilbao|Málaga|Toledo|Salamanca|Lavapiés|Pontevedra|Hacienda|deberes|cole|bajas? por|de baja|instituto|piso|pisos|vale|valen|pillar|pill\p{L}+|a por|madrugón|madrugones|ir de tapas|tapas|salmorejo|croquetas?|Betis|Atleti|Nochevieja|puente de|enrollo|enrollando|enrollar|tela|cutre|chulo|mogollón|vaya tela|hala|anda ya|joder|ordenata|tope)(?![\p{L}])/iu;
  const OK = /más vale|vale la pena|valer la pena|vale más|no vale|vale lo que|lo que vale|valen la pena|el piso de abajo|piso de arriba|primer piso|segundo piso|tercer piso|cuarto piso|quinto piso|del piso/iu;
  texts.forEach(t => { if (!t) return; const m = t.match(SPAIN); if (m && !(OK.test(t) && /vale|piso/i.test(m[2]))) warn.push('SPAIN? «' + m[2] + '»: ' + t.slice(0, 110)); });
  console.log(`${n}: ${L.title} | dlg ${L.dialogue.length} | learner turn avg ${(lw.reduce((a, b) => a + b, 0) / (lw.length || 1)).toFixed(0)} words | reading ${rw} words`);
  errs.forEach(e => console.log('  ERR ' + e)); warn.forEach(w => console.log('  ' + w));
  bad += errs.length;
});
process.exitCode = bad ? 1 : 0;
