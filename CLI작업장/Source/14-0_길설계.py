"""14-0 2단계 길 그물 설계(읽기만, 세계에 쓰지 않음).
- 중앙: t367(0.7배, 270° 돌림) 밑동 (3070,3219) 둘레 둥근 길(고리), 안 반지름 RI·폭 RW. 고리 안은 풀밭.
- 목적지: 로비 마을 건물 입구(문 앞) + 바깥 길 끝(진입로 풍차 둘·망루 둘·마굿간·탑 본채·계단밭 길 두 갈래·거석 고리·야영지·18번 우물·폐허 아치 문).
- 길 찾기: 땅 격자(8방)에서 비용 = 1 + 경사(높이 차 1 → +3, 2 → +25, 3↑ 막힘) + 나무 칸 +4, 건물 상자·물 막힘.
  가까운 목적지부터 차례로 "지금까지 만든 길 전체"를 출발점으로 다익스트라 → 새 목적지는 가장 가까운 길에 붙음 = 건물끼리 가까우면 길이 합쳐져 중앙으로 모임.
- 폭: 그 길을 지나는 목적지 수(흐름)로 3 / 4 / 5칸, 바깥 큰길(진입로) 5칸. 선은 부드럽게(굽은 선) + 가장자리 잡음 ±1칸.
- 높이: 길 칸 높이 = 길 따라 부드럽게 한 땅 높이(한 칸에 1 넘게 안 바뀌게), 1칸 턱은 반블록·계단으로(적용 때).
출력: Editing/14-0/길.npz, QA/14-0/길_설계.json, Preview/14-0/길_구조도.png
실행: python -I CLI작업장/Source/14-0_길설계.py"""
import sys, json, gzip, math, heapq, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
X0w, Z0w, X1w, Z1w = 2528, 2816, 3743, 3663
# 인자: [base=리전폴더] [out=이름] [ex=목적지1,목적지2]  (12/03 수정: 경유지·탑 본채 길 빼고 다시 계산)
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
BASE = Path(ARG['base']) if 'base' in ARG else None
OUTN = ARG.get('out', '길')
EXCL = set(ARG['ex'].split(',')) if 'ex' in ARG else set()
V, (X0, Z0) = L.read_box(X0w, Z0w, X1w, Z1w, base=BASE); SY, SZ, SX = V.shape
N = io.REG.names
lut = lambda f: np.array([bool(f(n)) for n in N])
OPEN = lut(lambda n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy',
                           'cornflower', 'oxeye_daisy', 'azure_bluet', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'moss_carpet', 'vine', 'glow_lichen')
           or n.endswith(('tulip', '_sapling')))
