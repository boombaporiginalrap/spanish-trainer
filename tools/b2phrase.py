# python3 tools/b2phrase.py N "Old headline" newentry.js : replaces one phrase entry (from ' ["Old headline",' to the next phrase or the end of p).
import sys
n=int(sys.argv[1]); old=sys.argv[2]; new=open(sys.argv[3]).read().rstrip().rstrip(',')
f=f'b2/b2-{n:03d}.js'; s=open(f).read()
i=s.index(' ['+'"'+old+'",')
pend=s.index('\n],\nd: [',i)
nxt=s.find('\n ["',i+5)
j = nxt+1 if (nxt!=-1 and nxt<pend) else pend
last = (j==pend)
s=s[:i]+' '+new.lstrip()+('' if last else ',\n')+s[j:]
open(f,'w').write(s)
