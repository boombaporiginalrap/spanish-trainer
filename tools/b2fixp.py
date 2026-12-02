# python3 tools/b2fixp.py N "old=>new" ... : plain replacements limited to the g/p part (before "\nd: [").
import sys
n=int(sys.argv[1]); f=f'b2/b2-{n:03d}.js'; s=open(f).read(); i=s.index('\nd: [')
head,tail=s[:i],s[i:]
for arg in sys.argv[2:]:
    a,b=arg.split('=>'); 
    if a not in head: print('NOT FOUND:',a); continue
    head=head.replace(a,b)
open(f,'w').write(head+tail)
