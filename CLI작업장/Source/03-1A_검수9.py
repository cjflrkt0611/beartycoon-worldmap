"""03-1B 9차 설계 검수·동선 (03-1A_검수8.py를 9차용으로 고침). 월드는 열지 않는다.
입력: Editing/03-1A_현황.npz, 03-1A_설계높이_9차.npy, 8차(비교), 03-1A_보존마스크3.npz, 03-1A_설계7_보조.npz, 03-1A_설계9_보조.npz, 03-1A_탐험_9차.json
출력: Editing/03-1A_동선_9차.json, Editing/03-1A_설계수치_9차.json
동선 1–4는 8차와 같은 경유점으로 9차 높이장에서 다시 찾는다. 산책로 5는 주 등산로와 겹치는 앞부분을 합쳐 '남쪽 전망 턱 → 마루 → 서쪽 전망 턱 → 북봉 안부 → 북봉'으로 줄인다.
주 등산로·샛길 ①②는 설계가 놓은 노면 좌표를 그대로 검사한다(검수 동선에 포함).
실행: python -I Source/03-1A_검수9.py"""
from pathlib import Path
import json
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra, connected_components, breadth_first_order

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
z = np.load(ED/'03-1A_현황.npz')
g0 = z['ground'].astype(np.int32); sea = z['sea']
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names'])
M = [pm[f'm{i}'] for i in range(len(names))]
PLAT = M[7]
h8 = np.load(ED/'03-1A_설계높이_9차.npy').astype(np.int32)            # 아래 코드의 h8 = 9차 높이장, h7 = 8차(비교)
h7 = np.load(ED/'03-1A_설계높이_8차.npy').astype(np.int32)
A7 = np.load(ED/'03-1A_설계7_보조.npz'); A8 = np.load(ED/'03-1A_설계9_보조.npz')
EXP = json.loads((ED/'03-1A_탐험_9차.json').read_text(encoding='utf8'))
D7 = json.loads((ED/'03-1A_설계수치_설계7.json').read_text(encoding='utf8'))
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
RANGE = A8['range']; RZ = A8['range_zone']
CLIFF = (A7['face_c'] | A7['face_s']) & ~ndi.binary_dilation(RANGE, iterations=2)
CLIFFZ = ndi.binary_dilation(CLIFF, iterations=3) | (A7['talus'] & ~RANGE)
OUT = {}
d8 = (h8 != g0) & ~sea; d87 = h8 != h7
EXC = M[8] | M[10]                                          # 이번에 푼 마스크(능선띠·칼날 원판)
presx = pres & ~EXC
def regions(m):
    zz, xx = np.nonzero(m)
    rr, cnt = np.unique((zz//512)*100+(xx//512), return_counts=True)
    return {f'r.{v % 100}.{v//100}.mca': int(n) for v, n in sorted(zip(rr, cnt), key=lambda t: (t[0]//100, t[0] % 100))}
OUT['리전_9차전체(원지반 대비)'] = regions(d8 | A7['beach_r'] | A7['beach_s'])
OUT['리전_8차대비_새로바뀐'] = regions(d87)
OUT['검수'] = dict(변경칸_원지반대비=int(d8.sum()), 변경칸_8차대비=int(d87.sum()), 보존마스크안_변경_푼마스크제외=int((d8 & presx).sum()),
                 m8_능선띠_변경=int((d87 & M[8]).sum()), m10_칼날원판_변경=int((d87 & M[10]).sum()),
                 고원정상Y222이상_변경=int((d8 & (g0 >= 222) & PLAT).sum()), 바다칸_변경=int((d8 & sea).sum()),
                 허용리전밖_변경=int((d8 & (ZZ >= 2048)).sum()), 화산북_황혼북_8차대비변경=int((d87 & (XX < 3500)).sum()))
# 최고 높이(변경 범위 = 원지반과 다른 칸 중 푼 마스크 밖 보존 칸 제외)
chm = d8 & ~presx
i = np.argmax(np.where(chm, h8, -1)); OUT['변경범위_최고'] = dict(X=int(i % W), Z=int(i//W), Y=int(h8.flat[i]), 기준=240, 통과=bool(h8.flat[i] <= 240))
core = XX >= 4400
i = np.argmax(np.where(chm & core, h8, -1)); OUT['핵심층·산계_최고'] = dict(X=int(i % W), Z=int(i//W), Y=int(h8.flat[i]))
def box_low(h):
    b = h[1150:1500, 4850:5300]
    return dict(Y100이하_비율=round(float((b <= 100).mean()*100), 1), 중앙값=float(np.median(b)))
OUT['분지_X4850-5300_Z1150-1500'] = {'8차': box_low(h7), '9차': box_low(h8)}
def slope8(h):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    return np.hypot(gx, gz)
nearfix = ndi.binary_dilation(presx | sea, iterations=5)
s8, s7 = slope8(h8), slope8(h7)
def one(s, mm):
    v = s[mm]; n = max(len(v), 1)
    return {'칸': int(len(v)), '1:3보다 완만(%)': round(float((v <= 1/3).sum()/n*100), 1), '1:3–1:2(%)': round(float(((v > 1/3) & (v <= 1/2)).sum()/n*100), 1),
            '1:2–1:1.2(%)': round(float(((v > 1/2) & (v <= 1/1.2)).sum()/n*100), 1), '1:1.2보다 가파름(칸)': int((v > 1/1.2).sum())}
A8o = np.load(ED/'03-1A_설계8_보조.npz')
MEAS = (A8o['range_zone'] | A8o['ne_shoulder'] | A8['ne_shoulder']) & ~nearfix          # 8차와 같은 범위(산계 구역 + NE 어깨)
FB = A8['faceband']; CB = A8['coastband']
OUT['경사_8블록'] = {'핵심층 변경칸(산계 제외, 절벽 띠 제외)': one(s8, d8 & core & ~nearfix & ~CLIFFZ & ~RZ),
                   '산계+NE 9차(마스크 5칸 밖)': one(s8, MEAS), '산계+NE 8차(같은 칸)': one(s7, MEAS),
                   '산계+NE 9차, 바위 턱 면 5칸·해안 띠 제외': one(s8, MEAS & ~FB & ~CB), '산계+NE 8차, 같은 칸': one(s7, MEAS & ~FB & ~CB),
                   '9차 구역 중 8차 범위 밖(패드 남동쪽 등)': one(s8, RZ & ~MEAS & ~nearfix),
                   '9차 구역 중 8차 범위 밖, 턱 면 5칸·해안 띠 제외': one(s8, RZ & ~MEAS & ~nearfix & ~FB & ~CB),
                   '같은 칸 8차': one(s7, RZ & ~MEAS & ~nearfix & ~FB & ~CB)}
st12 = (s8 > 1/1.2) & RZ & ~MEAS & ~nearfix & ~FB & ~CB
lb_, n_ = ndi.label(ndi.binary_dilation(st12, iterations=3))
OUT['8차범위밖_1:1.2초과_무리'] = sorted([[int(XX[lb_ == k].mean()), int(ZZ[lb_ == k].mean()), int((st12 & (lb_ == k)).sum())] for k in range(1, n_+1)], key=lambda t: -t[2])[:10]
fp_ = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
OUT['함정골_위치'] = [[int(x), int(zc)] for zc, x in zip(*np.nonzero((ndi.grey_closing(h8, footprint=fp_)-h8 > 6) & d8 & ~A7['canyon']))][:10]
def steps(h, m):
    a0 = np.abs(np.diff(h, axis=0)); a1 = np.abs(np.diff(h, axis=1))
    m0 = (m[:-1] | m[1:]) & ~(CLIFFZ[:-1] | CLIFFZ[1:]) & ~(presx[:-1] | presx[1:]) & ~(sea[:-1] | sea[1:])
    m1 = (m[:, :-1] | m[:, 1:]) & ~(CLIFFZ[:, :-1] | CLIFFZ[:, 1:]) & ~(presx[:, :-1] | presx[:, 1:]) & ~(sea[:, :-1] | sea[:, 1:])
    v = np.concatenate([a0[m0], a1[m1]]); n = max(len(v), 1)
    return {'쌍': int(len(v)), '0–1(%)': round(float((v <= 1).sum()/n*100), 3), '2': int((v == 2).sum()), '3': int((v == 3).sum()), '4이상': int((v >= 4).sum())}
dice = ndi.distance_transform_edt(~A8['ice'])
OUT['인접단차'] = {'핵심층 8차 변경칸(절벽 띠·마스크 제외)': steps(h8, d8 & core), '그중 8차대비 새로 바뀐 칸': steps(h8, d87 & core),
                 '그중 칼날 얼음 60 밖': steps(h8, d87 & core & (dice > 60)), '핵심층 7차(같은 방식)': steps(h7, (h7 != g0) & core)}
fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
ts = (ndi.grey_closing(h8, footprint=fp)-h8 > 6) & d8 & ~A7['canyon']
OUT['함정골(변경칸, 협곡 제외)'] = int(ts.sum())
def escape(h, box, climb=1):
    zs, xs = box; a = h[zs, xs]; hh, ww = a.shape; N = hh*ww; idx = np.arange(N).reshape(hh, ww); src, dst = [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            ok = (a[q]-a[p]) <= climb; src.append(idx[q][ok]); dst.append(idx[p][ok])
    ex = np.zeros((hh, ww), bool); ex[0, :] = ex[-1, :] = ex[:, 0] = ex[:, -1] = True; ex |= sea[zs, xs]
    src.append(np.full(int(ex.sum()), N)); dst.append(idx[ex])
    G = coo_matrix((np.ones(sum(len(v) for v in src), np.int8), (np.concatenate(src), np.concatenate(dst))), shape=(N+1, N+1)).tocsr()
    r = np.zeros(N+1, bool); r[breadth_first_order(G, N, directed=True, return_predecessors=False)] = True
    return r[:N].reshape(hh, ww)
esc = {}
for nm, box in (('핵심·산계', (slice(250, 1780), slice(4440, 6000))), ('화산북', (slice(200, 950), slice(200, 1850))), ('황혼북', (slice(350, 1100), slice(2000, 3500)))):
    esc[nm] = int((~escape(h8, box) & d8[box] & ~sea[box]).sum())
OUT['빠지면못나오는칸(오르기1)'] = esc
BC = (slice(250, 1780), slice(4440, 6000))
def graph(a, blocked, up=1, down=1):
    hh, ww = a.shape; N = hh*ww; idx = np.arange(N).reshape(hh, ww); S, D = [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            dd = a[q]-a[p]; ok = (dd <= up) & (dd >= -down) & ~blocked[p] & ~blocked[q]
            S.append(idx[p][ok]); D.append(idx[q][ok])
    return coo_matrix((np.ones(sum(len(v) for v in S), np.int8), (np.concatenate(S), np.concatenate(D))), shape=(N, N)).tocsr()
conn = {}
blk = (presx & ~M[9] | sea)[BC]
for nm, (up, dn) in (('엄격: 오르기1·내리기1', (1, 1)), ('오르기1·내리기3, 강한 연결', (1, 3))):
    _, lab = connected_components(graph(h8[BC], blk, up, dn), directed=True, connection='strong'); lab = lab.reshape(blk.shape)
    big = lab[1045-BC[0].start, 5079-BC[1].start]
    for tag, mch in (('변경칸(절벽 띠 제외)', d8[BC] & ~blk & ~CLIFFZ[BC] & (XX[BC] >= 4440)), ('변경칸 전체', d8[BC] & ~blk & (XX[BC] >= 4440)),
                     ('산계 구역 바뀐 칸', RANGE[BC] & ~blk)):
        conn[f'{nm} / {tag}'] = dict(칸=int(mch.sum()), 큰성분비율=round(float((lab[mch] == big).mean()*100), 3))
OUT['연결성'] = conn
# ---------------- 언덕·안부 ----------------
def peak_at(h, x, zc, r=20):
    sub = h[zc-r:zc+r+1, x-r:x+r+1]; i = np.unravel_index(np.argmax(sub), sub.shape)
    return int(x-r+i[1]), int(zc-r+i[0]), int(sub.max())
def crest_min(h, p, q, r=10):
    n = int(np.hypot(q[0]-p[0], q[1]-p[1])); best = (1e9, None)
    for t in np.linspace(0.15, 0.85, max(n//3, 3)):
        x = int(p[0]+(q[0]-p[0])*t); zc = int(p[1]+(q[1]-p[1])*t)
        v = int(h[zc-r:zc+r+1, x-r:x+r+1].max())
        if v < best[0]: best = (v, (x, zc))
    return best
NAMED = [('설산 마루(새 최고)', 4813, 940), ('북봉', 4773, 745), ('동릉 봉', 4895, 1000), ('백설 마루', 5090, 1040), ('서리 언덕', 4955, 1036), ('빙등 언덕', 5240, 1050),
         ('북쪽 턱 언덕 1', 5000, 922), ('북쪽 턱 언덕 2', 5170, 905), ('북동 턱 언덕', 5318, 925), ('북쪽 아래턱 언덕', 5080, 800), ('남서 턱 언덕', 4930, 1172),
         ('남동 턱 언덕', 5212, 1182), ('C1 동 언덕', 5108, 1432), ('C1 서 언덕', 4885, 1480), ('C1 동끝 둔덕', 5240, 1468)]
pk = [dict(이름=nm, X=px, Z=pz, Y=py) for nm, x, zc in NAMED for (px, pz, py) in [peak_at(h8, x, zc)]]
pkd = {p['이름']: (p['X'], p['Z']) for p in pk}
sad = []
for a_, b_, nm in (('북봉', '설산 마루(새 최고)', '북봉–마루 안부'), ('설산 마루(새 최고)', '서리 언덕', '마루–서리 언덕 지릉 고개'), ('서리 언덕', '백설 마루', '서리–백설 안부'),
                   ('백설 마루', '빙등 언덕', '백설–빙등 안부'), ('C1 서 언덕', 'C1 동 언덕', 'C1 안부'), ('백설 마루', 'C1 동 언덕', '몸체–C1 줄기 안부')):
    v, xz = crest_min(h8, pkd[a_], pkd[b_]); sad.append(dict(이름=nm, X=xz[0], Z=xz[1], Y=v))
OUT['언덕'] = pk; OUT['안부'] = sad
# ---------------- 동선 ----------------
WX0, WX1, WZ0, WZ1 = 4600, 5800, 560, 1700
A2 = h8[WZ0:WZ1, WX0:WX1]; hh, ww = A2.shape; N = hh*ww; idx = np.arange(N).reshape(hh, ww)
s_loc = s8[WZ0:WZ1, WX0:WX1]; blocked = sea[WZ0:WZ1, WX0:WX1]
def pen(d):
    d = np.abs(d); return np.where(d <= 1, 0.0, np.where(d == 2, 600.0, 2000.0*d))
S, Dd, C = [], [], []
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
    sub = h8[z0:z1, x0:x1]; i = np.unravel_index(np.argmin(np.where(sea[z0:z1, x0:x1], 999, sub)), sub.shape)
    return (int(x0+i[1]), int(z0+i[0]))
D7R = json.loads((ED/'03-1A_동선_7차.json').read_text(encoding='utf8'))
NWt = tuple(D7R['동선'][3]['경유'][-1][k] for k in ('X', 'Z'))
basinW = lowest(4880, 4980, 1300, 1400); basinE = lowest(5180, 5280, 1280, 1380)
P3b = tuple(D7R['동선'][2]['경유'][-1][k] for k in ('X', 'Z'))
WP1 = [('3차 끝 패드', (4752, 1257)), ('다리 골짜기 동쪽', (4830, 1320)), ('서쪽 분지(NW 벽 앞)', basinW), ('C1 서 언덕', pkd['C1 서 언덕']),
       ('C1 안부', (sad[4]['X'], sad[4]['Z'])), ('C1 동 언덕', pkd['C1 동 언덕'])]
WP2 = [('C1 동 언덕', pkd['C1 동 언덕']), ('몸체–C1 줄기 안부', (sad[5]['X'], sad[5]['Z'])), ('남동 턱 언덕', pkd['남동 턱 언덕']),
       ('백설 마루', pkd['백설 마루']), ('북쪽 턱 언덕 2', pkd['북쪽 턱 언덕 2']), ('북쪽 아래턱 언덕', pkd['북쪽 아래턱 언덕']),
       ('북쪽 턱 언덕 1', pkd['북쪽 턱 언덕 1']), ('서리 언덕', pkd['서리 언덕']), ('3차 산맥길(Y224)', (4753, 1184))]
WP3 = [('백설 마루', pkd['백설 마루']), ('빙등 언덕', pkd['빙등 언덕']), ('북동 턱 언덕', pkd['북동 턱 언덕']), ('동쪽 분지(NE 벽 앞)', basinE), ('P3 배수 골 해변(북동 해안)', P3b)]
WP4 = [('C1 서 언덕', pkd['C1 서 언덕']), ('NW 고원 정상', NWt)]
LS = EXP['전망턱'][0]['중심']; LW = EXP['전망턱'][1]['중심']
WP5 = [('남쪽 전망 턱(주 등산로 끝)', tuple(LS)), ('설산 마루(새 최고)', pkd['설산 마루(새 최고)']), ('서쪽 전망 턱', tuple(LW)),
       ('북봉–마루 안부', (sad[0]['X'], sad[0]['Z'])), ('북봉', pkd['북봉'])]
def route(wps, name):
    pts = []; legs = []
    for (na, a), (nb, b) in zip(wps[:-1], wps[1:]):
        p = leg(a, b); legs.append(dict(구간=f'{na} → {nb}', 길이=len(p)))
        pts += p if not pts else p[1:]
    ys = np.array([p[2] for p in pts]); st = np.abs(np.diff(ys))
    hist = {str(i) if i < 3 else '3+': int(((st == i) if i < 3 else (st >= 3)).sum()) for i in range(4)}
    big = [dict(위치=list(pts[i]), 단차=int(st[i])) for i in np.nonzero(st >= 2)[0]]
    return dict(이름=name, 경유=[dict(이름=n, X=int(p[0]), Z=int(p[1]), Y=int(h8[p[1], p[0]])) for n, p in wps], 구간=legs,
                길이=len(pts), 단차분포=hist, 최대단차=int(st.max()), 단차2이상_위치=big[:10], 절벽면칸_지남=int(sum(CLIFF[p[1], p[0]] for p in pts)),
                최고Y=int(ys.max()), 최저Y=int(ys.min()), 좌표=[list(p) for p in pts])
R1 = route(WP1, '탐험로 1: 3차 끝 패드 → 다리 골짜기 → 서쪽 분지 → C1 서 언덕 → C1 안부 → C1 동 언덕 (NE 경사로 폐기로 여기서 끝)')
R2 = route(WP2, '산책로 2: C1 동 언덕 → 줄기 안부 → 남동 턱 → 백설 마루 → 북쪽 턱 언덕들 → 서리 언덕 → 3차 산맥길')
R3 = route(WP3, '탐험로 3: 백설 마루 → 빙등 언덕 → 북동 턱 언덕 → 동쪽 분지 → P3 배수 골 해변')
R4 = route(WP4, '탐험로 4: C1 서 언덕 → NW 고원 정상(기존 다리·길)')
R5 = route(WP5, '산책로 5(9차: 앞부분은 주 등산로와 합침): 남쪽 전망 턱 → 설산 마루 → 서쪽 전망 턱 → 북봉 안부 → 북봉')
def fixed_route(key, name):
    pts = [tuple(p[:2]) for p in EXP[key]['좌표']]
    ys = np.array([h8[zc, x] for x, zc in pts]); st = np.abs(np.diff(ys))
    hist = {str(i) if i < 3 else '3+': int(((st == i) if i < 3 else (st >= 3)).sum()) for i in range(4)}
    return dict(이름=name, 경유=EXP[key]['경유'], 길이=len(pts), 단차분포=hist, 최대단차=int(st.max()), 단차2이상_위치=[dict(위치=[*pts[i], int(ys[i])], 단차=int(st[i])) for i in np.nonzero(st >= 2)[0][:10]],
                절벽면칸_지남=int(sum(CLIFF[zc, x] for x, zc in pts)), 최고Y=int(ys.max()), 최저Y=int(ys.min()), 좌표=[[x, zc, int(h8[zc, x])] for x, zc in pts])
R6 = fixed_route('주등산로', '주 등산로(9차, 흙길 폭 5): ' + EXP['주등산로']['이름'].split(': ', 1)[1])
R7 = fixed_route('샛길1', '샛길 ①(9차, 흙길 폭 5): ' + EXP['샛길1']['이름'].split(': ', 1)[1])
R8 = fixed_route('샛길2', '샛길 ②(9차, 흙길 폭 5): ' + EXP['샛길2']['이름'].split(': ', 1)[1])
OUT['동선요약'] = [{k: v for k, v in r.items() if k != '좌표'} for r in (R1, R2, R3, R4, R5, R6, R7, R8)]
# 길 노면 둘레 삼거리: 노면(폭 5) 성분 사이의 만남 수
PATH = A8['path']
lab_p, n_p = ndi.label(PATH)
OUT['노면_성분수'] = int(n_p)
deg = ndi.convolve(PATH.astype(int), np.ones((3, 3), int), mode='constant')
OUT['삼거리'] = EXP['삼거리']
PW = []
for g in D7R['길목보행']:
    a = tuple(g.get('해변점') or g.get('분지바닥점')); b = pkd['북동 턱 언덕'] if '해변점' in g else pkd['백설 마루']
    p = leg(a, b); ys = np.array([q[2] for q in p]); st = np.abs(np.diff(ys))
    PW.append(dict(길목=g['길목'], 출발=list(a), 도착=g['도착'], 길이=len(p), 최대단차=int(st.max()), 단차2이상=int((st >= 2).sum())))
OUT['길목보행'] = PW
DONG = dict(설명='03-1A 9차 설계 높이장 위 동선. 1–5는 최소 비용 경로(4방향, 단차 1=0, 2=+600, 3 이상=+2000×단차), 6–8은 설계가 놓은 등산로·샛길 노면 중심선.',
            동선=[R1, R2, R3, R4, R5, R6, R7, R8], 암반노두_후보_B단계=D7R['암반노두_후보_B단계'], 길목보행=PW)
(ED/'03-1A_동선_9차.json').write_text(json.dumps(DONG, ensure_ascii=False, indent=1), encoding='utf8')
(ED/'03-1A_설계수치_9차.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
P = {k: v for k, v in OUT.items() if k not in ('언덕', '리전_9차전체(원지반 대비)', '리전_8차대비_새로바뀐')}
P['동선요약'] = [dict(이름=r['이름'][:30], 길이=r['길이'], 최대단차=r['최대단차'], 단차분포=r['단차분포']) for r in OUT['동선요약']]
P['길목보행'] = [(g['길목'][:10], g['최대단차']) for g in PW]
print(json.dumps(P, ensure_ascii=False, default=int))
