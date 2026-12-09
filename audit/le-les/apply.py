# Apply verdict files: replace each line's old English (and Spanish, if given) in the source files.
import json,glob,sys,os
os.chdir('/home/user/spanish-trainer')
L=json.load(open('audit/le-les/lines.json'))
files=[f for f in glob.glob('**/*.js',recursive=True)+['index.html'] if not f.startswith(('bundle/','audit/','node_modules/','tools/'))]
src={f:open(f,encoding='utf-8').read() for f in files}
done=json.load(open('audit/le-les/applied.json')) if os.path.exists('audit/le-les/applied.json') else []
esc=lambda s: json.dumps(s,ensure_ascii=False)[1:-1]
miss=[]
for vf in sorted(glob.glob('audit/le-les/verdicts-*.json')):
  for fx in json.load(open(vf))['fixes']:
    if fx['i'] in done: continue
    r=L[fx['i']]; pairs=[]
    if 'en' in fx: pairs.append((r['en'],fx['en']))
    if 'es' in fx: pairs.append((r['es'],fx['es']))
    for old,new in pairs:
      n=0
      for f in files:
        for o,nw in ((esc(old),esc(new)),(old,new)):
          q='"'+o+'"'
          c=src[f].count(q)
          if c: src[f]=src[f].replace(q,'"'+nw+'"'); n+=c; break
      if n==0: miss.append((fx['i'],old[:70]))
    done.append(fx['i'])
for f in files: 
  if src[f]!=open(f,encoding='utf-8').read(): open(f,'w',encoding='utf-8').write(src[f])
json.dump(done,open('audit/le-les/applied.json','w'))
print('applied',len(done),'missing',miss)
