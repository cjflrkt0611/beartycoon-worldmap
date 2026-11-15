"""06-1 자동 검사(06-0 규칙 6, 읽기만). 인자: 전|후 → QA/06-1_자동검사_<태그>.json
범위: 05-0B 칠한 칸(B_EDIT) 중 손대지 않는 곳(화산 원뿔·미니화산 core31, 03-1 설산 변경 범위, 구조물·길) 뺀 곳. 지역별(B1·B1b·B2·B3) 나눠 셈.
실행: python -I Source/06-1_검사.py 전"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b61 import straight_cliffs, stamp_edges, flat_plates, cone_metrics, coast_offset, coast_periodicity, mirror_score, find_cones
ED = WS/'Editing'; QA = WS/'QA'
tag = sys.argv[1]
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/f'06-1_{tag}판독.npz'); NM = json.loads((ED/f'06-1_{tag}이름.json').read_text(encoding='utf8'))
L = np.load(ED/'06-1_잠금.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
H, W = g.shape
water = (fl > g) & ~A['flv']
land = ~water & (g > -64)
gname = np.array(NM['블록'])[A['gid']]
road = gname == 'dirt_path'
FIX = np.load(ED/'06-1_고정잠금.npz')
KEEP = FIX['KEEP']              # 손대지 않는 곳(화산 본체·미니화산·03-1·구조물·길·랜드마크 등)
PKG = L['B_PKG']
SEL = (PKG > 0) & ~KEEP
# 해수면 아래(바다 밑) 칸은 절벽 검사에서 뺌
SELL = SEL & land
gs = np.where(land, g, np.minimum(g, 62))
out = dict(태그=tag, 범위칸=int(SEL.sum()))
# 곧은 절벽 24↑ (낙차 4↑)
cl = straight_cliffs(gs, SELL, step=4, minlen=24)
out['곧은절벽24'] = dict(수=len(cl), 최장=cl[0][0] if cl else 0, 목록=[dict(길이=a, 방향=b, 자리=c) for a, b, c in cl[:80]])
log('곧은 절벽', len(cl), cl[:5])
# 네모 도장 테두리(1–3칸 단, 앞뒤 평평) 곧은 12↑ / 24↑
st = stamp_edges(gs, SELL, 1, 3, 12)
out['도장테두리12'] = dict(수=len(st), 총길이=int(sum(a for a, _, _ in st)), 줄24수=sum(1 for a, _, _ in st if a >= 24), 최장=st[0][0] if st else 0,
                      목록=[dict(길이=a, 방향=b, 자리=c) for a, b, c in st[:120]])
log('도장', len(st), sum(a for a, _, _ in st))
# 같은 높이 판 9×9
fp = flat_plates(gs, SELL)
out['같은높이판9'] = int(fp.sum())
# 원뿔
cands = find_cones(gs, SELL, win=81, prom=18, R=110)
cones = []
for (x, z) in cands:
    m = cone_metrics(gs, x, z, R=110)
    cones.append(m)
cones.sort(key=lambda d: -d['방사대칭지수'])
out['원뿔후보'] = [c for c in cones if c['방사대칭지수'] >= 0.80]
out['원뿔_엄격(방사0.9↑·경사변동0.25↓)'] = [c for c in cones if c['방사대칭지수'] >= 0.9 and c['방향경사_변동계수'] <= 0.25]
out['봉우리수'] = len(cones)
out['T1언덕'] = {nm: cone_metrics(gs, x, z, R=110) for nm, (x, z) in dict(T1a=(785, 439), T1b=(469, 1117), T1c=(1732, 1289), T1d=(1338, 1727)).items()}
log('원뿔(≥0.80)', [(c['꼭대기'], c['방사대칭지수'], c['방향경사_변동계수']) for c in out['원뿔후보'][:12]])
# 해안 주기성(구간별)
lab_, n_ = nd.label(water)
sz_ = np.bincount(lab_.ravel()); sz_[0] = 0
ocean_now = np.isin(lab_, np.nonzero(sz_ > 200000)[0])
SEGS = {'T2a 북쪽 X2300–3000': ('N', 2300, 3000, 500, 1060), 'T2b 로비 남쪽 X3000–3780': ('S', 3000, 3780, 3640, 4100),
        '북서 해안 X200–900': ('N', 200, 900, 0, 500), '북쪽 X900–2300': ('N', 900, 2300, 0, 700), '북쪽 X3000–3900': ('N', 3000, 3900, 300, 1000),
        '남서 X300–1500': ('S', 300, 1500, 4200, 5120)}
cp = {}
for nm, (dr, x0, x1, z0, z1) in SEGS.items():
    off = coast_offset(~ocean_now[z0:z1, x0:x1], dr)
    cp[nm] = coast_periodicity(off, minlag=20, detrend=300)
    if nm.startswith('T2'): cp[nm]['육지칸'] = int((~ocean_now[z0:z1, x0:x1]).sum())
# 서해안(행마다 가장 서쪽 땅 x)
for (z0, z1) in ((600, 1600), (1600, 2600), (2600, 3600), (3600, 4600)):
    sub = ~ocean_now[z0:z1, 0:900].T
    off = coast_offset(sub, 'N'); cp[f'서해안 Z{z0}–{z1}'] = coast_periodicity(off, minlag=20, detrend=300)
out['해안주기성'] = cp
log('해안', cp)
# 거울 대칭(128 창, 64 간격, 높이차 20↑)
mir = []
for z in range(0, H-128, 64):
    for x in range(0, W-128, 64):
        s = SELL[z:z+128, x:x+128]
        if s.mean() < 0.6: continue
        h = gs[z:z+128, x:x+128]
        if h.max()-h.min() < 20: continue
        lr, ud = mirror_score(h)
        if max(lr, ud) >= 0.85: mir.append(dict(자리=[x+64, z+64], 좌우=round(lr, 3), 상하=round(ud, 3)))
out['거울대칭창'] = dict(수=len(mir), 목록=mir[:60])
log('거울', len(mir))
# 지역별
REGN = {1: 'B1', 2: 'B1b', 3: 'B2', 4: 'B3'}
def inpk(xz, k):
    x, z = xz; return 0 <= x < W and 0 <= z < H and PKG[z, x] == k
byr = {}
for k, nm in REGN.items():
    byr[nm] = dict(곧은절벽24=sum(1 for a, b, c in cl if inpk(c, k)), 도장12=sum(1 for a, b, c in st if inpk(c, k)),
                   도장12총길이=int(sum(a for a, b, c in st if inpk(c, k))), 같은높이판9=int((fp & (PKG == k)).sum()),
                   원뿔080=sum(1 for c in out['원뿔후보'] if inpk(c['꼭대기'][:2], k)), 거울창=sum(1 for m in mir if inpk(m['자리'], k)))
out['지역별'] = byr
log('지역별', byr)
(QA/f'06-1_자동검사_{tag}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
np.savez_compressed(ED/f'06-1_자동검사_{tag}.npz', flat=fp)
log('끝')
