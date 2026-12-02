# Exact-English pass

User's rule (Nov 21): "the phrases you are teaching should make the definition in English. not be close to. they should be EXACT. you can give flavors or variations but the speaker should understand the differences among the phrases. look at the WHOLE ENTIRE APP."

Method
- `node tools/dumpunit.js 6 7 8` shows everything in a unit (phrases, alternatives +? / related -?, examples, PR/DR line c, dialogue D, hear H, words W).
- Write English into exact-src/*.txt (format in buildexact.js header + s001-010.txt). `+` accepted alternative, `-` related/different (shown, not accepted), `x` drop an old combined alt, `es` change main Spanish (then restate `vusted`/`vfem`), `c`/`cpr`/`cdr` PR/DR English, D/H/W lines (W: "english | regional").
- `node tools/buildexact.js` → content/exact.js + coverage check (must say ALL COVERED).
- English: exact meaning, same tense/person; idioms = natural English + (literally: ...).
- Publish every ~10 units with files {"content/exact.js": ...} (index.html already loads it), refresh backup zip.

Done units: ALL 1-110 + P1-P56 (published v57).
After-units pass done (v58): freeze kit English + usted alt info, STORY_Q English + template English (tplEn), Retell starter and phone hint English. Journeys and Retell prompts are English-only instructions.

## Word-for-word pass (v2), started Nov 22
User wants English that follows the Spanish words ("llegar" = arrive, not "get here"), natural English in "(= ...)" when needed, and a word breakdown line "p = a = b · c = d". Keep screen amount same. NO daily caps, mixing, or personal sentences.
Write v2 blocks in exact-src/w*.txt as "## N v2"; run python3 tools/stripold.py then node tools/buildexact.js. Dump with node tools/dumpx.js N.
v2 done: ALL; v78 = se/hacer/get mirror pass + clitic both positions

## Pass 3 (strict mirror re-check, started after v78)
User: "En qué ventanilla" = IN what window, not AT. Be thorough. Every line must mirror: en=in/on, a=to/at, de=of/from, por/para=for/by, con=with; idioms literal + (= natural); examples/dialogue reuse the main phrase's mirror (Mucho gusto = Much pleasure, me encanta = it enchants me, me gusta = it pleases me, se + verb = one + verb / verb + itself).
Tools: tools/show.py, tools/apply.py (run from scratchpad with rows.json). Units done: 1-110, P1-P56 (all places done); next: p-line sweep

## Pass 3 complete (v83)
- All lessons 1-110 and places P1-P56: every main phrase, alt, example, dialogue, hear line re-mirrored.
- Global sweeps: antes de/después de -> before of/after of; Perdón -> Pardon; en casa -> in house; de noche -> of night; en línea -> in line; acabar de -> finish of (= just); los + day -> the + days; a las N -> at the N; Buenos días/Buenas tardes -> Good days/Good afternoons.
- Word-by-word (p) chunks: tools/pcheck.py verifies every chunk gloss appears, in order, inside its phrase's English. 861 mismatches fixed -> 0.

## Pass 4: word SENSE (v84)
Rule: keep the Spanish structure, but each word gets its correct meaning in context.
- tardar = take (time): ¿Cuánto tarda...? = How long does... take (to...)?
- cuánto with dura/tarda/de cuánto/hace cuánto (time) = how long
- salir: depart = leave; oven/stain/steam = come out; go out only for going out
- quedar: fit = fits; location = is located; result = turned out/ended up; remain = remains; agree/meet = agree/meet; suits = suits; ya quedó = it's done
- pasar: invitation = come in; go to a window = go to; enter = go in; customs = go through; garbage = come by; pasar por alguien = come by for; spend (night, Christmas)
- llevar + time = have been; wear = wear; take/bring someone or something; ingredients = have; led
- sacar: get (license, appointment, grade, idea), draw (blood, lesson, card), make (key copy), take (photo)
- verse (appearance) = look; por aquí = around here; subir furniture = bring up; tocar el timbre = ring; echar (lime) = put on

## Pass 5 (v85): LITERAL ONLY — Pass 4 reverted
Rule from the user: LITERAL translation of every word. Natural English goes only in "(= ...)". Never replace a literal word with a "natural sense".
- Pass 4 sense changes reverted (quedar = stay, llevar = carry, pasar = pass, salir = go out, sacar = take out, verse = see oneself, por aquí = for here, tocar = touch, echar = throw, subir = raise).
- cuánto tarda = "How much does... take (in arriving)? (= How long...)"
- al = "to the" everywhere: al morder = "to the bite", al principio = "to the beginning", al final = "to the end", al lado = "to the side", personal "al cliente" = "to the client".
- en el fondo = "in the bottom"; al fondo = "to the bottom".

## Pass 6 — literal word order (v86)
Every line of lessons 1–110 and places P1–P56 re-read for literal translation in Spanish word order.
Rules applied throughout:
- Adjective after noun as in Spanish ("a room double", "the system educational", "a noise strange").
- Verb–subject order kept ("It broke itself on me the screen", "How works the machine?", "Is occupied this table?", "Passed already the bus?").
- se me + verb = "it ... itself on me" ("It went itself on me the bus", "It forgot itself on me the key").
- Personal a = "to" ("I look for to someone", "call to the police", "I knew to your dad").
- a = "to" (al = "to the"); clock times stay "at the ...". por = "for/by"; hasta = "until"; de = "of".
- Double negatives kept ("I don't have nothing", "There isn't nothing like...").
- Claro = "Clear", Bueno = "Good", Oye/Oiga = "Hear", En serio = "In serious", de verdad = "of truth", muchísimo = "very, very much".
- Subjunctive kept ("that speak", "that nobody know", "although it sound").
- falta = "it lacks" ("It lacks me a document", "It lacks a box").
Batches: scratchpad L52.tsv … L108/L109.tsv, LP1 … LP55.tsv; chunk fixes via t2.tsv each batch.
pcheck: 0 mismatches. Tests tall, tfix, tfeat, tcarib, tpath, tjourney, tperm, trh2: all pass.

## Pass 7 — hay que = one must (v87)
All 327 lines with hay que / no hay que / había que / hubo que / habrá que / habría que changed from "it is necessary to" to "one must / must one? / one must not / one had to / one will have to / one would have to". Glosses updated. Lines whose Spanish says "necesario" kept "necessary".

## Usted consistency (v89)
- When Settings is set to Usted, every line in every lesson uses usted: dialogue, examples, alternatives, related phrases, headlines, and the word-by-word breakdowns.
  - Source files: `usted-src/b*.tsv` (by candidate id), `usted-src/x*.tsv` (literal tú→usted pairs) and `usted-src/parts.json` (word-by-word breakdowns).
  - Build: `python3 tools/buildusted.py` writes `content/usted.js`.
- Lessons stay in tú in the source files. The app swaps in usted at render time (`applyFormality`).
- Kept as is on purpose:
  - The fixed proverb "Dime con quién andas y te diré quién eres".
  - "No me hables de usted".
  - The app's own practice-topic instructions to the learner.

## Register notes (v90)
- Lesson 110 always uses tú with the child, even when Usted is selected (`TU_ONLY`). In Usted mode a note gives the usted lines for the child's parent.
- In Usted mode, lessons 101, 102 and 107 show a note on who uses usted this way (`REG_NOTES`).
- Each lesson 102 phrase is marked "Also fine with a boss or client" (`BOSS_OK`) or "Only for a date" (`DATE_ONLY`).

## B2 level, topics 1–110 (v96–v102)
- Every topic now has a B2 level: `b2/b2-002.js` … `b2/b2-110.js` (compact `B2(n, d)` format, loader `b2/b2-lib.js`); topic 1 uses the older format in `b2/b2-001.js`.
- Each B2 level: grammar card (3 points), 12 new phrases (literal English, word by word, cue, 2 examples, alternatives, usted forms), a 13-line dialogue, a reading of about 300 words (at least 280, 15+ sentences) with 4 questions, and 3 speaking topics. This is the same size as topic 1.
- `tools/checkb2.js` checks: 12 phrases, completeness, usted coverage, no repeats of existing app phrases (`levels/existing-heads.txt`) or of other B2 headlines, no tú in readings, reading length.
- Topic 110 (kids): the B2 level is tú-only too (`TU_ONLY = { 110: 1, 1110: 1 }`).
- The Usted register notes for 101, 102, 107 and 110 (`REG_NOTES`) also show on the B2 lessons (1101, 1102, 1107, 1110). The 1102 phrases are marked in `BOSS_OK` / `DATE_ONLY`.

## B2 rebuild: Latin American Spanish and full size (v103–v113)
- All B2 topics rebuilt to the size of topic 1 (13-line dialogue, ~300-word reading, 4 questions).
- Latin American Spanish only: ustedes (no vosotros), no leísmo, Latin American vocabulary, preterite for finished events, no Spain slang, settings in Latin America or US Latino communities.
- Listener gender: phrases that change for a female listener carry `{fem, usted_fem, to:1}` and show "To a woman: …" (`to:2` = "About a woman: …").
- The full rule list is in `levels/b2-plan.md`. These rules also apply to C1 and C2.
