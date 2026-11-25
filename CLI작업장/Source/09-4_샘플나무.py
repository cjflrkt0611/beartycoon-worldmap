"""09-4 로비마을 3·4번 다시(11/23 사용자 "나무는 이제부터 샘플나무를 사용"): 09-4_나무.py 로 만든 나무를 걷고, 사용자 나무 디자인(샘플 나무,
`review/claude/나무분류/나무/t###.npz`, 번호 = 디자인 세계 표지판)으로 다시 심는다.
고른 샘플(평범한 평야·고원, 높이 13 이하, 색유리·발광석 장식 나무 뺌):
  참나무 잎: 소 t071 t078 t202 t124 t125 t126 / 중 t072 t082 t199 t123 t056 t242 t243 t244 t245 t241 t037 t039 t040
  자작 잎: t122 t121 t257 t134 t150 t255 t258
  가문비 잎(북쪽 z<3000 에만 섞음): t148 t285 t206 t208 t220 t009 t154 t115 t207 t010 t231 t288 t113
  줄기는 잎에 맞춰 바꿈(로비 = 평범한 숲): 참나무 잎 → 참나무 줄기·울타리, 자작 → 자작, 가문비 → 가문비. 잎은 썩지 않게(persistent).
  돌림 0·90·180·270 무작위. 외딴 나무(둔덕 꼭대기)는 중 크기 참나무.
자리: 09-4_나무.py 와 같은 원칙(숲 덩어리는 둔덕 위 = 시선 가림, 들판 비움, 외딴 나무, 거석 고리 빈터 고리(남동 입구), 동굴 옆 출구 둘레)·같은 금지 구역.
  나무끼리 간격 = 두 수관 반지름 합 × 0.75 (샘플이 더 커서 그루 수는 줄어듦).
걷기: 백업(고치기 전)과 비교해 지금 참나무·자작·가문비 줄기·잎이고 백업과 다른 칸 → 백업 블록으로. 계단밭 범위 안은 빈칸으로(꼭대기 참나무).
  줄기 밑 흙(잔디였던 칸)은 잔디로 되돌림.
실행: python -I Source/09-4_샘플나무.py [plan|write]  → Preview/09-4/샘플나무_*.png, QA/09-4/샘플나무_통계.json"""
import sys, os, json, time, gzip, collections, zlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
QA = WS/'QA/09-4'; PV = WS/'Preview/09-4'
TD = WS.parent/'review/claude/나무분류/나무'
BKR = WS/'백업/09-4/건축배치_전/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
OAK = 't071 t078 t202 t124 t125 t126 t072 t082 t199 t123 t056 t242 t243 t244 t245 t241 t037 t039 t040'.split()
BIRCH = 't122 t121 t257 t134 t150 t255 t258'.split()
SPRUCE = 't148 t285 t206 t208 t220 t009 t154 t115 t207 t010 t231 t288 t113'.split()
WOODS = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'crimson', 'warped')
def parse_key(k):
    if '[' not in k: return k, {}
    n, p = k[:-1].split('[', 1); return n, dict(kv.split('=', 1) for kv in p.split(','))
ROT = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
def rot_props(p, r):
    p = dict(p)
    for _ in range(r):
        q = dict(p)
        for a in ('north', 'east', 'south', 'west'):
            if a in p: q[ROT[a]] = p[a]
        if 'facing' in p and p['facing'] in ROT: q['facing'] = ROT[p['facing']]
        if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
        p = q
    return p
