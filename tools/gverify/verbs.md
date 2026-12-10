# Verb rules: verification log

Port of the chips perfect, cond, fut-prob, cmd, imp-pret, periph and hace to the PCIC-based tagger (tools/gverb.py).
Every use is tied to a PCIC item (REFS in gverb.py). A chip is shown only when spaCy and Stanza agree on the
verb (lemma, mood, tense) and verbecc has the form. Samples of every kind were read; fixes made after reading:

- verbecc's haber table lacks «ha»: half the present perfects were missed. Patched in gcore.
- «Me hubiera gustado»: hubiera with no subjunctive trigger = conditional use (PCIC C2 «Si me hubieses llamado, hubiera ido»).
- Future of probability: dropped questions about the future (another future verb in the line, time words, «predecir»),
  questions with poder, «no sé si…» (PCIC example is «No sé quién escribirá mejor»).
- «Será …, pero»: not after a question word, si or que («no sé cómo será, pero…»).
- Conditional after a past verb of saying: que / si must follow the verb directly («algo que me gustaría» is a relative);
  parecer removed from the verbs of saying/thinking.
- deber / poder in the conditional: poder only = suggestion with tú; deber wording covers advice and expectation.
- Commands: «siéntese» (reflexive se cannot go with tú), «pase lo que pase», «valga la redundancia», «mira que…» excluded.
- Imperfect: «iba a + inf» after a past verb of saying = future from the past (PCIC B2 «Le dije que iba a venir»);
  conato only when a preterite follows; polite «quería» only with no other past verb in the sentence, not negated,
  not «me quería morir»; «antes de» is not a habit marker.
- Periphrases: «echar a perder / correr» are set phrases (PCIC C2); «venir a» only finite + ser/costar/decir…
  (approximation), not movement; «hay de» is not haber de; «ir caminando» is not gradual; non-finite «ir a» is
  movement; causative «me pusiste a pensar» is not ponerse a; «debe ser / estar / haber» (guess or obligation) gets no chip.
- hace: «hace … que» + imperfect gets no chip; «hace … que» + past = ago (PCIC B1 «Hace media hora que se fue»).

Left without a chip (review lists): imperfect not classifiable 1,052; deber + ser/estar 26; «no te hubiera molestado» 10.

Notes rewritten in index.html with PCIC examples; removed non-PCIC items (terminar de; llevar + time without a gerund).

# ser / estar (tools/gse.py) and por / para (tools/gpp.py)

Only the PCIC 12.1 copulative uses and the PCIC-listed por / para uses get chips; each template cites its item (REFS).
Fixes after reading samples: Stanza makes ser + preposition the root, so ser de / por / para / en are matched by
pattern; «estar en su lugar», «está en su casa» (welcome), «a medio camino», «no es por nada», «aunque sea por las
noches», «es para tirarse de los pelos», «es conocida por», «ya no estamos para…» excluded; ser + participle only
with an agent (por …). por / para: «por ciento» = per; agent only after a participle that is not a feeling
(«preocupado por»); «Para mí, …» only when an opinion follows; «para el próximo inquilino» is not a time.
Notes rewritten from the PCIC; meaning-change adjectives limited to the PCIC's listo, verde.

# personal a, lo, relatives, preposition + infinitive, comparisons, impersonal se, article (tools/gmisc.py)

PCIC items only (REFS in gmisc.py). Fixes after reading samples: «lo único / máximo / mínimo que» are not «how»
(lo + adj + que); «no me queda más remedio que», «más fácil de lo que» are not «más … que»; «es mejor que + clause»
and «gente mayor que vive…» are not comparatives; «tan amable de» is not «tan … como»; «de quien lo llenó» has no
antecedent; impersonal se limited to se + modal + infinitive or a listed transitive verb, not commands («no se
crea») or change-of-state verbs («se acaba el mundo», «se tuercen»).
Dropped (no PCIC basis): the verb + se note (cansar / cansarse; meaning-change list) and its chips;
pets with personal a; «sin + infinitive» kept only under PCIC B2 «sin tú querer»; article chips reduced to the three
PCIC rules (gustar + article, hay without el / la, body parts).

# Subjunctive lines with no chip (review list subj-unresolved / subj-disagree)

Grouped the 1,536 unresolved lines by the words before «que» and checked each frequent group against the PCIC.
Added only what the PCIC lists: «Perdón / Perdona que te interrumpa» (Func B2 6.21), «Me tiene preocupado que»
(Func C2 3.18), «el hecho de que» (Func C1 2.7), «No pretenderás que…» (Func C2 1.4), «No estoy segura de que venga»
(Func B1 2.14; the tables listed only the masculine «seguro»). 1,398 remain without a chip because their trigger
is not in the PCIC (e.g. «me cuesta creer que», «mi consejo es que», «con que + subj.», «imaginemos que»,
«no dudo de que» — PCIC B1 gives «No dudo que hace…» with the indicative). The 358 lines where spaCy and Stanza
disagree on the mood also stay without a chip.

## Subjunctive: parser disagreements (358 lines), settled by reading

Every line where spaCy, Stanza and the verbecc tables did not agree on the subjunctive was read in context.
Decisions are in `tools/gverify/subj_disagree.json` and used by r_subj and r_cmd.

- 151 lines are real subjunctives and now go through the PCIC trigger logic
  (e.g. «para que no se encoja», «exijo que me reubiquen», «los que vengan», «antes de que me arrepienta»).
  Those without a PCIC trigger («depende de qué se priorice», «Me pone muy feliz que vengan») go to subj-unresolved and get no chip.
- Negative commands («No me malinterprete», «no te creas», «no se atreva») get the PCIC B1 9.3 negative-imperative chip.
- 207 lines are not subjunctives and get no subjunctive chip:
  - affirmative usted imperatives with pronouns attached («dígame», «Cuídese», «tómese»)
  - indicatives («Seguro que no se arrepiente», «reinicié», «eres»)
  - nouns or pronouns («solares», «tuyo»)
  - archaic «¡Habrase visto!»
- Excluded: «Y que le duela todo…» is an indignant exclamation, not a PCIC wish use.
