"""14-2 황혼의 숲·툰드라 길 깔기(12/04 사용자 "길은 시안대로 진행", 재질은 권장안: 황혼 = 흙길·풀 틈 희미함, 툰드라 = 눈 걷고 자갈·거친 흙 섞은 다진 길).
노선 = Editing/14-2/길노선.npz(14-2_길설계.py, 2칸 격자 중심선·폭) → 칸 단위로 다시 그림.
 1) 칸 단위 길: 중심선 점(2칸 간격)에서 폭/2+0.3 안 = 길, 닫기로 매끈. 물·얼음 윗면·인공 구조물 열은 빼고 그대로 둠(석교·성문은 이미 길).
 2) 높이: 세계를 다시 읽은 자연 땅 높이(풀·눈 층·나무 뺌)를 길 안에서 부드럽게(가우스 2.5) → 반올림. 이웃 길 칸이 1 높으면 턱 반블록.
 3) 재질: 눈 바이옴(snowy_*·frozen_*)이면 툰드라 길, 아니면 황혼 흙길. 풀 틈(가장자리·덩어리 잡음)은 원래 윗면(풀/눈 블록) 그대로, 그 둘레 일부 닳은 땅.
 4) 위 4칸 풀·눈 층·잎 걷음, 모자라면 흙으로 메움, 남으면 깎음.
 5) 길 둑: 길 밖 1–3칸 자연 땅이 길보다 거리보다 높으면 깎고(윗면 원래 재질), 낮으면 흙으로 메워 비탈(물·인공·나무 줄기 열은 그대로).
실행: python -I -X utf8 Source/14-2_길적용.py [plan|write] [base=리전폴더]  (base를 주면 그 폴더에 씀 = 작업본 시험)"""
import sys, json, time, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 and '=' not in sys.argv[1] else 'plan'
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
BASE = Path(ARG['base']) if 'base' in ARG else L.AR
DOWRITE = MODE == 'write' or 'base' in ARG
if MODE == 'write' and 'base' not in ARG and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower():
    sys.exit('게임(javaw)이 켜져 있어 쓰지 않음')
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
R = np.load(WS/'Editing/14-2/길노선.npz'); RX0, RZ0 = [int(v) for v in R['origin']]; K = int(R['K'])
CEN, Wc = R['CEN'], R['W']
SZ, SX = CEN.shape[0] * K, CEN.shape[1] * K
X0, Z0 = RX0, RZ0
# ---------------------------------------------------------------- 1) 칸 단위 길 모양
seed = np.zeros((SZ, SX), bool); wseed = np.zeros((SZ, SX), np.float32)
ci, cj = np.nonzero(CEN)
seed[ci * K, cj * K] = True; wseed[ci * K, cj * K] = Wc[ci, cj]
dist, (iz, ix) = nd.distance_transform_edt(~seed, return_indices=True)
def noise2(shape, sig, seed_):
    a = nd.gaussian_filter(np.random.default_rng(seed_).standard_normal(shape).astype(np.float32), sig); return a / (a.std() + 1e-6)
wn = noise2((SZ, SX), 4.0, 1421)
ROAD0 = dist <= wseed[iz, ix] / 2 + 0.3 + 0.25 * wn
ROAD0 = nd.binary_closing(ROAD0, np.ones((3, 3))) & nd.binary_opening(ROAD0 | nd.binary_closing(ROAD0, np.ones((3, 3))), np.ones((2, 2)))
BIG = wseed[iz, ix] >= 4
log('길 모양', int(ROAD0.sum()), '칸')
# ---------------------------------------------------------------- 판독 자료로 바이옴(눈 → 툰드라 길)
D = np.load(WS/'Editing/12-2/판독_전체_20261128_2014.npz')
bn = [str(n) for n in D['biomes']]
snowb = np.array([n.startswith(('snowy_', 'frozen_')) or n in ('ice_spikes', 'grove', 'jagged_peaks') for n in bn])
SNOW = snowb[D['biome'][Z0:Z0 + SZ, X0:X0 + SX]]
SNOW = nd.binary_closing(nd.binary_opening(SNOW, np.ones((5, 5))), np.ones((9, 9)))   # 바이옴 경계 잔무늬 없앰
# ---------------------------------------------------------------- 블록 분류
OPEN = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy',
        'cornflower', 'oxeye_daisy', 'azure_bluet', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'moss_carpet', 'allium',
        'lily_of_the_valley', 'red_mushroom', 'brown_mushroom', 'vine', 'glow_lichen')
