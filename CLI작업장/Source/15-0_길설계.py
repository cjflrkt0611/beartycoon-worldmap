"""15-0 길(동선) 노선 시안(읽기만, 세계에 쓰지 않음). 12/07 사용자 "길 시안 진행".
대상: 설정집 8.1 R1–R13 중 이미 된 곳(로비 14-0, 황혼·툰드라 14-2)을 뺀 남은 노선 + D1(사막 가는 다리 둘 → 하나) + 엘프 다리 5곳(통나무) + 마을 안 길 랜턴.
자료: 정본 판독 Editing/12-2/판독_전체_20261207_삼각후.npz, 기존 길 Editing/14-0/길_재현.npz·Editing/14-2/길칸.npz.
방식: 14-2와 같다 — 지금까지 만든 길 전체에서 다음 목적지까지 다익스트라(4칸 격자), 있는 길은 싸게 → 합쳐짐, 경사 벌점·물 막힘·넓은 잡음으로 굽게.
 물은 정해진 다리 자리(새 석재 다리, 엘프 다리 5곳)에서만 건넌다. D1(12/07 사용자): 두 다리 다 걷고 남쪽 줄(z2760, 사막 광장 직결)에 석재 다리를 새로 놓음.
3차(12/07 밤 사용자 "엘프 입구는 서쪽 끝과 폭포. 폭포는 탐험으로 발견, 길은 서쪽으로만"): 북동 고개 노선·마을 안 길 뺌, 서쪽 틈을 큰길로.
 가운데 들 소재 18곳에는 길을 잇지 않음(12/07 사용자 "가운데 들 구조물에는 길을 이을 필요없어").
 설치한 18곳 자리(설계도 바닥)는 막힘으로 넣음(판독 자료가 설치 전 것이라).
출력: Editing/15-0/길/노선.npz, QA/15-0/길노선.json, Preview/15-0/길노선_전체.png
실행: python -I CLI작업장/Source/15-0_길설계.py"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]
for p in ('Editing/15-0/길', 'QA/15-0', 'Preview/15-0'): (WS/p).mkdir(parents=True, exist_ok=True)
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
X0, Z0, X1, Z1 = 600, 1100, 5400, 4800
K = 4
D = np.load(WS/'Editing/12-2/판독_전체_20261207_삼각후.npz')
G0 = D['ground'][Z0:Z1, X0:X1].astype(np.int32); F0 = D['fluid'][Z0:Z1, X0:X1].astype(np.int32); A0 = D['art'][Z0:Z1, X0:X1]
G0[G0 < -60] = -64
SZ, SX = (Z1 - Z0) // K, (X1 - X0) // K
G = G0.reshape(SZ, K, SX, K).mean((1, 3))
wet = (F0 > G0).reshape(SZ, K, SX, K).mean((1, 3)) > 0.4
lava = D['lava'][Z0:Z1, X0:X1].reshape(SZ, K, SX, K).any((1, 3)) if 'lava' in D.files else np.zeros((SZ, SX), bool)
art = A0.reshape(SZ, K, SX, K).mean((1, 3)) > 0.3
zz_, xx_ = np.mgrid[0:SZ, 0:SX]
art &= ~(np.hypot(X0 + xx_ * K + K // 2 - 3230, Z0 + zz_ * K + K // 2 - 2300) <= 130)   # 평야 옛 성터는 12/07 걷음(판독 자료는 걷기 전)
OLDCASTLE = np.hypot(X0 + xx_ * K + K // 2 - 3230, Z0 + zz_ * K + K // 2 - 2300) <= 130; wet &= ~OLDCASTLE
zz, xx = np.mgrid[0:SZ, 0:SX]; WX, WZ = X0 + xx * K + K // 2, Z0 + zz * K + K // 2
def box(x0, z0, x1, z1): return (WX >= x0) & (WX <= x1) & (WZ >= z0) & (WZ <= z1)
def disc(x, z, r): return np.hypot(WX - x, WZ - z) <= r
# 다리 자리(물 건너도 됨) — 엘프 5곳 + 기존 남쪽 돌다리(D1 A안)
ELF_BR = [('분기 여울', 1689, 3413), ('고리길 밑 굴', 1680, 3364), ('길 굽이 밑 굴', 1545, 3956), ('해자 통로 북', 1796, 3807), ('해자 통로 남', 1788, 3902)]
BRIDGE_OK = np.zeros((SZ, SX), bool)
for _, x, z in ELF_BR: BRIDGE_OK |= disc(x, z, 14)
BRIDGE_OK |= box(3960, 2752, 4140, 2768)                                   # 남쪽 돌다리(유지)
NORTH_BR = box(4020, 2530, 4112, 2550)                                     # 북쪽 짙은 참나무 다리(A안에서 길로 안 씀)
# 지나가도 되는 인공물(관문 통로·다리 위)
PASS = box(4490, 3000, 4504, 3040) | box(3960, 2752, 4140, 2768)
BLOCK = (wet & ~BRIDGE_OK) | lava | (nd.binary_dilation(art, iterations=1) & ~PASS) | NORTH_BR
BLOCK |= (G >= 200) & (WX >= 4500) & (WZ < 2700)
import importlib.util as _ilu
_sp = _ilu.spec_from_file_location('inst', WS/'Source/15-0_가운데들설치.py'); _av = sys.argv; sys.argv = ['x', 'none', '__nothing__']
_inst = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_inst); sys.argv = _av
SITES = json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))['자리']
CENTRAL = np.zeros((SZ, SX), bool)
for _r in SITES:
    _k = _r['자리'].rsplit('_', 1)[0] if _r['자리'][-1].isdigit() else _r['자리']
    for (_dx, _dy, _dz, _n, _v) in _inst.design(_k, _r['돌림']):
        _i, _j = (_r['z'] + _dz - Z0) // K, (_r['x'] + _dx - X0) // K
        if 0 <= _i < SZ and 0 <= _j < SX: CENTRAL[_i, _j] = True
CENTRAL = nd.binary_dilation(CENTRAL, iterations=1)
BLOCK |= CENTRAL                          # 바람 고원 위(유성의 폭포 동굴로만 오름)
# 기존 길(14-0 로비, 14-2 황혼·툰드라)
def load_road(p, key='ROAD'):
    d = np.load(WS/p); o = d['origin']; R = d[key]; out = np.zeros((SZ, SX), bool)
    zi, xi = np.nonzero(R); gx, gz = xi * (1 if R.shape[1] > 1300 or 'K' not in d.files else int(d['K'])) + o[0], zi * (1 if R.shape[1] > 1300 or 'K' not in d.files else int(d['K'])) + o[1]
    ok = (gx >= X0) & (gx < X1) & (gz >= Z0) & (gz < Z1)
    out[(gz[ok] - Z0) // K, (gx[ok] - X0) // K] = True
    return out
ROAD14_0 = load_road('Editing/14-0/길_재현.npz'); ROAD14_2 = load_road('Editing/14-2/길칸.npz')
OLD = ROAD14_0 | ROAD14_2
log('기존 길 칸(4칸 격자)', int(ROAD14_0.sum()), int(ROAD14_2.sum()))
def noise(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)).astype(np.float32), sig); return a / (a.std() + 1e-6)
CURVE = 1 + 4.0 * np.clip((noise(14, 1500) + 0.8 * noise(6, 1501) + 0.5 * noise(3, 1502) + 2.3) / 4.6, 0, 1) ** 1.6
# 목적지(이름, x, z, 종류, 노선) — 순서대로 이음. '이음:14-2'는 그 뒤에 14-2 길을 출발점에 더함
DEST = [
    ('J1 엘프 호수 남쪽 갈림길', 1470, 3130, '큰길', 'R2'),
    ('엘프 서쪽 틈 바깥(마을 입구)', 566, 2850, '큰길', 'R13'),
    ('황혼 진입로(14-2 길과 이음)', 2626, 1930, '큰길', 'R3·R5'),
    ('이음:14-2', 0, 0, '', ''),
    ('화산 아랫마을 남쪽(산길 아래)', 1085, 1700, '큰길', 'R4'),
    ('쌍둥이산 북쪽 통로 앞', 1745, 3560, '큰길', 'R8'),
    ('보스 제단 해자 북쪽', 1790, 3790, '큰길', 'R8'),
    ('학원', 1790, 4400, '큰길', 'R8'),
    ('사막 다리 동쪽 광장(J4)', 4131, 2762, '큰길', 'R9'),
    ('유성의 폭포 동굴① 입구', 4314, 1977, '큰길', 'R10'),
    ('도적 협곡 관문 안쪽', 4497, 3050, '큰길', 'R11'),
    ('사막 마을 서쪽', 5070, 3080, '큰길', 'R11'),
]
# 마을 안 길(랜턴 기둥) — 입구에서 마을 가운데까지
TOWN = [('엘프 마을 안(서쪽 틈 → 큰 나무 발치)', [(566, 2850), (771, 2850), (868, 2856)]),
        ('사막 마을 안(서쪽 → 우물 광장)', [(5070, 3080), (5190, 3120)]),
        ('화산 아랫마을 안(남쪽 → 가운데)', [(1085, 1700), (1050, 1540)])]
TRUNK = nd.binary_dilation(D['trunk'][Z0:Z1, X0:X1].reshape(SZ, K, SX, K).any((1, 3)), iterations=1)   # 마을 안 길은 나무 줄기·뿌리(엘프 큰 나무) 피함
free = ~BLOCK
_, (fi, fj) = nd.distance_transform_edt(~free, return_indices=True)
def cell(x, z):
    i, j = min(max((z - Z0) // K, 0), SZ - 1), min(max((x - X0) // K, 0), SX - 1)
    return int(fi[i, j]), int(fj[i, j])
idx = np.arange(SZ * SX).reshape(SZ, SX)
def build_graph(road, block):
    rows, cols, vals = [], [], []
    for dz, dx, base in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, 1.414), (1, -1, 1.414)):
        a = idx[0:SZ - dz, max(0, -dx):SX - max(0, dx)].ravel(); b = idx[dz:SZ, max(0, dx):SX + min(0, dx)].ravel()
        dh = np.abs(G.ravel()[a] - G.ravel()[b]) / base
        pen = np.select([dh <= 2, dh <= 3, dh <= 4, dh <= 5, dh <= 6, dh <= 8], [0, 2, 8, 25, 60, 150], 1e6)
        onroad = road.ravel()[a] & road.ravel()[b]
        pen = np.where(OLD.ravel()[a] & OLD.ravel()[b], np.minimum(pen, 2), pen)      # 있는 길(계단 포함)은 경사 봐줌
        c = base * (1 + pen) * 0.5 * (CURVE.ravel()[a] + CURVE.ravel()[b])
        c = np.where(onroad, c * 0.3, c)
        ok = ~(block.ravel()[a] | block.ravel()[b]) & (c < 1e5)
        rows += [a[ok], b[ok]]; cols += [b[ok], a[ok]]; vals += [c[ok], c[ok]]
    return csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(SZ * SX, SZ * SX))
def smooth(pts):
    if len(pts) <= 6: return pts
    arr = np.array(pts, np.float32)
    sm = np.stack([nd.gaussian_filter1d(arr[:, 0], 2.0, mode='nearest'), nd.gaussian_filter1d(arr[:, 1], 2.0, mode='nearest')], 1)
    w8 = np.clip(np.minimum(np.arange(len(arr)), np.arange(len(arr))[::-1]) / 5.0, 0, 1)[:, None]
    sm = arr * (1 - w8) + sm * w8; dense = []
    for a_, b_ in zip(sm[:-1], sm[1:]):
        n_ = int(np.ceil(np.abs(b_ - a_).max() * 2)) + 1
        for tt in np.linspace(0, 1, n_, endpoint=False): dense.append(a_ + (b_ - a_) * tt)
    dense.append(sm[-1])
    out = list(dict.fromkeys((int(round(q[0])), int(round(q[1]))) for q in dense))
    return [q for q in out if not BLOCK[q] or BRIDGE_OK[q]] or pts
ROAD = ROAD14_0.copy(); paths, res = [], []
def route(nm, x, z, kind, rt, src_mask=None, block=BLOCK):
    GR = build_graph(ROAD, block)
    src = np.nonzero((ROAD if src_mask is None else src_mask).ravel())[0]
    dist, pred, _ = dijkstra(GR, directed=False, indices=src, min_only=True, return_predecessors=True)
    ti, tj = cell(x, z); t = ti * SX + tj
    if not np.isfinite(dist[t]):
        res.append(dict(이름=nm, x=x, z=z, 종류=kind, 노선=rt, 이음=False)); log('못 이음', nm); return None
    p = [t]
    while pred[p[-1]] >= 0: p.append(pred[p[-1]])
    pts = smooth([(q // SX, q % SX) for q in p])
    new = [q for q in pts if not (ROAD[q] or OLD[q])]
    hs = [float(G[q]) for q in pts]
    steep = sum(1 for a_, b_ in zip(pts[:-1], pts[1:]) if abs(G[a_] - G[b_]) >= 5)
    wetx = sum(1 for q in pts if wet[q])
    paths.append((nm, kind, rt, pts))
    for q in pts: ROAD[q] = True
    r = dict(이름=nm, x=x, z=z, 종류=kind, 노선=rt, 이음=True, 새길_칸=len(new) * K, 높이=[int(min(hs)), int(max(hs))], 가파른곳_4칸당5이상=steep, 물건넘_칸=wetx * K)
    res.append(r); log(nm, '새 길', len(new) * K, '칸, 높이', r['높이'], '가파른 곳', steep, '물 위', wetx * K)
    return pts
for nm, x, z, kind, rt in DEST:
    if nm == '이음:14-2':
        ROAD |= ROAD14_2; continue
    if rt == 'R10':                                          # 동굴①은 14-2 길에 이미 닿아 있음 → J4에서 따로 출발
        i4, j4 = cell(4131, 2762); m4 = np.zeros((SZ, SX), bool); m4[i4, j4] = True
        route(nm, x, z, kind, rt, src_mask=m4); continue
    route(nm, x, z, kind, rt)
# 마을 안 길: 입구에서 가운데까지(건물 사이) — 인공물 1칸 둘레만 막고 이음
town_paths = []
for nm, wps in TOWN:                                         # 거쳐 갈 점을 차례로 이음(엘프는 북동 고개를 넘음)
    tb = (wet & ~BRIDGE_OK) | lava | art | TRUNK; allp = []
    for (xa, za), (xb, zb) in zip(wps[:-1], wps[1:]):
        ia, ja = cell(xa, za); m = np.zeros((SZ, SX), bool); m[ia, ja] = True
        pts = route(nm, xb, zb, '마을', '마을 안', src_mask=m, block=tb)
        if pts: allp += pts[::-1] if cell(xb, zb) == pts[0] else pts
    if allp: town_paths.append((nm, allp))
# 폭: 큰길 4, 가지 3, 마을 안 3
W = np.zeros((SZ, SX), np.float32)
for nm, kind, rt, pts in paths:
    w = 4 if kind == '큰길' else 3
    for q in pts: W[q] = max(W[q], w)
CEN = W > 0
# 랜턴 기둥: 마을 안 길 14칸마다(길 옆)
LANT = []
for nm, pts in town_paths:
    acc = 0.0
    for a_, b_ in zip(pts[:-1], pts[1:]):
        acc += math.hypot(a_[0] - b_[0], a_[1] - b_[1]) * K
        if acc >= 14:
            acc = 0; LANT.append((int(WX[b_]), int(WZ[b_])))
# 다리 자리 판정
bridges = []
for nm, x, z in ELF_BR:
    near = [(math.hypot(WX[q] - x, WZ[q] - z), q) for _, _, _, pts in paths for q in pts]
    dmin = min(near)[0] if near else 999
    bridges.append(dict(이름=nm, x=x, z=z, 노선과거리=int(dmin), 양식='통나무 다리(엘프 기존 양식)'))
st = dict(노선=len([d for d in DEST if d[1]]), 이음=sum(1 for r in res if r['이음'] and r['종류'] != '마을'),
          새_중심선_칸=int((CEN & ~OLD).sum()) * K, 큰길_칸=int(((W == 4) & ~OLD).sum()) * K, 가지_마을_칸=int(((W == 3) & ~OLD).sum()) * K,
          랜턴기둥=len(LANT), 기존길_14_0_칸=int(ROAD14_0.sum()) * K, 기존길_14_2_칸=int(ROAD14_2.sum()) * K)
np.savez_compressed(WS/'Editing/15-0/길/노선.npz', CEN=CEN, W=W, G=G, OLD=OLD, origin=np.array([X0, Z0]), K=K)
json.dump(dict(통계=st, 목적지=res, 엘프다리=bridges, 랜턴=LANT, 노선=[dict(이름=nm, 종류=k, 노선=rt, 점=[(int(WX[q]), int(WZ[q])) for q in pts]) for nm, k, rt, pts in paths]),
          open(WS/'QA/15-0/길노선.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
log(json.dumps(st, ensure_ascii=False))
# ---------------------------------------------------------------- 전체 구조도(4칸 = 1화소)
Gs = nd.gaussian_filter(G.astype(np.float32), 1.0); gy, gx = np.gradient(Gs)
sh = np.clip(1 + (-gx - gy) * 0.30, 0.45, 1.5)
base_ = np.clip((G - 40) * 1.1, 0, 255).astype(np.float32)
img = np.stack([base_ * 0.62, base_ * 0.70, base_ * 0.55], -1) * sh[..., None]
img[wet] = (70, 120, 220); img[lava] = (110, 30, 25); img[art & ~wet] = (150, 120, 150)
img[nd.binary_dilation(OLD, iterations=1)] = (120, 120, 120)
img[NORTH_BR] = (255, 0, 255); img[CENTRAL] = (200, 60, 200)
ROADW = nd.binary_dilation(CEN & (W == 3)) | nd.binary_dilation(CEN & (W == 4), iterations=1)
img[ROADW & ~OLD] = (250, 235, 190)
img[nd.binary_dilation(CEN & (W == 4), iterations=1) & ~OLD] = (245, 140, 50)
for nm, pts in town_paths:
    for q in pts: img[max(0, q[0] - 1):q[0] + 2, max(0, q[1] - 1):q[1] + 2] = (255, 255, 120)
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
ft = ImageFont.truetype('malgun.ttf', 13); ft2 = ImageFont.truetype('malgun.ttf', 16)
for (x, z) in LANT:
    i, j = (z - Z0) // K, (x - X0) // K; dr.ellipse([j - 1, i - 1, j + 1, i + 1], fill=(255, 255, 255))
for b in bridges:
    i, j = (b['z'] - Z0) // K, (b['x'] - X0) // K; dr.rectangle([j - 4, i - 4, j + 4, i + 4], outline=(0, 255, 255), width=2)
for r in res:
    if r['종류'] == '마을': continue
    i, j = cell(r['x'], r['z']); c = (255, 230, 0) if r['이음'] else (255, 0, 255)
    dr.ellipse([j - 4, i - 4, j + 4, i + 4], fill=c, outline=(0, 0, 0))
    dr.text((j + 6, i - 8), f"{r['노선']} {r['이름']}", fill=(255, 255, 255), font=ft, stroke_width=2, stroke_fill=(0, 0, 0))
i, j = (2540 - Z0) // K, (4066 - X0) // K
dr.text((j + 14, i - 10), 'D1: 다리 둘 다 걷고 남쪽 줄(z2760)에 새 석재 다리', fill=(255, 120, 255), font=ft, stroke_width=2, stroke_fill=(0, 0, 0))
lg = ['15-0 길 노선 시안 (4칸 = 1화소, 위 = 북) — 주황 = 새 큰길 4칸, 연노랑 = 새 가지 3칸, 노랑 굵은 선 = 마을 안 길(흰 점 = 랜턴 기둥 14칸마다)',
      '회색 = 이미 깐 길(14-0 로비·14-2 황혼·툰드라), 하늘색 네모 = 엘프 통나무 다리 5곳, 파랑 = 물, 주황빨강 = 용암, 보라 = 건물·인공물']
cv = Image.new('RGB', (im.width, im.height + 50), (250, 250, 250)); cv.paste(im, (0, 50)); dd = ImageDraw.Draw(cv)
for k, t_ in enumerate(lg): dd.text((8, 3 + 22 * k), t_, fill=(0, 0, 0), font=ft2)
cv.save(WS/'Preview/15-0/길노선_전체.png')
log('끝')
