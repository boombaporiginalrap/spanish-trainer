"""ser / estar chips, PCIC Gramática 12.1 «Verbos copulativos o atributivos» (A1–C2) and the Nociones generales.

A use is chipped only when spaCy and Stanza agree on the lemma (ser / estar) and, for ser / estar + attribute,
both parsers make the verb the copula ('cop') of the same word. Each template is one PCIC item (REFS)."""
import re
from gcore import lemma_agreed, heads_agree

REFS = {
    'se_ident': 'PCIC A1 12.1 «Ser sin adjetivo. Identificativo: Soy Elena» «Pertenencia a una clase (origen, profesión…): Soy español. Soy estudiante» «Identificación con sustantivos y pronombres: Es él»; A2 «Posesión: Es mi libro»',
    'se_qty': 'PCIC A2 12.1 «Cantidades y precios: Somos tres»',
    'se_time': 'PCIC A1 12.1 «Localización temporal: Es lunes»; A2 9.1.2 «Eran las cinco»; B1 «Construcciones impersonales: Es de noche. Es tarde.»',
    'se_from': 'PCIC Nociones A1 3.8 «ser de: Soy de Sevilla»',
    'se_mat': 'PCIC Nociones A2 «ser de [material]: La camisa es de algodón. La mesa es de cristal.»',
    'se_event': 'PCIC B2 12.1 «Localización de sucesos o acontecimientos: La cita es en el cine Callao. / El cine está en la plaza de Callao»',
    'se_causa': 'PCIC A2 12.1 «Causa (con por): Es por tu culpa»',
    'se_fin': 'PCIC A2 12.1 «Finalidad: Es para escribir»',
    'se_adj': 'PCIC A2 12.1 «Adjetivos que solo pueden ir con ser: Luis es sincero»; B2 «regla general: Es delgado. / Está delgado.»',
    'se_imp': 'PCIC B1 12.1 «Construcciones frecuentes con sujeto oracional: Es una pena que no vengan a la fiesta»; Nociones A2 «ser ~ verdad/probable»',
    'se_pas': 'PCIC B2 12.1 «Pasiva de acción: Las puertas fueron abiertas a las 10»',
    'se_cambio': 'PCIC B2 12.1 «Adjetivos que pueden ir con ser y estar: cambio de significado: listo, verde»',
    'es_loc': 'PCIC A1 12.1 «Estar sin adjetivo. Localización espacial: Está aquí»; B2 «El cine está en la plaza de Callao»',
    'es_bien': 'PCIC A1 12.1 «Criterio distribucional, con adverbios de modo: bien / mal. Está bien / mal.»',
    'es_adj': 'PCIC A2 12.1 «Estar + adjetivo: adjetivos que solo pueden ir con estar: Está contento»; B2 «regla general: Es delgado. / Está delgado.»',
    'es_res': 'PCIC B2/C1 12.1 «Pasiva de resultado … Está limpio» «Las puertas estarán abiertas»; Nociones A1 «estar ~ abierto/cerrado», A2 «estar sentado»',
    'es_a': 'PCIC A2 12.1 «estamos a / estamos en» «Tiempo meteorológico: Estamos a tres grados»; B1 «Cantidades y precios fluctuantes: El euro está a…»; Nociones B1 «estar a + [número] ~ metros/kilómetros»',
    'es_de': 'PCIC B1 12.1 «Profesión eventual: Está de médico en La Paz»; Nociones A2 «estar de pie», B1 «estaré de vacaciones»',
    'es_para': 'PCIC C1 12.1 «Estar sin adjetivo. Con para: Está para salir [a punto de]» «Con por: Están por salir [acción sin realizar]»',
}

