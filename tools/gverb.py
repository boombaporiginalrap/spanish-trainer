"""Verb-form chips: perfect tenses, conditional, future of probability, commands, imperfect / preterite,
verb + verb (perífrasis), hace + time.

A verb form is used only when spaCy and Stanza agree on its mood (and tense) and verbecc lists the surface
form under that mood / tense for the agreed lemma. Each template is one PCIC value (REFS)."""
import json, os, re
from gcore import analyses, lemma_agreed, conj, heads_agree

REFS = {
    'perf_pres': 'PCIC A2 Gramática 9.1.6 «Acción pasada con relevancia continuada hasta el presente … hoy, este año, ya, todavía no … He estado en tu casa»; C1 [Hispanoamérica] «Hoy llegué tarde»',
    'perf_plus': 'PCIC B1 Gramática 9.1.8 «anterioridad respecto de una acción pasada: Cuando llegamos ya se había ido»',
    'perf_fut': 'PCIC B2 Gramática 9.1.9 «anterioridad respecto de una acción futura: Cuando lleguemos ya se habrá ido»',
    'perf_cnd': 'PCIC B2 Gramática 9.1.10 «Si hubiera podido, habría ido» «Habrían salido de casa» «Dijo que habría venido»',
    'perf_sub': 'PCIC B2 Gramática 9.2.3 «No es verdad que haya escrito esa carta»',
    'perf_plsub': 'PCIC B2 Gramática 9.2.4 pluscuamperfecto de subjuntivo «Orientado a coordenadas de pasado»; B2 9.1.10 «Si hubiera podido, habría ido»',
    'perf_apod': 'PCIC C2 Gramática 15.3.6 «Si me hubieses llamado, hubiera ido»; 15.3.7 «La quería. Tanto, que hubiera dado la vida por ella»',
    'perf_inf': 'PCIC B2 Gramática 9.4.1 «El infinitivo compuesto. Valor perfectivo: El profesor le regañó por no haber estudiado»',
    'perf_de': 'PCIC C2 Gramática 15.3.6 «De haberlo imaginado, no te lo habría dicho»',
    'perf_ant': 'PCIC C2 Gramática 9.1.7 pretérito anterior «En cuanto hubo saludado a todos, se sentó» (registro literario)',
    'cnd_si': 'PCIC B2 Gramática 9.1.5 «Valor de hipótesis, en las condicionales irreales: Si pudiera, iría»',
    'cnd_past': 'PCIC B2 Gramática 9.1.5 «Posterioridad respecto de un momento pasado: Dijo que vendría»',
    'cnd_cort': 'PCIC B1 Gramática 9.1.5 «Condicional de cortesía: ¿Podría hablar contigo?»',
    'cnd_sug': 'PCIC B1 Gramática 9.1.5 «Valor de sugerencia con verbos modales: deber, poder: Deberías acostarte»',
    'cnd_mod': 'PCIC B1 Gramática 9.1.5 «Condicional de modestia: Yo diría que eso no era así»',
    'cnd_prob': 'PCIC B2 Gramática 9.1.5 «Valor de probabilidad en el pasado: Serían las once»',
    'cnd_des': 'PCIC B2 Gramática 9.1.5 «Valor desiderativo o de influencia, con prótasis omitida: Me comería un helado. Yo iría al médico»',
    'fut_prob': 'PCIC B1 Gramática 9.1.4 «Futuro de probabilidad: Serán las once»; [Hispanoamérica] «¿Estarán vacías estas cajas?» «No sé quién escribirá mejor»',
    'fut_obj': 'PCIC C1 Gramática 9.1.4 «Valor de objeción o rechazo: Será muy listo pero...»',
    'futp_prob': 'PCIC B2 Gramática 9.1.9 «Futuro de probabilidad en pasado: Habrá tenido problemas»',
    'cmd_tu': 'PCIC A2 Gramática 9.3 «Imperativos afirmativos regulares en 2.ª persona … irregulares: di, haz, pon, sal»',
    'cmd_ud': 'PCIC A2 Gramática 9.3 «Imperativo en las formas de tratamiento usted / ustedes»',
    'cmd_nos': 'PCIC B1 Gramática 9.3 «comprémoselas» (1.ª persona del plural)',
    'cmd_neg': 'PCIC B1 Gramática 9.3 «Imperativo negativo: coincidencia con el presente de subjuntivo: No te vayas»',
    'cmd_lex': 'PCIC A2 Gramática 9.3 «Imperativos lexicalizados … mira, oye, ¿diga?, ¿dígame?; perdona / perdone»; B2 «Venga, anda, no te preocupes tanto» «¡Vaya! Pues no lo sabía»',
    'imp_desc': 'PCIC A2 Gramática 9.1.2 «Valor descriptivo: Mi madre era alta. Tenía un coche rojo. Era invierno.»',
    'imp_hab': 'PCIC A2 Gramática 9.1.2 «Imperfecto habitual o cíclico: Iba todos los días al colegio»',
    'imp_int': 'PCIC B1 Gramática 9.1.2 «Acción interrumpida … Iba por la calle y me encontré con él» «Cuando llegué, estaba afeitándose»; A2 9.1.3 indefinido «acciones pasadas enmarcadas en momento temporal preciso»',
    'imp_conato': 'PCIC B1 Gramática 9.1.2 «Imperfecto de conato: Iba a salir cuando sonó el teléfono»',
    'imp_cort': 'PCIC B1 Gramática 9.1.2 «Imperfecto de cortesía: Quería un jersey rojo»',
    'imp_ind': 'PCIC B1 Gramática 9.1.2 «Estilo indirecto … Dijo que tenía sueño. Pensé que estabas cansado.»; B2 9.1.4 «Le dije que iba a venir [= Le dije que vendría]»',
    'imp_pens': 'PCIC B2 Gramática 9.1.2 «Pensamiento interrumpido: Pensaba ir al cine [pero no voy]»',
    'hace_ago': 'PCIC A2 Nociones generales 4.2 «Ha llegado hace cinco minutos» «hace dos semanas»; B1 Gramática 9.1.6 «Hace media hora que se ha ido / se fue»',
    'hace_desde': 'PCIC A2 Nociones generales 4.2.1 «Estudio español desde hace dos meses»; Funciones A2 «Vivo aquí desde hace dos años»',
    'hace_que': 'PCIC A2 Gramática 15.3.1 «desde / desde hace / hace que»; Nociones C1 «Hace días que nieva sin cesar»',
}

