"""Object pronouns: lo/la/los/las, le/les, se lo, position of the pronoun, se me olvidó.

Every explanation is one of the cases the Instituto Cervantes PCIC lists (references next to each
template). A pronoun gets a chip only when spaCy and Stanza agree on what it is attached to and the
verb's lemma is confirmed by verbecc; anything else goes to REVIEW and gets no chip.
"""
import re
from gcore import heads_agree, lemma_agreed, analyses

ACC = {'lo', 'la', 'los', 'las'}
DAT = {'le', 'les'}
CLITICS = ACC | DAT | {'me', 'te', 'se', 'nos', 'os'}

EN = {'lo': 'it / him / you (usted)', 'la': 'it / her / you (usted)', 'los': 'them / you all',
      'las': 'them / you all (women)', 'le': 'him, her, you (usted) or it', 'les': 'them or you all'}
EN_TO = {'le': 'to / for him, her, you (usted) or it', 'les': 'to / for them or you all'}

# PCIC A2 9.x / B1-C2 12.1 «Perífrasis verbales» (the verb before the infinitive / gerund, with the
# word that links them). PCIC A2 7.1.2 / B1 7.1.2: the pronoun can go before the first verb or on the end.
PERIPH_INF = {('ir', 'a'), ('acabar', 'de'), ('empezar', 'a'), ('comenzar', 'a'), ('volver', 'a'), ('poder', ''),
              ('tener', 'que'), ('soler', ''), ('dejar', 'de'), ('ponerse', 'a'), ('poner', 'a'), ('deber', ''),
              ('deber', 'de'), ('llegar', 'a'), ('acabar', 'por'), ('echar', 'a'), ('venir', 'a'), ('haber', 'de'),
              ('terminar', 'de')}
PERIPH_GER = {'estar', 'seguir', 'ir', 'venir', 'andar', 'terminar', 'llevar'}
# PCIC A2 7.1.2 «Enclítico obligatorio con hay que»; B1 7.1.2 «Conviene aprenderlo / *Lo conviene aprender»
ENCL_ONLY = {'convenir', 'lamentar', 'sentir'}

# PCIC A1/A2 7.1.3 experimentante «con gustar», «con verbos como interesar, encantar»
EXPER = {'gustar', 'encantar', 'interesar', 'importar', 'molestar', 'preocupar', 'apetecer', 'fascinar',
         'sorprender', 'extrañar', 'fastidiar', 'agradar', 'disgustar', 'apasionar', 'alegrar', 'emocionar',
         'pesar', 'parecer', 'convenir', 'faltar', 'sobrar', 'costar', 'bastar', 'doler', 'entusiasmar',
         'enojar', 'enfadar', 'irritar', 'inquietar', 'agobiar', 'ilusionar', 'avergonzar', 'urgir'}
# PCIC B1 15.1.1 «Con locuciones que forman predicados psicológicos con OI: Me da miedo hablar»
FEEL_N = {'miedo', 'pena', 'vergüenza', 'igual', 'risa', 'asco', 'rabia', 'lástima', 'gusto', 'envidia', 'pereza',
          'flojera', 'nervios', 'ganas', 'tristeza', 'alegría', 'coraje', 'curiosidad', 'sueño', 'hambre', 'sed',
          'frío', 'calor', 'ilusión', 'gracia', 'falta', 'mismo', 'angustia', 'terror', 'pánico', 'escalofríos',
          'celos', 'confianza', 'tranquilidad', 'seguridad', 'cosa', 'corte'}
# PCIC A2 12.2.3 «Dativo de recepción o destino: Te doy los ejercicios a ti»; B2 «Le telefoneé»
DEST = {'deber', 'llegar', 'dar', 'decir', 'preguntar', 'pedir', 'mandar', 'enviar', 'traer', 'llevar', 'prestar', 'explicar',
        'contar', 'mostrar', 'enseñar', 'escribir', 'regalar', 'devolver', 'pagar', 'ofrecer', 'recomendar',
        'vender', 'entregar', 'prometer', 'presentar', 'pasar', 'servir', 'contestar', 'responder', 'comentar',
        'sugerir', 'proponer', 'aconsejar', 'hablar', 'telefonear', 'mentir', 'gritar', 'agradecer', 'cobrar',
        'dejar', 'confesar', 'recordar', 'desear', 'dedicar', 'mencionar', 'aclarar', 'repetir', 'indicar',
        'señalar', 'informar_', 'cantar', 'leer', 'dictar', 'transmitir', 'garantizar', 'asegurar', 'confirmar',
        'demostrar', 'exigir', 'reclamar', 'reprochar', 'perdonar', 'conceder', 'facilitar', 'ceder', 'enviar',
        'regalar', 'achacar', 'atribuir', 'avisar', 'sonreír', 'escribir', 'contagiar', 'poner', 'echar', 'tirar',
        'mandar', 'acercar', 'alcanzar', 'pasar', 'recetar', 'inyectar', 'aplicar', 'cambiar', 'devolver',
        'encargar', 'hacer', 'comprar', 'preparar', 'cocinar', 'guardar', 'reservar', 'conseguir', 'buscar',
        'arreglar', 'abrir', 'traducir', 'pedir', 'mostrar', 'firmar', 'ofrecer', 'quitar', 'robar', 'cortar', 'lavar', 'limpiar', 'revisar', 'pintar', 'subir', 'bajar'}
