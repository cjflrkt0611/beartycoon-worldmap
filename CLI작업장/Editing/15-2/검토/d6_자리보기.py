"""자리 윗면 보기(읽기만): python d6_자리보기.py x z [반경] → 전/후 윗면 블록(y:이름) 격자"""
import sys, json
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
X, Z = int(sys.argv[1]), int(sys.argv[2]); r = int(sys.argv[3]) if len(sys.argv) > 3 else 4
bk = sys.argv[4] if len(sys.argv) > 4 else '흙길_전'
D = np.load(WS/'Editing/15-2/길지도.npz'); SRC = D['SRC']
SK = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'leaf_litter', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'bush', 'firefly_bush', 'wildflowers')
AB = {'dirt_path': 'P', 'grass_block': 'g', 'snow_block': 'S', 'stone': '#', 'dirt': 'd', 'coarse_dirt': 'c', 'gravel': 'v', 'sand': 's', 'sandstone': 'T', 'mud_brick_slab': 'b', 'sandstone_slab': 't', 'mossy_cobblestone_slab': 'm', 'stone_brick_stairs': 'Z', 'water': '~', 'ice': 'i', 'packed_ice': 'I', 'podzol': 'p', 'rooted_dirt': 'R', 'stone_bricks': 'B', 'cobblestone_slab': 'k', 'smooth_sandstone': 'Q', 'mud_bricks': 'M', 'packed_mud': 'u', 'red_sand': 'r', 'powder_snow': '%', 'calcite': 'C'}
for tag, base in (('전', WS/f'백업/15-2/{bk}/region'), ('후', None)):
    V, (X0, Z0) = L.read_box(X-r, Z-r, X+r, Z+r, base=base); nm = io.REG.names
    print(tag, f'x {X-r}..{X+r}')
    for z in range(Z-r, Z+r+1):
        row = []
        for x in range(X-r, X+r+1):
            c = V[:, z-Z0, x-X0]
            for a in range(383, 0, -1):
                n = nm[c[a]]
                if n not in SK and not n.endswith('_leaves'): break
            cov = '^' if nm[c[a+1]] == 'snow' else ' '
            row.append(f"{a-64}{AB.get(n, n[:3])}{cov}{'*' if SRC[z, x] else ' '}")
        print(z, ' '.join(row))
