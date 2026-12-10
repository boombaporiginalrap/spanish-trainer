"""The rulebook: every grammar point the tagger may attach to a line, taken from the
Plan Curricular del Instituto Cervantes (PCIC), Niveles de referencia para el español.
  Gramática inventario A1-A2 / B1-B2 / C1-C2   -> 'Gram x.y.z'
  Funciones inventario                          -> 'Func x.y'
  Nociones generales inventario                 -> 'Noc x.y'
Source pages: https://cvc.cervantes.es/ensenanza/biblioteca_ele/plan_curricular/niveles/
(02_gramatica_inventario_*.htm, 05_funciones_inventario_*.htm, 08_nociones_generales_inventario_*.htm)

Nothing may be tagged unless it is listed here with the PCIC item it comes from. Word lists
inside an entry are the PCIC's own examples plus members of the same PCIC category; each
entry says which.
"""

# ---------------------------------------------------------------------------------------------
# Subjunctive: what selects it. Each trigger: key -> (note id, level, PCIC ref, PCIC example)
# note ids: subj-wish (wanting / influencing), subj-emo (feelings, value judgments, doubt and
# denial), subj-conj (adverbial clauses), subj-rel (unknown referent: relative clauses, donde /
# como / cuando + subjunctive), si (conditionals)
# ---------------------------------------------------------------------------------------------

