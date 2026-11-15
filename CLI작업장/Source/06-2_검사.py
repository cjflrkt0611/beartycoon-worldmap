"""06-2 자동 검사(06-0 규칙 6, 읽기만). 인자: 전|후 → QA/06-2_자동검사_<태그>.json
범위: 네 섬 땅(바다 밑 뺌). 섬별로 곧은 절벽 24↑, 도장 테두리 12↑/24↑, 9×9 같은 높이 판, 거울 창(128), 원뿔, 해안 주기성(섬 중심 둘레 각도별 해안 거리).
실행: python -I Source/06-2_검사.py 전"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b61 import straight_cliffs, stamp_edges, flat_plates, cone_metrics, coast_periodicity, mirror_score, find_cones
ED = WS/'Editing'; QA = WS/'QA'
tag = sys.argv[1]
X0, Z0 = 2560, 4096
A = np.load(ED/f'06-2_{tag}판독.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
H, W = g.shape
water = (fl > g) & ~A['flv']
land = ~water & (g >= 62)
gs = np.where(land, g, np.minimum(g, 62))
lab, n = nd.label(land); sz = nd.sum(land, lab, range(1, n+1))
ids = [int(i)+1 for i in np.argsort(-sz)[:4]]
ISL = {}
for i in ids:
    zz, xx = np.nonzero(lab == i); cx, cz = xx.mean()+X0, zz.mean()+Z0
    nm = ('포니' if cz > 4750 and cx < 3450 else '멜레멜레' if cz > 4750 else '버려진 섬' if cx < 3400 else '아칼라')
    ISL[nm] = (i, cx, cz)
out = dict(태그=tag)
cl = straight_cliffs(gs, land, step=4, minlen=24, X0=X0, Z0=Z0)
st = stamp_edges(gs, land, 1, 3, 12, X0=X0, Z0=Z0)
fp = flat_plates(gs, land)
def isl_of(xz):
    x, z = xz; x -= X0; z -= Z0
    if not (0 <= x < W and 0 <= z < H): return None
    d = {nm: abs(lab[z, x] == i) for nm, (i, _, _) in ISL.items()}
    for nm, (i, _, _) in ISL.items():
        if lab[max(0, z-3):z+4, max(0, x-3):x+4].__eq__(i).any(): return nm
    return None
res = {}
for nm, (i, cx, cz) in ISL.items():
    m = lab == i
    r = dict(면적=int(m.sum()))
    c_ = [c for c in cl if isl_of(c[2]) == nm]; s_ = [s for s in st if isl_of(s[2]) == nm]
    r['곧은절벽24'] = dict(수=len(c_), 최장=c_[0][0] if c_ else 0, 목록=[dict(길이=a, 방향=b, 자리=c) for a, b, c in c_[:20]])
    r['도장테두리12'] = dict(수=len(s_), 총길이=int(sum(a for a, _, _ in s_)), 줄24수=sum(1 for a, _, _ in s_ if a >= 24), 최장=s_[0][0] if s_ else 0,
                         목록24=[dict(길이=a, 방향=b, 자리=c) for a, b, c in s_ if a >= 24][:20])
    r['같은높이판9'] = int((fp & m).sum())
    # 거울 창 128(64 간격), 높이차 20↑
    mir = []
    zz, xx = np.nonzero(m)
    for z in range(max(0, zz.min()-32), zz.max()-64, 64):
        for x in range(max(0, xx.min()-32), xx.max()-64, 64):
            s = m[z:z+128, x:x+128]
            if s.mean() < 0.6: continue
            h = gs[z:z+128, x:x+128]
            if h.max()-h.min() < 20: continue
            lr, ud = mirror_score(h)
            if max(lr, ud) >= 0.85: mir.append(dict(자리=[x+64+X0, z+64+Z0], 좌우=round(lr, 3), 상하=round(ud, 3)))
    r['거울대칭창'] = dict(수=len(mir), 목록=mir)
    cands = find_cones(gs, m, win=81, prom=18, R=110)
    cones = [cone_metrics(gs, x, z, R=110) for (x, z) in cands]
    r['원뿔_엄격'] = [c for c in cones if c['방사대칭지수'] >= 0.9 and c['방향경사_변동계수'] <= 0.25]
    # 해안 주기성: 중심에서 0.5° 간격 각도마다 가장 먼 땅까지 거리
    th = np.radians(np.arange(0, 360, 0.5)); rr = np.arange(0, 420, 0.5)
    xs = np.clip(np.round(cx-X0+rr[None, :]*np.cos(th)[:, None]).astype(int), 0, W-1); zs_ = np.clip(np.round(cz-Z0+rr[None, :]*np.sin(th)[:, None]).astype(int), 0, H-1)
    hit = m[zs_, xs]
    far = np.where(hit.any(1), rr[(hit.shape[1]-1)-np.argmax(hit[:, ::-1], 1)], np.nan)
    arc = far*np.radians(0.5)                        # 칸 단위로 늘이면 주기 해석이 거리 기준이 됨
    s_off = np.interp(np.arange(0, np.nansum(arc), 1.0), np.cumsum(arc), far)
    r['해안주기성'] = coast_periodicity(np.r_[s_off, s_off], minlag=20, maxlag=400, detrend=300)
    res[nm] = r
out['섬'] = res
out['곧은절벽24_전체'] = len(cl); out['도장테두리24_전체'] = sum(1 for a, _, _ in st if a >= 24)
(QA/f'06-2_자동검사_{tag}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding='utf8')
for nm, r in res.items():
    print(nm, '곧은절벽', r['곧은절벽24']['수'], '도장12', r['도장테두리12']['수'], '도장24', r['도장테두리12']['줄24수'], '판9', r['같은높이판9'], '거울창', r['거울대칭창']['수'],
          '원뿔', len(r['원뿔_엄격']), '해안주기성', {k: v for k, v in r['해안주기성'].items() if not isinstance(v, list)})
