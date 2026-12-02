// Checks level-place files lp/<lv>-pNN.js: node tools/checklp.js B2 [n...]
// Same rules as checklv.js (Spain words, country slang, leísmo, places other than PR/DR, usted on learner lines),
// plus base-place sizes: 15 phrases, 8 heard, 10 words, 14 dialogue lines; no headline repeated from any place or level.
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, 'checklv.js'), 'utf8').split('\n');
const defs = src.filter(l => /^const (tu|wc|normH|W|OKWORD|LEISM|CW|COUNTRY0|COUNTRY|SPAIN|SLANG) =/.test(l)).join('\n');
global.window = { CONTENT: {} };
eval(fs.readFileSync(path.join(__dirname, '../places/p-meta.js'), 'utf8'));
fs.readdirSync(path.join(__dirname, '../places')).filter(f => f !== 'p-meta.js').forEach(f => eval(fs.readFileSync(path.join(__dirname, '../places', f), 'utf8')));
const BASEHEADS = {}; Object.values(window.CONTENT.places).forEach(P => P.expressions.forEach(e => { BASEHEADS[e.es] = e.id; }));
fs.readdirSync(path.join(__dirname, '../stretch')).filter(f => /^ps-/.test(f)).forEach(f => eval(fs.readFileSync(path.join(__dirname, '../stretch', f), 'utf8')));
Object.values(window.CONTENT.stretch || {}).forEach(a => (Array.isArray(a) ? a : []).forEach(e => { BASEHEADS[e.es] = e.id; }));
eval(fs.readFileSync(path.join(__dirname, '../b2/b2-lib.js'), 'utf8')); global.PL = window.PL;
const LP = path.join(__dirname, '../lp');
fs.readdirSync(LP).filter(f => /^(b1|b2|c1|c2)-p\d+\.js$/.test(f)).sort().forEach(f => eval(fs.readFileSync(path.join(LP, f), 'utf8')));
eval(defs.replace(/^const /gm, 'global.'));
const LV = (process.argv[2] || 'B2').toUpperCase(), only = process.argv.slice(3).map(Number), off = window.LV_OFF[LV];
const U = window.CONTENT.usted || {}, P = window.CONTENT.places;
const EXIST = new Set(fs.readFileSync(path.join(__dirname, '../levels/existing-heads.txt'), 'utf8').split('\n').map(normH));
const SEEN = {}; Object.values(BASEHEADS).length; Object.entries(BASEHEADS).forEach(([es, id]) => { SEEN[normH(es)] = id; });
Object.entries(P).forEach(([k, T]) => { if (+k > 1000 && !(+k > off && +k < off + 1000)) T.expressions.forEach(e => { SEEN[normH(e.es)] = e.id; }); });
const tuStrict = /(^|[^\p{L}])(tú|ti|tu|tus|te|contigo|eres|estás|tienes|puedes|quieres|sabes|vas|haces|dices|crees|has|hiciste|dijiste|fuiste|tuviste|viste|dime)(?![\p{L}])/iu;
let bad = 0;
Object.entries(P).filter(([k]) => +k > off && +k < off + 1000).forEach(([k, T]) => {
  const n = +k - off; if (only.length && !only.includes(n)) return;
  const errs = [], warn = [];
  const UST = /(^|[^\p{L}])(usted|perdone|disculpe|dígame|oiga|me puede|me podría|me explica|me recomienda|me dice|le agradezco|se lo agradezco)(?![\p{L}])/iu;
  const USTX = /(^|[^\p{L}])(perdone|disculpe|dígame|oiga|usted|se lo agradezco|le agradezco|siéntese|deme|démelo|déjeme|ayúdeme|avíseme|llámeme|explíqueme|dígamelo|espéreme|mándeme|anóte(lo|me)|fíjese)(?![\p{L}])/iu;
  const USTI = /(^|[.!?;:]\s+|[¡¿(]|^\(?[^)]*\)\s*)(espere|toque|abra|llame|venga|tome|siga|mire|anote|cierre|ponga|traiga|pase(?! lo que))(?![\p{L}])/iu;
  const ubase = (s, where) => { if (!s) return; if (USTX.test(s) || USTI.test(s) || /¿Me da (un|una|el|la|los|las) /.test(s)) errs.push('usted in tú base ' + where + ': ' + s); else if (UST.test(s)) errs.push('usted form in tú base ' + where + ': ' + s); };
  const need = (s, where, has) => { if (!s || has || U[s]) return; if (tuStrict.test(s)) errs.push('no usted ' + where + ': ' + s); else if (tu.test(s)) warn.push('tú? ' + where + ': ' + s); };
  if (T.expressions.length !== 15) errs.push('phrases ' + T.expressions.length + ' (need 15)');
  if (T.hear.length !== 8) errs.push('hear ' + T.hear.length + ' (need 8)');
  if (T.words.length !== 10) errs.push('words ' + T.words.length + ' (need 10)');
  if (T.dialogue.length !== 14) errs.push('dialogue ' + T.dialogue.length + ' (need 14)');
  if (!T.learner || !T.dialogue.some(l => l.speaker === T.learner)) errs.push('learner role');
  T.expressions.forEach(e => {
    if (!e.parts || !e.cue || e.examples.length < 2 || e.exEn.length !== e.examples.length) errs.push('incomplete ' + e.id);
    need(e.es, e.id, e.variants && e.variants.usted); ubase(e.es, e.id); e.examples.forEach((x, i) => ubase(x, e.id + 'e' + i)); e.alternatives.forEach((x, i) => ubase(x, e.id + 'a' + i));
    const h = normH(e.es); if (EXIST.has(h)) errs.push('already in app: ' + e.es); if (SEEN[h]) errs.push('duplicate of ' + SEEN[h] + ': ' + e.es); SEEN[h] = e.id;
    e.examples.forEach((x, i) => need(x, e.id + 'e' + i)); e.alternatives.forEach((x, i) => need(x, e.id + 'a' + i));
  });
  // Base learner lines are masculine; feminine goes in the fem field (levels/places-plan.md)
  const FEM1 = /(^|[^\p{L}])(estoy|estaba|estuve|soy|fui|sea|me siento|me sentí|me quedo|me quedé|llegué|ser|estar|quedarme|me pongo)( muy| más| un poco| bastante| tan)? (segura|tranquila|nerviosa|preocupada|cansada|dispuesta|sincera|franca|clara|contenta|sola|interesada|equivocada|agradecida|convencida|apenada|asustada|enferma|mareada|perdida|ocupada)(?![\p{L}])/iu;
  T.expressions.forEach(e => [e.es, ...e.examples].forEach(x => { const m = x && x.match(FEM1); if (m) errs.push('feminine learner form in base «' + m[4] + '»: ' + x); }));
  // Speaker gender (Settings > Speaker gender): every learner line whose form agrees with the speaker needs its feminine form
  // in C.fem (example [ex, en, usted, fem, ustedFem], alt [.., altUsted, altFem, altUstedFem], dialogue [who, es, en, usted, fem, ustedFem],
  // heard [es, en, fem]); headlines use {fem, usted_fem}. Staff lines that address the learner ("Tranquilo, ...", "¿Estás seguro?") too.
  const F = window.CONTENT.fem || {};
  const MASC = /(^|[^\p{L}])(estoy|me siento|me sentí|me sentiría|me quedo|me quedé|me quedaría|quedarme|me pongo|me puse|soy|me deja|me dejó|me tiene|me tenía|estaría|estar)( muy| más| un poco| bastante| tan| algo| totalmente| del todo)? (tranquilo|seguro|nervioso|preocupado|cansado|dispuesto|sincero|franco|honesto|contento|convencido|obligado|asustado|cómodo|incómodo|satisfecho|alérgico|vegetariano|lesionado|preparado|agradecido|harto|equivocado|confundido|el primero|el único|el nuevo|nuevo)(?![\p{L}])|(^|[^\p{L}])(encantado de|yo mismo|conmigo mismo|me veré obligado|soy de los que)(?![\p{L}])/iu;
  const STAFF = /(^|[¿¡.,;:]\s*)(tranquilo|bienvenido|estás seguro|está seguro|campeón)(?=[\s,.!?;:])/iu;
  const gl = (x, where, has) => { if (!x || has) return; const m = x.match(MASC); if (m && !F[x]) errs.push('no feminine form «' + (m[4] || m[6]) + '» ' + where + ': ' + x.slice(0, 90)); };
  if (T.learner === 'Laura') errs.push('learner «Laura»: use a neutral name (Alex, Jordan, Robin, Sam, Riley)');
  T.expressions.forEach(e => { const v = e.variants || {};
    gl(e.es, e.id, v.fem); if (v.usted) gl(v.usted, e.id + 'u', v.usted_fem || e.femTo);
    if (v.fem && v.usted && !v.usted_fem && !e.femTo && MASC.test(v.usted)) errs.push('fem without usted_fem ' + e.id);
    e.examples.forEach((x, i) => { gl(x, e.id + 'e' + i); gl(U[x], e.id + 'e' + i + 'u'); });
    e.alternatives.forEach((x, i) => { gl(x, e.id + 'a' + i); gl(U[x], e.id + 'a' + i + 'u'); }); });
  T.dialogue.forEach((l, i) => { if (l.speaker === T.learner) { gl(l.es, 'D' + i); gl(U[l.es], 'D' + i + 'u'); } else if (STAFF.test(l.es) && !F[l.es]) warn.push('staff line may address learner, no fem D' + i + ': ' + l.es.slice(0, 80)); });
  T.hear.forEach((h, i) => { if (STAFF.test(h.es) && !F[h.es]) warn.push('staff line may address learner, no fem H' + i + ': ' + h.es.slice(0, 80)); });
  if (LV === 'B1') { // B1 limits (levels/places-plan.md): short phrases, no past subjunctive, no C-level connectors
    const B1X = /(^|[^\p{L}])(hubiera|hubiese|fuera|fuese|tuviera|pudiera|dijera|hiciera|estuviera|supiera|viniera|llamaras?|pidiera|dijeras|hicieras|vinieras|pudieras|tuvieras|esperaras?|avisaras?|dieras|fueras|ayudaras?|explicaras?|cambiaras?|compraras?|pagaras?|trajeras?|dejaras?|tomaras?|llevaras?|aunque (no )?(me |te |se |lo |la )?(sea|sean|sienta|tenga|haya|pueda|esté|cueste|espere|quieras?|digan?)|por (más|mucho|muy) que|si bien|a menos que|siempre y cuando|no obstante|ahora bien|con todo|a fin de cuentas|dicho esto|huelga|cabe señalar)(?![\p{L}])/iu;
    T.expressions.forEach(e => { if (wc(e.es) > 11) errs.push('B1 phrase too long (' + wc(e.es) + ' words): ' + e.es);
      [e.es, ...e.examples].forEach(x => { const m = x && x.match(B1X); if (m) errs.push('B1 grammar «' + m[2] + '»: ' + x); }); });
    T.dialogue.filter(l => l.speaker === T.learner).forEach((l, i) => { const m = l.es.match(B1X); if (m) errs.push('B1 grammar «' + m[2] + '» in dialogue: ' + l.es); });
  }
  T.dialogue.forEach((l, i) => { if (!l.en) errs.push('no English D' + i); if (l.speaker === T.learner) { need(l.es, 'D' + i); ubase(l.es, 'D' + i); } });
  const core = [];
  T.expressions.forEach(e => { core.push(e.es, ...e.examples, ...e.alternatives, ...Object.values(e.variants || {})); });
  T.dialogue.forEach(l => core.push(l.es)); T.hear.forEach(h => core.push(h.es)); T.words.forEach(w => core.push(w.es));
  core.slice().forEach(t => { if (U[t]) core.push(U[t]); });
  core.forEach(t => { if (!t) return; let m = t.match(SPAIN); if (m && !OKWORD.test(t)) errs.push('SPAIN «' + m[2] + '»: ' + t.slice(0, 100));
    m = t.match(SLANG); if (m) errs.push('REGIONAL «' + m[2] + '»: ' + t.slice(0, 100));
    m = t.match(LEISM); if (m) errs.push('LEÍSMO «' + m[0].trim() + '»: ' + t.slice(0, 100)); });
  const all = core.join(' ') + ' ' + T.words.map(w => w.regional || '').join(' ');
  const hit = Object.entries(COUNTRY).filter(([c, re]) => re.test(all)).map(([c]) => c);
  hit.filter(c => c !== 'Puerto Rico' && c !== 'Rep. Dominicana').forEach(c => errs.push('names ' + c + ' (only neutral, PR or DR allowed)'));
  T.words.forEach(w => { if (w.regional && !/^(PR|DR|PR and DR|PR & DR)\b/.test(w.regional)) errs.push('word note must be PR/DR only: ' + w.es + ' — ' + w.regional); });
  const lw = T.dialogue.filter(l => l.speaker === T.learner).map(l => wc(l.es));
  console.log(`${n}: ${T.title} | dlg ${T.dialogue.length} | learner avg ${(lw.reduce((a, b) => a + b, 0) / (lw.length || 1)).toFixed(0)} w | places: ${hit.join(', ') || '—'}`);
  errs.forEach(e => console.log('  ERR ' + e)); warn.forEach(w => console.log('  warn ' + w)); bad += errs.length;
});
process.exitCode = bad ? 1 : 0;
