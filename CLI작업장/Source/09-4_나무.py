"""09-4 로비마을 3·4번: 로비 고원 윗면에만 작은 나무(평범한 평야·고원 컨셉, 특징 있는 큰 나무 없음).
배치 원칙(설계 원칙만 참고, 특정 게임 복제 아님):
  - 숲 덩어리는 언덕·둔덕 위에 둠 → 멀리서 보면 시선을 가리는 덩어리(삼각형 가림)라 돌아 들어가야 뒤가 보임
  - 넓은 들판은 비워 둠(숲 덩어리 사이 열린 길 = 걸어갈 방향이 보임)
  - 작은 둔덕 꼭대기에 외딴 나무 한 그루(멀리서 보이는 표지 → 가 보고 싶게)
  - 거석 고리 둘레 나무 고리(입구 한 곳만 열림) → 숲 안에 숨은 빈터
  - 동굴 옆 출구(3358,172,3139) 둘레 몇 그루 → 입구가 반쯤 가려짐
나무 종류: 작은 참나무(줄기 4–6, 잎 반지름 2–3), 자작나무(줄기 5–7, 좁은 잎), 북쪽 일부 작은 가문비(높이 7–9), 덤불(잎 1–2칸). 높이 최대 10.
피하는 곳: 고원 가장자리 절벽 8칸, 경사 급한 곳, 물, 설치 기록 건물의 보관 범위(ex)+4칸(되돌리기와 어긋나지 않게), 계단밭 언덕, 동굴 입구 둘레,
  땅 윗칸이 잔디·흙이 아닌 곳, 위가 빈칸이 아닌 곳.
실행: python -I Source/09-4_나무.py [plan|write]  → Preview/09-4/나무_*.png, QA/09-4/나무_통계.json, Editing/09-4/나무목록.json"""
import sys, os, json, time, gzip, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
QA = WS/'QA/09-4'; PV = WS/'Preview/09-4'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
GX0, GZ0 = 2560, 2560
H = np.load(WS/'Editing/09-4/높이_지금.npy').astype(np.float32)        # 첫 빈칸 y (x,z 2560–4095)
SZ, SX = H.shape
rng = np.random.default_rng(940)
def noise(sig, seed):
    r = np.random.default_rng(seed); a = nd.gaussian_filter(r.standard_normal((SZ//4, SX//4)).astype(np.float32), sig/4)
    a = np.kron(a / (a.std()+1e-6), np.ones((4, 4), np.float32)); return nd.gaussian_filter(a, 2)[:SZ, :SX]
# ---------------------------------------------------------------- 고원 윗면
PL = H >= 163
lab, n = nd.label(PL); sz = nd.sum(PL, lab, range(1, n+1)); PL = lab == (np.argmax(sz)+1)
PL = nd.binary_fill_holes(PL)
edge = nd.distance_transform_edt(PL)
Hs = nd.gaussian_filter(H, 2.0); gy, gx = np.gradient(Hs); slope = np.hypot(gx, gy)
OK = PL & (edge > 8) & (slope < 0.9)
# 설치 기록 보관 범위 + 4
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
EXB = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    b = {k: io.gint(e['ex'][1], k) for k in ('x1', 'z1', 'x2', 'z2')}
    EXB.append(b)
    OK[max(b['z1']-4-GZ0, 0):b['z2']+5-GZ0, max(b['x1']-4-GX0, 0):b['x2']+5-GX0] = False
# 거석 고리 2배가 놓일 자리(+ 마당)도 비움 — 앵커 2970,186,2912, 남쪽으로 펼침
SC = (2970.5, 2930.5)
zz, xx = np.mgrid[0:SZ, 0:SX]; X = xx+GX0; Z = zz+GZ0
dsc = np.hypot(X-SC[0], Z-SC[1])
OK &= dsc > 26
# 계단밭, 동굴 입구, 로비 중앙 마을(건물 많은 곳)은 듬성하게만
TER = np.load(WS/'Editing/09-4/계단밭_범위.npy'); OK[TER[:, 0]-GZ0, TER[:, 1]-GX0] = False
for (mx, mz, r) in ((3358, 3139, 4), (3279, 3208, 5), (3140, 3261, 5), (3337, 3189, 3)):
    OK &= np.hypot(X-mx, Z-mz) > r
TOWN = np.zeros((SZ, SX), bool)
for b in EXB: TOWN[max(b['z1']-GZ0, 0):b['z2']-GZ0, max(b['x1']-GX0, 0):b['x2']-GX0] = True
TOWN = nd.binary_dilation(TOWN, iterations=25)
# ---------------------------------------------------------------- 숲 덩어리 자리: 둔덕 위를 더 좋아함
relief = Hs - nd.gaussian_filter(Hs, 30)
f = noise(28, 1) + 0.45 * np.clip(relief / 4, -1.5, 2.0) + 0.25 * noise(9, 2)
GROVE = OK & (f > 1.05) & ~TOWN
GROVE &= nd.binary_opening(GROVE, np.ones((5, 5)))
EDGE_G = OK & (f > 0.80) & (f <= 1.05) & ~TOWN           # 숲 가장자리: 드문드문
# 나무 후보 → 간격 지키며 뽑기
cand = []
def sample(mask, spacing, p, kind):
    ys, xs = np.nonzero(mask & (rng.random(mask.shape) < p))
    for z, x in zip(ys.tolist(), xs.tolist()): cand.append((x+GX0, z+GZ0, spacing, kind))
sample(GROVE, 5.5, 0.06, 'grove')
sample(EDGE_G, 9.0, 0.010, 'edge')
# 외딴 나무: 둔덕 꼭대기(주변 30칸에서 가장 높음, 숲 밖)
peak = (Hs == nd.maximum_filter(Hs, 61)) & OK & ~GROVE & ~TOWN & (relief > 1.5)
ys, xs = np.nonzero(peak)
lone = [(x+GX0, z+GZ0) for z, x in zip(ys.tolist(), xs.tolist())]
# 거석 고리 둘레 나무 고리(반지름 28–36, 남동쪽 입구 40° 열림)
ang = np.degrees(np.arctan2(Z-SC[1], X-SC[0]))
RING = PL & (edge > 6) & (dsc >= 28) & (dsc <= 37) & ~(np.abs(((ang - 45) + 180) % 360 - 180) < 22) & (slope < 1.1)
sample(RING, 4.5, 0.25, 'ring')
# 옆 출구 둘레 몇 그루
for (cx_, cz_) in ((3352, 3133), (3364, 3131), (3350, 3145)): cand.append((cx_, cz_, 3.5, 'mouth'))
rng.shuffle(cand)
pri = {'mouth': 0, 'ring': 1, 'grove': 2, 'edge': 3}
cand.sort(key=lambda c: pri[c[3]])
taken = []; grid = collections.defaultdict(list)
def free(x, z, sp):
    gx_, gz_ = int(x//8), int(z//8)
    for a in range(gx_-2, gx_+3):
        for b in range(gz_-2, gz_+3):
            for (x2, z2, s2) in grid[(a, b)]:
                if (x-x2)**2 + (z-z2)**2 < max(sp, s2)**2: return False
    return True
for (x, z, sp, kind) in [(x, z, 12, 'lone') for x, z in lone] + cand:
    if free(x, z, sp):
        taken.append((x, z, kind)); grid[(int(x//8), int(z//8))].append((x, z, sp))
log('나무 자리', len(taken), collections.Counter(k for _, _, k in taken))
# ---------------------------------------------------------------- 나무 모양
def tree_cells(kind, x, y, z, r):
    """y = 땅 윗칸 위 첫 칸. 반환 [(dx,dy,dz,블록이름,속성)]"""
    out = []
    LG = lambda t: (t, {'axis': 'y'})
    LV = lambda t: (t, {'distance': '1', 'persistent': 'true', 'waterlogged': 'false'})
    north = z < 3000
    if kind == 'lone': sp = 'oak'
    else:
        u = r.random()
        sp = ('spruce' if (north and u < 0.30) else 'birch' if u < 0.38 else 'bush' if u < 0.50 else 'oak')
    if sp == 'bush':
        lt, n_ = ('oak_leaves' if r.random() < 0.7 else 'spruce_leaves'), int(r.integers(2, 5))
        out.append((0, 0, 0) + LG('oak_log' if lt == 'oak_leaves' else 'spruce_log'))
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for dy in (0, 1):
                    if (dx, dz, dy) == (0, 0, 0): continue
                    if abs(dx)+abs(dz)+dy <= 2 and r.random() < 0.8: out.append((dx, dy, dz) + LV(lt))
        return out, 2, sp
    if sp == 'oak':
        hgt = int(r.integers(4, 7)) + (1 if kind == 'lone' else 0)
        for k in range(hgt): out.append((0, k, 0) + LG('oak_log'))
        rad = [2.6, 2.8, 2.2, 1.3] if kind != 'lone' else [3.0, 3.3, 2.8, 1.6]
        for i, rr in enumerate(rad):
            dy = hgt - 2 + i
            R_ = int(np.ceil(rr))
            for dx in range(-R_, R_+1):
                for dz in range(-R_, R_+1):
                    if dx == 0 and dz == 0 and dy < hgt: continue
                    d = np.hypot(dx, dz)
                    if d <= rr - (0.5 if abs(dx) == R_ and abs(dz) == R_ else 0) and r.random() < (0.95 if d < rr-0.8 else 0.6):
                        out.append((dx, dy, dz) + LV('oak_leaves'))
        return out, hgt + 2, sp
    if sp == 'birch':
        hgt = int(r.integers(5, 8))
        for k in range(hgt): out.append((0, k, 0) + LG('birch_log'))
        for i, rr in enumerate([1.8, 2.2, 2.0, 1.2, 0.5]):
            dy = hgt - 3 + i
            R_ = int(np.ceil(rr))
            for dx in range(-R_, R_+1):
                for dz in range(-R_, R_+1):
                    if dx == 0 and dz == 0 and dy < hgt: continue
                    d = np.hypot(dx, dz)
                    if d <= rr and r.random() < (0.95 if d < rr-0.6 else 0.55): out.append((dx, dy, dz) + LV('birch_leaves'))
        return out, hgt + 2, sp
    # 작은 가문비
    hgt = int(r.integers(6, 9))
    for k in range(hgt): out.append((0, k, 0) + LG('spruce_log'))
    for dy in range(2, hgt+2):
        t = (dy - 2) / max(hgt - 1, 1)
        rr = 2.4 * (1 - t) + 0.4 + (0.5 if dy % 2 == 0 else 0)
        R_ = int(np.ceil(rr))
        for dx in range(-R_, R_+1):
            for dz in range(-R_, R_+1):
                if dx == 0 and dz == 0 and dy < hgt: continue
                if np.hypot(dx, dz) <= rr: out.append((dx, dy, dz) + LV('spruce_leaves'))
    return out, hgt + 2, sp
# ---------------------------------------------------------------- 타일마다 놓기(256×256)
GOOD = None
st = collections.Counter(); placed = []; kinds = collections.Counter()
SAFE_AIR = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet')
TILE = 256
tiles = collections.defaultdict(list)
for (x, z, kind) in taken: tiles[((x-GX0)//TILE, (z-GZ0)//TILE)].append((x, z, kind))
nch = 0
for (tx, tz), lst in sorted(tiles.items()):
    x0, z0 = GX0 + tx*TILE - 8, GZ0 + tz*TILE - 8
    V, (X0, Z0) = L.read_box(x0, z0, x0 + TILE + 15, z0 + TILE + 15); V0 = V.copy()
    names = io.REG.names
    for (x, z, kind) in lst:
        i, k = x - X0, z - Z0
        col = V[:, k, i]
        s = np.array([names[v] not in SAFE_AIR for v in col])
        top = int(np.nonzero(s)[0].max())                             # 배열 번호
        if names[col[top]] not in ('grass_block', 'dirt', 'podzol', 'coarse_dirt'): st['땅이_잔디흙아님'] += 1; continue
        r = np.random.default_rng(hash((x, z)) & 0xffffffff)
        cells, hgt, sp = tree_cells(kind, x, top+1, z, r)
        # 자리 비었는지(나무 몸통 높이 + 잎 칸 대부분)
        ok = True
        for (dx, dy, dz, nm, pr) in cells:
            ii, kk, yy = i+dx, k+dz, top+1+dy
            if not (0 <= ii < V.shape[2] and 0 <= kk < V.shape[1]): ok = False; break
            if names[V[yy, kk, ii]] not in SAFE_AIR and not names[V[yy, kk, ii]].endswith('_leaves'):
                if dx == 0 and dz == 0: ok = False; break
        if not ok: st['자리막힘'] += 1; continue
        for (dx, dy, dz, nm, pr) in cells:
            ii, kk, yy = i+dx, k+dz, top+1+dy
            cur = names[V[yy, kk, ii]]
            if nm.endswith('_log') or cur in SAFE_AIR:
                V[yy, kk, ii] = io.REG.get(nm, **pr)
        if names[col[top]] == 'grass_block': V[top, k, i] = io.REG.get('dirt')
        placed.append(dict(x=x, y=top-64+1, z=z, kind=kind, sp=sp, h=hgt)); kinds[sp] += 1
    D = V != V0
    if MODE == 'write' and D.any():
        L.write_box(V, V0, (X0, Z0), log=lambda *a: None); nch += 1
    st['바뀐칸'] += int(D.sum())
    log('타일', tx, tz, '나무', len(lst))
st['놓은나무'] = len(placed); st['종류'] = dict(kinds); st['자리종류'] = dict(collections.Counter(p['kind'] for p in placed))
st['최고높이'] = max(p['h'] for p in placed) if placed else 0
log(dict(st))
json.dump(placed, open(WS/'Editing/09-4/나무목록.json', 'w'), indent=0)
json.dump(st, open(QA/f'나무_통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 그림: 고원 높이 음영 + 나무 점(종류별 색) + 건물 보관 범위
g = np.clip((H - 140) * 2.5, 0, 255)
sh = np.clip(1 + (-gx - gy) * 0.12, 0.5, 1.4)
img = np.clip(np.stack([g*0.75, g*0.92, g*0.62], -1) * sh[..., None], 0, 255).astype(np.uint8)
img[~PL] = (img[~PL] * 0.45).astype(np.uint8)
im = Image.fromarray(img).crop((0, 100, 1300, 1160)); dr = ImageDraw.Draw(im)
C = {'oak': (30, 110, 30), 'birch': (200, 230, 120), 'spruce': (10, 70, 50), 'bush': (90, 160, 60)}
for b in EXB: dr.rectangle([b['x1']-GX0, b['z1']-GZ0-100, b['x2']-GX0, b['z2']-GZ0-100], outline=(200, 60, 60))
for p in placed:
    x, z = p['x']-GX0, p['z']-GZ0-100; r_ = 3 if p['kind'] == 'lone' else 2
    dr.ellipse([x-r_, z-r_, x+r_, z+r_], fill=C[p['sp']], outline=(255, 255, 0) if p['kind'] == 'lone' else None)
for i in range(0, 1300, 128): dr.text((i+2, 2), str(GX0+i), fill=(255, 255, 255))
for i in range(0, 1060, 128): dr.text((2, i+2), str(GZ0+100+i), fill=(255, 255, 255))
im.save(PV/f'나무_배치{"" if MODE == "write" else "_시험"}.png')
log('끝')