# verbs where «le» is the person something is for (beneficiary): «destino» in PCIC A2 12.2.3
BENEF = {'hacer', 'comprar', 'preparar', 'cocinar', 'guardar', 'reservar', 'conseguir', 'buscar', 'arreglar',
         'abrir', 'traducir', 'firmar', 'cambiar', 'cortar', 'lavar', 'limpiar', 'revisar', 'pintar', 'cantar',
         'leer', 'subir', 'bajar'}
# PCIC A2 12.2.3 «Dativo de separación: Robaron la cartera a muchas personas»
SEPAR = {'robar', 'quitar', 'arrancar'}
# the «le» with these verbs needs a direct object to be a recipient; with none, it is something else
DEST_NEEDS_OBJ = {'pasar', 'poner', 'echar', 'tirar', 'tomar', 'sacar', 'hacer', 'dejar', 'llevar', 'traer',
                  'dar', 'servir', 'cambiar', 'subir', 'bajar', 'cortar', 'abrir', 'buscar', 'alcanzar', 'acercar'}
# PCIC A2 12.2.3 «Dativo posesivo: Le rompieron las gafas a Ana. Me duele la cabeza.»
BODY = set('pie pies mano manos cabeza cara ojo ojos pelo cabello brazo brazos pierna piernas espalda boca diente '
           'dientes muela muelas nariz oreja orejas oído oídos cuello hombro hombros rodilla rodillas dedo dedos uña '
           'uñas estómago barriga panza garganta corazón voz piel labios labio frente tobillo muñeca codo pecho '
           'sangre presión temperatura herida lengua cintura cadera pulmones riñón hígado vista tripa vida'.split())
BELONG = set('camisa chaqueta abrigo zapatos zapato bolso cartera celular teléfono móvil carro coche casa maleta '
             'mochila llaves llave ropa vestido gafas lentes reloj bicicleta computadora ordenador pasaporte '
             'documentos billetera'.split())
# in BODY for finding the owner, but not body parts: the possessive is not ruled out («cambió su vida»)
NOT_BODY = {'vida', 'presión', 'temperatura', 'voz', 'vista', 'herida'}
# verbs that act on the thing itself (break, lose, steal, fix, wash…), so «le» is the owner, not a recipient
DAMAGE = {'romper', 'perder', 'robar', 'quitar', 'rayar', 'manchar', 'arreglar', 'lavar', 'limpiar', 'revisar',
          'abrir', 'cerrar', 'pintar', 'cortar', 'quemar', 'mojar', 'ensuciar', 'destrozar', 'chocar', 'golpear',
          'tocar', 'mirar', 'ver', 'curar', 'vendar', 'operar', 'examinar', 'secar', 'peinar', 'salvar', 'cambiar',
          'agarrar', 'besar', 'apretar', 'pisar', 'morder', 'doler', 'picar', 'arder', 'sangrar', 'temblar',
          'sudar', 'recortar', 'reparar', 'registrar', 'esconder', 'dañar', 'estropear', 'ocupar'}
# PCIC B2 12.2.2 «Leísmo de persona: Vimos a Luis. / Le vimos. / Vimos a Luisa / *Le vimos.
# Frecuente con verbos como ayudar, corresponder, entender. Menos frecuente con llamar, hacer, comprender,
# rodear, estorbar. Poco frecuente con saludar, poner a hacer, penetrar, compadecer, seguir»
LEISMO_V = {'ayudar', 'entender', 'llamar', 'comprender', 'saludar', 'seguir', 'compadecer', 'ver', 'conocer',
            'acompañar', 'invitar', 'visitar', 'esperar', 'felicitar', 'escuchar', 'recoger', 'buscar', 'llevar',
            'traer', 'molestar_', 'convencer', 'atender', 'despertar', 'acompañar', 'saludar', 'recibir', 'oír',
            'extrañar_', 'echar_', 'encontrar', 'notar', 'conocer', 'invitar', 'presentar',
            'interrumpir', 'cuidar', 'tranquilizar', 'animar', 'apoyar', 'avisar', 'contratar', 'atender'}
# PCIC B2 7.1.4 «Se + serie me, te, le: mitigador de la responsabilidad: Se me perdió tu dinero»;
# C1 «valor medio + posesivo: Se me abre la boca»
ACCID = {'olvidar', 'caer', 'perder', 'romper', 'acabar', 'quedar', 'escapar', 'descomponer', 'dañar', 'morir',
         'quemar', 'mojar', 'ir', 'pasar', 'borrar', 'rayar', 'manchar', 'cerrar', 'abrir', 'apagar', 'derramar',
         'soltar', 'desaparecer', 'trabar', 'atorar', 'pegar', 'congelar', 'cortar', 'vaciar', 'desinflar',
         'ensuciar', 'arrugar', 'descargar', 'reventar', 'pinchar', 'torcer', 'hinchar', 'dormir', 'salir',
         'estropear', 'olvidarse', 'complicar', 'enfriar', 'agotar', 'terminar', 'parar', 'bloquear', 'colgar',
         'atascar', 'caerse', 'perderse', 'romperse', 'acabarse', 'quebrar', 'doblar', 'deshacer', 'desatar',
         'resbalar', 'cansar', 'nublar', 'subir', 'bajar', 'llenar', 'secar', 'mezclar', 'pudrir'}
