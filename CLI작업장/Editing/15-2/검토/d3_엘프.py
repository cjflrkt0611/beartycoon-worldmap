"""15-2 독립검토 3: 엘프 다리 층별 지도(읽기만)."""
import sys
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
V, (X0, Z0) = L.read_box(1688, 3410, 1706, 3432)
B, _ = L.read_box(1688, 3410, 1706, 3432, base=WS/'백업/15-2/엘프다리A_전/region')
AB = {'air': '.', 'water': '~', 'dark_oak_log': 'D', 'spruce_log': 'S', 'stripped_dark_oak_log': 'd', 'moss_carpet': 'm', 'spruce_fence': 'f', 'lantern': 'L', 'dirt_path': 'P', 'grass_block': 'g', 'dirt': 'r', 'mud_brick_slab': 'b', 'short_grass': ',', 'coarse_dirt': 'c', 'sand': 's', 'clay': 'y', 'gravel': 'v', 'stone': '#', 'moss_block': 'M', 'rooted_dirt': 'R', 'mud': 'u'}
def ch(i):
    n = io.REG.names[i]; k = io.REG.keys[i]
    if n == 'dark_oak_stairs': return {'south': 'v', 'north': '^', 'east': '>', 'west': '<'}[k.split('facing=')[1].split(',')[0]]
    if n.endswith('_leaves'): return '*'
    return AB.get(n, '?')
others = set()
for y in range(64, 72):
    print('y', y, '   x', 1690, '..', 1705, ' (행 z 3412..3430)')
    for z in range(3412, 3431):
        row = ''.join(ch(V[y+64, z-Z0, x-X0]) for x in range(1690, 1706))
        for x in range(1690, 1706):
            if ch(V[y+64, z-Z0, x-X0]) == '?': others.add(io.REG.names[V[y+64, z-Z0, x-X0]])
        print(z, row)
print('?', others)
w = [n for n, k in enumerate(io.REG.keys) if io.REG.names[n] == 'water' or 'waterlogged=true' in k]
print('물·물잠김 칸 전', int(np.isin(B, w).sum()), '후', int(np.isin(V, w).sum()), '다른칸', int(((V != B) & (np.isin(B, w) | np.isin(V, w))).sum()))
