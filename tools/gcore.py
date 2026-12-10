"""Shared layer for the grammar tagger.

Two independent parsers, both trained on Universal Dependencies Spanish treebanks:
  - spaCy es_core_news_md            ($GTAG_WORK/parsed.json, from tools/gparse.py)
  - Stanza (Stanford NLP) Spanish    ($GTAG_WORK/parsed_stanza.json, from tools/gparse_stanza.py)
plus verbecc full conjugation tables, so that a verb form's mood/tense/person is looked up, not guessed.

Line -> list of Tok. Each Tok is one spaCy token, with the Stanza word(s) found at the same
character offset attached (a token like «dámelo» is one spaCy token and three Stanza words).
"""
import json, os, re, logging, functools

WORK = os.environ.get('GTAG_WORK', '/tmp/gtag')
logging.disable(logging.INFO)

SP = json.load(open(WORK + '/parsed.json'))
ST = json.load(open(WORK + '/parsed_stanza.json'))

STRIP = str.maketrans('áéíóú', 'aeiou')


def feats(s):
    out = {}
    for kv in (s or '').split('|'):
        if '=' in kv:
            k, v = kv.split('=', 1)
            out[k] = v
    return out


class Tok:
    __slots__ = ('i', 'text', 'low', 'start', 'sp_lemma', 'sp_pos', 'sp_f', 'sp_dep', 'sp_head', 'st')

    def __init__(self, i, row):
        self.i = i
        self.text, self.sp_lemma, self.sp_pos, morph, self.sp_dep, self.sp_head, self.start = row
        self.low = self.text.lower()
        self.sp_f = feats(morph)
        self.st = []  # list of stanza words: dict(text, lemma, upos, f, dep, head)

    # agreement helpers ---------------------------------------------------------------------
    def st_main(self):
        """the Stanza word that carries the token's own category (first word for clitic MWTs)."""
        return self.st[0] if self.st else None

    def pos(self):
        """UPOS if both parsers agree, else None."""
        m = self.st_main()
        if m and m['upos'] == self.sp_pos:
            return self.sp_pos
        # AUX/VERB are the same category for our purposes
        if m and {m['upos'], self.sp_pos} <= {'AUX', 'VERB'}:
            return 'VERB'
        return None

    def feat(self, k):
        """a morphological feature value if both parsers agree on it, else None."""
        m = self.st_main()
        a = self.sp_f.get(k)
        b = m['f'].get(k) if m else None
        return a if a is not None and a == b else None

    def isverb(self):
        return self.pos() in ('VERB', 'AUX')

    def __repr__(self):
        return f'Tok({self.text!r})'


def tokens(s):
    sp = SP.get(s)
    st = ST.get(s)
    if sp is None or st is None:
        return None
    T = [Tok(i, r) for i, r in enumerate(sp)]
    by_start = {t.start: t for t in T}
    # stanza head indices are global word indices; keep a map word index -> token
    wtok = []
    for w in st:
        text, lemma, upos, f, dep, head, start, surf = w
        t = by_start.get(start)
        wtok.append(t)
        if t is not None and t.text == surf:
            t.st.append({'text': text, 'lemma': (lemma or '').lower(), 'upos': upos, 'f': feats(f),
                         'dep': dep, 'head': head})
    for t in T:
        for w in t.st:
            h = w['head']
            w['head_tok'] = wtok[h].i if (h is not None and h >= 0 and wtok[h] is not None) else None
    return T


def heads_agree(t, T):
    """index of the syntactic head if both parsers agree on it, else None."""
    m = t.st_main()
    if not m:
        return None
    if m['head_tok'] == t.sp_head and t.sp_head != t.i:
        return t.sp_head
    return None


# ------------------------------------------------------------------ verbecc conjugation index
_CG = None


def _cg():
    global _CG
    if _CG is None:
        from verbecc import CompleteConjugator
        from verbecc.core.inflectors.lang.es import inflector_es
        # verbecc 2.1.0 crashes (IndexError) in its voseo step for some verbs, e.g. «pasar». The app has
        # no voseo, so on that error the ending is left unmodified and 'vos' rows are dropped below.
        cls = inflector_es.InflectorEs
        orig = cls.modify_person_ending_if_applicable
        if not getattr(orig, '_safe', False):
            def safe(self, person_ending, mood, tense, tense_template, pronoun):
                try:
                    return orig(self, person_ending, mood, tense, tense_template, pronoun)
                except IndexError:
                    return person_ending
            safe._safe = True
            cls.modify_person_ending_if_applicable = safe
        _CG = CompleteConjugator(lang='es')
    return _CG


MOOD = {'indicativo': 'Ind', 'subjuntivo': 'Sub', 'imperativo': 'Imp', 'condicional': 'Cnd'}
TENSE = {'presente': 'Pres', 'pretérito-imperfecto': 'Imp', 'pretérito-perfecto-simple': 'Past',
         'futuro': 'Fut', 'pretérito-imperfecto-1': 'Imp', 'pretérito-imperfecto-2': 'Imp',
         'afirmativo': 'Aff', 'negativo': 'Neg'}
PRON = ('yo ', 'tú ', 'vos ', 'él ', 'ella ', 'usted ', 'nosotros ', 'nosotras ', 'vosotros ', 'vosotras ',
        'ellos ', 'ellas ', 'ustedes ', 'no ')