# PCIC B1 7.1.3 [México, Centroamérica y Chile] «Pronombre le muchas veces enclítico y usado únicamente como
# enfático: ¡Ándale!, ¿Qué le haces?»
EMPH_LE = {'ándale', 'ándele', 'ándenle', 'órale', 'órele', 'híjole', 'pásale', 'pásele', 'pásenle', 'éntrale',
           'éntrele', 'cáele', 'apúrale', 'apúrele', 'córrele', 'síguele', 'sígale', 'dale_'}
SE_IMPERS_LE = {'ver', 'entender', 'oír', 'notar', 'considerar', 'conocer', 'nombrar', 'respetar', 'tratar',
                'acusar', 'llamar', 'educar', 'asustar', 'agradecer'}
COPULA = {'ser', 'estar', 'parecer'}
PASARLA = {'bien', 'mal', 'genial', 'increíble', 'fatal', 'súper', 'super', 'bomba', 'padre', 'chévere', 'bárbaro',
           'de', 'muy', 'tan', 'mejor', 'peor', 'excelente', 'divino', 'rico', 'lindo', 'bonito', 'fenomenal',
           'horrible', 'pésimo', 'regular', 'estupendo', 'maravilla', 'en'}

# ------------------------------------------------------------------ PCIC references for each template
REFS = {
    'do': 'PCIC A2 Gramática 12.2.2 / 7.1.2 «Vi al ladrón. / Lo vi.»',
    'pasarla': 'PCIC A2 Gramática 7.1.2 [Hispanoamérica] «La pasamos bien»',
    'leismo': 'PCIC B2 Gramática 12.2.2 «Leísmo de persona: Vimos a Luis. / Le vimos. / Vimos a Luisa / *Le vimos»',
    'se_le_ve': 'PCIC C2 Gramática 7.1.5 «Se le ve bien. / *Se lo ve bien.»',
    'dest': 'PCIC A2 Gramática 12.2.3 «Dativo de recepción o destino: Te doy los ejercicios a ti»',
    'telefonear': 'PCIC B2 Gramática 12.2.3 «Le telefoneé. / *Lo telefoneé.»',
    'separ': 'PCIC A2 Gramática 12.2.3 «Dativo de separación: Robaron la cartera a muchas personas»',
    'poses': 'PCIC A2 Gramática 12.2.3 «Dativo posesivo: Le rompieron las gafas a Ana. Me duele la cabeza.»',
    'poses_body': 'PCIC B1 Gramática 5 Los posesivos «Sustitución obligatoria del posesivo por un pronombre (dativo posesivo) con posesión inalienable en general: Le cortaron el pelo al cero. / *Cortaron su pelo al cero.»',
    'poses_obj': 'PCIC B1 Gramática 5 Los posesivos «Sustitución del posesivo por un pronombre (dativo posesivo): ¿Te hago la cama? Me han reparado el coche.»; C2 Gramática 7.1.4 «Dativo posesivo: matices enfáticos en la aparición del posesivo: Se hace la cama. / Se hace su cama.»',
    'exper': 'PCIC A2 Gramática 7.1.3 «experimentante semántico, pero no sujeto gramatical, con verbos como interesar, encantar»',
    'exper_loc': 'PCIC B1 Gramática 15.1.1 «locuciones que forman predicados psicológicos con OI: Me da miedo hablar»',
    'emph': 'PCIC B1 Gramática 7.1.3 [México, Centroamérica y Chile] «le … usado únicamente como enfático: ¡Ándale!»',
    'happen': 'PCIC Funciones B1 «¿Qué te pasa?»; B1 «no sé qué le pasa»',
    'neutral': 'PCIC C1 Gramática 7.1.3 «Valor neutro del pronombre le: No le hagas caso a lo que piensen. ¡Qué le vamos a hacer!»',
    'selo': 'PCIC A2 Gramática 7.1.3 «Sustitución de le / les por se ante pronombre átono de OD»; B1 7.1.4 «Se lo doy»',
    'accid': 'PCIC B2 Gramática 7.1.4 «Se + serie me, te, le: mitigador de la responsabilidad: Se me perdió tu dinero»',
    'encl': 'PCIC A2 Gramática 7.1.2 «lo escribo / escríbelo / escribirlo / escribiéndolo»',
    'imp': 'PCIC B1 Gramática 9.3 «díselo, dámelas» / «Imperativo negativo … proclisis de los pronombres: No te vayas»',
    'periph': 'PCIC A2 Gramática 7.1.2 «Voy a verlo. / Lo voy a ver.» «Puedo hacerlo. / Lo puedo hacer.»; B1 «Empiezo a entenderlo. / Lo empiezo a entender.»',
    'hay_que': 'PCIC A2 Gramática 7.1.2 «Enclítico obligatorio con hay que: *Lo hay que hacer»',
    'encl_only': 'PCIC B1 Gramática 7.1.2 «Restricciones: siempre enclíticos: Conviene aprenderlo. / *Lo conviene aprender»',
    'order': 'PCIC B1 Gramática 7.1.5 «OI + OD: Te las di. Me lo dio.»; B2 «(se) + 2.ª + 1.ª + 3.ª persona: Se me perdió / *Me se perdió»',
}


def q(w):
    return '«' + w + '»'


