"""Download the PCIC inventories (Instituto Cervantes) and extract one text file per level into
$GTAG_WORK/pcic/: A1.txt … C2.txt (Gramática), funciones_A1.txt …, tacticas_pragmaticas_*.txt,
nociones_generales_*.txt. Each table caption becomes a '## x.y. Title' line."""
import os, re, urllib.request, lxml.html
WORK = os.environ.get('GTAG_WORK', '/tmp/gtag'); OUT = WORK + '/pcic'; os.makedirs(OUT, exist_ok=True)
BASE = 'https://cvc.cervantes.es/ensenanza/biblioteca_ele/plan_curricular/niveles/'
KINDS = {'02_gramatica': '', '05_funciones': 'funciones_', '06_tacticas_pragmaticas': 'tacticas_pragmaticas_',
         '08_nociones_generales': 'nociones_generales_'}
def lines(el):
    for e in el.iter():
        if e.tag in ('p', 'li', 'br', 'h4', 'h5', 'h6', 'div', 'ul', 'ol', 'tr', 'dt', 'dd'):
            e.tail = '\n' + (e.tail or '')
            if e.tag != 'br': e.text = '\n' + (e.text or '')
    t = re.sub(r'[ \t\r\x85\xa0]+', ' ', el.text_content())
    return [l.strip() for l in t.split('\n') if l.strip()]
for kind, prefix in KINDS.items():
    per = {}
    for rng in ('a1-a2', 'b1-b2', 'c1-c2'):
        f = f'{OUT}/{kind}_inventario_{rng}.htm'
        if not os.path.exists(f):
            urllib.request.urlretrieve(f'{BASE}{kind}_inventario_{rng}.htm', f)
        doc = lxml.html.fromstring(open(f, 'rb').read().decode('utf-8', 'replace'))
        for t in doc.xpath('//table'):
            cap = re.sub(r'\s+', ' ', t.xpath('caption')[0].text_content()).strip() if t.xpath('caption') else ''
            ths = [th.text_content().strip() for th in t.xpath('.//thead//th')]
            for lv, td in zip(ths, t.xpath('./tbody/tr/td')):
                if lv and lv.lower() in rng:
                    per.setdefault(lv, []).append('## ' + cap); per[lv] += lines(td)
    for lv, ls in per.items():
        open(f'{OUT}/{prefix}{lv}.txt', 'w').write('\n'.join(ls))
    print(kind, {k: len(v) for k, v in per.items()})