def load_tree(t, kind):
    d = np.load(TD/f'{t}.npz', allow_pickle=True); v = d['v']; pal = [str(s) for s in d['pal']]
    wood = {'oak': 'oak', 'birch': 'birch', 'spruce': 'spruce'}[kind]
    cells = []
    for i, k in enumerate(pal):
        n, p = parse_key(k); s = n.replace('minecraft:', '')
        if s in ('air', 'white_wool', 'green_wool') or s.endswith(('_sign', '_wool')): continue
        for w in WOODS:
            if s.startswith(w + '_') and s.endswith(('_log', '_wood', '_fence', '_fence_gate', '_planks', '_slab', '_stairs', '_trapdoor', '_button')) and not s.startswith('stripped'):
                s = wood + s[len(w):]; break
            if s.startswith('stripped_' + w + '_'): s = 'stripped_' + wood + s[len('stripped_' + w):]; break
        if s.endswith('_leaves'): p = dict(p, persistent='true')
        ys, zs, xs = np.nonzero(v == i)
        keep = ys >= 75                                            # y11 이상(전시판 위)
        for y, z, x in zip(ys[keep], zs[keep], xs[keep]): cells.append((int(x), int(y) - 75, int(z), s, p))
    logs = [(x, z) for x, y, z, s, p in cells if y == 0 and s.endswith(('_log', '_wood'))]
    if not logs: logs = [(x, z) for x, y, z, s, p in cells if y == 0]
    cx = int(round(np.mean([a for a, _ in logs]))); cz = int(round(np.mean([b for _, b in logs])))
    base = {(x - cx, z - cz) for x, z in logs}
    out = [(x - cx, y, z - cz, s, p) for x, y, z, s, p in cells]
    rad = max(np.hypot(x, z) for x, y, z, s, p in out) + 0.5
    hgt = max(y for x, y, z, s, p in out) + 1
    return dict(t=t, kind=kind, cells=out, base=base, r=rad, h=hgt)