NAT = ('stone', 'dirt', 'grass_block', 'snow_block', 'gravel', 'andesite', 'diorite', 'granite', 'tuff', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'clay',
       'sand', 'calcite', 'deepslate', 'powder_snow', 'mud', 'dirt_path', 'mycelium', 'sandstone', 'cobblestone', 'mossy_cobblestone', 'basalt', 'smooth_basalt',
       'blackstone', 'bedrock', 'packed_mud', 'dripstone_block', 'pointed_dripstone', 'amethyst_block', 'obsidian', 'magma_block', 'sulfur', 'potent_sulfur')
FLUIDISH = ('water', 'lava', 'ice', 'packed_ice', 'blue_ice', 'bubble_column', 'kelp', 'kelp_plant', 'seagrass', 'tall_seagrass')
def tabs():
    N = io.REG.names
    op = np.array([n in OPEN for n in N]); tr = np.array([n.endswith(('_leaves', '_log', '_wood')) and not n.startswith('stripped') for n in N])
    nat = np.array([n in NAT or n.endswith('_ore') for n in N]); fl = np.array([n in FLUIDISH for n in N])
    return N, op, tr, nat, fl
# ---------------------------------------------------------------- 2) 1차 읽기: 자연 땅 높이·막힘
TILE = 512; MG = 6
TILES = [(x, z) for z in range(Z0, Z0 + SZ, TILE) for x in range(X0, X0 + SX, TILE)
         if ROAD0[z - Z0:z - Z0 + TILE, x - X0:x - X0 + TILE].any() or nd.binary_dilation(ROAD0[max(0, z - Z0 - MG):z - Z0 + TILE + MG, max(0, x - X0 - MG):x - X0 + TILE + MG], iterations=1).any()]
GN = np.full((SZ, SX), -999, np.int32)        # 자연 땅 꼭대기(풀·눈 층·나무 뺌)
TOPN = np.zeros((SZ, SX), np.int32)           # 그 칸 블록 번호
BAD = np.zeros((SZ, SX), bool)                # 물·얼음 윗면, 땅 위 6칸 안 인공 블록
TREEC = np.zeros((SZ, SX), bool)              # 땅 위 1–3칸 나무 줄기
def tile_read(tx, tz):
    x1, z1 = min(tx + TILE, X0 + SX) - 1, min(tz + TILE, Z0 + SZ) - 1
    V, (vx, vz) = L.read_box(tx, tz, x1, z1, base=BASE)
    return V, vx, vz, x1, z1
for (tx, tz) in TILES:
    V, vx, vz, x1, z1 = tile_read(tx, tz)
    N, op, tr, nat, fl = tabs()
    solid = ~op[V] & ~tr[V]
    g = 383 - np.argmax(solid[::-1], 0)
    tb = np.take_along_axis(V, g[None], 0)[0]
    yy = np.arange(384)[:, None, None]
    art = (~nat[V] & ~op[V] & ~tr[V] & ~np.array([n in FLUIDISH for n in N])[V])
    artn = (art & (yy >= g[None] - 2) & (yy <= g[None] + 6)).any(0)
    trunk = (np.array([n.endswith(('_log', '_wood')) and not n.startswith('stripped') for n in N])[V] & (yy > g[None]) & (yy <= g[None] + 3)).any(0)
    a, b = tz - vz, tx - vx; h, w = z1 - tz + 1, x1 - tx + 1
    sl = (slice(tz - Z0, tz - Z0 + h), slice(tx - X0, tx - X0 + w))
    GN[sl] = g[a:a + h, b:b + w] - 64; TOPN[sl] = tb[a:a + h, b:b + w]
    BAD[sl] = fl[tb[a:a + h, b:b + w]] | artn[a:a + h, b:b + w]; TREEC[sl] = trunk[a:a + h, b:b + w]
    del V
log('1차 읽기 끝, 타일', len(TILES))
N = io.REG.names
ROAD = ROAD0 & ~BAD & (GN > -900)
skip_bad = int((ROAD0 & BAD).sum())
# ---------------------------------------------------------------- 높이
m = ROAD.astype(np.float32)
Hs = nd.gaussian_filter(np.where(ROAD, GN, 0).astype(np.float32), 2.5) / np.maximum(nd.gaussian_filter(m, 2.5), 1e-3)
RH = np.where(ROAD, np.round(Hs), GN).astype(np.int32)
# 길 칸 사이 높이 차 2 이상 줄이기: 몇 번 이웃 평균 쪽으로
for _ in range(6):
    mx = nd.grey_dilation(np.where(ROAD, RH, -9999), size=(3, 3)); mn = -nd.grey_dilation(np.where(ROAD, -RH, -9999), size=(3, 3))
    RH = np.where(ROAD & (mx - RH >= 2), RH + 1, RH); RH = np.where(ROAD & (RH - mn >= 2) & (mx - RH < 2), RH - 1, RH)
