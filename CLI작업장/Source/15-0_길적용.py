"""15-0 길 적용(정본). 12/07 사용자: 길 시안 2차 + "엘프 입구는 서쪽 끝과 폭포, 폭포는 탐험으로 발견, 길은 서쪽으로만"(3차 노선, 15-0_길설계.py).
노선 = QA/15-0/길노선.json 점(4칸 격자 중심선을 다듬은 점) → 1칸 단위로 선을 그어 폭(큰길 4, 가지·마을 안 3)만큼 칸 길로. 14-2_길적용.py와 같은 방식:
 1) 칸 단위 길 모양(가장자리 잡음), 이미 깐 길(14-0 로비, 14-2 황혼·툰드라)과 그 둘레 1칸은 손대지 않음.
 2) 높이: 다시 읽은 자연 땅 높이를 길 안에서 부드럽게(가우스 2.5) → 반올림, 이웃 길 칸 2 이상 차이 줄이기, 1 높으면 반블록 턱.
 3) 재질(지역마다 2종): 들 = 흙길 + 거친 흙, 늪 = 흙길 + 진흙 다짐, 사막·악지 = 거친 흙 + 자갈, 화산 쪽(용암 가까움) = 거친 흙 + 흙길.
    마을 안: 엘프 = 흙길 + 이끼 조약돌, 화산 아랫마을 = 응회암 벽돌 + 조약돌, 사막 마을 = 사암 + 매끈한 사암. 풀 틈(희미함)·닳은 땅.
 4) 위 4칸 풀·잎 걷음, 모자라면 흙으로 메움, 남으면 깎음. 길 둑(밖 1–3칸) 깎기·메우기.
 5) 마을 안 랜턴 기둥(길 옆 자연 땅): 엘프 = 짙은 참나무 울타리 2 + 랜턴, 화산 = 돌벽돌 담, 사막 = 사암 담.
 물·인공 구조물 열은 건너뜀(다리는 따로: D1 새 석재 다리는 사용자 그림 확인 뒤, 엘프 통나무 다리는 다음 단계).
실행: python -I -X utf8 Source/15-0_길적용.py [plan|write]   (write: 게임 꺼짐 확인, 바뀔 리전을 백업/15-0/길_전/region 에 먼저 복사)"""
import sys, json, time, subprocess, collections, shutil, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower():
    sys.exit('게임(javaw)이 켜져 있어 쓰지 않음')
BK = WS/'백업/15-0/길_전/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
J = json.load(open(WS/'QA/15-0/길노선.json', encoding='utf8'))
X0, Z0, X1, Z1 = 500, 1500, 5300, 4500
SZ, SX = Z1 - Z0, X1 - X0
# ---------------------------------------------------------------- 1) 칸 단위 중심선
seed = np.zeros((SZ, SX), bool); wseed = np.zeros((SZ, SX), np.float32); TOWNC = np.zeros((SZ, SX), np.uint8)
TOWNKIND = {'엘프': 1, '화산': 2, '사막': 3}
for r in J['노선']:
    w = 4 if r['종류'] == '큰길' else 3
    tk = next((v for k, v in TOWNKIND.items() if r['이름'].startswith(k) and r['종류'] == '마을'), 0)
    pts = r['점']
    for (xa, za), (xb, zb) in zip(pts[:-1], pts[1:]):
        n = int(max(abs(xb - xa), abs(zb - za))) + 1
        for t in np.linspace(0, 1, n + 1):
            x, z = int(round(xa + (xb - xa) * t)), int(round(za + (zb - za) * t))
            i, j = z - Z0, x - X0
            if 0 <= i < SZ and 0 <= j < SX:
                seed[i, j] = True; wseed[i, j] = max(wseed[i, j], w)
                if tk: TOWNC[i, j] = tk
dist, (iz, ix) = nd.distance_transform_edt(~seed, return_indices=True)
def noise2(shape, sig, seed_):
    a = nd.gaussian_filter(np.random.default_rng(seed_).standard_normal(shape).astype(np.float32), sig); return a / (a.std() + 1e-6)
