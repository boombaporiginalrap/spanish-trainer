# python3 tools/b2splice.py N newblock.js : replaces the d: [...] and r: {...} section (up to "\nt: [") with the new block.
import sys,re
n=int(sys.argv[1]); f=f'b2/b2-{n:03d}.js'; s=open(f).read(); new=open(sys.argv[2]).read().strip()+'\n'
i=s.index('\nd: ['); j=s.index('\nt: [')
s=s[:i+1]+new+s[j+1:]
open(f,'w').write(s)
