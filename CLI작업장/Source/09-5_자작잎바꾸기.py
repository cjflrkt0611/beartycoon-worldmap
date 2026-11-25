"""09-5 1번 보충: 참나무 샘플 디자인 안에 섞여 있던 자작 잎을 참나무 잎(같은 속성)으로. 로비 창 2560–4095, 09-4 전 백업과 다른 칸만.
실행: python -I Source/09-5_자작잎바꾸기.py [plan|write]"""
import sys, numpy as np
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
BKR = WS/'백업/09-4/건축배치_전/region'
n2 = 0
for a in range(3):
    for b in range(3):
        x0, z0 = 2560 + a*512, 2560 + b*512
        V, (X0, Z0) = L.read_box(x0, z0, x0+511, z0+511); V0 = V.copy(); B, _ = L.read_box(x0, z0, x0+511, z0+511, base=BKR)
        m = L.lut(lambda i, n: n == 'birch_leaves')[V] & (V != B)
        if not m.any(): continue
        for v in np.unique(V[m]):
            V[(V == v) & m] = io.REG.get('oak_leaves', **io.REG.props[int(v)])
        n2 += int(m.sum())
        if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print('섞인 자작 잎 → 참나무 잎', n2, MODE)
