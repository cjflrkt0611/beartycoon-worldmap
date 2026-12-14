import json, re
from collections import Counter
c = Counter()
T3 = re.compile(r'(?<![\d.])(-?\d+) (-?\d+) (-?\d+)(?![\d.])')
def fixtext(s):
    out = []; i = 0
    for m in re.finditer(r'"text": "((?:[^"\\]|\\.)*)"', s):
        out.append(s[i:m.start(1)]); out.append(T3.sub(lambda q: f'{q.group(1)} {int(q.group(2))-48} {q.group(3)}', m.group(1))); i = m.end(1)
    out.append(s[i:]); return ''.join(out)
for l in open('결과_팩.txt', encoding='utf-8'):
    if l.startswith('=='): continue
    p = json.loads(l); _, rel, k, a, b, e, d = p
    ok = fixtext(e) == b
    c[ok] += 1
    if not ok: print(rel, k, '\n 새', b[:600], '\n 기대', fixtext(e)[:600])
print(c)
print('---- 첫 차이 자리')
for l in open('결과_팩.txt', encoding='utf-8'):
    if l.startswith('=='): continue
    p = json.loads(l); _, rel, k, a, b, e, d = p
    f = fixtext(e)
    if f != b:
        i = next(j for j in range(min(len(f), len(b))) if f[j] != b[j]) if any(x!=y for x,y in zip(f,b)) else min(len(f),len(b))
        print(rel.split('/')[-1], k, len(a), len(b), '| 새', b[max(0,i-80):i+60], '| 기대', f[max(0,i-80):i+60])
