# C1 and C2 plan

## The rule, and how breaking it is prevented
The app's Settings say **Neutral Latin American** or **Caribbean (PR & DR)**, with **tú** or **usted**.
B2 was first written with Spain content, then rebuilt with Mexico-heavy content. Both were wrong. For C1 and C2:

1. **Neutral Spanish in phrases, examples, alternatives and dialogue.** It must be natural and understood from Mexico to Argentina and in the Caribbean.
   - No country slang. Spain: vale, vosotros, coche, móvil, etc. Mexico: ándale, órale, chido, chamarra, güero, cuate, neta, chamba, la bolita, carrilla, no manches, qué onda. Argentina/Uruguay: vos, che, boludo, laburo, pibe. Colombia: parce, chimba, berraco, mamar gallo. Chile: po, cachai, weón, fome, pololo. Cuba: asere, yuma.
   - Pan-regional choices: carro/auto, celular, computadora, apartamento/departamento, jugo, manejar, enojarse, tarea, conversar.
   - A regional word may appear only in a reading, labeled as regional.
2. **Caribbean layer.** When Puerto Ricans or Dominicans really say a phrase differently, the phrase gets a PR/DR form, like the A-level `content/carib.js`. It shows when Settings is Caribbean. Only real, common differences are used, never invented ones.
3. **tú and usted.**
   - Every learner tú line has an usted form, with no leísmo.
   - Topic 110 stays tú-only.
   - The register notes for 101, 102, 107 and 110 carry over, and so do the 102 boss/date labels.
4. **Settings: neutral, or Puerto Rico / Dominican Republic only.**
   - Places stay generic: la ciudad, el barrio, la oficina, la playa.
   - No other country or city is named anywhere: not Spain, not Mexico or anywhere else in Latin America, not US cities.
   - The only named places allowed are in Puerto Rico and the Dominican Republic, which matches the app's Caribbean setting.
5. **The checker blocks violations.** `tools/checklv.js` fails a topic for any of these:
   - Spain words, country slang or vosotros.
   - Common leísmo patterns, or a tú quote in a reading.
   - The wrong size.
   - A headline already used at any level.

   It also fails a topic that names any country or city other than PR or the DR.
6. **No invented facts.** There are no made-up studies or statistics, and general claims are hedged.

## Size and format (same as topic 1 and B2)
- 12 phrases, each with literal English, word by word, a cue, 2 examples, alternatives and usted forms.
- A 13-line dialogue.
- A reading of about 300 words (at least 280, 15+ sentences) with 4 questions.
- 3 speaking topics and a 3-point grammar card.

## What changes by level
- **C1: idiomatic and precise.**
  - Grammar: por más/mucho que + subjunctive; por muy… que; si bien; aun cuando; de + infinitive conditions; como + subjunctive (warning); siempre y cuando; a menos que; venir a / llegar a / dar por + participle / quedar en; discourse markers (ahora bien, con todo, a fin de cuentas, dicho esto, en definitiva); hedging.
  - Learner turns: about 25–45 words.
- **C2: near-native nuance.**
  - Register shifts between formal written and spoken.
  - Fixed expressions: sea como sea, no en vano, huelga decir, cabe señalar.
  - Irony and understatement, pan-Hispanic refranes and idioms, and complex conditionals.
  - Learner turns: about 35–60 words.

## App support
- C1 = LESSONS[2000 + n] (`c1/c1-NNN.js`, ids 2NNN-01…). C2 = LESSONS[3000 + n] (`c2/c2-NNN.js`, ids 3NNN-01…).
- Each lesson page links to the next level: A → B2 → C1 → C2.

## Order of work
1. C1 topics 1–110, published in batches of 10. (DONE v195, Nov 27 2026)
1b. B1 topics 1–110 (user decision Nov 28 2026: B1 was missing for situations, same gap as places). Published in batches of 10. PROGRESS: ALL 1–110 written and checked; 101–110 published in v208 (Nov 30 2026). B1 situations DONE. Register notes, tú-only (4110) and boss/date labels (4102) wired in index.html. Also banned at B1: "no es que" + subj, concessive "pase lo que pase", "fuera" (use afuera). Checker B1X now also flags haya+participle, haber+participle, antes de que, en cuanto, sin que, a menos que.
   - USER RULE (Nov 28 2026): the CEFR (MCER Volumen complementario) is the gold standard for every level (B1, B2, C1, C2).
     Write each level from its descriptors and check it against them; never ask the user to judge the level.
     Descriptors: levels/sources/mcer-b1.md (B1) and levels/sources/mcer-c1-c2.md (B2–C2), from the user's PDF (mcer.txt).
     Word counts and the checker's grammar list are only checks; the CEFR descriptors decide.
   - B1 descriptors each topic must meet: familiar topics of personal interest or daily life (family, hobbies, work,
     travel, current events); expresses and responds to feelings; asks for/offers favors; exchanges and checks simple
     factual information; asks about habits, past activities, plans; narrates experiences and unpredictable events with
     feelings and reactions; describes hopes and ambitions; gives brief reasons for opinions, plans and actions; expresses
     agreement/disagreement politely; makes suggestions and responds to them; deals with less routine problems (returns,
     complaints). In every dialogue the learner also checks understanding: repeats part of what was said or asks for
     repetition (Conversación / Colaborar B1). Language: simple, frequent patterns in predictable situations; most frequent
     connectors linking simple sentences in a linear sequence (Coherencia B1); vocabulary of everyday topics with some
     circumlocution. Reading: simple factual texts on familiar topics, plus personal emails / social posts describing an
     event or experience (Comprensión de lectura B1); vary the genre across topics.
   - Files b1/b1-NNN.js, B1(n, {...}) = LESSONS[4000 + n], same format as C1: 12 phrases, 13-line dialogue, reading, 4 questions, 3 speaking tasks.
   - Level: headlines ~6–8 words (base ~4, B2 ~10); learner turns ~10–18 words; reading 170+ words / 12+ sentences, plain style.
   - B1 grammar: short connected sentences (porque, pero, cuando, entonces, si + present); preterite vs imperfect; ir a / future;
     quisiera / podría / me gustaría; present perfect; simple subjunctive only after quiero que / necesito que / para que / espero que / ojalá + present.
     No past subjunctive (except quisiera), no perfect subjunctive (haya + participle) or perfect infinitive (haber + participle), no conditional perfect, no aunque + subjunctive, no C-level connectors or idioms. Present subjunctive after feelings (me alegra que, perdona que, no puedo creer que) and cuando (future) is fine.
   - One small, real problem per topic. Checker: node tools/checklv.js B1 [n] (B1 rules: headline/turn length, above-B1 grammar).
