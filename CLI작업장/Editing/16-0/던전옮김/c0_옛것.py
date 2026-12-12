"""옛 두 던전 상자에서 칸 json 에 없는 것 살피기(읽기만)."""
import sys, json, collections; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
NAT = {'stone','dirt','grass_block','sand','sandstone','terracotta','coarse_dirt','gravel','andesite','podzol','red_sand','deepslate','tuff','granite','diorite','clay','calcite','bedrock'}
for nm, f, b in (('1', '소재다시/영묘던전_칸.json', (2100, 2680, 2212, 2764, 24, 80)), ('2', '던전2/던전2_칸.json', (4700, 3070, 4776, 3160, 40, 75))):
    C = {(c['x'], c['y'], c['z']): c for c in json.load(open(E0/f, encoding='utf8'))['칸']}
    V, o = box(L.AR, *b[:4]); print(nm, V.shape, o)
    diff = collections.Counter()
    for p, c in C.items():
        n = N[V[p[1]+64, p[2]-o[1], p[0]-o[0]]]; h = c['후'].split('[')[0].replace('minecraft:', '')
        if n != h: diff[(h, n)] += 1
    print('칸 후 ≠ 지금(이름)', diff.most_common(12))
    cnt = collections.Counter(); bb = {}
    for y in range(b[4], b[5]):
        for z in range(b[1], b[3]):
            for x in range(b[0], b[2]):
                if (x, y, z) in C: continue
                n = N[V[y+64, z-o[1], x-o[0]]]
                if n in NAT: cnt[('자연', n)] += 1; continue
                cnt[n] += 1; q = bb.setdefault(n, [x, x, y, y, z, z]); q[0] = min(q[0], x); q[1] = max(q[1], x); q[2] = min(q[2], y); q[3] = max(q[3], y); q[4] = min(q[4], z); q[5] = max(q[5], z)
    for n, k in cnt.most_common(60): print('  ', n, k, bb.get(n))
    # 높이별 비자연·빈칸 범위
    for y in range(b[4], b[5]):
        P = [(x, z) for z in range(b[1], b[3]) for x in range(b[0], b[2]) if (x, y, z) not in C and N[V[y+64, z-o[1], x-o[0]]] not in NAT]
        if P and y < 72: print('y', y, len(P), 'x', min(p[0] for p in P), max(p[0] for p in P), 'z', min(p[1] for p in P), max(p[1] for p in P))
