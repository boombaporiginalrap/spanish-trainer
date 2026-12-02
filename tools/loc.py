import re,sys
unit=None; cur=None; out=[]
for ln in open('all-dump.txt'):
    ln=ln.rstrip('\n')
    if ln.startswith('## '): unit=ln.split()[1]; continue
    m=re.match(r'@(\S+) (.*?) == (.*)$',ln)
    if m: cur=m.group(1); out.append((f'{cur}|@',m.group(2),m.group(3))); continue
    m=re.match(r'  e(\d) (.*?) == (.*)$',ln)
    if m: out.append((f'{cur}|e{m.group(1)}',m.group(2),m.group(3))); continue
    m=re.match(r'  ([+-]) (.*?) == (.*)$',ln)
    if m: out.append((f'{cur}|{m.group(1)}{m.group(2)}',m.group(2),m.group(3))); continue
    m=re.match(r'  c (\{.*?\}) == (.*)$',ln)
    if m: out.append((f'{cur}|c',m.group(1),m.group(2))); continue
    m=re.match(r'([DHW]\d+) (.*?) == (.*)$',ln)
    if m: out.append((f'{unit}|{m.group(1)}',m.group(2),m.group(3))); continue
import json; json.dump(out,open('rows.json','w'),ensure_ascii=False)
se=re.compile(r'(?<![a-záéíóúñ])se(?![a-záéíóúñ])',re.I)
hac=re.compile(r'(?<![a-záéíóúñ])(hac|hic|hiz|har|hag|hech|deshac)[a-záéíóúñ]*',re.I)
dm=re.compile(r'\b(make|makes|made|making|do|does|did|done|doing)\b',re.I)
get=re.compile(r"\b(gets?|got|gotten|getting)\b|\b(is|are|was|were|be|been|being|isn't|aren't|wasn't|weren't)( not)? [a-z]+(ed|en|made|paid|sold|done|said|known|seen|brought|taken|given|left|found|told|kept|heard|worn|put|cut|set|shut|spent|built|sent|held|lost|meant|read|run|won|bought|caught|taught|thought)\b",re.I)
A=[r for r in out if se.search(r[1]) and get.search(r[2])]
B=[r for r in out if hac.search(r[1]) and not dm.search(r[2].split(' (=')[0])]
open('candA.tsv','w').write('\n'.join('\t'.join(r) for r in A)); open('candB.tsv','w').write('\n'.join('\t'.join(r) for r in B))
print(len(out),len(A),len(B))
