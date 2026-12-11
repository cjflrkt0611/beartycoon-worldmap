"""보정 칸을 얹기 전/후 땅 높이 차 3칸↑ 경계 중 새로 생긴 것 자리(읽기만)"""
import json, sys
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
from pathlib import Path
HERE = Path(__file__).resolve().parent
C = json.load(open(HERE/'늪보정_칸.json', encoding='utf8'))['칸']
def gid(k): return io.REG.get(k.split('[')[0], **(dict(p.split('=') for p in k[k.index('[')+1:-1].split(',')) if '[' in k else {}))
for (a, b, c, e) in ((1580, 3982, 1622, 4026), (1826, 4022, 1862, 4060), (1306, 4422, 1334, 4455)):
    V, (OX, OZ) = L.read_box(a, b, c, e); V1 = V.copy()
    for q in C:
        if OX <= q['x'] < OX+V.shape[2] and OZ <= q['z'] < OZ+V.shape[1]: V1[q['y']+64, q['z']-OZ, q['x']-OX] = gid(q['후'])
    N = io.REG.names
    soft = np.array([n in ('air', 'cave_air', 'water') or n.endswith(('_leaves', '_log', '_wood', '_fence')) or n in ('short_grass', 'fern', 'large_fern', 'moss_carpet', 'firefly_bush', 'bush', 'blue_orchid', 'lily_pad', 'vine', 'leaf_litter', 'mangrove_roots', 'sugar_cane', 'tall_grass') for n in N])
    W = np.array([n == 'water' for n in N])
    def top(VV):
        S = ~soft[VV]; h = VV.shape[0]-1-np.argmax(S[::-1], 0)-64
        return np.where(W[VV[130]], 66, h)
    T0, T1 = top(V), top(V1)
    for nm, TT in (('전', T0), ('후', T1)):
        out = []
        for ax in (0, 1):
            d = np.diff(TT, axis=ax)
            for z, x in zip(*np.nonzero(np.abs(d) >= 3)):
                out.append((int(x+OX), int(z+OZ), 'z' if ax == 0 else 'x', int(d[z, x])))
        print(nm, len(out))
        if nm == '후':
            s0 = set()
            for ax in (0, 1):
                d = np.diff(T0, axis=ax)
                for z, x in zip(*np.nonzero(np.abs(d) >= 3)): s0.add((int(x+OX), int(z+OZ), 'z' if ax == 0 else 'x'))
            new = [o for o in out if o[:3] not in s0]
            print(' 새로', len(new), new[:30])
