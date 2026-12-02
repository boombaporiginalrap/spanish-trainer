import json,re,sys
rows={r[0]:r for r in json.load(open('rows.json'))}
out=[];bad=[]
for ln in open(sys.argv[1],encoding='utf-8'):
    ln=ln.rstrip('\n')
    if not ln.strip() or ln.startswith('#'): continue
    parts=ln.split('\t'); loc=parts[0]; pairs=parts[1:]
    if loc not in rows: bad.append(('noloc',loc)); continue
    e=re.sub(r'\s+\[v \{.*$','',rows[loc][2])
    if loc.split('|')[1].startswith(('+','-')): e=e.split(' | ')[0]
    if loc.endswith('|c'):
        m=re.search(r'"(?:all|pr|dr)":"(.*?)"\}?$',e); e=json.loads('"'+m.group(1)+'"') if m else e
    ne=e
    for p in pairs:
        o,n=p.split(' => ')
        if o not in ne: bad.append((loc,o)); continue
        ne=ne.replace(o,n)
    if ne!=e: out.append(f'{loc}\t{ne}')
open(sys.argv[2],'w').write('\n'.join(out)+'\n')
print(len(out),'bad',bad)