def items(T):
    """(token index, clitic form, attached?, stanza word) for every object pronoun in the line."""
    out = []
    for i, t in enumerate(T):
        if t.low in CLITICS and t.sp_pos == 'PRON' and len(t.st) == 1 and t.st[0]['upos'] == 'PRON':
            out.append((i, t.low, False, t.st[0]))
        elif len(t.st) > 1 and t.st[0]['upos'] in ('VERB', 'AUX'):
            for x in t.st[1:]:
                if x['upos'] == 'PRON' and x['text'].lower() in CLITICS:
                    out.append((i, x['text'].lower(), True, x))
    return out


def enc_analysis(t):
    """for a verb with attached pronouns: (lemma, set of moods/forms) when Stanza's split and verbecc's
    split agree on the pronouns and the lemma, else None"""
    cl = tuple(x['text'].lower() for x in t.st[1:] if x['upos'] == 'PRON')
    res = {}
    for L in {t.st[0]['lemma'], (t.sp_lemma or '').lower()}:
        an = [a for a in analyses(t, L) if a[-1] == cl]
        if an:
            res[L] = an
    if len(res) != 1:
        return None
    L, an = next(iter(res.items()))
    return L, {a[1] for a in an}, an


def kids(T, v):
    """(dep, token index) of the dependents of T[v] in either parser"""
    out = set()
    for k, t in enumerate(T):
        if k == v:
            continue
        if t.sp_head == v:
            out.add((t.sp_dep, k))
        for x in t.st:
            if x.get('head_tok') == v and x['head_tok'] != k:
                out.add((x['dep'], k))
    for x in T[v].st[1:]:
        out.add((x['dep'], v))
    return out


def kids_both(T, v):
    """(dep, token) dependents of T[v] on which spaCy and Stanza agree"""
    out = set()
    for k, t in enumerate(T):
        if k != v and t.sp_head == v and any(x.get('head_tok') == v and x['dep'] == t.sp_dep for x in t.st):
            out.add((t.sp_dep, k))
    return out


def objects(T, v, skip, both=False):
    """direct objects of T[v] other than the pronoun itself: nouns, clauses, accusative pronouns"""
    out = []
    for d, k in (kids_both(T, v) if both else kids(T, v)):
        if k == skip:
            continue
        if d == 'obj' and (T[k].sp_pos in ('NOUN', 'PROPN', 'PRON', 'NUM', 'ADJ', 'DET') or k == v):
            out.append(k)
        if d in ('ccomp', 'xcomp') and T[k].isverb() and T[k].feat('VerbForm') == 'Fin':
            out.append(k)
    # an accusative pronoun on the same verb
    for x in T[v].st[1:]:
        if x['text'].lower() in ACC:
            out.append(v)
    return out


def definite_body(T, v, L=None, deps_ok=('obj', 'nsubj')):
    """«le … las gafas»: a body part (or, with a verb that acts on the thing, a belonging) with a
    definite article, as object (or subject of doler)"""
    for d, k in kids(T, v):
        if d not in deps_ok or k == 0 or T[k - 1].low not in ('el', 'la', 'los', 'las'):
            continue
        if k + 1 < len(T) and T[k + 1].low == 'de':
            continue  # «la mano de obra»
        if T[k].low in BODY and (L in DAMAGE or L not in DEST):
            return T[k].text
        if T[k].low in BELONG and L in DAMAGE:
            return T[k].text
    return None


def finite_gov(T, i, v):
    """for a pronoun at i placed before a verb group ending in the non-finite T[v]: the finite verb in
    between and the word linking it to T[v] (lo voy a ver -> (voy, 'a')); else None"""
    for k in range(i + 1, v):
        if T[k].isverb() and T[k].feat('VerbForm') == 'Fin':
            link = ' '.join(t.low for t in T[k + 1:v])
            return k, link
    return None


def left_gov(T, v):
    """for a non-finite verb T[v] (with pronouns on its end): the finite verb right before it and the
    linking word (puedo hacerlo -> (puedo, ''))"""
    for k in range(v - 1, max(-1, v - 4), -1):
        if T[k].isverb() and T[k].feat('VerbForm') == 'Fin':
            link = ' '.join(t.low for t in T[k + 1:v])
            if link in ('', 'a', 'de', 'que', 'por'):
                return k, link
            return None
        if T[k].text in (',', '.', ';', ':', '?', '!'):
            return None
    return None


def periph_ok(L, link, vf):
    if vf == 'Inf':
        return (L, link) in PERIPH_INF
    if vf == 'Ger':
        return link == '' and L in PERIPH_GER
    return False


def person_of(T, k):
    p = T[k].feat('Person')
    return p


