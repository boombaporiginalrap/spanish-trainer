# python3 tools/b2rep.py N pairs.txt : apply "old|||new" lines to the g/p part only.
import sys
n=int(sys.argv[1]); f=f'b2/b2-{n:03d}.js'; s=open(f).read(); i=s.index('\nd: ['); h,t=s[:i],s[i:]
for line in open(sys.argv[2]).read().split('\n'):
    if '|||' not in line: continue
    a,b=line.split('|||')
    if a not in h: print(n,'NF:',a[:70])
    h=h.replace(a,b)
open(f,'w').write(h+t)