# Governing verbs (lemma). PCIC: Gram 15.1.2 (B1, B2), 9.2.1 (B1), Func 3.x (B1, B2).
SUBJ_VERBS = {
    # desiderativos — Gram B1 15.1.2 «Con verbos desiderativos (querer). Quiero que vengas.»;
    # B2 15.1.2 «querer, desear»; Func B1 3.8 «Espero que + pres. subj.», B1 3.5 «Prefiero que»,
    # B1 3.7 «¿Te apetece que…?», B1 3.8 «Sueño con que», «tengo ganas de que»
    'querer': ('subj-wish', 'B1', 'Gram 15.1.2', 'Quiero que vengas.'),
    'desear': ('subj-wish', 'B2', 'Gram 15.1.2', 'Con verbos desiderativos (querer, desear)'),
    'esperar': ('subj-wish', 'B1', 'Func 3.8 / 3.22', 'Espero que estés bien.'),
    'preferir': ('subj-wish', 'B1', 'Func 3.5', 'Prefiero que empieces tú.'),
    'apetecer': ('subj-wish', 'B1', 'Func 3.7 / 4.13', '¿Te apetece que + pres. subj.?'),
    'soñar': ('subj-wish', 'B2', 'Func 3.8', 'Soñaba con que su hijo fuera un gran hombre.'),
    'necesitar': ('subj-wish', 'B1', 'Func 4.2', 'Necesito que me hagas un favor.'),
    # influencia — Gram B2 15.1.2 «Con verbos de influencia (aconsejar, sugerir, pedir...)»;
    # B1 15.1.1 names aconsejar, permitir, prohibir as influence verbs; C1 15.1.1 ruego y petición
    # (pedir, rogar); Func B1 «¿Me dejas…? + que + pres. subj.», «Intenta que hable tu madre con él»;
    # Func B2 4.6 «Te he dicho que + pres. subj.» (repeating an order)
    'pedir': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (aconsejar, sugerir, pedir...)'),
    'pretender': ('subj-wish', 'C2', 'Func 1.4', 'No pretenderás que me crea que no has fumado en toda la semana, ¿verdad?'),
    'aconsejar': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (aconsejar, sugerir, pedir...)'),
    'sugerir': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (aconsejar, sugerir, pedir...)'),
    'recomendar': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'permitir': ('subj-wish', 'B2', 'Gram 15.1.1 / 15.1.2', 'Te permito que lo repitas.'),
    'prohibir': ('subj-wish', 'B2', 'Gram 15.1.1 / 15.1.2', 'aconsejar, permitir, prohibir...'),
    'dejar': ('subj-wish', 'B1', 'Func 4.8', '¿Me dejas que conduzca yo? Ya tengo carné.'),
    'intentar': ('subj-wish', 'B1', 'Func 4.18', 'Intenta que hable tu madre con él.'),
    'rogar': ('subj-wish', 'B2', 'Func 4.5 / Gram C1 15.1.1', 'Se ruega a los asistentes que permanezcan en silencio.'),
    'exigir': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'insistir': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'mandar': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'ordenar': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'proponer': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'invitar': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'convencer': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'evitar': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'impedir': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'procurar': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    'asegurarse': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member)'),
    # causativos — Gram B2 15.1.2 «Con verbos causativos (causar, provocar, determinar...)»
    'causar': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos causativos (causar, provocar, determinar...)'),
    'provocar': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos causativos (causar, provocar, determinar...)'),
    'hacer': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos causativos (category member: hacer que)'),
    'lograr': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos causativos (category member)'),
    'conseguir': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos causativos (category member)'),
    # emoción / afección — Gram B1 15.1.2 «verbos intransitivos de afección (gustar, encantar,
    # interesar)… Me encanta que me llames», «verbos de emoción o sentimiento (sentir...)»;
    # Func B1 3.2, 3.3, 3.6, 3.12-3.27; B2 3.3 «Detesto / Odio / No soporto que», 3.13 «Lamento que»
    'gustar': ('subj-emo', 'B1', 'Gram 15.1.2', 'Me encanta que me llames.'),
    'encantar': ('subj-emo', 'B1', 'Gram 15.1.2', 'Me encanta que me llames.'),
    'interesar': ('subj-emo', 'B1', 'Gram 15.1.2', 'Me interesa que + pres. subj.'),
    'importar': ('subj-emo', 'B1', 'Func 3.6', 'No me importa que vayamos o no.'),
    'molestar': ('subj-emo', 'B1', 'Func 3.3', 'Me molesta que fumen en mi casa.'),
    'odiar': ('subj-emo', 'B1', 'Func 3.3', 'Odio que llueva.'),
    'soportar': ('subj-emo', 'B1', 'Func 3.3', 'No soporto que me mientan.'),
    'detestar': ('subj-emo', 'B2', 'Func 3.3', 'Detesto / Odio / No soporto que + subj.'),
    'disgustar': ('subj-emo', 'B2', 'Func 3.3', 'Me disgusta que + subj.'),
    'horrorizar': ('subj-emo', 'B2', 'Func 3.3', 'Me horroriza que + subj.'),
    'aburrir': ('subj-emo', 'B1', 'Func 3.15', 'Me aburre que siempre hable de las mismas cosas.'),
    'doler': ('subj-emo', 'B1', 'Func 3.13', 'Me duele que me hables así.'),
    'sentir': ('subj-emo', 'B1', 'Gram 15.1.2 / Func 3.13', 'Siento que estés triste.'),
    'lamentar': ('subj-emo', 'B2', 'Func 3.13', 'Lamento que tuvierais que venir corriendo.'),
    'preocupar': ('subj-emo', 'B1', 'Func 3.18', 'Les preocupa que suban los precios.'),
    'sorprender': ('subj-emo', 'B1', 'Func 3.27', 'Me sorprende que pienses así.'),
    'extrañar': ('subj-emo', 'B2', 'Func 3.27', 'Me sorprende / Me extraña / Me asombra (+ cuantif.) + que + subj.'),
    'asombrar': ('subj-emo', 'B2', 'Func 3.27', 'Me sorprende / Me extraña / Me asombra (+ cuantif.) + que + subj.'),
    'alegrar': ('subj-emo', 'B1', 'Func 3.12', 'Me alegro de que estés bien.'),
    'deprimir': ('subj-emo', 'B2', 'Func 3.13', 'Me deprime que mi hijo no encuentre trabajo.'),
    'entender': ('subj-emo', 'B1', 'Func 3.20', 'Entiendo que + pres. subj.'),
    'temer': ('subj-emo', 'B2', 'Func 3.18', 'verbos de emoción (category member: temer que)'),
    'agradecer': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de emoción o sentimiento (category member)'),
    'fastidiar': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de emoción o sentimiento (category member)'),
    'emocionar': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de emoción o sentimiento (category member)'),
    # disculpa — Func B2 6.x «Perdona que te interrumpa», «Disculpa que te interrumpa», «Perdone que le moleste»
    # Gram B2 12.2.5 «El complemento es una proposición subordinada: contar con que vengas»
    'contar': ('subj-wish', 'B2', 'Gram 12.2.5', 'contar con que vengas'),
    'indignar': ('subj-emo', 'B2', 'Func 3.17', 'Me indigna. (emotion verb; category member with que + subj.)'),
    'decepcionar': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de emoción o sentimiento (category member)'),
    'valorar': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de emoción o sentimiento (category member: valorar que)'),
    'respetar': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de emoción o sentimiento (category member: respetar que)'),
    'enojar': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de emoción o sentimiento (category member)'),
    'enfadar': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de emoción o sentimiento (category member)'),
    'frustrar': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de emoción o sentimiento (category member)'),
    'descartar': ('subj-emo', 'B2', 'Func 2.14', 'Dudo (de) que (category member: descartar que = rule out)'),
    'perdonar': ('subj-emo', 'B2', 'Func 6.21', 'Perdona que te interrumpa, pero...'),
    'disculpar': ('subj-emo', 'B2', 'Func 6.8', 'Disculpa que te interrumpa, pero (es que)...'),
    # decir / escribir / avisar + que + subjunctive = a reported request — Gram B2 9.2.2 «Dijo que fuera
    # (mañana / enseguida / inmediatamente)»; Func B2 4.6 «Te he dicho que + pres. subj.»
    'decir': ('subj-wish', 'B2', 'Gram 9.2.2', 'Dijo que fuera (mañana / enseguida / inmediatamente).'),
    'repetir': ('subj-wish', 'B2', 'Gram 9.2.2', 'reported request (category member of decir que + subj.)'),
    'escribir': ('subj-wish', 'B2', 'Gram 9.2.2', 'reported request (category member of decir que + subj.)'),
    'avisar': ('subj-wish', 'B2', 'Gram 9.2.2', 'reported request (category member of decir que + subj.)'),
    'recordar': ('subj-wish', 'B2', 'Gram 9.2.2', 'reported request (category member of decir que + subj.)'),
    'fijarse': ('subj-wish', 'B2', 'Gram 15.1.2', 'verbos de influencia (category member: asegurarse / fijarse de que)'),
    # duda — Func B1 2.14 «Dudo (de) que + pres. subj.»; Gram B2 7.1.1 «Dudo que [yo, él] lo haga»
    'dudar': ('subj-emo', 'B1', 'Func 2.14', 'Dudo (de) que + pres. subj.'),
    'explicar': ('subj-emo', 'C1', 'Func 1.2', '¿Cómo se explica que se hiciera rico en tan poco tiempo?'),
    'cuestionar': ('subj-emo', 'C1', 'Func 2.14', 'Cuestiono / Pongo en duda que...'),
    'poner en duda': ('subj-emo', 'C1', 'Func 2.14', 'Cuestiono / Pongo en duda que...'),
    # added from the PCIC Funciones lists (exact PCIC sentences)
    'desesperar': ('subj-emo', 'B2', 'Func 3.19', 'Me desespera que no entiendas nada de lo que te digo.'),
    'entusiasmar': ('subj-emo', 'B2', 'Func 3.2', 'Le entusiasmaba que le llevaran de paseo por las calles de Sevilla.'),
    'oponer': ('subj-wish', 'C1', 'Func 2.5', 'No me opongo a que salgas con ese tipo de gente.'),
    'afectar': ('subj-emo', 'C1', 'Func 3.13', 'Me afectó mucho que no hubiera tenido la confianza de decírmelo.'),
    'irritar': ('subj-emo', 'C1', 'Func 3.17', 'Me irrita que hablen de ese tema con tanta frivolidad.'),
    'inquietar': ('subj-emo', 'C1', 'Func 3.18', 'Me inquieta que todavía no sepamos nada a estas alturas.'),
    'agobiar': ('subj-emo', 'C1', 'Func 3.18', 'Me agobia que no me dejes en paz ni un minuto.'),
    'sonrojar': ('subj-emo', 'C1', 'Func 3.26', 'Me sonroja que se hable de la cultura en esos términos.'),
    'enorgullecer': ('subj-emo', 'C1', 'Func 3.28', 'Me enorgullece que participes en un proyecto de esa envergadura.'),
    'suplicar': ('subj-wish', 'C2', 'Func 4.5', 'Te suplico que...'),
    'congratular': ('subj-emo', 'C2', 'Func 3.12', 'Nos congratulamos de que las partes afectadas hayan llegado a un acuerdo satisfactorio.'),
    'reventar': ('subj-emo', 'C2', 'Func 3.17', 'Me revienta que intenten tomarme el pelo.'),
    'ofender': ('subj-emo', 'C2', 'Func 4.21', 'Me ha ofendido que hayas dicho esas cosas delante de mi familia.'),
    'comprometer': ('subj-wish', 'C2', 'Func 4.22', 'Me comprometo firmemente a que todo funcione de manera correcta.'),
}
SUBJ_VERBS = {k: v for k, v in SUBJ_VERBS.items() if v}