REGULAR_FIX = {'pasar': 'hablar', 'resultar': 'hablar', 'gotear': 'hablar', 'suceder': 'temer'}


@functools.lru_cache(maxsize=None)
def conj(lemma):
    """{form: set((mood, tense, person, number, pronoun))} for simple (one-word) forms of a known verb.
    Returns None when verbecc does not have the verb in its tables (it would only be predicting)."""
    if not lemma or not re.search(r'(ar|er|ir|ír)$', lemma):
        return None
    try:
        c = _cg().conjugate(lemma).get_data()
    except Exception:
        return None
    if c['verb'].get('predicted'):
        return None
    if lemma in REGULAR_FIX:
        # verbecc files these regular verbs under defective (3rd-person-only) templates; use its
        # regular model verb with the stem swapped (RAE: pasar, resultar, gotear = amar; suceder = temer)
        model = REGULAR_FIX[lemma]
        m = conj(model)
        mstem, stem = model[:-2], lemma[:-2]
        return {stem + f[len(mstem):]: v for f, v in m.items() if f.startswith(mstem)}
    out = {}
    for m, tenses in c['moods'].items():
        if m not in MOOD:
            continue
        for tn, rows in tenses.items():
            if tn not in TENSE and m != 'condicional':
                continue
            if m == 'condicional' and tn != 'presente':
                continue
            for r in rows:
                for f in r['c']:
                    for p in PRON:
                        if f.startswith(p):
                            f = f[len(p):]
                    f = f.strip()
                    if ' ' in f:
                        continue
                    pr = str(r.get('pr', '')).split('.')[-1].strip("'>")
                    if pr == 'vos' or f == 'vos':
                        continue
                    out.setdefault(f, set()).add((MOOD[m], TENSE.get(tn, 'Pres'), str(r.get('p', '')).split('.')[-1],
                                                  str(r.get('n', '')), pr))
    if lemma == 'haber' and 'hay' in out and 'ha' not in out:
        # verbecc lists only impersonal «hay» for the 3rd person singular present; the auxiliary is «ha»
        # (RAE: he, has, ha, hemos, han)
        out['ha'] = set(out['hay'])
    # non-finite forms
    for m in ('infinitivo', 'gerundio', 'participo'):
        for tn, rows in c['moods'].get(m, {}).items():
            for r in rows:
                for f in r['c']:
                    out.setdefault(f, set()).add(({'infinitivo': 'Inf', 'gerundio': 'Ger', 'participo': 'Part'}[m], '', '', '', ''))
    return out


ENCL = re.compile(r'(me|te|se|nos|os|lo|la|los|las|le|les)$')


def split_enclitics(w):
    """«dámelo» -> ('da', ['me','lo']) trying successively shorter bases; base keeps accents removed
    only when an accent was added because of the clitics."""
    w = w.lower()
    cands = [(w, [])]
    base, cl = w, []
    for _ in range(3):
        m = ENCL.search(base)
        if not m or len(base) - len(m.group(1)) < 2:
            break
        cl = [m.group(1)] + cl
        base = base[:-len(m.group(1))]
        cands.append((base, list(cl)))
        if base != base.translate(STRIP):
            cands.append((base.translate(STRIP), list(cl)))
    return cands


def analyses(t, lemma=None):
    """verbecc analyses of token t: list of (lemma, mood, tense, person, number, pronoun, clitics).
    Only lemmas that one of the two parsers proposed (or the given lemma) are tried."""
    lemmas = set()
    if lemma:
        lemmas.add(lemma)
    else:
        if t.sp_lemma:
            lemmas.add(t.sp_lemma.lower())
        m = t.st_main()
        if m:
            lemmas.add(m['lemma'])
    out = []
    for L in lemmas:
        tab = conj(L)
        if not tab:
            continue
        for base, cl in split_enclitics(t.low):
            for a in tab.get(base, ()):
                # enclitics only attach to infinitive, gerund, affirmative imperative (and the
                # subjunctive forms used as usted/nosotros commands)
                if cl and a[0] not in ('Inf', 'Ger', 'Imp', 'Sub'):
                    continue
                out.append((L,) + a + (tuple(cl),))
    return out


def lemma_agreed(t):
    """lemma both parsers give and verbecc knows; or the single lemma for which verbecc
    has this exact form (resolves parser lemma errors like «dijistar»)."""
    m = t.st_main()
    a = t.sp_lemma.lower() if t.sp_lemma else None
    b = m['lemma'] if m else None
    if a and a == b:
        return a
    hits = {x[0] for x in analyses(t)}
    if len(hits) == 1:
        return next(iter(hits))
    return None


def verb_mood(t):
    """(lemma, mood) when both parsers say it is a finite verb with the same mood AND verbecc lists
    the surface form under that mood for that lemma. Otherwise None."""
    if not t.isverb():
        return None
    md = t.feat('Mood')
    if not md:
        return None
    L = lemma_agreed(t)
    if not L:
        return None
    for a in analyses(t, L):
        if a[1] == md:
            return (L, md)
    return None


def form_moods(t, L):
    """all moods verbecc allows for this surface form of lemma L."""
    return {a[1] for a in analyses(t, L)}
