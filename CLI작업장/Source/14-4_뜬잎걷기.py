"""14-4 다듬기 뒤 뜬 잎 덩어리 걷기: 검사 json의 뜬예 자리마다 둘레를 읽어, 그 칸을 포함한 면 이음 덩어리가 잎만 40칸 미만이면 공기로.
실행: python -I -X utf8 Source/14-4_뜬잎걷기.py base=<리전> json=<검사.json>"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
BASE = Path(ARG['base']); J = json.load(open(ARG['json'], encoding='utf8'))
n = 0
for (x, y, z, name, sz) in J['뜬예']:
    V, (vx, vz) = L.read_box(x - 8, z - 8, x + 8, z + 8, base=BASE); V0 = V.copy()
    N = io.REG.names; air = np.array([s.split('[')[0] in ('air', 'cave_air') for s in N])
    lab, _ = nd.label(~air[V], nd.generate_binary_structure(3, 1)); c = lab[y + 64, z - vz, x - vx]
    if c == 0: continue
    w = np.argwhere(lab == c)
    if len(w) < 40 and all(N[V[tuple(p)]].split('[')[0].endswith('_leaves') for p in w):
        for p in w: V[tuple(p)] = io.AIR
        n += len(w); L.write_box(V, V0, (vx, vz), base=BASE, log=lambda *a: None)
print('걷은 잎', n)