# Verbs that select subjunctive only when negated. Gram B1 15.1.2 «Con verbos de pensamiento
# (creer, pensar...) en forma afirmativa y negativa. No creo que tengas razón.»; B2 9.2.1 «Con verbos
# de opinión o creencia negados»; Func B1 2.2 «no creo / no pienso / (A mí) no me parece que + pres.
# subj.», B2 «no considero / no opino / no veo / no diría»; B1 2.x «No he oído / leído / visto que»;
# B2 2.21 «No sabía que + subj.»; C1 9.2.1 «Verbos de comunicación, lengua o habla negados»
SUBJ_NEG_VERBS = {
    'creer': ('subj-emo', 'B1', 'Gram 15.1.2', 'No creo que tengas razón.'),
    'pensar': ('subj-emo', 'B1', 'Gram 15.1.2', '(Yo) no pienso que + pres. subj.'),
    'parecer': ('subj-emo', 'B1', 'Func 2.2', '(A mí) no me parece que + pres. subj.'),
    'considerar': ('subj-emo', 'B2', 'Func 2.2', '(Yo) no creo / no pienso / no considero / no opino / no veo / no diría / (A mí) no me parece que + subj.'),
    'opinar': ('subj-emo', 'B2', 'Func 2.2', 'No opino que sea una obra maestra'),
    'ver': ('subj-emo', 'B2', 'Func 2.2', '(Yo) no creo / no pienso / no considero / no opino / no veo / no diría / (A mí) no me parece que + subj.'),
    'oír': ('subj-emo', 'B1', 'Func 2.21', 'No he oído que esté enfermo.'),
    'leer': ('subj-emo', 'B1', 'Func 2.21', 'No he oído / leído / visto que + pres. subj.'),
    'saber': ('subj-emo', 'B2', 'Func 2.21', 'No sabíamos que se lo hubieran contado todo.'),
    'decir': ('subj-emo', 'C1', 'Gram 9.2.1', 'Verbos de comunicación, lengua o habla negados'),
    'negar': ('subj-emo', 'C1', 'Gram 9.2.1', 'No niega que sea él'),
    'imaginar': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de percepción física y mental (notar, oír, imaginar): selección del modo en negativas'),
    'notar': ('subj-emo', 'B2', 'Gram 15.1.2', 'verbos de percepción física y mental (notar, oír, imaginar)'),
    'estar_seguro': ('subj-emo', 'B1', 'Func 2.14', 'No estoy segura de que venga el domingo.'),
    'querer decir': ('subj-emo', 'C1', 'Gram 9.2.1', 'Verbos de comunicación, lengua o habla negados (category member)'),
    'significar': ('subj-emo', 'C1', 'Gram 9.2.1', 'Verbos de comunicación, lengua o habla negados (category member)'),
}

