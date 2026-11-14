"""03-1B 7차 설계 검수·동선 (03-1A_검수6.py 를 바탕으로 줄여 고침). 월드는 열지 않는다.
입력: Editing/03-1A_현황.npz, 03-1A_설계높이_7차.npy, 6차(비교), 03-1A_보존마스크3.npz, 03-1A_설계6_보조.npz, 03-1A_설계7_보조.npz,
      03-1B_저장후지도.npz(6차 저장 월드의 맨 위 블록 — NW 고원 끝점의 반블록 피하기)
출력: Editing/03-1A_동선_7차.json, Editing/03-1A_설계수치_7차.json
실행: python -I Source/03-1A_검수7.py
"""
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
PLAT = pm[f"m{names.index('바람 고원 정상(Y≥222)+8')}"]
h7 = np.load(ED/'03-1A_설계높이_7차.npy').astype(np.int32)
h6 = np.load(ED/'03-1A_설계높이_6차.npy').astype(np.int32)
AX = np.load(ED/'03-1A_설계6_보조.npz'); RIS = AX['ris_c']; RAMP = AX['ramp']
A7 = np.load(ED/'03-1A_설계7_보조.npz')
D7 = json.loads((ED/'03-1A_설계수치_설계7.json').read_text(encoding='utf8'))
D6 = json.loads((ED/'03-1A_설계수치_6차.json').read_text(encoding='utf8'))
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
CLIFF = A7['face_c'] | A7['face_s']
CLIFFZ = ndi.binary_dilation(CLIFF, iterations=3) | A7['talus']           # 절벽 띠(면 ±3 + 탈루스): 경사 통계에서 따로 셈
OUT = {}
d7 = h7 != g0; d76 = h7 != h6
presx = pres & ~RAMP