def r_pron(s, T, prev, add, REVIEW, STATS):
    its = items(T)
    if not its:
        return
    W = [t.low for t in T]
    for n, (i, form, att, x) in enumerate(its):
        t = T[i]
        # ---- which verb the pronoun belongs to
        if att:
            ea = enc_analysis(t)
            if not ea:
                if form in ACC | DAT:
                    REVIEW['pron-unparsed'].append([s, t.text])
                continue
            L, moods, an = ea
            v = i
        else:
            if form in ACC and is_article(T, i):
                continue
            v = heads_agree(t, T)
            if v is None or not T[v].isverb():
                # a pronoun placed before a verb belongs to that verb (group): «lo tenga que hablar»
                k = i + 1
                while k < len(T) and T[k].low in CLITICS and T[k].sp_pos == 'PRON':
                    k += 1
                v = k if k < len(T) and T[k].isverb() else None
            if v is None:
                if form in ACC | DAT:
                    REVIEW['pron-head'].append([s, t.text])
                continue
            # «No le quiero quitar más tiempo»: parsers sometimes hang the pronoun on the first verb;
            # the pronoun belongs to the infinitive / gerund that follows it
            if T[v].feat('VerbForm') == 'Fin' and v > i:
                for k in range(v + 1, min(len(T), v + 3)):
                    if T[k].isverb() and T[k].feat('VerbForm') in ('Inf', 'Ger') and \
                            all(T[m].low in ('a', 'de', 'que') for m in range(v + 1, k)):
                        v = k
                        break
                    if T[k].low not in ('a', 'de', 'que'):
                        break
            L = lemma_agreed(T[v])
            if not L:
                if form in ACC | DAT:
                    REVIEW['pron-lemma'].append([s, t.text])
                continue
            moods = {T[v].feat('VerbForm')}
        V = T[v].text
        # pronoun cluster around this one (se lo, se me…)
        if att:
            cl = [y['text'].lower() for y in t.st[1:] if y['upos'] == 'PRON']
            pos = cl.index(form) if form in cl else 0
            before = cl[:pos]
            after = cl[pos + 1:]
        else:
            before = [W[i - 1]] if i > 0 and W[i - 1] in CLITICS and T[i - 1].sp_pos == 'PRON' else []
            after = [W[i + 1]] if i + 1 < len(T) and W[i + 1] in CLITICS and T[i + 1].sp_pos == 'PRON' else []

        # ======================================================== lo / la / los / las
        if form in ACC:
            case_ok = x['f'].get('Case') == 'Acc' and (att or t.sp_f.get('Case') in ('Acc', None))
            if not case_ok:
                REVIEW['acc-case'].append([s, t.text])
                continue
            if not att and is_article(T, i):
                continue
            if L in COPULA:
                continue  # «Lo soy»: lo stands for an attribute (lo-neut rule)
            if form == 'la' and L == 'pasar':
                nxt = W[i + 1] if not att and i + 1 < len(T) and i + 1 != v else (W[v + 1] if v + 1 < len(T) else '')
                if not att:
                    nxt = W[v + 1] if v + 1 < len(T) else ''
                if nxt in PASARLA:
                    add(s, 'lo-le', f"{q(t.text if not att else V)}: «pasarla bien / mal» = to have a good / bad time. "
                        f"Latin America says «la pasamos bien»; Spain says «lo pasamos bien».", 'pasarla')
                    continue
            se_dat = 'se' in before
            if att:
                msg = f"{q(V)}: -{form} = {EN[form]}, the direct object of {q(L)}. lo, la, los, las stand for the direct object (Vi al ladrón → Lo vi)."
            else:
                sp_ = s[T[i].start:T[v].start + len(T[v].text)] if i < v <= i + 3 else t.text
                msg = f"{q(sp_)}: «{t.text.lower()}» = {EN[form]}, the direct object of {q(L)}. lo, la, los, las stand for the direct object (Vi al ladrón → Lo vi)."
            add(s, 'lo-le', msg, 'do')
            STATS['pron-do'] += 1
            if se_dat:
                selo(s, T, i, v, form, att, L, V, add, REVIEW)
        # ======================================================== le / les
        elif form in DAT:
            r_le(s, T, i, v, form, att, L, V, before, x, add, REVIEW, STATS)
        # ======================================================== se me / se te / se nos (accidental)
        if form == 'se' and after and after[0] in ('me', 'te', 'nos', 'os', 'le', 'les'):
            accid(s, T, i, v, att, L, V, after[0], add, REVIEW)
    # ---- position of the pronoun(s): once per verb
    done = set()
    for i, form, att, x in its:
        if i in done:
            continue
        done.add(i)
        position(s, T, i, att, add, REVIEW)


def selo(s, T, i, v, form, att, L, V, add, REVIEW):
    """«se lo»: se = le/les only if it cannot be reflexive here: 1st/2nd person verb (me lo, te lo would be
    the reflexive), or a giving / telling verb"""
    fin = v
    if not att and T[v].feat('VerbForm') in ('Inf', 'Ger'):
        g = finite_gov(T, i, v)
        if g:
            fin = g[0]
    elif att:
        g = left_gov(T, v)
        if g:
            fin = g[0]
    p = T[fin].feat('Person')
    if att and fin == v:
        an = enc_analysis(T[v])
        ps = {a[3] for a in an[2]} if an else set()
        moods = {a[1] for a in an[2]} if an else set()
        if moods == {'Imp'} and ps <= {'2'}:
            p = '2'
    strict = L in {'dar', 'decir', 'explicar', 'contar', 'mostrar', 'enseñar', 'preguntar', 'pedir', 'mandar',
                   'enviar', 'regalar', 'devolver', 'prestar', 'entregar', 'prometer', 'ofrecer', 'recomendar',
                   'vender', 'pagar', 'escribir', 'presentar', 'agradecer', 'cobrar', 'confesar', 'repetir',
                   'aclarar', 'avisar', 'comentar', 'mencionar', 'recordar', 'contestar', 'traducir', 'firmar',
                   'dedicar', 'reprochar', 'perdonar', 'pasar', 'dejar', 'traer', 'llevar', 'hacer', 'preparar',
                   'guardar', 'reservar', 'conseguir', 'arreglar', 'enviar', 'quitar', 'robar'}
    if p in ('1',) or (p == '2' and L not in ('llevar', 'quitar', 'poner', 'comer', 'tomar', 'probar')) or strict:
        if L in ('llevar', 'quitar', 'hacer', 'dejar', 'traer', 'robar', 'guardar', 'pasar') and p not in ('1',):
            REVIEW['se-lo'].append([s, V])
            return
        w = 'se ' + form if not att else V
        add(s, 'se-lo', f"{q(w)} = le / les + {form}: before lo, la, los, las, «le» and «les» change to «se» "
            f"(Le doy el libro → Se lo doy).", 'selo')
    else:
        REVIEW['se-lo'].append([s, V])


