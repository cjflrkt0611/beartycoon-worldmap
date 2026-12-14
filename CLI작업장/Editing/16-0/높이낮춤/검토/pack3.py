import json, re
from collections import Counter
Q = re.compile(r'"(?:[^"\\]|\\.)*"')
c = Counter()
for l in open('결과_팩.txt', encoding='utf-8'):
    if l.startswith('=='): continue
    p = json.loads(l); _, rel, k, a, b, e, d = p
    outside_ok = Q.sub('""', b) == Q.sub('""', e)
    alld = d is not None and all(x == -48 for x in d)
    c[(outside_ok, alld)] += 1
    if not (outside_ok and alld): print(rel, k, '\n 옛', a[:500], '\n 새', b[:500], '\n 기대', e[:500], d)
print(c)
