# Phase 1 · B2

## What's measured (v90 content, all 16,179 Spanish lines)
- About 3,390 distinct words in total.
  - Of the 1,000 most frequent Spanish words, 82% are covered.
  - Of the next band (ranks 1,000–2,000), 58% are covered.
  - Of ranks 2,000–3,000, 42% are covered.
- 1,448 words appear in only one lesson or place.
- Zero uses of any of these: sin embargo, a pesar de, por lo tanto, durante, a través de, de hecho, no obstante, lo cual, cuyo, the ser-passive, or the -se subjunctive.
- Dialogue lines average 9 words (max 25). A whole lesson's dialogue averages about 108 words.

## B2 targets
- Vocabulary: `b2-vocab-targets.tsv` holds 1,337 words from the top-3,200 frequency band.
  - 922 never appear in the app; 415 appear in only one place.
  - Each topic's B2 level takes about 12 of them, picked by hand to fit the topic.
  - Each word must come back in later levels.
- Grammar, spread across the topics:
  1. Connectors: sin embargo, no obstante, de hecho, por lo tanto, debido a, a través de, a pesar de, en cambio, mientras que, es más, de ahí que.
  2. Relatives: donde, lo que, el/la que, lo cual, cuyo, preposition + relative (a quien, con las que), relative + subjunctive (busco a alguien que sepa).
  3. Subjunctive triggers: aunque + subjunctive/indicative; cuando, en cuanto, hasta que + subjunctive; para que, antes de que, en caso de que, a no ser que, con tal de que; no creo que; no es que... sino que.
  4. Imperfect subjunctive used freely: si-clauses, sequence of tenses (me pidió que viniera), como si.
  5. Pluperfect subjunctive and conditional perfect; mixed conditionals.
  6. Passive with ser, passive/impersonal se, estar + participle.
  7. Reported speech with backshift (dijo que vendría, me pidió que esperara).
  8. Periphrases: llevar + gerund, acabar de, volver a, dejar de, ponerse a, estar a punto de, ir/venir/andar + gerund.
  9. Future and conditional of probability (estará en casa, serían las tres).
  10. Ser/estar meaning changes; por/para nuances.

## B2 level format (one per topic, stored in b2/b2-NNN.js, loaded as LESSONS[1000 + n])
- Grammar card: the topic's 2–3 grammar targets.
- 12 phrases, each with literal English, word by word, a cue, 2 examples, alternatives and usted forms.
- Size matches topic 1 (checked by `tools/checkb2.js`):
  - Dialogue: 13 lines.
  - Listen & read: about 300 words (at least 280, 15+ sentences), sentence by sentence with literal English.
  - 4 comprehension questions.
- Say, Rehearse, Talk (Claude asks for 3–5 sentence answers and gives feedback on range), Retell.

## Rules for B2, C1 and C2
1. Latin American Spanish only:
   - ustedes, never vosotros (also for commands to a group: pasen, siéntense).
   - No leísmo: lo/la for "you" as an object in usted (conocerlo, la paso a buscar → paso por usted).
   - Latin American words: carro/auto, celular, departamento, jugo, tarea, enojarse, platicar, manejar, estacionar, cancha, penal, fuera de lugar.
   - Preterite, not present perfect, for finished events (me encantó, fue, ya te lo dije).
   - No Spain slang (vale, venga, tío, guay, liado, morro, vaya tela, pillar, quedar for "meet", apetecer, enrollarse, tripa).
   - Settings, names, food and readings from Latin America or US Latino communities, never Spain.
2. Every Spanish line has a literal English translation in Spanish word order, then natural English in "(= …)".
3. Usted:
   - Every learner tú line has an usted version, so the Usted setting is consistent everywhere.
   - The register notes (`REG_NOTES`, for 101, 102, 107, 110) apply to the B2 lessons too (1101, 1102, 1107, 1110).
   - 1102 phrases are marked in `BOSS_OK` / `DATE_ONLY`.
   - Topic 110 (kids) is tú-only (`TU_ONLY`).
4. Listener gender: when a phrase changes for a female listener, add `{fem, usted_fem, to:1}`. The app shows "To a woman: …". Use `to:2` ("About a woman: …") when it's about a third person.
5. Readings: no invented studies or statistics. Use only facts that can be stated with confidence, and hedge general claims ("en muchos países").
6. Check headlines against `levels/existing-heads.txt` and the other B2 files before using them.

## Status
- All 110 topics have a B2 level (first published v102).
- Rebuilt to the full size and the Latin American rules above: topics 2–110 (v103–v113).
