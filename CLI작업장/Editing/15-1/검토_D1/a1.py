import sys, json, re, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
NM = json.load(open(OUT/'names.json', encoding='utf8')); N = [n.split('[')[0] for n in NM]
D = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-0\D1다리_설계.json', encoding='utf8'))['블록']
def at(A, x, y, z): return A[y + 64, z - Z0, x - X0]
def full(x, y, z, A=None): return NM[at(V if A is None else A, x, y, z)]
def nm(x, y, z, A=None): return N[at(V if A is None else A, x, y, z)]
# 1 설계 일치
mis = []
for k, s in D.items():
    x, y, z = map(int, k.split(','))
    if full(x, y, z) != s:
        # 속성 순서 차이 허용: 이름·속성 집합 비교
        a = full(x, y, z); ok = a.split('[')[0] == s.split('[')[0] and set(a.split('[')[1][:-1].split(',') if '[' in a else []) == set(s.split('[')[1][:-1].split(',') if '[' in s else [])
        if not ok: mis.append((x, y, z, s, a))
print('설계칸', len(D), '불일치', len(mis), mis[:15])
# 2 백업 대비 바뀐 열 범위
Dm = (V != B); col = Dm.any(0)
zs, xs = np.nonzero(col)
print('바뀐 열', col.sum(), 'x', X0 + xs.min(), X0 + xs.max(), 'z', Z0 + zs.min(), Z0 + zs.max())
lab, n = nd.label(col, structure=np.ones((3, 3)))
for k in range(1, n + 1):
    zz, xx = np.nonzero(lab == k)
    if len(zz) > 3: print('  덩어리', len(zz), 'x', X0 + xx.min(), X0 + xx.max(), 'z', Z0 + zz.min(), Z0 + zz.max())
    else: print('  작은', [(X0 + a, Z0 + b) for a, b in zip(xx, zz)])
# 바뀐 칸 블록 종류(전→후)
c = collections.Counter((N[B[t]], N[V[t]]) for t in zip(*np.nonzero(Dm)))
print(c.most_common(40))
