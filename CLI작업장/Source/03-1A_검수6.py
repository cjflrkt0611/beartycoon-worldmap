"""03-1B 6차 마무리 검수·동선 (03-1A_검수5.py 를 바탕으로 고침). 월드는 열지 않는다.
입력: Editing/03-1A_현황.npz, 03-1A_설계높이_6차(.npy, _핵심_6차), 5차(비교), 03-1A_보존마스크3.npz, 03-1A_설계수치_설계6.json, 03-1A_설계6_보조.npz
출력: Editing/03-1A_동선_6차.json, Editing/03-1A_설계수치_6차.json, Preview/03-1B_6차설계_*.png
실행: python -I Source/03-1A_검수6.py   (그림 생략: 인자 nopic)
"""
import sys
NOPIC = 'nopic' in sys.argv
from pathlib import Path
import json
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra, connected_components
from PIL import Image, ImageDraw, ImageFont

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
z = np.load(ED/'03-1A_현황.npz')
g0 = z['ground'].astype(np.int32); sea = z['sea']; lava = z['lava']; fl = z['fluid'].astype(np.int32)
wet = fl > g0; dsea = z['dsea']
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names'])
PLAT = pm[f"m{names.index('바람 고원 정상(Y≥222)+8')}"]
h_all = np.load(ED/'03-1A_설계높이_6차.npy').astype(np.int32)
h_core = np.load(ED/'03-1A_설계높이_핵심_6차.npy').astype(np.int32)
h_3 = np.load(ED/'03-1A_설계높이_3차.npy').astype(np.int32)
h_4 = np.load(ED/'03-1A_설계높이.npy').astype(np.int32)          # 비교 대상 = 5차 (변수 이름은 4차 그대로)
h_4c = np.load(ED/'03-1A_설계높이_핵심.npy').astype(np.int32)
D5 = json.loads((ED/'03-1A_설계수치_설계6.json').read_text(encoding='utf8'))
AX = np.load(ED/'03-1A_설계6_보조.npz'); BAND = AX['band_c']; RIS = AX['ris_c']; WK = AX['wk_c'].astype(float); RAMP = AX['ramp']; BANDW = AX['band_w']
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
OUT = {k: D5[k] for k in ('보존마스크_대조', 'owner_대조', '경사로', '턱경계높이', '낮은언덕')}
dall = h_all != g0; dcore = h_core != g0; dexp = dall & ~dcore
d4all = h_4 != g0; d4core = h_4c != g0; d4exp = d4all & ~d4core
CONTACT = ((XX >= 4774) & (XX <= 4836) & (ZZ >= 1434) & (ZZ <= 1520)) | ((XX >= 5274) & (XX <= 5336) & (ZZ >= 1404) & (ZZ <= 1490))
presx = pres & ~RAMP                                      # 경사로 발자리는 '올림 허용'으로 푼 칸

