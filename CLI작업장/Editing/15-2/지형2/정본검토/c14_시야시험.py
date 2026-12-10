"""15-2 엘프 고리 정본 검토 14 (읽기만): 시야 함수 점검 + 너그러운 기준(목표 4칸 아래까지 보이면 보임)으로 다시 찾기."""
import sys, json, math
from pathlib import Path
import numpy as np
H = Path(__file__).parent
src = open(H/'c13_볼자리2.py', encoding='utf8').read()
exec(src.split("open_ = (SY1 == GA)")[0])
def vis2(p, q, eyeh=1.6, tol=4):
    (x0, y0, z0), (x1, y1, z1) = p, q; n = int(math.hypot(x1-x0, z1-z0)); blk = None
    for i in range(2, n-3):
        t = i/n; x, z, y = x0+(x1-x0)*t, z0+(z1-z0)*t, y0+eyeh+(y1-tol-(y0+eyeh))*t
        if SY1[int(z)-BZ0, int(x)-BX0] >= y: return False, (int(x), SY1[int(z)-BZ0, int(x)-BX0], int(z), NM[SI1[int(z)-BZ0, int(x)-BX0]])
    return True, None
# 점검: 고리 가운데 위 Y250 에서 북동 마루는 보여야 함
print('Y250 가운데→', [vis2((960, 248, 2880), t)[0] for t in NE])
print('들 (1000,?,2780) →', [vis2((1000, int(GA[2780-BZ0, 1000-BX0])+1, 2780), t) for t in NE[:4]])
open_ = (SY1 == GA) & ~isw & ~isleaf
cand = open_ & (RR < 240) & (GA <= 95)
zs, xs = np.nonzero(cand); bb = []
for z_, x_ in zip(zs[::2], xs[::2]):
    x, z = int(x_+BX0), int(z_+BZ0); y = int(GA[z_, x_])+1
    k = sum(vis2((x+.5, y, z+.5), (a+.5, b, c+.5))[0] for a, b, c in NE)
    if k >= 2: bb.append((k, x, y, z))
bb.sort(reverse=True); print('들 후보', len(bb), bb[:8])
pw = isw & (SY1 >= 128) & (SY1 <= 135) & (XX >= 1271) & (XX <= 1350) & (ZZ >= 2791) & (ZZ <= 2854)
pz, px = np.nonzero(pw); sel = np.random.default_rng(1).choice(len(pz), 120, replace=False); PW = [(int(px[i]+BX0), int(SY1[pz[i], px[i]]), int(pz[i]+BZ0)) for i in sel]
cand = open_ & (np.hypot(XX-sad[0], ZZ-sad[2]) < 200) & (GA >= 110)
zs, xs = np.nonzero(cand); res = []
for i in np.random.default_rng(2).choice(len(zs), min(4000, len(zs)), replace=False):
    x, z = int(xs[i]+BX0), int(zs[i]+BZ0); y = int(GA[z-BZ0, x-BX0])+1
    if not vis2((x+.5, y, z+.5), (sad[0]+.5, sad[1], sad[2]+.5))[0]: continue
    k = sum(vis2((x+.5, y, z+.5), (a+.5, b, c+.5), tol=0)[0] for a, b, c in PW)
    if k: res.append((k, x, y, z))
res.sort(reverse=True); print('안부+못 후보', len(res), res[:8])
json.dump(dict(들=bb[:10], 안부못=res[:10], 안부=sad), open(H/'c14_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
