"""13-0: 정본(건축배치) 세계에서 바람 지역 중앙 고원 윗면 크기 재기(읽기만). 결과 Editing/13-0/고원.json, 그림 고원.png"""
import os, sys, json, struct
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b31_io as N
W = os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Editing', '13-0')
X0, X1, Z0, Z1 = 4200, 6000, 1000, 2800
H = np.full((Z1 - Z0, X1 - X0), -64, np.int32)
def hm(longs, n=256, bits=9):
    vals = []
    per = 64 // bits
    for L in longs:
        for k in range(per):
            vals.append((L >> (bits * k)) & ((1 << bits) - 1))
            if len(vals) == n: return vals
    return vals
for rx in range(X0 >> 9, (X1 - 1 >> 9) + 1):
    for rz in range(Z0 >> 9, (Z1 - 1 >> 9) + 1):
        p = os.path.join(W, f'r.{rx}.{rz}.mca')
        if not os.path.exists(p): continue
        raw = open(p, 'rb').read()
        for i in range(1024):
            pl = N.payload(raw, i)
            if pl is None: continue
            _, r = N.parse(pl)
            cx, cz = rx * 32 + i % 32, rz * 32 + i // 32
            try:
                d = r['Heightmaps'][1]['WORLD_SURFACE'][1]
            except Exception:
                continue
            longs = struct.unpack('>%dq' % (len(d) // 8), d) if isinstance(d, (bytes, bytearray)) else d
            v = hm([l & ((1 << 64) - 1) for l in longs])
            for k, h in enumerate(v):
                x, z = cx * 16 + k % 16, cz * 16 + k // 16
                if X0 <= x < X1 and Z0 <= z < Z1:
                    H[z - Z0, x - X0] = h - 64 - 1
np.save(os.path.join(OUT, 'H.npy'), H)
print('max', H.max(), 'at', np.unravel_index(H.argmax(), H.shape))
