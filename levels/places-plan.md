# Places at B2 / C1 / C2 — build plan (user order, Nov 2026)

Order of work (user): 1) Places B2, C1, C2 for all 56 places. 2) Clean up earlier mistakes (Mexico and other
non-PR/DR content in B2 situations; country notes in base-place "Key words"). 3) Journeys per level (DONE Nov 27: level picker Core–C2 on Journeys; each scene uses that level's place/lesson, falling back to the nearest lower level; per-level goal + twist for all 47 scenes in content/journeys-lv.js; per-level guide in Claude's prompt; progress kept per level).
4) Back to situations (C1 60–110, C2 1–110, B2 level review).

Sizes = base places: 15 phrases, 8 "what you'll hear", 10 key words, 14-line dialogue. Files lp/<lv>-pNN.js, PL(cefr, n, d).
Language: neutral Latin American Spanish; tú base + usted variant on every learner line (app setting);
PR/DR forms only in the Caribbean layer (c) or as PR/DR word notes; no Spain, no other countries, no country slang.
Every Spanish string: literal English in Spanish word order, then (= natural English). Checker: node tools/checklp.js B2 [n].

CEFR "Obtaining goods and services" (Companion Volume, levels/sources):
- B2: explains a problem that has arisen and makes it clear the provider/customer must make a concession; states
  requirements and asks detailed questions about more complex services (e.g. rental contracts); asks for an explanation
  of the difference between two or more products serving the same purpose, with follow-up questions; copes with most
  transactions while travelling or dealing with authorities. => B2 places: a real complication, comparing options,
  conditions, detailed questions, pushing for a concession.
- C1: negotiates complex or sensitive transactions; negotiates a solution to a dispute (an unfair fine, financial
  responsibility for damage in an apartment, blame in an accident); argues a case for compensation with persuasive
  language and states clearly the limits of any concession. => C1 places: disputes over responsibility, compensation,
  formal complaints, limits of concessions, persuasive and diplomatic register.
- C2: no descriptor for this scale ("see C1"); apply general C2 interaction: idiomatic and colloquial command, awareness
  of connotation, fine nuance through modification devices, reformulation so smooth the other barely notices,
  sensitive issues handled diplomatically. => C2 places: the same delicate transactions handled with nuance,
  understatement, irony, shifting register, reading what staff imply, smoothing a tense exchange.

## B1 places (user decision, Nov 26 2026): build B1 for all 56 places FIRST, then continue B2/C1/C2 (P12–41, 46–53, 55, 56)
Why: measured gap. Core place phrases avg ~4 words (fixed survival lines = CEFR A2 "simple everyday transactions"),
B2 ~10 words with subordinate clauses. B1 is the missing step. Turn length: keep current place lengths (user decision);
the C-plan's 25–45 / 35–60 word turns apply to lessons, not places.
- Files lp/b1-pNN.js, PL("B1", n, d), keys 4000+n (offset 4000 so +n % 1000 is the base number). Same sizes 15/8/10/14.
- CEFR B1 "Obtaining goods and services" (Companion Volume): deals with most transactions while travelling or with
  authorities; copes with less routine situations in shops, post offices, banks (e.g. returning an unsatisfactory
  purchase); can make a complaint; can find out and pass on straightforward factual information.
- B1 language: short connected sentences (porque, pero, cuando, entonces, si + present); preterite vs imperfect;
  ir a / future; polite quisiera / podría / me gustaría; simple subjunctive only after quiero que / necesito que /
  para que. No past subjunctive, no aunque + subjunctive, no long concessive or C-level idioms.
- Target: phrases ~6–8 words (Core 4, B2 10); learner dialogue turns ~10–18 words.
- One small, real problem per place (not a dispute over responsibility — that is C1).

## Gender setting (user decision, Nov 27 2026): "Yes, after places" — DONE Nov 27 2026
- Settings > Speaker gender now drives ALL learner Spanish in lessons and places: headlines, examples, alternatives,
  dialogue, and staff lines that address the learner ("Tranquilo, …", "¿Estás seguro?", "Bienvenido"). Base = masculine.
- Format (b2/b2-lib.js, both loaders): example [ex, en, usted, fem, ustedFem] · alt [alt, en, note, altUsted, altFem, altUstedFem]
  · dialogue [who, es, en, usted, fem, ustedFem] · heard [es, en, fem] · headline {fem, usted_fem}. Use "" to skip a slot.
  Stored in C.fem keyed by the masculine tú or usted text; index.html applyFormality() applies formality + gender to lessons AND places.
- Fixed at the same time: place examples, alternatives and dialogue were not switching to usted at all (only headlines did).
- The 21 "Laura" places now use learner Robin with masculine base + feminine variants.
- tools/checklp.js errors on any learner line with a speaker-gendered form (estoy tranquilo, soy el primero, yo mismo, …)
  that has no feminine form, on headline fem without usted_fem, and on learner «Laura»; it warns on staff lines that may address the learner.
- New files: never use learner «Laura» (gender pass pending); use neutral names.
