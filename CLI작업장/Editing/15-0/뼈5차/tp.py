import sys
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
V, (X0, Z0) = L.read_box(2600, 1840, 2860, 2330)
nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
OPEN = lambda n: n in ('air', 'cave_air', 'short_grass', 'fern', 'moss_carpet', 'tall_grass', 'snow')
def floor(x, z, lo=60, hi=130):
    i, j = z - Z0, x - X0; out = []
    for y in range(64 + lo, 64 + hi):
        if not OPEN(nm[V[y, i, j]]) and OPEN(nm[V[y + 1, i, j]]) and OPEN(nm[V[y + 2, i, j]]): out.append((y - 63, nm[V[y, i, j]]))
    return out
for z in range(2120, 2135, 2): print('상자줄', z, [(x, floor(x, z)[:2]) for x in range(2728, 2742, 3)])
for name, x, z in (('서쪽 옆', 2650, 2100), ('북쪽 발 끝', 2690, 1880), ('남쪽 손 끝', 2700, 2300), ('남동 손', 2800, 2275), ('동쪽 옆', 2830, 2100)): print(name, x, z, floor(x, z))
