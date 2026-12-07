import json, collections
from pathlib import Path
import numpy as np
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
NM = json.load(open(OUT/'names.json', encoding='utf8')); N = [n.split('[')[0] for n in NM]
logs = collections.defaultdict(list)
for x in range(3995, 4150):
    for z in range(2528, 2552):
        for y in range(40, 80):
            if N[V[y + 64, z - Z0, x - X0]] in ('oak_log', 'dark_oak_log', 'spruce_log', 'stripped_oak_log', 'stripped_dark_oak_log'):
                logs[(x, z)].append(y)
for k, ys in sorted(logs.items()):
    x, z = k
    print(k, min(ys), max(ys), N[V[min(ys) - 1 + 64, z - Z0, x - X0]], '위', N[V[max(ys) + 1 + 64, z - Z0, x - X0]])
# 옛 남쪽 다리 동쪽 머리: 사암 반블록 남은 것 주변 모습
for z in range(2750, 2760):
    print(z, ''.join({'sandstone_slab': 'S', 'gravel': 'g', 'terracotta': 't', 'sand': 's', 'coarse_dirt': 'c', 'grass_block': 'G', 'rooted_dirt': 'r', 'dirt_path': 'p'}.get(
        next(N[V[y, z - Z0, x - X0]] for y in range(64 + 100, 0, -1) if N[V[y, z - Z0, x - X0]] not in ('air', 'cave_air', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'short_grass')), '?') for x in range(4110, 4180)))
for z in range(2750, 2760):
    print(z, ''.join({'sandstone_slab': 'S', 'gravel': 'g', 'terracotta': 't', 'sand': 's', 'coarse_dirt': 'c', 'grass_block': 'G', 'rooted_dirt': 'r', 'dirt_path': 'p'}.get(
        next(N[B[y, z - Z0, x - X0]] for y in range(64 + 100, 0, -1) if N[B[y, z - Z0, x - X0]] not in ('air', 'cave_air', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'short_grass')), '?') for x in range(4110, 4180)), '전')