# ------------------------------------------------------------------------------- helpers
SAY_THINK = {'decir', 'pensar', 'creer', 'prometer', 'saber', 'avisar', 'jurar', 'asegurar', 'explicar', 'comentar',
             'contar', 'imaginar', 'suponer', 'esperar', 'escribir', 'anunciar', 'confirmar', 'responder', 'contestar',
             'calcular', 'sospechar', 'temer', 'ver', 'oír', 'leer', 'entender', 'insistir', 'reconocer',
             'admitir', 'aclarar', 'mencionar', 'informar', 'recordar', 'notar', 'darse', 'enterar', 'olvidar'}
FUT_TIME = re.compile(r'\b(mañana|luego|después|pronto|el (lunes|martes|miércoles|jueves|viernes|sábado|domingo)|la (semana|próxima)|el (mes|año) que viene|esta (noche|tarde)|el próximo|la próxima|en (unos|unas|un|una|dos|tres|cinco|diez|quince|veinte) \w+|dentro de|para (el|la|las|cuando|entonces)|cuando|algún día|nunca|jamás|siempre|predecir|futuro|algún momento)\b')
STRIP = str.maketrans('áéíóú', 'aeiou')


def q(w):
    return '«' + w + '»'


def span(s, T, a, b):
    return s[T[a].start:T[b].start + len(T[b].text)]


def form_rows(t, L=None):
    """verbecc rows for t under its agreed lemma: (mood, tense, person, number, pronoun, clitics)"""
    L = L or lemma_agreed(t)
    if not L:
        return L, []
    return L, [a[1:] for a in analyses(t, L)]


def agreed(t, mood, tense=None):
    """both parsers say mood (and tense) and verbecc has the form under it; returns lemma or None"""
    if not t.isverb() or t.feat('Mood') != mood:
        return None
    if tense and t.feat('Tense') != tense:
        return None
    L, rows = form_rows(t)
    if not L:
        return None
    if any(r[0] == mood and (tense is None or r[1] == tense) for r in rows):
        return L
    return None


def sent_bounds(T, j):
    a = j
    while a > 0 and T[a - 1].text not in ('.', '!', '?', ';', '…', '...'):
        a -= 1
    b = j
    while b < len(T) - 1 and T[b].text not in ('.', '!', '?', ';', '…', '...'):
        b += 1
    return a, b


def clause_bounds(T, j):
    a = j
    while a > 0 and T[a - 1].text not in ('.', '!', '?', ';', '…', '...', ',', ':', '¿', '¡', '—'):
        a -= 1
    b = j
    while b < len(T) - 1 and T[b + 1].text not in ('.', '!', '?', ';', '…', '...', ',', ':', '—'):
        b += 1
    return a, b


def is_question(T, j):
    a, b = sent_bounds(T, j)
    return T[b].text == '?' or any(T[k].text == '¿' for k in range(a, j))


def past_say_before(T, j):
    """«dijo que vendría»: a past (preterite / imperfect) verb of saying or thinking + que before T[j]"""
    a, _ = sent_bounds(T, j)
    for k in range(j - 1, a - 1, -1):
        if T[k].low in ('que', 'si'):
            m = k - 1
            if m >= a and T[m].isverb() and T[m].feat('Mood') == 'Ind' and T[m].feat('Tense') in ('Past', 'Imp'):
                L = lemma_agreed(T[m])
                if L in SAY_THINK or (T[k].low == 'si' and L in ('saber', 'preguntar')):
                    return T[m].text
            return None
        if T[k].isverb() and T[k].feat('VerbForm') == 'Fin' and k < j:
            return None
    return None


# ------------------------------------------------------------------------------- perfect tenses
SUBJ_CTX = {'si', 'que', 'ojalá', 'como', 'aunque', 'quizá', 'quizás', 'vez', 'cuando', 'para', 'sin', 'antes', 'hasta',
            'donde', 'quien', 'quienes', 'cual', 'cuales', 'mientras', 'probablemente', 'posiblemente', 'seguramente'}
HABER = None