# Impersonal judgments «ser / estar / parecer + adjective or noun + que». Gram B1 9.2.1
# «Construcciones impersonales que suponen juicio valorativo. Es bueno que estudies.»; B1 15.1.2
# «Es seguro que lo sabe. / Es probable que lo sepa»; Func B1 2.x, 3.x, 4.x (lists below).
# value: (note, level, ref). Adjectives that state certainty (seguro, cierto, verdad, claro,
# evidente, obvio) take the subjunctive only when negated (Func B1 «No es verdad / cierto / claro /
# evidente que + pres. subj.»).
SUBJ_JUDGE = {
    'bueno': ('B1', 'Gram 9.2.1', 'Es bueno que estudies.'),
    'malo': ('B1', 'Gram 9.2.1', 'juicio valorativo'),
    'mejor': ('B2', 'Func 2.16', 'Es mejor que llevemos el carné.'),
    'peor': ('B2', 'Func 2.16', 'juicio valorativo (category member)'),
    'necesario': ('B1', 'Func 4.18', 'Es necesario / importante / conveniente que + pres. subj.'),
    'importante': ('B1', 'Func 4.18', 'Es importante que bebas mucha agua.'),
    'conveniente': ('B1', 'Func 4.18', 'Es necesario / importante / conveniente que'),
    'obligatorio': ('B1', 'Func 2.17', 'Es obligatorio que rellenes todos los datos.'),
    'preciso': ('B1', 'Func 4.18', 'juicio valorativo (category member of necesario)'),
    'fundamental': ('B1', 'Func 4.18', 'juicio valorativo (category member of importante)'),
    'imprescindible': ('B1', 'Func 4.18', 'juicio valorativo (category member of necesario)'),
    'ineludible': ('C1', 'Func 6.15', 'Es ineludible que (+ O. con V en subj.)'),
    'posible': ('B1', 'Gram 15.1.2', 'Es probable que lo sepa'),
    'imposible': ('B1', 'Gram 15.1.2', 'Es probable que lo sepa (category member)'),
    'probable': ('B1', 'Gram 15.1.2', 'Es probable que lo sepa.'),
    'improbable': ('B1', 'Gram 15.1.2', 'Es probable que lo sepa (category member)'),
    'estupendo': ('B1', 'Func 3.12', 'Es estupendo / fantástico que + pres. subj.'),
    'fantástico': ('B1', 'Func 3.12', 'Es estupendo / fantástico que + pres. subj.'),
    'genial': ('B1', 'Func 3.12', 'Es estupendo / fantástico que (category member)'),
    'divertido': ('B1', 'Func 3.14', 'Es (+ cuantif.) divertido que + pres. subj.'),
    'pena': ('B1', 'Func 3.13', 'Es una pena / lástima que + pres. subj.'),
    'lástima': ('B1', 'Func 3.13', 'Es una pena / lástima que + pres. subj.'),
    'raro': ('B1', 'Func 3.27', 'Qué raro que esté de mal humor.'),
    'extraño': ('B1', 'Func 3.27', '¡Qué raro / extraño!'),
    'increíble': ('B2', 'Func 3.27', '¡(Es) increíble… + subj.!'),
    'impresionante': ('B2', 'Func 3.27', '¡(Es) increíble / impresionante… + subj.!'),
    'normal': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member)'),
    'lógico': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member)'),
    'natural': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member)'),
    'justo': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member)'),
    'injusto': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member)'),
    'triste': ('B1', 'Func 3.13', 'juicio valorativo (category member)'),
    'horrible': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member)'),
    'terrible': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member)'),
    'sorprendente': ('B1', 'Func 3.27', 'juicio valorativo (category member)'),
    'curioso': ('B1', 'Func 3.27', 'juicio valorativo (category member)'),
    'interesante': ('B1', 'Func 2.3', 'juicio valorativo (category member)'),
    'útil': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member)'),
    'suficiente': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member)'),
    'urgente': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member)'),
    'idea': ('B1', 'Func 2.3', '¿Te parece una mala idea que les diga la verdad?'),
    'error': ('B1', 'Func 2.3', 'Ha sido / Fue / Me parece (+ cuantif.) + adj. / SN + que + pres. subj. (category member)'),
    'bien': ('B1', 'Func 2.3', '¿Te parece bien que no celebremos tu cumpleaños?'),
    'mal': ('B1', 'Func 2.4', 'Qué mal que no me ayudes.'),
    'hora': ('B1', 'Gram 9.2.1', 'juicio valorativo (ya es hora de que) (category member)'),
    'vale': ('B1', 'Gram 9.2.1', 'juicio valorativo (category member: más vale que = es mejor que)'),
}
# Any adjective that is the attribute of ser / estar / parecer / resultar before «que + subjunctive»
# is a value judgment unless it states certainty: Gram B1 15.1.2 «Con verbos atributivos (ser, estar,
# parecer). La selección del modo depende de valores externos al verbo… Es seguro que lo sabe. / Es
# probable que lo sepa [valor semántico del atributo]».
SUBJ_JUDGE_ANY_ADJ = ('B1', 'Gram 15.1.2', 'Es probable que lo sepa [valor semántico del atributo].')
# Pseudo-cleft «lo que + verb + es que», «lo + adjective + es / sería que»: Func B2 3.x «Lo mejor sería que
# + subj.»; Gram B1 12.2.1 «Lo que más me gusta son las vacaciones».
SUBJ_CLEFT = ('B2', 'Func 4.18', 'Lo mejor sería que + subj.')
# Noun + de que: Gram C1 «Completiva / sustantiva… selección de indicativo o subjuntivo: El temor a
# perderte. / El temor de que te vayas.»
SUBJ_NOUNS = {
    'temor': ('C1', 'Gram 10.2', 'El temor a perderte. / El temor de que te vayas.'),
    'miedo': ('C1', 'Gram 10.2', 'El temor de que te vayas. (category member)'),
    'riesgo': ('C1', 'Gram 10.2', 'El temor de que te vayas. (category member)'),
    'peligro': ('C1', 'Gram 10.2', 'El temor de que te vayas. (category member)'),
    'posibilidad': ('C1', 'Gram 10.2', 'El temor de que te vayas. (category member)'),
    'necesidad': ('C1', 'Gram 10.2', 'El temor de que te vayas. (category member)'),
    'esperanza': ('C1', 'Gram 10.2', 'El temor de que te vayas. (category member)'),
    'deseo': ('C1', 'Func 3.8', 'Mi deseo sería que mi hija viera cumplido sus sueños.'),
    'duda': ('C1', 'Gram 10.2', 'El temor de que te vayas. (category member)'),
    'dudas': ('C1', 'Gram 10.2', 'El temor de que te vayas. (category member)'),
    'idea': ('C1', 'Gram 15.3.5', 'Lo hice con idea de que él lo viese.'),
    'hecho': ('C1', 'Func 2.7', '¿Ve con buenos ojos el hecho de que se flexibilice la legislación sobre este asunto?'),

}
SUBJ_JUDGE_NEG = {  # only when negated: Func B1 2.x «No, no es verdad / cierto / claro / evidente que + pres. subj.»
    'verdad': ('B1', 'Func 2.10', 'No es verdad que tenga tanto dinero.'),
    'cierto': ('B1', 'Func 2.10', 'No es cierto que me vaya de vacaciones en noviembre.'),
    'claro': ('B1', 'Func 2.10', 'No está claro que sea mejor retrasar la reunión.'),
    'evidente': ('B1', 'Func 2.10', 'No es evidente que esa sea la mejor solución.'),
    'seguro': ('B1', 'Func 2.14 / Gram 15.1.2', 'Es seguro que vino. / No es seguro que venga. / No estoy segura de que venga el domingo.'),
    'obvio': ('B1', 'Func 2.10', 'No es evidente que (category member)'),
}
# «dar / hacer / tener + noun» emotion locutions: Func B1 «Me da pena / miedo / vergüenza que»,
# B1 «Me da igual que esté prohibido», B2 «Me hace ilusión que», «Tengo miedo a / de que»,
# Gram B1 15.1.1 «locuciones que forman predicados psicológicos con OI: Me da miedo hablar»
SUBJ_LOCUTIONS = {
    ('dar', 'miedo'), ('dar', 'pena'), ('dar', 'lástima'), ('dar', 'vergüenza'), ('dar', 'igual'),
    ('dar', 'pánico'), ('dar', 'terror'), ('dar', 'rabia'), ('dar', 'lo mismo'),
    ('hacer', 'ilusión'), ('hacer', 'gracia'), ('hacer', 'daño'), ('hacer', 'falta'),
    ('tener', 'miedo'), ('tener', 'ganas'), ('tener', 'preocupado'), ('tener', 'preocupada'), ('tener', 'preocupados'),
    ('estar', 'harto'), ('estar', 'cansado'), ('estar', 'aburrido'), ('estar', 'contento'),
    ('estar', 'encantado'), ('estar', 'feliz'), ('estar', 'orgulloso'), ('estar', 'satisfecho'),
    ('estar', 'de acuerdo'), ('estar', 'a favor'), ('estar', 'en contra'),
    # category members (emotion locutions): caer bien / mal que, poner contento / triste / nervioso que
    ('caer', 'bien'), ('caer', 'mal'), ('caer', 'fatal'), ('poner', 'contento'), ('poner', 'triste'),
    ('dar', 'náuseas'), ('sacar', 'de quicio'), ('llamar', 'la atención'),
    ('sentir', 'satisfecho'), ('sentir', 'satisfechos'), ('poner', 'nervioso'), ('poner', 'nerviosa'), ('poner', 'contenta'),
}
# PCIC source of each locution: (level, Funciones section, exact PCIC line). Mood selection for
# «verbos que tienen un sustantivo incorporado (dar pena, hacer falta...)»: Gram C1 15.1.2 (subjuntivo).
SUBJ_LOCUTION_REF = {
    ('tener', 'preocupado'): ('C2', 'Func 3.18', 'Me tiene preocupado / angustiado / aterrorizado / en vilo...'),
    ('tener', 'preocupada'): ('C2', 'Func 3.18', 'Me tiene preocupado / angustiado / aterrorizado / en vilo...'),
    ('tener', 'preocupados'): ('C2', 'Func 3.18', 'Me tiene preocupado / angustiado / aterrorizado / en vilo...'),
    ('caer', 'bien'): ('B1', 'Func 1.1', 'La (chica) morena que está hablando con Pablo me cae bien.'),
    ('caer', 'mal'): ('B1', 'Func 3.29', 'Los nuevos vecinos me caen fatal: son muy antipáticos. (category member: caer mal)'),
    ('caer', 'fatal'): ('B1', 'Func 3.29', 'Los nuevos vecinos me caen fatal: son muy antipáticos.'),
    ('dar', 'igual'): ('B1', 'Func 3.6', 'Me da igual.'),
    ('dar', 'lo mismo'): ('B2', 'Func 3.6', '(Me) da igual / lo mismo...'),
    ('dar', 'lástima'): ('B1', 'Func 3.13', 'Me da pena / lástima...'),
    ('dar', 'pena'): ('B1', 'Func 3.13', 'Me da pena / lástima...'),
    ('dar', 'miedo'): ('B1', 'Func 3.18', 'Me da miedo'),
    ('dar', 'pánico'): ('B2', 'Func 3.18', 'Me da miedo / pánico / terror que + subj.'),
    ('dar', 'terror'): ('B2', 'Func 3.18', 'Me da miedo / pánico / terror que + subj.'),
    ('dar', 'náuseas'): ('C1', 'Func 3.3', 'Me da náuseas que algunas personas se enriquezcan a costa del trabajo de los demás.'),
    ('dar', 'rabia'): ('B2', 'Func 3.17', 'Me da rabia...'),
    ('dar', 'vergüenza'): ('B1', 'Func 3.26', 'Me da vergüenza'),
    ('estar', 'a favor'): ('B1', 'Func 2.6', '(No) estoy a favor / en contra'),
    ('estar', 'en contra'): ('B1', 'Func 2.6', '(No) estoy a favor / en contra'),
    ('estar', 'de acuerdo'): ('A2', 'Func 2.7', '(No) estoy de acuerdo.'),
    ('estar', 'aburrido'): ('B1', 'Func 3.15', 'Estoy aburrido'),
    ('estar', 'cansado'): ('A2', 'Func 3.30', 'Estoy cansado.'),
    ('estar', 'contento'): ('A2', 'Func 3.12', 'Estoy contento.'),
    ('estar', 'encantado'): ('B1', 'Func 3.12', 'Estoy contento / encantado...'),
    ('estar', 'feliz'): ('B2', 'Func 3.12', 'Soy / Estoy (muy) feliz.'),
    ('estar', 'harto'): ('B1', 'Func 3.16', 'Estoy harto / aburrido'),
    ('estar', 'orgulloso'): ('B2', 'Func 3.28', 'Estoy orgulloso (de...)'),
    ('estar', 'satisfecho'): ('B2', 'Func 3.12', 'Nos sentimos muy satisfechos de que hayan aprobado nuestro proyecto.'),
    ('sentir', 'satisfecho'): ('B2', 'Func 3.12', 'Nos sentimos muy satisfechos de que hayan aprobado nuestro proyecto.'),
    ('sentir', 'satisfechos'): ('B2', 'Func 3.12', 'Nos sentimos muy satisfechos de que hayan aprobado nuestro proyecto.'),
    ('hacer', 'daño'): ('B2', 'Func 3.13', 'Me duele / Me hace daño / Me disgusta que + subj.'),
    ('hacer', 'falta'): ('B2', 'Func 2.17', 'Hace falta que...'),
    ('hacer', 'gracia'): ('C2', 'Func 4.9', 'Está bien, pero que conste que no me hace mucha gracia.'),
    ('hacer', 'ilusión'): ('B2', 'Func 3.8', 'Me hace ilusión...'),
    ('poner', 'contento'): ('B1', 'Func 3.12', 'Me pongo contento / de buen humor...'),
    ('poner', 'contenta'): ('B1', 'Func 3.12', 'Me pongo contento / de buen humor...'),
    ('poner', 'nervioso'): ('B1', 'Func 3.19', 'Me pongo nervioso / histérico...'),
    ('poner', 'nerviosa'): ('B1', 'Func 3.19', 'Me pongo nervioso / histérico...'),
    ('poner', 'triste'): ('B1', 'Func 3.13', 'Me pongo triste + cuando / si / al...'),
    ('sacar', 'de quicio'): ('C1', 'Func 3.19', 'Me saca de quicio...'),
    ('llamar', 'la atención'): ('C1', 'Func 3.2', 'Me llama la atención...'),
    ('tener', 'ganas'): ('B1', 'Func 3.7', '¿Tienes ganas de / Te apetece...'),
    ('tener', 'miedo'): ('A2', 'Func 3.18', 'Tengo miedo.'),
}
assert set(SUBJ_LOCUTION_REF) == SUBJ_LOCUTIONS, SUBJ_LOCUTIONS ^ set(SUBJ_LOCUTION_REF)
# levels of the locutions above (all Func B1 except where noted)
SUBJ_LOCUTION_LEVEL = {('dar', 'náuseas'): 'C1', ('sacar', 'de quicio'): 'C1', ('dar', 'lo mismo'): 'B2',('hacer', 'falta'): 'B2', ('hacer', 'ilusión'): 'B2', ('dar', 'pánico'): 'B2',
                       ('dar', 'terror'): 'B2', ('tener', 'miedo'): 'B1', ('estar', 'orgulloso'): 'B2',
                       ('estar', 'satisfecho'): 'B2', ('estar', 'feliz'): 'B2'}

