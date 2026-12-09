"""Parse every line in $GTAG_WORK/all.json with spaCy (es_core_news_md). Keeps earlier parses in parsed.json."""
import json, os, spacy
WORK = os.environ.get('GTAG_WORK', '/tmp/gtag')
n = spacy.load('es_core_news_md')
P = json.load(open(WORK + '/parsed.json')) if os.path.exists(WORK + '/parsed.json') else {}
L = [t for t, _ in json.load(open(WORK + '/all.json')) if t not in P]
for s, d in zip(L, n.pipe(L, batch_size=256)):
    P[s] = [[t.text, t.lemma_, t.pos_, str(t.morph), t.dep_, t.head.i, t.idx] for t in d]
json.dump(P, open(WORK + '/parsed.json', 'w'), ensure_ascii=False)
print(len(L), 'new,', len(P), 'total')
