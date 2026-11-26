r"""안 A 게임 안 구현 조건 모의: 폭 상한·곡선·표본 방식 후보 비교 (09-3c npz). python -I -X utf8 -B sim_a.py"""
import numpy as np
from scipy import ndimage as nd
Q = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3c'
CASES = [('언덕', 'hill_v4', (3226, 3431, 3238, 3450), 178), ('절벽', 'cliff_v4', (3154, 3186, 3166, 3205), 173)]


def run(ha, De, ring, Dc, G, cap, curve, sample, yard=3, slope=25):
    h = ha.astype(float); df = h - G
    cz, cx = [c / 2 for c in h.shape]
    zz, xx = np.mgrid[0:h.shape[0], 0:h.shape[1]]
    ang = np.degrees(np.arctan2(zz - cz, xx - cx)) % 360
    W = []
    for k in range(8):
        th = np.radians(k * 45)
        if sample == 'ray':                       # 게임: 가운데에서 방향 k 광선 위 거리 12·18·24 칸 세 곳 최대
            vals = []
            for dd in (12, 18, 24):
                for r in np.arange(0, 200, 0.5):
                    x, z = int(round(cx + r * np.cos(th))), int(round(cz + r * np.sin(th)))
                    if not (0 <= x < h.shape[1] and 0 <= z < h.shape[0]): break
                    if De[z, x] >= dd: vals.append(abs(df[z, x])); break
            v = max(vals) if vals else 0
        else:
            m = (np.abs(((ang - k * 45 + 180) % 360) - 180) <= 22.5) & (De >= 12) & (De <= 24)
            v = np.percentile(np.abs(df[m]), 80)
        W.append(float(np.clip(v * 1.6, 6, cap)))
    W = np.array(W)
    sec = ang / 45.0
    k0 = np.floor(sec).astype(int) % 8; fr = sec - np.floor(sec)
    if NB:
        fr = np.round(fr * NB) / NB
    Wmap = W[k0] * (1 - fr) + W[(k0 + 1) % 8] * fr
    if INTW: Wmap = np.floor(Wmap)
    cellw = np.clip(np.abs(df) * 2, 4, 20)
    if WMODE == 'cell': Wmap = cellw
    elif WMODE == 'max': Wmap = np.maximum(cellw, Wmap)
    W = list(W)
    t = h.copy()
    yd = (ring >= 1) & (ring <= yard)
    t[yd & (h > G)] = G
    t[yd & (h < G) & (G - h <= 6)] = G
    u = np.clip((ring - yard) * 1000 // np.maximum(Wmap, 1) / 1000.0, 0, 1)
    s = 3 * u * u - 2 * u ** 3 if curve == 'smooth' else 0.5 * u + 0.5 * (3 * u * u - 2 * u ** 3)
    tt = G + np.floor(df * s + 0.5)
    m = (ring > yard) & (ring <= slope) & (u < 1)
    up = (tt > h) & (tt - h > 6)
    t[m & ~up] = tt[m & ~up]
    t = np.round(t).astype(int)
    t[Dc == 0] = G
    out = Dc > 0
    def steep(H):
        s_ = np.zeros(H.shape, bool)
        for ax in (0, 1):
            a = np.abs(np.diff(H, axis=ax)) > 2
            if ax == 0: s_[:-1] |= a; s_[1:] |= a
            else: s_[:, :-1] |= a; s_[:, 1:] |= a
        return s_ & out & (Dc <= 30)
    rf = []
    for d in range(6, 21):
        mm = Dc == d
        if mm.sum() >= 8:
            v_, c_ = np.unique(t[mm], return_counts=True); rf.append(c_.max() / mm.sum())
    return int((steep(t) & ~steep(ha)).sum()), round(float(np.mean(rf)), 2), [round(w, 1) for w in W]


for name, key, box, G in CASES:
    z = np.load(Q + rf'\{key}_h.npz'); ha, Dc, X1, Z1 = z['ha'], z['D'], int(z['X1']), int(z['Z1'])
    ha = np.where(ha < -900, G, ha)
    bx1, bz1, bx2, bz2 = box
    zz, xx = np.mgrid[Z1:Z1 + ha.shape[0], X1:X1 + ha.shape[1]]
    De = np.hypot(np.maximum(np.maximum(bx1 - xx, xx - bx2), 0), np.maximum(np.maximum(bz1 - zz, zz - bz2), 0))
    ring = np.ceil(De).astype(int)
    dx = np.maximum(np.maximum(bx1 - xx, xx - bx2), 0); dz = np.maximum(np.maximum(bz1 - zz, zz - bz2), 0)
    DIST = {'체비쇼프': Dc.astype(float), '유클리드': De, '반반': (Dc + De) / 2, '팔각': np.maximum(np.maximum(dx, dz), (dx + dz) / 1.4142)}
    NB = 8; INTW = True
    for dn, Dd in DIST.items():
        rg = np.ceil(Dd - 1e-9).astype(int)
        for WMODE in ('sector', 'cell', 'max'):
            for curve in ('mix',):
                for yard in (3, 5):
                    r_ = run(ha, Dd, rg, Dc, G, 22, curve, 'ray', yard=yard)
                    print(name, dn, WMODE, curve, '마당', yard, r_[:2])
