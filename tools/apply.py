import re,sys,glob
SRC='/home/user/spanish-trainer/exact-src/'
files={f:open(f).read().split('\n') for f in sorted(glob.glob(SRC+'w*.txt'))}
def find_unit(u):
    for f,L in files.items():
        for i,l in enumerate(L):
            if l.strip()==f'## {u} v2':
                j=i+1
                while j<len(L) and not L[j].startswith('## '): j+=1
                return f,i,j
    return None
def find_id(pid):
    for f,L in files.items():
        for i,l in enumerate(L):
            if l.startswith(f'@{pid} = '):
                j=i+1
                while j<len(L) and not L[j].startswith('@') and not L[j].startswith('## ') and not re.match(r'^[DHW]\d+ =',L[j]): j+=1
                return f,i,j
    return None
miss=[];n=0
for raw in open(sys.argv[1]):
    raw=raw.rstrip('\n')
    if not raw.strip() or raw.startswith('#'): continue
    loc,new=raw.split('\t',1); key,sub=loc.split('|',1)
    if re.match(r'^[DHW]\d+$',sub):
        r=find_unit(key)
        if not r: miss.append(loc); continue
        f,a,b=r; L=files[f]; k=[i for i in range(a,b) if L[i].startswith(sub+' = ')]
        if not k: miss.append(loc); continue
        old=L[k[0]]; reg=''
        if sub[0]=='W' and ' | ' in old: reg=' | '+old.split(' | ',1)[1]
        L[k[0]]=f'{sub} = {new}{reg}'; n+=1; continue
    r=find_id(key)
    if not r: miss.append(loc); continue
    f,a,b=r; L=files[f]
    if sub=='@': L[a]=f'@{key} = {new}'; n+=1; continue
    if sub in('e0','e1','c','cpr','cdr'):
        k=[i for i in range(a,b) if L[i].startswith(sub+' = ')]
        if not k: miss.append(loc); continue
        L[k[0]]=f'{sub} = {new}'; n+=1; continue
    if sub[0] in '+-':
        new=new.split(' | ')[0]
        es=sub[1:]; k=[i for i in range(a,b) if L[i].startswith(sub[0]+' '+es+' = ')]
        if not k: miss.append(loc); continue
        old=L[k[0]]; note=''
        rest=old[len(sub[0]+' '+es+' = '):]
        if ' | ' in rest: note=' | '+rest.split(' | ',1)[1]
        L[k[0]]=f'{sub[0]} {es} = {new}{note}'; n+=1; continue
    miss.append(loc)
for f,L in files.items(): open(f,'w').write('\n'.join(L))
print('applied',n,'missing',miss)