# Independent clauses. Gram B1 9.2.1 «Con expresiones desiderativas: Ojalá que tengas suerte»,
# «Con expresiones de duda: Quizá / tal vez vaya»; Func B1 3.8 «Que + pres. subj.: Que te mejores.
# Que te vaya todo muy bien.»; Func B1 2.x «Puede que tenga problemas»; Func B2 2.x «No es que…»;
# B2 9.2.1 «Repetición de un enunciado previo en imperativo con que + presente de subjuntivo: Que te
# vayas.»; C1 9.2.2 «Quién tuviera tus años»; B2 9.2.2 imperfecto de cortesía «Quisiera ver ese abrigo»
SUBJ_INDEP = {
    'que conste': ('subj-wish', 'C2', 'Func 4.9', 'Está bien, pero que conste que no me hace mucha gracia.'),
    'dios': ('subj-wish', 'C2', 'Func 5.12', '(Que) Dios te lo pague.'),
    'que_sujeto': ('subj-emo', 'C1', 'Gram 15.1.2', 'Que dijeras eso acabó con su resistencia.'),
    'ojalá': ('subj-wish', 'B1', 'Gram 9.2.1', 'Ojalá que tengas suerte.'),
    'quizá': ('subj-emo', 'B1', 'Gram 9.2.1', 'Quizá / tal vez vaya.'),
    'quizás': ('subj-emo', 'B1', 'Gram 9.2.1', 'Quizá / tal vez vaya.'),
    'tal vez': ('subj-emo', 'B1', 'Gram 9.2.1', 'Quizá / tal vez vaya.'),
    'puede que': ('subj-emo', 'B1', 'Func 2.16', 'Puede que tenga problemas.'),
    'no es que': ('subj-emo', 'B2', 'Func 1.3', 'No es que no queramos entregarlo, lo que pasa es que…'),
    'que': ('subj-wish', 'B1', 'Func 3.8', 'Que te vaya todo muy bien.'),
    'quién': ('subj-wish', 'C1', 'Gram 9.2.2', 'Quién tuviera tus años.'),
    'puede ser que': ('subj-emo', 'B1', 'Func 2.16', 'Puede que tenga problemas. (category member: puede ser que)'),
    # imperfecto de cortesía — Gram B2 9.2.2 «Imperfecto de cortesía: Qusiera ver ese abrigo.» (sic)
    'cortesía': ('subj-past', 'B2', 'Gram 9.2.2', 'Imperfecto de cortesía'),
    # «hubiera + participle» for «habría + participle» — Gram C2 15.3.6 «Prótasis y apódosis en
    # pluscuamperfecto de subjuntivo: Si me hubieses llamado, hubiera ido.»
    'hubiera_cond': ('si', 'C2', 'Gram 15.3.6', 'Si me hubieses llamado, hubiera ido.'),
}

