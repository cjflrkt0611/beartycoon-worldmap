# 빠른 굴 폭·높이 재기(c2 중간 설계 F로, c4와 같은 방법). 체크 28-1 맞추기용
import sys, json
import numpy as np
from scipy import ndimage as ndi
from pathlib import Path
HERE = Path(__file__).resolve().parent; OLD = HERE.parent/'화산동굴'
sys.path.insert(0, str(OLD))
import w보정_검사 as Q
X0, Z0, Y0 = 928, 784, 40
D = np.load(HERE/'c2_F_중간.npz'); F = D['F']; TUNDOM = D['TUNDOM']; TUNFL = D['TUNFL']
K = json.load(open(HERE/'c2_표.json', encoding='utf8'))['keys']; C = Q.cls(K)
FEAT = np.load(OLD/'w설계.npz')['FEAT']; CL = np.load(HERE/'c1_굴선.npz')
NZ, NX = TUNDOM.shape
cols = (FEAT == 7) | TUNDOM
m = np.zeros((NZ, NX), bool); hgt = np.zeros((NZ, NX))
for a, b in zip(*np.nonzero(cols)):
    y0 = TUNFL[a, b]
    if y0 <= -9999: continue
    col = F[:, a, b]
    for yy in range(y0-3, y0+4):
        if C['SUP'][col[yy-Y0]] and C['PASS'][col[yy+1-Y0]] and C['PASS'][col[yy+2-Y0]]:
            m[a, b] = True; h = 0; c = yy+1
            while C['PASS'][col[c-Y0]] and h < 40: h += 1; c += 1
            hgt[a, b] = h; break
E = ndi.distance_transform_edt(m)
for k, w0, h0 in (('북', 5.3, 5), ('남', 5.3, 6)):
    x, z, L = CL[f'{k}_x'], CL[f'{k}_z'], CL[f'{k}_L']; W = []; H = []
    for i in range(0, len(x), 4):
        if not (12 <= L[i] <= L[-1]-12): continue
        a, b = int(round(z[i]))-Z0, int(round(x[i]))-X0
        win = (slice(a-6, a+7), slice(b-6, b+7))
        if not m[win].any(): continue
        W.append(2*E[win].max()-1); H.append(hgt[win][m[win]].max())
    W, H = np.array(W), np.array(H)
    print(k, '폭 중앙', round(float(np.median(W)), 1), '배', round(float(np.median(W))/w0, 2), '최소', W.min(), '최대', W.max(), '| 높이 중앙', np.median(H), '배', round(float(np.median(H))/h0, 2), '최대', H.max())
