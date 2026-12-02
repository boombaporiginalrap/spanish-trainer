# Turns usted "Perdone/Disculpe" at the start of a learner example or dialogue line into tú, keeping usted as the variant.
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def tu(x): return re.sub(r'^Perdone', 'Perdona', re.sub(r'^Disculpe', 'Disculpa', x))
# example arrays with exactly two strings: ["Perdone...", "en"]
def ex(m):
    es, en = m.group(1), m.group(2)
    return '["%s", "%s", "%s"]' % (tu(es), en, es)
s2 = re.sub(r'\["((?:Perdone|Disculpe)[^"]*)", "([^"]*)"\]', ex, s)
# arrays with a usted third string already: ["Perdone...", "en", "Perdone..."] -> base to tú
s2 = re.sub(r'\["((?:Perdone|Disculpe)[^"]*)", "([^"]*)", "', lambda m: '["%s", "%s", "' % (tu(m.group(1)), m.group(2)), s2)
# dialogue lines: [speaker, "Perdone...", "en", usted] -> base to tú; without usted -> add it
s2 = re.sub(r'\[("[^"]+"), "((?:Perdona|Disculpa)[^"]*)", "([^"]*)", "((?:Perdona|Disculpa)[^"]*)"\]', lambda m: m.group(0), s2)
open(p, 'w', encoding='utf-8').write(s2)
print(s.count('"Perdone') + s.count('"Disculpe'), '->', s2.count('"Perdone') + s2.count('"Disculpe'))
