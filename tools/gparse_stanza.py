"""Second, independent parse of every line in $GTAG_WORK/all.json with Stanza (Stanford NLP,
Universal Dependencies Spanish models). Writes $GTAG_WORK/parsed_stanza.json, checkpointing as it goes.

Per line: list of words [text, lemma, upos, feats, deprel, head (global word index, -1 = root),
start_char of the surface token, surface token text]. Multi-word tokens (del, dámelo) are split
into their words; each keeps the surface token's offset and text so it can be lined up with spaCy.
"""
import json, os, sys, time
import stanza

WORK = os.environ.get('GTAG_WORK', '/tmp/gtag')
OUT = WORK + '/parsed_stanza.json'
P = json.load(open(OUT)) if os.path.exists(OUT) else {}
L = [t for t, _ in json.load(open(WORK + '/all.json'))]
L = list(dict.fromkeys(t for t in L if t not in P))
nlp = stanza.Pipeline('es', processors='tokenize,mwt,pos,lemma,depparse', use_gpu=False,
                      logging_level='WARN', download_method=None)


def conv(doc):
    out = []
    for sent in doc.sentences:
        base = len(out)
        for tok in sent.tokens:
            for w in tok.words:
                out.append([w.text, w.lemma, w.upos, w.feats or '', w.deprel,
                            (base + w.head - 1) if w.head else -1, tok.start_char, tok.text])
    return out


B = 200
t0 = time.time()
for i in range(0, len(L), B):
    chunk = L[i:i + B]
    docs = nlp.bulk_process(chunk)
    for s, d in zip(chunk, docs):
        P[s] = conv(d)
    if (i // B) % 10 == 9 or i + B >= len(L):
        tmp = OUT + '.tmp'
        json.dump(P, open(tmp, 'w'), ensure_ascii=False)
        os.replace(tmp, OUT)
        print(f'{i + len(chunk)}/{len(L)} {time.time() - t0:.0f}s', flush=True)
print('done', len(P))
