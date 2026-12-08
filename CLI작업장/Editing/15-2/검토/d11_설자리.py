"""설 수 있는 자리 판독(읽기만): python d11_설자리.py x,z x,z ... → 윗면 블록과 /tp y(발 높이), 머리 2칸 빔 여부"""
import sys, math
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
SK = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'snow', 'leaf_litter', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'bush', 'firefly_bush', 'wildflowers', 'moss_carpet')
for a in sys.argv[1:]:
    x, z = map(int, a.split(',')); V, (X0, Z0) = L.read_box(x, z, x, z); c = V[:, z-Z0, x-X0]; nm = io.REG.names
    for i in range(383, 0, -1):
        n = nm[c[i]]
        if n not in SK and not n.endswith('_leaves'): break
    k = io.REG.keys[c[i]]; y = i-64
    f = y+.5 if ('_slab' in n and 'type=bottom' in k) else y+1
    head = all(nm[c[j]] in SK for j in (int(math.floor(f))+64, int(math.floor(f))+65))
    print(f'{x},{z}: 윗면 {k} y{y} → /tp {x} {math.ceil(f)} {z}  머리빔={head}')
