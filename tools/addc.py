#!/usr/bin/env python3
"""Add a Caribbean (PR/DR) form to a level phrase by exact headline.
usage: tools/addc.py c1/c1-027.js "¿Cómo lo vives ahora, con la distancia?" '{"both":"...","note":"..."}'
Inserts c:{...} into the phrase's 9th element (creating null placeholders as needed)."""
import sys, json, re
path, head, cj = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
s = open(path, encoding='utf-8').read()
key = ' ["' + head + '", '
i = s.find(key); assert i >= 0, 'headline not found'
# find end of this phrase entry: bracket matching from '[' at i+1
j = i + 1; depth = 0; instr = False; esc = False
while True:
    ch = s[j]
    if instr:
        if esc: esc = False
        elif ch == '\\': esc = True
        elif ch == '"': instr = False
    else:
        if ch == '"': instr = True
        elif ch == '[': depth += 1
        elif ch == ']':
            depth -= 1
            if depth == 0: break
    j += 1
entry = s[i+1:j+1]
# count top-level elements
def split_top(t):
    parts=[];d=0;ins=False;e=False;start=1
    for k,ch in enumerate(t):
        if ins:
            if e:e=False
            elif ch=='\\':e=True
            elif ch=='"':ins=False
            continue
        if ch=='"':ins=True
        elif ch in '[{':d+=1
        elif ch in ']}':
            d-=1
            if d==0: parts.append(t[start:k]); break
        elif ch==',' and d==1: parts.append(t[start:k]); start=k+1
    return parts
parts = split_top(entry)
cstr = 'c: ' + json.dumps(cj, ensure_ascii=False)
if len(parts) >= 9:
    last = parts[8].strip()
    assert last.startswith('{') and 'c:' not in last, 'unexpected 9th element'
    new = entry[:entry.rfind('}')] + ', ' + cstr + ' }]'
    new = new.replace('{ , ', '{ ')
else:
    pad = ',\n  null' * (8 - len(parts))
    new = entry[:-1] + pad + ',\n  { ' + cstr + ' }]'
s = s[:i+1] + new + s[j+1:]
open(path, 'w', encoding='utf-8').write(s)
print('ok', head)
