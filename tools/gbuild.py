import os
import json
WORK = os.environ.get('GTAG_WORK', '/tmp/gtag')
# Rules re-done with tools/gtag2.py (PCIC rulebook + spaCy/Stanza/verbecc agreement) come from tags2.json;
# the others keep their tags from tools/gtag.py until they are ported. 'saber' is not in the PCIC: dropped.
NEW = {'subj-wish', 'subj-emo', 'subj-conj', 'subj-rel', 'subj-past', 'si', 'lo-le', 'le-to', 'le-no-to', 'se-lo', 'clitic', 'accid', 'perfect', 'cond', 'fut-prob', 'cmd', 'imp-pret', 'periph', 'hace', 'ser-estar', 'por-para', 'pers-a', 'lo-neut', 'rel', 'prep-inf', 'comp', 'se-one', 'article'}
DROP = {'saber', 'verb-se'}
OLD = json.load(open(WORK + '/tags.json'))
NEW_T = json.load(open(WORK + '/tags2.json'))
T = {}
for s, L in OLD.items():
    keep = [[r, e] for r, e in L if r not in NEW and r not in DROP]
    if keep:
        T[s] = keep
for s, L in NEW_T.items():
    for x in L:
        if x[0] in NEW:
            T.setdefault(s, []).append([x[0], x[1]])
def fnv(s, h):
    for ch in s.encode('utf-16-le').decode('utf-16-le'):
        # iterate UTF-16 code units like JS charCodeAt
        pass
    return h
def h64(s):
    b = s.encode('utf-16-le'); units = [b[i] | (b[i+1] << 8) for i in range(0, len(b), 2)]
    a = 0x811c9dc5; c = 0x9747b28c
    for u in units:
        a ^= u; a = (a * 0x01000193) & 0xffffffff
        c ^= u; c = (c * 0x01000193) & 0xffffffff
    return format(a, '08x') + format(c, '08x')[:4]
X = []; XI = {}; M = {}
ORDER = ['lo-le','le-to','le-no-to','se-lo','clitic','se-one','accid','verb-se','subj-wish','subj-emo','subj-conj','subj-rel','subj-past','si','cond','cmd','perfect','imp-pret','fut-prob','ser-estar','por-para','pers-a','lo-neut','periph','rel','prep-inf','hace','article','comp']
seen = set()
for s, L in T.items():
    L = sorted(L, key=lambda x: ORDER.index(x[0]))
    idx = []
    seen_e = set()
    for r, e in L:
        if (r, e) in seen_e:
            continue
        seen_e.add((r, e))
        k = r + '|' + e
        if k not in XI: XI[k] = len(X); X.append(k)
        idx.append(XI[k])
    k = h64(s.strip())
    if k in M and M[k] != idx: print('COLLISION', s[:60])
    M[k] = ','.join(map(str, idx))
out = 'window.CONTENT = window.CONTENT || {};\n/* Grammar tags: which grammar note applies to each phrase or dialogue line, with a one-line explanation. Built by tools/gbuild.py from tools/gtag2.py (PCIC rules) and tools/gtag.py. */\nwindow.CONTENT.gtags = ' + json.dumps({'x': X, 'm': M}, ensure_ascii=False, separators=(',', ':')) + ';\n'
open('/home/user/spanish-trainer/content/gtags.js', 'w').write(out)
print(len(X), len(M), len(out.encode()))
