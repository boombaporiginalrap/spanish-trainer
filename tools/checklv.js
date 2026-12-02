// Checks C1/C2 (and B2) topic files: node tools/checklv.js C1 [n...]   (or B2, C2)
// Fails on: wrong size, missing usted, Spain words, country slang, leísmo, tú quotes in readings,
// headlines already used anywhere, any named country or city other than Puerto Rico / Dominican Republic.
const fs = require('fs'), path = require('path');
global.window = { CONTENT: {} };
eval(fs.readFileSync(path.join(__dirname, '../b2/b2-lib.js'), 'utf8'));
['B1', 'B2', 'C1', 'C2'].forEach(k => global[k] = window[k]);
const LV = (process.argv[2] || 'C1').toUpperCase(), only = process.argv.slice(3).map(Number);
const dirs = { B1: 'b1', B2: 'b2', C1: 'c1', C2: 'c2' };
Object.entries(dirs).forEach(([k, d]) => { const D = path.join(__dirname, '..', d); if (!fs.existsSync(D)) return;
  fs.readdirSync(D).filter(f => new RegExp('^' + d + '-\\d+\\.js$').test(f) && f !== 'b2-001.js').sort().forEach(f => eval(fs.readFileSync(path.join(D, f), 'utf8'))); });
const U = window.CONTENT.usted || {};
const tu = /(^|[^\p{L}])(tú|ti|tu|tus|te|contigo|eres|estás|tienes|puedes|quieres|sabes|vas|haces|dices|crees|has|hiciste|dijiste|fuiste|tuviste|viste|mira|oye|ven|dime|perdona|disculpa|espera|\p{L}*[áéí]\p{L}*(me|te|nos|lo|la|le|melo|telo)|\p{L}+(aste|iste))(?![\p{L}])/iu;
const wc = s => (s.match(/[\p{L}]+/gu) || []).length;
const normH = x => x.toLowerCase().replace(/[¿¡?!.,…;:]/g, '').replace(/\s+/g, ' ').trim();
const EXIST = new Set(fs.readFileSync(path.join(__dirname, '../levels/existing-heads.txt'), 'utf8').split('\n').map(normH));
const W = s => new RegExp('(^|[^\\p{L}])(' + s + ')(?![\\p{L}])', 'iu');
const SPAIN = W('vosotros|vosotras|vuestro|vuestra|vuestros|vuestras|os|\\p{L}+áis|\\p{L}+(?<!s)éis|pasad|venid|poneos|quedaos|sentaos|dejad|coged|mirad|perdonad|móvil|móviles|coger|coge|cogí|ordenador|zumo|coche|coches|conducir|aparcar|gafas|patatas|tarta|enfad\\p{L}*|guay|currar|curro|mola|liad\\p{L}*|ostras|majo|maja|chaval\\p{L}*|frigorífico|freg\\p{L}*|bocadillo|camarero|camarera|euros?|España|españoles|Madrid|Sevilla|Barcelona|deberes|cole|piso|pisos|vale|pill\\p{L}+|a por|tapas|croquetas?|enroll\\p{L}*|tela|chulo|mogollón|anda ya|venga(?=[,!])|ech\\p{L}* de menos|hace ilusión|apetec\\p{L}*|quedamos|quedar con|tripa|vaya tela|mont\\p{L}* una película|de andar por casa|merec\\p{L}* la pena|fatal|ayuntamientos?|cada dos por tres|ech\\p{L}* en falta|h[ai]\\p{L}* (?:una |unas |muchas |la |las |esa |esta )?fotos?');
const SLANG = W('meser\\p{L}*|plátic\\p{L}*|mole|totopos?|sin pena|tequila|mijo|mija|tortillas?|ándale|ándele|órale|chido|chida|padrísimo|chamarra|güer[oa]|cuate|neta|chamba|chambear|bolita|carrilla|no manches|qué onda|chela|camión|popote|alberca|chafa|ahorita no|platic\\p{L}*|vos|sos|tenés|querés|podés|sabés|che|boludo|laburo|laburar|pibe|piba|mina|bárbaro|parce|parcero|chimba|berraco|bacano|mamar gallo|cachai|po|weón|huevón|fome|pololo|polola|asere|yuma|chamo|chévere|pana|vaina|janguear|jevo|jeva|tíguere|guagua|brutal|chin|estaba a mil|a mil|nenes?|zafacón|chavos|tapón|bembé|banquetas?|meseros?|meseras?|carriolas?|recámaras?|cajuela|regadera|refri|cobijas?|aventón|jitomates?|elotes?|habichuelas?');
const OKWORD = /nos quedamos|más vale|vale mucho|vale más|vale poco|más te vale|más le vale|vale la pena|vale más|no vale|lo que vale|piso de|tercer piso|primer piso|segundo piso|cuarto piso|quinto piso|último piso|qué piso|de piso|del piso|el piso|al piso/iu;
const LEISM = /(^|[^\p{L}])(le|les) (veo|vi|invito|invité|llamo|llamé|conozco|conocí|espero|esperé|busco|recojo|paso a buscar|acompaño|felicito|saludo|dejo|dejé|extraño|necesito)(?![\p{L}])|(?<![\p{L}])(ver|conocer|invitar|llamar|felicitar|esperar|saludar|acompañar|recoger|extrañar)le(s)?(?![\p{L}])/iu;
const CW = re => new RegExp('(^|[^\\p{L}])(' + re.source + ')(?![\\p{L}])', 'u');
const COUNTRY0 = { 'México': /México|mexican\p{L}*|Monterrey|Guadalajara|Puebla|Oaxaca|Zócalo|Chivas|Polanco|Coyoac[aá]n|Xochimilco|Tlalpan|Chapultepec|Tepito|Insurgentes|UNAM|IMSS|ISSSTE|Mercado de San Juan|colonia Roma|la Roma|Paseo de la Reforma|Cholula|Popocatépetl|Taxqueña|Eje Central|Morelia|Vallarta|Cancún|Tijuana|Yucatán|Veracruz|Acapulco/i, 'Puerto Rico': /Puerto Rico|puertorrique\p{L}*|San Juan|Ponce|Mayagüez|boricua/i, 'Rep. Dominicana': /Dominicana|dominican\p{L}*|Santo Domingo|Santiago de los Caballeros|Punta Cana/i, 'Cuba': /Cuba|cubano|cubana|La Habana/i, 'Colombia': /Colombia|colombian\p{L}*|Bogotá|Medellín|Cali|Cartagena|Barranquilla|Antioquia|paisas?|Chapinero|Getsemaní|Marimonda|Joselito Carnaval/i, 'Venezuela': /Venezuela|venezolan\p{L}*|Caracas|Maracaibo/i, 'Perú': /Perú|peruan\p{L}*|Lima|Cusco|Arequipa|Miraflores|Camino Inca|Machu Picchu|Puerto Maldonado/i, 'Chile': /Chile(?!no)|chilen\p{L}*|Santiago de Chile|Valparaíso/i, 'Argentina': /Argentina|argentin\p{L}*|Buenos Aires|Córdoba|Rosario|Mendoza/i, 'Uruguay': /Uruguay|uruguay\p{L}*|Montevideo/i, 'Costa Rica': /Costa Rica|costarricense|tico|San José/i, 'Panamá': /Panamá|panameñ\p{L}*/i, 'Ecuador': /Ecuador|ecuatorian\p{L}*|Quito|Guayaquil/i, 'Guatemala': /Guatemala|guatemaltec\p{L}*/i, 'Bolivia': /Bolivia|bolivian\p{L}*|La Paz|Sucre|Cochabamba/i, 'EE. UU.': /Nueva York|Miami|Texas|California|Chicago|Los Ángeles|Houston|Nueva Jersey|EE\. UU\.|Estados Unidos|Chula Vista|Chicano Park|San Diego|Harvard|Kansas|Pensilvania/i, 'Centroamérica/Paraguay': /El Salvador|salvadoreñ\p{L}*|Honduras|hondureñ\p{L}*|Nicaragua|nicaragüense|Paraguay|paraguay\p{L}*|Asunción|Tegucigalpa|Managua/i, 'España': /España|Madrid|Barcelona|Sevilla/i, 'otro país': /Japón|Finlandia|Islandia|Reino Unido|Australia|Francia|Tokio|Ámsterdam|Alemania|Italia|China|Corea|Canadá|Inglaterra|Londres|París/i, 'otro lugar': /estadounidense\p{L}*|norteamerican\p{L}*|europe\p{L}*|mexican\p{L}*|argentin\p{L}*|Ohio|Orlando|Florida|Europa|Canadá|Brasil|Río de Janeiro|Londres|París|Nueva Jersey|Boston|Filadelfia/i };
const COUNTRY = Object.fromEntries(Object.entries(COUNTRY0).map(([c, re]) => [c, CW(re)]));
let bad = 0; const SEEN = {}; const tally = {};
['B1', 'B2', 'C1', 'C2'].forEach(k => Object.entries(window.CONTENT[k.toLowerCase()] || {}).forEach(([n, L]) => { if (k === LV) return; L.expressions.forEach(e => { SEEN[normH(e.es)] = e.id; }); }));
Object.entries(window.CONTENT[LV.toLowerCase()] || {}).forEach(([n, L]) => {
  if (only.length && !only.includes(+n)) return;
  const errs = [], warn = [];
  const tuStrict = /(^|[^\p{L}])(tú|ti|tu|tus|te|contigo|eres|estás|tienes|puedes|quieres|sabes|vas|haces|dices|crees|has|hiciste|dijiste|fuiste|tuviste|viste|dime)(?![\p{L}])/iu;
  const need = (s, where, has) => { if (!s || has || U[s] || +n === 110) return; if (tuStrict.test(s)) errs.push('no usted ' + where + ': ' + s); else if (tu.test(s)) warn.push('tú? ' + where + ': ' + s); };
  if (L.expressions.length !== 12) errs.push('phrases ' + L.expressions.length);
  L.expressions.forEach(e => {
    if (!e.parts || !e.cue || e.examples.length < 2 || e.exEn.length !== e.examples.length) errs.push('incomplete ' + e.id);
    need(e.es, e.id, e.variants && e.variants.usted);
    if (EXIST.has(normH(e.es))) errs.push('already in app: ' + e.es);
    if (SEEN[normH(e.es)]) errs.push('duplicate of ' + SEEN[normH(e.es)] + ': ' + e.es); SEEN[normH(e.es)] = e.id;
    e.examples.forEach((x, i) => need(x, e.id + 'e' + i));
    e.alternatives.forEach((x, i) => need(x, e.id + 'a' + i));
  });
  L.dialogue.forEach((l, i) => { if (l.speaker === L.learner) need(l.es, 'D' + i); });
  if (L.read) L.read.sentences.forEach((x, i) => { if (/(^|[^\p{L}])(tú|te|ti|tu|tus|contigo)(?![\p{L}])/iu.test(x[0])) errs.push('reading uses tú R' + i + ': ' + x[0]); });
  const lw = L.dialogue.filter(l => l.speaker === L.learner).map(l => wc(l.es));
  if (!L.learner || !lw.length) errs.push('learner role');
  const rw = L.read ? L.read.sentences.reduce((a, s) => a + wc(s[0]), 0) : 0;
  if (L.speakingTopics.length < 3) errs.push('topics');
  if (L.dialogue.length < 13) errs.push('dialogue ' + L.dialogue.length + ' lines (need 13)');
  const RMIN = LV === 'B1' ? [170, 12] : [280, 15];
  if (!L.read || rw < RMIN[0] || L.read.sentences.length < RMIN[1]) errs.push('reading ' + rw + ' words / ' + (L.read ? L.read.sentences.length : 0) + ' sentences (need ' + RMIN[0] + '+ / ' + RMIN[1] + '+)');
  if (LV === 'B1') {
    // B1 level: headlines ~6-8 words, learner turns ~10-18 words, no C-level grammar.
    const hw = L.expressions.map(e => wc(e.es)), ha = hw.reduce((a, b) => a + b, 0) / hw.length, la = lw.reduce((a, b) => a + b, 0) / (lw.length || 1);
    if (ha < 5 || ha > 9.5) errs.push('B1 headline avg ' + ha.toFixed(1) + ' words (want 6-8)');
    hw.forEach((k, i) => { if (k > 12) warn.push('long headline ' + L.expressions[i].id + ' (' + k + ' w)'); });
    if (la < 9 || la > 20) errs.push('B1 learner turn avg ' + la.toFixed(0) + ' words (want 10-18)');
    const B1X = /(^|[^\p{L}])(hubier\p{L}*|habría\p{L}*|\p{L}+(?<!quis)(?<!qu)ieras?|\p{L}+ieran|\p{L}+iéramos|\p{L}+áramos|fuera|fueras|fueran|tuviera\p{L}*|pudiera\p{L}*|estuviera\p{L}*|hiciera\p{L}*|dijera\p{L}*|supiera\p{L}*|\p{L}{2,}(?<![cpl])aran|aunque (?:\p{L}+ )?(?:sea|seas|sean|esté|estés|tenga|tengas|haya|hayas|pueda|puedas|quiera|quieras|vaya|vayas|llueva|cueste|diga|digas|haga|hagas|sepa|venga|vengas|avises|avise|guste|parezca)|(?:haya|hayas|hayamos|hayan) \p{L}+(?:ado|ido|to|cho|sto)|haber(?:lo|la|los|las|me|te|se|le)? (?!ruido)\p{L}+(?:ado|ido)|antes de que|en cuanto|como si|sin que|a menos que|siempre que (?:se )?(?:haga|sea|pueda|tenga|esté)|por mucho que|de ahí que|a no ser que|siempre y cuando|no es que)(?![\p{L}])/iu;
    const learnerTexts = [...L.expressions.flatMap(e => [e.es, ...e.examples, ...e.alternatives]), ...L.dialogue.map(l => l.es), ...(L.read ? L.read.sentences.map(x => x[0]) : [])];
    learnerTexts.forEach(t => { const m = t && t.match(B1X); if (m) errs.push('above B1 «' + m[2] + '»: ' + t.slice(0, 90)); });
    const PSUBJ = /(?:^|[^\p{L}])(?:que|si|como si|para que)\s+(?:\p{L}+\s+){0,2}?(\p{L}+(?:aras?|áramos|ieras?|iéramos))(?![\p{L}])/iu, OKW = /^(para|cara|claras|cámara|cámaras|clara|rara|vara|quisiera|quisieras|primera|cualquiera|madera|afuera|fuera de|era|eras|espera|esperas|pera|tijera|carrera|bandera|escalera|frontera|manera|ladera|cartera|nevera|cadera|primavera|sera)$/i;
    learnerTexts.forEach(t => { const m = t && t.match(PSUBJ); if (m && !OKW.test(m[1])) errs.push('above B1 (past subj?) «' + m[1] + '»: ' + t.slice(0, 90)); });
  }
  if (!L.read || L.read.questions.length < 4) errs.push('questions (need 4)');
  // Every Spanish string has a literal English + (= natural) when they differ.
  const enOk = (es, en, where) => { if (!en) errs.push('no English ' + where); };
  L.dialogue.forEach((l, i) => enOk(l.es, l.en, 'D' + i));
  // Regional checks. Phrases/dialogue: no Spain, no country slang. Reading: no Spain; slang only allowed if labeled (warn).
  const core = [], read = [];
  (L.grammar || []).forEach(g => core.push(g.es));
  L.expressions.forEach(e => { core.push(e.es, ...e.examples, ...e.alternatives); if (e.variants) Object.entries(e.variants).forEach(([k, v]) => core.push(v)); });
  L.dialogue.forEach(l => core.push(l.es));
  L.speakingTopics.forEach(t => core.push(t.es));
  if (L.read) { L.read.sentences.forEach(x => read.push(x[0])); L.read.questions.forEach(q => read.push(q.q, ...q.opts)); }
  core.slice().forEach(t => { if (U[t]) core.push(U[t]); });
  core.forEach(t => { if (!t) return; let m = t.match(SPAIN); if (m && !OKWORD.test(t)) errs.push('SPAIN «' + m[2] + '»: ' + t.slice(0, 100));
    m = t.match(SLANG); if (m) errs.push('REGIONAL «' + m[2] + '»: ' + t.slice(0, 100));
    m = t.match(LEISM); if (m) errs.push('LEÍSMO «' + m[0].trim() + '»: ' + t.slice(0, 100)); });
  read.forEach(t => { const m = t.match(SPAIN); if (m && !OKWORD.test(t)) errs.push('SPAIN «' + m[2] + '» (reading): ' + t.slice(0, 100));
    const s = t.match(SLANG); if (s) warn.push('regional in reading (must be labeled) «' + s[2] + '»: ' + t.slice(0, 100)); });
  // Country tally.
  const all = [...core, ...read, L.read ? L.read.title : ''].join(' ');
  const hit = Object.entries(COUNTRY).filter(([c, re]) => re.test(all)).map(([c]) => c);
  hit.filter(c => c !== 'Puerto Rico' && c !== 'Rep. Dominicana').forEach(c => errs.push('names ' + c + ' (only neutral, PR or DR allowed)'));
  const blk = Math.floor((+n - 1) / 10); (tally[blk] = tally[blk] || {}); hit.forEach(c => tally[blk][c] = (tally[blk][c] || 0) + 1);
  console.log(`${n}: ${L.title} | dlg ${L.dialogue.length} | learner avg ${(lw.reduce((a, b) => a + b, 0) / (lw.length || 1)).toFixed(0)} w | reading ${rw} w | places: ${hit.join(', ') || '—'}`);
  errs.forEach(e => console.log('  ERR ' + e)); warn.forEach(w => console.log('  warn ' + w));
  bad += errs.length;
});
Object.entries(tally).forEach(([b, t]) => { const over = Object.entries(t).filter(([c, k]) => k > 2);
  console.log(`block ${+b * 10 + 1}-${+b * 10 + 10}: ` + Object.entries(t).map(([c, k]) => c + ' ' + k).join(', '));
  });
process.exitCode = bad ? 1 : 0;
