import sys, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
D = np.load(HERE/'판독.npz'); P = np.load(HERE/'흙길.npz')
gn = list(D['gnames']); bn = list(D['bnames']); pn = list(P['names']); A = P['P']
print('바이옴', bn)
GB = D['GB']; G = D['G']; OX, OZ = D['origin']
c = collections.Counter(GB[GB >= 0].ravel().tolist())
print('윗면 재질 상위', [(gn[k], v) for k, v in c.most_common(60)])
print('흙길 위', collections.Counter(pn[u] for u in A[:, 3]).most_common(20))
print('흙길 밑', collections.Counter(pn[u] for u in A[:, 4]).most_common(20))
surf = A[:, 1] == A[:, 5]
print('흙길 = 열 땅 꼭대기', int(surf.sum()), '아님', int((~surf).sum()))
print('땅보다 위(다리 위 등)', int((A[:, 1] > A[:, 5]).sum()), '땅 밑', int((A[:, 1] < A[:, 5]).sum()))
ns = A[~surf]
print('꼭대기 아닌 흙길 위 블록', collections.Counter(pn[u] for u in ns[:, 3]).most_common(15))
xs, zs = A[:, 0], A[:, 2]
print('x 범위', xs.min(), xs.max(), 'z', zs.min(), zs.max())
H, xe, ze = np.histogram2d(zs, xs, bins=[np.arange(0, 6001, 500), np.arange(0, 6001, 500)])
print('500칸 칸별 흙길 수 (행 z, 열 x)')
for i, row in enumerate(H.astype(int)): print(f'z{i*500:5d}', ' '.join(f'{v:6d}' for v in row))
