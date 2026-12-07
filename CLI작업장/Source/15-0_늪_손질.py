"""15-0 1번 늪 손질: 검사에서 나온 두 곳.
① 학원 서쪽 옛 물길 끝(1703–1712, 4838–4848): 늪 물(Y66) 바로 옆 빈 열을 진흙으로 Y66까지 메움(물 샘 막기, 위는 잔디).
② 뜬 잔디 1422,68,4384: 그 밑 빈칸 Y67을 흙으로.
실행: python -I CLI작업장/Source/15-0_늪_손질.py write"""
import sys, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
st = collections.Counter()
S = lambda n_, **p: io.REG.get(n_, **p)
V, (X0, Z0) = L.read_box(1700, 4835, 1715, 4850); V0 = V.copy(); N = io.REG.names
MUD, GR = S('mud'), S('grass_block', snowy='false')
wat = np.array([n == 'water' for n in N])[V]; air = np.array([n in ('air', 'cave_air') for n in N])[V]
for _ in range(3):
    wat = np.array([n == 'water' for n in N])[V]; air = np.array([n in ('air', 'cave_air') for n in N])[V]
    y = 64 + 66
    for z in range(1, V.shape[1] - 1):
        for x in range(1, V.shape[2] - 1):
            if not air[y, z, x]: continue
            if not any(wat[yy, z + dz, x + dx] for yy in (y - 2, y - 1, y) for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))): continue
            if (X0 + x) < 1703 or (X0 + x) > 1712 or (Z0 + z) < 4838 or (Z0 + z) > 4848: continue
            yy = y
            while air[yy - 1, z, x] and yy > 64 + 60: yy -= 1
            for k in range(yy, y): V[k, z, x] = MUD
            V[y, z, x] = GR; st['메운열'] += 1
if 'write' in sys.argv: L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
V, (X0, Z0) = L.read_box(1420, 4382, 1424, 4386); V0 = V.copy(); N = io.REG.names
if N[V[64 + 67, 4384 - Z0, 1422 - X0]] in ('air', 'minecraft:air') and 'grass' in N[V[64 + 68, 4384 - Z0, 1422 - X0]]:
    V[64 + 67, 4384 - Z0, 1422 - X0] = S('dirt'); st['뜬잔디_받침'] += 1
    if 'write' in sys.argv: L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(dict(st))