def r_le(s, T, i, v, form, att, L, V, before, x, add, REVIEW, STATS):
    W = [t.low for t in T]
    tx = T[i].text if not att else V
    if not att and i < v <= i + 3:
        tx = s[T[i].start:T[v].start + len(T[v].text)]
    if T[v].low in EMPH_LE or (att and T[i].low in EMPH_LE):
        add(s, 'le-no-to', f"{q(tx)}: here «le» adds emphasis only and stands for no one; common in Mexico, Central America "
            f"and Chile (¡Ándale!, ¿Qué le haces?).", 'emph')
        return
    if x['f'].get('Case') not in ('Dat', None) and not att and T[i].sp_f.get('Case') not in ('Dat', None):
        REVIEW['le-case'].append([s, tx])
        return
    # «¡Qué le vamos a hacer!» / «hacer caso»
    if L == 'hacer':
        j = v + 1
        if any(T[k].low == 'caso' for k in range(v + 1, min(len(T), v + 3))):
            add(s, 'le-no-to', f"{q(tx)} … «caso»: «hacerle caso (a alguien / a algo)» = to pay attention to it, to listen to "
                f"someone. «le» is who or what gets the attention; with a thing it is neutral (No le hagas caso a lo que piensen).", 'neutral')
            return
        if re.search(r'\bqué (se )?le (vamos|va|vas|van) a hacer\b', s.lower()):
            add(s, 'le-no-to', f"«qué le vamos a hacer» = oh well, nothing can be done: a set phrase where «le» stands for no one in particular.", 'neutral')
            return
    if 'se' in before and L == 'hacer' and re.search(r'\bqué se le (va|puede) a? ?hacer\b', s.lower()):
        add(s, 'le-no-to', f"«qué se le va a hacer» = oh well, nothing can be done: a set phrase where «le» stands for no one in particular.", 'neutral')
        return
    if 'se' in before:
        if L in SE_IMPERS_LE and not objects(T, v, i) and not any(d in ('nsubj', 'nsubj:pass') for d, k in kids(T, v)):
            add(s, 'lo-le', f"«se {form}» + {q(V)}: with impersonal «se» (one sees, one hears), «{form}» is the person seen or heard, "
                f"in place of lo / {'los' if form == 'les' else 'la'} (Se le ve bien, not «se lo ve bien»).", 'se_le_ve')
            return
        return  # se le cayó: handled by accid()
    objs = objects(T, v, i)
    # experiencer: me gusta, le preocupa, le da miedo
    if L == 'servir' and T[v].feat('Person') == '3' and not objects(T, v, i, both=True):
        add(s, 'le-no-to', f"{q(tx)}: «servir» (= to be useful) works like gustar: what is useful is the subject, and «{form}» "
            f"is who it is useful to ({EN[form]}).", 'exper')
        return
    if L in EXPER and not (L == 'doler' and definite_body(T, v, L)):
        if L in ('faltar', 'sobrar', 'bastar', 'convenir', 'quedar'):
            add(s, 'le-no-to', f"{q(tx)}: {q(L)} works like gustar: what is missing, left over or enough is the subject, and «{form}» "
                f"is who or what it affects ({EN[form]}).", 'exper')
        else:
            add(s, 'le-no-to', f"{q(tx)}: with {q(L)}, «{form}» is the one who feels or experiences it ({EN[form]}); the thing "
                f"that causes the feeling is the subject, as in «Me gusta el cine».", 'exper')
        return
    if L in ('dar', 'hacer', 'caer', 'entrar', 'ir', 'venir', 'quedar', 'sentar'):
        nx = [T[k].low for k in range(v + 1, min(len(T), v + 4))]
        if L in ('dar', 'entrar') and any(w in FEEL_N for w in nx[:3]):
            w = next(w for w in nx if w in FEEL_N)
            add(s, 'le-no-to', f"{q(tx)} … «{w}»: «{L} {w}» names a feeling, and «{form}» is the one who feels it "
                f"({EN[form]}), as in «Me da miedo hablar».", 'exper_loc')
            return
        if L == 'hacer' and nx and nx[0] in ('falta', 'gracia', 'ilusión', 'bien', 'mal', 'daño'):
            add(s, 'le-no-to', f"{q(tx)} … «{L} {nx[0]}»: «{form}» is the one who needs it or is affected by it ({EN[form]}), "
                f"as in «Me da miedo hablar».", 'exper_loc')
            return
        if L in ('caer', 'ir', 'venir', 'quedar', 'sentar') and nx and nx[0] in ('bien', 'mal', 'fatal', 'genial', 'perfecto', 'de', 'muy', 'super', 'súper', 'gordo', 'pesado'):
            add(s, 'le-no-to', f"{q(tx)} with «{L} {nx[0]}»: «{form}» is the one who experiences it ({EN[form]}), "
                f"as in «Eso le sienta mal a cualquiera».", 'exper')
            return
    if L == 'tomar' and any(T[k].low == 'pelo' for k in range(v + 1, min(len(T), v + 4))):
        REVIEW['le-unresolved'].append([s, tx, L])
        return
    body = definite_body(T, v, L)
    if body and (not any(T[k].text == body for k in range(v + 1, len(T)))
                 or (L == 'tener' and any(T[k].low in ('puesto', 'puestos') for k in range(v + 1, len(T))))):
        body = None   # «La vida… cada quien le encuentra su sentido»; «le tengo el ojo puesto» (an idiom)
    if body and body.lower() in BODY and body.lower() not in NOT_BODY:
        add(s, 'le-no-to', f"{q(tx)} … «{body}»: «{form}» says whose {body} it is ({EN[form]}). With the body, Spanish must use "
            f"el / la + «{form}», not a possessive: Le cortaron el pelo al cero, not *Cortaron su pelo al cero.", 'poses_body')
        return
    if body and L not in SEPAR:
        add(s, 'le-no-to', f"{q(tx)} … «{body}»: «{form}» says whose {body} it is ({EN[form]}), in place of a possessive "
            f"(his / her / your). With belongings this is a choice, not a must: Me han reparado el coche / Han reparado mi coche. "
            f"Using the possessive as well adds emphasis (Se hace la cama / Se hace su cama).", 'poses_obj')
        return
    if L in SEPAR:
        add(s, 'le-no-to', f"{q(tx)} with {q(L)}: «{form}» is the person or thing it is taken from ({EN[form]}), as in "
            f"«Robaron la cartera a muchas personas».", 'separ')
        return
    if L in ('pasar', 'ocurrir', 'suceder') and T[v].feat('Person') == '3' and not objects(T, v, i, both=True):
        add(s, 'le-no-to', f"{q(tx)} with {q(L)} (= to happen): «{form}» is the one it happens to ({EN[form]}), as in «¿Qué te pasa?».", 'happen')
        return
    if L == 'dar' and any(T[k].low == 'vueltas' for k in range(v + 1, min(len(T), v + 4))):
        add(s, 'le-no-to', f"{q(tx)} … «vueltas»: «darle vueltas a algo» = to keep turning something over in your mind; "
            f"«le» is the thing you keep thinking about.", 'neutral')
        return
    if L in DEST and not (L in DEST_NEEDS_OBJ and not objects(T, v, i, both=L in ('pasar', 'servir', 'dar'))):
        if L in BENEF:
            extra = ' (or, with comprar, the one you buy it from)' if L == 'comprar' else ''
            add(s, 'le-to', f"{q(tx)} = {EN_TO[form]}: the one it is for{extra}, with {q(L)}.", 'dest')
        elif L == 'telefonear':
            add(s, 'le-to', f"{q(tx)} = {EN_TO[form]}: «telefonear» takes «le» (Le telefoneé, not «lo telefoneé»).", 'telefonear')
        else:
            add(s, 'le-to', f"{q(tx)} = {EN_TO[form]}: the one on the receiving end of {q(L)} (Te doy los ejercicios a ti).", 'dest')
        STATS['le-dest'] += 1
        return
    if L in LEISMO_V and not objs and not (L == 'llamar' and (T[v].feat('Person') not in ('1', '2') or 'atención' in s.lower())):
        lo = 'los' if form == 'les' else 'lo'
        la = 'las' if form == 'les' else 'la'
        if L in ('ayudar', 'entender', 'comprender'):
            tail = f"; with {q(L)}, «{form}» is frequent."
        else:
            tail = f"; for a woman it is «{la}» (Vimos a Luisa → La vimos)."
        add(s, 'lo-le', f"{q(tx)} = {'him / you (usted)' if form == 'le' else 'them / you all'}, the direct object of {q(L)}. "
            f"The textbook pronoun is {lo} / {la}; «{form}» for a man (or men) is also accepted (Vimos a Luis → Le vimos){tail}", 'leismo')
        STATS['leismo'] += 1
        return
    REVIEW['le-unresolved'].append([s, tx, L])


