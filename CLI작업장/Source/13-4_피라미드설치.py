"""13-4 사막 큰 피라미드 5차(던전) 설치 + 작은 피라미드 지우기 (12/03 사용자 "설치 진행").

- 큰 피라미드: 정본 기존 큰 피라미드 가운데 (4968, 3493) 자리. 설계 원점(피라미드 가운데, y=0 = 땅 위 첫 칸) = 세계 (4968, G0+1, 3493), G0 = 67.
  설계 받침 발자국(반폭 P=151) 안: 설계 밖 블록은 땅(G0) 위는 공기, 아래 빈칸은 사암. 피라미드 속(inside)은 사암으로 꽉 채우고 던전 빈칸(meta air)을 판다.
  발자국 밖 설계 블록(오벨리스크 등)은 밑을 땅까지 사암으로 받침. 모래 바다(설계 4차 서쪽)는 넣지 않음(세계 모래 언덕 그대로).
- 작은 피라미드: 가운데 (5218, 3448) 둘레 땅 높이보다 3칸↑ 솟은 덩어리를 걷고, 테두리 땅 높이를 안으로 고르게 이어 모래(4칸)·사암으로 메움.
- 상자·화로·해골은 블록 엔티티를 함께 넣음(상자 비어 있음).
실행: python -I -X utf8 13-4_피라미드설치.py preview|write
"""
import sys, os, shutil, json, time, hashlib, struct, pickle
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent
sys.path.insert(0, str(WS/'Source'))
sys.path[:0] = [str(ROOT/'review/claude/07-2_마을건축'), str(ROOT/'review/claude/07-1_경유구조물')]
import b31_io as io
MODE = sys.argv[1] if len(sys.argv) > 1 else 'preview'
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
WORK = WS/'월드/정본작업본_13-4/region'; WORK.mkdir(parents=True, exist_ok=True)
PV = WS/'Preview/13-4'; PV.mkdir(parents=True, exist_ok=True)
QA = WS/'QA/13-4'; QA.mkdir(parents=True, exist_ok=True)
BK = WS/'백업/13-4/정본_피라미드전'
X0, Z0, SX, SZ = 4704, 3296, 656, 400
CX, CZ, G0 = 4968, 3493, 67
SCX, SCZ = 5218, 3448
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
REGS = sorted({f'r.{(X0+cx*16)//512}.{(Z0+cz*16)//512}.mca' for cz in range(SZ//16) for cx in range(SX//16)})
raws = {fn: (AR/fn).read_bytes() for fn in REGS}
hashes = {fn: hashlib.sha256(r).hexdigest() for fn, r in raws.items()}
V = np.zeros((384, SZ, SX), np.int16)
for cz in range(SZ//16):
    for cx in range(SX//16):
        X, Z = X0+cx*16, Z0+cz*16; fn = f'r.{X//512}.{Z//512}.mca'
        p = io.payload(raws[fn], (Z % 512//16)*32+X % 512//16)
        V[:, cz*16:cz*16+16, cx*16:cx*16+16] = io.chunk_volume(io.parse(p)[1])
V0 = V.copy()
log('정본 읽음', {k: v[:10] for k, v in hashes.items()})
R = io.REG.get
N = io.REG.names
AIR = io.AIR
def lut(f): return np.array([f(n) for n in N] + [False]*8192, bool)
SAND, SST = R('sand'), R('sandstone')
air_ = lut(lambda n: n in ('air', 'cave_air', 'void_air'))
openl = lut(lambda n: n in ('air', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'cactus', 'cave_air'))
top = 383 - np.argmax((~openl[V])[::-1], 0) - 64                       # 땅/구조 윗면 세계 y
xs = np.arange(SX) + X0; zs = np.arange(SZ) + Z0
XX, ZZ = np.meshgrid(xs, zs)
# ---------------- 작은 피라미드 걷기 ----------------
ds = np.maximum(abs(XX - SCX), abs(ZZ - SCZ))
ring = (ds >= 84) & (ds <= 90)
gring = float(np.median(top[ring]))
rng0 = np.random.default_rng(134)
noise = nd.gaussian_filter(rng0.standard_normal((SZ, SX)), 6); noise /= noise.std()
mask = (ds + 4 * noise <= 84) | ((abs(XX - 5215) <= 16) & (ZZ >= SCZ + 60) & (ZZ <= SCZ + 104))
mask = nd.binary_closing(mask, iterations=3)
g = top.astype(float).copy()
g[mask] = gring
for _ in range(600):                                                    # 테두리 높이를 안으로 고르게(라플라스)
    gs = (np.roll(g, 1, 0) + np.roll(g, -1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 1)) / 4
    g[mask] = gs[mask]
dune = nd.gaussian_filter(rng0.standard_normal((SZ, SX)), 22); dune *= 1.6 / dune.std()
g[mask] += dune[mask] * np.clip(nd.distance_transform_edt(mask) / 12, 0, 1)[mask]
gn = np.rint(g).astype(int)
for z, x in zip(*np.nonzero(mask)):
    t = int(gn[z, x])
    col = V[:, z, x]
    col[t + 65:] = AIR
    for y in range(t - 30, t + 1):
        if y + 64 < 0: continue
        col[y + 64] = SAND if y > t - 4 else SST
log('작은 피라미드 걷음 열', int(mask.sum()), '테두리 땅', gring)
# ---------------- 큰 피라미드 설계 ----------------
import desert_pyr5 as D5
b, Dm = D5.exterior('큰 피라미드 5차(던전)', 21, P=151, H=130, podium_h=16, gallery_h=22)
D5.dungeon(b, Dm)
B = b.b; A = b.meta['air']; meta = b.meta
P, Bh, y0, Yr, Ytop = Dm['P'], Dm['B'], Dm['y0'], Dm['Yr'], Dm['Ytop']
log('설계', len(B), '빈칸', len(A))
ox, oz, oy = CX - X0, CZ - Z0, G0 + 1 + 64                              # 설계 (0,0,0) → 배열 칸
d = np.maximum(abs(XX - CX), abs(ZZ - CZ))
foot = d <= P
waterl = lut(lambda n: n == 'water')
# 1) 발자국 안: 땅(G0) 위 전부 공기, G0 이하 빈칸은 사암
for z, x in zip(*np.nonzero(foot)):
    col = V[:, z, x]
    col[G0 + 65:] = AIR
    seg = col[:G0 + 65]
    seg[air_[seg] | waterl[seg]] = SST
# 1b) 받침 밖 14칸: 땅이 받침 땅보다 높으면 비탈로 깎음(모래 절벽 없게)
for z, x in zip(*np.nonzero((d > P) & (d <= P + 14))):
    lim = G0 + int((d[z, x] - P) * 0.8)
    t = int(top[z, x])
    low = G0 - int((d[z, x] - P) * 0.4)
    if t < low:
        col = V[:, z, x]
        for yy in range(t + 1, low + 1):
            col[yy + 64] = SAND
        for yy in range(low + 1, low + 4):
            if not air_[col[yy + 64]] and openl[col[yy + 64]]: col[yy + 64] = AIR
        continue
    if t > lim:
        col = V[:, z, x]
        col[lim + 65:t + 69] = AIR
        col[lim + 64] = SAND
        for yy in range(lim + 61, lim + 64):
            if air_[col[yy]]: col[yy] = SAND
# 1c) 받침 둘레 3칸 안 선인장 걷기
cac = lut(lambda n: n == 'cactus')
nearp = (d > P) & (d <= P + 3)
for z, x in zip(*np.nonzero(nearp)):
    c = cac[V[:, z, x]]
    if c.any(): V[c, z, x] = AIR
# 2) 피라미드 속 채움(받침 + 몸체)
for yy in range(0, Ytop + 1):
    half = P - yy if yy < y0 else Bh - max(0, yy - Yr)
    if half < 0: break
    V[oy + yy, oz - half:oz + half + 1, ox - half:ox + half + 1] = SST
# 3) 설계 블록
cache = {}
def sid(s):
    if s in cache: return cache[s]
    nm, _, pr = s.partition('[')
    props = dict(kv.split('=') for kv in pr.rstrip(']').split(',')) if pr else {}
    cache[s] = R(nm, **props); return cache[s]
cols_out = {}
BE = []
for (x, y, z), s in B.items():
    ax, az, ay = ox + x, oz + z, oy + y
    if not (0 <= ax < SX and 0 <= az < SZ): continue
    V[ay, az, ax] = sid(s)
    if max(abs(x), abs(z)) > P:
        cols_out[(az, ax)] = min(cols_out.get((az, ax), 999), ay)
    nm = s.split('[')[0]
    if nm in ('chest', 'soul_campfire', 'skeleton_skull'):
        BE.append((ax, ay, az, nm))
# 4) 던전 빈칸
for (x, y, z) in A:
    V[oy + y, oz + z, ox + x] = AIR
# 5) 발자국 밖 설계 블록 받침
for (az, ax), ay in cols_out.items():
    y = ay - 1
    while y > 0 and openl[V[y, az, ax]]:
        V[y, az, ax] = SST; y -= 1
log('놓음, 블록 엔티티', len(BE))
# 6) 모래 무너짐 검사(모래·자갈 아래 빈칸) → 사암으로
grav = lut(lambda n: n in ('sand', 'gravel', 'red_sand'))
fall = grav[V[1:]] & air_[V[:-1]]
fz = np.nonzero(fall)
for y, z, x in zip(*fz):
    V[y + 1, z, x] = SST
log('뜰 모래 → 사암', len(fz[0]))
D = V != V0
qa = {'창': [X0, Z0, X0 + SX - 1, Z0 + SZ - 1], '바뀐칸': int(D.sum()), '작은피라미드_걷은열': int(mask.sum()), '블록엔티티': len(BE),
      '바뀐칸_y': [int(np.nonzero(D.any((1, 2)))[0].min() - 64), int(np.nonzero(D.any((1, 2)))[0].max() - 64)], '원본해시': hashes}
# 던전 빈칸이 세계에서 비었는지
miss = sum(1 for (x, y, z) in A if V[oy + y, oz + z, ox + x] != AIR and not ((x, y, z) in B))
qa['던전빈칸_불일치'] = miss
json.dump(qa, open(QA/f'{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
log(qa)
# ---------------- 그림(위에서 높이) ----------------
from PIL import Image
def hs(VV):
    t = 383 - np.argmax((~air_[VV])[::-1], 0)
    gy, gx = np.gradient(t.astype(float)); sh = np.clip(0.6 + (gx - gy) * 0.12, 0, 1)
    v = np.clip((t - 120) / 160, 0, 1)
    return (np.stack([0.85 * sh, (0.7 + 0.2 * v) * sh, (0.45 + 0.3 * v) * sh], -1) * 255).astype(np.uint8)
Image.fromarray(np.concatenate([hs(V0), np.full((SZ, 8, 3), 30, np.uint8), hs(V)], 1)).save(PV/f'위에서_전후_{MODE}.png')
# ---------------- 쓰기 ----------------
if MODE == 'preview':
    tgt = {}
    for fn in REGS:
        shutil.copy2(AR/fn, WORK/fn); tgt[fn] = WORK/fn
elif MODE == 'write':
    BK.mkdir(parents=True, exist_ok=True)
    for fn in REGS:
        if not (BK/fn).exists(): shutil.copy2(AR/fn, BK/fn)
        assert hashlib.sha256((BK/fn).read_bytes()).hexdigest() == hashes[fn]
    tgt = {fn: AR/fn for fn in REGS}
else:
    sys.exit('preview|write')
I4 = lambda n: (3, struct.pack('>i', int(n)))
def be_nbt(ax, ay, az, nm):
    e = {'id': (8, 'minecraft:' + ('campfire' if nm == 'soul_campfire' else 'skull' if nm == 'skeleton_skull' else 'chest')),
         'x': I4(ax + X0), 'y': I4(ay - 64), 'z': I4(az + Z0), 'keepPacked': (1, b'\x00')}
    if nm == 'chest': e['Items'] = (9, (10, []))
    return e
for fn in REGS:
    raw = tgt[fn].read_bytes(); patches = {}
    rx, rz = int(fn.split('.')[1]), int(fn.split('.')[2])
    for cz in range(SZ//16):
        for cx in range(SX//16):
            X, Z = X0+cx*16, Z0+cz*16
            if (X//512, Z//512) != (rx, rz): continue
            sl = (slice(None), slice(cz*16, cz*16+16), slice(cx*16, cx*16+16))
            d_ = D[sl]
            if not d_.any(): continue
            i = (Z % 512//16)*32 + X % 512//16
            name, root = io.parse(io.payload(raw, i)); v = io.chunk_volume(root)
            assert (v == V0[sl]).all()
            new = V[sl].astype(np.int32)
            for tag in ('fluid_ticks', 'block_ticks'):
                if tag in root:
                    et, arr = root[tag][1]; root[tag] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
            et, arr = root['block_entities'][1] if 'block_entities' in root else (10, [])
            arr = [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]
            arr += [be_nbt(*e) for e in BE if cz*16 <= e[2] < cz*16+16 and cx*16 <= e[0] < cx*16+16]
            root['block_entities'] = (9, (10, arr))
            io.store_volume(root, new, v)
            nn = ~air_[new]; t_ = 384-np.argmax(nn[::-1], axis=0); t_[~nn.any(0)] = 0
            hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
            for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
            for s in root['sections'][1][1]:
                for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
            root['isLightOn'] = (1, b'\x00')
            patches[i] = io.serialize(name, root)
    if patches:
        io.write_region(tgt[fn], raw, patches); log('씀', tgt[fn], len(patches))
bad = 0
rr = {fn: tgt[fn].read_bytes() for fn in REGS}
for cz in range(SZ//16):
    for cx in range(SX//16):
        X, Z = X0+cx*16, Z0+cz*16; fn = f'r.{X//512}.{Z//512}.mca'
        p = io.payload(rr[fn], (Z % 512//16)*32+X % 512//16)
        if (io.chunk_volume(io.parse(p)[1]) != V[:, cz*16:cz*16+16, cx*16:cx*16+16]).any(): bad += 1
log('다시 읽기 불일치 청크', bad)
if MODE == 'preview':
    for fn in REGS:
        assert hashlib.sha256((AR/fn).read_bytes()).hexdigest() == hashes[fn], '정본이 바뀜!'
    log('정본 해시 그대로')
pickle.dump({'ox': ox, 'oy': oy, 'oz': oz, 'X0': X0, 'Z0': Z0, 'G0': G0}, open(QA/'origin.pkl', 'wb'))
