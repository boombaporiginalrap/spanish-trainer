import json,re
rows=json.load(open('all.json'))
pro=re.compile(r"(?<![\wáéíóúñ])(le|les)(?![\wáéíóúñ])",re.I)
def hit(s):
  if pro.search(s): return True
  for w in re.findall(r"[A-Za-záéíóúñÁÉÍÓÚÑ]+",s):
    lw=w.lower()
    if re.search(r"(arle|erle|irle|arles|erles|irles)$",lw): return True
    if re.search(r"(le|les)$",lw) and re.search(r"[áéíóú]",lw) and w[0].islower() and not re.search(r"bles?$",lw): return True
  return False
seen={}
for loc,es,en,parts in rows:
  if hit(es): seen.setdefault((es,en),[parts,[]])[1].append(loc)
L=[{"es":es,"en":en,"parts":v[0],"locs":v[1]} for (es,en),v in seen.items()]
json.dump(L,open('le.json','w'),ensure_ascii=False); print(len(rows),len(L))