# Adverbial conjunctions. key: the conjunction as written (lowercase). value: (note, level, ref,
# example, mode) where mode = 'always' (always subjunctive), 'future' (subjunctive when the event
# has not happened yet; indicative for habits / past facts), 'concessive' (subjunctive = not a known
# fact or not relevant; indicative = a fact), 'unknown' (subjunctive = place / manner not known)
SUBJ_CONJ = {
    'para que': ('subj-conj', 'B1', 'Gram 15.3.5', 'Lo he traído para que lo leas.', 'purpose'),
    'antes de que': ('subj-conj', 'B1', 'Gram 15.3.1', 'Me voy antes de que llueva.', 'always'),
    'antes que': ('subj-conj', 'B1', 'Gram 15.3.1', 'antes (de) que + subjuntivo', 'always'),
    'después de que': ('subj-conj', 'B1', 'Gram 15.3.1', 'Llegaré después de que empecéis.', 'future'),
    'después que': ('subj-conj', 'B1', 'Gram 15.3.1', 'después (de) que + subjuntivo', 'future'),
    'cuando': ('subj-conj', 'B1', 'Gram 9.2.1 / 15.3.1', 'Cuando llegues / *Cuando llegarás', 'future'),
    'hasta que': ('subj-conj', 'B1', 'Gram 15.3.1', 'Estaré en casa hasta que llegues.', 'future'),
    'en cuanto': ('subj-conj', 'B2', 'Gram 9.2.1 / 15.3.1', 'Introducidas por en cuanto, en el momento (en) que, tan pronto como, apenas', 'future'),
    'tan pronto como': ('subj-conj', 'B2', 'Gram 9.2.1 / 15.3.1', 'Introducidas por en cuanto, en el momento (en) que, tan pronto como, apenas', 'future'),
    'apenas': ('subj-conj', 'B2', 'Gram 9.2.1', 'Apenas sepa algo, te lo comunico.', 'future'),
    'una vez que': ('subj-conj', 'B2', 'Gram 9.2.1', 'Una vez que hayamos estudiado el problema, decidiremos.', 'future'),
    'mientras': ('subj-conj', 'B2', 'Gram 9.2.1', 'una vez (que), apenas, mientras, hasta que, en cuanto, tan pronto como', 'future'),
    'a medida que': ('subj-conj', 'C1', 'Gram 15.3.1', 'A medida que vas / vayas leyendo te irás dando cuenta.', 'future'),
    'conforme': ('subj-conj', 'C1', 'Gram 15.3.1', 'a medida que, conforme, según', 'future'),
    'a que': ('subj-conj', 'B2', 'Gram 9.2.1 / 15.3.5', 'He venido a que me solucionen el problema.', 'purpose'),
    'a fin de que': ('subj-conj', 'B2', 'Gram 15.3.5', 'Se lo dije a fin de que reflexionara.', 'purpose'),
    'con el fin de que': ('subj-conj', 'C1', 'Gram 15.3.5', 'Se lo dije con el fin de que reflexionara.', 'purpose'),
    'con la finalidad de que': ('subj-conj', 'C1', 'Gram 15.3.5', 'con el fin de (que), con la finalidad de (que)', 'purpose'),
    'con la intención de que': ('subj-conj', 'C1', 'Gram 9.2.1', 'con la intención de (que)', 'purpose'),
    'con idea de que': ('subj-conj', 'C1', 'Gram 15.3.5', 'Lo hice con idea de que él lo viese.', 'purpose'),
    'con el propósito de que': ('subj-conj', 'C1', 'Gram 15.3.5', 'con el propósito de (que)', 'purpose'),
    'con el objeto de que': ('subj-conj', 'B2', 'Gram 15.3.5', 'con (el) objeto de (que)', 'purpose'),
    'siempre que': ('subj-conj', 'B2', 'Gram 15.3.6', 'Nexos de condición imprescindible: siempre que', 'condition'),
    'siempre y cuando': ('subj-conj', 'B2', 'Gram 15.3.6', 'siempre y cuando', 'condition'),
    'con tal de que': ('subj-conj', 'B2', 'Gram 15.3.6', 'con tal de que', 'condition'),
    'con tal que': ('subj-conj', 'B2', 'Gram 15.3.6', 'con tal de que', 'condition'),
    'a condición de que': ('subj-conj', 'B2', 'Gram 15.3.6', 'a condición de que', 'condition'),
    'a no ser que': ('subj-conj', 'B2', 'Gram 15.3.6', 'Con subjuntivo: a no ser que, salvo que', 'always'),
    'salvo que': ('subj-conj', 'B2', 'Gram 15.3.6', 'Con subjuntivo: a no ser que, salvo que', 'always'),
    'a menos que': ('subj-conj', 'C1', 'Gram 15.3.6', 'Con subjuntivo: a menos que, excepto que', 'always'),
    'excepto que': ('subj-conj', 'C1', 'Gram 15.3.6', 'Con subjuntivo: a menos que, excepto que', 'always'),
    'en caso de que': ('subj-conj', 'C1', 'Gram 15.3.6', 'Con subjuntivo: (en) (el) caso de que', 'always'),
    'en el caso de que': ('subj-conj', 'C1', 'Gram 15.3.6', 'Con subjuntivo: (en) (el) caso de que', 'always'),
    'caso de que': ('subj-conj', 'C1', 'Gram 15.3.6', 'Con subjuntivo: (en) (el) caso de que', 'always'),
    'por si': ('subj-conj', 'B2', 'Gram 15.3.6', 'Llevo dinero por si compro algo. / Llevo dinero por si comprara algo.', 'por_si'),
    'aunque': ('subj-conj', 'B2', 'Gram 9.2.1 / 15.3.9', 'Aunque me lo pidas de rodillas, no lo haré.', 'concessive'),
    'a pesar de que': ('subj-conj', 'B2', 'Gram 9.2.1 / 15.3.9', 'A pesar de que pueda ser una mentira, prefiero creerle.', 'concessive'),
    'por más que': ('subj-conj', 'B2', 'Gram 15.3.9', 'Por más que lo piense, no encontraré la solución.', 'concessive'),
    'por mucho que': ('subj-conj', 'B2', 'Gram 15.3.9', 'Por más, por mucho / poco… con indicativo y con subjuntivo', 'concessive'),
    'por poco que': ('subj-conj', 'B2', 'Gram 15.3.9', 'Por más, por mucho / poco', 'concessive'),
    'aun cuando': ('subj-conj', 'C1', 'Gram 15.3.9', 'Aun si, aun cuando, incluso cuando', 'concessive'),
    'incluso cuando': ('subj-conj', 'C1', 'Gram 15.3.9', 'Aun si, aun cuando, incluso cuando', 'concessive'),
    'aun si': ('subj-conj', 'C1', 'Gram 15.3.9', 'Aun si, aun cuando, incluso cuando', 'concessive'),
    'incluso si': ('subj-conj', 'C1', 'Gram 15.3.9', 'Incluso si / ni siquiera: preferencia por subjuntivo', 'concessive'),
    'ni siquiera si': ('subj-conj', 'C1', 'Gram 15.3.9', 'Ni siquiera si se pusiera de rodillas le perdonaría.', 'concessive'),
    'de ahí que': ('subj-conj', 'C1', 'Gram 15.3.7', 'De ahí que se niegue.', 'always'),
    'sin que': ('subj-conj', 'C2', 'Func 4.7', 'Accedo, pero sin que sirva de precedente.', 'always'),
    'en el supuesto de que': ('subj-conj', 'C1', 'Gram 15.3.6', 'Nexos de condición remota (category member of en caso de que)', 'always'),
    'cuanto más': ('subj-conj', 'C2', 'Gram 15.3.8', 'Hará menos cuanto más le pidas.', 'future'),
    'cuantos más': ('subj-conj', 'C2', 'Gram 15.3.8', 'Hará menos cuanto más le pidas. (category member)', 'future'),
    'cuanto menos': ('subj-conj', 'C2', 'Gram 15.3.8', 'Introducidas por cuanto más / menos, con sentido de progresión', 'future'),
    'por muy': ('subj-conj', 'B2', 'Gram 15.3.9', 'Por más, por mucho / poco (category member: por muy + adj. + que)', 'concessive'),
    # Gram C1 9.2.1 «Efectos de la negación… en subordinadas causales: No se marcha porque esté cansado [se niega la causa]»
    'no porque': ('subj-conj', 'C1', 'Gram 9.2.1', 'No se marcha porque esté cansado [se niega la causa].', 'always'),
    'como si': ('subj-conj', 'C1', 'Gram 15.3.3', 'Hace como si no tuviera idea.', 'always'),
    'igual que si': ('subj-conj', 'C1', 'Gram 15.3.8', 'Actúa igual que si tuviera tres años.', 'always'),
    'no bien': ('subj-conj', 'C2', 'Gram 15.3.1', 'Introducidas por no bien (con indicativo y subjuntivo)', 'future'),
    # «como» + subjuntivo = condition (amenaza): Gram C1 15.3.6 «Como me dé plantón, se va a enterar»
    'como_cond': ('subj-conj', 'C1', 'Gram 15.3.6', 'Como me dé plantón, se va a enterar.', 'always'),
}

