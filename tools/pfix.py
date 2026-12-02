import re,glob,sys
fixes={}
for ln in open(sys.argv[1],encoding='utf-8'):
    ln=ln.rstrip('\n')
    if not ln.strip(): continue
    u,o,n=ln.split('\t'); fixes.setdefault(u,[]).append((o,n))
done=set()
for f in glob.glob('/home/user/spanish-trainer/exact-src/*.txt'):
    L=open(f,encoding='utf-8').read().split('\n'); cur=None; ch=False
    for i,ln in enumerate(L):
        m=re.match(r'@(\S+) = ',ln)
        if m: cur=m.group(1); continue
        if ln.startswith('p = ') and cur in fixes:
            parts=ln[4:].split(' · ')
            for o,n in fixes[cur]:
                if o in parts:
                    parts=[n if p==o else p for p in parts]; done.add((cur,o))
            new='p = '+' · '.join(parts)
            if new!=ln: L[i]=new; ch=True
    if ch: open(f,'w',encoding='utf-8').write('\n'.join(L))
miss=[(u,o) for u in fixes for o,n in fixes[u] if (u,o) not in done]
print('applied',len(done),'missing',miss)
