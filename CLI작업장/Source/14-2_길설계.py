"""14-2 황혼의 숲·툰드라 길 노선 시안(읽기만, 세계에 쓰지 않음). 12/04 사용자 "황혼의 숲과 툰드라 지역은 길 작업과 나무 작업 진행", "길을 먼저 깔고 난 후 나무".
자료: 정본 판독 Editing/12-2/판독_전체_20261128_2014.npz(땅 높이·물·인공). 계산은 2칸 격자(2×2 묶음)에서, 그림도 2칸 = 1화소.
노선 찾기: 14-0 로비 길과 같은 방식 — 출발점(황혼 진입로)에서 가까운 목적지부터 차례로 "지금까지 만든 길 전체"를 출발점으로 다익스트라.
 비용 = 거리 × (1 + 경사 벌점) × 넓은 잡음(평지에서도 길이 굽게). 2칸 걸음당 높이 차 0–1 → 0, 2 → +2, 3 → +12, 4 → +40, 5↑ 막힘. 물 막힘.
 바람 고원 위(지면 Y200↑, X4500↑)는 막음(고원 진입은 유성의 폭포 동굴뿐 — 11/15 결정).
폭: 큰길(진입로–운석호–툰드라 성채) 4칸, 가지 3칸.
출력: Editing/14-2/길노선.npz, QA/14-2/길노선.json, Preview/14-2/길노선_구조도.png
실행: python -I CLI작업장/Source/14-2_길설계.py"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]
for p in ('Editing/14-2', 'QA/14-2', 'Preview/14-2'): (WS/p).mkdir(parents=True, exist_ok=True)
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
X0, Z0, X1, Z1 = 2000, 240, 4900, 2040
K = 2
D = np.load(WS/'Editing/12-2/판독_전체_20261128_2014.npz')
G0 = D['ground'][Z0:Z1, X0:X1].astype(np.int32); F0 = D['fluid'][Z0:Z1, X0:X1].astype(np.int32); A0 = D['art'][Z0:Z1, X0:X1]
SZ, SX = (Z1 - Z0) // K, (X1 - X0) // K
G = G0.reshape(SZ, K, SX, K).max((1, 3))
wet = (F0 > G0).reshape(SZ, K, SX, K).any((1, 3))
art = A0.reshape(SZ, K, SX, K).any((1, 3))
zz, xx = np.mgrid[0:SZ, 0:SX]; WX, WZ = X0 + xx * K, Z0 + zz * K
BLOCK = wet | ((G >= 200) & (WX >= 4500))                               # 바람 고원 위 막음
AREAS = {'황혼': (2066, 890, 3492, 1950), '툰드라': (3550, 270, 4825, 1293), 'W2 황혼–툰드라': (3020, 1130, 3789, 1709)}
inarea = np.zeros((SZ, SX), bool)
for (a, b, c, d) in AREAS.values(): inarea |= (WX >= a) & (WX <= c) & (WZ >= b) & (WZ <= d)
def noise(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)).astype(np.float32), sig); return a / (a.std() + 1e-6)
CURVE = (1 + 2.6 * np.clip((noise(9, 1402) + 0.6 * noise(4, 1403) + 2.0) / 4.0, 0, 1) ** 1.5) * np.where(inarea, 1.0, 1.4)
# ---------------------------------------------------------------- 목적지(이름, x, z, 종류) — 종류: 큰길 / 가지
DEST = [
    ('운석호 서쪽 호숫가', 2800, 1500, '큰길'),
    ('본류 발원 호수(폐허 섬 앞)', 3660, 1560, '큰길'),
    ('툰드라 성채 남문', 4451, 746, '큰길'),
    ('호숫가 사당(서쪽 물가 앞)', 2730, 1515, '가지'),
    ('운석호 남쪽 호숫가(전망)', 2943, 1560, '가지'),
    ('마른 충돌구 1(운석 잔해)', 2887, 1615, '가지'),
    ('마른 충돌구 2', 3084, 1300, '가지'),
    ('황혼 서쪽 끝(화산 쪽)', 2090, 1400, '가지'),
    ('결빙 협곡 석교', 3947, 862, '가지'),
    ('얼음 칼날 아래 끝(강가)', 3990, 590, '가지'),
    ('툰드라 성채 서쪽', 4279, 605, '가지'),
    ('유성의 폭포 동굴① 입구(바람 고원 오름)', 4314, 1977, '가지'),
]
START = ('황혼 진입로', 2626, 1930)
free = ~BLOCK
_, (fi, fj) = nd.distance_transform_edt(~free, return_indices=True)
def cell(x, z):
    i, j = min(max((z - Z0) // K, 0), SZ - 1), min(max((x - X0) // K, 0), SX - 1)
    return int(fi[i, j]), int(fj[i, j])
idx = np.arange(SZ * SX).reshape(SZ, SX)
def build_graph(road):
    rows, cols, vals = [], [], []
    for dz, dx, base in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, 1.414), (1, -1, 1.414)):
        a = idx[0:SZ - dz, max(0, -dx):SX - max(0, dx)].ravel(); b = idx[dz:SZ, max(0, dx):SX + min(0, dx)].ravel()
        dh = np.abs(G.ravel()[a] - G.ravel()[b])
        c = base * (1 + np.select([dh <= 1, dh == 2, dh == 3, dh == 4], [0, 2, 12, 40], 1e6))
        c = c * 0.5 * (CURVE.ravel()[a] + CURVE.ravel()[b])
        c = np.where(road.ravel()[a] & road.ravel()[b], c * 0.3, c)          # 있는 길을 타면 싸게 → 길이 합쳐짐
        ok = ~(BLOCK.ravel()[a] | BLOCK.ravel()[b]) & (c < 1e5)
        rows += [a[ok], b[ok]]; cols += [b[ok], a[ok]]; vals += [c[ok], c[ok]]
    return csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(SZ * SX, SZ * SX))
ROAD = np.zeros((SZ, SX), bool)
si, sj = cell(START[1], START[2]); ROAD[si, sj] = True
order = [d for d in DEST if d[3] == '큰길'] + sorted([d for d in DEST if d[3] == '가지'], key=lambda d: math.hypot(d[1] - START[1], d[2] - START[2]))
paths, res = [], []
for k, (nm, x, z, kind) in enumerate(order):
    GR = build_graph(ROAD)
    src = np.nonzero(ROAD.ravel())[0]
    dist, pred, _ = dijkstra(GR, directed=False, indices=src, min_only=True, return_predecessors=True)
    ti, tj = cell(x, z); t = ti * SX + tj
    if not np.isfinite(dist[t]):
        res.append(dict(이름=nm, x=x, z=z, 종류=kind, 이음=False)); log('못 이음', nm); continue
    p = [t]
    while pred[p[-1]] >= 0: p.append(pred[p[-1]])
    pts = [(q // SX, q % SX) for q in p]
    if len(pts) > 6:                                                    # 중심선 부드럽게(양 끝 제자리)
        arr = np.array(pts, np.float32)
        sm = np.stack([nd.gaussian_filter1d(arr[:, 0], 3.0, mode='nearest'), nd.gaussian_filter1d(arr[:, 1], 3.0, mode='nearest')], 1)
        w8 = np.clip(np.minimum(np.arange(len(arr)), np.arange(len(arr))[::-1]) / 6.0, 0, 1)[:, None]
        sm = arr * (1 - w8) + sm * w8
        dense = []
        for a_, b_ in zip(sm[:-1], sm[1:]):
            n_ = int(np.ceil(np.abs(b_ - a_).max() * 2)) + 1
            for tt in np.linspace(0, 1, n_, endpoint=False): dense.append(a_ + (b_ - a_) * tt)
        dense.append(sm[-1])
        pts = list(dict.fromkeys((int(round(q[0])), int(round(q[1]))) for q in dense))
    new = [q for q in pts if not ROAD[q]]
    hs = [int(G[q]) for q in pts]
    steep = sum(1 for a_, b_ in zip(pts[:-1], pts[1:]) if abs(int(G[a_]) - int(G[b_])) >= 3)
    paths.append((nm, kind, pts))
    for q in pts: ROAD[q] = True
    res.append(dict(이름=nm, x=x, z=z, 종류=kind, 이음=True, 새길_칸=len(new) * K, 높이=[min(hs), max(hs)], 가파른곳_2칸당3이상=steep))
    log(nm, '새 길', len(new) * K, '칸, 높이', min(hs), '–', max(hs), '가파른 곳', steep)
# 폭: 큰길 4, 가지 3 (2칸 격자에서 반지름으로)
W = np.zeros((SZ, SX), np.float32)
for nm, kind, pts in paths:
    w = 4 if kind == '큰길' else 3
    for q in pts: W[q] = max(W[q], w)
CEN = W > 0
ROADW = np.zeros((SZ, SX), bool)
ci, cj = np.nonzero(CEN)
for i, j in zip(ci.tolist(), cj.tolist()):
    r_ = W[i, j] / 2 / K + 0.25
    ROADW[max(0, i - 2):i + 3, max(0, j - 2):j + 3] |= np.hypot(zz[max(0, i - 2):i + 3, max(0, j - 2):j + 3] - i, xx[max(0, i - 2):i + 3, max(0, j - 2):j + 3] - j) <= r_
ROADW &= ~BLOCK
st = dict(목적지=len(DEST), 이음=sum(1 for r in res if r['이음']), 길_중심선_칸=int(CEN.sum()) * K,
          큰길_칸=int((W == 4).sum()) * K, 가지_칸=int((W == 3).sum()) * K,
          지역별_중심선_칸={a: int((CEN & (WX >= b[0]) & (WX <= b[2]) & (WZ >= b[1]) & (WZ <= b[3])).sum()) * K for a, b in AREAS.items()})
np.savez_compressed(WS/'Editing/14-2/길노선.npz', CEN=CEN, W=W, ROADW=ROADW, G=G, origin=np.array([X0, Z0]), K=K)
json.dump(dict(통계=st, 목적지=res, 출발=START), open(WS/'QA/14-2/길노선.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
log(json.dumps(st, ensure_ascii=False))
# ---------------------------------------------------------------- 구조도(2칸 = 1화소)
Gs = nd.gaussian_filter(G.astype(np.float32), 1.0)
gy, gx = np.gradient(Gs)
sh = np.clip(1 + (-gx - gy) * 0.35, 0.45, 1.5)
base_ = np.clip((G - 40) * 1.2, 0, 255).astype(np.float32)
img = np.stack([base_ * 0.62, base_ * 0.70, base_ * 0.55], -1) * sh[..., None]
img[wet] = (70, 120, 220)
img[art & ~wet] = (150, 120, 150)
for a, (b0, b1, b2, b3) in AREAS.items():
    e = ((WX >= b0) & (WX <= b2) & (WZ >= b1) & (WZ <= b3)); e = e & ~nd.binary_erosion(e)
    img[e] = (255, 255, 255)
img[ROADW] = (250, 235, 190)
img[ROADW & nd.binary_dilation(W == 4, iterations=2)] = (245, 140, 50)
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
dr = ImageDraw.Draw(im)
ft = ImageFont.truetype('malgun.ttf', 13); ft2 = ImageFont.truetype('malgun.ttf', 17)
for a, (b0, b1, b2, b3) in AREAS.items():
    dr.text(((b0 - X0) // K + 4, (b1 - Z0) // K + 2), a, fill=(255, 255, 255), font=ft2)
for r in res + [dict(이름=START[0], x=START[1], z=START[2], 종류='출발', 이음=True)]:
    i, j = cell(r['x'], r['z'])
    c = (255, 60, 60) if r['종류'] == '출발' else ((255, 230, 0) if r['이음'] else (255, 0, 255))
    dr.ellipse([j - 4, i - 4, j + 4, i + 4], fill=c, outline=(0, 0, 0))
    dr.text((j + 6, i - 8), r['이름'], fill=(255, 255, 255), font=ft, stroke_width=2, stroke_fill=(0, 0, 0))
lg = ['14-2 황혼의 숲·툰드라 길 노선 시안 (2칸 = 1화소, 위 = 북) — 주황 = 큰길 4칸(진입로 → 운석호 → 본류 발원 호수 → 툰드라 성채), 연노랑 = 가지 3칸',
      '빨간 점 = 출발(황혼 진입로), 노란 점 = 목적지, 흰 테 = 지역 경계, 파랑 = 물, 보라 = 인공 구조물. 바람 고원 위로는 길을 내지 않음(유성의 폭포 동굴 입구까지만)']
cv = Image.new('RGB', (im.width, im.height + 52), (250, 250, 250)); cv.paste(im, (0, 52)); dd = ImageDraw.Draw(cv)
for k, t_ in enumerate(lg): dd.text((8, 4 + 23 * k), t_, fill=(0, 0, 0), font=ft2)
cv.save(WS/'Preview/14-2/길노선_구조도.png')
log('끝')