2. B2 review with the same checker (USER ORDER Nov 30: B2 review BEFORE C2 topics):
   - Remove every named country or city other than PR and the DR, plus all regional slang.
   - Add PR/DR forms.
3. C2 topics 1–110, published in batches of 10 — LAST of everything (user, Nov 30: after the B2 review, the Nov 30 notes and the Mexico headwords).
   PROGRESS (Dec 1 2026): c2-001…110 written, checked and PUBLISHED (v222). C2 complete. Grammar note on «le» without to/for added (v223). Routine per lesson: check C1 version for contrast
   (no repeated headlines), check planned headlines with scratchpad hchk.js, write c2/c2-NNN.js (C2() format, learner turns 35–60 w,
   reading ≥280 w/15 sent., C2 markers: register shift, huelga decir/cabe señalar/no en vano/sea como sea, irony/understatement,
   refranes, complex conditionals incl. de + perfect infinitive and ni que + plusc. subj.), node tools/checklv.js C2 N.
   After each 10: lvtags.py, tlv (OFF=3000), tall.js, backup, publish index.html + bundle/c2.js. 3102 boss/date labels + 3110 tú-only
   already in index.html (TU_ONLY 3110 yes; add BOSS_OK/DATE_ONLY 3102-xx when 102 is written).

## B2 review (after B1 situations are complete, BEFORE C2 — user order Nov 30) — user requirement
DONE v209 (Dec 1 2026):
- Regional: removed Mexico City places (Polanco, La Roma, Reforma, Coyoacán, Taxqueña, Eje Central, Ernesto Pugibet, Mercado de San Juan, UNAM),
  other Mexican places (Cholula, Popo, Morelia, Vallarta, Mérida), Colombia (Antioquia/paisas, Chapinero, Getsemaní, Barranquilla carnival reading → Dominican Carnival),
  Peru (Miraflores, Camino Inca → Pico Duarte, Puerto Maldonado), US (Chula Vista, Chicano Park, Harvard/Kansas/Pensilvania studies → "un estudio universitario"),
  non-Latin countries (Japón, Finlandia reading → "un pequeño país nórdico", Islandia, Reino Unido, Australia, Tokio, Ámsterdam, Asia), Mendoza harvest → generic.
  Mexico-only words: plática, mole, tortillas, totopos, sin pena, tequila, colonia, mijo, camiones; colegio → escuela; Colombian/Chilean peso amounts → dollars (PR) / DR pesos.
  Checker (checklv.js) now blocks all of these.
- Preterite: 132 present-perfect uses reviewed; only 2 were finished moments (lo dijiste mejor; dijiste «salvo que…»), fixed. The rest are experiences/ongoing (correct).
- PR/DR c forms added: 1006-12, 1021-07 (tú before verb), 1030-10, 1064-10 (guagua), 1102-01 (tapón).
- Learner names: Laura/Ellen→Riley, Kim→Robin, Chris→Alex, Jamie→Jordan, Taylor→Sam (B2), Laura→Riley (C1 ×12);
  feminine base text on learner lines made masculine + fem variants (B2 2, 9, 60, 68, 77, 83, 90, 98, 109; C1 25, 34, 41, 50, 58).
- CEFR level: B2 averages 24-word turns (B1 10–18, C1 33), with imperfect subjunctive, conditionals and B2 connectors throughout.
  104 (Hosting) was B1-formulaic → rebuilt around a real problem with B2 grammar (no hacía falta que + imp. subj., si lo hubiera sabido…, en cuanto + subj.).
- B2 101–110 are in the bundle and live.
1. Verify every B2 topic is actually at B2 level against the CEFR B2 descriptors (levels/sources/mcer-c1-c2.md + Companion Volume B2 scales): not A2/B1 frames, not C1. Rebuild topics that fall short.
2. Remove Mexico and all non-PR/DR places and regional slang (checklv B2).
3. Add PR/DR Caribbean `c` forms.
4. Fix preterite/present-perfect issues; publish B2 101–110.

## Publishing (since v198, Nov 30 2026): bundles
- The artifact allows at most 511 files per version, so level lessons and level places are published as bundles:
  bundle/b1.js, b2.js, c1.js, c2.js (lessons) and bundle/lp-b1.js … lp-c2.js (places). Source files stay in b1/, b2/, c1/, c2/, lp/
  (checkers and tools read them). `python3 tools/lvtags.py` rebuilds the bundles and the managed blocks in index.html
  (<!-- B1 -->, <!-- B2 -->, <!-- C1 -->, <!-- C2 -->, <!-- LP -->), with ?v=hash cache-busting.
- Publish = index.html + only the bundle(s) that changed (e.g. {"bundle/b1.js": "bundle/b1.js"}). Never publish b1/…, c1/… files individually.