TREE = lut(lambda n: n.endswith('_leaves') or (n.endswith(('_log', '_wood')) and not n.startswith('stripped')))
WAT = lut(lambda n: n in ('water', 'lava'))
CROP = lut(lambda n: n in ('wheat', 'farmland'))
solid = ~OPEN[V] & ~TREE[V] & ~WAT[V]
G = (SY - 1 - np.argmax(solid[::-1], 0)) - 64
yy = np.arange(SY)[:, None, None]
wet = (WAT[V] & (yy > (G + 64)[None])).any(0) | WAT[np.take_along_axis(V, (G+64)[None].astype(np.int64), 0)[0]]
tree = TREE[V].any(0)
farm = CROP[V].any(0)
del V
# 건물 상자
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
B = []
for i, e in enumerate(root['data'][1]['contents'][1]['s'][1]['log'][1][1]):
    if 'box' not in e: continue
    b = {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}
    if b['x2'] < X0 or b['x1'] >= X0+SX or b['z2'] < Z0 or b['z1'] >= Z0+SZ: continue
    B.append(dict(i=i, label=e['label'][1], anchor=(io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')), box=b))
BOXM = np.zeros((SZ, SX), bool)
for b in B:
    bb = b['box']; BOXM[max(bb['z1'], Z0)-Z0:min(bb['z2'], Z0+SZ-1)-Z0+1, max(bb['x1'], X0)-X0:min(bb['x2'], X0+SX-1)-X0+1] = True
BLOCK = nd.binary_dilation(BOXM, iterations=1) | wet | farm
# 오두막(09-5, 설치 기록 밖) 자리도 막음
cot = np.zeros_like(BLOCK); cot[2990-Z0:3012-Z0, 3207-X0:3228-X0] = True; BLOCK |= cot
# ---------------------------------------------------------------- 중앙 고리
CX, CZ = 3070, 3219
RI, RW = 12, 6
zz, xx = np.mgrid[0:SZ, 0:SX]
rr = np.hypot(xx + X0 - CX, zz + Z0 - CZ)
rng = np.random.default_rng(1403)
def noise(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)).astype(np.float32), sig); return a / (a.std() + 1e-6)
RING = (rr >= RI) & (rr <= RI + RW) & ~BOXM & ~wet
INNER = rr < RI
# ---------------------------------------------------------------- 목적지
Q = json.load(open(WS/'QA/14-0/조사.json', encoding='utf8'))
DEST = []
for e in Q['입구']:
    DEST.append(dict(name=e['b'] + ('' if e['kind'] == '문' else ' 정면'), x=e['x'], z=e['z'], kind='건물'))
OUTER = [('서쪽 진입로(풍차)', 2878, 3250), ('서쪽 망루', 2585, 3318), ('천막 마굿간', 2860, 3462), ('남쪽 탑 본채', 3060, 3600), ('동쪽 진입로(풍차)', 3695, 3300),
         ('북동 망루', 3570, 2870), ('계단밭 남서 길', 3226, 2994), ('계단밭 동쪽 길', 3460, 2940), ('거석 고리 빈터', 2994, 2954), ('여행자 야영지', 2806, 2880),
         ('18번 우물', 3533, 3092), ('폐허 아치 문', 3422, 3400)]
for n_, x, z in OUTER: DEST.append(dict(name=n_, x=x, z=z, kind='바깥'))
# 목적지 칸이 막혀 있으면 가까운 열린 칸으로
free = ~BLOCK
_, (fi, fj) = nd.distance_transform_edt(~free, return_indices=True)
for d in DEST:
    i, j = d['z'] - Z0, d['x'] - X0
    i, j = min(max(i, 0), SZ-1), min(max(j, 0), SX-1)
    d['i'], d['j'] = int(fi[i, j]), int(fj[i, j])
# ---------------------------------------------------------------- 비용 격자
Gs = nd.gaussian_filter(G.astype(np.float32), 1.0)
CURVE = 1 + 1.6 * np.clip((noise(22, 77) + 2.0) / 4.0, 0, 1)        # 평지에서도 길이 굽게(넓은 잡음 비용)
idx = np.arange(SZ*SX).reshape(SZ, SX)
def build_graph(roadbonus):
    rows, cols, vals = [], [], []
    for dz, dx, base in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, 1.414), (1, -1, 1.414)):
        a = idx[0:SZ-dz, max(0, -dx):SX-max(0, dx)]; b = idx[dz:SZ, max(0, dx):SX+min(0, dx)]
        ga, gb = G.ravel()[a.ravel()], G.ravel()[b.ravel()]
        dh = np.abs(ga - gb)
        c = base * (1 + np.where(dh == 0, 0, np.where(dh == 1, 3, np.where(dh == 2, 25, 1e6))))
        c = c + 4 * (tree.ravel()[a.ravel()] | tree.ravel()[b.ravel()])
        c = c * 0.5 * (CURVE.ravel()[a.ravel()] + CURVE.ravel()[b.ravel()])
        bl = BLOCK.ravel()[a.ravel()] | BLOCK.ravel()[b.ravel()]
        rb = roadbonus.ravel()[a.ravel()] & roadbonus.ravel()[b.ravel()]
        c = np.where(rb, c * 0.25, c)
        ok = ~bl & (c < 1e5)
        rows += [a.ravel()[ok], b.ravel()[ok]]; cols += [b.ravel()[ok], a.ravel()[ok]]; vals += [c[ok], c[ok]]
    return csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(SZ*SX, SZ*SX))
