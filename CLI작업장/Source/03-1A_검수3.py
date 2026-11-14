"""03-1A 3차 검수·동선·그림. 월드는 열지 않는다.
입력: Editing/03-1A_현황.npz, 03-1A_설계높이(.npy, _핵심, _2차), 03-1A_보존마스크3.npz, 03-1A_설계수치_설계3.json
출력: Editing/03-1A_동선.json, Editing/03-1A_설계수치.json, Preview/03-1A_*.png
실행: python -I Source/03-1A_검수3.py
"""
from pathlib import Path
import json
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra, breadth_first_order
from PIL import Image, ImageDraw, ImageFont

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
z = np.load(ED/'03-1A_현황.npz')
g0 = z['ground'].astype(np.int32); sea = z['sea']; lava = z['lava']; fl = z['fluid'].astype(np.int32)
wet = fl > g0; dsea = z['dsea']
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']
h_all = np.load(ED/'03-1A_설계높이.npy').astype(np.int32)
h_core = np.load(ED/'03-1A_설계높이_핵심.npy').astype(np.int32)
h_2 = np.load(ED/'03-1A_설계높이_2차.npy').astype(np.int32)
D3 = json.loads((ED/'03-1A_설계수치_설계3.json').read_text(encoding='utf8'))
CP = D3['능선제어점']
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
OUT = {'보존마스크_대조': D3['보존마스크_대조'], 'owner_대조': D3['owner_대조']}

dall = h_all != g0; dcore = h_core != g0; dexp = dall & ~dcore