ADV = {'muy', 'tan', 'más', 'menos', 'bastante', 'poco', 'demasiado', 'ya', 'todavía', 'aún', 'no', 'siempre', 'nunca',
       'también', 'tampoco', 'algo', 'súper', 'medio', 'un', 'bien', 'realmente', 'totalmente', 'completamente',
       'super', 'tremendamente', 'casi', 'como', 'muchísimo', 'mucho', 'sumamente', 'igual', 're'}
PLACE_ADV = {'aquí', 'allí', 'ahí', 'acá', 'allá', 'cerca', 'lejos', 'arriba', 'abajo', 'adentro', 'afuera', 'dentro',
             'fuera', 'enfrente', 'atrás', 'delante', 'detrás', 'encima', 'debajo', 'donde', 'dónde'}
BIEN = {'bien', 'mal', 'regular', 'perfecto', 'genial', 'fatal'}
DAYS = {'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo', 'tarde', 'temprano', 'pronto',
        'hora', 'mediodía', 'medianoche', 'noche', 'día', 'invierno', 'verano', 'primavera', 'otoño', 'navidad'}
MATERIAL = {'madera', 'piel', 'plástico', 'metal', 'tela', 'papel', 'cristal', 'algodón', 'lana', 'seda', 'oro', 'plata',
            'cuero', 'vidrio', 'hierro', 'acero', 'piedra', 'cerámica', 'barro', 'lino', 'mármol', 'cobre', 'bronce',
            'porcelana', 'cartón', 'aluminio', 'nailon', 'poliéster', 'goma'}
EVENTS = {'fiesta', 'reunión', 'cita', 'concierto', 'boda', 'clase', 'examen', 'cena', 'almuerzo', 'comida', 'partido',
          'entrevista', 'ceremonia', 'evento', 'cumpleaños', 'misa', 'funeral', 'velorio', 'conferencia', 'taller',
          'función', 'obra', 'presentación', 'exposición', 'feria', 'graduación', 'celebración', 'junta', 'curso',
          'desayuno', 'carrera', 'competencia', 'audiencia', 'juicio', 'consulta', 'ensayo', 'show', 'festival'}
CAMBIO = {'listo': ('clever', 'ready'), 'lista': ('clever', 'ready'), 'listos': ('clever', 'ready'), 'listas': ('clever', 'ready'),
          'verde': ('green', 'unripe / not ready'), 'verdes': ('green', 'unripe / not ready')}
IMP_ADJ = {'importante', 'necesario', 'posible', 'imposible', 'probable', 'improbable', 'mejor', 'peor', 'normal',
           'lógico', 'natural', 'raro', 'extraño', 'increíble', 'fácil', 'difícil', 'bueno', 'malo', 'verdad', 'cierto',
           'evidente', 'obvio', 'claro', 'urgente', 'conveniente', 'útil', 'preferible', 'justo', 'curioso', 'triste',
           'pena', 'lástima', 'una', 'un', 'hora', 'momento', 'increíble', 'esencial', 'fundamental', 'imprescindible',
           'interesante', 'emocionante', 'peligroso', 'complicado', 'injusto', 'ridículo', 'absurdo', 'suficiente',
           'vergüenza', 'milagro', 'casualidad'}


LOC_P = {'en', 'entre', 'sobre', 'bajo', 'dentro', 'fuera', 'cerca', 'lejos', 'frente', 'detrás', 'delante', 'encima', 'debajo', 'junto', 'al'}
ABSTRACT = {'contacto', 'desacuerdo', 'cierto', 'forma', 'peligro', 'riesgo', 'duda', 'paz', 'deuda', 'crisis', 'venta',
            'camino', 'marcha', 'juego', 'serio', 'orden', 'condiciones', 'proceso', 'espera', 'contra', 'medio', 'manos',
            'lugar', 'situación', 'momento', 'punto', 'fase', 'etapa', 'mundo', 'nube', 'luna', 'boca', 'mente', 'cabeza',
            'lista', 'tema', 'nivel', 'plan', 'línea', 'mira', 'cuenta', 'derecho', 'buenas', 'malas', 'deuda', 'pie', 'blanco'}