ROAD = RING.copy()
# 목적지 정렬: 중앙에서 가까운 것부터
DEST = [d for d in DEST if d['name'] not in EXCL]
for d in DEST: d['r'] = math.hypot(d['x'] - CX, d['z'] - CZ)
DEST.sort(key=lambda d: d['r'])
paths = []
GR = build_graph(ROAD)
for k, d in enumerate(DEST):
    if k % 6 == 0 and k: GR = build_graph(ROAD)
    src = np.nonzero(ROAD.ravel())[0]
    dist, pred, srcs = dijkstra(GR, directed=False, indices=src, min_only=True, return_predecessors=True)
    t = d['i']*SX + d['j']
    if not np.isfinite(dist[t]): d['ok'] = False; continue
    p = [t]
    while pred[p[-1]] >= 0: p.append(pred[p[-1]])
    pts = [(q // SX, q % SX) for q in p]
    # 중심선 부드럽게(8방 꺾임 → 굽은 선), 양 끝은 제자리
    if len(pts) > 8:
        arr = np.array(pts, np.float32)
        sm = np.stack([nd.gaussian_filter1d(arr[:, 0], 5.0, mode="nearest"), nd.gaussian_filter1d(arr[:, 1], 5.0, mode="nearest")], 1)
        w8 = np.clip(np.minimum(np.arange(len(arr)), np.arange(len(arr))[::-1]) / 10.0, 0, 1)[:, None]
        sm = arr * (1 - w8) + sm * w8
        dense = []
        for a_, b_ in zip(sm[:-1], sm[1:]):
            n_ = int(np.ceil(np.abs(b_ - a_).max() * 2)) + 1
            for t in np.linspace(0, 1, n_, endpoint=False): dense.append(a_ + (b_ - a_) * t)
        dense.append(sm[-1])
        pts = list(dict.fromkeys((int(round(q[0])), int(round(q[1]))) for q in dense))
    d['ok'] = True; d['len'] = len(pts)
    paths.append((d, pts))
    for (i, j) in pts: ROAD[i, j] = True
# ---------------------------------------------------------------- 흐름(지나는 목적지 수) → 폭
flow = np.zeros((SZ, SX), np.int32)
for d, pts in paths:
    for (i, j) in pts: flow[i, j] += 1 if d['kind'] == '건물' else 6
CEN = np.zeros((SZ, SX), bool)
for d, pts in paths:
    for (i, j) in pts:
        if not RING[i, j]: CEN[i, j] = True
# 선을 부드럽게: 중심선 칸마다 폭 원을 찍음
W = np.where(flow >= 6, 5, np.where(flow >= 2, 4, 3)).astype(np.float32)
wn = noise(3, 2)
PATH = np.zeros((SZ, SX), bool)
ci, cj = np.nonzero(CEN)
for i, j in zip(ci.tolist(), cj.tolist()):
    r_ = W[i, j] / 2 + 0.35 * wn[i, j]
    i0, i1, j0, j1 = max(0, i-4), min(SZ, i+5), max(0, j-4), min(SX, j+5)
    PATH[i0:i1, j0:j1] |= np.hypot(zz[i0:i1, j0:j1] - i, xx[i0:i1, j0:j1] - j) <= r_
PATH = nd.binary_closing(PATH, np.ones((3, 3))) & ~BLOCK
ALLROAD = (PATH | RING) & ~BOXM & ~wet & ~farm
WIDTHCLS = np.where(RING, 9, 0)
for i, j in zip(ci.tolist(), cj.tolist()):
    pass
# 길 높이: 길 칸 땅 높이를 길 안에서 부드럽게
m = ALLROAD.astype(np.float32)
Hs = nd.gaussian_filter(np.where(ALLROAD, G, 0).astype(np.float32), 2.0) / np.maximum(nd.gaussian_filter(m, 2.0), 1e-3)
RH = np.where(ALLROAD, np.round(Hs), G).astype(np.int32)
cut = int(((G - RH) * ALLROAD).clip(0).sum()); fill = int(((RH - G) * ALLROAD).clip(0).sum())
st = dict(목적지=len(DEST), 이음성공=sum(1 for d in DEST if d.get('ok')), 못이음=[d['name'] for d in DEST if not d.get('ok')],
          길칸=int(ALLROAD.sum()), 고리칸=int(RING.sum()), 깎을칸=cut, 쌓을칸=fill, 나무와겹치는길칸=int((ALLROAD & tree).sum()),
          폭별_중심선칸={'3칸': int(((W == 3) & CEN).sum()), '4칸': int(((W == 4) & CEN).sum()), '5칸': int(((W == 5) & CEN).sum())},
          고리=dict(가운데=[CX, CZ], 안반지름=RI, 폭=RW))
np.savez_compressed(WS/f'Editing/14-0/{OUTN}.npz', ROAD=ALLROAD, RING=RING, CEN=CEN, W=W, RH=RH, G=G, BOXM=BOXM, tree=tree, wet=wet, farm=farm, origin=np.array([X0, Z0]))
json.dump(dict(통계=st, 목적지=[{k: v for k, v in d.items() if k in ('name', 'x', 'z', 'kind', 'ok', 'len')} for d in DEST]), open(WS/f'QA/14-0/{OUTN}_설계.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
print(json.dumps(st, ensure_ascii=False, default=int))
# ---------------------------------------------------------------- 구조도
gy, gx = np.gradient(Gs)
sh = np.clip(1 + (-gx - gy) * 0.22, 0.45, 1.5)
base_ = np.clip((G - 140) * 3.2, 0, 255).astype(np.float32)
img = np.stack([base_*0.55, base_*0.72, base_*0.48], -1) * sh[..., None]
img[tree] = img[tree] * 0.55 + np.array([25, 75, 25]) * 0.45
img[farm] = (200, 180, 90)
img[wet] = (70, 120, 220)
img[BOXM] = (95, 95, 115)
img[ALLROAD] = (235, 225, 200)
img[ALLROAD & (W >= 4)] = (245, 200, 120)
img[ALLROAD & (W >= 5)] = (240, 150, 70)
img[RING] = (240, 110, 90)
S_ = 1
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
d_ = ImageDraw.Draw(im)
try: ft = ImageFont.truetype('malgun.ttf', 11); ft2 = ImageFont.truetype('malgun.ttf', 15)
except Exception: ft = ft2 = None
# t367 수관 윤곽
T = np.load(WS/'Editing/14-0/t367_07.npz')
dx, dz = T['dx'].astype(int), T['dz'].astype(int); rx, rz = (dz, -dx)            # 270°
crown = np.zeros((SZ, SX), bool); crown[rz + CZ - Z0, rx + CX - X0] = True
edge = crown & ~nd.binary_erosion(crown)
im_a = np.array(im); im_a[edge] = (30, 160, 30); im = Image.fromarray(im_a); d_ = ImageDraw.Draw(im)
for b in B:
    bb = b['box']; d_.text((bb['x1']-X0+1, bb['z1']-Z0+1), b['label'], fill=(255, 255, 255), font=ft)
for d in DEST:
    c = (255, 230, 0) if d['kind'] == '건물' else (0, 220, 255)
    d_.ellipse([d['j']-2, d['i']-2, d['j']+2, d['i']+2], fill=c)
    if d['kind'] == '바깥': d_.text((d['j']+4, d['i']-6), d['name'], fill=(0, 240, 255), font=ft)
sx_, sz_ = 3082 - X0, 3219 - Z0
d_.polygon([(sx_+9, sz_), (sx_, sz_-5), (sx_, sz_+5)], fill=(255, 0, 255))
lg = ['범례: 주황 굵은 길 5칸 · 노랑 4칸 · 흰 3칸 · 빨강 = 중앙 고리 · 초록 선 = t367 수관(0.7배)', '노란 점 = 건물 입구 · 하늘 점 = 바깥 길 끝 · 분홍 화살 = 스폰(제안 3082,3219, 동쪽 보기)']
cv = Image.new('RGB', (im.width, im.height + 44), (250, 250, 250)); cv.paste(im, (0, 44)); dd = ImageDraw.Draw(cv)
for k, t_ in enumerate(lg): dd.text((8, 4 + 19*k), t_, fill=(0, 0, 0), font=ft2)
cv.save(WS/f'Preview/14-0/{OUTN}_구조도.png')
# 중앙 확대
c0 = im.crop((CX-X0-140, CZ-Z0-120, CX-X0+160, CZ-Z0+120)).resize((900, 720), Image.NEAREST); c0.save(WS/f'Preview/14-0/{OUTN}_중앙확대.png')
