/* Compact loader for B2 levels. B2(n, d) builds LESSONS[1000 + n]'s source in CONTENT.b2[n].
   d.p phrases: [es, enLiteral(= natural), parts, function, cue, [[exEs, exEn, exUsted?, exFem?, exUstedFem?], ...], [[altEs, altEn, note, altUsted?, altFem?, altUstedFem?]], [headlineUsted, partsUsted]?, {fem?, usted_fem?}]
   d.d dialogue: [speaker, es, en, usted?, fem?, ustedFem?] · places d.h heard: [es, en, fem?]
   fem fields = the same line said by (or, for NPC lines, about) a female learner; stored in C.fem keyed by the masculine text. · d.r reading {t, s, x: [[es, en]], q: [[q, en, opts, answerIndex]]} · d.t topics [[es, en]] · d.g grammar [[h, es, en]] */
window.CONTENT = window.CONTENT || {};
window.CONTENT.b2 = window.CONTENT.b2 || {};
/* Same format for C1 (LESSONS[2000 + n], CONTENT.c1) and C2 (LESSONS[3000 + n], CONTENT.c2).
   The 9th phrase field may also carry c: {both|pr|dr, en, note}: the PR/DR form shown in the Caribbean setting. */
window.LV_OFF = { B1: 4000, B2: 1000, C1: 2000, C2: 3000 };
window.LV = function (cefr, n, d) {
  const C = window.CONTENT, U = (C.usted = C.usted || {}), F = (C.fem = C.fem || {}), UP = (C.ustedParts = C.ustedParts || {}), CB = (C.carib = C.carib || {});
  const off = window.LV_OFF[cefr], store = (C[cefr.toLowerCase()] = C[cefr.toLowerCase()] || {});
  const id = i => (off + n) + "-" + String(i + 1).padStart(2, "0");
  const L = { situation: off + n, base: n, cefr, learner: d.learner, title: d.title + " · " + cefr, steps: ["a"], mixTask: d.mix,
    grammar: d.g.map(([h, es, en]) => ({ h, es, en })), expressions: [], dialogue: [], speakingTopics: (d.t || []).map(([es, en]) => ({ es, en })) };
  d.p.forEach((p, i) => {
    const [es, en, parts, fn, cue, exs, alts, us, fem] = p;
    const e = { id: id(i), situation: off + n, level: "core", tier: "A", register: "neutral", related: [], es, en, parts, function: fn, cue,
      examples: exs.map(x => x[0]), exEn: exs.map(x => x[1]), alternatives: (alts || []).map(a => a[0]), altInfo: {} };
    (alts || []).forEach(a => { e.altInfo[a[0]] = { en: a[1], note: a[2] || "" }; if (a[3]) U[a[0]] = a[3]; if (a[4]) F[a[0]] = a[4]; if (a[5] && a[3]) F[a[3]] = a[5]; });
    exs.forEach(x => { if (x[2]) U[x[0]] = x[2]; if (x[3]) F[x[0]] = x[3]; if (x[4] && x[2]) F[x[2]] = x[4]; });
    if (us) { e.variants = { usted: us[0] }; if (us[1]) UP[e.id] = us[1]; }
    if (fem) { const { to, c, ...fv } = fem; if (Object.keys(fv).length) e.variants = Object.assign(e.variants || {}, fv); if (to) e.femTo = to; if (c) CB[e.id] = Object.assign({ note: "" }, c); }
    L.expressions.push(e);
  });
  d.d.forEach(([speaker, es, en, u, fe, ufe]) => { L.dialogue.push({ speaker, es, en }); if (u) U[es] = u; if (fe) F[es] = fe; if (ufe && u) F[u] = ufe; });
  if (d.r) L.read = { title: d.r.t, intro: d.r.i || "Same topic, longer: listen first without the text, then read along.", speaker: d.r.s || "", sentences: d.r.x, questions: (d.r.q || []).map(([q, en, opts, a]) => ({ q, en, opts, a })) };
  store[n] = L;
};
window.B1 = (n, d) => window.LV("B1", n, d);
window.B2 = (n, d) => window.LV("B2", n, d);
window.C1 = (n, d) => window.LV("C1", n, d);
window.C2 = (n, d) => window.LV("C2", n, d);
/* Level places: PL("B2", n, d) builds CONTENT.places[LV_OFF.B2 + n], the B2 version of place n.
   d: { title, learner, p: phrases (same format as above), h: [[es, en]] what you'll hear, w: [[es, en, note?]] key words,
        d: dialogue [speaker, es, en, usted?] }. Same sizes as the base places: 15 phrases, 8 heard, 10 words, 14 lines. */
window.PL = function (cefr, n, d) {
  const C = window.CONTENT, U = (C.usted = C.usted || {}), F = (C.fem = C.fem || {}), UP = (C.ustedParts = C.ustedParts || {}), CB = (C.carib = C.carib || {});
  const off = window.LV_OFF[cefr], key = off + n, base = (C.places || {})[n];
  const P = { title: (d.title || (base ? base.title : "Place " + n)) + " · " + cefr, base: n, cefr, learner: d.learner, expressions: [],
    hear: (d.h || []).map(([es, en, fe]) => { if (fe) F[es] = fe; return { es, en }; }), words: (d.w || []).map(([es, en, regional]) => (regional ? { es, en, regional } : { es, en })), dialogue: [] };
  d.p.forEach((p, i) => {
    const [es, en, parts, fn, cue, exs, alts, us, fem] = p;
    const e = { id: "P" + key + "-" + String(i + 1).padStart(2, "0"), place: key, level: "core", tier: "A", register: "neutral", related: [], es, en, parts, function: fn, cue,
      examples: exs.map(x => x[0]), exEn: exs.map(x => x[1]), alternatives: (alts || []).map(a => a[0]), altInfo: {}, variants: {} };
    (alts || []).forEach(a => { e.altInfo[a[0]] = { en: a[1], note: a[2] || "" }; if (a[3]) U[a[0]] = a[3]; if (a[4]) F[a[0]] = a[4]; if (a[5] && a[3]) F[a[3]] = a[5]; });
    exs.forEach(x => { if (x[2]) U[x[0]] = x[2]; if (x[3]) F[x[0]] = x[3]; if (x[4] && x[2]) F[x[2]] = x[4]; });
    if (us) { e.variants.usted = us[0]; if (us[1]) UP[e.id] = us[1]; }
    if (fem) { const { to, c, ...fv } = fem; Object.assign(e.variants, fv); if (to) e.femTo = to; if (c) CB[e.id] = Object.assign({ note: "" }, c); }
    P.expressions.push(e);
  });
  d.d.forEach(([speaker, es, en, u, fe, ufe]) => { P.dialogue.push({ speaker, es, en }); if (u) U[es] = u; if (fe) F[es] = fe; if (ufe && u) F[u] = ufe; });
  C.places = C.places || {}; C.places[key] = P;
};
