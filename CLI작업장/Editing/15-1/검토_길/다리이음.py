"""D1 다리와 R9 길이 걸어서 이어지는지(읽기만). 설 수 있는 자리 = 단단한 블록 위 2칸 빔. 오르기 1칸(반블록 0.5)까지, 내려가기 3칸까지.
인자: x0 z0 x1 z1 시작x 시작z 끝x 끝z"""
import sys, collections, json
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
x0, z0, x1, z1, sx, sz, ex, ez = [int(v) for v in sys.argv[1:9]]
V, (vx, vz) = L.read_box(x0, z0, x1, z1); N = io.REG.names; K = io.REG.keys
OPEN = set('air cave_air void_air short_grass tall_grass fern large_fern bush snow leaf_litter wildflowers dandelion poppy vine glow_lichen moss_carpet dead_bush short_dry_grass tall_dry_grass pink_petals light'.split())
op = np.array([n in OPEN or n.endswith(('_carpet', '_sapling')) for n in N])
liq = np.array([n in ('water', 'lava') for n in N])
fence = np.array([n.endswith(('_fence', '_wall')) for n in N])
bslab = np.array([n.endswith('_slab') and 'type=bottom' in K[i] for i, n in enumerate(N)])
Y0, Y1 = 50+64, 110+64
stand = {}
for z in range(V.shape[1]):
    for x in range(V.shape[2]):
        col = V[:, z, x]; hs = []
        for y in range(Y0, Y1):
            b = col[y]
            if op[b] or liq[b] or fence[b]: continue
            top = y+(0.5 if bslab[b] else 1.0)
            ny = y+1
            # 머리 공간: 서는 높이 top 에서 1.8칸
            need = [ny, ny+1] if not bslab[b] else [ny, ny+1]
            if all(op[col[k]] for k in need) and (not bslab[b] or op[col[ny+1]]): hs.append(top-64)
        stand[(x+vx, z+vz)] = hs
def nbrs(p):
    x, z, h = p
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for h2 in stand.get((x+dx, z+dz), []):
            if -3 <= h2-h <= 1.0: yield (x+dx, z+dz, h2)
def start(x, z):
    hs = stand.get((x, z), []); return [(x, z, h) for h in hs]
src = start(sx, sz); seen = set(src); q = collections.deque(src)
while q:
    p = q.popleft()
    for n_ in nbrs(p):
        if n_ not in seen: seen.add(n_); q.append(n_)
ok = [p for p in seen if p[0] == ex and p[1] == ez]
print('출발', src, '도착 가능', ok[:3], '도착칸 서는높이', stand.get((ex, ez)))
reach = np.zeros((V.shape[1], V.shape[2]), bool)
for (x, z, h) in seen: reach[z-vz, x-vx] = True
np.save(Path(__file__).with_name(f'닿음_{sx}_{sz}.npy'), reach); print('닿는 칸', int(reach.sum()), 'origin', vx, vz)
