import sys, json, re
from collections import Counter
Q = re.compile(r'"(?:[^"\\]|\\.)*"')
c = Counter(); rest = []
for l in open('결과_팩.txt', encoding='utf-8'):
    if l.startswith('=='): continue
    p = json.loads(l); _, rel, k, a, b, e, d = p
    if Q.sub('""', b) == Q.sub('""', e):
        # 글 속 차이만: 글 속 바뀐 숫자가 3수 좌표의 가운데인지
        qa, qb = Q.findall(a), Q.findall(b)
        ok = all(re.sub(r'(-?\d+)([ ,]+)(-?\d+)([ ,]+)(-?\d+)', lambda m: f'{m.group(1)}{m.group(2)}{int(m.group(3))-48}{m.group(4)}{m.group(5)}', x) == y for x, y in zip(qa, qb))
        c['글속좌표만(3수 가운데 -48)' if ok else '글속 다른 변화'] += 1
        if not ok: rest.append(p)
    else: rest.append(p)
print(c)
for p in rest:
    print(p[1].split('function/')[1], p[2]); print('  옛', p[3][:300]); print('  새', p[4][:300]); print('  기대', p[5][:300]); print('  차', p[6])
