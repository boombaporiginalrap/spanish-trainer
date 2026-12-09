"""Print a random sample of sentences for every distinct trigger in tags2.json, for manual reading.
usage: python3 tools/gverify/samples.py [prefix] > out.txt"""
import json, collections, random, re, sys, os
WORK = os.environ.get('GTAG_WORK', '/tmp/gtag')
pre = sys.argv[1] if len(sys.argv) > 1 else ''
t = json.load(open(WORK + '/tags2.json'))
by = collections.defaultdict(list)
for s, v in t.items():
    for x in v:
        if x[2].startswith(pre):
            by[x[2]].append((s, x[1]))
random.seed(int(os.environ.get('SEED', 1)))
for k, L in sorted(by.items(), key=lambda x: -len(x[1])):
    print(f'## {k} ({len(L)})')
    print('   EXPL:', L[0][1])
    for s, e in random.sample(L, min(len(L), int(os.environ.get('N', 5)))):
        m = re.match(r'«([^»]*)»', e)
        w = m.group(1) if m else ''
        i = max(0, s.find(w))
        disp = re.findall(r'«[^»]*»', e)[1:2]
        print('   -', s[max(0, i - 90):i + 40].replace('\n', ' '), '  [' + w + ']', disp)