TREES = {'oak': [load_tree(t, 'oak') for t in OAK], 'birch': [load_tree(t, 'birch') for t in BIRCH], 'spruce': [load_tree(t, 'spruce') for t in SPRUCE]}
log('샘플', {k: len(v) for k, v in TREES.items()}, '최대 높이', max(t['h'] for v in TREES.values() for t in v))
# ---------------------------------------------------------------- 자리(09-4_나무.py 와 같은 원칙)
GX0, GZ0 = 2560, 2560
H = np.load(WS/'Editing/09-4/높이_지금.npy').astype(np.float32); SZ, SX = H.shape
rng = np.random.default_rng(941)
def noise(sig, seed):
    r = np.random.default_rng(seed); a = nd.gaussian_filter(r.standard_normal((SZ//4, SX//4)).astype(np.float32), sig/4)
    a = np.kron(a / (a.std()+1e-6), np.ones((4, 4), np.float32)); return nd.gaussian_filter(a, 2)[:SZ, :SX]
PL = H >= 163; lab, n = nd.label(PL); sz = nd.sum(PL, lab, range(1, n+1)); PL = nd.binary_fill_holes(lab == (np.argmax(sz)+1))
edge = nd.distance_transform_edt(PL)
Hs = nd.gaussian_filter(H, 2.0); gy, gx = np.gradient(Hs); slope = np.hypot(gx, gy)
OK = PL & (edge > 9) & (slope < 0.9)
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
EXB = [{k: io.gint(e['ex'][1], k) for k in ('x1', 'z1', 'x2', 'z2')} for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]]
for b in EXB: OK[max(b['z1']-6-GZ0, 0):b['z2']+7-GZ0, max(b['x1']-6-GX0, 0):b['x2']+7-GX0] = False
zz, xx = np.mgrid[0:SZ, 0:SX]; X = xx+GX0; Z = zz+GZ0
SC = (2970.5, 2930.5); dsc = np.hypot(X-SC[0], Z-SC[1]); OK &= dsc > 30
TER = np.load(WS/'Editing/09-4/계단밭_범위.npy'); TERM = np.zeros((SZ, SX), bool); TERM[TER[:, 0]-GZ0, TER[:, 1]-GX0] = True
OK &= ~nd.binary_dilation(TERM, iterations=4)
for (mx, mz, r) in ((3358, 3139, 6), (3279, 3208, 7), (3140, 3261, 7), (3337, 3189, 5)): OK &= np.hypot(X-mx, Z-mz) > r
TOWN = np.zeros((SZ, SX), bool)
for b in EXB: TOWN[max(b['z1']-GZ0, 0):b['z2']-GZ0, max(b['x1']-GX0, 0):b['x2']-GX0] = True
TOWN = nd.binary_dilation(TOWN, iterations=25)
relief = Hs - nd.gaussian_filter(Hs, 30)
f = noise(28, 1) + 0.45 * np.clip(relief / 4, -1.5, 2.0) + 0.25 * noise(9, 2)
GROVE = OK & (f > 1.05) & ~TOWN; GROVE &= nd.binary_opening(GROVE, np.ones((5, 5)))
EDGE_G = OK & (f > 0.80) & (f <= 1.05) & ~TOWN
cand = []
def sample(mask, p, kind):
    ys, xs = np.nonzero(mask & (rng.random(mask.shape) < p))
    for z, x in zip(ys.tolist(), xs.tolist()): cand.append((x+GX0, z+GZ0, kind))
sample(GROVE, 0.05, 'grove'); sample(EDGE_G, 0.006, 'edge')
peak = (Hs == nd.maximum_filter(Hs, 61)) & OK & ~GROVE & ~TOWN & (relief > 1.5)
pk = np.argwhere(peak); lone = []
for z, x in pk:                                            # 평평한 꼭대기에 여러 점 → 40칸 안에 하나만
    if all((x-a)**2 + (z-b)**2 > 40**2 for a, b in lone): lone.append((x, z))
ang = np.degrees(np.arctan2(Z-SC[1], X-SC[0]))
RING = PL & (edge > 6) & (dsc >= 30) & (dsc <= 40) & ~(np.abs(((ang - 45) + 180) % 360 - 180) < 22) & (slope < 1.1)
sample(RING, 0.2, 'ring')
for (cx_, cz_) in ((3350, 3131), (3366, 3129), (3348, 3147)): cand.append((cx_, cz_, 'mouth'))
rng.shuffle(cand); pri = {'mouth': 0, 'ring': 1, 'grove': 2, 'edge': 3}; cand.sort(key=lambda c: pri[c[2]])
def pick_tree(x, z, kind):
    r = np.random.default_rng(zlib.crc32(f'{x},{z}'.encode()))
    if kind == 'lone': return TREES['oak'][int(r.integers(6, len(TREES['oak'])))], int(r.integers(4))
    u = r.random()
    fam = 'spruce' if (z < 3000 and u < 0.35) else 'birch' if u < 0.30 or (z >= 3000 and u < 0.33) else 'oak'
    lst = TREES[fam]
    if kind == 'ring' or kind == 'mouth': lst = [t for t in lst if t['h'] <= 11] or lst
    return lst[int(r.integers(len(lst)))], int(r.integers(4))
taken = []; grid = collections.defaultdict(list)
def free(x, z, rr):
    gx_, gz_ = int(x//16), int(z//16)
    for a in range(gx_-2, gx_+3):
        for b in range(gz_-2, gz_+3):
            for (x2, z2, r2) in grid[(a, b)]:
                if (x-x2)**2 + (z-z2)**2 < (0.75*(rr+r2))**2: return False
    return True
for (x, z, kind) in [(x+GX0, z+GZ0, 'lone') for x, z in lone] + cand:
    tr, rot = pick_tree(x, z, kind)
    rr = tr['r'] if kind != 'lone' else tr['r'] + 6
    if free(x, z, rr): taken.append((x, z, kind, tr, rot)); grid[(int(x//16), int(z//16))].append((x, z, rr))
log('자리', len(taken), collections.Counter(k for *_, k, _t, _r in [(a, b, c, d, e) for a, b, c, d, e in taken]))
# ---------------------------------------------------------------- 타일마다: 옛 나무 걷기 → 샘플 심기
TREE_OLD = lambda n: n in ('oak_log', 'birch_log', 'spruce_log', 'oak_leaves', 'birch_leaves', 'spruce_leaves')
SAFE = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet')
TILE = 256
tiles = collections.defaultdict(list)
for it in taken: tiles[((it[0]-GX0)//TILE, (it[1]-GZ0)//TILE)].append(it)
for tx in range(0, 6):
    for tz in range(0, 6): tiles.setdefault((tx, tz), [])
st = collections.Counter(); placed = []
for PASS in (1, 2):
 for (tx, tz), lst in sorted(tiles.items()):
     x0, z0 = max(GX0 + tx*TILE - 16, GX0), max(GZ0 + tz*TILE - 16, GZ0)
     x1, z1 = min(GX0 + (tx+1)*TILE + 15, GX0 + 1535), min(GZ0 + (tz+1)*TILE + 15, GZ0 + 1535)
     V, (X0, Z0) = L.read_box(x0, z0, x1, z1); V0 = V.copy()
     B, _ = L.read_box(x0, z0, x1, z1, base=BKR)
     names = io.REG.names
     isold = np.array([TREE_OLD(n) for n in names])
     # 1) 옛 나무 걷기(이번 단계가 놓은 것만: 백업과 다른 칸)
     m = isold[V] & (V != B) & (PASS == 1)
     core = np.zeros(V.shape[1:], bool); core[GZ0 + tz*TILE - Z0:GZ0 + (tz+1)*TILE - Z0, GX0 + tx*TILE - X0:GX0 + (tx+1)*TILE - X0] = True
     m &= core[None]
     if m.any():
         tm = np.zeros(m.shape[1:], bool)
         tz_, tx_ = np.nonzero(TERM[max(Z0-GZ0, 0):Z0-GZ0+V.shape[1], max(X0-GX0, 0):X0-GX0+V.shape[2]])
         # 계단밭 범위(타일 좌표로)
         TT = np.zeros(m.shape[1:], bool)
         zr = np.arange(V.shape[1]) + Z0 - GZ0; xr = np.arange(V.shape[2]) + X0 - GX0
         okz = (zr >= 0) & (zr < SZ); okx = (xr >= 0) & (xr < SX)
         TT[np.ix_(okz, okx)] = TERM[np.ix_(zr[okz], xr[okx])]
         air = io.REG.get('air')
         V[m] = np.where(TT[None].repeat(V.shape[0], 0)[m], air, B[m])
         st['옛나무칸_걷음'] += int(m.sum())
         # 줄기 밑 흙 → 잔디(백업에서 잔디였던 칸)
         logs_rm = m & np.array([n.endswith('_log') for n in io.REG.names])[V0]
         below = np.zeros_like(logs_rm); below[:-1] = logs_rm[1:]
         g = below & (B == io.REG.get('grass_block', snowy='false')) & (V == io.REG.get('dirt'))
         V[g] = B[g]; st['줄기밑_잔디로'] += int(g.sum())
     names = io.REG.names
     # 2) 샘플 심기
     for (x, z, kind, tr, rot) in (lst if PASS == 2 else []):
         i, k = x - X0, z - Z0
         col = V[:, k, i]
         s = np.array([names[v] not in SAFE for v in col]); top = int(np.nonzero(s)[0].max())
         if names[col[top]] not in ('grass_block', 'dirt', 'podzol', 'coarse_dirt'): st['땅아님'] += 1; continue
         # 줄기 밑 칸들의 땅 높이 차이 2 이하
         bh = []
         for (bx, bz) in tr['base']:
             bx, bz = [(bx, bz), (-bz, bx), (-bx, -bz), (bz, -bx)][rot]
             c2 = V[:, k+bz, i+bx]; s2 = np.array([names[v] not in SAFE for v in c2]); bh.append(int(np.nonzero(s2)[0].max()))
         if max(bh) - min(bh) > 2 or max(bh) > top + 1: st['비탈'] += 1; continue
         y0 = top + 1
         cells = []
         for (dx, dy, dz, s_, p_) in tr['cells']:
             dx, dz = [(dx, dz), (-dz, dx), (-dx, -dz), (dz, -dx)][rot]
             cells.append((dx, dy, dz, s_, rot_props(p_, rot)))
         ok = True
         for (dx, dy, dz, s_, p_) in cells:
             ii, kk, yy = i+dx, k+dz, y0+dy
             if not (0 <= ii < V.shape[2] and 0 <= kk < V.shape[1]): ok = False; break
             cur = names[V[yy, kk, ii]]
             if cur not in SAFE and not cur.endswith('_leaves') and (s_.endswith(('_log', '_wood')) or dy < 3): ok = False; break
         if not ok: st['자리막힘'] += 1; continue
         for (dx, dy, dz, s_, p_) in cells:
             ii, kk, yy = i+dx, k+dz, y0+dy
             cur = names[V[yy, kk, ii]]
             if s_.endswith(('_log', '_wood')) or cur in SAFE:
                 V[yy, kk, ii] = io.REG.get(s_, **p_)
         # 줄기 밑이 뜨면 같은 나무로 땅까지
         for (bx, bz) in tr['base']:
             bx, bz = [(bx, bz), (-bz, bx), (-bx, -bz), (bz, -bx)][rot]
             yy = y0 - 1
             while names[V[yy, k+bz, i+bx]] in SAFE and yy > y0 - 4:
                 V[yy, k+bz, i+bx] = io.REG.get({'oak': 'oak_wood', 'birch': 'birch_wood', 'spruce': 'spruce_wood'}[tr['kind']], axis='y'); yy -= 1
         placed.append(dict(x=int(x), y=int(y0-64), z=int(z), kind=kind, t=tr['t'], fam=tr['kind'], rot=rot, h=tr['h'])); names = io.REG.names
     D = V != V0
     st['바뀐칸'] += int(D.sum())
     if MODE == 'write' and D.any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
     if lst or D.any(): log('타일', tx, tz, '심음', sum(1 for p in placed if (p['x']-GX0)//TILE == tx and (p['z']-GZ0)//TILE == tz))
st['심은나무'] = len(placed); st['계열'] = dict(collections.Counter(p['fam'] for p in placed)); st['자리종류'] = dict(collections.Counter(p['kind'] for p in placed))
st['쓴샘플'] = dict(collections.Counter(p['t'] for p in placed)); st['최고높이'] = max(p['h'] for p in placed)
log({k: v for k, v in st.items() if k != '쓴샘플'})
json.dump(placed, open(WS/'Editing/09-4/샘플나무목록.json', 'w'), indent=0)
json.dump(st, open(QA/f'샘플나무_통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
g = np.clip((H - 140) * 2.5, 0, 255); sh = np.clip(1 + (-gx - gy) * 0.12, 0.5, 1.4)
img = np.clip(np.stack([g*0.75, g*0.92, g*0.62], -1) * sh[..., None], 0, 255).astype(np.uint8); img[~PL] = (img[~PL] * 0.45).astype(np.uint8)
im = Image.fromarray(img).crop((0, 100, 1300, 1160)); dr = ImageDraw.Draw(im)
C = {'oak': (30, 110, 30), 'birch': (200, 230, 120), 'spruce': (10, 70, 50)}
for b in EXB: dr.rectangle([b['x1']-GX0, b['z1']-GZ0-100, b['x2']-GX0, b['z2']-GZ0-100], outline=(200, 60, 60))
for p in placed:
    x, z = p['x']-GX0, p['z']-GZ0-100; r_ = 4 if p['kind'] == 'lone' else 3
    dr.ellipse([x-r_, z-r_, x+r_, z+r_], fill=C[p['fam']], outline=(255, 255, 0) if p['kind'] == 'lone' else None)
for i in range(0, 1300, 128): dr.text((i+2, 2), str(GX0+i), fill=(255, 255, 255))
for i in range(0, 1060, 128): dr.text((2, i+2), str(GZ0+100+i), fill=(255, 255, 255))
im.save(PV/f'샘플나무_배치{"" if MODE == "write" else "_시험"}.png')
log('끝')