wn = noise2((SZ, SX), 4.0, 1501)
ROAD0 = dist <= wseed[iz, ix] / 2 + 0.3 + 0.25 * wn
ROAD0 = nd.binary_closing(ROAD0, np.ones((3, 3))) & nd.binary_opening(ROAD0 | nd.binary_closing(ROAD0, np.ones((3, 3))), np.ones((2, 2)))
TOWN = np.where(ROAD0, TOWNC[iz, ix], 0)
BIG = wseed[iz, ix] >= 4
# 이미 깐 길 + 1칸
OLD = np.zeros((SZ, SX), bool)
for p in ('Editing/14-0/길_재현.npz', 'Editing/14-2/길칸.npz'):
    d = np.load(WS/p); ox_, oz_ = [int(v) for v in d['origin']]; R = d['ROAD']
    zi, xi = np.nonzero(R); gz, gx = zi + oz_ - Z0, xi + ox_ - X0; ok = (gz >= 0) & (gz < SZ) & (gx >= 0) & (gx < SX)
    OLD[gz[ok], gx[ok]] = True
OLD = nd.binary_dilation(OLD, iterations=1)
ROAD0 &= ~OLD
log('길 모양', int(ROAD0.sum()), '칸, 기존 길 겹침 뺌')
# ---------------------------------------------------------------- 바이옴 → 재질 구역
D = np.load(WS/'Editing/12-2/판독_전체_20261207_삼각후.npz')
bn = [str(n) for n in D['biomes']]; BI = D['biome'][Z0:Z1, X0:X1]
def bset(names): return np.isin(BI, [i for i, n in enumerate(bn) if n in names])
SWAMP = nd.binary_closing(nd.binary_opening(bset({'swamp'}), np.ones((5, 5))), np.ones((9, 9)))
DRY = nd.binary_closing(nd.binary_opening(bset({'desert', 'badlands', 'wooded_badlands', 'savanna'}), np.ones((5, 5))), np.ones((9, 9)))
SNOW = nd.binary_closing(nd.binary_opening(bset({b for b in bn if b.startswith(('snowy_', 'frozen_')) or b in ('grove', 'ice_spikes', 'jagged_peaks')}), np.ones((5, 5))), np.ones((9, 9)))
LAVA = nd.binary_dilation(D['lava'][Z0:Z1, X0:X1], iterations=60) if 'lava' in D.files else np.zeros((SZ, SX), bool)
# ---------------------------------------------------------------- 블록 분류(14-2와 같음)
OPEN = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy',
        'cornflower', 'oxeye_daisy', 'azure_bluet', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'moss_carpet', 'allium',
        'lily_of_the_valley', 'red_mushroom', 'brown_mushroom', 'vine', 'glow_lichen', 'pale_moss_carpet', 'cactus_flower', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip',
        'blue_orchid', 'sunflower', 'lilac', 'rose_bush', 'peony', 'tall_dry_grass', 'open_eyeblossom', 'closed_eyeblossom', 'torchflower')
NAT = ('stone', 'dirt', 'grass_block', 'snow_block', 'gravel', 'andesite', 'diorite', 'granite', 'tuff', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'clay',
       'sand', 'red_sand', 'calcite', 'deepslate', 'powder_snow', 'mud', 'dirt_path', 'mycelium', 'sandstone', 'red_sandstone', 'cobblestone', 'mossy_cobblestone', 'basalt', 'smooth_basalt',
       'blackstone', 'bedrock', 'packed_mud', 'dripstone_block', 'pointed_dripstone', 'amethyst_block', 'obsidian', 'magma_block', 'sulfur', 'potent_sulfur', 'pale_moss_block')
FLUIDISH = ('water', 'lava', 'ice', 'packed_ice', 'blue_ice', 'bubble_column', 'kelp', 'kelp_plant', 'seagrass', 'tall_seagrass', 'lily_pad')
def tabs():
    N = io.REG.names
    op = np.array([n in OPEN for n in N]); tr = np.array([n.endswith(('_leaves', '_log', '_wood')) and not n.startswith('stripped') for n in N])
    nat = np.array([n in NAT or n.endswith(('_ore', 'terracotta')) for n in N]); fl = np.array([n in FLUIDISH for n in N])
    return N, op, tr, nat, fl
# ---------------------------------------------------------------- 2) 1차 읽기
TILE = 512; MG = 6
TILES = [(x, z) for z in range(Z0, Z1, TILE) for x in range(X0, X1, TILE)
         if nd.binary_dilation(ROAD0[max(0, z - Z0 - MG):z - Z0 + TILE + MG, max(0, x - X0 - MG):x - X0 + TILE + MG], iterations=1).any()]