def r_perfect(s, T, add, REVIEW, STATS):
    global HABER
    if HABER is None:
        HABER = conj('haber')
    for j, t in enumerate(T):
        if not t.isverb() or lemma_agreed(t) != 'haber':
            continue
        base = re.sub(r'(me|te|se|nos|os|lo|la|los|las|le|les)+$', '', t.low) if t.low.startswith('haber') or t.low.startswith('habiénd') else t.low
        base = base.replace('habiénd', 'habiend')
        rows = HABER.get(base) or HABER.get(t.low)
        if not rows:
            continue
        k = None
        for m in range(j + 1, min(len(T), j + 4)):
            if T[m].feat('VerbForm') == 'Part' and (heads_agree(t, T) == m or m == j + 1):
                k = m
                break
        if k is None:
            continue
        sp = q(span(s, T, j, k))
        moods = {(r[0], r[1]) for r in rows}
        a, b = sent_bounds(T, j)
        if ('Inf', '') in moods:
            if j > 0 and T[j - 1].low == 'de' and (j - 1 == a or T[j - 2].text in (',', '¿', '¡')):
                add(s, 'perfect', f"«de {span(s, T, j, k)}» = if … had …-ed: de + haber + -ado works like «si hubiera …» (De haberlo imaginado, no te lo habría dicho).", 'perf_de')
            else:
                add(s, 'perfect', f"{sp} (haber + -ado) = having …-ed / to have …-ed: the action is already finished (El profesor le regañó por no haber estudiado).", 'perf_inf')
        elif moods == {('Ind', 'Pres')}:
            add(s, 'perfect', f"{sp} (present perfect: he / has / ha + -ado) = have / has …-ed: a past action in a period that reaches now (hoy, este año, ya, todavía no) or an experience (He estado en tu casa). Latin America often uses the preterite instead (Hoy llegué tarde).", 'perf_pres')
        elif moods == {('Ind', 'Imp')}:
            add(s, 'perfect', f"{sp} (past perfect: había + -ado) = had …-ed: it happened before another past moment (Cuando llegamos ya se había ido).", 'perf_plus')
        elif moods == {('Ind', 'Fut')}:
            prob = not FUT_TIME.search(' '.join(x.low for x in T[a:b + 1])) and t.feat('Person') == '3'
            if prob:
                add(s, 'fut-prob', f"{sp} (habrá + -ado) = must have …-ed / I wonder if …: a guess about the past (Habrá tenido problemas).", 'futp_prob')
            add(s, 'perfect', f"{sp} (future perfect: habrá + -ado) = will have …-ed, finished before a future moment (Cuando lleguemos ya se habrá ido), or a guess about the past (Habrá tenido problemas).", 'perf_fut')
        elif moods == {('Cnd', 'Pres')}:
            add(s, 'perfect', f"{sp} (conditional perfect: habría + -ado) = would have …-ed: what would have happened if things had been different (Si hubiera podido, habría ido).", 'perf_cnd')
        elif ('Sub', 'Pres') in moods and t.feat('Mood') == 'Sub':
            add(s, 'perfect', f"{sp} (present perfect subjunctive: haya + -ado) = has / have …-ed, after a word that needs the subjunctive (No es verdad que haya escrito esa carta).", 'perf_sub')
        elif moods == {('Sub', 'Imp')} and re.search(r'\bno (te|se|os) hubier\w* molestado', s.lower()):
            REVIEW['perf-formula'].append([s, sp])
        elif moods == {('Sub', 'Imp')} and not any(T[x].low in SUBJ_CTX for x in range(clause_bounds(T, j)[0], j)) and not (j > 0 and T[j - 1].low in SUBJ_CTX):
            add(s, 'perfect', f"{sp} = would have …-ed: here «hubiera» is used like «habría» (Si me hubieses llamado, hubiera ido. Tanto, que hubiera dado la vida por ella).", 'perf_apod')
        elif moods == {('Sub', 'Imp')}:
            add(s, 'perfect', f"{sp} (past perfect subjunctive: hubiera + -ado) = had …-ed, after si or another word that needs the subjunctive, about the past (Si hubiera podido, habría ido).", 'perf_plsub')
        elif moods == {('Ind', 'Past')}:
            add(s, 'perfect', f"{sp} (hube + -ado) = had …-ed, right before another past action; literary (En cuanto hubo saludado a todos, se sentó).", 'perf_ant')