mx = nd.grey_dilation(np.where(ROAD, RH, -9999), size=(3, 3))
step2 = int((ROAD & (mx - RH >= 2)).sum())
# ---------------------------------------------------------------- 풀 틈(희미함)·닳은 땅
from scipy.stats import norm as _norm
dd = nd.distance_transform_edt(ROAD)
p = np.where(BIG, 0.05, 0.09).astype(np.float32) + np.where(dd <= 1, 0.30, np.where(dd <= 2, 0.08, 0.0))
p += np.clip(noise2((SZ, SX), 7.0, 1431) - 0.5, 0, None) * 0.30
p = np.clip(p, 0, 0.8)
score = 0.75 * noise2((SZ, SX), 1.6, 1432) + 0.66 * np.random.default_rng(1433).standard_normal((SZ, SX))
GAP = ROAD & (score > _norm.ppf(1 - p))
WORN = ROAD & ~GAP & nd.binary_dilation(GAP) & (np.random.default_rng(1434).random((SZ, SX)) < 0.55)
nz = noise2((SZ, SX), 1.2, 1441); nz2 = noise2((SZ, SX), 2.5, 1442); rr = np.random.default_rng(1443).random((SZ, SX))
# ---------------------------------------------------------------- 둑(길 밖 1–3칸)
dout, (oz, ox) = nd.distance_transform_edt(~ROAD, return_indices=True)
NEAR = (dout > 0) & (dout <= 3.5) & ~BAD & ~TREEC & (GN > -900)
capH = RH[oz, ox] + np.ceil(dout).astype(np.int32)
capL = RH[oz, ox] - np.ceil(dout).astype(np.int32) - 1
CUT = NEAR & (GN > capH) & (GN - capH <= 6)                             # 깊은 절벽·동굴 입구 벽은 그대로
FILL = NEAR & (GN < capL) & (GN >= capL - 6)
st = collections.Counter(길모양칸=int(ROAD0.sum()), 길칸=int(ROAD.sum()), 물얼음인공이라뺌=skip_bad, 툰드라길칸=int((ROAD & SNOW).sum()), 황혼길칸=int((ROAD & ~SNOW).sum()),
                         풀틈=int(GAP.sum()), 닳은땅=int(WORN.sum()), 높이차2이상남음=step2, 둑깎을열=int(CUT.sum()), 둑메울열=int(FILL.sum()),
                         깎을칸=int(((GN - RH) * ROAD).clip(0).sum()), 메울칸=int(((RH - GN) * ROAD).clip(0).sum()))
log(dict(st))
# ---------------------------------------------------------------- 쓰기
S = lambda n, **pp: io.REG.get(n, **pp)
AIR = S('air'); DIRT = S('dirt'); GR = S('grass_block', snowy='false'); SNB = S('snow_block')
def road_top(z, x):
    if SNOW[z, x]:
        return S('gravel') if nz[z, x] > 0.45 else (S('coarse_dirt') if nz[z, x] < -0.5 else S('dirt_path'))
    return S('gravel') if nz[z, x] > 1.3 else (S('coarse_dirt') if nz[z, x] < -1.1 else S('dirt_path'))
