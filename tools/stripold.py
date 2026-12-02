# Removes from the old exact-src files any unit that has a v2 block in a w*.txt file.
import os,re
d='/home/user/spanish-trainer/exact-src'
v2=set()
for f in os.listdir(d):
    if f.startswith('w') and f.endswith('.txt'):
        v2|=set(re.findall(r'^## (\S+) v2',open(os.path.join(d,f)).read(),re.M))
for f in sorted(os.listdir(d)):
    if f.startswith('w') or not f.endswith('.txt'): continue
    s=open(os.path.join(d,f)).read()
    parts=re.split(r'(?m)^(?=## )',s)
    keep=[p for p in parts if not (re.match(r'## (\S+)',p) and re.match(r'## (\S+)',p).group(1) in v2)]
    if len(keep)!=len(parts): open(os.path.join(d,f),'w').write(''.join(keep).rstrip()+'\n')
print('v2 units:',len(v2))
