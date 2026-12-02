# Builds one bundle per level (bundle/b1.js, b2.js, c1.js, c2.js and bundle/lp-<lv>.js for level places) from the
# source files and points index.html's managed blocks at them. Source files stay separate (checkers read them);
# the published artifact holds only the bundles (the artifact allows at most 511 files per version).
import os, re, hashlib
root = os.path.join(os.path.dirname(__file__), '..')
p = os.path.join(root, 'index.html'); s = open(p).read()
bd = os.path.join(root, 'bundle'); os.makedirs(bd, exist_ok=True)
def bundle(name, paths):
    body = ''.join('/* %s */\n%s\n;\n' % (os.path.relpath(f, root), open(f).read()) for f in paths)
    if not paths: return ''
    open(os.path.join(bd, name), 'w').write(body)
    h = hashlib.sha1(body.encode()).hexdigest()[:8]
    return '<script src="bundle/%s?v=%s"></script>\n' % (name, h) if paths else ''
for lv in ('b1', 'b2', 'c1', 'c2'):
    d = os.path.join(root, lv)
    fs = sorted(os.path.join(d, f) for f in os.listdir(d) if re.match(lv + r'-\d+\.js$', f)) if os.path.isdir(d) else []
    tag = bundle(lv + '.js', fs)
    s = re.sub(r'<!-- %s -->\n.*?<!-- /%s -->' % (lv.upper(), lv.upper()), lambda m: '<!-- %s -->\n%s<!-- /%s -->' % (lv.upper(), tag, lv.upper()), s, flags=re.S)
d = os.path.join(root, 'lp')
tags = ''
for lv in ('b1', 'b2', 'c1', 'c2'):
    fs = sorted(os.path.join(d, f) for f in os.listdir(d) if re.match(lv + r'-p\d+\.js$', f))
    tags += bundle('lp-%s.js' % lv, fs)
s = re.sub(r'<!-- LP -->\n.*?<!-- /LP -->', lambda m: '<!-- LP -->\n%s<!-- /LP -->' % tags, s, flags=re.S)
open(p, 'w').write(s)
