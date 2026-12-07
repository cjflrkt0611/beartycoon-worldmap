"""길 검사 지적 칸 전후 비교 + 머리 위 막힘 종류(읽기만)."""
import sys, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
BB = WS/'Editing/15-0/길/_전base'
for (x, y, z) in [(1076, 66, 1609), (2430, 72, 2506), (2436, 72, 2513), (2754, 173, 3361), (1081, 65, 1616), (962, 66, 3258)]:
    out = []
    for base in (BB, L.AR):
        V, (vx, vz) = L.read_box(x, z, x, z, base=base); N = io.REG.names
        out.append([N[V[y + 64 + k, z - vz, x - vx]] for k in (-1, 0, 1, 2)])
    print((x, y, z), '전', out[0], '후', out[1])
C = np.load(WS/'Editing/15-0/길/길칸.npz'); X0, Z0 = [int(v) for v in C['origin']]; ROAD, RH = C['ROAD'], C['RH']
cnt = collections.Counter(); ex = []
zs, xs = np.nonzero(ROAD)
for tz in range(Z0, Z0 + ROAD.shape[0], 512):
    for tx in range(X0, X0 + ROAD.shape[1], 512):
        sel = (zs + Z0 >= tz) & (zs + Z0 < tz + 512) & (xs + X0 >= tx) & (xs + X0 < tx + 512)
        if not sel.any(): continue
        V, (vx, vz) = L.read_box(tx, tz, min(tx + 511, X0 + ROAD.shape[1] - 1), min(tz + 511, Z0 + ROAD.shape[0] - 1)); N = io.REG.names
        for z, x in zip(zs[sel], xs[sel]):
            y = int(RH[z, x]) + 64; col = V[:, z + Z0 - vz, x + X0 - vx]
            for k in (2, 3):
                n = N[col[y + k]]
                if n not in ('air', 'cave_air'): cnt[n] += 1; ex.append((int(x + X0), int(y - 64), int(z + Z0), n)) if len(ex) < 400 else None
print(cnt.most_common(15))
by = collections.Counter((e[0] // 50 * 50, e[2] // 50 * 50) for e in ex); print(by.most_common(10))
