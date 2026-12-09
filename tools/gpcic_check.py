"""Provenance check for tools/gpcic.py: every quoted PCIC example must occur in the downloaded PCIC
text ($GTAG_WORK/pcic/*.txt). Prints the level and section where it was found, and flags entries
whose quote is not found or whose stated level differs. Entries marked '(category member…)' are
members of a PCIC category, not quotes; they are listed separately."""
import os, re, glob, sys
sys.path.insert(0, os.path.dirname(__file__))
import gpcic
WORK = os.environ.get('GTAG_WORK', '/tmp/gtag')
docs = []
for f in sorted(glob.glob(WORK + '/pcic/*.txt')):
    b = os.path.basename(f)[:-4]
    m = re.match(r'(?:(funciones|tacticas_pragmaticas|nociones_generales)_)?([ABC][12])$', b)
    if not m: continue
    kind = {'funciones': 'Func', 'tacticas_pragmaticas': 'Tact', 'nociones_generales': 'Noc', None: 'Gram'}[m.group(1)]
    sec = ''
    for line in open(f):
        line = line.strip()
        if line.startswith('## '): sec = line[3:].split(' ')[0]; continue
        docs.append((kind, m.group(2), sec, line))
def norm(s): return re.sub(r'\s+', ' ', s.replace('…', '...')).strip().lower()
def find(q):
    qn = norm(q).rstrip('.')
    parts = [p.strip() for p in re.split(r'\.\.\.|…', qn) if len(p.strip()) > 3]
    hits = []
    for k, lv, sec, line in docs:
        ln = norm(line)
        if qn in ln or (parts and all(p in ln for p in parts)):
            hits.append((k, lv, sec))
    return hits
bad = 0; cat = []
EXTRA = {'SUBJ_NOUNS': gpcic.SUBJ_NOUNS, 'SUBJ_CLEFT': {'cleft': gpcic.SUBJ_CLEFT}, 'SUBJ_JUDGE_ANY_ADJ': {'adj': gpcic.SUBJ_JUDGE_ANY_ADJ}, 'SUBJ_LOCUTION_REF': gpcic.SUBJ_LOCUTION_REF}
for name, d in EXTRA.items():
    for k, v in d.items():
        lvl, ref, ex = v[-3:]
        if 'category member' in ex: cat.append((name, k, lvl, ex)); continue
        h = find(ex) or find(re.split(r'[(/\[]', ex)[0])
        tag = 'OK ' if h and any(x[1] == lvl for x in h) else ('LVL' if h else 'NOT')
        if tag != 'OK ': bad += 1
        print(f'{tag} {name}:{k} [{lvl}] {ex!r} -> {sorted(set(h))[:4]}')
for name in ['SUBJ_VERBS', 'SUBJ_NEG_VERBS', 'SUBJ_JUDGE', 'SUBJ_JUDGE_NEG', 'SUBJ_INDEP', 'SUBJ_CONJ', 'SUBJ_REL', 'SI']:
    for k, v in getattr(gpcic, name).items():
        ex = v[-1] if name in ('SUBJ_JUDGE', 'SUBJ_JUDGE_NEG') else v[3]
        lvl = v[0] if name in ('SUBJ_JUDGE', 'SUBJ_JUDGE_NEG') else v[1]
        if 'category member' in ex: cat.append((name, k, lvl, ex)); continue
        h = find(ex)
        if not h:
            # try the part before the first parenthesis / slash
            h = find(re.split(r'[(/]', ex)[0])
        tag = 'OK ' if h and any(x[1] == lvl for x in h) else ('LVL' if h else 'NOT')
        if tag != 'OK ': bad += 1
        print(f'{tag} {name}:{k} [{lvl}] {ex!r} -> {sorted(set(h))[:4]}')
print('\ncategory members (not quotes):')
for c in cat: print('  ', *c)
print('\nproblems:', bad)
