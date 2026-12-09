import json, glob, os
base = os.path.join(os.path.dirname(__file__), '..', 'usted-src')
cand = {}
for line in open(os.path.join(base, '_candidates.tsv'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 3: cand[p[0]] = p[2]
m = {}
for f in sorted(glob.glob(os.path.join(base, 'b*.tsv'))):
    for line in open(f, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line: continue
        i, u = line.split('\t', 1)
        if i not in cand: raise SystemExit('unknown id ' + i + ' in ' + f)
        if cand[i] != u: m[cand[i]] = u
for f in sorted(glob.glob(os.path.join(base, 'x*.tsv'))):
    for line in open(f, encoding='utf-8'):
        line = line.rstrip('\n')
        if line: a, u = line.split('\t', 1); m[a] = u
# A later fix may be keyed by an earlier usted text: follow the chain a -> b -> c.
for a in list(m):
    seen = set()
    while m[a] in m and m[m[a]] != m[a] and m[a] not in seen:
        seen.add(m[a]); m[a] = m[m[a]]
out = os.path.join(base, '..', 'content', 'usted.js')
parts = json.load(open(os.path.join(base, 'parts.json'), encoding='utf-8'))
open(out, 'w', encoding='utf-8').write('window.CONTENT = window.CONTENT || {};\nwindow.CONTENT.usted = ' + json.dumps(m, ensure_ascii=False, indent=0) + ';\nwindow.CONTENT.ustedParts = ' + json.dumps(parts, ensure_ascii=False, indent=0) + ';\n')
fem = {}
for f in sorted(glob.glob(os.path.join(base, 'fem-*.tsv'))):
    for line in open(f, encoding='utf-8'):
        line = line.rstrip('\n')
        if line:
            a, u = line.split('\t', 1)
            if a not in m.values(): raise SystemExit('fem key is not a usted line: ' + a)
            fem[a] = u
open(out, 'a', encoding='utf-8').write('window.CONTENT.fem = Object.assign(window.CONTENT.fem || {}, ' + json.dumps(fem, ensure_ascii=False, indent=0) + ');\n')
print(len(m), 'usted lines,', len(fem), 'fem usted lines')