# ------------------------------------------------------------------------------- conditional
def r_cond(s, T, add, REVIEW, STATS):
    for j, t in enumerate(T):
        L = agreed(t, 'Cnd')
        if not L:
            continue
        if L == 'haber' and any(T[m].feat('VerbForm') == 'Part' for m in range(j + 1, min(len(T), j + 4))):
            continue
        a, b = sent_bounds(T, j)
        w = t.text
        low = s.lower()
        # si + past subjunctive in the same sentence
        si = False
        for m in range(a, b + 1):
            if T[m].low == 'si':
                for n in range(m + 1, min(b + 1, m + 6)):
                    if T[n].isverb() and T[n].feat('Mood') == 'Sub' and T[n].feat('Tense') == 'Imp':
                        si = True
                        break
        nxt = [T[m].low for m in range(j + 1, min(len(T), j + 4))]
        if si:
            add(s, 'cond', f"{q(w)} (conditional) = would …: the result of an imagined condition with si + -ra (Si pudiera, iría).", 'cnd_si')
            continue
        ps = past_say_before(T, j)
        if ps:
            add(s, 'cond', f"{q(w)}: after a past verb of saying or thinking ({q(ps)} … que), the conditional is the future seen from the past (Dijo que vendría = he said he would come).", 'cnd_past')
            continue
        if L in ('ser', 'estar', 'tener', 'haber') and nxt and (nxt[0] in ('las', 'la') and len(nxt) > 1 and (nxt[1].isdigit() or nxt[1] in ('una', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce')) or nxt[0] in ('unos', 'unas', 'como') and len(nxt) > 1 and (nxt[1].isdigit() or nxt[1] in ('las', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'veinte', 'treinta', 'cuarenta', 'cincuenta', 'cien'))):
            add(s, 'cond', f"{q(w)}: a guess about the past (Serían las once = it was probably about eleven).", 'cnd_prob')
            continue
        person = t.feat('Person')
        if L == 'convenir':
            add(s, 'cond', f"{q(w)} = it would be a good idea: a suggestion, said softly (Deberías acostarte).", 'cnd_sug')
            continue
        if L != 'poder' and is_question(T, j) and (j > 0 and T[j - 1].low in ('me', 'nos') or L in ('importar', 'molestar', 'haber', 'tener', 'dar', 'prestar', 'hacer')):
            add(s, 'cond', f"{q(w)}: in a question, the conditional makes a request or offer softer (¿Podría hablar contigo?).", 'cnd_cort')
            continue
        if L == 'poder':
            if is_question(T, j):
                add(s, 'cond', f"{q(w)} = could / would you be able to: a polite request, softer than «puede» (¿Podría hablar contigo?).", 'cnd_cort')
            elif person == '2':
                add(s, 'cond', f"{q(w)} = you could: a suggestion (Deberías acostarte; podrías…).", 'cnd_sug')
            else:
                add(s, 'cond', f"{q(w)} = could / would be able to: something possible or imagined, not stated as a fact (Yo iría al médico).", 'cnd_des')
            continue
        if L == 'deber':
            add(s, 'cond', f"{q(w)} = should: what is right, advisable or expected, said more softly than «debe» (Deberías acostarte).", 'cnd_sug')
            continue
        if L in ('gustar', 'encantar', 'importar', 'querer', 'agradecer', 'interesar'):
            add(s, 'cond', f"{q(w)} = would …: the conditional makes a wish or request polite (¿Podría hablar contigo?; me gustaría…).", 'cnd_cort')
            continue
        if L == 'decir' and person == '1':
            add(s, 'cond', f"{q(w)} = I'd say: the conditional softens your own opinion (Yo diría que eso no era así).", 'cnd_mod')
            continue
        add(s, 'cond', f"{q(w)} (conditional) = would …: what would happen or what someone would do, without an «if» stated (Me comería un helado. Yo iría al médico).", 'cnd_des')


# ------------------------------------------------------------------------------- future of probability
PROB_V = {'ser', 'estar', 'haber', 'tener', 'pasar', 'andar', 'querer', 'costar', 'valer', 'saber', 'pensar', 'quedar', 'poder', 'ocurrir', 'llevar', 'medir', 'pesar'}


QW = {'qué', 'quién', 'quiénes', 'cómo', 'cuándo', 'dónde', 'adónde', 'cuál', 'cuáles', 'cuánto', 'cuánta', 'cuántos', 'cuántas', 'por'}


def r_futprob(s, T, add, REVIEW, STATS):
    low = s.lower()
    for j, t in enumerate(T):
        L = agreed(t, 'Ind', 'Fut')
        if not L or L == 'haber' and any(T[m].feat('VerbForm') == 'Part' for m in range(j + 1, min(len(T), j + 4))):
            continue
        a, b = sent_bounds(T, j)
        sent = ' '.join(x.low for x in T[a:b + 1])
        nxt = [T[m].low for m in range(j + 1, min(len(T), j + 3))]
        if L == 'ser' and nxt and nxt[0] in ('las', 'la') and len(nxt) > 1 and (nxt[1].isdigit() or nxt[1] in ('una', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce')):
            add(s, 'fut-prob', f"{q(span(s, T, j, j + 2))}: the future here is a guess about now (Serán las once = it's probably about eleven).", 'fut_prob')
            continue
        if t.feat('Person') != '3' or L not in PROB_V or FUT_TIME.search(sent):
            continue
        before = ' '.join(x.low for x in T[a:j])
        if L == 'ser' and re.search(r'\bserán?\b[^.?!;]{1,40},? pero\b', sent) and not re.search(r'\b(qué|quién|cómo|cuándo|dónde|cuál|cuánto|si|que|saber|sé|sabe)\b', before):
            add(s, 'fut-prob', f"{q(t.text)} …, pero: «it may be …, but»: the future grants a point before objecting (Será muy listo, pero…).", 'fut_obj')
            continue
        others = [k for k, x in enumerate(T) if k != j and agreed(x, 'Ind', 'Fut')]
        lead = [x.low for x in T[a:j] if x.text not in ('¿', '¡', ',')]
        if is_question(T, j) and L != 'poder' and not others and not FUT_TIME.search(low) and all(w in QW or w in CLIT or w in ('no', 'ya', 'todavía', 'aún', 'y', 'pero', 'entonces', 'pues') for w in lead):
            add(s, 'fut-prob', f"{q(t.text)}: in a question, the future can wonder about the present (¿Estarán vacías estas cajas? = I wonder if these boxes are empty).", 'fut_prob')
            continue
        if re.search(r'\bno (sé|sabe|sabemos|saben|sabes)\b (qué|quién|quiénes|cuánto|cuánta|cuántos|cuántas|dónde|cómo|cuál)\b', ' '.join(x.low for x in T[a:j])):
            add(s, 'fut-prob', f"{q(t.text)}: after «no sé + qué / quién…», the future can express doubt about the present (No sé quién escribirá mejor).", 'fut_prob')


# ------------------------------------------------------------------------------- commands
LEX = {'mira': 'listen / look', 'mire': 'listen / look', 'miren': 'listen / look', 'oye': 'hey / listen', 'oiga': 'excuse me / listen',
       'oigan': 'excuse me / listen', 'perdona': 'excuse me / sorry', 'perdone': 'excuse me / sorry', 'perdonen': 'excuse me / sorry',
       'disculpa': 'excuse me / sorry', 'disculpe': 'excuse me / sorry', 'disculpen': 'excuse me / sorry', 'diga': 'hello? (on the phone) / go ahead',
       'dígame': 'hello? (on the phone) / how can I help?', 'venga': 'come on', 'anda': 'come on / wow', 'vaya': 'wow / well'}
NEG = {'no', 'nunca', 'tampoco', 'ni', 'jamás'}
CLIT = {'me', 'te', 'se', 'nos', 'os', 'lo', 'la', 'los', 'las', 'le', 'les'}
OPENERS = {'por', 'favor', 'ya', 'pues', 'bueno', 'y', 'ah', 'ay', 'oye', 'mira', 'entonces', 'así', 'que', 'pero', 'mejor', 'ahora', 'tú', 'usted', 'ustedes', 'vosotros'}


def clause_initial(T, j, allow=()):
    k = j - 1
    while k >= 0 and (T[k].low in allow or T[k].low in CLIT):
        k -= 1
    return k < 0 or T[k].text in (',', '.', '¡', '¿', ';', ':', '!', '?', '—', '…', '...', '(', ')', '"', '«')


def refl_se(cl, p, n):
    """a reflexive enclitic se (not the se of se lo / se la) only goes with usted / ustedes"""
    return bool(cl) and cl[0] == 'se' and (len(cl) == 1 or cl[1] not in ('lo', 'la', 'los', 'las')) and (p, n) not in (('3', 's'), ('3', 'p'))


NEG_READ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gverify', 'subj_disagree.json')))['neg_cmd']


def r_cmd(s, T, add, REVIEW, STATS):
    for j, t in enumerate(T):
        if t.low in NEG_READ:
            # parsers disagree; settled by reading (gverify/subj_disagree.json)
            k = j - 1
            while k >= 0 and T[k].low in CLIT:
                k -= 1
            if k >= 0 and T[k].low in NEG and clause_initial(T, k, OPENERS - {'que'}) and not (k > 0 and T[k - 1].low == 'que'):
                add(s, 'cmd', f"{q(span(s, T, k, j))}: a negative command ({NEG_READ[t.low]}) always uses the present subjunctive form, with the pronouns before the verb (No te vayas).", 'cmd_neg')
            continue
        if not t.isverb():
            continue
        low = t.low
        if low in LEX and lemma_agreed(t) and clause_initial(T, j) and (j + 1 >= len(T) or T[j + 1].text in (',', '.', '!', '?', '…', ':')):
            add(s, 'cmd', f"{q(t.text)} = {LEX[low]}: a fixed command form used to get attention, apologize or react, not a real order.", 'cmd_lex')
            continue
        md = t.feat('Mood')
        if md == 'Imp':
            L, rows = form_rows(t)
            if not L:
                continue
            aff = {(r[2], r[3]) for r in rows if r[0] == 'Imp' and r[1] == 'Aff' and not refl_se(r[-1], r[2], r[3])}
            if any(r[-1][:1] == ('se',) for r in rows):
                # «siéntese»: a lone enclitic se is reflexive, impossible with tú; look at every parser lemma
                alt = set()
                for L2 in {t.st[0]['lemma'], (t.sp_lemma or '').lower()}:
                    alt |= {(a[3], a[4]) for a in analyses(t, L2) if a[1] == 'Imp' and a[2] == 'Aff' and not refl_se(a[-1], a[3], a[4])}
                aff = alt
            if j + 2 < len(T) and T[j + 1].low == 'lo' and T[j + 2].low == 'que' or low in ('valga', 'sea') or low == 'mira' and j + 1 < len(T) and T[j + 1].low == 'que':
                continue  # «pase lo que pase», «valga la redundancia», «o sea»: fixed phrases, not commands
            if not aff or not clause_initial(T, j, OPENERS):
                continue
            if aff == {('2', 's')}:
                add(s, 'cmd', f"{q(t.text)} is an affirmative tú command: the same form as the él / ella present (habla, come, sube), with a few short irregular ones (di, haz, pon, sal).", 'cmd_tu')
            elif aff <= {('3', 's')}:
                add(s, 'cmd', f"{q(t.text)} is an usted command: it uses the present subjunctive form (hable, coma, venga).", 'cmd_ud')
            elif aff <= {('3', 'p')}:
                add(s, 'cmd', f"{q(t.text)} is an ustedes command: it uses the present subjunctive form (hablen, coman, vengan).", 'cmd_ud')
            elif aff <= {('1', 'p')}:
                add(s, 'cmd', f"{q(t.text)} = let's …: the nosotros command (present subjunctive form: hablemos, comamos; «vamos» = let's go).", 'cmd_nos')
            else:
                REVIEW['cmd-ambiguous'].append([s, t.text])
        elif md == 'Sub':
            # negative command: no (+ pronouns) + present subjunctive, at the start of a clause
            k = j - 1
            while k >= 0 and T[k].low in CLIT:
                k -= 1
            if k < 0 or T[k].low not in NEG or not clause_initial(T, k, OPENERS - {'que'}):
                continue
            if k > 0 and T[k - 1].low == 'que':
                continue
            L = agreed(t, 'Sub', 'Pres')
            if not L:
                continue
            p, n = t.feat('Person'), t.feat('Number')
            if (p, n) in (('2', 'Sing'), ('3', 'Sing'), ('3', 'Plur')):
                who = {'2': 'tú', '3': 'usted' if n == 'Sing' else 'ustedes'}[p]
                if p == '3' and n == 'Sing' and not re.search(r'\b(usted|señor|señora|don|doña)\b', s.lower()) and not any(x.low in ('se',) for x in T[k + 1:j]):
                    who = 'usted'
                add(s, 'cmd', f"{q(span(s, T, k, j))}: a negative command ({who}) always uses the present subjunctive form, with the pronouns before the verb (No te vayas).", 'cmd_neg')


# ------------------------------------------------------------------------------- imperfect / preterite
HABIT = re.compile(r'\b(siempre|todos los días|todas las (mañanas|tardes|noches|semanas)|cada (día|vez|semana|mes|año|verano|domingo|lunes|mañana|noche)|antes(?! de\b| que\b)|de (niño|niña|pequeño|pequeña|chico|chica|joven)|cuando (era|éramos|eran|eras|tenía|teníamos|vivía|vivíamos|estaba)|a menudo|a veces|normalmente|los (domingos|sábados|lunes|veranos|fines de semana))\b')
STATE_V = {'ser', 'estar', 'tener', 'haber', 'parecer', 'saber', 'conocer', 'querer', 'poder', 'creer', 'pensar', 'sentir',
           'vivir', 'llamar', 'gustar', 'encantar', 'necesitar', 'existir', 'quedar', 'faltar', 'llevar', 'medir', 'pesar',
           'costar', 'valer', 'importar', 'preocupar', 'doler'}


def is_impf(t):
    L = agreed(t, 'Ind', 'Imp')
    return L


def r_imppret(s, T, add, REVIEW, STATS):
    low = s.lower()
    for j, t in enumerate(T):
        L = is_impf(t)
        if not L:
            continue
        if L == 'haber' and any(T[m].feat('VerbForm') == 'Part' for m in range(j + 1, min(len(T), j + 4))):
            continue
        a, b = sent_bounds(T, j)
        sent = ' '.join(x.low for x in T[a:b + 1])
        w = t.text
        nxt = [T[m].low for m in range(j + 1, min(len(T), j + 3))]
        pret = [k for k in range(a, b + 1) if k != j and agreed(T[k], 'Ind', 'Past')]
        if L == 'ir' and nxt and nxt[0] == 'a' and len(nxt) > 1 and j + 2 < len(T) and T[j + 2].feat('VerbForm') == 'Inf':
            ps = past_say_before(T, j)
            later = [k for k in pret if k > j + 2]
            if ps:
                add(s, 'imp-pret', f"«{span(s, T, j, j + 2)}»: after a past verb of saying or thinking ({q(ps)} … que), «iba a» + infinitive tells what was going to happen later (Le dije que iba a venir = Le dije que vendría).", 'imp_ind')
            elif later:
                add(s, 'imp-pret', f"«{span(s, T, j, j + 2)}» = was going to …: it was about to happen, and then something else happened ({q(T[later[0]].text)}) (Iba a salir cuando sonó el teléfono).", 'imp_conato')
            continue
        person = t.feat('Person')
        if L in ('querer', 'desear') and t.feat('Number') == 'Sing' and person in ('1', '3', None) and not pret and not (j + 1 < len(T) and T[j + 1].low in ('morir', 'morirme')) and not any(k != j and agreed(T[k], 'Ind', 'Imp') for k in range(a, b + 1)) and not HABIT.search(sent) and not (j > 0 and T[j - 1].low in ('no', 'nunca')) and j + 1 < len(T) and (T[j + 1].feat('VerbForm') == 'Inf' or T[j + 1].low[-1:] in 'eo' and re.search(r'(ar|er|ir)(me|te|le|les|lo|la|los|las|nos|se)+$', T[j + 1].low) or T[j + 1].sp_pos in ('DET', 'NUM')) and (person == '1' or clause_initial(T, j, OPENERS | {'hola', 'entonces', 'oiga', 'mire'}) and '¿' not in [x.text for x in T[a:j]]):
            add(s, 'imp-pret', f"{q(w)} = I wanted / I'd like: the imperfect makes a request or a new topic sound softer than «quiero» (Quería un jersey rojo).", 'imp_cort')
            continue
        if L in ('querer', 'desear') and person in ('2', '3') and t.feat('Number') == 'Sing' and is_question(T, j) and not pret and '¿' in [x.text for x in T[a:j]] and j + 1 < len(T) and (j > 0 and T[j - 1].low in ('me', 'nos') or re.search(r'(ar|er|ir)(me|nos)$', T[j + 1].low)):
            add(s, 'imp-pret', f"{q(w)}: in a question to someone, the imperfect makes it sound softer and more polite than the present (Quería un jersey rojo).", 'imp_cort')
            continue
        ps = past_say_before(T, j)
        if ps:
            add(s, 'imp-pret', f"{q(w)}: after a past verb of saying or thinking ({q(ps)} … que), what was true at that time goes in the imperfect (Dijo que tenía sueño. Pensé que estabas cansado).", 'imp_ind')
            continue
        if L == 'pensar' and j + 1 < len(T) and T[j + 1].feat('VerbForm') == 'Inf':
            add(s, 'imp-pret', f"«{span(s, T, j, j + 1)}» = I was planning to …: a plan that may not happen now (Pensaba ir al cine [pero no voy]).", 'imp_pens')
            continue
        if pret:
            p = T[pret[0]].text
            add(s, 'imp-pret', f"{q(w)} (imperfect) describes the situation or what was going on; {q(p)} (preterite) tells what happened, as a completed event (Iba por la calle y me encontré con él. Cuando llegué, estaba afeitándose).", 'imp_int')
            continue
        if HABIT.search(sent):
            m = HABIT.search(sent).group(0)
            add(s, 'imp-pret', f"{q(w)} (imperfect) with «{m}» = used to / would: something that happened regularly in the past (Iba todos los días al colegio).", 'imp_hab')
            continue
        if L in STATE_V:
            add(s, 'imp-pret', f"{q(w)} (imperfect) = what someone or something was like, or the situation at the time (Mi madre era alta. Tenía un coche rojo. Era invierno).", 'imp_desc')
            continue
        REVIEW['imp-unclassified'].append([s, w])


# ------------------------------------------------------------------------------- verb + verb
PERIPH = {
    ('ir', 'a', 'Inf'): ('going to …: what is about to happen or what someone plans to do. Latin America uses it more than the future (vamos a decir = diremos)', 'PCIC A2 12.1 «ir a [incoativas]»; B1 9.1.4 [Hispanoamérica]'),
    ('acabar', 'de', 'Inf'): ('just …: it happened a moment ago', 'PCIC A2 12.1 «acabar de [perfectivas]»'),
    ('empezar', 'a', 'Inf'): ('start …ing', 'PCIC A2 12.1 «empezar a [ingresivas]»'),
    ('comenzar', 'a', 'Inf'): ('start …ing', 'PCIC A2 12.1 «empezar a [ingresivas]»'),
    ('volver', 'a', 'Inf'): ('… again', 'PCIC A2 12.1 «volver a [reiterativas]»'),
    ('tener', 'que', 'Inf'): ('have to …: an obligation', 'PCIC A2 12.1 «tener que, hay que [obligativas]»'),
    ('haber', 'que', 'Inf'): ('you have to / it is necessary to …: a general need, with no specific person (Hay que hacer estos ejercicios)', 'PCIC A2 12.1 «hay que»; 9.4.1 «Sujeto indeterminado: Hay que hacer estos ejercicios»'),
    ('soler', '', 'Inf'): ('usually …: something that happens regularly', 'PCIC B1 12.1 «soler»'),
    ('dejar', 'de', 'Inf'): ('stop …ing', 'PCIC B1 12.1 «dejar de [perfectivas]»'),
    ('ponerse', 'a', 'Inf'): ('start …ing (suddenly)', 'PCIC B1 12.1 «ponerse a [ingresivas]»'),
    ('deber', '', 'Inf'): ('must / should …: an obligation or advice (No debes hacer eso)', 'PCIC Funciones B1 «Debes + inf.: No debes hacer eso»'),
    ('deber', 'de', 'Inf'): ('must …: a guess, probably (dubitative)', 'PCIC B2 12.1 «deber de [dubitativas]»'),
    ('llegar', 'a', 'Inf'): ('get to / come to …: it actually happens, sometimes after a while or to a surprising degree', 'PCIC C1 12.1 «llegar a [perfectivas]»'),
    ('acabar', 'por', 'Inf'): ('end up …ing', 'PCIC C1 12.1 «acabar por [perfectivas]»; Nociones C1 «acabar + gerundio, acabar por + infinitivo»'),
    ('echar', 'a', 'Inf'): ('suddenly start …ing', 'PCIC C1 12.1 «echar a, echarse a, romper a [inceptivas]»'),
    ('echarse', 'a', 'Inf'): ('suddenly start …ing', 'PCIC C1 12.1 «echar a, echarse a, romper a [inceptivas]»'),
    ('romper', 'a', 'Inf'): ('suddenly start …ing', 'PCIC C1 12.1 «echar a, echarse a, romper a [inceptivas]»'),
    ('venir', 'a', 'Inf'): ('roughly / more or less … (an approximation)', 'PCIC C1 12.1 «venir a [dubitativas aproximativas]»'),
    ('haber', 'de', 'Inf'): ('have to / must … (formal)', 'PCIC C2 12.1 «haber de [obligativas]»'),
    ('tardar', 'en', 'Inf'): ('take (time) to …', 'PCIC C2 12.1 «acertar a, tardar en»'),
    ('estar', 'a punto de', 'Inf'): ('about to …', 'PCIC B1 12.1 «estar a punto de [incoativas]»'),
    ('estar', '', 'Ger'): ('…ing right now / at that moment: an action in progress', 'PCIC A2 12.1 «estar + gerundio»; Nociones A2 «Está hablando por teléfono»'),
    ('seguir', '', 'Ger'): ('still …ing / keep …ing', 'PCIC B1 12.1 «seguir + gerundio»; Nociones B1 «Sigo yendo al gimnasio»'),
    ('continuar', '', 'Ger'): ('still …ing / keep …ing', 'PCIC Nociones B2 «continuar + gerundio»'),
    ('llevar', 'TIME', 'Ger'): ('has / had been …ing for (that long), and still is / was at that point', 'PCIC Nociones B1 4.2.1 «llevar + gerundio: Llevo un año trabajando en esta empresa»'),
    ('ir', '', 'Ger'): ('gradually / little by little …', 'PCIC C1 12.1 «ir, venir, andar, terminar + gerundio»; Nociones C1 «ir + gerundio»'),
    ('venir', '', 'Ger'): ('have been …ing (up to now)', 'PCIC C1 12.1 «ir, venir, andar, terminar + gerundio»'),
    ('andar', '', 'Ger'): ('going around …ing', 'PCIC C1 12.1 «ir, venir, andar, terminar + gerundio»'),
    ('terminar', '', 'Ger'): ('end up …ing', 'PCIC C1 12.1 «ir, venir, andar, terminar + gerundio»'),
    ('acabar', '', 'Ger'): ('end up …ing', 'PCIC Nociones C1 «acabar + gerundio»'),
}
TIME_N = {'año', 'años', 'mes', 'meses', 'semana', 'semanas', 'día', 'días', 'rato', 'hora', 'horas', 'minuto', 'minutos',
          'tiempo', 'década', 'décadas', 'segundos', 'noche', 'noches', 'mañana', 'tarde', 'vida', 'siglos', 'ratito'}


def r_periph(s, T, add, REVIEW, STATS):
    for j, t in enumerate(T):
        if not t.isverb():
            continue
        L = lemma_agreed(t)
        if not L:
            continue
        refl = j + 1 < len(T) and False
        for (aux, link, vf), (mean, ref) in PERIPH.items():
            if aux.endswith('se'):
                if L != aux[:-2] or not (j > 0 and T[j - 1].low in CLIT or re.search(r'(se|me|te|nos)$', t.low)):
                    continue
            elif L != aux:
                continue
            k = j + 1
            if link == 'TIME':
                # llevar + time expression + gerund
                m = k
                while m < len(T) and m < j + 5 and T[m].feat('VerbForm') != 'Ger':
                    m += 1
                if m >= len(T) or T[m].feat('VerbForm') != 'Ger' or not any(T[x].low in TIME_N for x in range(k, m)):
                    continue
                add(s, 'periph', f"{q(span(s, T, j, m))} = {mean} (Llevo un año trabajando en esta empresa).", 'periph:' + aux + ' ' + link)
                break
            words = link.split() if link else []
            if [T[k + i].low for i in range(len(words)) if k + i < len(T)] != words:
                continue
            m = k + len(words)
            while m < len(T) and T[m].low in CLIT and T[m].sp_pos == 'PRON':
                m += 1
            if m >= len(T) or T[m].feat('VerbForm') != vf or not T[m].isverb():
                continue
            nxtv = T[m].low
            if aux.endswith('se'):
                cl = T[j - 1].low if j > 0 and T[j - 1].low in CLIT else re.search(r'(se|me|te|nos)$', t.low).group(1)
                if {'me': ('1', 'Sing'), 'te': ('2', 'Sing'), 'nos': ('1', 'Plur')}.get(cl, ('3', None))[0] != (t.feat('Person') or '3'):
                    continue  # «me pusiste a pensar»: causative, not ponerse a
            if aux == 'echar' and nxtv in ('perder', 'correr') or aux == 'echarse' and nxtv == 'perder':
                continue  # PCIC C2: «echar a correr / echar a perder» are set phrases (locuciones)
            if aux == 'venir' and link == 'a' and (t.feat('VerbForm') != 'Fin' or lemma_agreed(T[m]) not in ('ser', 'costar', 'decir', 'significar', 'valer', 'tener', 'salir', 'durar', 'pesar', 'medir', 'resultar')):
                continue  # «Vine a recoger…» is movement, not approximation
            if aux == 'haber' and link == 'de' and t.low in ('hay', 'había', 'hubo', 'habrá', 'habría', 'haya', 'hubiera'):
                continue  # «¿qué probabilidades hay de…?»
            if aux == 'ir' and vf == 'Ger' and nxtv in ('caminando', 'andando', 'corriendo', 'volando', 'manejando', 'nadando', 'conduciendo', 'pedaleando'):
                continue  # how you go, not «gradually»
            if aux == 'ir' and vf == 'Inf' and t.feat('VerbForm') in ('Inf', 'Ger'):
                continue  # «hay que ir a votar»: movement
            if aux == 'deber' and not link and t.feat('Mood') == 'Ind' and t.feat('Person') == '3' and lemma_agreed(T[m]) in ('ser', 'estar', 'haber'):
                REVIEW['deber-supposition'].append([s, span(s, T, j, m)])
                continue  # «debe ser muy difícil»: a guess or an obligation; not chipped
            if aux == 'haber' and link == 'que' and t.low != 'hay' and not t.low.startswith('hab') and t.low not in ('hubo',):
                continue
            if aux == 'ir' and vf == 'Inf' and t.feat('Mood') == 'Imp':
                continue
            if aux == 'estar' and vf == 'Ger' and t.feat('VerbForm') == 'Ger':
                continue
            add(s, 'periph', f"{q(span(s, T, j, m))} = {mean}.", 'periph:' + aux + ' ' + link)
            break


# ------------------------------------------------------------------------------- hace + time
def r_hace(s, T, add, REVIEW, STATS):
    for j, t in enumerate(T):
        if t.low != 'hace' or lemma_agreed(t) != 'hacer':
            continue
        # time expression right after
        m = j + 1
        while m < len(T) and m <= j + 4 and T[m].low not in TIME_N:
            if T[m].text in (',', '.', '?', '!', ';'):
                break
            m += 1
        if m >= len(T) or T[m].low not in TIME_N:
            continue
        if not all(T[x].low in ('un', 'una', 'unos', 'unas', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'quince', 'veinte', 'treinta', 'cuarenta', 'media', 'mucho', 'muchos', 'muchas', 'poco', 'pocos', 'pocas', 'varios', 'varias', 'algunos', 'algunas', 'cuánto', 'cuántos', 'cuántas', 'bastante', 'bastantes', 'más', 'menos', 'casi', 'ya', 'como', 'tanto', 'tantos', 'tantas', 'nada', 'apenas') or T[x].low.isdigit() for x in range(j + 1, m)):
            continue
        tm = span(s, T, j, m)
        a, b = sent_bounds(T, j)
        desde = j > 0 and T[j - 1].low == 'desde'
        que = m + 1 < len(T) and T[m + 1].low == 'que'
        fins = [k for k in range(a, b + 1) if k != j and T[k].isverb() and T[k].feat('VerbForm') == 'Fin' and T[k].low != 'hace']
        if que:
            fins = [k for k in fins if k > m]
        if not fins:
            continue
        v = fins[0] if que else min(fins, key=lambda k: abs(k - j))
        md, tn = T[v].feat('Mood'), T[v].feat('Tense')
        perf = lemma_agreed(T[v]) == 'haber' and md == 'Ind' and tn == 'Pres'
        if desde and md == 'Ind' and tn == 'Pres' and not perf:
            add(s, 'hace', f"«desde {tm}» = for (that long), and it is still true: Spanish uses the present (Estudio español desde hace dos meses = I've been studying Spanish for two months).", 'hace_desde')
        elif que and md == 'Ind' and tn == 'Pres' and not perf:
            add(s, 'hace', f"«{tm} que» + present = for (that long) up to now, and it is still the case (Hace días que nieva sin cesar).", 'hace_que')
        elif not desde and md == 'Ind' and (tn == 'Past' or perf):
            add(s, 'hace', f"{q(tm)}{' que' if que else ''} + past = (that long) ago (Hace media hora que se fue / que se ha ido).", 'hace_ago')


def r_verbs(s, T, prev, add, REVIEW, STATS):
    for r in (r_perfect, r_cond, r_futprob, r_cmd, r_imppret, r_periph, r_hace):
        r(s, T, add, REVIEW, STATS)
