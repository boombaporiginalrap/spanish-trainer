import json,re,sys
rows=json.load(open('rows.json'))
def eng(e): return e.split(' (=')[0].split(' | ')[0]
def W(w): return re.compile(r'(?<![a-záéíóúñ])'+w+r'(?![a-záéíóúñ])',re.I)
checks={
 "enat":(W('en'), lambda s,e: re.search(r'\bat\b',e) and not re.search(r'(?<![a-záéíóúñ])(a|al)(?![a-záéíóúñ])',s,re.I)),
 "llama":(re.compile(r'(se|te|me|le) llam|llamarse',re.I), lambda s,e: re.search(r'\bcalled\b|name',e)),
 "acabar":(W(r'acab\w+ de'), lambda s,e: re.search(r'\bjust\b',e)),
 "dias":(re.compile(r'(los|el) (lunes|martes|miércoles|jueves|viernes|sábados?|domingos?)',re.I), lambda s,e: re.search(r'\bon (Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)days?',e)),
 "alas":(re.compile(r'a las (una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce)',re.I), lambda s,e: re.search(r'\bat (one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\b',e)),
 "bdias":(re.compile('buenos días',re.I), lambda s,e: 'Good morning' in e),
 "btardes":(re.compile('buenas tardes',re.I), lambda s,e: re.search(r'Good afternoon(?!s)',e)),
 "perdon":(W(r'perd[oó]n'), lambda s,e: re.search(r'\bSorry\b',e,re.I)),
 "antes":(W('antes de'), lambda s,e: re.search(r'\b[Bb]efore (?!of)',e)),
 "despues":(W('después de'), lambda s,e: re.search(r'\b[Aa]fter (?!of)',e)),
 "encasa":(W('en casa'), lambda s,e: re.search(r'\bat home\b',e)),
 "denoche":(W('de noche'), lambda s,e: re.search(r'\bat night\b',e)),
 "enlinea":(W('en línea'), lambda s,e: re.search(r'online',e)),
 "razon":(W('razón'), lambda s,e: re.search(r"\bright\b",e)),
}
k=sys.argv[1]; sre,f=checks[k]
for r in rows:
    if sre.search(r[1]) and f(r[1],eng(r[2])): print(r[0],'\t',r[1],'\t',r[2])
