import re,glob,sys,json
CON={"it's":"it is","i'm":"i am","he's":"he is","she's":"she is","you're":"you are","we're":"we are","they're":"they are","don't":"do not","doesn't":"does not","didn't":"did not","isn't":"is not","aren't":"are not","wasn't":"was not","can't":"can not","cannot":"can not","won't":"will not","i'll":"i will","that's":"that is","there's":"there is","what's":"what is","let's":"let us","haven't":"have not","hasn't":"has not","i've":"i have","you've":"you have","we've":"we have","i'd":"i would","you'd":"you would","wouldn't":"would not","couldn't":"could not","shouldn't":"should not","weren't":"were not","who's":"who is","here's":"here is"}
def norm(s):
    s=s.lower().replace('’',"'")
    s=re.sub(r'\(.*?\)','',s)
    s=re.sub(r'\.\.\.|…',' ',s); s=re.sub(r'[.,!?¿¡:;"«»—–-]',' ',s)
    w=[CON.get(x,x) for x in s.split()]
    return ' '+' '.join(w)+' '
bad=[]
for f in sorted(glob.glob('*.txt')):
    cur=None;eng=None
    for ln in open(f,encoding='utf-8'):
        ln=ln.rstrip('\n')
        m=re.match(r'@(\S+) = (.*)',ln)
        if m: cur=m.group(1); full=m.group(2); eng=norm(full.split(' (=')[0]); continue
        if ln.startswith('p = ') and eng:
            for c in ln[4:].split(' · '):
                if ' = ' not in c: continue
                graw=c.split(' = ',1)[1]
                segs=[norm(x).strip() for x in re.split(r'\.\.\.|…',re.sub(r'\(.*?\)','',graw))]
                segs=[x for x in segs if x]
                if not segs: continue
                pos=0; ok=True
                for sg in segs:
                    k=eng.find(' '+sg+' ',pos)
                    if k<0: ok=False;break
                    pos=k+len(sg)
                if not ok: bad.append((cur,c,full))
json.dump(bad,open('/tmp/claude-0/-home-user/2bd1d2f6-0f90-5112-92da-27dcfd45da5f/scratchpad/pbad.json','w'),ensure_ascii=False)
print(len(bad))
