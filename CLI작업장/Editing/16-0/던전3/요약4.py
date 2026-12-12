import re, json, collections
from pathlib import Path
H = Path(__file__).resolve().parent; t = open(H / '서버/out.log', encoding='utf8', errors='replace').read(); R = collections.defaultdict(list)
for m in re.finditer(r'SHOT (\d) (\d+) (\d+)\n(?:.*\n)*?.*entity data: \[([-\d.]+)d, ([-\d.]+)d, ([-\d.]+)d\]', t):
    i, x, z = map(int, m.group(1, 2, 3)); p = tuple(map(float, m.group(4, 5, 6))); tx = {1: 4541, 2: 4544, 3: 4547}[i]
    R[i].append((x, z, tx <= p[0] <= tx + 1 and 97 <= p[1] <= 98 and 900.8 < p[2] < 901.3, p))
for i in R: print('과녁', i, '맞음', sum(r[2] for r in R[i]), '/', len(R[i]), '빗나감', [(r[0], r[1], [round(v, 2) for v in r[3]]) for r in R[i] if not r[2]])
json.dump({i: [dict(x=r[0], z=r[1], 맞음=r[2]) for r in R[i]] for i in R}, open(H / '활_서버전수.json', 'w', encoding='utf8'), ensure_ascii=False)