# Unknown referent. Gram B2 9.2.1 «Valor de desconocimiento, en subordinadas adjetivas, adverbiales de
# lugar y adverbiales de modo: Busco un libro que sea divertido. Voy donde me digas. Lo haré como
# digas.»; «Quien tiene / tenga mi cartera que me la devuelva»; B2 15.3.3 «Lo haré según digas»;
# Func B2 «Como / Donde / Cuando quieras»; Func B2 «No hay nadie que te pueda ayudar»; C1 15.2
# «Di cuanto quieras»; C1 15.3.9 «Digan lo que digan»
SUBJ_REL = {
    'que': ('subj-rel', 'B2', 'Gram 9.2.1', 'Busco un libro que sea divertido.'),
    'quien': ('subj-rel', 'B2', 'Gram 9.2.1', 'Quien tiene / tenga mi cartera que me la devuelva.'),
    'lo que': ('subj-rel', 'C1', 'Func 4.7', 'Grita todo lo que quieras, que no lo voy a hacer.'),
    'el que': ('subj-rel', 'B2', 'Gram 9.2.1 / 15.2', 'Al que le pueda interesar, mañana no hay clase.'),
    'donde': ('subj-rel', 'B2', 'Gram 9.2.1 / 15.3.2', 'Voy donde me digas.'),
    'adonde': ('subj-rel', 'B2', 'Func 1.3', 'A donde quieras.'),
    'como': ('subj-rel', 'B2', 'Gram 9.2.1 / 15.3.3', 'Lo haré como digas.'),
    'según': ('subj-rel', 'B2', 'Gram 15.3.3', 'Lo haré según digas.'),
    'cuando_rel': ('subj-rel', 'B2', 'Func 4.9', 'Como / Donde / Cuando quieras.'),
    'cuanto': ('subj-rel', 'C1', 'Gram 15.2', 'Di cuanto quieras.'),
    'reduplicated': ('subj-rel', 'C1', 'Gram 15.3.9', 'Digan lo que digan, pienso hacer ese viaje.'),
}

