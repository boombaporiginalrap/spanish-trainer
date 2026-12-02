import os,re
p=os.path.join(os.path.dirname(__file__),'..','index.html'); s=open(p,encoding='utf-8').read()
files=sorted(f for f in os.listdir(os.path.join(os.path.dirname(__file__),'..','b2')) if re.match(r'b2-\d+\.js$',f))
block='<!-- b2 -->\n<script src="b2/b2-lib.js"></script>\n'+''.join(f'<script src="b2/{f}"></script>\n' for f in files)+'<!-- /b2 -->'
if '<!-- b2 -->' in s: s=re.sub(r'<!-- b2 -->.*?<!-- /b2 -->',block,s,flags=re.S)
else: s=s.replace('<script src="b2/b2-001.js"></script>',block,1)
open(p,'w',encoding='utf-8').write(s); print(len(files),'b2 files')
