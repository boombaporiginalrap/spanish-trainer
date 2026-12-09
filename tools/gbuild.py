import os
import json
T = json.load(open(os.environ.get('GTAG_WORK', '/tmp/gtag') + '/tags.json'))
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
ORDER = ['lo-le','le-to','le-no-to','se-lo','clitic','se-one','accid','verb-se','subj-wish','subj-emo','subj-conj','subj-rel','subj-past','si','cond','cmd','perfect','imp-pret','fut-prob','ser-estar','por-para','pers-a','lo-neut','periph','rel','prep-inf','hace','saber','article','comp']
seen = set()
for s, L in T.items():
    L = sorted(L, key=lambda x: ORDER.index(x[0]))
    idx = []
    for r, e in L:
        k = r + '|' + e
        if k not in XI: XI[k] = len(X); X.append(k)
        idx.append(XI[k])
    k = h64(s.strip())
    if k in M and M[k] != idx: print('COLLISION', s[:60])
    M[k] = ','.join(map(str, idx))
out = 'window.CONTENT = window.CONTENT || {};\n/* Grammar tags: which grammar note applies to each phrase or dialogue line, with a one-line explanation. Built by tools/gtag.py. */\nwindow.CONTENT.gtags = ' + json.dumps({'x': X, 'm': M}, ensure_ascii=False, separators=(',', ':')) + ';\n'
open('/home/user/spanish-trainer/content/gtags.js', 'w').write(out)
print(len(X), len(M), len(out.encode()))
