"""15-2 시안 공용: 턱 판정(15-1 검토_길 분석.py 7번과 같은 식)."""
import numpy as np
from scipy import ndimage as nd
OTHER = [('D1 다리(12/08 설치)', 3880, 2500, 4170, 2800), ('거인 뼈(12/08 설치)', 2480, 1960, 3000, 2220)]
def other_zone(x, z):
    for nm, a, b, c, d in OTHER:
        if a <= x <= c and b <= z <= d: return nm
    return ''
def ledges(H, HB, CHG, dout, OX, OZ, ROAD, SKIP=None):
    """새 턱 3칸↑(높은 쪽 칸 표시)와 2칸 새 턱, 묶음 목록."""
    SZ, SX = H.shape
    Hf = H.astype(np.int32); HBf = HB.astype(np.int32)
    LED = np.zeros((SZ, SX), bool); LED2 = np.zeros((SZ, SX), bool)
    for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        nb = np.roll(Hf, (-dz, -dx), (0, 1)); nbb = np.roll(HBf, (-dz, -dx), (0, 1)); nch = np.roll(CHG, (-dz, -dx), (0, 1))
        rise = Hf-nb; riseb = HBf-nbb
        valid = (Hf > -900) & (nb > -900) & (True if SKIP is None else (~SKIP & ~np.roll(SKIP, (-dz, -dx), (0, 1)))) & (dout <= 7) & (np.roll(dout, (-dz, -dx), (0, 1)) <= 7) & (CHG | nch)
        LED |= valid & (rise >= 3) & (riseb < 3)
        LED2 |= valid & (rise == 2) & (riseb < 2)
    LED[[0, -1]] = False; LED[:, [0, -1]] = False
    lab, nl = nd.label(LED, np.ones((3, 3)))
    out = []
    for k, sl in enumerate(nd.find_objects(lab), 1):
        zz, xx = np.nonzero(lab[sl] == k); zz = zz+sl[0].start; xx = xx+sl[1].start
        gx, gz = xx+OX, zz+OZ
        pts = np.c_[gx, gz].astype(float); ln = 0.0; dev = 0.0
        if len(pts) >= 3:
            c0 = pts.mean(0); u, s_, vt = np.linalg.svd(pts-c0); pr = (pts-c0)@vt[0]; pe = (pts-c0)@vt[1]
            ln = float(pr.max()-pr.min()+1); dev = float(np.abs(pe).max())
        hmax = int(max(Hf[z, x]-min(Hf[max(z-1, 0):z+2, max(x-1, 0):x+2].min(), Hf[z, x]) for z, x in zip(zz, xx)))
        e = dict(x=int(np.median(gx)), y=int(np.median(Hf[zz, xx])), z=int(np.median(gz)), 칸=int(zz.size), 길이=round(ln, 1), 직선벗어남=round(dev, 1),
                 최대높이차=hmax, 길안칸=int(ROAD[zz, xx].sum()), 다른작업=other_zone(int(np.median(gx)), int(np.median(gz))), 곧음=bool(ln >= 16 and dev <= 1.0),
                 cells=list(zip(gx.tolist(), gz.tolist())))
        out.append(e)
    mine = [e for e in out if not e['다른작업']]
    other = np.zeros_like(LED)
    for e in out:
        if e['다른작업']:
            for x, z in e['cells']: other[z-OZ, x-OX] = True
    return LED & ~other, LED2, mine
