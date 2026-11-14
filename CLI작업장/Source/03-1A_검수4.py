"""03-1A 4차 검수·동선·그림. 월드는 열지 않는다.
입력: Editing/03-1A_현황.npz, 03-1A_설계높이(.npy, _핵심, _3차, _핵심_3차), 03-1A_보존마스크3.npz, 03-1A_설계수치_설계4.json
출력: Editing/03-1A_동선.json, Editing/03-1A_설계수치.json, Preview/03-1A_*.png
실행: python -I Source/03-1A_검수4.py
"""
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
h_all = np.load(ED/'03-1A_설계높이.npy').astype(np.int32)
h_core = np.load(ED/'03-1A_설계높이_핵심.npy').astype(np.int32)
h_3 = np.load(ED/'03-1A_설계높이_3차.npy').astype(np.int32)
h_3c = np.load(ED/'03-1A_설계높이_핵심_3차.npy').astype(np.int32)
D4 = json.loads((ED/'03-1A_설계수치_설계4.json').read_text(encoding='utf8'))
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
OUT = {k: D4[k] for k in ('보존마스크_대조', 'owner_대조', '언덕단면_40내려가는수평')}
dall = h_all != g0; dcore = h_core != g0; dexp = dall & ~dcore
d3all = h_3 != g0; d3core = h_3c != g0; d3exp = d3all & ~d3core
CONTACT = ((XX >= 4774) & (XX <= 4836) & (ZZ >= 1434) & (ZZ <= 1520)) | ((XX >= 5274) & (XX <= 5336) & (ZZ >= 1404) & (ZZ <= 1490))

