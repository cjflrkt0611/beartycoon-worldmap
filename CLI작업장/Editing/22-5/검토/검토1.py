"""22-5 독립 검토 1: 목록 대 세계, 백업 대 세계 전체 차이(읽기만)."""
import sys, json, collections
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
K = io.REG.keys
FX = json.load(open(WS/'QA/22-5/되돌림.json', encoding='utf8'))
BK = WS/'백업/15-1/22-5_손질_전/region'
want = {(e['x'], e['y'], e['z']): e for e in FX}
print('목록', len(FX), '중복', len(FX) - len(want))
bad_now = []; bad_bk = []; outside = []; chunks_diff = 0
for f in sorted(BK.glob('*.mca')):
    _, rx, rz, _ = f.name.split('.'); rx, rz = int(rx), int(rz)
    rb = f.read_bytes(); rn = (L.AR/f.name).read_bytes()
    for i in range(1024):
        pb = io.payload(rb, i); pn = io.payload(rn, i)
        if pb == pn: continue
        if pb is None or pn is None: print('청크 있음/없음 다름', f.name, i); continue
        vb = io.chunk_volume(io.parse(pb)[1]); vn = io.chunk_volume(io.parse(pn)[1])
        X0 = rx*512 + (i % 32)*16; Z0 = rz*512 + (i//32)*16
        d = (vb != vn)
        import numpy as np
        ys, zs, xs = np.nonzero(d)
        if len(ys): chunks_diff += 1
        for y, z, x in zip(ys, zs, xs):
            k = (X0+int(x), int(y)-64, Z0+int(z))
            if k not in want: outside.append((k, K[vb[y, z, x]], K[vn[y, z, x]]))
# 목록 칸 하나하나
cache = {}
def get(base, x, y, z):
    key = (str(base), x >> 4, z >> 4)
    if key not in cache: cache[key] = L.read_box(x & ~15, z & ~15, (x & ~15)+15, (z & ~15)+15, base=base)
    V, (ox, oz) = cache[key]; return K[V[y+64, z-oz, x-ox]]
for k, e in want.items():
    n = get(L.AR, *k); b = get(BK, *k)
    if n != e['후']: bad_now.append((k, n, e['후']))
    if b != e['전']: bad_bk.append((k, b, e['전']))
print('바뀐 청크', chunks_diff, '목록 밖 변경', len(outside), outside[:10])
print('지금≠후', len(bad_now), bad_now[:10]); print('백업≠전', len(bad_bk), bad_bk[:10])
print(collections.Counter(e['후'].split('[')[0].split(':')[1] for e in FX))
print(collections.Counter(e['전'] for e in FX))