GN = np.full((SZ, SX), -999, np.int32); TOPN = np.zeros((SZ, SX), np.int32); BAD = np.zeros((SZ, SX), bool); TREEC = np.zeros((SZ, SX), bool)
for (tx, tz) in TILES:
    x1, z1 = min(tx + TILE, X1) - 1, min(tz + TILE, Z1) - 1
    V, (vx, vz) = L.read_box(tx, tz, x1, z1)
    N, op, tr, nat, fl = tabs()
    solid = ~op[V] & ~tr[V]
    g = 383 - np.argmax(solid[::-1], 0)
    tb = np.take_along_axis(V, g[None], 0)[0]
    yy = np.arange(384)[:, None, None]
    art = (~nat[V] & ~op[V] & ~tr[V] & ~fl[V])
    artn = (art & (yy >= g[None] - 2) & (yy <= g[None] + 6)).any(0)
    trunk = (np.array([n.endswith(('_log', '_wood')) and not n.startswith('stripped') for n in N])[V] & (yy > g[None]) & (yy <= g[None] + 4)).any(0)
    a, b = tz - vz, tx - vx; h, w = z1 - tz + 1, x1 - tx + 1
    sl = (slice(tz - Z0, tz - Z0 + h), slice(tx - X0, tx - X0 + w))
    GN[sl] = g[a:a + h, b:b + w] - 64; TOPN[sl] = tb[a:a + h, b:b + w]
    BAD[sl] = fl[tb[a:a + h, b:b + w]] | artn[a:a + h, b:b + w]; TREEC[sl] = trunk[a:a + h, b:b + w]
    del V
log('1차 읽기 끝, 타일', len(TILES))
N = io.REG.names
ROAD = ROAD0 & ~BAD & (GN > -900) & ~TREEC                        # 나무 줄기·뿌리 밑(머리 위 막힘)은 빼기
skip_bad = int((ROAD0 & BAD).sum())
m = ROAD.astype(np.float32)
Hs = nd.gaussian_filter(np.where(ROAD, GN, 0).astype(np.float32), 2.5) / np.maximum(nd.gaussian_filter(m, 2.5), 1e-3)
RH = np.where(ROAD, np.round(Hs), GN).astype(np.int32)
for _ in range(8):
    mx = nd.grey_dilation(np.where(ROAD, RH, -9999), size=(3, 3)); mn = -nd.grey_dilation(np.where(ROAD, -RH, -9999), size=(3, 3))
    RH = np.where(ROAD & (mx - RH >= 2), RH + 1, RH); RH = np.where(ROAD & (RH - mn >= 2) & (mx - RH < 2), RH - 1, RH)
mx = nd.grey_dilation(np.where(ROAD, RH, -9999), size=(3, 3))
step2 = int((ROAD & (mx - RH >= 2)).sum())
from scipy.stats import norm as _norm
dd = nd.distance_transform_edt(ROAD)
p = np.where(BIG, 0.05, 0.09).astype(np.float32) + np.where(dd <= 1, 0.30, np.where(dd <= 2, 0.08, 0.0))
p += np.clip(noise2((SZ, SX), 7.0, 1531) - 0.5, 0, None) * 0.30
p = np.where(TOWN > 0, 0.04, np.clip(p, 0, 0.8))
score = 0.75 * noise2((SZ, SX), 1.6, 1532) + 0.66 * np.random.default_rng(1533).standard_normal((SZ, SX))
GAP = ROAD & (score > _norm.ppf(1 - p))
WORN = ROAD & ~GAP & nd.binary_dilation(GAP) & (np.random.default_rng(1534).random((SZ, SX)) < 0.55)
nz = noise2((SZ, SX), 1.2, 1541); rr = np.random.default_rng(1543).random((SZ, SX))
dout, (oz, ox) = nd.distance_transform_edt(~ROAD, return_indices=True)
NEAR = (dout > 0) & (dout <= 3.5) & ~BAD & ~TREEC & (GN > -900) & ~OLD
capH = RH[oz, ox] + np.ceil(dout).astype(np.int32)
capL = RH[oz, ox] - np.ceil(dout).astype(np.int32) - 1
CUT = NEAR & (GN > capH) & (GN - capH <= 6)
FILL = NEAR & (GN < capL) & (GN >= capL - 6)
# 랜턴 자리: 노선 랜턴 점에서 길 밖 2–4칸, 자연 땅, 길 높이와 ±1
LANT = []
for (x, z) in J['랜턴']:
    i, j = z - Z0, x - X0
    best = None
    for di in range(-5, 6):
        for dj in range(-5, 6):
            a_, b_ = i + di, j + dj
            if not (0 <= a_ < SZ and 0 <= b_ < SX) or ROAD[a_, b_] or BAD[a_, b_] or TREEC[a_, b_] or GN[a_, b_] < -900: continue
            if not (1.5 <= dout[a_, b_] <= 2.5): continue
            q = (abs(math.hypot(di, dj) - 3), a_, b_)
            if best is None or q < best: best = q
    if best:
        _, a_, b_ = best; tk = int(TOWN[oz[a_, b_], ox[a_, b_]]) or 1
        LANT.append((a_, b_, tk))