def q(w):
    return '«' + w + '»'


def span(s, T, a, b):
    return s[T[a].start:T[b].start + len(T[b].text)]


def cop_head(t, T):
    """the attribute word when both parsers make t its copula"""
    m = t.st_main()
    if not m or t.sp_dep != 'cop' or m['dep'] != 'cop':
        return None
    return heads_agree(t, T)


def deps_of(T, h, dep):
    out = []
    for k, x in enumerate(T):
        if x.sp_head == h and x.sp_dep == dep and x.st and x.st[0]['dep'] == dep and x.st[0].get('head_tok') == h:
            out.append(k)
    return out


def first_after(T, j):
    """first token after T[j] that is not a clitic-free modifier (muy, ya, no…)"""
    k = j + 1
    while k < len(T) and T[k].low in ADV and not (T[k].low == 'bien' and (k + 1 >= len(T) or T[k + 1].pos() not in ('ADJ',))):
        k += 1
    return k


def r_serestar(s, T, prev, add, REVIEW, STATS):
    for j, t in enumerate(T):
        L = lemma_agreed(t)
        if L not in ('ser', 'estar'):
            continue
        w = t.text
        P = cop_head(t, T)
        k = first_after(T, j)
        nxt = T[k] if k < len(T) else None
        if L == 'estar':
            # estar + gerund is the verb + verb chip; estar as passive / auxiliary handled below
            if nxt is not None and nxt.feat('VerbForm') == 'Ger':
                continue
            if nxt is not None and nxt.low in BIEN and (k + 1 >= len(T) or T[k + 1].pos() != 'ADJ'):
                add(s, 'ser-estar', f"{q(span(s, T, j, k))}: «bien / mal» go with estar (Está bien / mal).", 'es_bien')
                continue
            if nxt is not None and (nxt.low in PLACE_ADV or nxt.low == 'en' and P is None and k + 2 < len(T) and T[k + 1].pos() in ('DET', 'PROPN') and T[k + 1].low != 'lo' and T[k + 2].low not in ABSTRACT and T[k + 1].low not in ABSTRACT):
                add(s, 'ser-estar', f"{q(w)} (estar): where someone or something is (Está aquí. El cine está en la plaza de Callao).", 'es_loc')
                continue
            if nxt is not None and nxt.low == 'a' and k + 1 < len(T) and T[k + 1].low != 'medio' and (T[k + 1].low.isdigit() or T[k + 1].pos() == 'NUM' or T[k + 1].low in DAYS):
                add(s, 'ser-estar', f"{q(span(s, T, j, k + 1))}: estar a + a number or date = the temperature, distance, price or date at the moment (Estamos a tres grados. El euro está a…).", 'es_a')
                continue
            if nxt is not None and nxt.low == 'de' and k + 1 < len(T) and T[k + 1].low in ('pie', 'vacaciones', 'viaje', 'médico', 'médica', 'guardia', 'turno', 'camarero', 'camarera', 'profesor', 'profesora', 'telefonista'):
                add(s, 'ser-estar', f"{q(span(s, T, j, k + 1))}: estar de + noun = a temporary situation or job (Está de médico en La Paz. Estaré de vacaciones. Estar de pie).", 'es_de')
                continue
            if nxt is not None and nxt.low in ('para', 'por') and not (nxt.low == 'para' and j > 0 and T[j - 1].low in ('no', 'ya')) and not any(T[x].low == 'no' for x in range(max(0, j - 2), j)) and k + 1 < len(T) and T[k + 1].feat('VerbForm') == 'Inf' and T[k + 1].isverb():
                m = 'about to …' if nxt.low == 'para' else 'still to be done / thinking of doing …'
                add(s, 'ser-estar', f"{q(span(s, T, j, k + 1))}: estar {nxt.low} + infinitive = {m} (Está para salir. Están por salir).", 'es_para')
                continue
            if P is not None and P > j:
                p = T[P]
                case = [T[c].low for c in deps_of(T, P, 'case')]
                if case and case[0] in LOC_P and p.low not in ABSTRACT and (p.pos() == 'PROPN' or p.low in ('casa', 'clase', 'cama', 'misa') or deps_of(T, P, 'det') and not any(T[d].low == 'lo' for d in deps_of(T, P, 'det'))):
                    if not (p.low == 'casa' and re.search(r'\b(pase|pasen|adelante|bienvenid[oa]s?)\b', s.lower())):
                        add(s, 'ser-estar', f"{q(w)} (estar): where someone or something is (Está aquí. El cine está en la plaza de Callao).", 'es_loc')
                    continue
                if p.feat('VerbForm') == 'Part' and p.pos() in ('VERB', 'ADJ') and p.low[:-1] not in ('dispuest', 'encantad', 'equivocad'):
                    add(s, 'ser-estar', f"{q(span(s, T, j, P))}: estar + participle = the state that results from an action (Está limpio. Las puertas están abiertas).", 'es_res')
                elif p.pos() == 'ADJ':
                    if p.low in CAMBIO:
                        a, b = CAMBIO[p.low]
                        add(s, 'ser-estar', f"{q(span(s, T, j, P))}: with estar, «{p.low}» = {b}; with ser it means {a} (listo, verde change meaning).", 'se_cambio')
                    else:
                        add(s, 'ser-estar', f"{q(span(s, T, j, P))} (estar + adjective): how someone or something is at that moment, or after a change, not what they are like in general (Está contento. Está delgado / Es delgado).", 'es_adj')
            continue
        # ---------------- ser
        if t.sp_dep in ('aux', 'aux:pass') and t.st and t.st[0]['dep'] in ('aux', 'aux:pass') and 'pass' in t.sp_dep + t.st[0]['dep']:
            h = heads_agree(t, T)
            if h is not None and h > j and T[h].feat('VerbForm') == 'Part' and T[h].pos() == 'VERB' and not T[h].low.startswith('conocid') and any(x.st and x.st[0]['dep'] == 'obl:agent' and x.st[0].get('head_tok') == h for x in T):
                add(s, 'ser-estar', f"{q(span(s, T, j, h))}: ser + participle = passive: the action done to the subject (Las puertas fueron abiertas a las 10).", 'se_pas')
            continue
        if nxt is not None and nxt.low in ('de', 'en', 'por', 'para') and k + 1 < len(T):
            c = nxt.low
            m = k + 1
            while m < len(T) and m < k + 4 and T[m].pos() in ('DET',) or m < len(T) and T[m].low in ('mi', 'tu', 'su', 'mis', 'tus', 'sus', 'nuestro', 'nuestra'):
                m += 1
            if m >= len(T):
                continue
            p = T[m]
            if c == 'de' and p.low in ('noche', 'día', 'madrugada') and m == k + 1:
                add(s, 'ser-estar', f"{q(span(s, T, j, m))}: time of day uses ser (Es de noche. Es tarde).", 'se_time')
            elif c == 'de' and p.low in MATERIAL and m == k + 1:
                add(s, 'ser-estar', f"{q(span(s, T, j, m))}: ser de + material = what something is made of (La camisa es de algodón).", 'se_mat')
            elif c == 'de' and m == k + 1 and (p.pos() == 'PROPN' or p.sp_pos == 'PROPN' and p.text[:1].isupper() or p.low in ('aquí', 'allí', 'acá', 'allá')):
                add(s, 'ser-estar', f"{q(span(s, T, j, m))}: ser de + place = where someone or something is from (Soy de Sevilla).", 'se_from')
            elif c == 'en' and p.low not in ABSTRACT and any(x.low in EVENTS or (x.sp_lemma or '').lower() in EVENTS for x in T[max(0, j - 4):j]) and p.pos() in ('NOUN', 'PROPN'):
                add(s, 'ser-estar', f"{q(w)} (ser): where an event takes place uses ser; where a thing or person is uses estar (La cita es en el cine Callao. / El cine está en la plaza de Callao).", 'se_event')
            elif c == 'por' and p.pos() in ('NOUN', 'PRON') and m <= k + 2 and p.low not in ('nada', 'noches', 'mañanas', 'tardes', 'semana', 'vez', 'ahora', 'eso', 'esto', 'mí') and p.low not in DAYS:
                add(s, 'ser-estar', f"{q(span(s, T, j, m))}: ser + por = the cause (Es por tu culpa).", 'se_causa')
            elif c == 'para' and p.feat('VerbForm') == 'Inf' and p.isverb() and m == k + 1 and not p.low.endswith('se'):
                add(s, 'ser-estar', f"{q(span(s, T, j, m))}: ser + para + infinitive = what something is for (Es para escribir).", 'se_fin')
            continue
        if P is None or P < j:
            if nxt is not None and nxt.low in ('tarde', 'temprano', 'pronto') and (k + 1 >= len(T) or T[k + 1].text in (',', '.', ';', '!', '?', 'para')):
                add(s, 'ser-estar', f"{q(span(s, T, j, k))}: time of day / earliness uses ser (Es tarde. Es de noche).", 'se_time')
            continue
        p = T[P]
        case = [T[c].low for c in deps_of(T, P, 'case')]
        if p.low in CAMBIO and p.pos() == 'ADJ':
            a, b = CAMBIO[p.low]
            add(s, 'ser-estar', f"{q(span(s, T, j, P))}: with ser, «{p.low}» = {a}; with estar it means {b} (listo, verde change meaning).", 'se_cambio')
            continue
        if case:
            continue
        pos = p.pos()
        clause_subj = any(c > P and (T[c].feat('VerbForm') == 'Inf' or any(T[x].low == 'que' for x in deps_of(T, c, 'mark'))) for c in deps_of(T, P, 'csubj'))
        if clause_subj and (pos == 'ADJ' or p.low in IMP_ADJ):
            add(s, 'ser-estar', f"{q(span(s, T, j, P))} + que / infinitive: ser + adjective or noun to judge a whole idea (Es una pena que no vengan a la fiesta).", 'se_imp')
        elif pos == 'NUM' and p.low not in ('uno', 'una', 'un') and not (P > 0 and T[P - 1].low in ('el', 'la', 'los', 'del')) or pos == 'NUM' and j + 1 < len(T) and T[j + 1].low in ('las', 'la') and P == j + 2:
            if j + 1 < len(T) and T[j + 1].low in ('las', 'la'):
                add(s, 'ser-estar', f"{q(span(s, T, j, P))}: the time uses ser (Eran las cinco).", 'se_time')
            else:
                add(s, 'ser-estar', f"{q(span(s, T, j, P))}: ser + a number = how many (Somos tres).", 'se_qty')
        elif pos in ('NOUN', 'PRON', 'PROPN'):
            if p.low in DAYS and p.low not in ('día', 'noche', 'hora'):
                add(s, 'ser-estar', f"{q(span(s, T, j, P))}: days and times use ser (Es lunes).", 'se_time')
            else:
                add(s, 'ser-estar', f"{q(span(s, T, j, P))}: ser + a noun or pronoun = who or what someone or something is (Soy Elena. Soy estudiante. Es mi libro. Es él).", 'se_ident')
        elif pos == 'ADJ':
            if p.feat('VerbForm') == 'Part':
                continue  # «es conocido», «fue publicado»: adjective or passive, the parsers can't tell
            add(s, 'ser-estar', f"{q(span(s, T, j, P))} (ser + adjective): what someone or something is like, a characteristic (Luis es sincero. Es delgado / Está delgado).", 'se_adj')
