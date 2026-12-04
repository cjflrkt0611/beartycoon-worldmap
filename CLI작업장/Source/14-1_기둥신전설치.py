"""14-1 바람 기둥 신전(샘플 B 창기둥 대성역)으로 정본 하늘 신전 교체 (12/04 사용자 "B대성역이 제일 맘에 들어").

- 14-1_하늘신전설치.py 를 복사해 고침: 설계 = wind_sky_pillar.pillar_b(해자 없음, 집 없음).
- 옛 신전(wind_sky_temple) 블록 중 새 설계에 없는 칸은 공기로(성역 열 밖에 있던 것까지).
- 옛 해자 열(M & ~F): 물 빼고 세계 Y240(설계 y −1)까지 흙, 윗면 풀.

- 설계: review/claude/07-2_마을건축/wind_sky.py wind_sky_temple + 규칙(pipe09.build, 신전은 배치처럼 창 규칙 없이 광원만).
- 원점: 설계 (0,0,0) = 세계 (5062, 241, 1780), 정북. 설계 y −4..77 → 세계 Y237..318(세계 상한 319 안).
- 성역(계단 단, lvl≥0)·해자 열:
  * 설계 y −4(세계 237) 위는 설계 블록만 남기고 공기(나무·풀·옛 땅 걷힘).
  * 단 속 빈칸(설계 y −4..단 윗면−2)은 돌로 메움(석축 속이 빈 굴이 되지 않게).
  * 설계 y −4 아래 빈칸은 땅까지 돌로 받침.
- 해자 바깥 둘레 2칸: 세계 Y240까지 흙(윗면 풀)으로 채워 물이 새지 않게.
- 블록 엔티티: 침대(bed)·통(barrel, 비어 있음).
실행: python -I -X utf8 14-1_하늘신전설치.py preview|write
"""
import sys, os, shutil, json, time, hashlib, struct, pickle, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent
sys.path.insert(0, str(WS/'Source'))
sys.path[:0] = [str(ROOT/'review/claude/07-2_마을건축'), str(ROOT/'review/claude/07-1_경유구조물')]
import b31_io as io
MODE = sys.argv[1] if len(sys.argv) > 1 else 'preview'
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
WORK = WS/'월드/정본작업본_14-1/region'; WORK.mkdir(parents=True, exist_ok=True)
PV = WS/'Preview/14-1'; PV.mkdir(parents=True, exist_ok=True)
QA = WS/'QA/14-1'; QA.mkdir(parents=True, exist_ok=True)
BK = WS/'백업/14-1/' / (sys.argv[2] if len(sys.argv) > 2 else '정본_기둥신전전')   # 두 번째 쓰기(둑 비탈)는 새 백업 폴더
X0, Z0, SX, SZ = 4800, 1600, 512, 352
CX, CY, CZ = 5062, 241, 1780
PX0, PZ0 = 4200, 1000                                   # maya._plateau 배열 원점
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
air_ = lut(lambda n: n in ('air', 'cave_air', 'void_air'))
STONE, DIRT, GRASS = R('stone'), R('dirt'), R('grass_block', snowy='false')
wat0_ = lut(lambda n: n == 'water')
# ---------------- 설계 ----------------
import wind_sky as W, pipe09, wind_sky_pillar as WP
b, rr = pipe09.build(('바람(마야)', 'maya_sky_temple_qb', '', WP.pillar_b))
B = b.b
bo, _ = pipe09.build(('바람(마야)', 'maya_sky_temple', '', W.wind_sky_temple))
BOLD = bo.b
lvl, moat, pox, poz, dF = W._footprint()
log('설계', len(B), rr)
oy = CY + 64                                            # 설계 y=0 → 배열 y
# 창 좌표 → 고원 배열
zz, xx = np.mgrid[0:SZ, 0:SX]
pz, px = zz + Z0 - PZ0, xx + X0 - PX0
ok = (pz >= 0) & (pz < lvl.shape[0]) & (px >= 0) & (px < lvl.shape[1])
L = np.full((SZ, SX), -1, np.int16); L[ok] = lvl[pz[ok], px[ok]]
M = np.zeros((SZ, SX), bool); M[ok] = moat[pz[ok], px[ok]]
F = L >= 0
site = F | M
bank = (nd.distance_transform_edt(~site) <= 2) & ~site
assert not site[0].any() and not site[-1].any() and not site[:, 0].any() and not site[:, -1].any(), '창이 좁음'
# 1) 성역·해자 열: 설계 y −4 위를 비우고, 단 속을 돌로, 아래 빈칸을 돌로 받침
base = oy - 4
for z, x in zip(*np.nonzero(site)):
    col = V[:, z, x]
    col[base:] = AIR
    y = base - 1
    while y > 0 and air_[col[y]]:
        col[y] = STONE; y -= 1
    if F[z, x]:
        top = (int(L[z, x]) + 1) * W.TH - 1                 # 단 윗면(설계 y)
        col[base:oy + top - 1] = STONE                       # 설계 블록이 아래 3)에서 덮어씀
    else:                                                    # 옛 해자 열: 물 빼고 Y240까지 흙·풀
        col[:base][wat0_[col[:base]]] = STONE
        col[base:oy - 1] = DIRT
        col[oy - 1] = GRASS
