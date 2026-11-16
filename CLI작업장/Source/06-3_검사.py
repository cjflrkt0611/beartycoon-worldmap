"""06-3 자동 검사(06-0 규칙 6, 읽기만). 인자: 전|후 → QA/06-3_자동검사_<태그>.json
범위: 창 X3072–6144 Z0–4608 중 쓸 수 있는 리전의 땅에서 손대지 않는 곳(KEEP: 구조물·길·고원·사막 외벽·피라미드·아치·화석·03-1·내륙 물) 뺀 곳.
지역별(툰드라·바람·사막 안·동쪽 연결) 나눠 셈. 항목 자리(T2c·T6·T7·T9)는 따로 잼(03-1 안이어도).
실행: python -I Source/06-3_검사.py 전"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b61 import straight_cliffs, stamp_edges, flat_plates, cone_metrics, coast_offset, coast_periodicity, mirror_score, find_cones
ED = WS/'Editing'; QA = WS/'QA'
X0, Z0 = 3072, 0
tag = sys.argv[1]
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/f'06-3_{tag}판독.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
H, W = g.shape
water = (fl > g) & ~A['flv']; land = ~water & (g > -64)
F = np.load(ED/'06-3_고정잠금.npz'); KEEP = F['KEEP']
XX, ZZ = np.meshgrid(np.arange(X0, X0+W), np.arange(Z0, Z0+H))
def box(x0, z0, x1, z1): return (XX >= x0) & (XX < x1) & (ZZ >= z0) & (ZZ < z1)
REGN = {'툰드라': box(3072, 0, 4700, 1300) | box(3072, 1300, 4550, 2500), '바람': box(4700, 0, 6144, 1300) | box(4550, 1300, 6144, 2550),
        '사막': box(3950, 2550, 6144, 4608), '동쪽연결': box(3072, 2500, 3950, 4608)}
SEL = land & ~KEEP
gs = np.where(land, g, np.minimum(g, 62))
def terrace_ratio(h, sel):
    """같은 높이 띠: 5×5가 모두 같은 높이인데 둘레(σ8) 경사가 0.25 이상인 칸 비율(비탈 속 평탄 단)."""
    h = h.astype(np.float64)
    mx = nd.maximum_filter(h, 5); mn = nd.minimum_filter(h, 5)
    sm = nd.gaussian_filter(h, 8); gz, gx = np.gradient(sm); s = np.hypot(gz, gx)
    slope_ok = (s >= 0.25) & sel
    t = (mx == mn) & slope_ok
    return round(float(t.sum()/max(slope_ok.sum(), 1)), 4), int(t.sum())
out = dict(태그=tag, 범위칸=int(SEL.sum()))
cl = straight_cliffs(gs, SEL, step=4, minlen=24, X0=X0, Z0=Z0)
out['곧은절벽24'] = dict(수=len(cl), 최장=cl[0][0] if cl else 0, 목록=[dict(길이=a, 방향=b, 자리=c) for a, b, c in cl[:120]])
log('곧은 절벽', len(cl), cl[:8])
st = stamp_edges(gs, SEL, 1, 3, 12, X0=X0, Z0=Z0)
out['도장테두리12'] = dict(수=len(st), 총길이=int(sum(a for a, _, _ in st)), 줄24수=sum(1 for a, _, _ in st if a >= 24), 최장=st[0][0] if st else 0,
                      목록24=[dict(길이=a, 방향=b, 자리=c) for a, b, c in st if a >= 24][:150])
log('도장', len(st), out['도장테두리12']['줄24수'])
fp = flat_plates(gs, SEL)
out['같은높이판9'] = int(fp.sum())
out['같은높이띠비율'] = terrace_ratio(gs, SEL)
cands = find_cones(gs, SEL, win=81, prom=18, R=110)
cones = sorted([cone_metrics(gs, x, z, R=110) for (x, z) in cands], key=lambda d: -d['방사대칭지수'])
for c in cones: c['꼭대기'] = [c['꼭대기'][0]+X0, c['꼭대기'][1]+Z0, c['꼭대기'][2]]
out['원뿔후보'] = [c for c in cones if c['방사대칭지수'] >= 0.80 and c['높이'] >= 8]
out['원뿔_엄격(방사0.9↑·경사변동0.25↓)'] = [c for c in cones if c['방사대칭지수'] >= 0.9 and c['방향경사_변동계수'] <= 0.25 and c['높이'] >= 8]
out['원뿔_높이8미만_제외'] = len([c for c in cones if c['높이'] < 8])
out['봉우리수'] = len(cones)
log('원뿔', len(out['원뿔후보']), len(out['원뿔_엄격(방사0.9↑·경사변동0.25↓)']))
lab_, n_ = nd.label(water); sz_ = np.bincount(lab_.ravel()); sz_[0] = 0
ocean_now = np.isin(lab_, np.nonzero(sz_ > 200000)[0])
SEGS = {'T2c 툰드라 북해안 X3550–4450': ('N', 3550, 4450, 0, 400), 'T2c 동쪽 X4450–4800': ('N', 4450, 4800, 0, 400),
        '사막 남해안 X4000–5700': ('S', 4000, 5700, 3800, 4600)}
cp = {}
for nm, (dr, x0, x1, z0, z1) in SEGS.items():
    sub = ~ocean_now[z0:z1, x0-X0:x1-X0]
    cp[nm] = coast_periodicity(coast_offset(sub, dr), minlag=20, detrend=300); cp[nm]['육지칸'] = int(sub.sum())
for (z0, z1) in ((300, 1300), (1300, 2300), (2300, 3300), (3300, 4200)):
    sub = ~ocean_now[z0:z1, 5200-X0:6000-X0][:, ::-1].T            # 행마다 가장 동쪽 땅(월드 경계 6000 안)
    cp[f'동해안 Z{z0}–{z1}'] = coast_periodicity(coast_offset(sub, 'N'), minlag=20, detrend=300)
out['해안주기성'] = cp
log('해안', cp)
mir = []
for z in range(0, H-128, 64):
    for x in range(0, W-128, 64):
        s = SEL[z:z+128, x:x+128]
        if s.mean() < 0.6: continue
        h = gs[z:z+128, x:x+128]
        if h.max()-h.min() < 20: continue
        lr, ud = mirror_score(h)
        if max(lr, ud) >= 0.85: mir.append(dict(자리=[x+64+X0, z+64+Z0], 좌우=round(lr, 3), 상하=round(ud, 3)))
out['거울대칭창'] = dict(수=len(mir), 목록=mir[:60])
log('거울', len(mir))
def inr(xz, m):
    x, z = xz; x -= X0; z -= Z0; return 0 <= x < W and 0 <= z < H and m[z, x]
out['지역별'] = {nm: dict(곧은절벽24=sum(1 for a, b, c in cl if inr(c, m)), 도장24=sum(1 for a, b, c in st if a >= 24 and inr(c, m)),
                         도장12총길이=int(sum(a for a, b, c in st if inr(c, m))), 같은높이판9=int((fp & m).sum()), 같은높이띠비율=terrace_ratio(gs, SEL & m)[0],
                         원뿔080=sum(1 for c in out['원뿔후보'] if inr(c['꼭대기'][:2], m)), 거울창=sum(1 for q in mir if inr(q['자리'], m))) for nm, m in REGN.items()}
log('지역별', out['지역별'])
# 항목 자리(03-1 안이어도 잼; 구조물·길·고원 잠금만 뺌)
KP = F['ART6'] | F['STRUCT'] | nd.binary_dilation(F['ROAD'], iterations=3) | F['PLAT'] | F['OHK'] | F['NOBK']
ITEMS = {'T2c 서(X3550–4450 Z100–300)': (3550, 100, 4450, 300), 'T2c 동(X4450–4800 Z150–320)': (4450, 150, 4800, 320),
         'T6 북동(X4980–5420 Z930–1240)': (4980, 930, 5420, 1240), 'T6 산맥 동면(X4700–5150 Z300–1300)': (4700, 300, 5150, 1300),
         'T7 툰드라(X3600–4300 Z500–1150)': (3600, 500, 4300, 1150), 'T9 아치 둘레(X5380–5700 Z3300–3620)': (5380, 3300, 5700, 3620)}
it = {}
for nm, (x0, z0, x1, z1) in ITEMS.items():
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    sel = land[sl] & ~KP[sl]
    c_ = straight_cliffs(gs[sl], sel, 4, 24, X0=x0, Z0=z0); s_ = stamp_edges(gs[sl], sel, 1, 3, 12, X0=x0, Z0=z0)
    tr = terrace_ratio(gs[sl], sel)
    gz, gx = np.gradient(gs[sl].astype(float)); slope = np.hypot(gz, gx)[sel]
    it[nm] = dict(곧은절벽24=len(c_), 곧은절벽최장=c_[0][0] if c_ else 0, 곧은절벽목록=[dict(길이=a, 방향=b, 자리=c) for a, b, c in c_[:12]],
                  도장12=len(s_), 도장24=sum(1 for a, _, _ in s_ if a >= 24), 같은높이판9=int(flat_plates(gs[sl], sel).sum()), 같은높이띠비율=tr[0],
                  땅칸=int(land[sl].sum()), 경사분위=[round(float(v), 2) for v in np.percentile(slope, [10, 25, 50, 75, 90])] if slope.size else [])
# 주기성(행 잔차): T2c
def ac_peak(r, lo=30, hi=300):
    r = r-r.mean(); n = len(r)
    if n < 2*lo or r.std() < 1e-6: return 0.0, 0
    ac = np.correlate(r, r, 'full')[n-1:]/np.arange(n, 0, -1); ac /= ac[0]
    fn = np.argmax(ac[1:] < 0)+1 if (ac[1:] < 0).any() else lo
    seg = ac[max(lo, fn):min(hi, n//2)]
    if len(seg) == 0: return 0.0, 0
    k = int(np.argmax(seg)); return round(float(seg[k]), 3), int(k+max(lo, fn))
for nm, (x0, x1, zs) in {'T2c 서': (3550, 4450, range(160, 300, 20)), 'T2c 동': (4450, 4800, range(200, 300, 20))}.items():
    pk = []
    for z in zs:
        s = gs[z, x0-X0:x1-X0].astype(float)
        if water[z, x0-X0:x1-X0].mean() > 0.3: continue
        pk.append(ac_peak(s-nd.gaussian_filter1d(s, 60))[0])
    it[nm+' 행주기성'] = dict(줄별=pk, 평균=round(float(np.mean(pk)), 3) if pk else None, 최대=max(pk) if pk else None)
out['항목자리'] = it
log('항목', {k: (v.get('곧은절벽24'), v.get('같은높이띠비율'), v.get('평균')) for k, v in it.items()})
(QA/f'06-3_자동검사_{tag}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
log('끝')
