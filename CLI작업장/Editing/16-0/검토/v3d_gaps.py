"""화산 길: (1) 길 재질 평면 덩어리와 그 사이 틈, (2) 길 둘레 2칸 띠 안에서 걸어서(턱 1칸까지) 이어지는지."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from common import *
import pathlib2 as PL
D = np.load(HERE/'v1_판독.npz'); OX, OZ = int(D['OX']), int(D['OZ'])
K = np.array(json.load(open(HERE/'v1_keys.json', encoding='utf8')))
Q = np.load(HERE/'v3b_길.npz'); ROAD = Q['ROAD']; KEEP = Q['KEEP']
R_ = np.load(ED/'화산/길칸_B.npz'); CONV = np.zeros_like(ROAD); CONV[330-OZ:330-OZ+1430, 700-OX:700-OX+1200] = R_['DPCONV']; ROAD = ROAD | CONV
Hn = D['H_now']; Tn = K[D['TOP_now']]; En = PL.eff_height(Hn, Tn)
TOPN = np.vectorize(lambda k: k.split('[')[0][10:])(Tn); STOPN = np.vectorize(lambda k: k.split('[')[0][10:])(K[D['STOP_now']])
PATHN = ('polished_basalt', 'smooth_basalt', 'polished_blackstone_slab', 'polished_blackstone_stairs', 'polished_blackstone')
zone = nd.binary_dilation(ROAD | KEEP, iterations=4)
M_new = np.isin(TOPN, PATHN) & nd.binary_dilation(ROAD, iterations=1)
M_dp = (TOPN == 'dirt_path') & zone
M = M_new | M_dp
lab, n = nd.label(M, np.ones((3, 3)))
sz = np.bincount(lab.ravel())
print('길 재질 평면 덩어리', n, '큰 것', sorted(sz[1:], reverse=True)[:12], ' 20칸 미만', int((sz[1:] < 20).sum()))
# 덩어리 사이 틈(20칸↑ 덩어리끼리, 거리 2–12)
big = [i for i in range(1, n+1) if sz[i] >= 20]
pts = {i: np.argwhere(lab == i) for i in big}
gaps = []
trees = {i: cKDTree(p) for i, p in pts.items()}
for a_ in range(len(big)):
    for b_ in range(a_+1, len(big)):
        i, j = big[a_], big[b_]
        d, k = trees[j].query(pts[i], k=1)
        m = int(np.argmin(d))
        if d[m] <= 12:
            pa = pts[i][m]; pb = pts[j][k[m]]
            gaps.append(dict(거리=round(float(d[m]), 1), 앞=(int(pa[1]+OX), int(Hn[tuple(pa)]), int(pa[0]+OZ)), 뒤=(int(pb[1]+OX), int(Hn[tuple(pb)]), int(pb[0]+OZ)),
                             앞크기=int(sz[i]), 뒤크기=int(sz[j]), 앞흙길=bool(M_dp[tuple(pa)]), 뒤흙길=bool(M_dp[tuple(pb)])))
gaps.sort(key=lambda g: -g['거리'])
print('틈(덩어리 사이 2–12칸)', len(gaps))
for g in gaps: print('  ', g)
# 걸어서 이어짐(길 둘레 2칸 띠, 물·용암 윗면 제외)
C = nd.binary_dilation(M, iterations=2) & ~np.isin(STOPN, ('water', 'lava'))
for thr in (1.0,):
    wl = PL.links(C, En, thr); c = collections.Counter(wl[wl >= 0].tolist())
PTS = {'마을 큰길 시작': (1092, 1586), '중턱 성문 앞': (1222, 1251), '정상 길 끝': (1050, 1204), '동쪽 둑길 가운데': (1340, 1080), '온천1 끝': (1072, 701),
       '온천2 끝': (1301, 1411), '온천3 끝': (927, 1471), '미니화산 북 끝': (1131, 433), '미니화산 북동 끝': (1683, 582)}
res = {}
for nmn, (x, z) in PTS.items():
    zi, xi = z-OZ, x-OX; sub = C[zi-3:zi+4, xi-3:xi+4]
    a, b = np.nonzero(sub); i = np.argmin((a-3)**2+(b-3)**2); zz, xx = zi-3+a[i], xi-3+b[i]
    res[nmn] = (int(wl[zz, xx]), c[int(wl[zz, xx])])
print('길 띠(±2칸) 걷기 덩어리', len(c), '큰 것', [s for _, s in c.most_common(6)])
for k, v in res.items(): print('  ', k, v)
json.dump(dict(평면덩어리=int(n), 틈=gaps, 걷기=res), open(HERE/'v3d_틈.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(HERE/'v3d.npz', M=M, C=C, wl=wl)
