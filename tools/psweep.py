import re,glob,collections
C=collections.Counter()
for f in glob.glob('/home/user/spanish-trainer/exact-src/*.txt'):
    for ln in open(f,encoding='utf-8'):
        if ln.startswith('p = '):
            for c in ln[4:].rstrip('\n').split(' · '):
                if ' = ' in c: C[c.strip()]+=1
C=list(C)
def W(w): return re.compile(r'(?<![a-záéíóúñ])'+w+r'(?![a-záéíóúñ])',re.I)
tests=[
 ("en->at", W('en'), lambda s,g: re.search(r'\bat\b',g) and not W('a|al').search(s)),
 ("antes de->before(no of)", W('antes de'), lambda s,g: re.search(r'\bbefore (?!of)',g,re.I)),
 ("después de", W('después de'), lambda s,g: re.search(r'\bafter (?!of)',g,re.I)),
 ("perdón->sorry", W('perd[oó]n'), lambda s,g: 'sorry' in g.lower()),
 ("buenos días", re.compile('buenos días',re.I), lambda s,g: 'morning' in g),
 ("buenas tardes", re.compile('buenas tardes',re.I), lambda s,g: re.search('afternoon(?!s)',g)),
 ("se llama->called", re.compile(r'(se|te) llam',re.I), lambda s,g: 'called' in g or 'name' in g),
 ("acab de->just", W(r'acab\w+ de'), lambda s,g: 'just' in g),
 ("en casa->at home", W('en casa'), lambda s,g: 'at home' in g),
 ("en línea->online", W('en línea'), lambda s,g: 'online' in g),
 ("por (día..)->per", re.compile(r'por (día|semana|mes|hora|kilo|persona|noche|grupo)',re.I), lambda s,g: 'per' in g.split()),
 ("los/el día->on", re.compile(r'(los|el) (lunes|martes|miércoles|jueves|viernes|sábados?|domingos?)',re.I), lambda s,g: re.search(r'\bon \w*days?',g,re.I)),
 ("a las N->at N", re.compile(r'a las (una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce)',re.I), lambda s,g: re.search(r'\bat (one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\b',g)),
 ("hace+time->ago", re.compile(r'hace (un|una|dos|tres|cinco|diez|mucho|poco|años|rato|meses|días|semanas)',re.I), lambda s,g: ' ago' in g and 'makes' not in g),
 ("hacer->other verb", W(r'(hac|hag|hic|hiz|har|hech)\w*'), lambda s,g: not re.search(r'\b(make|makes|made|making|do|does|did|done|doing)\b',g)),
 ("se gets", W('se'), lambda s,g: re.search(r'\b(gets?|got)\b',g)),
 ("de->'s", W('de|del'), lambda s,g: re.search(r"[a-z]'s\b",g) and not re.search(r"\b(it|that|what|there|let|he|she|who|here|where)'s\b",g,re.I)),
 ("ventanilla etc 'at what'", re.compile(r'en qu[eé]',re.I), lambda s,g: 'at what' in g),
]
import sys
for name,sre,f in tests:
    hits=[c for c in C if sre.search(c.split(' = ',1)[0]) and f(*c.split(' = ',1))]
    print(f"== {name}: {len(hits)}")
    for h in hits[:int(sys.argv[1]) if len(sys.argv)>1 else 30]: print('   ',h)