def regions(m):
    zz, xx = np.nonzero(m)
    rr, cnt = np.unique((zz//512)*100+(xx//512), return_counts=True)
    return {f'r.{v % 100}.{v//100}.mca': int(n) for v, n in sorted(zip(rr, cnt), key=lambda t: (t[0]//100, t[0] % 100))}
OUT['리전_7차전체(원지반 대비)'] = regions(d7 | A7['beach_r'] | A7['beach_s'])
OUT['리전_6차대비_새로바뀐'] = regions(d76)
OUT['검수'] = dict(변경칸_원지반대비=int(d7.sum()), 변경칸_6차대비=int(d76.sum()), 보존마스크안_변경_경사로제외=int((d7 & presx).sum()),
                 고원정상Y222이상_변경=int((d7 & (g0 >= 222) & PLAT).sum()), 바다칸_변경=int((d7 & sea).sum()),
                 재질만바꾸는_해변칸=int(((A7['beach_r'] | A7['beach_s']) & ~d7).sum()), 그중_바다칸=int(((A7['beach_r'] | A7['beach_s']) & sea).sum()),
                 X4850미만_6차대비변경=int((d76 & (XX < 4850)).sum()), 허용리전밖_변경=int((d7 & (ZZ >= 2048)).sum()))

def box_low(h):
    b = h[1150:1500, 4850:5300]
    return dict(Y100이하_비율=round(float((b <= 100).mean()*100), 1), 중앙값=float(np.median(b)))
OUT['분지_X4850-5300_Z1150-1500'] = {'6차': box_low(h6), '7차': box_low(h7)}
# 분지 폭: Z1250–1400 줄마다 Y≤100 연속 구간의 최대 폭(X4850–5300), 바닥 높이 범위
def basin_width(h):
    res = []
    for zc in range(1250, 1401, 10):
        row = h[zc, 4850:5300] <= 100
        lab, n = ndi.label(row)
        mx = max([(lab == i).sum() for i in range(1, n+1)], default=0)
        res.append(int(mx))
    return res
OUT['분지폭(줄마다 Y≤100 최대 연속, Z1250–1400 10칸 간격)'] = {'6차': basin_width(h6), '7차': basin_width(h7)}
fl = h7[1150:1500, 4850:5300]; flm = fl <= 105
OUT['분지바닥(Y≤105 칸) Y범위'] = [int(fl[flm].min()), int(np.percentile(fl[flm], 50)), int(fl[flm].max())]
CONTACT = ((XX >= 4774) & (XX <= 4836) & (ZZ >= 1434) & (ZZ <= 1520)) | ((XX >= 5274) & (XX <= 5336) & (ZZ >= 1404) & (ZZ <= 1490))
def wall_front(h, bx):
    zs, xs = bx
    top = (g0 >= 222)[zs, xs]
    d = ndi.distance_transform_edt(~top)
    ring = (d > 0) & (d <= 40) & ~CONTACT[zs, xs] & ~RAMP[zs, xs] & ~sea[zs, xs]
    hb = h[zs, xs]
    return dict(벽앞40안_칸=int(ring.sum()), Y100이하_비율=round(float((hb[ring] <= 100).mean()*100), 1), 바닥중앙값=float(np.median(hb[ring & (d >= 10)])))
WALLS = {'NW 고원 동·북면(Z<1550)': (slice(1300, 1550), slice(4600, 4900)), 'NE 고원 서·북면(Z<1560)': (slice(1320, 1560), slice(5240, 5600))}
OUT['고원벽앞'] = {nm: {'6차': wall_front(h6, bx), '7차': wall_front(h7, bx)} for nm, bx in WALLS.items()}

def slope8(h):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    return np.hypot(gx, gz)
nearfix = ndi.binary_dilation(pres | sea | RAMP, iterations=5)
s7, s6 = slope8(h7), slope8(h6)
def one(s, mm):
    v = s[mm]; n = max(len(v), 1)
    return {'칸': int(len(v)), '1:3보다 완만(%)': round(float((v <= 1/3).sum()/n*100), 1), '1:3–1:2(%)': round(float(((v > 1/3) & (v <= 1/2)).sum()/n*100), 1),
            '1:2보다 가파름(%)': round(float((v > 1/2).sum()/n*100), 2), '1:1.2보다 가파름(칸)': int((v > 1/1.2).sum())}
core = XX >= 4600
OUT['경사_8블록(핵심층 변경칸)'] = {'6차(마스크·벽·경사로 5칸 밖)': one(s6, (h6 != g0) & core & ~nearfix),
                               '7차(마스크·벽·경사로 5칸 밖, 절벽 띠 제외)': one(s7, d7 & core & ~nearfix & ~CLIFFZ),
                               '7차 절벽 띠(면±3·탈루스, 의도한 급사면)': one(s7, d7 & core & CLIFFZ)}
def steps(h, m):
    a0 = np.abs(np.diff(h, axis=0)); a1 = np.abs(np.diff(h, axis=1))
    m0 = (m[:-1] | m[1:]) & ~(CLIFFZ[:-1] | CLIFFZ[1:]) & ~(presx[:-1] & presx[1:]) & ~(RAMP[:-1] | RAMP[1:]) & ~(sea[:-1] | sea[1:])
    m1 = (m[:, :-1] | m[:, 1:]) & ~(CLIFFZ[:, :-1] | CLIFFZ[:, 1:]) & ~(presx[:, :-1] & presx[:, 1:]) & ~(RAMP[:, :-1] | RAMP[:, 1:]) & ~(sea[:, :-1] | sea[:, 1:])
    v = np.concatenate([a0[m0], a1[m1]]); n = max(len(v), 1)
    return {'쌍': int(len(v)), '0–1(%)': round(float((v <= 1).sum()/n*100), 3), '2': int((v == 2).sum()), '3': int((v == 3).sum()), '4이상': int((v >= 4).sum())}
OUT['인접단차(핵심층 7차 변경칸, 절벽 띠·경사로·마스크 제외)'] = steps(h7, d76 & core)
OUT['인접단차(핵심층 6차, 같은 방식)'] = steps(h6, (h6 != g0) & core)

def trap_slots(h, zone):
    fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
    return (ndi.grey_closing(h, footprint=fp)-h > 6) & zone
ts = trap_slots(h7, d7 & ~ndi.binary_dilation(RAMP, iterations=2) & ~A7['canyon'])
OUT['함정골(변경칸, 경사로2칸밖, 협곡 제외)'] = int(ts.sum())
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
for nm, box in (('핵심', (slice(380, 1780), slice(4600, 6000))), ('화산북', (slice(200, 950), slice(200, 1850))), ('황혼북', (slice(350, 1100), slice(2000, 3500)))):
    bad = ~escape(h7, box) & d7[box] & ~sea[box]
    esc[nm] = int(bad.sum())
OUT['빠지면못나오는칸(오르기1, 바다·상자 가장자리 출구)'] = esc
OUT['절벽밑_육로(설계7)'] = D7['절벽밑_육로']

BC = (slice(380, 1780), slice(4600, 6000))
def graph(a, blocked, up=1, down=1):
    hh, ww = a.shape; N = hh*ww; idx = np.arange(N).reshape(hh, ww); S, D = [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            dd = a[q]-a[p]; ok = (dd <= up) & (dd >= -down) & ~blocked[p] & ~blocked[q]
            S.append(idx[p][ok]); D.append(idx[q][ok])
    return coo_matrix((np.ones(sum(len(v) for v in S), np.int8), (np.concatenate(S), np.concatenate(D))), shape=(N, N)).tocsr()
conn = {}
blk = (presx | sea)[BC]
for nm, (up, dn) in (('엄격: 오르기1·내리기1', (1, 1)), ('오르기1·내리기3, 강한 연결', (1, 3))):
    _, lab = connected_components(graph(h7[BC], blk, up, dn), directed=True, connection='strong'); lab = lab.reshape(blk.shape)
    big = lab[1045-BC[0].start, 5079-BC[1].start]
    for tag, mch in (('변경칸(절벽 띠 제외)', d7[BC] & ~blk & ~CLIFFZ[BC] & (XX[BC] >= 4640)), ('변경칸 전체', d7[BC] & ~blk & (XX[BC] >= 4640))):
        conn[f'{nm} / {tag}'] = dict(칸=int(mch.sum()), 큰성분비율=round(float((lab[mch] == big).mean()*100), 3))
OUT['연결성_핵심층'] = conn
OUT['연결성_핵심층_6차(참고)'] = D6['연결성_핵심층']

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
NAMED = [('백설 마루(최고)', 5090, 1040), ('서리 언덕', 4955, 1036), ('빙등 언덕', 5240, 1050), ('북쪽 턱 언덕 1', 5000, 922),
         ('북쪽 턱 언덕 2', 5170, 905), ('북동 턱 언덕', 5318, 925), ('북쪽 아래턱 언덕', 5080, 800), ('남서 턱 언덕', 4930, 1172),
         ('남동 턱 언덕', 5212, 1182), ('C1 동 언덕', 5108, 1432), ('C1 서 언덕', 4885, 1480), ('C1 동끝 둔덕', 5240, 1468)]
pk = [dict(이름=nm, X=px, Z=pz, Y=py) for nm, x, zc in NAMED for (px, pz, py) in [peak_at(h7, x, zc)]]
pkd = {p['이름']: (p['X'], p['Z']) for p in pk}
sad = []
for a_, b_, nm in (('서리 언덕', '백설 마루(최고)', '서리–백설 안부'), ('백설 마루(최고)', '빙등 언덕', '백설–빙등 안부'),
                   ('C1 서 언덕', 'C1 동 언덕', 'C1 안부'), ('백설 마루(최고)', 'C1 동 언덕', '몸체–C1 줄기 안부')):
    v, xz = crest_min(h7, pkd[a_], pkd[b_]); sad.append(dict(이름=nm, X=xz[0], Z=xz[1], Y=v))
v, xz = crest_min(h7, (4800, 1065), pkd['서리 언덕']); sad.append(dict(이름='3차 산맥–서리 고개', X=xz[0], Z=xz[1], Y=v))
OUT['언덕'] = pk; OUT['안부'] = sad

# ---------------- 동선 ----------------
WX0, WX1, WZ0, WZ1 = 4680, 5800, 560, 1700
A2 = h7[WZ0:WZ1, WX0:WX1]; hh, ww = A2.shape; N = hh*ww; idx = np.arange(N).reshape(hh, ww)
s_loc = s7[WZ0:WZ1, WX0:WX1]; blocked = sea[WZ0:WZ1, WX0:WX1]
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
    sub = h7[z0:z1, x0:x1]; i = np.unravel_index(np.argmin(np.where(sea[z0:z1, x0:x1], 999, sub)), sub.shape)
    return (int(x0+i[1]), int(z0+i[0]))
I_NE = D6['경사로'][0]
L0 = I_NE['다리'][0]; NEs = ((L0['X'][0]+L0['X'][1])//2, L0['Z'][0]-3); NEt = (I_NE['올라서는_정상칸'][0]+6, I_NE['올라서는_정상칸'][1])
# NW 고원 끝점: 6차 저장 월드에서 (4772,1565–1566)의 맨 위 블록이 반블록이라 로더 보행 검사 실패 → 가까운 온블록 칸으로 옮김
SV = np.load(ED/'03-1B_저장후지도.npz'); KEYS = json.loads((ED/'03-1B_블록번호.json').read_text(encoding='utf8'))
TID = SV['TIDB']; TB = SV['TB']; WK = SV['WALKA']
HALF = np.array([any(k_ in k for k_ in ('slab', 'stairs', 'carpet', 'snow[', 'path', 'farmland', 'trapdoor', 'wall', 'fence', 'pane', 'bars')) for k in KEYS])
cand = []
for dz in range(-8, 9):
    for dx in range(-8, 9):
        x, zc = 4772+dx, 1566+dz
        nb = [(x+a, zc+b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        if all(PLAT[q[1], q[0]] and g0[q[1], q[0]] >= 222 and not HALF[TID[q[1], q[0]]] and TB[q[1], q[0]] == WK[q[1], q[0]] for q in nb):
            cand.append((abs(dx)+abs(dz), x, zc))
cand.sort(); NWt = (cand[0][1], cand[0][2]) if cand else (4772, 1566)
OUT['NW고원_끝점'] = dict(원래=[4772, 1566], 원래칸_맨위블록=[KEYS[TID[1565, 4772]], KEYS[TID[1566, 4772]]], 옮긴칸=list(NWt), 옮긴칸_맨위블록=KEYS[TID[NWt[1], NWt[0]]])
basinW = lowest(4880, 4980, 1300, 1400); basinE = lowest(5180, 5280, 1280, 1380)
cz_, cx_ = np.nonzero(~sea[1200:1400, 5650:5800] & (z['dsea'][1200:1400, 5650:5800] >= 5) & (z['dsea'][1200:1400, 5650:5800] <= 8))
i3 = np.argmin(np.hypot(cx_+5650-5745, cz_+1200-1300)); P3b = (int(cx_[i3]+5650), int(cz_[i3]+1200))
WP1 = [('3차 끝 패드', (4752, 1257)), ('다리 골짜기 동쪽', (4830, 1320)), ('서쪽 분지(NW 벽 앞)', basinW), ('C1 서 언덕', pkd['C1 서 언덕']),
       ('C1 안부', (sad[2]['X'], sad[2]['Z'])), ('C1 동 언덕', pkd['C1 동 언덕']), ('NE 지그재그 아래', NEs), ('NE 고원 정상', NEt)]
WP2 = [('C1 동 언덕', pkd['C1 동 언덕']), ('몸체–C1 줄기 안부', (sad[3]['X'], sad[3]['Z'])), ('남동 턱 언덕', pkd['남동 턱 언덕']),
       ('백설 마루(최고)', pkd['백설 마루(최고)']), ('북쪽 턱 언덕 2', pkd['북쪽 턱 언덕 2']), ('북쪽 아래턱 언덕', pkd['북쪽 아래턱 언덕']),
       ('북쪽 턱 언덕 1', pkd['북쪽 턱 언덕 1']), ('서리 언덕', pkd['서리 언덕']), ('3차 산맥–서리 고개', (sad[4]['X'], sad[4]['Z'])), ('3차 산맥길(Y224)', (4753, 1184))]
WP3 = [('백설 마루(최고)', pkd['백설 마루(최고)']), ('빙등 언덕', pkd['빙등 언덕']), ('북동 턱 언덕', pkd['북동 턱 언덕']),
       ('동쪽 분지(NE 벽 앞)', basinE), ('P3 배수 골 해변(북동 해안)', P3b)]
WP4 = [('C1 서 언덕', pkd['C1 서 언덕']), ('NW 고원 정상', NWt)]
def route(wps, name):
    pts = []; legs = []
    for (na, a), (nb, b) in zip(wps[:-1], wps[1:]):
        p = leg(a, b); legs.append(dict(구간=f'{na} → {nb}', 길이=len(p)))
        pts += p if not pts else p[1:]
    ys = np.array([p[2] for p in pts]); st = np.abs(np.diff(ys))
    hist = {str(i) if i < 3 else '3+': int(((st == i) if i < 3 else (st >= 3)).sum()) for i in range(4)}
    big = [dict(위치=list(pts[i]), 단차=int(st[i])) for i in np.nonzero(st >= 2)[0]]
    oncl = int(sum(CLIFF[p[1], p[0]] for p in pts))
    return dict(이름=name, 경유=[dict(이름=n, X=int(p[0]), Z=int(p[1]), Y=int(h7[p[1], p[0]])) for n, p in wps], 구간=legs,
                길이=len(pts), 단차분포=hist, 최대단차=int(st.max()), 단차2이상_위치=big[:10], 절벽면칸_지남=oncl,
                최고Y=int(ys.max()), 최저Y=int(ys.min()), 좌표=[list(p) for p in pts])
R1 = route(WP1, '탐험로 1: 3차 끝 패드 → 다리 골짜기 → 서쪽 분지 → C1 서 언덕 → C1 안부 → C1 동 언덕 → NE 지그재그 → NE 고원 정상')
R2 = route(WP2, '산책로 2: C1 동 언덕 → 줄기 안부 → 남쪽 턱 → 백설 마루 → 북쪽 턱 언덕들 → 서리 언덕 → 고개 → 3차 산맥길')
R3 = route(WP3, '탐험로 3: 백설 마루 → 빙등 언덕 → 북동 턱 언덕 → 동쪽 분지(NE 벽 앞) → P3 배수 골 해변')
R4 = route(WP4, '탐험로 4: C1 서 언덕 → NW 고원 정상(기존 다리·길, 끝점은 온블록 칸)')
OUT['동선요약'] = [{k: v for k, v in r.items() if k != '좌표'} for r in (R1, R2, R3, R4)]
# ---------------- 길목 보행: 해변/분지 바닥 → 절벽 위 (최소 비용 경로의 최대 단차) ----------------
def beach_pt(cx, cz, r=40):
    m = (A7['beach_r'] | A7['beach_s']) & (np.hypot(XX-cx, ZZ-cz) < r) & ~sea
    zz_, xx_ = np.nonzero(m[cz-r:cz+r, cx-r:cx+r])
    if not len(zz_): return None
    zz_ += cz-r; xx_ += cx-r; i = np.argmin(np.hypot(xx_-cx, zz_-cz)); return (int(xx_[i]), int(zz_[i]))
PW = []
P1 = D7['해안길목'][0]['해안점']; P2c = D7['해안길목'][1]['중심']
for nm, a in (('P1 협곡 경사로', beach_pt(P1[0], P1[1])), ('P2 작은 만', beach_pt(P2c[0], P2c[1])), ('P3 배수 골', P3b)):
    p = leg(a, pkd['북동 턱 언덕']); ys = np.array([q[2] for q in p]); st = np.abs(np.diff(ys))
    PW.append(dict(길목=nm, 해변점=list(a), 해변Y=int(h7[a[1], a[0]]), 도착='북동 턱 언덕', 길이=len(p), 최대단차=int(st.max()), 단차2이상=int((st >= 2).sum())))
for g in D7['남쪽절벽']['길목']:
    if '바닥칸' not in g: continue
    a = tuple(g['바닥칸']); b = pkd['백설 마루(최고)']
    p = leg(a, b); ys = np.array([q[2] for q in p]); st = np.abs(np.diff(ys))
    PW.append(dict(길목=f"남쪽 길목 {g['점']}", 분지바닥점=list(a), 도착='백설 마루', 길이=len(p), 최대단차=int(st.max()), 단차2이상=int((st >= 2).sum())))
OUT['길목보행'] = PW
DONG = dict(설명='03-1A 7차 설계 높이장 위 최소 비용 경로. 4방향, 단차 1=0, 2=+600, 3 이상=+2000×단차. 절벽(단차 ≥4)은 지나지 않는다.',
            동선=[R1, R2, R3, R4], 암반노두_후보_B단계=json.loads((ED/'03-1A_동선_6차.json').read_text(encoding='utf8'))['암반노두_후보_B단계'],
            경사로=D6['경사로'], 길목보행=PW)
(ED/'03-1A_동선_7차.json').write_text(json.dumps(DONG, ensure_ascii=False, indent=1), encoding='utf8')
(ED/'03-1A_설계수치_7차.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
print(json.dumps({k: v for k, v in OUT.items() if k not in ('언덕',)}, ensure_ascii=False, default=int))
