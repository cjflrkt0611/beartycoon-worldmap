import json, collections
from pathlib import Path
import numpy as np
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
NM = json.load(open(OUT/'names.json', encoding='utf8')); N = [n.split('[')[0] for n in NM]
D = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-0\D1다리_설계.json', encoding='utf8'))['블록']
DC = {tuple(map(int, k.split(','))) for k in D}
SK = {'air', 'cave_air', 'water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'short_grass', 'tall_grass'}
def bed(A, x, z):
    for y in range(64 + 100, 0, -1):
        n = N[A[y, z - Z0, x - X0]]
        if n in SK or (x, y - 64, z) in DC: continue
        return y - 64, n, N[A[y + 1, z - Z0, x - X0]]
R = {}
for name, A in (('지금', V), ('전', B)):
    rows = {}
    for z in range(2744, 2776):
        c = collections.Counter(); ys = []
        for x in range(3969, 4069):
            y, n, up = bed(A, x, z)
            if up in ('water', 'seagrass', 'tall_seagrass') or (x, y + 1, z) in DC:
                c[n] += 1; ys.append(y)
        rows[z] = (dict(c.most_common(3)), (min(ys), max(ys)) if ys else None)
    R[name] = rows
for z in range(2744, 2776): print(z, '지금', R['지금'][z], '| 전', R['전'][z])
# 물 밑 잔디·흙 칸(강 x3969–4068) 새로 생긴 수
cnt = collections.Counter(); box = [9999, 0, 9999, 0]
for x in range(3960, 4080):
    for z in range(2740, 2780):
        y, n, up = bed(V, x, z); yb, nb, upb = bed(B, x, z)
        if n in ('grass_block', 'dirt') and up == 'water' and (n != nb or y != yb):
            cnt[n] += 1; box = [min(box[0], x), max(box[1], x), min(box[2], z), max(box[3], z)]
print('물밑 새 잔디·흙', dict(cnt), box)
# 둑 잔디 띠(물 밖) z2754–2758: 둘레(z2750–2753, z2759–2762) 재질과 비교
for nm_, xr in (('서둑', range(3940, 3969)), ('동둑', range(4069, 4100))):
    band = collections.Counter(); nb_ = collections.Counter(); xs = []
    for x in xr:
        for z in range(2754, 2759):
            y, n, up = bed(V, x, z)
            if up not in ('water',) and n == 'grass_block' and bed(B, x, z)[1] != 'grass_block': band[n] += 1; xs.append((x, y, z))
        for z in (2745, 2746, 2762, 2763):
            nb_[bed(V, x, z)[1]] += 1
    a = np.array(xs) if xs else None
    print(nm_, '새 잔디', dict(band), '범위', (a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), a[:, 2].min(), a[:, 2].max()) if xs else None, '둘레재질', dict(nb_.most_common(4)))
