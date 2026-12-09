"""독립 검토 16: 황혼 북쪽(x2510–2625 z880–965) 잎 없이 선 가문비 줄기 무리 45° 그림 + 줄기 밑·위 블록. 세계 쓰기 0."""
import os, json, collections, importlib.util
import numpy as np
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
V, (OX, OZ) = L.read_box(2510, 880, 2625, 965); K = S.luts(); N = io.REG.names
SPW = np.array([n == 'spruce_log' for n in N])
ys, zs, xs = np.nonzero(SPW[V])
cols = collections.defaultdict(list)
for y, z, x in zip(ys, zs, xs): cols[(x, z)].append(y)
info = []
for (x, z), yy in cols.items():
    lo, hi = min(yy), max(yy)
    info.append(dict(자리=(int(x + OX), int(lo - 64), int(z + OZ)), 높이=int(hi - lo + 1), 밑=N[V[lo - 1, z, x]], 위=N[V[hi + 1, z, x]],
                     둘레잎=int(K['LF'][V[lo:hi + 3, max(z - 2, 0):z + 3, max(x - 2, 0):x + 3]].sum())))
print(json.dumps(dict(줄기열=len(info), 예=info[:20]), ensure_ascii=False))
inv = K['A'] | K['SOFT']
Hg = S.ground(V, K); g = int(np.percentile(Hg, 5))
img = S.iso_img(V[g - 4:g + 40], inv)
img.save(os.path.join(OUT, 'r16_황혼북쪽_줄기무리.png'))
