"""05-0B3 설계 진단(읽기만): 새 곧은 바이옴 경계(설계 FIN vs CUR), 눈 바닥 없는 추운 바이옴 칸의 위치·종류·이유."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
import b50_검사 as K
from b21보정_직선 import straight_new
J = json.loads((ED/'05-0B3_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B3_설계.npz')
BNL = J['BIONAMES']; w = J['창']; WX0, WZ0 = w['x0'], w['z0']
fin = Z['FIN'].astype(int); cur = Z['CUR'].astype(int); CHB = Z['CHB']; sc = Z['SNOWCELL']
ALc = Z['ALLOW'].reshape(fin.shape[0], 4, fin.shape[1], 4).all((1, 3))
for L, tol in ((16, 0), (32, 1)):
    n, l, _ = straight_new(cur, fin, ALc, L=L, tol=tol)
    print('새 곧은', L, n)
    for q in l:
        x, z, x1, z1 = q['x'], q['z'], q['x1'], q['z1']
        a = fin[max(z-1, 0):z1+2, max(x-1, 0):x1+2]
        print('  ', q['축'], q['길이'], (x*4+WX0, z*4+WZ0, x1*4+WX0, z1*4+WZ0), sorted({BNL[k] for k in np.unique(a)}), 'CHB비율', round(float(CHB[z:z1+1, x:x1+1].mean()), 2))
CL = [i for i, n in enumerate(BNL) if (lambda b: b is not None and b['기온'] <= 0.3 and bool(b['강수']))(BINFO.get(n))]
S = np.load(ED/'05-0B3_전판독.npz'); g = S['g'][WZ0:WZ0+fin.shape[0]*4, WX0:WX0+fin.shape[1]*4]
land = (g > -64) & (S['fl'][WZ0:WZ0+fin.shape[0]*4, WX0:WX0+fin.shape[1]*4] <= g)
landc = land.reshape(fin.shape[0], 4, fin.shape[1], 4).mean((1, 3)) > 0.3
m = np.isin(fin, CL) & ~sc & landc & CHB
v, c = np.unique(fin[m], return_counts=True); print('추운 칸', {BNL[a]: int(b) for a, b in zip(v, c)})
lab, n = ndi.label(m); szs = np.bincount(lab.ravel())
for j in np.argsort(-szs)[:12]:
    if j == 0 or szs[j] == 0: continue
    zz, xx = np.nonzero(lab == j)
    nb = ndi.binary_dilation(lab == j, iterations=2) & ~(lab == j)
    print('  덩어리', int(szs[j]), (int(xx.mean())*4+WX0, int(zz.mean())*4+WZ0), '눈칸이웃', int((nb & sc).sum()), '이웃바이옴', sorted({BNL[k] for k in np.unique(fin[nb])})[:6])