# 2) 해자 둑: 세계 Y240(설계 y −1)까지 흙, 윗면 풀
nb = 0
for z, x in zip(*np.nonzero(bank)):
    col = V[:, z, x]
    if air_[col[oy - 1]] or not air_[col[oy - 1]] and False:
        pass
    filled = False
    for y in range(oy - 1, 0, -1):
        if not air_[col[y]]: break
        col[y] = DIRT; filled = True
    if filled:
        col[oy - 1] = GRASS; nb += 1
log('둑 채운 열', nb)
# 2b) 둑 바깥 비탈(12/04 독립 검토: 남쪽 둑과 옛 땅 사이 4칸 벽): 둑에서 한 칸 멀어질 때마다 1칸씩만 낮아지게 흙을 돋움
open_ = lut(lambda n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'cornflower', 'azure_bluet', 'oxeye_daisy', 'allium', 'wildflowers', 'bush'))
tree_ = lut(lambda n: n.endswith('_log') or n.endswith('_leaves'))
dist = nd.distance_transform_edt(~site)
ns = 0
for z, x in zip(*np.nonzero((dist > 2) & (dist <= 9))):
    col = V[:, z, x]
    t = 383 - int(np.argmax((~open_[col])[::-1]))
    if tree_[col[t]]: continue
    tgt = oy - 1 - int(math.ceil(dist[z, x] - 2))
    if t >= tgt: continue
    col[t + 1:tgt + 1] = DIRT
    col[t] = DIRT if col[t] == GRASS else col[t]
    col[tgt] = GRASS
    col[tgt + 1:tgt + 3][open_[col[tgt + 1:tgt + 3]]] = AIR
    ns += 1
log('둑 바깥 비탈 돋운 열', ns)
# 2c) 12/04 독립 검토: 옛 해자 자리가 Y240 마른 도랑(바깥 땅 Y242–247, 3칸↑ 절벽 12곳) → 해자·둑 열을 가장 가까운 바깥 땅 높이까지(최고 Y245) 흙, 윗면 풀, 5×5로 고름
gt = 383 - np.argmax((~open_[V0])[::-1], 0)
far = dist >= 3
_, ind = nd.distance_transform_edt(~far, return_indices=True)
tg = np.minimum(gt[ind[0], ind[1]], oy + 4).astype(float)
tg = np.rint(nd.uniform_filter(tg, 5)).astype(int)
fillc = (M & ~F) | ((dist > 0) & (dist < 3))
tcur = 383 - np.argmax((~open_[V])[::-1], 0)                  # 지금 지면(성역 열은 설계 전이라 무의미 → 고정값으로 큰 수)
Hh = np.where(fillc, tg, np.where(F, 9999, tcur)).astype(int)
for _ in range(40):                                           # 메운 땅은 이웃보다 1칸 넘게 높지 않게(길 끝 비탈)
    mn = Hh.copy()
    for sh_ in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        mn = np.minimum(mn, np.roll(Hh, sh_, (0, 1)) + 1)
    Hh = np.where(fillc, np.minimum(Hh, mn), Hh)
tg = Hh
nf = 0
for z, x in zip(*np.nonzero(fillc)):
    col = V[:, z, x]
    t = 383 - int(np.argmax((~open_[col])[::-1]))
    g = int(tg[z, x])
    if g <= t: continue
    if col[t] == GRASS: col[t] = DIRT
    seg = col[t + 1:g]
    seg[open_[seg]] = DIRT
    if open_[col[g]]: col[g] = GRASS
    col[g + 1:g + 3][open_[col[g + 1:g + 3]]] = AIR
    nf += 1
log('옛 해자·둑 돋운 열', nf)
# 3) 설계 블록
cache = {}
def sid(s):
    if s in cache: return cache[s]
    nm, _, pr = s.partition('[')
    props = dict(kv.split('=') for kv in pr.rstrip(']').split(',')) if pr else {}
    cache[s] = R(nm, **props); return cache[s]
ox, oz = CX - X0, CZ - Z0
nold = 0
for (x, y, z), s in BOLD.items():                      # 옛 신전 칸 중 성역 열 밖에 남은 것 걷기
    ax, az, ay = ox + x, oz + z, oy + y
    if 0 <= ax < SX and 0 <= az < SZ and not site[az, ax] and V[ay, az, ax] == sid(s):
        V[ay, az, ax] = AIR; nold += 1
