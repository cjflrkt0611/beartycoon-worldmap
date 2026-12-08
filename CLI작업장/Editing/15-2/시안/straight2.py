"""2칸↑ 새 턱의 곧은 줄(16칸↑, 벗어남 ≤1) 세기: 지금 정본 vs 시안"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-2/시안'
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']
S = np.load(OUT/'scan.npz'); D = np.load(OUT/'design_A.npz')
dout = nd.distance_transform_edt(~ROAD)
LANT = np.zeros(ROAD.shape, bool)
for x, z, t in C['LANT']: LANT[int(z)-OZ, int(x)-OX] = True
def lines(H, CHG, near):
    Hf = H.astype(np.int32); HB = S['HB'].astype(np.int32); M = np.zeros(H.shape, bool)
    for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        nb = np.roll(Hf, (-dz, -dx), (0, 1)); nbb = np.roll(HB, (-dz, -dx), (0, 1)); nch = np.roll(CHG, (-dz, -dx), (0, 1))
        M |= (Hf-nb >= 2) & (HB-nbb < 2) & (CHG | nch) & (dout <= 14) & ~LANT & ~np.roll(LANT, (-dz, -dx), (0, 1)) & near
    lab, n = nd.label(M, np.ones((3, 3))); out = []
    for k, sl in enumerate(nd.find_objects(lab), 1):
        zz, xx = np.nonzero(lab[sl] == k)
        if zz.size < 10: continue
        pts = np.c_[xx, zz].astype(float); c0 = pts.mean(0); u, s_, vt = np.linalg.svd(pts-c0)
        pr = (pts-c0)@vt[0]; pe = (pts-c0)@vt[1]; ln = pr.max()-pr.min()+1; dev = np.abs(pe).max()
        if ln >= 16 and dev <= 1.0: out.append((int(np.median(xx)+sl[1].start+OX), int(np.median(zz)+sl[0].start+OZ), int(zz.size), round(float(ln), 1)))
    return int(M.sum()), out
near = nd.binary_dilation(D['chg'] | D['ZONE'], iterations=6)
CH2 = S['CHG'] | D['chg']
a = lines(S['H'], S['CHG'], near); b = lines(D['H2'], CH2, near)
print('구역 둘레 2칸↑ 새 턱 칸: 지금', a[0], '시안', b[0])
print('곧은 줄 지금', len(a[1]), a[1][:10]); print('곧은 줄 시안', len(b[1]), b[1][:10])
json.dump(dict(지금=a, 시안=b), open(OUT/'straight2.json', 'w', encoding='utf8'), ensure_ascii=False)
