"""설계 노선 열(ROAD+마을 안 바꾼 흙길+남긴 흙길) 평면 덩어리 사이 틈 + 노선 열 윗면 재질 비율 + 노선 열이 둘레보다 높은지."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import pathlib2 as PL
D = np.load('v1_판독.npz'); OX, OZ = 128, 128
K = np.array(json.load(open('v1_keys.json', encoding='utf8')))
Q = np.load('v3b_길.npz'); ROAD = Q['ROAD']; KEEP = Q['KEEP']
R_ = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산\길칸_B.npz')
CONV = np.zeros_like(ROAD); CONV[330-OZ:330-OZ+1430, 700-OX:700-OX+1200] = R_['DPCONV']
T = np.vectorize(lambda k: k.split('[')[0][10:])(K[D['TOP_now']])
DP = (T == 'dirt_path') & nd.binary_dilation(ROAD | KEEP | CONV, iterations=4)
M = ROAD | CONV | DP
lab, n = nd.label(M, np.ones((3, 3))); sz = np.bincount(lab.ravel())
print('노선 평면 덩어리', n, sorted(sz[1:], reverse=True)[:10])
big = [i for i in range(1, n+1) if sz[i] >= 15]
pts = {i: np.argwhere(lab == i) for i in big}; tr = {i: cKDTree(p) for i, p in pts.items()}
gaps = []
for a in range(len(big)):
    for b in range(a+1, len(big)):
        i, j = big[a], big[b]; d, k = tr[j].query(pts[i]); m = int(np.argmin(d))
        if d[m] <= 15:
            pa, pb = pts[i][m], pts[j][k[m]]
            gaps.append((round(float(d[m]), 1), (int(pa[1]+OX), int(D['H_now'][tuple(pa)]), int(pa[0]+OZ)), (int(pb[1]+OX), int(D['H_now'][tuple(pb)]), int(pb[0]+OZ)), int(sz[i]), int(sz[j]), T[tuple(pa)], T[tuple(pb)]))
gaps.sort(reverse=True)
print('틈', len(gaps))
for g in gaps: print('  ', g)
json.dump(gaps, open('v3h_노선틈.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