# Conditionals. Gram B1 15.3.6 «si + presente de indicativo… *Si vendrá»; B2 15.3.6 «Prótasis en
# subjuntivo: incompatibilidad con el presente de subjuntivo; imperfecto y pluscuamperfecto de
# subjuntivo: Si estuviera aquí no pasaría esto. Si lo hubiera sabido te habría llamado.»; C2 15.3.6
# «De + infinitivo compuesto: De haberlo imaginado, no te lo habría dicho.»; C1 15.3.3 «Como si + subj.»
SI = {
    'real': ('si', 'B1', 'Gram 15.3.6', 'Si tengo tiempo, voy. / iré. Si puedes, ayúdame.'),
    'unreal_present': ('si', 'B2', 'Gram 15.3.6', 'Si estuviera aquí no pasaría esto.'),
    'unreal_past': ('si', 'B2', 'Gram 15.3.6', 'Si lo hubiera sabido te habría llamado.'),
    'mixed': ('si', 'B2', 'Gram 15.3.6', 'Si hubiera ganado más dinero, ahora estaría en Hawái.'),
    'de_inf': ('si', 'C2', 'Gram 15.3.6', 'De haberlo imaginado, no te lo habría dicho.'),
    'suspended': ('si', 'C1', 'Gram 15.3.6 / Func 3.8', '¡Ay, si me llamara...!'),
    'y_si': ('si', 'B2', 'Func 4.13', '¿Y si + imperf. subj.?'),
}