log('성역 밖 옛 신전 칸 걷음', nold)
BE = []
for (x, y, z), s in B.items():
    ax, az, ay = ox + x, oz + z, oy + y
    assert 0 <= ax < SX and 0 <= az < SZ and 0 <= ay < 384, (x, y, z)
    V[ay, az, ax] = sid(s)
    nm = s.split('[')[0]
    if nm.endswith('_bed') or nm == 'barrel':
        BE.append((ax, ay, az, nm))
# 단 속 돌 중 설계상 공기여야 할 칸(설계 블록 위 빈 공간)이 덮였는지: 단 윗면−1 위로는 돌을 넣지 않았으므로 없음
log('놓음, 블록 엔티티', len(BE))
# 3b) 메운 열이 양옆(마주 보는 두 이웃)보다 2칸↑ 낮은 틈(들머리 계단과 대지 사이 1칸 구덩이)은 낮은 쪽 이웃 높이까지 메움
for it in range(3):
    tnow = 383 - np.argmax((~open_[V])[::-1], 0)
    ng = 0
    for z, x in zip(*np.nonzero(fillc)):
        if not (0 < z < SZ - 1 and 0 < x < SX - 1): continue
        t = int(tnow[z, x])
        g = max(min(tnow[z, x - 1], tnow[z, x + 1]), min(tnow[z - 1, x], tnow[z + 1, x]))
        if g < t + 2: continue
        col = V[:, z, x]
        if col[t] == GRASS: col[t] = DIRT
        seg = col[t + 1:g]; seg[open_[seg]] = DIRT
        if open_[col[g]]: col[g] = GRASS
        ng += 1
    log('틈 메움', it, ng)
    if ng == 0: break
wat_ = lut(lambda n: n == 'water')
sub = V[oy - 8:]
w_, a_ = wat_[sub], air_[sub]
leak = []
for dy, dz, dx in ((-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
    m = w_ & np.roll(a_, (-dy, -dz, -dx), (0, 1, 2))
    m[:, [0, -1], :] = False; m[:, :, [0, -1]] = False; m[0] = False
    leak += [(int(x) + X0, int(y) - 8 + CY, int(z) + Z0) for y, z, x in zip(*np.nonzero(m))]
log('물 칸', int(w_.sum()), '물 옆·아래 공기', len(leak), leak[:8])
D = V != V0
ys =np.nonzero(D.any((1, 2)))[0]
qa = {'창': [X0, Z0, X0 + SX - 1, Z0 + SZ - 1], '바뀐칸': int(D.sum()), '블록엔티티': len(BE), '둑열': nb,
      '바뀐칸_y': [int(ys.min() - 64), int(ys.max() - 64)], '설계블록': len(B), '원본해시': hashes,
      '설계와다름': int(sum(1 for (x, y, z), s in B.items() if V[oy + y, oz + z, ox + x] != sid(s)))}
json.dump(qa, open(QA/f'기둥_{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
log(qa)
# ---------------- 그림(위에서 높이) ----------------
from PIL import Image
def hs(VV):
    t = 383 - np.argmax((~air_[VV])[::-1], 0)
    gy, gx = np.gradient(t.astype(float)); sh = np.clip(0.6 + (gx - gy) * 0.12, 0, 1)
    v = np.clip((t - 290) / 90, 0, 1)
    return (np.stack([0.85 * sh, (0.7 + 0.2 * v) * sh, (0.45 + 0.3 * v) * sh], -1) * 255).astype(np.uint8)
Image.fromarray(np.concatenate([hs(V0), np.full((SZ, 8, 3), 30, np.uint8), hs(V)], 1)).save(PV/f'기둥_위에서_전후_{MODE}.png')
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
    e = {'id': (8, 'minecraft:' + ('bed' if nm.endswith('_bed') else 'barrel')),
         'x': I4(ax + X0), 'y': I4(ay - 64), 'z': I4(az + Z0), 'keepPacked': (1, b'\x00')}
    if nm == 'barrel': e['Items'] = (9, (10, []))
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
rrw = {fn: tgt[fn].read_bytes() for fn in REGS}
for cz in range(SZ//16):
    for cx in range(SX//16):
        X, Z = X0+cx*16, Z0+cz*16; fn = f'r.{X//512}.{Z//512}.mca'
        p = io.payload(rrw[fn], (Z % 512//16)*32+X % 512//16)
        if (io.chunk_volume(io.parse(p)[1]) != V[:, cz*16:cz*16+16, cx*16:cx*16+16]).any(): bad += 1
log('다시 읽기 불일치 청크', bad)
if MODE == 'preview':
    for fn in REGS:
        assert hashlib.sha256((AR/fn).read_bytes()).hexdigest() == hashes[fn], '정본이 바뀜!'
    log('정본 해시 그대로')

pickle.dump({'ox': ox, 'oy': oy, 'oz': oz, 'X0': X0, 'Z0': Z0}, open(QA/'기둥_origin.pkl', 'wb'))
