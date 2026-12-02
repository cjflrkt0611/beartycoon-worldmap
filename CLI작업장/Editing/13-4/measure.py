import os, sys, collections
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
from pathlib import Path
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
X0, Z0, SX, SZ = 4704, 3296, 656, 400
top = np.zeros((SZ, SX), np.int16); T = np.zeros((SZ, SX), np.int32)
raws = {}
ab = collections.Counter()
for cz in range(SZ//16):
    for cx in range(SX//16):
        X, Z = X0+cx*16, Z0+cz*16; f = AR/f'r.{X//512}.{Z//512}.mca'
        if f not in raws: raws[f] = f.read_bytes()
        p = io.payload(raws[f], (Z % 512//16)*32+X % 512//16)
        r = io.parse(p)[1]; v = io.chunk_volume(r)
        na = v != io.AIR
        t = 383 - np.argmax(na[::-1], 0)
        top[cz*16:cz*16+16, cx*16:cx*16+16] = t - 64
        T[cz*16:cz*16+16, cx*16:cx*16+16] = np.take_along_axis(v, t[None], 0)[0]
        if 'block_entities' in r: ab['be'] += len(r['block_entities'][1][1])
N = io.REG.names
np.save(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\13-4\top.npy', top)
c = collections.Counter(N[t] for t in T.ravel()); print(c.most_common(15), ab)
for name, (cx, cz) in (('큰', (4968, 3493)), ('작은', (5218, 3448))):
    zz, xx = cz - Z0, cx - X0
    print(name, '꼭대기', top[zz-3:zz+4, xx-3:xx+4].max())
    for d in range(0, 200, 10):
        row = [int(top[zz, xx+d]) if xx+d < SX else None, int(top[zz, xx-d]) if xx-d >= 0 else None, int(top[zz+d, xx]) if zz+d < SZ else None, int(top[zz-d, xx]) if zz-d >= 0 else None]
        print(' ', d, row)