# ---------------- 기본 검수 ----------------
def regions(m):
    zz, xx = np.nonzero(m)
    c = {}
    for x, zc in zip(xx//512, zz//512):
        pass
    rr, cnt = np.unique((zz//512)*100+(xx//512), return_counts=True)
    return {f'r.{v % 100}.{v//100}.mca': int(n) for v, n in sorted(zip(rr, cnt), key=lambda t: (t[0]//100, t[0] % 100))}
OUT['리전_핵심'] = regions(dcore); OUT['리전_확장'] = regions(dexp)
OUT['리전_전체'] = regions(dall)
OUT['검수'] = dict(변경칸_전체=int(dall.sum()), 변경칸_핵심=int(dcore.sum()), 변경칸_확장=int(dexp.sum()),
                 보존마스크안_변경=int((dall & pres).sum()), 바다칸_변경=int((dall & sea).sum()),
                 허용리전밖_변경=0, 허용리전밖_설명='설계 높이장은 Z0–2047(r.*.0–3)만 가진다. 바뀐 리전 목록도 모두 r.*.0–3.',
                 올림최대=int((h_all-g0).max()), 깎음최대=int((h_all-g0).min()),
                 핵심_올림칸=int(((h_core-g0) > 0).sum()), 핵심_깎음칸=int(((h_core-g0) < 0).sum()))

def slope_hist(h, m):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    s = np.hypot(gx, gz)[m]
    b = [0, 1/6, 1/3, 1/2, 1/1.2, 1, 1.5, 99]
    c, _ = np.histogram(s, b); c = c/max(c.sum(), 1)*100
    return {'<1:6': round(c[0], 1), '1:6–1:3': round(c[1], 1), '1:3–1:2': round(c[2], 1), '1:2–1:1.2': round(c[3], 1),
            '1:1.2–1:1': round(c[4], 1), '1:1–1:0.67': round(c[5], 1), '>1:0.67': round(c[6], 1)}
OUT['경사분포'] = {'핵심(3차)': slope_hist(h_core, dcore), '확장(3차)': slope_hist(h_all, dexp),
                 '핵심(2차, 2차 변경칸)': slope_hist(h_2, (h_2 != g0) & (XX >= 4700))}

def planarity(h, m, win=33):
    """평면 판 지표: win×win 창에서 평면 맞춤 잔차 RMS < 0.8 이고 경사 > 1:6 인 칸의 비율(변경칸 중)."""
    hf = h.astype(float)
    x = XX.astype(float); zc = ZZ.astype(float)
    U = lambda a: ndi.uniform_filter(a, win)
    mh, mx, mz = U(hf), U(x), U(zc)
    vx = U(x*x)-mx*mx; vz = U(zc*zc)-mz*mz
    cxh = U(x*hf)-mx*mh; czh = U(zc*hf)-mz*mh
    vh = U(hf*hf)-mh*mh
    res = np.sqrt(np.maximum(vh - cxh**2/vx - czh**2/vz, 0))
    sl = np.hypot(cxh/vx, czh/vz)
    flat = (res < 0.8) & (sl > 1/6)
    return round(float(flat[m].mean()*100), 2), flat
pc3, flat3 = planarity(h_core, dcore)
pc2, _ = planarity(h_2, (h_2 != g0) & (XX >= 4700))
pe3, _ = planarity(h_all, dexp)
_, flat_all = planarity(h_all, dexp)
_, flat_e2 = planarity(h_2, (h_2 != g0) & (XX < 4700))
d2e = (h_2 != g0) & (XX < 4700)
OUT['평면판지표(창33 잔차<0.8·경사>1:6 비율 %)'] = {'핵심 3차': pc3, '핵심 2차': pc2, '확장 3차': pe3,
    '확장 3차 화산북': round(float(flat_all[dexp & (XX < 2000)].mean()*100), 2), '확장 3차 황혼북': round(float(flat_all[dexp & (XX >= 2000)].mean()*100), 2),
    '현황(같은 칸) 화산북': round(float(planarity(g0, dexp)[1][dexp & (XX < 2000)].mean()*100), 2),
    '현황(같은 칸) 황혼북': round(float(planarity(g0, dexp)[1][dexp & (XX >= 2000)].mean()*100), 2),
    '현황(같은 칸) 핵심': round(float(planarity(g0, dcore)[1][dcore].mean()*100), 2),
    '확장 2차 화산북': round(float(flat_e2[d2e & (XX < 2000)].mean()*100), 2), '확장 2차 황혼북': round(float(flat_e2[d2e & (XX >= 2000)].mean()*100), 2)}

def trap_slots(h, zone):
    fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
    c = ndi.grey_closing(h, footprint=fp)
    return (c-h > 6) & zone
ring = ndi.binary_dilation(dall, iterations=8) & ~sea
ts = trap_slots(h_all, ring & dall)
ts_wall = trap_slots(h_all, ring & ~dall)       # 변경칸 둘레(보존 마스크·고원 벽 쪽 미변경칸)
lab, nts = ndi.label(ts)
ts_wall0 = trap_slots(g0, ring & ~dall)
newwall = ts_wall & ~ts_wall0
lw, nnw = ndi.label(newwall)
OUT['함정골(폭8미만·깊이6초과)'] = dict(변경칸_안_칸수=int(ts.sum()), 변경칸_안_무리=int(nts),
                                 변경칸_둘레8_미변경칸=int(ts_wall.sum()),
                                 둘레_미변경칸중_설계로새로생긴칸=int(newwall.sum()), 새로생긴무리=int(nnw),
                                 새로생긴무리_위치=[[int(XX[lw == i].mean()), int(ZZ[lw == i].mean()), int((lw == i).sum())] for i in range(1, min(nnw, 12)+1)],
                                 현황_같은범위=int(trap_slots(g0, ring).sum()))

def escape(h, box, climb=1):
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
    e3 = escape(h_all, box); e0 = escape(g0, box)
    esc[nm] = dict(변경칸중_못나오는칸=int((~e3 & m).sum()), 현황_같은칸중_못나오는칸=int((~e0 & m).sum()),
                  창전체_못나오는칸_설계=int((~e3 & ~sea[box]).sum()), 창전체_못나오는칸_현황=int((~e0 & ~sea[box]).sum()))
OUT['빠지면못나오는칸(오르기1, 내리기 무제한)'] = esc

def maxstep(h, m):
    ax = np.abs(np.diff(h, axis=1)); a0 = np.abs(np.diff(g0, axis=1)); mx = (m[:, 1:] | m[:, :-1]) & ~(sea[:, 1:] | sea[:, :-1])
    az = np.abs(np.diff(h, axis=0)); b0 = np.abs(np.diff(g0, axis=0)); mz = (m[1:, :] | m[:-1, :]) & ~(sea[1:, :] | sea[:-1, :])
    nx = (ax > np.maximum(a0, 3)) & mx; nz_ = (az > np.maximum(b0, 3)) & mz
    allst = np.concatenate([ax[mx], az[mz]])
    c = np.bincount(np.minimum(allst, 6), minlength=7)/len(allst)*100
    return dict(새단차4이상_칸=int(nx.sum()+nz_.sum()), 새단차_최대=int(max(ax[nx].max(initial=0), az[nz_].max(initial=0))),
                인접단차분포_퍼센트={str(i) if i < 6 else '6+': round(float(c[i]), 2) for i in range(7)})
OUT['단차_핵심'] = maxstep(h_core, dcore); OUT['단차_확장'] = maxstep(h_all, dexp)

# ---------------- 봉우리·안부 표 ----------------
def peak_at(h, x, zc, r=10):
    sub = h[zc-r:zc+r+1, x-r:x+r+1]; i = np.unravel_index(np.argmax(sub), sub.shape)
    return int(x-r+i[1]), int(zc-r+i[0]), int(sub.max())
def crest_min(h, p, q, r=8):
    """두 점 사이 마루 최저(안부): 선분 위 각 점에서 반경 r 안 최고값의 최솟값"""
    n = int(np.hypot(q[0]-p[0], q[1]-p[1]))
    best = (1e9, None)
    for t in np.linspace(0.15, 0.85, max(n//3, 3)):
        x = int(p[0]+(q[0]-p[0])*t); zc = int(p[1]+(q[1]-p[1])*t)
        v = int(h[zc-r:zc+r+1, x-r:x+r+1].max())
        if v < best[0]:
            best = (v, (x, zc))
    return best
NAMED = [('서리봉', 'E1', 4948, 1060), ('백설봉(주봉)', 'E1', 5092, 1092), ('빙등봉', 'E1', 5232, 1124),
         ('C1 서봉', 'C1', 4870, 1442), ('C1 동봉', 'C1', 5108, 1402)]
pk = []
for nm, rg, x, zc in NAMED:
    px, pz, py = peak_at(h_all, x, zc)
    pk.append(dict(이름=nm, 능선=rg, X=px, Z=pz, Y=py, 바다거리=int(dsea[pz, px])))
sad = []
for (a, b, nm) in ((0, 1, '서리–백설 안부'), (1, 2, '백설–빙등 안부'), (3, 4, 'C1 안부')):
    v, xz = crest_min(h_all, (pk[a]['X'], pk[a]['Z']), (pk[b]['X'], pk[b]['Z']))
    sad.append(dict(이름=nm, X=xz[0], Z=xz[1], Y=v, 깊이=f"{pk[a]['Y']-v} / {pk[b]['Y']-v}"))
# 3차 산맥–E1 고개, 고원 어깨
v, xz = crest_min(h_all, (4800, 1060), (pk[0]['X'], pk[0]['Z']))
sad.append(dict(이름='3차 산맥–서리봉 고개', X=xz[0], Z=xz[1], Y=v, 깊이=f"{pk[0]['Y']-v} (서리봉 쪽)"))
def shoulder(x0, x1, zc):
    seg = h_all[zc-4:zc+5, x0:x1].max(0)
    return int(seg.max())
nwtop = int(np.percentile(g0[1440:1520, 4700:4790], 95)); netop = int(np.percentile(g0[1420:1500, 5330:5420], 95))
OUT['봉우리'] = pk; OUT['안부'] = sad
OUT['고원어깨'] = dict(NW=dict(정상p95=nwtop, 어깨Y=int(h_all[1462:1482, 4808:4826].max()), 위치=[4815, 1470]),
                    NE=dict(정상p95=netop, 어깨Y=int(h_all[1442:1462, 5282:5300].max()), 위치=[5292, 1452]))
OUT['고원어깨']['NW']['차이'] = OUT['고원어깨']['NW']['정상p95']-OUT['고원어깨']['NW']['어깨Y']
OUT['고원어깨']['NE']['차이'] = OUT['고원어깨']['NE']['정상p95']-OUT['고원어깨']['NE']['어깨Y']
pkw = []
for x, zc, _ in CP['S0W']:
    px, pz, py = peak_at(h_all, x, zc, 8); pkw.append(dict(X=px, Z=pz, Y=py, 현황=int(g0[pz, px]), 바다거리=int(dsea[pz, px])))
OUT['화산북 구릉 제어점 실측'] = pkw

# ---------------- 동선 (최소 비용 경로) ----------------
WX0, WX1, WZ0, WZ1 = 4680, 5480, 940, 1700
A = h_all[WZ0:WZ1, WX0:WX1]; hh, ww = A.shape; N = hh*ww
idx = np.arange(N).reshape(hh, ww)
def pen(d):
    d = np.abs(d)
    return np.where(d <= 1, 0.0, np.where(d == 2, 3.0, 60.0*d))
S, Dd, C = [], [], []
blocked = sea[WZ0:WZ1, WX0:WX1]
for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
    dd = A[sb]-A[sa]; ok = ~(blocked[sa] | blocked[sb])
    c = 1.0+pen(dd)
    S += [idx[sa][ok], idx[sb][ok]]; Dd += [idx[sb][ok], idx[sa][ok]]; C += [c[ok], c[ok]]
G = coo_matrix((np.concatenate(C), (np.concatenate(S), np.concatenate(Dd))), shape=(N, N)).tocsr()
def node(x, zc): return (zc-WZ0)*ww+(x-WX0)
def leg(p, q):
    dist, pred = dijkstra(G, indices=node(*p), return_predecessors=True)
    path = []; n = node(*q)
    while n != node(*p) and n >= 0:
        path.append(n); n = pred[n]
    path.append(node(*p)); path = path[::-1]
    return [(int(i % ww+WX0), int(i//ww+WZ0), int(A.flat[i])) for i in path]
pkd = {p['이름']: (p['X'], p['Z']) for p in pk}
sd = {s['이름']: (s['X'], s['Z']) for s in sad}
WP1 = [('3차 끝 패드', (4752, 1257)), ('C1 서봉', pkd['C1 서봉']), ('C1 안부', sd['C1 안부']),
       ('C1 동봉', pkd['C1 동봉']), ('NE 고원 정상부', (5345, 1455))]
WP3 = [('NW 다리 남단(NW 고원)', (4752, 1378)), ('NW 고원 동쪽 가장자리', (4790, 1468)), ('C1 서봉', pkd['C1 서봉'])]
WP2 = [('C1 안부', sd['C1 안부']), ('백설봉(주봉)', pkd['백설봉(주봉)']), ('서리봉', pkd['서리봉']), ('3차 산맥–서리봉 고개', sd['3차 산맥–서리봉 고개']),
       ('3차 산맥길(Y224)', (4753, 1184))]
def route(wps, name):
    pts = []; legs = []
    for (na, a), (nb, b) in zip(wps[:-1], wps[1:]):
        p = leg(a, b)
        legs.append(dict(구간=f'{na} → {nb}', 길이=len(p)))
        pts += p if not pts else p[1:]
    ys = np.array([p[2] for p in pts]); st = np.abs(np.diff(ys))
    hist = {str(i) if i < 3 else '3+': int(((st == i) if i < 3 else (st >= 3)).sum()) for i in range(4)}
    # 사다리·계단 구간(인접 단차 ≥3): 연속 묶음
    lad = []; i = 0
    while i < len(st):
        if st[i] >= 3:
            j = i
            while j+1 < len(st) and (st[j+1] >= 3 or (j+2 < len(st) and st[j+2] >= 3)):
                j += 1
            lad.append(dict(시작=list(pts[i]), 끝=list(pts[j+1]), 높이차=int(abs(pts[j+1][2]-pts[i][2])), 칸=int(j-i+1)))
            i = j+1
        else:
            i += 1
    return dict(이름=name, 경유=[dict(이름=n, X=int(p[0]), Z=int(p[1]), Y=int(h_all[p[1], p[0]])) for n, p in wps], 구간=legs,
                길이=len(pts), 단차분포=hist, 최대단차=int(st.max()), 최대단차_사다리구간제외=int(st[st < 3].max(initial=0)),
                사다리계단구간_B단계=lad, 좌표=[list(p) for p in pts])
R1 = route(WP1, '주 동선 1: 3차 끝 패드 → (다리 골짜기 동쪽 사면) → C1 서봉 → C1 안부 → C1 동봉 → NE 고원 어깨 → NE 정상')
R3 = route(WP3, '보조 동선 3: NW 다리 남단 → NW 고원 동쪽 가장자리 → NW 어깨 → C1 서봉')
R2 = route(WP2, '주 동선 2: C1 안부 → 분지 → 백설봉 남릉 → 백설봉 → 서리봉 → 3차 산맥 고개 → 산맥길')
LOOK = [dict(이름='백설봉 정상 전망', X=pkd['백설봉(주봉)'][0], Z=pkd['백설봉(주봉)'][1], 볼거리='북쪽 바다·동쪽 대각 해안·남쪽 분지와 세 고원'),
        dict(이름='C1 동봉 전망', X=pkd['C1 동봉'][0], Z=pkd['C1 동봉'][1], 볼거리='NW·NE 고원 북면, CENTRAL 북벽, 분지'),
        dict(이름='빙등봉 북동 꼬리 어깨 전망', X=5338, Z=1010, 볼거리='북동 대각 해안·분지 배수 골 어귀·NE 고원 북벽')]
SHEL = [dict(이름='중곡 머리 암벽 아래 (동굴 후보)', X=5036, Z=1000, 비고='서리–백설 안부 북쪽 골짜기 머리. 바람을 막는 북향 암벽'),
        dict(이름='C1 북쪽 발치 골 어귀 (은신처 후보)', X=4993, Z=1318, 비고='C1 북사면 작은 골이 분지에 닿는 곳. 분지에서 보이지 않는 오목'),
        dict(이름='3차 산맥–서리봉 고개 남쪽 바위턱 (은신처 후보)', X=sd['3차 산맥–서리봉 고개'][0]+12, Z=sd['3차 산맥–서리봉 고개'][1]+30, 비고='고개 바로 아래 남향 턱')]
for L in LOOK + SHEL:
    L['Y'] = int(h_all[L['Z'], L['X']])
DONG = dict(설명='03-1A 3차 설계 높이장(03-1A_설계높이.npy) 위의 최소 비용 경로. 4방향 이동, 인접 단차 1=0, 2=+3, 3 이상=+60×단차 벌점. '
                 '길 블록은 B 단계에서 놓는다. 사다리계단구간_B단계는 고원 어깨처럼 B에서 계단·사다리로 처리할 곳.',
            동선=[R1, R2, R3], 전망지점=LOOK, 은신처동굴후보=SHEL)
(ED/'03-1A_동선.json').write_text(json.dumps(DONG, ensure_ascii=False, indent=1), encoding='utf8')
OUT['동선요약'] = [{k: v for k, v in r.items() if k != '좌표'} for r in (R1, R2, R3)]
OUT['전망지점'] = LOOK; OUT['은신처동굴후보'] = SHEL
(ED/'03-1A_설계수치.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
print(json.dumps({k: v for k, v in OUT.items() if k not in ('보존마스크_대조',)}, ensure_ascii=False, indent=1, default=int)[:12000])

# ======================= 그림 =======================
FONT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 16); FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 12)
STOPS = np.array([[0, 70, 120, 90], [0.12, 105, 145, 88], [0.3, 140, 140, 105], [0.5, 165, 160, 150], [0.68, 215, 215, 222], [1, 252, 252, 255]])
def colorize(h, sl=(slice(None), slice(None)), st=1):
    hh_ = h[sl][::st, ::st].astype(float)
    gz, gx = np.gradient(hh_)
    shade = np.clip(0.9-0.07*gx/st*st-0.09*gz, 0.4, 1.3)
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

def plan_full(h, name, title):
    st = 3; rgb = colorize(h, st=st); hs = h[::st, ::st]
    contours(rgb, hs, 80, 20, 100)
    pmm = (pres & ~sea)[::st, ::st]; pe = pmm ^ ndi.binary_erosion(pmm)
    rgb[pe] = [150, 30, 170]
    ch = (h != g0)[::st, ::st]; ce = ch ^ ndi.binary_erosion(ch)
    rgb[ce] = [220, 30, 30]
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    can = Image.new('RGB', (im.width, im.height+64), (250, 250, 248)); can.paste(im, (0, 34)); d = ImageDraw.Draw(can)
    d.text((6, 6), title, fill=(20, 20, 20), font=FONT)
    for x in range(0, W, 500):
        d.text((x/st+2, 34+im.height+4), f'X{x}', fill=(0, 0, 0), font=FS)
    for zc in range(0, H, 500):
        d.text((4, 34+zc/st), f'Z{zc}', fill=(0, 0, 0), font=FS)
    d.text((6, 34+im.height+22), '등고선 20(굵은 선 100) · 보라 윤곽=보존 마스크 · 빨강 윤곽=설계 변경 범위', fill=(60, 0, 80), font=FS)
    can.save(PV/name)

CZ = (slice(650, 1750), slice(4450, 5850))
def plan_zoom(h, name, title, routes=None, marks=None, flatmask=None):
    rgb = colorize(h, CZ); hs = h[CZ]
    contours(rgb, hs, 70, 10, 50)
    pmm = (pres & ~sea)[CZ]; rgb[pmm] = rgb[pmm]*0.72+np.array([150, 60, 190])*0.28
    if flatmask is not None:
        fm = flatmask[CZ]; rgb[fm] = rgb[fm]*0.4+np.array([255, 140, 0])*0.6
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); d = ImageDraw.Draw(im)
    x0, z0 = CZ[1].start, CZ[0].start
    if routes:
        for r, col in routes:
            p = [(q[0]-x0, q[1]-z0) for q in r['좌표']]
            d.line(p, fill=col, width=4)
            for L in r['사다리계단구간_B단계']:
                d.ellipse([L['시작'][0]-x0-7, L['시작'][1]-z0-7, L['시작'][0]-x0+7, L['시작'][1]-z0+7], outline=(0, 0, 0), width=3)
    if marks:
        for (x, zc, lb, col, shape) in marks:
            px_, pz_ = x-x0, zc-z0
            if shape == 'tri':
                d.polygon([(px_, pz_-9), (px_-8, pz_+6), (px_+8, pz_+6)], fill=col, outline=(0, 0, 0))
            elif shape == 'sq':
                d.rectangle([px_-6, pz_-6, px_+6, pz_+6], fill=col, outline=(0, 0, 0))
            else:
                d.ellipse([px_-6, pz_-6, px_+6, pz_+6], fill=col, outline=(0, 0, 0))
            d.text((px_+10, pz_-8), lb, fill=(0, 0, 0), font=FS, stroke_width=2, stroke_fill=(255, 255, 255))
    for x in range(4500, CZ[1].stop, 100):
        d.line([(x-x0, 0), (x-x0, 8)], fill=(0, 0, 0)); d.text((x-x0+2, 2), str(x), fill=(0, 0, 0), font=FS)
    for zc in range(700, CZ[0].stop, 100):
        d.line([(0, zc-z0), (8, zc-z0)], fill=(0, 0, 0)); d.text((10, zc-z0-8), str(zc), fill=(0, 0, 0), font=FS)
    can = Image.new('RGB', (im.width, im.height+60), (250, 250, 248)); can.paste(im, (0, 34)); dd = ImageDraw.Draw(can)
    dd.text((6, 6), title, fill=(20, 20, 20), font=FONT)
    return can, dd, im.height

plan_full(g0, '03-1A_현황_평면고도.png', '03-1A 현황 평면 고도도 (작업장 월드 판독)')
plan_full(h_all, '03-1A_설계_평면고도.png', '03-1A 3차 설계 평면 고도도 — 핵심층+확장층 (C1 어깨안, 툰드라 북면 변경 0)')
can, dd, ih = plan_zoom(h_all, '', '03-1A 3차 핵심층 확대 평면 고도도 (등고선 10, 굵은 선 50) — 보라=보존 마스크')
can.save(PV/'03-1A_설계_평면고도_핵심층.png')
can, dd, ih = plan_zoom(h_2, '', '참고: 2차 핵심층 (주황=평면 판 지표 해당 칸)', flatmask=planarity(h_2, (h_2 != g0) & (XX >= 4700))[1] & (h_2 != g0))
can.save(PV/'03-1A_2차_평면고도_핵심층_비교.png')
marks = [(p['X'], p['Z'], f"{p['이름']} Y{p['Y']}", (255, 255, 255), 'tri') for p in pk] + \
        [(s['X'], s['Z'], f"{s['이름']} Y{s['Y']}", (200, 200, 200), 'dot') for s in sad] + \
        [(L['X'], L['Z'], L['이름'], (255, 220, 0), 'sq') for L in LOOK] + \
        [(L['X'], L['Z'], L['이름'], (40, 40, 40), 'dot') for L in SHEL]
can, dd, ih = plan_zoom(h_all, '', '03-1A 3차 동선 평면도 — 빨강=주 동선 1(패드→C1→NE), 파랑=주 동선 2(C1→백설봉→서리봉→산맥길), 주황=보조 3(NW 고원→어깨→C1)',
                        routes=[(R1, (220, 30, 30)), (R2, (30, 70, 220)), (R3, (230, 120, 0))], marks=marks)
dd.text((6, 34+ih+6), '△봉우리 ●안부(회색) ■전망 지점(노랑) ●은신처·동굴 후보(검정) ○검은 원=사다리·계단 구간(B 단계)', fill=(0, 0, 0), font=FS)
dd.text((6, 34+ih+24), f"동선1 최대 단차(사다리 제외) {R1['최대단차_사다리구간제외']}, 단차분포 {R1['단차분포']} · 동선2 최대 단차(사다리 제외) {R2['최대단차_사다리구간제외']}, 단차분포 {R2['단차분포']}", fill=(0, 0, 0), font=FS)
can.save(PV/'03-1A_동선_평면도.png')

def diffmap():
    st = 3
    dd_ = (h_all-g0)[::st, ::st]
    base = colorize(g0, st=st)*0.35+170; rgb = base.copy()
    up = dd_ > 0; dn = dd_ < 0
    t = np.clip(dd_/150, 0, 1)[..., None]; rgb[up] = (base*(1-t)+np.array([200, 30, 30])*t)[up]
    t = np.clip(-dd_/60, 0, 1)[..., None]; rgb[dn] = (base*(1-t)+np.array([30, 60, 210])*t)[dn]
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    can = Image.new('RGB', (im.width, im.height+40), (250, 250, 248)); can.paste(im, (0, 34)); d = ImageDraw.Draw(can)
    d.text((6, 6), '03-1A 3차 설계 변화량 (빨강=올림 최대 +150, 파랑=깎음 최대 −60, 회색 격자=리전 512)', fill=(20, 20, 20), font=FONT)
    for rx in range(12):
        d.line([(rx*512/st, 34), (rx*512/st, 34+im.height)], fill=(150, 150, 150))
        for rz in range(4):
            d.text((rx*512/st+3, 34+rz*512/st+2), f'r.{rx}.{rz}', fill=(90, 90, 90), font=FS)
    for rz in range(4):
        d.line([(0, 34+rz*512/st), (im.width, 34+rz*512/st)], fill=(150, 150, 150))
    can.save(PV/'03-1A_설계_변화량.png')
diffmap()

# ---------------- 단면 ----------------
def coast_std(dd_):
    return np.where(dd_ < 25, 63+4*dd_/25, 67+16*np.clip((dd_-25)/150, 0, 1))
def section(name, title, axis, at, rng_, series, notes=()):
    Wp, Hp = 1400, 460; L, R, T, B = 60, 20, 44, 56
    can = Image.new('RGB', (Wp, Hp), (252, 252, 250)); d = ImageDraw.Draw(can)
    a0, a1 = rng_
    def px(a): return L+(a-a0)/(a1-a0)*(Wp-L-R)
    def py(y): return T+(320-y)/(320-40)*(Hp-T-B)
    for y in range(40, 321, 20):
        d.line([(L, py(y)), (Wp-R, py(y))], fill=(230, 230, 230)); d.text((8, py(y)-7), f'Y{y}', fill=(90, 90, 90), font=FS)
    for a in range((a0//100+1)*100, a1, 100):
        d.line([(px(a), T), (px(a), Hp-B)], fill=(238, 238, 238)); d.text((px(a)-16, Hp-B+4), f'{"Z" if axis == "x" else "X"}{a}', fill=(90, 90, 90), font=FS)
    idx = np.arange(a0, a1)
    prof = (lambda h: h[idx, at]) if axis == 'x' else (lambda h: h[at, idx])
    sm = prof(sea); pmk = prof(pres); band = prof(dsea) < 175
    for i, a in enumerate(idx):
        if sm[i]:
            d.line([(px(a), py(62)), (px(a), py(max(prof(g0)[i], 40)))], fill=(170, 195, 240))
        elif pmk[i]:
            d.line([(px(a), Hp-B-6), (px(a), Hp-B)], fill=(150, 30, 170))
        if band[i] and not sm[i]:
            d.line([(px(a), Hp-B-12), (px(a), Hp-B-8)], fill=(230, 160, 0))
    cap = coast_std(prof(dsea))
    pts = [(px(a), py(cap[i])) for i, a in enumerate(idx) if band[i] and not sm[i]]
    for i in range(0, len(pts)-1, 5):
        d.line([pts[i], pts[i+1]], fill=(230, 160, 0), width=1)
    for h, col, wdt, lb in series:
        p = prof(h); d.line([(px(a), py(int(p[i]))) for i, a in enumerate(idx)], fill=col, width=wdt)
    d.text((L, 8), title, fill=(10, 10, 10), font=FONT)
    lx = L; yy = 28
    for h, col, wdt, lb in list(series) + [(None, (230, 160, 0), 2, '2.7 해안 띠(바다 175 안) 상한·띠 표시'), (None, (150, 30, 170), 3, '보존 마스크'), (None, (170, 195, 240), 3, '바다')]:
        d.line([(lx, yy+8), (lx+22, yy+8)], fill=col, width=3); d.text((lx+26, yy), lb, fill=(30, 30, 30), font=FS); lx += 26+11*len(lb)+16
    for (a, y, txt) in notes:
        d.text((px(a)-20, py(y)-20), txt, fill=(150, 0, 0), font=FS)
    can.save(PV/name)

S3 = [(g0, (120, 120, 120), 2, '현황'), (h_2, (90, 170, 90), 1, '2차 설계(참고)'), (h_all, (200, 30, 30), 2, '3차 설계')]
section('03-1A_단면_X5150_E1.png', '남북 단면 X=5150 — 북쪽 해안 → E1 주능선(백설봉 동쪽 어깨) → 분지 → C1 → CENTRAL', 'x', 5150, (450, 1700), S3)
section('03-1A_단면_X5092_백설봉.png', '남북 단면 X=5092 — 백설봉(주봉) 정상 통과', 'x', 5092, (400, 1700), S3)
section('03-1A_단면_X5400_E1동.png', '남북 단면 X=5400 — 빙등봉 동쪽 꼬리 → 분지 배수 골 → NE 고원', 'x', 5400, (600, 1750), S3)
section('03-1A_단면_Z1420_C1동서.png', '동서 단면 Z=1420 — NW 고원 → C1 (서봉·안부·동봉) → NE 고원', 'z', 1420, (4550, 5650), S3)
section('03-1A_단면_Z1470_C1어깨.png', '동서 단면 Z=1470 — C1 양끝 어깨(고원 벽 접촉)', 'z', 1470, (4550, 5650), S3)
section('03-1A_단면_Z1130_E1동서.png', '동서 단면 Z=1130 — 3차 산맥 → 고개 → 서리봉·백설봉·빙등봉 남쪽 어깨', 'z', 1130, (4500, 5800), S3)
section('03-1A_단면_Z1080_E1마루.png', '동서 단면 Z=1080 — E1 주능선 마루 근처(봉우리·안부)', 'z', 1080, (4500, 5800), S3)
section('03-1A_단면_Z1300_다리골짜기.png', '동서 단면 Z=1300 — NW 다리 골짜기 → 분지 바닥 (열림 확인)', 'z', 1300, (4550, 5650), S3)
section('03-1A_단면_X1200_화산북.png', '남북 단면 X=1200 — 화산 북쪽 구릉(확장층)', 'x', 1200, (0, 1300), S3)
section('03-1A_단면_X1300_화산북봉.png', '남북 단면 X=1300 — 화산 북쪽 구릉 최고 구간·지릉', 'x', 1300, (0, 1300), S3)
section('03-1A_단면_X2800_황혼북만.png', '남북 단면 X=2800 — 황혼 북쪽 만 해안(깎기만, 만 유지)', 'x', 2800, (300, 1600), S3)
section('03-1A_단면_X3750_툰드라북.png', '남북 단면 X=3750 — 툰드라 북면(암반 해안 유지, 지형 변경 0)', 'x', 3750, (0, 1300), S3)

# ---------------- 조감 ----------------
def oblique(h, sl, view, st=2, vs=1.5, elev=0.55):
    """view: 보는 방향(관찰자 → 장면) 단위벡터 (vx, vz). 먼 곳을 먼저 그린다."""
    hs = h[sl][::st, ::st].astype(float); rgb = colorize(h, sl, st)
    hh_, ww_ = hs.shape
    zi, xi = np.mgrid[0:hh_, 0:ww_].astype(float)
    vx, vz = view; nrm = np.hypot(vx, vz); vx, vz = vx/nrm, vz/nrm
    depth = xi*vx+zi*vz
    u = xi*(-vz)+zi*vx
    sx = (u-u.min()).astype(int)
    sy = -depth*elev - hs/st*vs
    sy = (sy-sy.min()).astype(int)+10
    img = np.full((sy.max()+40, sx.max()+3, 3), 236, np.uint8)
    order = np.argsort(-depth.ravel(), kind='stable')
    sxo, syo = sx.ravel()[order], sy.ravel()[order]
    co = np.clip(rgb.reshape(-1, 3)[order], 0, 255)
    # 먼 곳부터, 각 칸은 아래로 세로 막대 14픽셀(칸 단위로 묶어 순서대로 덮어씀 → 가림 처리)
    ys_all = syo[:, None]+np.arange(14)[None, :]
    xs_all = np.repeat(sxo[:, None], 14, 1)
    cols = np.uint8(np.clip(co[:, None, :]*(1-0.025*np.arange(14))[None, :, None], 0, 255))
    ys_all = np.clip(ys_all, 0, img.shape[0]-1).ravel(); xs_all = xs_all.ravel(); cols = cols.reshape(-1, 3)
    img[ys_all, xs_all] = cols                  # 순서가 먼 곳→가까운 곳이므로 나중 것이 덮는다
    img[ys_all, np.clip(xs_all+1, 0, img.shape[1]-1)] = cols
    return Image.fromarray(img)

def obl_pair(sl, view, name, title, st=2, labels=None):
    a = oblique(g0, sl, view, st); b = oblique(h_all, sl, view, st)
    can = Image.new('RGB', (max(a.width, b.width), a.height+b.height+70), (250, 250, 248))
    can.paste(a, (0, 30)); can.paste(b, (0, a.height+66))
    d = ImageDraw.Draw(can)
    d.text((8, 6), f'{title} — 위: 현황', fill=(0, 0, 0), font=FONT)
    d.text((8, a.height+40), '아래: 3차 설계(핵심층+확장층)', fill=(0, 0, 0), font=FONT)
    can.save(PV/name)

CORE_SL = (slice(560, 1760), slice(4400, 5900))
obl_pair(CORE_SL, (-1, 1), '03-1A_조감_핵심층_북동에서.png', '03-1A 핵심층 조감: 북동 바다 위에서 남서쪽을 봄 (X4400–5900, Z560–1760)')
obl_pair(CORE_SL, (1, 1), '03-1A_조감_핵심층_북서에서.png', '03-1A 핵심층 조감: 북서(툰드라 쪽 바다 위)에서 남동쪽을 봄')
obl_pair((slice(560, 2047), slice(4400, 5900)), (0, -1), '03-1A_조감_바람마을에서_북쪽.png',
         '03-1A 조감: 남쪽 바람마을(Z2047 쪽)에서 북쪽을 봄 — 앞쪽 고원 사이로 C1·분지·E1')
obl_pair((slice(0, 1500), slice(0, 6000)), (0, 1), '03-1A_조감_전체_북쪽에서.png', '03-1A 전체 조감: 북쪽 바다 위에서 남쪽을 봄 (X0–6000, Z0–1500)', st=4)
obl_pair((slice(0, 2047), slice(0, 6000)), (1, 1), '03-1A_조감_북서에서.png', '03-1A 전체 조감: 북서에서 남동쪽을 봄 (X0–6000, Z0–2047)', st=4)
obl_pair((slice(0, 2047), slice(0, 6000)), (-1, 1), '03-1A_조감_북동에서.png', '03-1A 전체 조감: 북동에서 남서쪽을 봄 (X0–6000, Z0–2047)', st=4)
obl_pair((slice(150, 1000), slice(200, 1900)), (0.3, 1), '03-1A_조감_화산북_북쪽에서.png', '03-1A 확장층 조감: 화산 북쪽 구릉, 북쪽 바다에서 봄', st=2)
obl_pair((slice(300, 1200), slice(1950, 3550)), (0, 1), '03-1A_조감_황혼북만_북쪽에서.png', '03-1A 확장층 조감: 황혼 북쪽 만 해안, 북쪽에서 봄', st=2)
print('그림 완료')