def accid(s, T, i, v, att, L, V, who, add, REVIEW):
    if L not in ACCID:
        return
    # the verb agrees with the thing, not with the person: 3rd person
    p = T[v].feat('Person')
    if p != '3':
        return
    EN_W = {'me': 'me', 'te': 'you', 'nos': 'us', 'os': 'you all', 'le': 'him / her / you (usted)', 'les': 'them / you all'}
    add(s, 'accid', f"«se {who} {V}»: the thing is the subject and «{who}» is who it happened to ({EN_W[who]}); "
        f"this presents it as something that happened, not something done on purpose (Se me perdió tu dinero).", 'accid')


def position(s, T, i, att, add, REVIEW):
    t = T[i]
    if att:
        ea = enc_analysis(t)
        if not ea:
            return
        L, moods, an = ea
        cl = [y['text'].lower() for y in t.st[1:] if y['upos'] == 'PRON']
        order = ''
        if len(cl) >= 2:
            order = f" Two pronouns: the one for the person (me, te, se, nos) goes first, then lo / la ({'-'.join(cl)})."
        if moods == {'Inf'}:
            g = left_gov(T, i)
            gl = lemma_agreed(T[g[0]]) if g else None
            if g and T[g[0]].low == 'hay' and g[1] == 'que':
                add(s, 'clitic', f"{q(s[T[g[0]].start:t.start + len(t.text)])}: with «hay que», the pronoun must go on the end of the infinitive "
                    f"(hay que hacerlo, never «lo hay que hacer»).{order}", 'hay_que')
            elif g and gl in ENCL_ONLY:
                add(s, 'clitic', f"{q(s[T[g[0]].start:t.start + len(t.text)])}: with {q(gl)}, the pronoun must go on the end of the infinitive "
                    f"(Conviene aprenderlo, never «Lo conviene aprender»).{order}", 'encl_only')
            elif g and periph_ok(gl, g[1], 'Inf'):
                base = t.low[:len(t.low) - sum(len(c) for c in cl)]
                alt = ' '.join(cl) + ' ' + ' '.join(x.low for x in T[g[0]:i]) + ' ' + base.translate(str.maketrans('áéíóú', 'aeiou'))
                if base.endswith(('oír', 'reír', 'freír')):
                    alt = ' '.join(cl) + ' ' + ' '.join(x.low for x in T[g[0]:i]) + ' ' + base
                add(s, 'clitic', f"{q(s[T[g[0]].start:t.start + len(t.text)])}: with two verbs like this, the pronoun "
                    f"goes on the end of the infinitive or before the first verb: «{alt}». Both are correct (Voy a verlo / Lo voy a ver).{order}", 'periph')
            else:
                add(s, 'clitic', f"{q(t.text)}: pronouns go on the end of an infinitive (escribirlo).{order}", 'encl')
        elif moods == {'Ger'}:
            g = left_gov(T, i)
            gl = lemma_agreed(T[g[0]]) if g else None
            if g and periph_ok(gl, g[1], 'Ger'):
                add(s, 'clitic', f"{q(s[T[g[0]].start:t.start + len(t.text)])}: the pronoun goes on the end of the -ando / -iendo form or before "
                    f"the first verb (Estoy vistiéndome / Me estoy vistiendo). Both are correct.{order}", 'periph')
            else:
                add(s, 'clitic', f"{q(t.text)}: pronouns go on the end of an -ando / -iendo form, which then gets a written accent "
                    f"(escribiéndolo).{order}", 'encl')
        elif moods <= {'Imp', 'Sub'} and 'Imp' in moods or (moods == {'Sub'} and clause_initial(T, i)):
            add(s, 'clitic', f"{q(t.text)}: pronouns go on the end of an affirmative command (escríbelo, díselo); in a negative "
                f"command they go before the verb (no lo escribas).{order}", 'imp')
        return
    # pronoun before a verb group: lo voy a ver (once per cluster: «me lo podrías anotar»)
    if i > 0 and T[i - 1].low in CLITICS and T[i - 1].sp_pos == 'PRON':
        return
    v = heads_agree(t, T)
    if v is None or v <= i or not T[v].isverb():
        return
    vf = T[v].feat('VerbForm')
    if vf not in ('Inf', 'Ger'):
        return
    g = finite_gov(T, i, v)
    if not g:
        return
    gl = lemma_agreed(T[g[0]])
    if T[g[0]].low == 'hay':
        return
    if periph_ok(gl, g[1], vf):
        pr = [T[k].low for k in range(i, g[0]) if T[k].low in CLITICS]
        if vf == 'Inf':
            alt = ' '.join(x.low for x in T[g[0]:v]) + ' ' + T[v].low + ''.join(pr)
            ex = 'Lo voy a ver / Voy a verlo'
        else:
            alt = None
            ex = 'Me estoy vistiendo / Estoy vistiéndome'
        if re.search(r'\bqué (se )?le (vamos|va|vas|van) a hacer\b', s.lower()):
            return
        # «Me lo podría volver a pegar»: a longer chain; no rewritten form
        if v + 2 < len(T) and T[v + 1].low in ('a', 'de') and T[v + 2].isverb():
            return
        a = f": «{alt}»" if alt and len(pr) == 1 and not re.search(r'[áéíóú]', T[v].low) and T[v].low.endswith(('ar', 'er', 'ir')) else ''
        add(s, 'clitic', f"{q(s[T[i].start:T[v].start + len(T[v].text)])}: with two verbs like this, the pronoun goes before the first verb "
            f"or on the end of the {'infinitive' if vf == 'Inf' else '-ando / -iendo form'}{a}. Both are correct ({ex}).", 'periph')


def is_article(T, i):
    """«lo que», «lo mismo», «lo de», «lo mejor»: article, not a pronoun"""
    nx = T[i + 1] if i + 1 < len(T) else None
    return nx is None or nx.low in ('que', 'cual', 'cuales', 'mismo', 'misma', 'mismos', 'mismas', 'de', 'demás') \
        or (nx.sp_pos in ('ADJ', 'NOUN', 'NUM', 'PROPN', 'PUNCT', 'ADP', 'DET', 'ADV') and nx.low not in CLITICS
            and nx.low not in ('no', 'ya', 'nunca', 'también', 'tampoco', 'siempre') and not nx.isverb())


def clause_initial(T, i):
    k = i - 1
    while k >= 0 and T[k].low in ('no', 'ya', 'por', 'favor', 'mejor', 'bueno', 'pues', 'y', 'mira', 'oye', 'señor', 'señora'):
        k -= 1
    return k < 0 or T[k].text in (',', '.', '¡', '¿', ';', ':', '!', '?', '—', '…')
