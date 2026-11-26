"""새 2배(Editing/09-3d/schem) vs 지금 설계도 폴더: 칸 차이, 레버 수, 망루 1 꼭대기 난간 줄"""
import sys, gzip, json
from pathlib import Path
from collections import Counter
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import importlib.util
spec = importlib.util.spec_from_file_location('g2', WS/'Source/09-4_경유2배.py'); g2 = importlib.util.module_from_spec(spec)
sys.argv = ['x', 'plan']; spec.loader.exec_module(g2)
import b31_io as io
import numpy as np
def ld(p):
    n, r = io.parse(gzip.decompress(Path(p).read_bytes()))
    W, H, L = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}; keys = np.array([pal[i] for i in range(max(pal)+1)], object)
    return keys[g2.varints(r['BlockData'][1])[:W*H*L].reshape(H, L, W)], struct_off(r)
def struct_off(r):
    import struct; return struct.unpack('>3i', r['Offset'][1])
out = {}
for stem in g2.KEEP2X:
    A, oa = ld(g2.SCH/f'{stem}.schem'); B, ob = ld(WS/f'Editing/09-3d/schem/{stem}.schem')
    if A.shape != B.shape: out[stem] = dict(모양다름=[A.shape, B.shape]); continue
    d = np.argwhere(A != B)
    ch = Counter((g2.short(g2.parse_key(A[tuple(i)])[0]), g2.short(g2.parse_key(B[tuple(i)])[0])) for i in d)
    lev = lambda X: [(tuple(int(v) for v in i[::-1]), X[tuple(i)]) for i in np.argwhere(np.vectorize(lambda k: 'lever' in k)(X))]
    out[stem] = dict(다른칸=len(d), 오프셋같음=oa == ob, 바뀐종류=[f'{a}→{b} {n}' for (a, b), n in ch.most_common(12)], 레버_전=lev(A), 레버_후=lev(B))
    if stem == 'bt_watchtower_a':
        for X, t in ((A, '전'), (B, '후')):
            H, L, W = X.shape
            for y in range(22, 27):
                out[stem][f'{t}_y{y}_z0'] = ''.join('F' if 'fence' in X[y, 0, x] else '.' if 'air' in X[y, 0, x] else '#' for x in range(W))
                out[stem][f'{t}_y{y}_x16'] = ''.join('F' if 'fence' in X[y, z, 16] else '.' if 'air' in X[y, z, 16] else '#' for z in range(L))
json.dump(out, open(WS/'Editing/09-3d/cmp2x.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, v.get('다른칸'), v.get('바뀐종류'), v.get('레버_후'))