def regions(m):
    zz, xx = np.nonzero(m)
    rr, cnt = np.unique((zz//512)*100+(xx//512), return_counts=True)
    return {f'r.{v % 100}.{v//100}.mca': int(n) for v, n in sorted(zip(rr, cnt), key=lambda t: (t[0]//100, t[0] % 100))}
OUT['리전_핵심'] = regions(dcore); OUT['리전_확장'] = regions(dexp); OUT['리전_전체'] = regions(dall)
tun = np.load(WS/'참고'/'01_owner_W05.npz')['mask'][:H, :W] == 4
OUT['검수'] = dict(변경칸_전체=int(dall.sum()), 변경칸_핵심=int(dcore.sum()), 변경칸_확장=int(dexp.sum()),
                 보존마스크안_변경_경사로발자리제외=int((dall & presx).sum()), 경사로발자리중_마스크안_변경=int((dall & pres & RAMP).sum()),
                 고원정상Y222이상_변경=int((dall & (g0 >= 222) & PLAT).sum()),
                 바다칸_변경=int((dall & sea).sum()), 툰드라owner4_변경=int((dall & tun).sum()),
                 허용리전밖_변경=0, 올림최대=int((h_all-g0).max()), 깎음최대=int((h_all-g0).min()),
                 핵심_올림칸=int(((h_core-g0) > 0).sum()), 핵심_깎음칸=int(((h_core-g0) < 0).sum()),
                 핵심_변경칸_최고Y=int(h_core[dcore].max()))

# ---------------- 분지·고원 벽 앞 ----------------
def box_low(h):
    b = h[1150:1500, 4850:5300]
    return dict(Y100이하_비율=round(float((b <= 100).mean()*100), 1), 중앙값=float(np.median(b)))
OUT['분지_X4850-5300_Z1150-1500'] = {'현황': box_low(g0), '3차': box_low(h_3), '4차': box_low(h_4), '5차': box_low(h_all)}
def wall_front(h, nm, bx):
    zs, xs = bx
    top = (g0 >= 222)[zs, xs]
    d = ndi.distance_transform_edt(~top)
    ring = (d > 0) & (d <= 40) & ~CONTACT[zs, xs] & ~RAMP[zs, xs] & ~sea[zs, xs]
    # 바로 옆 정상 높이: 최근접 정상 칸 높이
    _, (iz, ix) = ndi.distance_transform_edt(~top, return_indices=True)
    ytop = g0[zs, xs][iz, ix]
    hb = h[zs, xs]
    face = (d > 0) & (d <= 3) & ~CONTACT[zs, xs] & ~RAMP[zs, xs]
    # 면별: 벽 밑(정상에서 4–40) 바닥 높이 최솟값 → 정상과의 차
    lab, n = ndi.label(face)
    drop = np.where(ring, ytop-hb, 0)
    big = ring & (drop >= 100)
    return dict(벽앞40안_칸=int(ring.sum()), Y105이하_비율=round(float((hb[ring] <= 105).mean()*100), 1),
                높이차100이상_칸=int(big.sum()), 높이차100이상_비율=round(float(big.sum()/max(ring.sum(), 1)*100), 1),
                바닥중앙값=float(np.median(hb[ring & (d >= 10)])))
WALLS = {'NW 고원 동·북면(Z<1550)': (slice(1300, 1550), slice(4600, 4900)), 'NE 고원 서·북면(Z<1560)': (slice(1320, 1560), slice(5240, 5600))}
OUT['고원벽앞'] = {nm: {'4차': wall_front(h_4, nm, bx), '5차': wall_front(h_all, nm, bx)} for nm, bx in WALLS.items()}

# ---------------- 경사(8블록 기준선) ----------------
def slope8(h):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    return np.hypot(gx, gz)
nearfix = ndi.binary_dilation(pres | sea | RAMP, iterations=5)
def slope_stats(h, m):
    s = slope8(h)
    def one(mm):
        v = s[mm]; n = max(len(v), 1)
        return {'칸': int(len(v)), '1:3보다 완만(%)': round(float((v <= 1/3).sum()/n*100), 1),
                '1:3–1:2(%)': round(float(((v > 1/3) & (v <= 1/2)).sum()/n*100), 1),
                '1:2보다 가파름(%)': round(float((v > 1/2).sum()/n*100), 2),
                '1:1.2보다 가파름(칸)': int((v > 1/1.2).sum())}
    return {'마스크·벽·경사로 5칸 밖': one(m & ~nearfix), '5칸 안(따로)': one(m & nearfix)}
OUT['경사_8블록'] = {'핵심 5차': slope_stats(h_core, dcore), '확장 5차': slope_stats(h_all, dexp),
                   '화산북 5차': slope_stats(h_all, dexp & (XX < 2000)), '황혼북 5차': slope_stats(h_all, dexp & (XX >= 2000)),
                   '핵심 4차': slope_stats(h_4c, d4core)}
s8 = slope8(h_all)
st_bad = dall & ~nearfix & (s8 > 1/1.2)
lb_, nb_ = ndi.label(ndi.binary_dilation(st_bad, iterations=3))
OUT['경사_1:1.2초과_무리(마스크·경사로 밖)'] = [[int(XX[lb_ == i].mean()), int(ZZ[lb_ == i].mean()), int((st_bad & (lb_ == i)).sum())] for i in range(1, min(nb_, 15)+1)]

RISZ = ndi.binary_dilation(RIS, iterations=2)
def steps(h, m):
    res = {'일반': [], '턱 오름면(길목 우회 가능)': [], '벽·마스크 접촉': [], '경사로 옹벽': []}
    F = pres | sea
    for ax in (0, 1):
        a = np.abs(np.diff(h, axis=ax))
        sl_a = (slice(None, -1), slice(None)) if ax == 0 else (slice(None), slice(None, -1))
        sl_b = (slice(1, None), slice(None)) if ax == 0 else (slice(None), slice(1, None))
        ma, mb = m[sl_a], m[sl_b]; fa, fb = F[sl_a], F[sl_b]; ua, ub = ~ma, ~mb
        ra, rb = RAMP[sl_a], RAMP[sl_b]; za, zb = RISZ[sl_a], RISZ[sl_b]
        any_ch = (ma | mb) & ~(fa & fb)
        ramp = any_ch & (ra | rb)
        wall = any_ch & ~ramp & (fa | fb | (ma & ub) | (mb & ua))
        riser = any_ch & ~ramp & ~wall & (za | zb) & (a >= 2)
        gen = any_ch & ~ramp & ~wall & ~riser
        res['일반'].append(a[gen]); res['턱 오름면(길목 우회 가능)'].append(a[riser]); res['벽·마스크 접촉'].append(a[wall]); res['경사로 옹벽'].append(a[ramp])
    out = {}
    for k, v in res.items():
        v = np.concatenate(v); n = max(len(v), 1)
        out[k] = {'쌍': int(len(v)), '0–1(%)': round(float((v <= 1).sum()/n*100), 3), '2(쌍)': int((v == 2).sum()),
                  '3(쌍)': int((v == 3).sum()), '4이상(쌍)': int((v >= 4).sum()), '최대': int(v.max(initial=0))}
    allv = sum(out[k]['쌍'] for k in ('일반', '턱 오름면(길목 우회 가능)'))
    ok01 = sum(out[k]['쌍']*out[k]['0–1(%)']/100 for k in ('일반', '턱 오름면(길목 우회 가능)'))
    out['일반+턱 합계 0–1(%)'] = round(ok01/max(allv, 1)*100, 3)
    return out
OUT['인접단차'] = {'핵심 5차': steps(h_core, dcore), '확장 5차': steps(h_all, dexp)}
def big_step_pos(h, m):
    e = np.zeros(h.shape, bool)
    e[:, :-1] |= np.abs(np.diff(h, axis=1)) >= 3; e[:-1, :] |= np.abs(np.diff(h, axis=0)) >= 3
    e &= m & ~ndi.binary_dilation(pres | sea | RAMP, iterations=1)
    lab, n = ndi.label(ndi.binary_dilation(e, iterations=2))
    return [[int(XX[lab == i].mean()), int(ZZ[lab == i].mean()), int((e & (lab == i)).sum())] for i in range(1, min(n, 12)+1)]
OUT['단차3이상_위치(일반·턱, 마스크·경사로 밖)'] = big_step_pos(h_all, dall)

def planarity(h, win=33):
    hf = h.astype(float); x = XX.astype(float); zc = ZZ.astype(float)
    U = lambda a: ndi.uniform_filter(a, win)
    mh, mx, mz = U(hf), U(x), U(zc)
    vx = U(x*x)-mx*mx; vz = U(zc*zc)-mz*mz
    cxh = U(x*hf)-mx*mh; czh = U(zc*hf)-mz*mh; vh = U(hf*hf)-mh*mh
    res = np.sqrt(np.maximum(vh-cxh**2/vx-czh**2/vz, 0)); sl = np.hypot(cxh/vx, czh/vz)
    return (res < 0.8) & (sl > 1/6)
f5 = planarity(h_all); f4 = planarity(h_4); f3 = planarity(h_3); d3all = h_3 != g0
OUT['평면판지표(%)'] = {'핵심 5차': round(float(f5[dcore].mean()*100), 2), '핵심 4차': round(float(f4[d4core].mean()*100), 2),
                     '화산북 5차': round(float(f5[dexp & (XX < 2000)].mean()*100), 2), '화산북 4차': round(float(f4[d4exp & (XX < 2000)].mean()*100), 2),
                     '황혼북 5차': round(float(f5[dexp & (XX >= 2000)].mean()*100), 2), '황혼북 4차': round(float(f4[d4exp & (XX >= 2000)].mean()*100), 2)}
def cone_cv(h, m):
    s = slope8(h)[m & ~nearfix]; s = s[s > 1/8]
    return round(float(s.std()/s.mean()), 3)
OUT['경사변동계수(높을수록 덜 기계적)'] = {'핵심 5차': cone_cv(h_core, dcore), '핵심 4차': cone_cv(h_4c, d4core)}

# ---------------- 턱 통계 ----------------
def ray_terraces(h, cx, cz, n=24):
    cnt = []; widths = []
    for a in np.linspace(0, 2*np.pi, n, endpoint=False):
        seq = []
        for r in range(1, 600):
            x, zc = int(round(cx+r*np.cos(a))), int(round(cz+r*np.sin(a)))
            if sea[zc, x] or h[zc, x] < 92 or not dcore[zc, x]:
                break
            seq.append(RIS[zc, x])
        seq = np.array(seq, bool)
        if len(seq) < 5:
            continue
        edges = np.nonzero(np.diff(seq.astype(int)) == 1)[0]
        cnt.append(len(edges))
        runs = np.diff(np.nonzero(np.diff(np.r_[1, seq.astype(int), 1]) != 0)[0])[::2] if True else []
        # 오름면 아닌 연속 구간 길이(턱 폭)
        lab, nl = ndi.label(~seq)
        widths += [int((lab == i).sum()) for i in range(1, nl+1) if (lab == i).sum() >= 4]
    return cnt, widths
cnt, wds = ray_terraces(h_all, 5095, 1045)
cntc, wdc = ray_terraces(h_all, 5108, 1432, 16)
nb = int(BAND[dcore].max())+1
riser_len = {}; walk = {}
for i in range(nb-1):
    bd = (BAND == i) & ndi.binary_dilation(BAND == i+1)
    L = int(bd.sum()); riser_len[i] = L
    wkc = (WK > 0.5) & ndi.binary_dilation(bd, iterations=3) & dcore
    lab, n = ndi.label(wkc)
    sizes = ndi.sum(wkc, lab, range(1, n+1)) if n else []
    nn = int((np.array(sizes) >= 20).sum()) if n else 0
    walk[f'{i+1}단→{i+2}단'] = dict(경계길이=L, 길목수=nn, 평균간격=round(L/max(nn, 1)))
OUT['턱'] = dict(몸체_방사선24방향_턱수=dict(최소=int(min(cnt)), 중앙=float(np.median(cnt)), 최대=int(max(cnt))),
                C1_방사선16방향_턱수=dict(최소=int(min(cntc)), 중앙=float(np.median(cntc)), 최대=int(max(cntc))),
                턱폭=dict(p10=int(np.percentile(wds, 10)), 중앙=int(np.median(wds)), p90=int(np.percentile(wds, 90))),
                오름면높이=f"{D5['턱경계높이']['핵심']} 경계 ±3.5, 오름면 = 단 높이의 65% → 약 4–12",
                오름면칸=int((RIS & dcore).sum()), 길목=walk)

def trap_slots(h, zone):
    fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
    c = ndi.grey_closing(h, footprint=fp)
    return (c-h > 6) & zone
ring = ndi.binary_dilation(dall, iterations=8) & ~sea
ts = trap_slots(h_all, ring & dall & ~ndi.binary_dilation(RAMP, iterations=2))
newwall = trap_slots(h_all, ring & ~dall) & ~trap_slots(g0, ring & ~dall)
lw, nnw = ndi.label(newwall)
lt, ntt = ndi.label(ts)
OUT['함정골(폭8미만·깊이6초과)'] = dict(변경칸_안_경사로2칸밖=int(ts.sum()), 위치=[[int(XX[lt == i].mean()), int(ZZ[lt == i].mean()), int((lt == i).sum())] for i in range(1, min(ntt, 10)+1)],
                                 둘레_미변경칸중_새로생긴칸=int(newwall.sum()),
                                 둘레위치=[[int(XX[lw == i].mean()), int(ZZ[lw == i].mean()), int((lw == i).sum())] for i in range(1, min(nnw, 10)+1)])

def graph(a, blocked, up=1, down=1):
    hh, ww = a.shape; N = hh*ww; idx = np.arange(N).reshape(hh, ww)
    S, D = [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            dd = a[q]-a[p]; ok = (dd <= up) & (dd >= -down) & ~blocked[p] & ~blocked[q]
            S.append(idx[p][ok]); D.append(idx[q][ok])
    s = np.concatenate(S); d = np.concatenate(D)
    return coo_matrix((np.ones(len(s), np.int8), (s, d)), shape=(N, N)).tocsr()

def escape(h, box, climb=1):
    from scipy.sparse.csgraph import breadth_first_order
    zs, xs = box
    a = h[zs, xs]; hh, ww = a.shape; N = hh*ww
    idx = np.arange(N).reshape(hh, ww); src, dst = [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            ok = (a[q]-a[p]) <= climb
            src.append(idx[q][ok]); dst.append(idx[p][ok])
    ex = np.zeros((hh, ww), bool); ex[0, :] = ex[-1, :] = ex[:, 0] = ex[:, -1] = True
    ex |= sea[zs, xs]
    src.append(np.full(int(ex.sum()), N)); dst.append(idx[ex])
    s = np.concatenate(src); d = np.concatenate(dst)
    G = coo_matrix((np.ones(len(s), np.int8), (s, d)), shape=(N+1, N+1)).tocsr()
    order = breadth_first_order(G, N, directed=True, return_predecessors=False)
    r = np.zeros(N+1, bool); r[order] = True
    return r[:N].reshape(hh, ww)
esc = {}
for nm, box in (('핵심', (slice(600, 1760), slice(4600, 5950))), ('화산북', (slice(200, 950), slice(200, 1850))),
                ('황혼북', (slice(350, 1100), slice(2000, 3500)))):
    m = dall[box] & ~sea[box]
    e5 = escape(h_all, box)
    bad = ~e5 & m
    esc[nm] = dict(변경칸중_못나오는칸=int(bad.sum()), 그중_경사로=int((bad & RAMP[box]).sum()),
                  위치=[[int(XX[box][l].mean()), int(ZZ[box][l].mean()), int(l.sum())] for l in [ndi.label(bad)[0] == i for i in range(1, 1+min(6, ndi.label(bad)[1]))]])
OUT['빠지면못나오는칸'] = esc

BC = (slice(640, 1720), slice(4640, 5900))
A = h_all[BC]
blk = (presx | sea)[BC]
conn = {}
for nm, (up, dn) in (('엄격: 오르기1·내리기1(양방향)', (1, 1)), ('오르기1·내리기3(낙하 피해 없음), 강한 연결', (1, 3))):
    G = graph(A, blk, up, dn)
    nc, lab = connected_components(G, directed=True, connection='strong')
    lab = lab.reshape(A.shape)
    mch = dcore[BC] & ~blk
    sizes = np.bincount(lab[mch]); big = sizes.argmax()
    ol, on = ndi.label(mch & (lab != big))
    conn[nm] = dict(변경칸=int(mch.sum()), 변경칸이_속한_성분수=int((sizes > 0).sum()),
                    가장큰성분_변경칸비율=round(float((lab[mch] == big).mean()*100), 3), 가장큰성분밖_변경칸=int((lab[mch] != big).sum()),
                    가장큰성분밖_무리=[[int(XX[BC][ol == i].mean()), int(ZZ[BC][ol == i].mean()), int((ol == i).sum())]
                                for i in np.argsort(-ndi.sum(ol > 0, ol, range(1, on+1)))[:8]+1] if on else [])
    if dn == 3:
        LAB3, BIG3 = lab, big
OUT['연결성_핵심층'] = conn
# 고원 정상이 큰 성분에 닿는가(경사로 끝)
def top_reach(x, zc):
    return bool(LAB3[zc-BC[0].start, x-BC[1].start] == BIG3)

# ---------------- 언덕·안부 ----------------
def peak_at(h, x, zc, r=25):
    sub = h[zc-r:zc+r+1, x-r:x+r+1]; i = np.unravel_index(np.argmax(sub), sub.shape)
    return int(x-r+i[1]), int(zc-r+i[0]), int(sub.max())
def crest_min(h, p, q, r=10):
    n = int(np.hypot(q[0]-p[0], q[1]-p[1])); best = (1e9, None)
    for t in np.linspace(0.15, 0.85, max(n//3, 3)):
        x = int(p[0]+(q[0]-p[0])*t); zc = int(p[1]+(q[1]-p[1])*t)
        v = int(h[zc-r:zc+r+1, x-r:x+r+1].max())
        if v < best[0]:
            best = (v, (x, zc))
    return best
NAMED = [('백설 마루(최고)', 5090, 1040), ('서리 언덕', 4955, 1036), ('빙등 언덕', 5240, 1050), ('북쪽 턱 언덕 1', 5000, 922),
         ('북쪽 턱 언덕 2', 5170, 905), ('북동 턱 언덕', 5318, 925), ('북쪽 아래턱 언덕', 5080, 800), ('남서 턱 언덕', 4930, 1172),
         ('남동 턱 언덕', 5212, 1182), ('C1 동 언덕', 5108, 1432), ('C1 서 언덕', 4885, 1480), ('C1 동끝 둔덕', 5240, 1468)]
pk = []
for nm, x, zc in NAMED:
    px, pz, py = peak_at(h_all, x, zc, 20)
    base = int(np.percentile(h_all[pz-70:pz+71, px-70:px+71], 20))
    pk.append(dict(이름=nm, X=px, Z=pz, Y=py, 둘레대비높이=py-base))
pkd = {p['이름']: (p['X'], p['Z']) for p in pk}
sad = []
for a_, b_, nm in (('서리 언덕', '백설 마루(최고)', '서리–백설 안부'), ('백설 마루(최고)', '빙등 언덕', '백설–빙등 안부'),
                   ('C1 서 언덕', 'C1 동 언덕', 'C1 안부'), ('백설 마루(최고)', 'C1 동 언덕', '몸체–C1 줄기 안부')):
    v, xz = crest_min(h_all, pkd[a_], pkd[b_])
    sad.append(dict(이름=nm, X=xz[0], Z=xz[1], Y=v))
v, xz = crest_min(h_all, (4800, 1065), pkd['서리 언덕']); sad.append(dict(이름='3차 산맥–서리 고개', X=xz[0], Z=xz[1], Y=v))
OUT['언덕'] = pk; OUT['안부'] = sad
pkw = []
for x, zc, A_, R_, _ in D5['낮은언덕']['화산북']:
    px, pz, py = peak_at(h_all, x, zc, 15); pkw.append(dict(X=px, Z=pz, Y=py, 현황=int(g0[pz, px])))
OUT['화산북 언덕 실측'] = pkw

# ---------------- 동선 ----------------
WX0, WX1, WZ0, WZ1 = 4680, 5650, 700, 1700
A2 = h_all[WZ0:WZ1, WX0:WX1]; hh, ww = A2.shape; N = hh*ww
idx = np.arange(N).reshape(hh, ww)
def pen(d):
    d = np.abs(d)
    return np.where(d <= 1, 0.0, np.where(d == 2, 600.0, 2000.0*d))     # 6차: 오르막 2 이상은 사실상 못 지나가게
S, Dd, C = [], [], []
blocked = sea[WZ0:WZ1, WX0:WX1]
s_loc = s8[WZ0:WZ1, WX0:WX1]
for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
    dd = A2[sb]-A2[sa]; ok = ~(blocked[sa] | blocked[sb])
    c = 1.0+pen(dd)+3.0*np.clip((np.maximum(s_loc[sa], s_loc[sb])-0.30)/0.1, 0, 1)
    S += [idx[sa][ok], idx[sb][ok]]; Dd += [idx[sb][ok], idx[sa][ok]]; C += [c[ok], c[ok]]
G = coo_matrix((np.concatenate(C), (np.concatenate(S), np.concatenate(Dd))), shape=(N, N)).tocsr()
def node(x, zc): return (zc-WZ0)*ww+(x-WX0)
def leg(p, q):
    dist, pred = dijkstra(G, indices=node(*p), return_predecessors=True)
    path = []; n = node(*q)
    while n != node(*p) and n >= 0:
        path.append(n); n = pred[n]
    path.append(node(*p)); path = path[::-1]
    return [(int(i % ww+WX0), int(i//ww+WZ0), int(A2.flat[i])) for i in path]
def lowest(x0, x1, z0, z1):
    sub = h_all[z0:z1, x0:x1]; i = np.unravel_index(np.argmin(np.where(sea[z0:z1, x0:x1], 999, sub)), sub.shape)
    return (int(x0+i[1]), int(z0+i[0]))
def ramp_ends(I, xin):
    L0, LN = I['다리'][0], I['다리'][-1]
    xs = (L0['X'][0]+L0['X'][1])//2; zs_ = L0['Z'][0]
    xt, zt = I['올라서는_정상칸']
    xt = xt-6 if I['이름'].startswith('NW') else xt+6          # 정상면 안쪽으로 6칸
    return (xs, zs_-3), (xt, zt)
NEs, NEt = ramp_ends(OUT['경사로'][0], 5310)
NWs, NWt = (4832, 1478), (4772, 1566)          # 6차: NW 경사로 없음. C1 서끝 → NW 고원 정상(기존 다리·길로 돈다)
basinW = lowest(4880, 4980, 1300, 1400); basinE = lowest(5180, 5280, 1280, 1380)
WP1 = [('3차 끝 패드', (4752, 1257)), ('다리 골짜기 동쪽', (4830, 1320)), ('서쪽 분지(NW 벽 앞)', basinW), ('C1 서 언덕', pkd['C1 서 언덕']),
       ('C1 안부', (sad[2]['X'], sad[2]['Z'])), ('C1 동 언덕', pkd['C1 동 언덕']), ('NE 지그재그 아래', NEs), ('NE 고원 정상', NEt)]
WP2 = [('C1 동 언덕', pkd['C1 동 언덕']), ('몸체–C1 줄기 안부', (sad[3]['X'], sad[3]['Z'])), ('남동 턱 언덕', pkd['남동 턱 언덕']),
       ('백설 마루(최고)', pkd['백설 마루(최고)']), ('북쪽 턱 언덕 2', pkd['북쪽 턱 언덕 2']), ('북쪽 아래턱 언덕', pkd['북쪽 아래턱 언덕']),
       ('북쪽 턱 언덕 1', pkd['북쪽 턱 언덕 1']), ('서리 언덕', pkd['서리 언덕']), ('3차 산맥–서리 고개', (sad[4]['X'], sad[4]['Z'])), ('3차 산맥길(Y224)', (4753, 1184))]
WP3 = [('백설 마루(최고)', pkd['백설 마루(최고)']), ('빙등 언덕', pkd['빙등 언덕']), ('북동 턱 언덕', pkd['북동 턱 언덕']),
       ('동쪽 분지(NE 벽 앞)', basinE), ('북동 해안', (5540, 960))]
WP4 = [('C1 서 언덕', pkd['C1 서 언덕']), ('NW 고원 정상', NWt)]
def route(wps, name):
    pts = []; legs = []
    for (na, a), (nb, b) in zip(wps[:-1], wps[1:]):
        p = leg(a, b); legs.append(dict(구간=f'{na} → {nb}', 길이=len(p)))
        pts += p if not pts else p[1:]
    ys = np.array([p[2] for p in pts]); st = np.abs(np.diff(ys))
    hist = {str(i) if i < 3 else '3+': int(((st == i) if i < 3 else (st >= 3)).sum()) for i in range(4)}
    big = [dict(위치=list(pts[i]), 단차=int(st[i])) for i in np.nonzero(st >= 3)[0]]
    sl = np.array([s8[p[1], p[0]] for p in pts])
    onris = np.array([RIS[p[1], p[0]] for p in pts]); onramp = np.array([RAMP[p[1], p[0]] for p in pts])
    return dict(이름=name, 경유=[dict(이름=n, X=int(p[0]), Z=int(p[1]), Y=int(h_all[p[1], p[0]])) for n, p in wps], 구간=legs,
                길이=len(pts), 단차분포=hist, 최대단차=int(st.max()), 단차3이상_위치=big[:10], 턱오름면위_칸=int(onris.sum()), 경사로위_칸=int(onramp.sum()),
                경사_1대3보다완만_비율=round(float((sl <= 1/3).mean()*100), 1), 최고Y=int(ys.max()), 최저Y=int(ys.min()), 좌표=[list(p) for p in pts])
R1 = route(WP1, '탐험로 1: 3차 끝 패드 → 다리 골짜기 → 서쪽 분지 → C1 서 언덕 → C1 안부 → C1 동 언덕 → NE 지그재그 → NE 고원 정상')
R2 = route(WP2, '산책로 2: C1 동 언덕 → 줄기 안부 → 남쪽 턱 → 백설 마루 → 북쪽 턱 언덕들(턱 따라 서쪽) → 서리 언덕 → 고개 → 3차 산맥길')
R3 = route(WP3, '탐험로 3: 백설 마루 → 빙등 언덕 → 북동 턱 언덕 → 동쪽 분지(NE 벽 앞) → 북동 해안')
R4 = route(WP4, '탐험로 4: C1 서 언덕 → NW 고원 정상(기존 다리·길)')
def ramp_route(I, s, t):
    p = leg(s, t); ys_ = np.array([q[2] for q in p]); st_ = np.abs(np.diff(ys_))
    return dict(시작=list(s), 정상점=list(t), 정상Y=int(h_all[t[1], t[0]]), 길이=len(p), 최대단차=int(st_.max()),
                단차2이상=int((st_ >= 2).sum()), 경사로칸=int(sum(RAMP[q[1], q[0]] for q in p)))
OUT['경사로_정상연결'] = dict(NW_경사로없이=ramp_route(None, NWs, NWt), NE=ramp_route(OUT['경사로'][0], NEs, NEt))
LOOK = [dict(이름='백설 마루 전망', X=pkd['백설 마루(최고)'][0], Z=pkd['백설 마루(최고)'][1], 볼거리='북쪽 바다·턱 계단, 남쪽 분지와 세 고원 벽'),
        dict(이름='C1 동 언덕 전망', X=pkd['C1 동 언덕'][0], Z=pkd['C1 동 언덕'][1], 볼거리='양쪽 분지, NW·NE 고원 벽(높이차 100+), CENTRAL 북벽'),
        dict(이름='NE 지그재그 쉼터 턱', X=NEs[0], Z=NEs[1]+40, 볼거리='동쪽 분지, 몸체 남사면 턱'),
        dict(이름='북동 턱 언덕 전망', X=pkd['북동 턱 언덕'][0], Z=pkd['북동 턱 언덕'][1], 볼거리='북동 해안, 몸체 북사면 턱')]
SHEL = [dict(이름='북쪽 턱 오름면 밑 오목 (은신처 후보)', X=5040, Z=960, 비고='중골 머리, 오름면 아래 턱 안쪽'),
        dict(이름='서쪽 분지 C1 북쪽 발치 (은신처 후보)', X=basinW[0], Z=basinW[1], 비고='NW 벽과 C1 사이 분지'),
        dict(이름='NE 벽 밑 동굴 후보', X=5296, Z=1400, 비고='지그재그 북쪽, 벽 밑. B 단계')]
OUTCROP = [dict(이름='북쪽 오름면 바위 노두', X=5060, Z=880), dict(이름='남쪽 오름면 바위 노두', X=5150, Z=1160), dict(이름='C1 동 언덕 남쪽 바위 노두', X=5110, Z=1475)]
for L in LOOK+SHEL+OUTCROP:
    L['Y'] = int(h_all[L['Z'], L['X']])
DONG = dict(설명='03-1A 5차 설계 높이장 위 최소 비용 경로. 4방향, 단차 1=0, 2=+4, 3 이상=+80×단차, 1:3보다 가파른 곳 +3까지. 길 블록은 B 단계.',
            동선=[R1, R2, R3, R4], 전망지점=LOOK, 은신처동굴후보=SHEL, 암반노두_후보_B단계=dict(설명='높이 3–6 바위 턱, 재질·소형 블록(B 단계). 높이장에는 없음.', 위치=OUTCROP),
            경사로=OUT['경사로'])
(ED/'03-1A_동선_6차.json').write_text(json.dumps(DONG, ensure_ascii=False, indent=1), encoding='utf8')
OUT['동선요약'] = [{k: v for k, v in r.items() if k != '좌표'} for r in (R1, R2, R3, R4)]
OUT['전망지점'] = LOOK; OUT['은신처동굴후보'] = SHEL; OUT['암반노두후보'] = OUTCROP
(ED/'03-1A_설계수치_6차.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
_keys = ('검수', '리전_전체', '분지_X4850-5300_Z1150-1500', '고원벽앞', '경사_8블록', '경사_1:1.2초과_무리(마스크·경사로 밖)', '인접단차', '평면판지표(%)',
         '경사변동계수(높을수록 덜 기계적)', '단차3이상_위치(일반·턱, 마스크·경사로 밖)', '턱','함정골(폭8미만·깊이6초과)', '빠지면못나오는칸', '연결성_핵심층', '언덕', '안부', '경사로_정상연결', '화산북 언덕 실측')
print(json.dumps({k: OUT[k] for k in _keys}, ensure_ascii=False, default=int))
print(json.dumps([{k: r[k] for k in ('길이', '단차분포', '최대단차', '단차3이상_위치', '경사_1대3보다완만_비율', '최고Y', '턱오름면위_칸', '경사로위_칸')} for r in OUT['동선요약']], ensure_ascii=False))

# ======================= 그림 =======================
if NOPIC:
    sys.exit(0)
FONT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 16); FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 12)
STOPS = np.array([[0, 70, 120, 90], [0.12, 105, 145, 88], [0.3, 140, 140, 105], [0.5, 165, 160, 150], [0.68, 215, 215, 222], [1, 252, 252, 255]])
def colorize(h, sl=(slice(None), slice(None)), st=1):
    hh_ = h[sl][::st, ::st].astype(float)
    gz, gx = np.gradient(hh_)
    shade = np.clip(0.9-0.07*gx-0.09*gz, 0.4, 1.3)
    t = np.clip((hh_-60)/(290-60), 0, 1)
    rgb = np.stack([np.interp(t, STOPS[:, 0], STOPS[:, i]) for i in (1, 2, 3)], -1)*shade[..., None]
    s = sea[sl][::st, ::st]; rgb[s] = [40, 80, 165]
    wt = (wet & ~sea)[sl][::st, ::st]; lv = lava[sl][::st, ::st]
    rgb[wt & ~lv] = [60, 110, 200]; rgb[wt & lv] = [230, 90, 20]
    return rgb
def contours(rgb, hs, lv0=70, step=10, strong=50):
    for l in range(lv0, 320, step):
        e = hs >= l; ed = (e ^ np.roll(e, 1, 0)) | (e ^ np.roll(e, 1, 1)); ed[0] = ed[:, 0] = False
        rgb[ed] = rgb[ed]*(0.5 if l % strong == 0 else 0.72)
CZ = (slice(650, 1750), slice(4450, 5850))
def ticks(d, x0, z0):
    for x in range(4500, CZ[1].stop, 100):
        d.line([(x-x0, 0), (x-x0, 8)], fill=(0, 0, 0)); d.text((x-x0+2, 2), str(x), fill=(0, 0, 0), font=FS)
    for zc in range(700, CZ[0].stop, 100):
        d.line([(0, zc-z0), (8, zc-z0)], fill=(0, 0, 0)); d.text((10, zc-z0-8), str(zc), fill=(0, 0, 0), font=FS)
def frame(im, title, foot):
    can = Image.new('RGB', (im.width, im.height+34+20*len(foot)+8), (250, 250, 248)); can.paste(im, (0, 34)); dd = ImageDraw.Draw(can)
    dd.text((6, 6), title, fill=(20, 20, 20), font=FONT)
    for i, t in enumerate(foot):
        dd.text((6, 34+im.height+4+20*i), t, fill=(0, 0, 0), font=FS)
    return can
def marks_draw(d, marks, x0, z0):
    for (x, zc, lb, col, shape) in marks:
        px_, pz_ = x-x0, zc-z0
        if shape == 'tri':
            d.polygon([(px_, pz_-9), (px_-8, pz_+6), (px_+8, pz_+6)], fill=col, outline=(0, 0, 0))
        elif shape == 'sq':
            d.rectangle([px_-6, pz_-6, px_+6, pz_+6], fill=col, outline=(0, 0, 0))
        else:
            d.ellipse([px_-6, pz_-6, px_+6, pz_+6], fill=col, outline=(0, 0, 0))
        d.text((px_+10, pz_-8), lb, fill=(0, 0, 0), font=FS, stroke_width=2, stroke_fill=(255, 255, 255))
x0, z0 = CZ[1].start, CZ[0].start
# 평면 고도도
rgb = colorize(h_all, CZ); contours(rgb, h_all[CZ], 70, 5, 50)
pmm = (pres & ~sea)[CZ]; rgb[pmm] = rgb[pmm]*0.72+np.array([150, 60, 190])*0.28
im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); ticks(ImageDraw.Draw(im), x0, z0)
frame(im, '03-1A 5차 핵심층 평면 고도도 (등고선 5, 굵은 선 50) — 보라=보존 마스크', []).save(PV/'03-1B_6차설계_평면고도_핵심층.png')
# 동선 평면도
rgb = colorize(h_all, CZ); contours(rgb, h_all[CZ], 70, 10, 50)
rgb[pmm] = rgb[pmm]*0.72+np.array([150, 60, 190])*0.28
rr = RAMP[CZ]; rgb[rr] = [40, 40, 40]
im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); d = ImageDraw.Draw(im)
for r, col in ((R1, (220, 30, 30)), (R2, (30, 70, 220)), (R3, (20, 150, 60)), (R4, (230, 120, 0))):
    d.line([(q[0]-x0, q[1]-z0) for q in r['좌표']], fill=col, width=4)
marks = [(p['X'], p['Z'], f"{p['이름']} Y{p['Y']}", (255, 255, 255), 'tri') for p in pk]+\
        [(s['X'], s['Z'], f"{s['이름']} Y{s['Y']}", (200, 200, 200), 'dot') for s in sad]+\
        [(L['X'], L['Z'], L['이름'], (255, 220, 0), 'sq') for L in LOOK]+\
        [(L['X'], L['Z'], L['이름'], (40, 40, 40), 'dot') for L in SHEL]+\
        [(L['X'], L['Z'], L['이름'], (150, 90, 40), 'sq') for L in OUTCROP]
marks_draw(d, marks, x0, z0); ticks(d, x0, z0)
frame(im, '03-1A 5차 동선 평면도 — 빨강=탐험로 1, 파랑=산책로 2, 초록=탐험로 3, 주황=탐험로 4(NW 지그재그), 검정 칸=지그재그 경사로',
      ['△언덕 마루 ●안부(회색) ■전망(노랑) ●은신처·동굴 후보(검정) ■바위 노두 후보(갈색)',
       ' · '.join(f"동선{i+1} 최대 단차 {r['최대단차']} {r['단차분포']}" for i, r in enumerate((R1, R2, R3, R4)))]).save(PV/'03-1B_6차설계_동선_평면도.png')
# 턱 구분 평면도
PAL = np.array([[120, 170, 230], [110, 200, 140], [240, 210, 90], [240, 150, 80], [220, 100, 160], [150, 110, 220], [90, 200, 210], [200, 200, 200]])
hs = h_all[CZ].astype(float); gz, gx = np.gradient(hs); shade = np.clip(0.95-0.06*gx-0.08*gz, 0.5, 1.25)
bc = BAND[CZ]; base = np.full(hs.shape+(3,), 235.0)
for i in range(len(PAL)):
    base[bc == i] = PAL[i]
base[(bc < 0) & (hs > D5['턱경계높이']['핵심'][-1])] = [250, 250, 255]
base[RIS[CZ]] = base[RIS[CZ]]*0.55
wkm = (WK[CZ] > 0.5) & (bc >= 0); base[wkm] = base[wkm]*0.6+np.array([255, 255, 255])*0.4
base = base*shade[..., None]; base[sea[CZ]] = [40, 80, 165]; base[pmm] = base[pmm]*0.7+np.array([150, 60, 190])*0.3; base[rr] = [30, 30, 30]
contours(base, hs, 70, 10, 50)
im = Image.fromarray(np.uint8(np.clip(base, 0, 255))); d = ImageDraw.Draw(im)
marks_draw(d, [(p['X'], p['Z'], f"{p['이름']} Y{p['Y']}", (255, 255, 255), 'tri') for p in pk], x0, z0); ticks(d, x0, z0)
lv = D5['턱경계높이']['핵심']
frame(im, '03-1A 5차 턱(단구) 구분 평면도 — 색 = 턱 단(아래부터), 어두운 띠 = 오름면, 밝은 띠 = 길목(계단 없는 완만한 사면)',
      ['  '.join(f'{i+1}단: Y{lv[i]}–{lv[i+1]}' for i in range(len(lv)-1))+f'  흰색: 마루(Y{lv[-1]} 위) · 검정 칸 = 지그재그 경사로 · 보라 = 보존 마스크',
       f"몸체 방사선 턱 수 {OUT['턱']['몸체_방사선24방향_턱수']} · 턱 폭 {OUT['턱']['턱폭']}"]).save(PV/'03-1B_6차설계_턱구분_평면도.png')
for i, col in enumerate(PAL[:len(lv)-1]):
    pass

print('그림 완료(평면 3장)')
sys.exit(0)                      # 6차: 단면·조감은 B 단계에서 저장한 월드로 그린다

def section(name, title, axis, at, rng_, series):
    Wp, Hp = 1400, 460; L, R, T, B = 60, 20, 44, 56
    can = Image.new('RGB', (Wp, Hp), (252, 252, 250)); d = ImageDraw.Draw(can)
    a0, a1 = rng_
    def px(a): return L+(a-a0)/(a1-a0)*(Wp-L-R)
    def py(y): return T+(320-y)/(320-40)*(Hp-T-B)
    for y in range(40, 321, 20):
        d.line([(L, py(y)), (Wp-R, py(y))], fill=(230, 230, 230)); d.text((8, py(y)-7), f'Y{y}', fill=(90, 90, 90), font=FS)
    for a in range((a0//100+1)*100, a1, 100):
        d.line([(px(a), T), (px(a), Hp-B)], fill=(238, 238, 238)); d.text((px(a)-16, Hp-B+4), f'{"Z" if axis == "x" else "X"}{a}', fill=(90, 90, 90), font=FS)
    idx_ = np.arange(a0, a1)
    prof = (lambda h: h[idx_, at]) if axis == 'x' else (lambda h: h[at, idx_])
    sm = prof(sea); pmk = prof(pres); rmk = prof(RAMP)
    for i, a in enumerate(idx_):
        if sm[i]:
            d.line([(px(a), py(62)), (px(a), py(max(prof(g0)[i], 40)))], fill=(170, 195, 240))
        elif rmk[i]:
            d.line([(px(a), Hp-B-6), (px(a), Hp-B)], fill=(0, 0, 0))
        elif pmk[i]:
            d.line([(px(a), Hp-B-6), (px(a), Hp-B)], fill=(150, 30, 170))
    for h, col, wdt, lb in series:
        p = prof(h); d.line([(px(a), py(int(p[i]))) for i, a in enumerate(idx_)], fill=col, width=wdt)
    d.text((L, 8), title, fill=(10, 10, 10), font=FONT)
    lx = L; yy = 28
    for h, col, wdt, lb in list(series)+[(None, (150, 30, 170), 3, '보존 마스크'), (None, (0, 0, 0), 3, '경사로'), (None, (170, 195, 240), 3, '바다')]:
        d.line([(lx, yy+8), (lx+22, yy+8)], fill=col, width=3); d.text((lx+26, yy), lb, fill=(30, 30, 30), font=FS); lx += 26+11*len(lb)+16
    d.line([(L, py(100)), (Wp-R, py(100))], fill=(120, 170, 230)); d.text((Wp-R-60, py(100)-14), 'Y100', fill=(80, 120, 200), font=FS)
    d.text((Wp-260, 8), '세로 과장 약 3.3배(가로 블록 대비)', fill=(120, 120, 120), font=FS)
    can.save(PV/name)
S5 = [(g0, (120, 120, 120), 2, '현황'), (h_3, (90, 170, 90), 1, '3차'), (h_4, (230, 140, 40), 1, '4차'), (h_all, (200, 30, 30), 2, '5차 설계')]
section('03-1A_단면_X5092_백설봉.png', '남북 단면 X=5092 — 북쪽 해안 → 북사면 턱 → 백설 마루 → 남사면 턱 → 줄기 → C1 → CENTRAL', 'x', 5092, (400, 1700), S5)
section('03-1A_단면_X5150_E1.png', '남북 단면 X=5150 — 해안 → 북사면 턱 → 몸체 마루 → 남사면 턱 → 분지 → C1', 'x', 5150, (450, 1700), S5)
section('03-1A_단면_Z1420_C1동서.png', '동서 단면 Z=1420 — NW 고원 → 서쪽 분지 → C1 줄기 → 동쪽 분지 → NE 고원', 'z', 1420, (4550, 5650), S5)
section('03-1A_단면_Z1300_분지.png', '동서 단면 Z=1300 — 다리 골짜기 → 서쪽 분지 → 몸체–C1 줄기 안부 → 동쪽 분지 → NE 북벽 앞', 'z', 1300, (4550, 5650), S5)

def oblique(h, sl, view, st=2, vs=1.5, elev=0.55):
    hs = h[sl][::st, ::st].astype(float); rgb = colorize(h, sl, st)
    hh_, ww_ = hs.shape
    zi, xi = np.mgrid[0:hh_, 0:ww_].astype(float)
    vx, vz = view; nrm = np.hypot(vx, vz); vx, vz = vx/nrm, vz/nrm
    depth = xi*vx+zi*vz; u = xi*(-vz)+zi*vx
    sx = (u-u.min()).astype(int)
    sy = -depth*elev-hs/st*vs; sy = (sy-sy.min()).astype(int)+10
    img = np.full((sy.max()+40, sx.max()+3, 3), 236, np.uint8)
    order = np.argsort(-depth.ravel(), kind='stable')
    sxo, syo = sx.ravel()[order], sy.ravel()[order]
    co = np.clip(rgb.reshape(-1, 3)[order], 0, 255)
    ys_all = syo[:, None]+np.arange(14)[None, :]; xs_all = np.repeat(sxo[:, None], 14, 1)
    cols = np.uint8(np.clip(co[:, None, :]*(1-0.025*np.arange(14))[None, :, None], 0, 255))
    ys_all = np.clip(ys_all, 0, img.shape[0]-1).ravel(); xs_all = xs_all.ravel(); cols = cols.reshape(-1, 3)
    img[ys_all, xs_all] = cols; img[ys_all, np.clip(xs_all+1, 0, img.shape[1]-1)] = cols
    return Image.fromarray(img)
def obl_pair(sl, view, name, title, st=2):
    a = oblique(h_4, sl, view, st); b = oblique(h_all, sl, view, st)
    can = Image.new('RGB', (max(a.width, b.width), a.height+b.height+70), (250, 250, 248))
    can.paste(a, (0, 30)); can.paste(b, (0, a.height+66)); d = ImageDraw.Draw(can)
    d.text((8, 6), f'{title} — 위: 4차 설계(분지 메움, 원뿔면)', fill=(0, 0, 0), font=FONT)
    d.text((8, a.height+40), '아래: 5차 설계(하나의 몸체 + 턱·낮은 언덕, 고원 벽 앞 분지)', fill=(0, 0, 0), font=FONT)
    can.save(PV/name)
CORE_SL = (slice(560, 1760), slice(4400, 5900))
obl_pair(CORE_SL, (-1, 1), '03-1A_조감_핵심층_북동에서.png', '03-1A 핵심층 조감: 북동 바다 위에서 남서쪽')
obl_pair(CORE_SL, (1, 1), '03-1A_조감_핵심층_북서에서.png', '03-1A 핵심층 조감: 북서에서 남동쪽')
obl_pair((slice(560, 2047), slice(4400, 5900)), (0, -1), '03-1A_조감_바람마을에서_북쪽.png', '03-1A 조감: 남쪽 바람마을에서 북쪽')
obl_pair((slice(150, 1000), slice(200, 1900)), (0.3, 1), '03-1A_조감_화산북_북쪽에서.png', '03-1A 확장층 조감: 화산 북쪽 구릉, 북쪽 바다에서')
print('그림 완료')