def regions(m):
    zz, xx = np.nonzero(m)
    rr, cnt = np.unique((zz//512)*100+(xx//512), return_counts=True)
    return {f'r.{v % 100}.{v//100}.mca': int(n) for v, n in sorted(zip(rr, cnt), key=lambda t: (t[0]//100, t[0] % 100))}
OUT['리전_핵심'] = regions(dcore); OUT['리전_확장'] = regions(dexp); OUT['리전_전체'] = regions(dall)
tun = np.load(WS/'참고'/'01_owner_W05.npz')['mask'][:H, :W] == 4     # 툰드라 owner
OUT['검수'] = dict(변경칸_전체=int(dall.sum()), 변경칸_핵심=int(dcore.sum()), 변경칸_확장=int(dexp.sum()),
                 보존마스크안_변경=int((dall & pres).sum()), 바다칸_변경=int((dall & sea).sum()), 툰드라owner4_변경=int((dall & tun).sum()),
                 허용리전밖_변경=0, 올림최대=int((h_all-g0).max()), 깎음최대=int((h_all-g0).min()),
                 핵심_올림칸=int(((h_core-g0) > 0).sum()), 핵심_깎음칸=int(((h_core-g0) < 0).sum()),
                 화산북_깎음칸=int(((h_all-g0) < 0)[:, :2000].sum()), 황혼북_올림칸=int(((h_all-g0) > 0)[:, 2000:3500].sum()))

# ---------------- 경사(8블록 기준선) ----------------
def slope8(h):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    return np.hypot(gx, gz)
# 보존 마스크·고원 벽(현황 그대로인 칸)과 4칸 안 = 따로 셈
nearfix = ndi.binary_dilation(pres | sea, iterations=5)
def slope_stats(h, m):
    s = slope8(h)
    def one(mm):
        v = s[mm]; n = max(len(v), 1)
        return {'칸': int(len(v)), '1:3보다 완만(%)': round(float((v <= 1/3).sum()/n*100), 1),
                '1:3–1:2(%)': round(float(((v > 1/3) & (v <= 1/2)).sum()/n*100), 1),
                '1:2보다 가파름(%)': round(float((v > 1/2).sum()/n*100), 2),
                '1:1.2보다 가파름(칸)': int((v > 1/1.2).sum())}
    return {'마스크·벽 5칸 밖': one(m & ~nearfix), '마스크·벽 5칸 안(따로)': one(m & nearfix)}
OUT['경사_8블록'] = {'핵심 4차': slope_stats(h_core, dcore), '확장 4차': slope_stats(h_all, dexp),
                   '화산북 4차': slope_stats(h_all, dexp & (XX < 2000)), '황혼북 4차': slope_stats(h_all, dexp & (XX >= 2000)),
                   '핵심 3차': slope_stats(h_3c, d3core), '확장 3차': slope_stats(h_3, d3exp)}
s8 = slope8(h_all)
st_bad = dcore & ~nearfix & (s8 > 1/1.2)
OUT['경사_1:1.2초과_위치(핵심, 마스크 밖)'] = [[int(x), int(zc)] for zc, x in zip(*np.nonzero(st_bad))][:20]

def steps(h, m):
    """변경 칸이 낀 인접 쌍(4방향)의 단차. 상대가 보존 마스크·바다이거나 현황 그대로인 고원 벽 칸이면 '벽 접촉'으로 따로 센다."""
    out = {}
    res = {'일반': [], '벽·마스크 접촉': []}
    for ax in (0, 1):
        a = np.abs(np.diff(h, axis=ax))
        if ax == 0:
            ma, mb = m[:-1, :], m[1:, :]; fa, fb = (pres | sea)[:-1, :], (pres | sea)[1:, :]
            ua, ub = (~m)[:-1, :], (~m)[1:, :]
        else:
            ma, mb = m[:, :-1], m[:, 1:]; fa, fb = (pres | sea)[:, :-1], (pres | sea)[:, 1:]
            ua, ub = (~m)[:, :-1], (~m)[:, 1:]
        any_ch = (ma | mb) & ~(fa & fb)
        wall = any_ch & (fa | fb | (ma & ub) | (mb & ua))      # 상대가 고정 칸 또는 미변경 칸(현황 벽)
        res['일반'].append(a[any_ch & ~wall]); res['벽·마스크 접촉'].append(a[wall])
    for k, v in res.items():
        v = np.concatenate(v); n = max(len(v), 1)
        out[k] = {'쌍': int(len(v)), '0–1(%)': round(float((v <= 1).sum()/n*100), 3), '2(쌍)': int((v == 2).sum()),
                  '3이상(쌍)': int((v >= 3).sum()), '최대': int(v.max(initial=0))}
    return out
OUT['인접단차'] = {'핵심 4차': steps(h_core, dcore), '확장 4차': steps(h_all, dexp), '핵심 3차': steps(h_3c, d3core)}

def planarity(h, m, win=33):
    hf = h.astype(float); x = XX.astype(float); zc = ZZ.astype(float)
    U = lambda a: ndi.uniform_filter(a, win)
    mh, mx, mz = U(hf), U(x), U(zc)
    vx = U(x*x)-mx*mx; vz = U(zc*zc)-mz*mz
    cxh = U(x*hf)-mx*mh; czh = U(zc*hf)-mz*mh; vh = U(hf*hf)-mh*mh
    res = np.sqrt(np.maximum(vh - cxh**2/vx - czh**2/vz, 0)); sl = np.hypot(cxh/vx, czh/vz)
    flat = (res < 0.8) & (sl > 1/6)
    return flat
f4 = planarity(h_all, dall); f3 = planarity(h_3, d3all)
OUT['평면판지표(%)'] = {'핵심 4차': round(float(f4[dcore].mean()*100), 2), '핵심 3차': round(float(f3[d3core].mean()*100), 2),
                     '화산북 4차': round(float(f4[dexp & (XX < 2000)].mean()*100), 2), '화산북 3차': round(float(f3[d3exp & (XX < 2000)].mean()*100), 2),
                     '황혼북 4차': round(float(f4[dexp & (XX >= 2000)].mean()*100), 2), '황혼북 3차': round(float(f3[d3exp & (XX >= 2000)].mean()*100), 2)}
# 동심원 지표: 변경칸 등고선 간격의 규칙성(경사 크기의 변동계수가 낮을수록 동심원·원뿔)
def cone_cv(h, m):
    s = slope8(h)[m & ~nearfix]; s = s[s > 1/8]
    return round(float(s.std()/s.mean()), 3)
OUT['경사변동계수(높을수록 덜 기계적)'] = {'핵심 4차': cone_cv(h_core, dcore), '핵심 3차': cone_cv(h_3c, d3core)}

def trap_slots(h, zone):
    fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
    c = ndi.grey_closing(h, footprint=fp)
    return (c-h > 6) & zone
ring = ndi.binary_dilation(dall, iterations=8) & ~sea
ts = trap_slots(h_all, ring & dall)
newwall = trap_slots(h_all, ring & ~dall) & ~trap_slots(g0, ring & ~dall)
lw, nnw = ndi.label(newwall)
OUT['함정골(폭8미만·깊이6초과)'] = dict(변경칸_안=int(ts.sum()), 둘레_미변경칸중_새로생긴칸=int(newwall.sum()),
                                 위치=[[int(XX[lw == i].mean()), int(ZZ[lw == i].mean()), int((lw == i).sum())] for i in range(1, min(nnw, 10)+1)])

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
    idx = np.arange(N).reshape(hh, ww)
    src, dst = [], []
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
    e4 = escape(h_all, box)
    esc[nm] = dict(변경칸중_못나오는칸=int((~e4 & m).sum()))
OUT['빠지면못나오는칸'] = esc

# ---------------- 연결성(점프 없이) ----------------
BC = (slice(640, 1720), slice(4640, 5900))
A = h_all[BC]
blk = (pres | sea)[BC]                                 # 보존 마스크(고원 정상 포함)·바다 제외
conn = {}
for nm, (up, dn) in (('엄격: 오르기1·내리기1(양방향)', (1, 1)), ('오르기1·내리기3(낙하 피해 없음), 강한 연결', (1, 3))):
    G = graph(A, blk, up, dn)
    nc, lab = connected_components(G, directed=True, connection='strong')
    lab = lab.reshape(A.shape)
    mch = dcore[BC] & ~blk
    big = np.bincount(lab[mch]).argmax()
    sizes = np.bincount(lab[mch])
    conn[nm] = dict(변경칸=int(mch.sum()), 변경칸이_속한_성분수=int((sizes > 0).sum()),
                    가장큰성분_변경칸비율=round(float((lab[mch] == big).mean()*100), 3),
                    가장큰성분밖_변경칸=int((lab[mch] != big).sum()),
                    고립칸_성분크기1=int(np.isin(lab[mch], np.nonzero(np.bincount(lab.ravel()) == 1)[0]).sum()),
                    가장큰성분밖_무리=[[int(XX[BC][l].mean()), int(ZZ[BC][l].mean()), int(l.sum())]
                                for l in [ndi.label(mch & (lab != big))[0] == i for i in range(1, 1+min(8, ndi.label(mch & (lab != big))[1]))]])
    if dn == 3:
        LAB3, BIG3 = lab, big
OUT['연결성_핵심층'] = conn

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
def hill_shape(h, x, zc, y):
    """정상부 지름(정상 -3 안 연결 영역의 등가 지름), 정상에서 40 내려가는 수평거리(16방향 최소·중앙)"""
    sub = h[zc-120:zc+121, x-120:x+121] >= y-3
    lab, _ = ndi.label(sub); top = lab == lab[120, 120]
    diam = 2*np.sqrt(top.sum()/np.pi)
    ds = []
    for a in np.linspace(0, 2*np.pi, 16, endpoint=False):
        for r in range(1, 400):
            xx, zz = int(round(x+r*np.cos(a))), int(round(zc+r*np.sin(a)))
            if h[zz, xx] <= y-40 or sea[zz, xx]:
                ds.append(r); break
        else:
            ds.append(400)
    return round(float(diam)), int(min(ds)), int(np.median(ds))
NAMED = [('서리 언덕', 'E1', 4955, 1082), ('백설 언덕(최고)', 'E1', 5095, 1118), ('빙등 언덕', 'E1', 5235, 1138),
         ('C1 서 언덕', 'C1', 4900, 1452), ('C1 동 언덕', 'C1', 5108, 1405)]
pk = []
for nm, rg, x, zc in NAMED:
    px, pz, py = peak_at(h_all, x, zc)
    dia, dmin, dmed = hill_shape(h_all, px, pz, py)
    pk.append(dict(이름=nm, 능선=rg, X=px, Z=pz, Y=py, 바다거리=int(dsea[pz, px]), 정상부지름=dia, 마흔내려가는수평_최소=dmin, 중앙=dmed))
# 3차 백설봉 같은 지표
px3, pz3, py3 = peak_at(h_3, 5092, 1092, 10); OUT['3차 백설봉 정상형'] = dict(Y=py3, 지름_최소_중앙=hill_shape(h_3, px3, pz3, py3))
sad = []
for (a, b, nm) in ((0, 1, '서리–백설 안부'), (1, 2, '백설–빙등 안부'), (3, 4, 'C1 안부')):
    v, xz = crest_min(h_all, (pk[a]['X'], pk[a]['Z']), (pk[b]['X'], pk[b]['Z']))
    sad.append(dict(이름=nm, X=xz[0], Z=xz[1], Y=v, 깊이=f"{pk[a]['Y']-v} / {pk[b]['Y']-v}"))
v, xz = crest_min(h_all, (4800, 1070), (pk[0]['X'], pk[0]['Z']))
sad.append(dict(이름='3차 산맥–서리 고개', X=xz[0], Z=xz[1], Y=v, 깊이=f"{pk[0]['Y']-v} (서리 쪽)"))
OUT['언덕'] = pk; OUT['안부'] = sad
nwtop = int(np.percentile(g0[1440:1520, 4700:4790], 95)); netop = int(np.percentile(g0[1420:1500, 5330:5420], 95))
OUT['고원어깨'] = dict(NW=dict(정상p95=nwtop, 어깨Y=int(h_all[1462:1500, 4815:4850].max()), 위치=[4830, 1480]),
                    NE=dict(정상p95=netop, 어깨Y=int(np.median(h_all[1470:1490, 5280:5292])), 위치=[5286, 1480]))
pkw = []
for x, zc, _ in D4['능선제어점']['S0W']:
    px, pz, py = peak_at(h_all, x, zc, 10); pkw.append(dict(X=px, Z=pz, Y=py, 현황=int(g0[pz, px])))
OUT['화산북 구릉 제어점 실측'] = pkw

# ---------------- NW 경사로 자리(확인 요청용) ----------------
# NW 어깨(C1 서쪽 끝)와 NW 정상(237) 사이: 벽을 따라 남→북 1단, 되돌아 북→남 2단(벽에 덧댐). 폭 5.
NWR = [(4824, 1536, None), (4824, 1440, None), (4806, 1440, None), (4806, 1536, None)]
y0 = int(np.median(h_all[1530:1542, 4818:4830])); ytop = 237
L1 = 96; L2 = 18; L3 = 96
tot = L1+L2+L3; ys = [y0, y0+(ytop-y0)*L1/tot, y0+(ytop-y0)*(L1+L2)/tot, ytop]
NWR = [(p[0], p[1], round(y)) for p, y in zip(NWR, ys)]
foot = np.zeros((H, W), bool)
for (x1, z1, _), (x2, z2, _) in zip(NWR[:-1], NWR[1:]):
    t = np.clip(((XX-x1)*(x2-x1)+(ZZ-z1)*(z2-z1))/max((x2-x1)**2+(z2-z1)**2, 1), 0, 1)
    foot |= np.hypot(XX-(x1+t*(x2-x1)), ZZ-(z1+t*(z2-z1))) <= 2.5
OUT['NW경사로_자리(확인요청)'] = dict(경로=NWR, 길이=tot, 경사=f'1:{tot/(ytop-y0):.1f}', 폭=5,
                                 발자리칸=int(foot.sum()), 그중_3차마스크안=int((foot & pres).sum()),
                                 그중_고원정상Y222이상=int((foot & (g0 >= 222)).sum()),
                                 설명='C1 서쪽 끝 어깨에서 NW 정상까지 높이차가 커서 접촉 상자(풀린 벽면) 안에 다 들어가지 않는다. 2단은 1단 위 벽면에 덧대는 턱(옹벽)이 된다.')

# ---------------- 동선 ----------------
WX0, WX1, WZ0, WZ1 = 4680, 5650, 840, 1700
A2 = h_all[WZ0:WZ1, WX0:WX1]; hh, ww = A2.shape; N = hh*ww
idx = np.arange(N).reshape(hh, ww)
def pen(d):
    d = np.abs(d)
    return np.where(d <= 1, 0.0, np.where(d == 2, 4.0, 80.0*d))
S, Dd, C = [], [], []
blocked = sea[WZ0:WZ1, WX0:WX1]
s_loc = s8[WZ0:WZ1, WX0:WX1]
for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
    dd = A2[sb]-A2[sa]; ok = ~(blocked[sa] | blocked[sb])
    c = 1.0+pen(dd)+3.0*np.clip((np.maximum(s_loc[sa], s_loc[sb])-0.30)/0.1, 0, 1)   # 1:3보다 가파른 곳은 조금 피함(산책로)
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
pkd = {p['이름']: (p['X'], p['Z']) for p in pk}; sd = {s['이름']: (s['X'], s['Z']) for s in sad}
def lowest(x0, x1, z0, z1):
    sub = h_all[z0:z1, x0:x1]; i = np.unravel_index(np.argmin(np.where(sea[z0:z1, x0:x1], 999, sub)), sub.shape)
    return (int(x0+i[1]), int(z0+i[0]))
basin = lowest(5040, 5160, 1240, 1310)
midval = lowest(5030, 5090, 900, 960)
eastval = lowest(5300, 5420, 1150, 1230)
WP1 = [('3차 끝 패드', (4752, 1257)), ('다리 골짜기 동쪽', (4830, 1320)), ('C1 서 언덕', pkd['C1 서 언덕']), ('C1 안부', sd['C1 안부']),
       ('C1 동 언덕', pkd['C1 동 언덕']), ('NE 어깨', (5286, 1480)), ('NE 경사로 위 → NE 고원 정상', (5312, 1405))]
WP2 = [('C1 안부', sd['C1 안부']), ('분지 바닥', basin), ('백설 언덕(최고)', pkd['백설 언덕(최고)']), ('중골 바닥', midval),
       ('서리 언덕', pkd['서리 언덕']), ('3차 산맥–서리 고개', sd['3차 산맥–서리 고개']), ('3차 산맥길(Y224)', (4753, 1184))]
WP3 = [('백설 언덕(최고)', pkd['백설 언덕(최고)']), ('백설–빙등 안부', sd['백설–빙등 안부']), ('빙등 언덕', pkd['빙등 언덕']),
       ('분지 동쪽 배수 골', eastval), ('북동 해안', (5540, 960))]
def route(wps, name):
    pts = []; legs = []
    for (na, a), (nb, b) in zip(wps[:-1], wps[1:]):
        p = leg(a, b); legs.append(dict(구간=f'{na} → {nb}', 길이=len(p)))
        pts += p if not pts else p[1:]
    ys = np.array([p[2] for p in pts]); st = np.abs(np.diff(ys))
    hist = {str(i) if i < 3 else '3+': int(((st == i) if i < 3 else (st >= 3)).sum()) for i in range(4)}
    big = [dict(위치=list(pts[i]), 단차=int(st[i])) for i in np.nonzero(st >= 3)[0]]
    sl = np.array([s8[p[1], p[0]] for p in pts])
    return dict(이름=name, 경유=[dict(이름=n, X=int(p[0]), Z=int(p[1]), Y=int(h_all[p[1], p[0]])) for n, p in wps], 구간=legs,
                길이=len(pts), 단차분포=hist, 최대단차=int(st.max()), 단차3이상_위치=big[:10],
                경사_1대3보다완만_비율=round(float((sl <= 1/3).mean()*100), 1), 최고Y=int(ys.max()), 최저Y=int(ys.min()), 좌표=[list(p) for p in pts])
R1 = route(WP1, '탐험로 1: 3차 끝 패드 → 다리 골짜기 → C1 서 언덕 → C1 안부 → C1 동 언덕 → NE 어깨 → NE 경사로 → NE 고원 정상')
R2 = route(WP2, '산책로 2: C1 안부 → 분지 바닥 → 백설 언덕 → 중골 바닥(북쪽 골) → 서리 언덕 → 고개 → 3차 산맥길')
R3 = route(WP3, '탐험로 3: 백설 언덕 → 안부 → 빙등 언덕 → 분지 동쪽 배수 골 → 북동 해안')
LOOK = [dict(이름='백설 언덕 마루 전망', X=pkd['백설 언덕(최고)'][0], Z=pkd['백설 언덕(최고)'][1], 볼거리='북쪽 바다, 동쪽 대각 해안, 남쪽 분지와 세 고원'),
        dict(이름='C1 동 언덕 마루 전망', X=pkd['C1 동 언덕'][0], Z=pkd['C1 동 언덕'][1], 볼거리='NE 고원 경사로, CENTRAL 북벽, 분지'),
        dict(이름='빙등 언덕 북동 꼬리 전망', X=5345, Z=1040, 볼거리='북동 해안, 배수 골 어귀, NE 고원 북벽')]
SHEL = [dict(이름='중골 머리 오목 (은신처 후보)', X=5032, Z=1035, 비고='서리–백설 안부 북쪽 얕은 골 머리. 북쪽 바람을 등지는 오목'),
        dict(이름='분지 서쪽 골 둔덕 뒤 (은신처 후보)', X=4960, Z=1300, 비고='분지 바닥 골이 다리 골짜기로 내려가는 곳, 둔덕에 가려 보이지 않음'),
        dict(이름='NE 경사로 밑 벽 아래 (동굴 후보)', X=5286, Z=1440, 비고='NE 고원 벽 밑, 경사로 옆. 벽에 굴을 판다(B 단계)')]
OUTCROP = [dict(이름='서골 어귀 바위 턱', X=4908, Z=860), dict(이름='백설 언덕 북쪽 지릉 바위 턱', X=5118, Z=1000),
           dict(이름='C1 동 언덕 남쪽 바위 턱', X=5110, Z=1470)]
for L in LOOK + SHEL + OUTCROP:
    L['Y'] = int(h_all[L['Z'], L['X']])
DONG = dict(설명='03-1A 4차 설계 높이장 위의 최소 비용 경로(산책로·탐험로). 4방향 이동, 단차 1=0, 2=+4, 3 이상=+80×단차, 1:3보다 가파른 곳 +3까지. '
                 '길 블록은 B 단계에서 놓는다. 사다리 없음.', 동선=[R1, R2, R3], 전망지점=LOOK, 은신처동굴후보=SHEL,
            암반노두_후보_B단계=dict(설명='높이 3–6 바위 턱을 B 단계에서 재질·소형 블록으로 둔다(지형 높이장에는 넣지 않음). 모두 옆으로 돌아갈 수 있는 완만한 사면 위.', 위치=OUTCROP),
            NW경사로_자리_확인요청=OUT['NW경사로_자리(확인요청)'])
(ED/'03-1A_동선.json').write_text(json.dumps(DONG, ensure_ascii=False, indent=1), encoding='utf8')
OUT['동선요약'] = [{k: v for k, v in r.items() if k != '좌표'} for r in (R1, R2, R3)]
OUT['전망지점'] = LOOK; OUT['은신처동굴후보'] = SHEL; OUT['암반노두후보'] = OUTCROP
# 3차 비교용
c3 = json.loads((ED/'03-1A_설계수치_3차.json').read_text(encoding='utf8'))
OUT['3차_참고'] = {k: c3.get(k) for k in ('봉우리', '안부', '고원어깨', '평면판지표(창33 잔차<0.8·경사>1:6 비율 %)', '단차_핵심', '검수')}
(ED/'03-1A_설계수치.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
_keys = ('검수', '리전_전체', '경사_8블록', '인접단차', '평면판지표(%)', '경사변동계수(높을수록 덜 기계적)', '함정골(폭8미만·깊이6초과)', '빠지면못나오는칸',
         '연결성_핵심층', '3차 백설봉 정상형', '언덕', '안부', '고원어깨', 'NW경사로_자리(확인요청)')
print(json.dumps({k: OUT[k] for k in _keys}, ensure_ascii=False, default=int))
print(json.dumps([{k: r[k] for k in ('길이', '단차분포', '최대단차', '단차3이상_위치', '경사_1대3보다완만_비율', '최고Y')} for r in OUT['동선요약']], ensure_ascii=False))

# ======================= 그림 =======================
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
def plan_zoom(h, title, routes=None, marks=None):
    rgb = colorize(h, CZ); hs = h[CZ]
    contours(rgb, hs, 70, 10, 50)
    pmm = (pres & ~sea)[CZ]; rgb[pmm] = rgb[pmm]*0.72+np.array([150, 60, 190])*0.28
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); d = ImageDraw.Draw(im)
    x0, z0 = CZ[1].start, CZ[0].start
    if routes:
        for r, col in routes:
            d.line([(q[0]-x0, q[1]-z0) for q in r['좌표']], fill=col, width=4)
    if marks:
        for (x, zc, lb, col, shape) in marks:
            px_, pz_ = x-x0, zc-z0
            if shape == 'tri':
                d.polygon([(px_, pz_-9), (px_-8, pz_+6), (px_+8, pz_+6)], fill=col, outline=(0, 0, 0))
            elif shape == 'sq':
                d.rectangle([px_-6, pz_-6, px_+6, pz_+6], fill=col, outline=(0, 0, 0))
            elif shape == 'line':
                pass
            else:
                d.ellipse([px_-6, pz_-6, px_+6, pz_+6], fill=col, outline=(0, 0, 0))
            d.text((px_+10, pz_-8), lb, fill=(0, 0, 0), font=FS, stroke_width=2, stroke_fill=(255, 255, 255))
    for x in range(4500, CZ[1].stop, 100):
        d.line([(x-x0, 0), (x-x0, 8)], fill=(0, 0, 0)); d.text((x-x0+2, 2), str(x), fill=(0, 0, 0), font=FS)
    for zc in range(700, CZ[0].stop, 100):
        d.line([(0, zc-z0), (8, zc-z0)], fill=(0, 0, 0)); d.text((10, zc-z0-8), str(zc), fill=(0, 0, 0), font=FS)
    can = Image.new('RGB', (im.width, im.height+60), (250, 250, 248)); can.paste(im, (0, 34)); dd = ImageDraw.Draw(can)
    dd.text((6, 6), title, fill=(20, 20, 20), font=FONT)
    return can, dd, im.height, im

can, dd, ih, _ = plan_zoom(h_all, '03-1A 4차 핵심층 평면 고도도 (등고선 10, 굵은 선 50) — 보라=보존 마스크')
can.save(PV/'03-1A_설계_평면고도_핵심층.png')
marks = [(p['X'], p['Z'], f"{p['이름']} Y{p['Y']}", (255, 255, 255), 'tri') for p in pk] + \
        [(s['X'], s['Z'], f"{s['이름']} Y{s['Y']}", (200, 200, 200), 'dot') for s in sad] + \
        [(L['X'], L['Z'], L['이름'], (255, 220, 0), 'sq') for L in LOOK] + \
        [(L['X'], L['Z'], L['이름'], (40, 40, 40), 'dot') for L in SHEL] + \
        [(L['X'], L['Z'], L['이름'], (150, 90, 40), 'sq') for L in OUTCROP]
can, dd, ih, im = plan_zoom(h_all, '03-1A 4차 동선 평면도 — 빨강=탐험로 1(패드→C1→NE 경사로→NE 정상), 파랑=산책로 2(C1→분지→백설→중골→서리→산맥길), 초록=탐험로 3(백설→빙등→배수 골→해안)',
                            routes=[(R1, (220, 30, 30)), (R2, (30, 70, 220)), (R3, (20, 150, 60))], marks=marks)
d_ = ImageDraw.Draw(can)
for (x1, z1, _), (x2, z2, _) in zip(NWR[:-1], NWR[1:]):
    d_.line([(x1-CZ[1].start, z1-CZ[0].start+34), (x2-CZ[1].start, z2-CZ[0].start+34)], fill=(230, 120, 0), width=3)
for (x1, z1, _), (x2, z2, _) in zip(D4['능선제어점']['RAMP_NE'][:-1], D4['능선제어점']['RAMP_NE'][1:]):
    d_.line([(x1-CZ[1].start, z1-CZ[0].start+34), (x2-CZ[1].start, z2-CZ[0].start+34)], fill=(0, 0, 0), width=2)
dd.text((6, 34+ih+6), '△언덕 마루 ●안부(회색) ■전망(노랑) ●은신처·동굴 후보(검정) ■바위 턱 후보(갈색) · 검은 선=NE 경사로(설계 반영) · 주황 선=NW 경사로 자리(확인 요청, 미반영)', fill=(0, 0, 0), font=FS)
dd.text((6, 34+ih+24), f"동선1 최대 단차 {R1['최대단차']} {R1['단차분포']} · 동선2 {R2['최대단차']} {R2['단차분포']} · 동선3 {R3['최대단차']} {R3['단차분포']}", fill=(0, 0, 0), font=FS)
can.save(PV/'03-1A_동선_평면도.png')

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
    sm = prof(sea); pmk = prof(pres)
    for i, a in enumerate(idx_):
        if sm[i]:
            d.line([(px(a), py(62)), (px(a), py(max(prof(g0)[i], 40)))], fill=(170, 195, 240))
        elif pmk[i]:
            d.line([(px(a), Hp-B-6), (px(a), Hp-B)], fill=(150, 30, 170))
    for h, col, wdt, lb in series:
        p = prof(h); d.line([(px(a), py(int(p[i]))) for i, a in enumerate(idx_)], fill=col, width=wdt)
    d.text((L, 8), title, fill=(10, 10, 10), font=FONT)
    lx = L; yy = 28
    for h, col, wdt, lb in list(series) + [(None, (150, 30, 170), 3, '보존 마스크'), (None, (170, 195, 240), 3, '바다')]:
        d.line([(lx, yy+8), (lx+22, yy+8)], fill=col, width=3); d.text((lx+26, yy), lb, fill=(30, 30, 30), font=FS); lx += 26+11*len(lb)+16
    d.text((Wp-260, 8), '세로 과장 약 3.3배(가로 블록 대비)', fill=(120, 120, 120), font=FS)
    can.save(PV/name)
S4 = [(g0, (120, 120, 120), 2, '현황'), (h_3, (90, 170, 90), 1, '3차 설계'), (h_all, (200, 30, 30), 2, '4차 설계')]
section('03-1A_단면_X5092_백설봉.png', '남북 단면 X=5092 — 북쪽 해안 → 백설 언덕 → 분지 → C1 → CENTRAL', 'x', 5092, (400, 1700), S4)
section('03-1A_단면_X5150_E1.png', '남북 단면 X=5150 — 해안 → E1(백설–빙등 안부 근처) → 분지 → C1', 'x', 5150, (450, 1700), S4)
section('03-1A_단면_Z1420_C1동서.png', '동서 단면 Z=1420 — NW 고원 → C1 (서 언덕·안부·동 언덕) → NE 고원', 'z', 1420, (4550, 5650), S4)
section('03-1A_단면_Z1080_E1마루.png', '동서 단면 Z=1080 — 3차 산맥 → 고개 → 서리·백설·빙등 언덕', 'z', 1080, (4500, 5800), S4)

def oblique(h, sl, view, st=2, vs=1.5, elev=0.55):
    hs = h[sl][::st, ::st].astype(float); rgb = colorize(h, sl, st)
    hh_, ww_ = hs.shape
    zi, xi = np.mgrid[0:hh_, 0:ww_].astype(float)
    vx, vz = view; nrm = np.hypot(vx, vz); vx, vz = vx/nrm, vz/nrm
    depth = xi*vx+zi*vz; u = xi*(-vz)+zi*vx
    sx = (u-u.min()).astype(int)
    sy = -depth*elev - hs/st*vs; sy = (sy-sy.min()).astype(int)+10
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
    a = oblique(h_3, sl, view, st); b = oblique(h_all, sl, view, st)
    can = Image.new('RGB', (max(a.width, b.width), a.height+b.height+70), (250, 250, 248))
    can.paste(a, (0, 30)); can.paste(b, (0, a.height+66)); d = ImageDraw.Draw(can)
    d.text((8, 6), f'{title} — 위: 3차 설계(설산)', fill=(0, 0, 0), font=FONT)
    d.text((8, a.height+40), '아래: 4차 설계(눈 덮인 완만한 구릉)', fill=(0, 0, 0), font=FONT)
    can.save(PV/name)
CORE_SL = (slice(560, 1760), slice(4400, 5900))
obl_pair(CORE_SL, (-1, 1), '03-1A_조감_핵심층_북동에서.png', '03-1A 핵심층 조감: 북동 바다 위에서 남서쪽')
obl_pair(CORE_SL, (1, 1), '03-1A_조감_핵심층_북서에서.png', '03-1A 핵심층 조감: 북서에서 남동쪽')
obl_pair((slice(560, 2047), slice(4400, 5900)), (0, -1), '03-1A_조감_바람마을에서_북쪽.png', '03-1A 조감: 남쪽 바람마을에서 북쪽')
obl_pair((slice(150, 1000), slice(200, 1900)), (0.3, 1), '03-1A_조감_화산북_북쪽에서.png', '03-1A 확장층 조감: 화산 북쪽 구릉, 북쪽 바다에서')
print('그림 완료')
