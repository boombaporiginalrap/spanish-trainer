"""Grammar tagger, version 2.

Every tag needs three things:
  1. the PCIC rule it applies (tools/gpcic.py),
  2. agreement between the two parsers (spaCy and Stanza) on the words the rule depends on,
  3. for verb forms, confirmation from the verbecc conjugation tables.
When the parsers disagree, or a subjunctive's trigger is not in the rulebook, the line goes to a
review list ($GTAG_WORK/review2.json) instead of getting a tag. Hand decisions on reviewed lines
are kept in tools/gverify/manual.json and applied here.

Run:  GTAG_WORK=/tmp/gtag python3 tools/gtag2.py   ->  $GTAG_WORK/tags2.json, review2.json
"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
import gcore
from gcore import tokens, verb_mood, lemma_agreed, analyses
import gpcic as R

WORK = gcore.WORK
HERE = os.path.dirname(os.path.abspath(__file__))
TAGS = collections.OrderedDict()
REVIEW = collections.defaultdict(list)


def q(w):
    return '«' + w + '»'


def add(s, note, expl, kind):
    L = TAGS.setdefault(s, [])
    if not any(x[0] == note and x[1] == expl for x in L):
        L.append([note, expl, kind])


PUNCT_BREAK = set('.!?;:—–()"«»¡¿')
CLITICS = {'me', 'te', 'se', 'nos', 'os', 'lo', 'la', 'los', 'las', 'le', 'les'}
NEG = {'no', 'nunca', 'jamás', 'tampoco', 'ni'}


def clause_start(T, j):
    """index of the first token of the clause containing T[j]: walks left until sentence
    punctuation or a comma that is followed by a clause opener."""
    k = j
    while k > 0:
        p = T[k - 1].text
        if p in PUNCT_BREAK or p in ('...', '…'):
            return k
        k -= 1
    return 0


def is_finite_verb(t):
    if not t.isverb():
        return False
    vf = t.feat('VerbForm')
    return vf == 'Fin'


def low_span(T, a, b):
    return ' '.join(t.low for t in T[a:b])


def text_span(s, T, a, b):
    """original text from token a to token b-1"""
    if a >= b:
        return ''
    end = T[b - 1].start + len(T[b - 1].text)
    return s[T[a].start:end]


# --------------------------------------------------------------------------- subjunctive
MOTION = {'venir', 'ir', 'salir', 'bajar', 'subir', 'entrar', 'volver', 'llegar', 'acercarse', 'pasar', 'llamar', 'mandar', 'enviar', 'traer', 'llevar'}
CONJ_KEYS = sorted((k for k in R.SUBJ_CONJ if not k.endswith('_cond')), key=lambda k: -len(k.split()))

WISH_KIND = {}
for v, (note, lv, ref, ex) in R.SUBJ_VERBS.items():
    if note == 'subj-wish':
        if v in ('causar', 'provocar', 'hacer', 'lograr', 'conseguir'):
            WISH_KIND[v] = 'causative'
        elif v in ('querer', 'desear', 'esperar', 'preferir', 'apetecer', 'soñar', 'necesitar'):
            WISH_KIND[v] = 'wish'
        else:
            WISH_KIND[v] = 'influence'
    else:
        WISH_KIND[v] = 'doubt' if v in ('dudar', 'descartar', 'cuestionar', 'poner en duda') else ('apology' if v in ('perdonar', 'disculpar') else 'emotion')

EXPL = {
    'wish': '{v} + que: wanting something to happen (querer, esperar, preferir, necesitar… que) takes the subjunctive.',
    'influence': '{v} + que: asking, advising or allowing someone to do something (pedir, recomendar, dejar… que) takes the subjunctive.',
    'causative': '{v} + que: making something happen (hacer que, lograr que…) takes the subjunctive.',
    'emotion': '{v} + que: a feeling or reaction to something (gustar, alegrarse, preocupar, sentir… que) takes the subjunctive.',
    'doubt': '{v} + que: doubting or ruling something out (dudar que, descartar que) takes the subjunctive.',
    'apology': '{v} + que: «perdona / disculpa que…» (sorry that…, excuse me for…) takes the subjunctive.',
    'expect': '{v} + que: «esperar que» (to hope or expect that) takes the subjunctive.',
    'persuade_not': '{v} + que: «no me convence que…» (I\'m not happy that…) is a reaction to something, so it takes the subjunctive.',
    'puede ser que': '«puede ser que» (it may be that; ¿cómo puede ser que…? = how can it be that…?) takes the subjunctive.',
    'judge': '{v} + que: a value judgment or a possibility (es bueno / importante / posible / una pena que…) takes the subjunctive.',
    'judge_adj': '{v}: a judgment about something (ser / parecer + adjective + que) takes the subjunctive, unless the adjective states certainty (es seguro / cierto / evidente que + indicative).',
    'cleft': '{v}: a judgment (lo importante / lo mejor / lo mínimo… es que) takes the subjunctive.',
    'noun': '{v}: a noun of fear, possibility, need or hope + de que takes the subjunctive.',
    'cortesía': '«quisiera» (past subjunctive of querer) is a polite way to say «I would like».',
    'hubiera_cond': '«hubiera» + -ado/-ido here means «would have» (= habría + -ado/-ido); it is common in speech.',
    'judge_neg': '{v} + que: denying that something is certain (no es verdad / cierto / seguro que…) takes the subjunctive; stated as certain, it takes the indicative.',
    'locution': '{v} + que: a feeling (dar miedo / pena / igual, tener miedo, estar harto de… que) takes the subjunctive.',
    'neg_opinion': '{v} + que: a belief or statement that is denied takes the subjunctive (no creo que + subjunctive; creo que + indicative).',
    'ojalá': '«ojalá» (I hope / if only) is always followed by the subjunctive.',
    'quizá': '{v} + subjunctive: doubt (maybe). It can also take the indicative; «a lo mejor» takes only the indicative.',
    'puede que': '«puede que» (maybe, it may be that) takes the subjunctive.',
    'no es que': '«no es que…» (it\'s not that…) takes the subjunctive.',
    'que_sujeto': '«Que» + subjunctive at the start of a sentence, as its subject («Que dijeras eso acabó con su resistencia» = the fact that you said that…), takes the subjunctive.',
    'que_wish': '«Que» + subjunctive on its own is a wish or a repeated request (Que te vaya bien. / Que te sientes.).',
    'quién': '«¡Quién» + past subjunctive!: a wish that can\'t come true (if only I could…).',
    'conj_always': '{v} always takes the subjunctive.',
    'conj_future': '{v} + subjunctive: the event hasn\'t happened yet. For habits or past events it takes the indicative.',
    'conj_concessive': '{v} + subjunctive: the speaker doesn\'t know if it\'s true or treats it as already known and beside the point. With the indicative, it presents a fact as new information.',
    'como_cond': '«Como» + subjunctive at the start = if (often a warning: Como me dé plantón, se va a enterar).',
    'rel_unknown': '{v}: the person or thing described is not known or may not exist, so the verb after «que» is subjunctive.',
    'rel_free': '{v} + subjunctive: whoever / whatever / wherever / however — not a specific, known one.',
    'reduplicated': '{v}: a repeated subjunctive means «no matter» (digan lo que digan = whatever they say).',
    'si_unreal': '«si» + past subjunctive (-ra): an unreal or unlikely condition. «si» never takes the present subjunctive.',
    'como_si': '«como si» (as if) is always followed by the past subjunctive.',
}

JUDGE_ALL = dict(R.SUBJ_JUDGE)
JUDGE_NEG = dict(R.SUBJ_JUDGE_NEG)


def find_que(T, cs, j):
    """nearest 'que' between clause start and the verb j with no finite verb in between"""
    for k in range(j - 1, cs - 1, -1):
        t = T[k]
        if t.low in ('que',):
            return k
        if k < j and is_finite_verb(t):
            return None
    return None


def gov_lemma(t, table):
    """lemma of a governing verb: a lemma one parser proposed, confirmed by the conjugation tables
    for this surface form, and present in the given rulebook table"""
    cands = set()
    if t.sp_lemma:
        cands.add(t.sp_lemma.lower())
    m = t.st_main()
    if m:
        cands.add(m['lemma'])
    hits = {a[0] for a in analyses(t) if a[0] in table}
    hits |= {L for L in cands if L in table and analyses(t, L)}
    return next(iter(hits)) if len(hits) == 1 else None


def gov_before(T, k):
    """the governing expression right before 'que' at k: returns (kind, display, lemma) or None.
    Looks at the up-to-6 tokens before que, skipping 'de', 'con', 'en', 'a' (alegrarse de que)."""
    a = max(0, k - 7)
    win = T[a:k]
    if not win:
        return None
    words = [t.low for t in win]
    # «no es que», «puede que»
    if words[-2:] == ['no', 'es']:
        return ('no es que', 'no es que', 'no es que')
    if words[-1:] == ['decir'] and len(words) >= 2 and words[-2] in ('quiere', 'quiso', 'quería', 'quieren', 'querrá', 'querría') and any(w in NEG for w in words):
        return ('neg_opinion', ' '.join(words[next(i for i, w in enumerate(words) if w in NEG):]), 'querer decir')
    if words[-1:] == ['puede'] and (len(words) < 2 or words[-2] not in CLITICS):
        return ('puede que', 'puede que', 'puede que')
    # strip preposition introducing que
    end = len(win)
    if words[end - 1] in ('de', 'con', 'en', 'a'):
        end -= 1
    # locutions and judgments: look for ser/estar/parecer/resultar/dar/hacer/tener + X right before
    tail = words[:end]
    neg = any(w in NEG for w in tail)
    # judgment adjective / noun immediately before (es importante que, qué pena que, es una lástima que)
    for back in (1, 2, 3):
        if end - back < 0:
            break
        w = tail[end - back]
        if w in JUDGE_ALL or w in JUDGE_NEG:
            prev = tail[:end - back]
            cop = [x for x in win[:end - back] if x.isverb() and lemma_agreed(x) in ('ser', 'estar', 'parecer', 'resultar', 'quedar', 'ver', 'encontrar', 'considerar')]
            exclam = 'qué' in prev[-2:] or 'lo' in prev[-1:] and w in ('mejor', 'peor')
            if cop or exclam or (back == 1 and end - back == 0):
                disp = ' '.join(tail[max(0, end - back - (1 if cop or exclam else 0) - (1 if neg else 0)):end])
                if w in JUDGE_NEG:
                    return ('judge_neg', disp, w) if neg else None
                return ('judge', disp, w)
            break
    # locutions: (verb lemma, noun) with the verb up to 3 tokens before the noun
    for x in range(end - 1, max(-1, end - 4), -1):
        t = win[x]
        Lg = gov_lemma(t, R.SUBJ_VERBS) or (gov_lemma(t, R.SUBJ_NEG_VERBS) if neg else None)
        if t.isverb() or Lg:
            L = Lg or lemma_agreed(t)
            rest = ' '.join(tail[x + 1:end])
            for (vl, n) in R.SUBJ_LOCUTIONS:
                if L == vl and (rest == n or rest.endswith(' ' + n) or rest.startswith(n)):
                    return ('locution', ' '.join(tail[x:end]), (vl, n))
            # governing verb directly (only clitics/negation between verb and que)
            between = tail[x + 1:end]
            if all(b in CLITICS or b in ('mucho', 'tanto', 'más', 'muchísimo', 'bastante', 'nada', 'para', 'realmente', 'de', 'verdad', 'tampoco', 'nunca') for b in between):
                if L == 'decir' and neg:
                    ni = max(i for i, w in enumerate(tail[:x + 1]) if w in NEG)
                    if any(b in ('me', 'te', 'le', 'les', 'nos', 'os', 'se') for b in tail[ni:x]):
                        return None
                    return ('neg_opinion', ' '.join(tail[ni:end]), L)
                if L in R.SUBJ_VERBS:
                    if L == 'contar' and words[-1] != 'con':
                        break
                    if L == 'convencer':
                        if words[-1] == 'de':
                            return ('influence', ' '.join(tail[x:end]) + ' de', L)
                        return ('persuade_not', ' '.join(tail[max(0, x - 2):end]), L)
                    if L == 'esperar':
                        return ('expect', ' '.join(tail[x:end]), L)
                    disp = ' '.join(tail[x:end]) + (' con' if L == 'contar' else '')
                    return (WISH_KIND[L], disp, L)
                if L in R.SUBJ_NEG_VERBS and neg:
                    ni = max(i for i, w in enumerate(tail[:x + 1]) if w in NEG)
                    return ('neg_opinion', ' '.join(tail[ni:end]), L)
                # 'estar seguro de que'
            break
    return None


def prev_line_trigger(prev):
    """for a reply that starts with «Que + subjunctive», the governing verb may be in the previous
    line of the dialogue: «—¿Qué quieres? —Que vengas.» Returns (kind, disp, lemma) or None."""
    if not prev:
        return None
    T = tokens(prev)
    if not T:
        return None
    for t in reversed(T):
        if t.isverb():
            L = lemma_agreed(t)
            if L in R.SUBJ_VERBS:
                return (WISH_KIND[L], t.text, L)
            return None
    return None


INTRO_WORDS = {'porque', 'cuando', 'mientras', 'apenas', 'aunque', 'conforme', 'donde', 'adonde', 'según', 'cuanto',
               'cuantos', 'cuanta', 'cuantas', 'quien', 'quienes', 'como', 'si', 'ojalá', 'quizá', 'quizás',
               'vez', 'quién', 'que'}
COPULA = ('ser', 'estar', 'parecer', 'resultar', 'quedar')
CERTAIN = set(R.SUBJ_JUDGE_NEG)


def introducer(T, cs, j):
    """walk left from the verb to the word that opens its clause"""
    for k in range(j - 1, cs - 1, -1):
        t = T[k]
        if t.low in INTRO_WORDS:
            if t.low == 'vez' and not (k > 0 and T[k - 1].low == 'tal'):
                continue
            return k
        if is_finite_verb(t):
            return None
    return None


def cleft(T, k):
    """«lo que te pido es que», «lo importante es que», «lo mínimo sería que»"""
    if k < 2 or T[k - 1].low not in ('es', 'sería', 'era', 'fue', 'será', 'sea'):
        return None
    e = k - 1
    for x in range(e - 1, max(-1, e - 9), -1):
        if T[x].low == 'lo':
            nxt = T[x + 1]
            if nxt.low == 'que':
                for y in range(x + 2, e):
                    if T[y].isverb():
                        L = lemma_agreed(T[y])
                        if L in R.SUBJ_VERBS:
                            return (WISH_KIND[L], ' '.join(t.low for t in T[x:k + 1]), L)
                        return None
                return None
            adj = [t for t in T[x + 1:e] if t.pos() == 'ADJ' or t.low in ('mejor', 'peor', 'mínimo', 'máximo', 'menos', 'más')]
            if adj:
                return ('cleft', ' '.join(t.low for t in T[x:k + 1]), adj[-1].low)
            return None
    return None


def noun_compl(T, k):
    """«el riesgo de que», «tengo mis dudas de que»"""
    if k >= 2 and T[k - 1].low == 'de' and T[k - 2].low in R.SUBJ_NOUNS:
        return ('noun', T[k - 2].low + ' de que', T[k - 2].low)
    return None


def any_adj_attr(T, k):
    """ser / estar / parecer + adjective + que (Gram B1 15.1.2)"""
    if k >= 2 and T[k - 1].pos() == 'ADJ' and T[k - 1].low not in CERTAIN:
        for x in range(k - 2, max(-1, k - 5), -1):
            if T[x].isverb():
                if lemma_agreed(T[x]) in COPULA:
                    return ('judge_adj', ' '.join(t.low for t in T[x:k + 1]), T[k - 1].low)
                return None
    return None


def head_gov(T, j):
    """both parsers agree that the subjunctive verb depends on a rulebook verb"""
    h = gcore.heads_agree(T[j], T)
    if h is None or not T[h].isverb() or h > j:
        return None
    L = lemma_agreed(T[h])
    if L in R.SUBJ_VERBS:
        if any(T[x].low == 'que' for x in range(h + 1, j)):
            return (WISH_KIND[L] if L not in ('esperar', 'convencer') else {'esperar': 'expect', 'convencer': 'influence'}[L], T[h].text, L)
    return None


def subj_trigger(s, T, j, prev_line):
    """returns (kind, display, ref_key) for the subjunctive verb T[j], or None"""
    cs = clause_start(T, j)
    # reduplicated: «pase lo que pase», «digan lo que digan»
    if j + 3 < len(T) and T[j + 1].low == 'lo' and T[j + 2].low == 'que' and T[j + 3].low == T[j].low:
        return ('reduplicated', q(text_span(s, T, j, j + 4)), 'reduplicated')
    if j >= 3 and T[j - 1].low == 'que' and T[j - 2].low == 'lo' and T[j - 3].low == T[j].low:
        return ('reduplicated', q(text_span(s, T, j - 3, j + 1)), 'reduplicated')
    if j + 2 < len(T) and T[j + 1].low in ('cual', 'quien', 'como', 'donde', 'cuando') and T[j + 2].low == T[j].low:
        return ('reduplicated', q(text_span(s, T, j, j + 3)), 'reduplicated')
    if j >= 2 and T[j - 1].low in ('cual', 'quien', 'como', 'donde', 'cuando') and T[j - 2].low == T[j].low:
        return ('reduplicated', q(text_span(s, T, j - 2, j + 1)), 'reduplicated')
    k = introducer(T, cs, j)
    if k is None:
        return None
    w = T[k].low
    if w == 'ojalá':
        return ('ojalá', 'ojalá', 'ojalá')
    if w in ('quizá', 'quizás'):
        return ('quizá', q(T[k].text), w)
    if w == 'vez':
        return ('quizá', '«tal vez»', 'tal vez')
    if w == 'si':
        if k > 0 and T[k - 1].low == 'como':
            return ('como_si', 'como si', 'como si')
        if k > 1 and T[k - 1].low == 'que' and T[k - 2].low == 'igual':
            return ('conj_always', '«igual que si»', 'igual que si')
        if k > 0 and T[k - 1].low == 'por':
            return ('conj_always', '«por si»', 'por si')
        if any(t.low in ('sé', 'sabe', 'sabes', 'saber', 'sabemos', 'saben', 'pregunto', 'pregunta', 'preguntó', 'sabía') for t in T[max(0, k - 3):k]):
            return ('si_question', 'si', 'si')
        return ('si_unreal', 'si', 'si')
    if w == 'porque' and any(t.low == 'no' for t in T[max(cs, k - 4):k]):
        return ('conj_always', '«no… porque»', 'no porque')
    if w in ('cuando', 'mientras', 'apenas', 'aunque', 'conforme'):
        if w == 'cuando' and k > 1 and T[k - 1].low == 'y' and T[k - 2].low == 'siempre':
            return ('conj_always', '«siempre y cuando»', 'siempre y cuando')
        if w == 'cuando' and k > 1 and T[k - 1].low == 'aun':
            return ('conj_concessive', '«aun cuando»', 'aun cuando')
        if w == 'cuando' and k > 1 and T[k - 1].low == 'incluso':
            return ('conj_concessive', '«incluso cuando»', 'incluso cuando')
        mode = R.SUBJ_CONJ[w][4]
        return ('conj_' + mode, q(T[k].text), w)
    if w in ('cuanto', 'cuantos', 'cuanta', 'cuantas'):
        if k + 1 < len(T) and T[k + 1].low in ('más', 'menos'):
            key = 'cuantos más' if w == 'cuantos' else ('cuanto menos' if T[k + 1].low == 'menos' else 'cuanto más')
            return ('conj_future', q(T[k].text + ' ' + T[k + 1].text), key)
        return ('rel_free', q(T[k].text), 'cuanto')
    if w in ('donde', 'adonde', 'según', 'quien', 'quienes'):
        return ('rel_free', q(T[k].text), {'quienes': 'quien'}.get(w, w))
    if w == 'como':
        if k == cs and T[k].text[0].isupper():
            return ('como_cond', '«Como»', 'como_cond')
        return ('rel_free', '«como»', 'como')
    if w == 'quién':
        if k == cs and k > 0 and T[k - 1].text == '¡' or (k == cs and k == 0):
            return ('quién', '«quién»', 'quién')
        return None
    # ---- que
    before = ' '.join(t.low for t in T[max(0, k - 5):k + 1])
    for c in CONJ_KEYS:
        if c.endswith(' que') and (before == c or before.endswith(' ' + c)):
            if c == 'a que':
                mv = [lemma_agreed(t2) for t2 in T[max(cs, k - 4):k - 1] if t2.isverb()]
                if not any(m in MOTION for m in mv):
                    continue
            mode = R.SUBJ_CONJ[c][4]
            return ('conj_' + mode, q(c), c)
    if k >= 3 and T[k - 3].low == 'por' and T[k - 2].low in ('mucho', 'mucha', 'muchos', 'muchas', 'más', 'poco', 'poca', 'pocos', 'pocas') and T[k - 1].pos() == 'NOUN':
        c = 'por más que' if T[k - 2].low == 'más' else ('por poco que' if T[k - 2].low.startswith('poc') else 'por mucho que')
        return ('conj_concessive', q(' '.join(x.text for x in T[k - 3:k + 1])), c)
    if k >= 3 and T[k - 3].low == 'por' and T[k - 2].low == 'muy':
        return ('conj_concessive', q('por muy ' + T[k - 1].low + ' que'), 'por muy')
    if k >= 1 and T[k - 1].low == 'ojalá':
        return ('ojalá', 'ojalá', 'ojalá')
    if k == cs or (k == cs + 1 and T[cs].low in ('y', 'pues', 'bueno', 'ah', 'ay', 'pero')):
        if T[j].sp_dep == 'csubj' or any(x['dep'] == 'csubj' for x in T[j].st):
            return ('que_sujeto', '«Que»', 'que_sujeto')
        if cs > 0 and T[cs - 1].text == ':':
            return None
        g = None
        if cs > 0:  # «—¿Qué quieres? —Que vengas.» in one line
            for t2 in reversed(T[:cs]):
                if t2.isverb():
                    L2 = lemma_agreed(t2)
                    if L2 in R.SUBJ_VERBS and t2.feat('Mood') in ('Ind', 'Cnd'):
                        g = (WISH_KIND[L2], t2.text, L2)
                    break
        elif k == 0:
            g = prev_line_trigger(prev_line)
        if g:
            return (g[0], q(g[1]) + ' (in the line before)', g[2])
        return ('que_wish', '«Que»', 'que')
    if k > 0 and T[k - 1].text == ',' and T[cs].low == 'si':
        return ('que_wish', '«Si…, que»', 'que')
    for f in (cleft, noun_compl, gov_before, any_adj_attr):
        g = f(T, k)
        if g:
            return (g[0], q(g[1]), g[2])
    words = [t.low for t in T[max(0, k - 3):k]]
    if words[-3:] == ['puede', 'ser'] or words[-2:] == ['puede', 'ser']:
        return ('puede ser que', '«puede ser que»', 'puede ser que')
    if words[-2:] == ['más', 'vale']:
        return ('judge', '«más vale que»', 'vale')
    if [x.low for x in T[max(0, k - 2):k]] == ['en', 'duda'] and k >= 3 and lemma_agreed(T[k - 3]) == 'poner':
        return ('doubt', q(' '.join(x.text for x in T[k - 3:k])), 'poner en duda')
    prev = T[k - 1] if k > 0 else None
    if prev is not None and prev.low in ('lo', 'el', 'la', 'los', 'las') and k >= 3 and T[k - 2].pos() == 'ADP' \
            and (T[k - 3].pos() in ('NOUN', 'PRON', 'PROPN') or T[k - 3].low in ('algo', 'nada', 'alguien', 'nadie')):
        return ('rel_unknown', q(' '.join(x.text for x in T[k - 3:k + 1])), 'que')
    if prev is not None:
        if prev.low in ('lo', 'el', 'la', 'los', 'las') and prev.pos() in ('PRON', 'DET'):
            return ('rel_free', q(prev.text + ' que'), 'lo que' if prev.low == 'lo' else 'el que')
        if (prev.pos() in ('NOUN', 'PRON', 'PROPN') or prev.low in ('algo', 'alguien', 'nada', 'nadie', 'alguno', 'alguna', 'ninguno', 'ninguna')) \
                and not (k > 1 and T[k - 2].low in ('para', 'en') and prev.low in ('nada', 'algo')):
            return ('rel_unknown', q(prev.text + ' que'), 'que')
        if prev.pos() == 'ADJ' and k > 1 and T[k - 2].pos() == 'NOUN':
            return ('rel_unknown', q(T[k - 2].text + ' ' + prev.text + ' que'), 'que')
    g = head_gov(T, j)
    if g:
        return (g[0], q(g[1]), g[2])
    return None


REF = {}
for name in ('SUBJ_VERBS', 'SUBJ_NEG_VERBS', 'SUBJ_INDEP', 'SUBJ_CONJ', 'SUBJ_REL'):
    for k, v in getattr(R, name).items():
        REF[(name, k)] = v


def ref_for(kind, key):
    if kind in ('wish', 'influence', 'causative', 'emotion', 'doubt', 'apology', 'expect', 'persuade_not'):
        return R.SUBJ_VERBS.get(key)
    if kind == 'neg_opinion':
        return R.SUBJ_NEG_VERBS.get(key)
    if kind in ('judge',):
        v = R.SUBJ_JUDGE[key]
        return ('subj-emo',) + v
    if kind == 'judge_adj':
        return ('subj-emo',) + R.SUBJ_JUDGE_ANY_ADJ
    if kind == 'cleft':
        return ('subj-emo',) + R.SUBJ_CLEFT
    if kind == 'noun':
        return ('subj-emo',) + R.SUBJ_NOUNS[key]
    if kind == 'judge_neg':
        v = R.SUBJ_JUDGE_NEG[key]
        return ('subj-emo',) + v
    if kind == 'locution':
        lv = R.SUBJ_LOCUTION_LEVEL.get(key, 'B1')
        return ('subj-emo', lv, 'Func 3.2-3.27', ' '.join(key))
    if kind in ('ojalá', 'quizá', 'puede que', 'puede ser que', 'no es que', 'que_wish', 'que_sujeto', 'quién', 'cortesía', 'hubiera_cond'):
        return R.SUBJ_INDEP[{'que_wish': 'que'}.get(kind, key if kind in ('quizá', 'puede que', 'puede ser que') else kind)]
    if kind.startswith('conj_') or kind in ('como_si',):
        return R.SUBJ_CONJ[key]
    if kind == 'como_cond':
        return R.SUBJ_CONJ['como_cond']
    if kind in ('rel_unknown', 'rel_free', 'reduplicated'):
        return R.SUBJ_REL[key]
    if kind == 'si_unreal':
        return R.SI['unreal_present']
    return None


PAST_MAIN = {'Past', 'Imp'}


HUBIERA = re.compile(r'^hubi(era|eras|éramos|eran|ese|eses|ésemos|esen)$')


def sub_tense(t, L):
    """'Pres' or 'Imp' from the conjugation tables for this subjunctive form"""
    ts = {a[2] for a in analyses(t, L) if a[1] == 'Sub'}
    if ts == {'Imp'}:
        return 'Imp'
    if ts == {'Pres'}:
        return 'Pres'
    return None


def clause_initial(T, cs, j):
    """only negation / clitics / 'ni' / 'y' / 'pues' before the verb in its clause"""
    for x in range(j - 1, cs - 1, -1):
        if T[x].text == ',' or T[x].low in ('pero', 'y', 'que') and x > cs and T[x - 1].low == 'así' or T[x].low == 'pero':
            cs = x + 1
            break
    return all(t.low in NEG or t.low in CLITICS or t.low in ('y', 'pues', 'bueno', 'ah', 'oye', 'mira', 'ya', 'por', 'favor', ',')
               or t.text in ('¡', '¿', '—', '–', '-', ',') for t in T[cs:j])


COMMANDS = []  # (s, j) handed to the command rule


def coordinated(T, j, found):
    """«…de ahí que compre menos y busque ofertas»: the verb before (joined by y / o / ni / a comma)
    is a subjunctive whose trigger we already know"""
    cs = clause_start(T, j)
    for x in range(j - 1, cs - 1, -1):
        if is_finite_verb(T[x]) or x in found:
            if x in found and any(T[y].low in ('y', 'o', 'ni', 'e', 'u') or T[y].text == ',' for y in range(x + 1, j)) \
                    and not any(T[y].low in INTRO_WORDS for y in range(x + 1, j)):
                return found[x]
            return None
    return None


def r_subj(s, T, prev_line):
    found = {}
    for j, t in enumerate(T):
        vm = verb_mood(t)
        if not vm or vm[1] != 'Sub':
            # one parser, or the conjugation tables, says subjunctive but they don't all agree
            m = t.st_main()
            votes = [t.sp_f.get('Mood') == 'Sub', bool(m and m['f'].get('Mood') == 'Sub')]
            L = lemma_agreed(t)
            only_sub = bool(L) and gcore.form_moods(t, L) == {'Sub'}
            if (any(votes) or only_sub) and not vm:
                REVIEW['subj-disagree'].append([s, t.text, votes, only_sub])
            continue
        L = vm[0]
        tense = sub_tense(t, L)
        trig = subj_trigger(s, T, j, prev_line) or coordinated(T, j, found)
        if trig:
            found[j] = trig
        if not trig:
            cs = clause_start(T, j)
            if HUBIERA.match(t.low) and j + 1 < len(T) and T[j + 1].feat('VerbForm') == 'Part':
                trig = ('hubiera_cond', '', 'hubiera_cond')
            elif L == 'querer' and tense == 'Imp' and clause_initial(T, cs, j):
                trig = ('cortesía', '', 'cortesía')
            elif clause_initial(T, cs, j):
                COMMANDS.append((s, j))
                continue
            else:
                REVIEW['subj-unresolved'].append([s, t.text])
                continue
        kind, disp, key = trig
        if kind == 'si_question':
            REVIEW['si-question-subj'].append([s, t.text])
            continue
        ref = ref_for(kind, key)
        if not ref:
            REVIEW['subj-noref'].append([s, t.text, kind, key])
            continue
        note = ref[0]
        if kind == 'si_unreal':
            if tense != 'Imp':
                REVIEW['si-present-subj'].append([s, t.text])
                continue
            add(s, 'si', f"{q(t.text)}: {EXPL['si_unreal']}", f'si:{kind}')
            continue
        if kind in ('como_si', 'cortesía', 'hubiera_cond'):
            add(s, note, f"{q(t.text)}: {EXPL[kind]}", f'subj:{kind}')
            continue
        tmpl = EXPL[kind].replace('{v}', disp)
        add(s, note, f"{q(t.text)} is subjunctive. {tmpl}", f'subj:{kind}:{key}')
        if tense == 'Imp':
            add(s, 'subj-past', f"{q(t.text)} is the past subjunctive (-ra form): the sentence is about the past, or the main verb is in the past or the conditional.", 'subj:past')


# --------------------------------------------------------------------------- driver
def run(only=None):
    lines = [t for t, _ in json.load(open(WORK + '/all.json'))]
    seen = set()
    prev = None
    n = 0
    for s in lines:
        if s in seen:
            prev = s
            continue
        seen.add(s)
        T = tokens(s)
        if T is None:
            REVIEW['not-parsed'].append([s])
            prev = s
            continue
        n += 1
        for r in (only or RULES):
            r(s, T, prev)
        prev = s
    json.dump(TAGS, open(WORK + '/tags2.json', 'w'), ensure_ascii=False)
    json.dump(REVIEW, open(WORK + '/review2.json', 'w'), ensure_ascii=False)
    c = collections.Counter(x[0] for v in TAGS.values() for x in v)
    print(n, 'lines;', sum(c.values()), 'tags;', dict(c.most_common()))
    print('review:', {k: len(v) for k, v in REVIEW.items()})


RULES = [r_subj]

if __name__ == '__main__':
    run()
