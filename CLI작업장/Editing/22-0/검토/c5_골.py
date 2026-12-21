"""22-0 산장 독립검토 5: 건물 둘레 좁은 골·구덩이(처마 밑 등) (읽기만)"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151 as S
H = Path(__file__).parent
V, o = L.read_box(3680, 300, 3839, 447); T = S.tables(); N = io.REG.names
# 걸을 수 있는 바닥 높이: 맨 위가 아니라, 인공 포함 고체 중 '위 2칸 빈' 가장 높은 바닥… 단순히 인공 포함 맨 위 고체(지붕 제외 위해 y<=floor+1 제한)
solid = ~(T['air'] | T['plant'] | T['fluid'])
C = {'오두막': (3744, 400, 159), '헛간': (3770, 392, 157), '훈제막': (3719, 404, 157), '돌탑': (3734, 366, 157), '곰굴': (3792, 350, 137)}
exp = {tuple(map(int, k.split(','))) for k in json.load(open(H/'_exp.json', encoding='utf8'))}
chc = {(x, z) for x, y, z in exp}
res = {}
for nm, (cx, cz, fy) in C.items():
    r = 14 if nm != '곰굴' else 22
    # 바닥 높이 = fy+2 이하에서 맨 위 고체(지붕 빼려고)
    h = {}
    for x in range(cx-r, cx+r+1):
        for z in range(cz-r, cz+r+1):
            col = solid[V[:, z-o[1], x-o[0]]]
            lim = fy+64+1
            ys = np.nonzero(col[:lim])[0]
            h[(x, z)] = int(ys[-1]-64) if len(ys) else -99
    pits = []
    for (x, z), hh in h.items():
        if (x, z) not in chc and not any((x+dx, z+dz) in chc for dx in (-1, 0, 1) for dz in (-1, 0, 1)): continue
        nb = [h.get((x+dx, z+dz)) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if None in nb: continue
        ew = min(nb[0], nb[1]) - hh; ns = min(nb[2], nb[3]) - hh
        if max(ew, ns) >= 2: pits.append((x, z, hh, max(ew, ns)))
    res[nm] = pits
for k, v in res.items(): print(k, len(v), v[:40])
json.dump(res, open(H/'c5_결과.json', 'w', encoding='utf8'), ensure_ascii=False)
