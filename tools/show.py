import json,sys,re
rows=json.load(open('rows.json'))
want=set(sys.argv[1:])
for loc,es,en in rows:
    u=loc.split('|')[0]
    unit=u if re.match(r'^P?\d+$',u) else u.rsplit('-',1)[0]
    if unit in want:
        if '|' in loc and loc.split('|')[1][:1] in '+-': en=en.split(' | ')[0]
        en=re.sub(r'\s+\[v \{.*$','',en)
        print(f'{loc}\t{es}\t{en}')