st = collections.Counter(길모양칸=int(ROAD0.sum()), 길칸=int(ROAD.sum()), 물인공이라뺌=skip_bad, 늪길칸=int((ROAD & SWAMP).sum()), 마른땅길칸=int((ROAD & DRY).sum()),
                         눈길칸=int((ROAD & SNOW).sum()), 마을안칸=int((TOWN > 0).sum()), 풀틈=int(GAP.sum()), 닳은땅=int(WORN.sum()), 높이차2이상남음=step2,
                         둑깎을열=int(CUT.sum()), 둑메울열=int(FILL.sum()), 랜턴=len(LANT), 랜턴점=len(J['랜턴']),
                         깎을칸=int(((GN - RH) * ROAD).clip(0).sum()), 메울칸=int(((RH - GN) * ROAD).clip(0).sum()))
log(dict(st))
# ---------------------------------------------------------------- 쓰기
S = lambda n, **pp: io.REG.get(n, **pp)
AIR = S('air'); DIRT = S('dirt'); GR = S('grass_block', snowy='false'); SNB = S('snow_block')
def road_top(z, x):
    t = int(TOWN[z, x]); v = nz[z, x]
    if t == 1: return S('mossy_cobblestone') if v > 0.9 else S('dirt_path')
    if t == 2: return S('cobblestone') if v > 0.6 else S('tuff_bricks')
    if t == 3: return S('smooth_sandstone') if v > 0.6 else S('sandstone')
    if SNOW[z, x]: return S('gravel') if v > 0.45 else (S('coarse_dirt') if v < -0.5 else S('dirt_path'))
    if SWAMP[z, x]: return S('packed_mud') if v > 0.7 else S('dirt_path')
    if DRY[z, x]: return S('gravel') if v > 0.5 else S('coarse_dirt')
    if LAVA[z, x]: return S('dirt_path') if v > 0.6 else S('coarse_dirt')
    return S('gravel') if v > 1.3 else (S('coarse_dirt') if v < -1.0 else S('dirt_path'))
def slab_for(z, x):
    t = int(TOWN[z, x])
    if t == 2: return S('tuff_brick_slab', type='bottom', waterlogged='false')
    if t == 3 or DRY[z, x]: return S('sandstone_slab', type='bottom', waterlogged='false')
    if SWAMP[z, x]: return S('mud_brick_slab', type='bottom', waterlogged='false')
    return S('mossy_cobblestone_slab', type='bottom', waterlogged='false') if not SNOW[z, x] else S('cobblestone_slab', type='bottom', waterlogged='false')