SLAB_T = S('mossy_cobblestone_slab', type='bottom', waterlogged='false'); SLAB_N = S('cobblestone_slab', type='bottom', waterlogged='false')
regs = set(); changed_cols = 0
for (tx, tz) in TILES:
    x0_, z0_ = max(tx - MG, X0), max(tz - MG, Z0)
    x1, z1 = min(tx + TILE, X0 + SX) - 1, min(tz + TILE, Z0 + SZ) - 1
    # 이 타일이 맡는 칸(겹침 없이)
    V, (vx, vz) = L.read_box(tx, tz, x1, z1, base=BASE); V0 = V.copy()
    N, op, tr, nat, fl = tabs()
    lv = np.array([n.endswith('_leaves') for n in N])
    a0, b0 = tz - Z0, tx - X0; h, w = z1 - tz + 1, x1 - tx + 1
    zs, xs = np.nonzero(ROAD[a0:a0 + h, b0:b0 + w])
    for z, x in zip((zs + a0).tolist(), (xs + b0).tolist()):
        col = V[:, z + Z0 - vz, x + X0 - vx]
        y = int(RH[z, x]) + 64; g = int(GN[z, x]) + 64
        orig = int(TOPN[z, x]); origsnow = N[orig] == 'snow_block'
        if g > y and (op[col[y - 2:y + 1]]).any(): continue                # 길 높이 밑이 빔(동굴 천장 위) → 그대로
        if g > y: col[y + 1:g + 1] = AIR
        elif g < y: col[g + 1:y] = DIRT
        if N[orig] in ('dirt_path', 'coarse_dirt', 'gravel', 'rooted_dirt', 'dirt', 'mud', 'packed_mud'):
            top = orig                                                     # 원래 길 재질은 그대로(기존 길 끊지 않음)
        elif GAP[z, x]:
            top = SNB if (SNOW[z, x] and origsnow) else (S('grass_block', snowy='true') if SNOW[z, x] else GR)
        elif WORN[z, x]:
            top = [S('coarse_dirt'), S('rooted_dirt'), S('gravel') if SNOW[z, x] else S('coarse_dirt'), S('dirt_path')][int(rr[z, x] * 4)]
        else:
            top = road_top(z, x)
        col[y] = top
        for k in range(1, 5):
            if op[col[y + k]] or lv[col[y + k]]: col[y + k] = AIR
        if N[orig] in ('dirt_path', 'coarse_dirt', 'gravel', 'rooted_dirt', 'dirt', 'mud', 'packed_mud'): pass
        elif GAP[z, x] and not SNOW[z, x] and rr[z, x] < 0.4: col[y + 1] = S('short_grass') if rr[z, x] < 0.3 else S('leaf_litter', facing='north', segment_amount='2')
        elif GAP[z, x] and SNOW[z, x] and top != SNB and rr[z, x] < 0.7: col[y + 1] = S('snow', layers='1')
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            z2, x2 = z + dz, x + dx
            if 0 <= z2 < SZ and 0 <= x2 < SX and ROAD[z2, x2] and RH[z2, x2] == RH[z, x] + 1:
                col[y + 1] = SLAB_N if SNOW[z, x] else SLAB_T; break
    zs, xs = np.nonzero((CUT | FILL)[a0:a0 + h, b0:b0 + w])
    for z, x in zip((zs + a0).tolist(), (xs + b0).tolist()):
        col = V[:, z + Z0 - vz, x + X0 - vx]
        g = int(GN[z, x]) + 64; orig = int(TOPN[z, x])
        if not nat[orig]: continue
        if CUT[z, x]:
            t = int(capH[z, x]) + 64
            if (op[col[t - 3:t + 1]] | tr[col[t - 3:t + 1]]).any(): continue   # 깎은 뒤 밑이 빔(동굴 천장·처마) → 그대로
            col[t + 1:g + 1] = AIR
            col[t] = orig if N[orig] in ('grass_block', 'snow_block', 'podzol', 'coarse_dirt', 'gravel') else (SNB if SNOW[z, x] else GR)
            for k in range(1, 4):
                if op[col[t + k]]: col[t + k] = AIR
            if SNOW[z, x] and N[col[t]] != 'snow_block' and N[col[t + 1]] == 'air': col[t + 1] = S('snow', layers='1')
        else:
            t = int(capL[z, x]) + 64
            above = col[g + 1:g + 4].copy()
            col[g:t] = DIRT; col[t] = orig
            for k in range(3):
                if op[above[k]] and col[t + 1 + k] == AIR: col[t + 1 + k] = above[k]
    Dm = V != V0
    changed_cols += int(Dm.any(0).sum())
    if Dm.any():
        regs |= {f'r.{X // 512}.{Z // 512}.mca' for X in range(vx, vx + V.shape[2], 16) for Z in range(vz, vz + V.shape[1], 16) if Dm[:, Z - vz:Z - vz + 16, X - vx:X - vx + 16].any()}
        if DOWRITE: L.write_box(V, V0, (vx, vz), base=BASE, log=lambda *a: None)
    log('타일', tx, tz, '바뀐 열', int(Dm.any(0).sum()))
    del V, V0
st['바뀐열'] = changed_cols; st['바뀐리전'] = sorted(regs)
np.savez_compressed(WS/'Editing/14-2/길칸.npz', ROAD=ROAD, RH=RH, GAP=GAP, SNOW=SNOW, GN=GN, CUT=CUT, FILL=FILL, origin=np.array([X0, Z0]))
out = WS/f'QA/14-2/길적용_{MODE}{"_작업본" if "base" in ARG else ""}.json'
json.dump(dict(st), open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
log('끝', json.dumps(dict(st), ensure_ascii=False, default=int))