KEEP = ('dirt_path', 'coarse_dirt', 'gravel', 'rooted_dirt', 'mud', 'packed_mud')
regs_plan = set(); changed_cols = 0; lant_done = 0
if MODE == 'write': BK.mkdir(parents=True, exist_ok=True)
for (tx, tz) in TILES:
    x1, z1 = min(tx + TILE, X1) - 1, min(tz + TILE, Z1) - 1
    V, (vx, vz) = L.read_box(tx, tz, x1, z1); V0 = V.copy()
    N, op, tr, nat, fl = tabs()
    lv = np.array([n.endswith('_leaves') for n in N])
    a0, b0 = tz - Z0, tx - X0; h, w = z1 - tz + 1, x1 - tx + 1
    zs, xs = np.nonzero(ROAD[a0:a0 + h, b0:b0 + w])
    for z, x in zip((zs + a0).tolist(), (xs + b0).tolist()):
        col = V[:, z + Z0 - vz, x + X0 - vx]
        y = int(RH[z, x]) + 64; g = int(GN[z, x]) + 64
        orig = int(TOPN[z, x]); origsnow = N[orig] == 'snow_block'
        if g > y and (op[col[y - 2:y + 1]]).any(): continue
        if g > y: col[y + 1:g + 1] = AIR
        elif g < y: col[g + 1:y] = DIRT
        if N[orig] in KEEP and not TOWN[z, x]: top = orig
        elif GAP[z, x]:
            top = SNB if (SNOW[z, x] and origsnow) else (S('grass_block', snowy='true') if SNOW[z, x] else (orig if N[orig] in ('sand', 'red_sand', 'mud') or N[orig].endswith('terracotta') else GR))
        elif WORN[z, x] and not TOWN[z, x]:
            top = [S('coarse_dirt'), S('rooted_dirt'), S('gravel') if (SNOW[z, x] or DRY[z, x]) else S('coarse_dirt'), S('dirt_path')][int(rr[z, x] * 4)]
        else: top = road_top(z, x)
        col[y] = top
        for k in range(1, 5):
            if op[col[y + k]] or lv[col[y + k]]: col[y + k] = AIR
        if N[orig] in KEEP: pass
        elif GAP[z, x] and not SNOW[z, x] and not DRY[z, x] and rr[z, x] < 0.4: col[y + 1] = S('short_grass') if rr[z, x] < 0.3 else S('leaf_litter', facing='north', segment_amount='2')
        elif GAP[z, x] and SNOW[z, x] and top != SNB and rr[z, x] < 0.7: col[y + 1] = S('snow', layers='1')
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            z2, x2 = z + dz, x + dx
            if 0 <= z2 < SZ and 0 <= x2 < SX and ROAD[z2, x2] and RH[z2, x2] == RH[z, x] + 1:
                col[y + 1] = slab_for(z, x); break
    zs, xs = np.nonzero((CUT | FILL)[a0:a0 + h, b0:b0 + w])
    for z, x in zip((zs + a0).tolist(), (xs + b0).tolist()):
        col = V[:, z + Z0 - vz, x + X0 - vx]
        g = int(GN[z, x]) + 64; orig = int(TOPN[z, x])
        if not nat[orig]: continue
        if CUT[z, x]:
            t = int(capH[z, x]) + 64
            if (op[col[t - 3:t + 1]] | tr[col[t - 3:t + 1]]).any(): continue
            col[t + 1:g + 1] = AIR
            col[t] = orig if N[orig] in ('grass_block', 'snow_block', 'podzol', 'coarse_dirt', 'gravel', 'sand', 'red_sand', 'mud', 'pale_moss_block') or N[orig].endswith('terracotta') else (SNB if SNOW[z, x] else GR)
            for k in range(1, 4):
                if op[col[t + k]]: col[t + k] = AIR
        else:
            t = int(capL[z, x]) + 64
            above = col[g + 1:g + 4].copy()
            col[g:t] = DIRT if not N[orig] in ('sand', 'red_sand') else orig; col[t] = orig
            for k in range(3):
                if op[above[k]] and col[t + 1 + k] == AIR: col[t + 1 + k] = above[k]
    for (a_, b_, tk) in LANT:
        if not (a0 <= a_ < a0 + h and b0 <= b_ < b0 + w): continue
        col = V[:, a_ + Z0 - vz, b_ + X0 - vx]
        g = int(GN[a_, b_]) + 64
        if FILL[a_, b_]: g = int(capL[a_, b_]) + 64
        if CUT[a_, b_]: g = int(capH[a_, b_]) + 64
        if not nat[col[g]]: continue
        post = {1: S('dark_oak_fence', north='false', south='false', east='false', west='false', waterlogged='false'),
                2: S('stone_brick_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false'),
                3: S('sandstone_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')}[tk]
        col[g + 1] = post; col[g + 2] = post; col[g + 3] = S('lantern', hanging='false', waterlogged='false')
        for k in range(4, 6):
            if op[col[g + k]] or lv[col[g + k]]: col[g + k] = AIR
        lant_done += 1
    Dm = V != V0
    changed_cols += int(Dm.any(0).sum())
    if Dm.any():
        rs = {f'r.{X // 512}.{Z // 512}.mca' for X in range(vx, vx + V.shape[2], 16) for Z in range(vz, vz + V.shape[1], 16) if Dm[:, Z - vz:Z - vz + 16, X - vx:X - vx + 16].any()}
        regs_plan |= rs
        if MODE == 'write':
            for f in rs:
                if not (BK/f).exists(): shutil.copy2(L.AR/f, BK/f)
            L.write_box(V, V0, (vx, vz), log=lambda *a: None)
    log('타일', tx, tz, '바뀐 열', int(Dm.any(0).sum()))
    del V, V0
st['바뀐열'] = changed_cols; st['랜턴놓음'] = lant_done; st['바뀐리전'] = sorted(regs_plan)
np.savez_compressed(WS/'Editing/15-0/길/길칸.npz', ROAD=ROAD, RH=RH, GAP=GAP, TOWN=TOWN, GN=GN, CUT=CUT, FILL=FILL, origin=np.array([X0, Z0]),
                    LANT=np.array([(b_ + X0, a_ + Z0, tk) for a_, b_, tk in LANT]))
json.dump(dict(st), open(WS/f'QA/15-0/길적용_{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
log('끝', json.dumps(dict(st), ensure_ascii=False, default=int))
