"""15-2 흙길 2차(읽기만 → 목록 Editing/15-2/고침_흙길2.json). 독립 검토(review/claude/15-2_흙길_독립검토.md) A·B·C 반영.
A 길 지도 밖 1–2칸에 남은 옛 턱 반블록(이끼 조약돌·조약돌·돌벽돌·사암·진흙벽돌·응회암벽돌 반블록, 아래쪽 계단):
  보통 → 진흙 벽돌 반블록(밑 흙), 툰드라 → 둘레 지면 + 눈 4켜(눈 없으면 걷기), 사막·모래밭 → 걷기.
  툰드라 길 옆 1–2칸 자갈·거친 흙·뿌리 흙·흙길·조약돌 → 둘레 지면(+눈 덮개).
B 바이옴은 사막이 아니어도 둘레 자연 지면 60%↑가 모래·사암이면 사막처럼(흙길 → 모래, 턱 걷기).
C 보통 지역 길 가장자리 바깥 1칸에 흙길을 덩어리 잡음으로 듬성듬성 덧붙여 곧은 가장자리를 깸(길 안쪽은 그대로 흙길).
설치 건물 상자(+2칸)와 로비 중앙 고리는 건드리지 않는다."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
D = np.load(WS/'Editing/15-2/길지도.npz'); J = json.load(open(WS/'QA/15-2/길재질조사.json', encoding='utf8'))
SRC = D['SRC'] > 0; BIO = D['BIO']; BN = J['바이옴이름']
for c in json.load(open(WS/'Editing/15-2/고침_흙길.json', encoding='utf8'))['칸']: SRC[c['z'], c['x']] = True
b = np.load(WS/'Editing/14-0/길_v2.npz'); ox, oz = b['origin']
RING = np.zeros_like(SRC); zz, xx = np.nonzero(b['RING']); RING[zz+oz, xx+ox] = True
BLD = np.zeros_like(SRC)
for e in json.load(open(WS/'Editing/15-1/나무시안/설치상자.json', encoding='utf8')):
    x0, z0, x1, z1 = e['box'][:4]; BLD[max(z0-2, 0):z1+3, max(x0-2, 0):x1+3] = True
# 길 칸 바이옴을 둘레로 번지게(가장 가까운 길 칸의 바이옴)
_, (iz, ix) = nd.distance_transform_edt(~((BIO >= 0) & SRC), return_indices=True)
NEAR = np.zeros_like(SRC); NEAR = nd.binary_dilation(SRC, np.ones((5, 5), bool)) & ~SRC
SNOWB = {i for i, n in enumerate(BN) if n.split(':')[1] in ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'frozen_peaks', 'frozen_river', 'grove', 'ice_spikes', 'jagged_peaks', 'snowy_beach')}
DESB = {i for i, n in enumerate(BN) if n.split(':')[1] == 'desert'}
STEP = {'mossy_cobblestone_slab', 'cobblestone_slab', 'stone_brick_slab', 'mossy_stone_brick_slab', 'sandstone_slab', 'smooth_sandstone_slab', 'mud_brick_slab', 'tuff_brick_slab', 'stone_brick_stairs', 'mossy_cobblestone_stairs', 'cobblestone_stairs', 'sandstone_stairs'}
TRACE = {'gravel', 'coarse_dirt', 'rooted_dirt', 'dirt_path', 'cobblestone', 'mossy_cobblestone'}
SANDY = {'sand', 'sandstone', 'red_sand', 'smooth_sandstone', 'cut_sandstone'}
NATG = {'snow_block', 'grass_block', 'dirt', 'stone', 'gravel', 'coarse_dirt', 'packed_ice', 'ice', 'calcite', 'andesite', 'tuff', 'podzol', 'moss_block', 'diorite', 'granite', 'sand', 'sandstone', 'red_sand', 'terracotta', 'mud', 'clay'}
EDGE_OK = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt'}
DP = io.REG.get('minecraft:dirt_path'); SAND = io.REG.get('minecraft:sand'); SST = io.REG.get('minecraft:sandstone'); DIRT = io.REG.get('minecraft:dirt')
MBS = io.REG.get('minecraft:mud_brick_slab', type='bottom', waterlogged='false'); AIR = io.AIR; SNOW = io.REG.get('minecraft:snow_block')
SNOWL = {k: io.REG.get('minecraft:snow', layers=str(k)) for k in range(1, 9)}
cells = {}; note = collections.Counter()
def put(X, y, Z, old, new, why):
    if old == new: return
    k = (int(X), int(y), int(Z))
    if k in cells: cells[k]['후'] = io.REG.keys[new]; cells[k]['왜'] = why; return
    cells[k] = dict(x=k[0], y=k[1], z=k[2], 전=io.REG.keys[old], 후=io.REG.keys[new], 왜=why); note[why] += 1
T = 128; PAD = 8
tiles = sorted({(z//T, x//T) for z, x in zip(*np.nonzero(SRC | NEAR))})
for n, (tz, tx) in enumerate(tiles):
    x0, z0 = tx*T, tz*T
    V, (X0, Z0) = L.read_box(x0-PAD, z0-PAD, x0+T+PAD-1, z0+T+PAD-1)
    nm = io.REG.names; NN = len(nm)
    isair = np.array([k in ('air', 'cave_air', 'void_air') for k in nm])
    plant = np.array([k in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip', 'pink_tulip', 'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow') or k.endswith('_sapling') for k in nm])
    soft = isair | plant | np.array([k.endswith('_leaves') or k in ('lantern', 'torch') for k in nm])
    ZS, XS = V.shape[1], V.shape[2]
    hard = ~soft[V]; TY = 383 - np.argmax(hard[::-1], 0); TY[~hard.any(0)] = -1
    TOPI = np.take_along_axis(V, np.clip(TY, 0, 383)[None], 0)[0]
    src = SRC[Z0:Z0+ZS, X0:X0+XS]; near = NEAR[Z0:Z0+ZS, X0:X0+XS]
    natm = ~src & ~near & np.array([k in NATG for k in nm])[TOPI] & (TY >= 0)
    sandy = natm & np.array([k in SANDY for k in nm])[TOPI]
    k15 = np.ones((13, 13)); ncnt = nd.convolve(natm.astype(float), k15, mode='constant'); scnt = nd.convolve(sandy.astype(float), k15, mode='constant')
    SANDZ = (ncnt >= 8) & (scnt >= 0.6*ncnt)
    snowk = np.zeros((ZS, XS), int)
    abv = np.take_along_axis(V, np.clip(TY+1, 0, 383)[None], 0)[0]
    for z, x in zip(*np.nonzero(natm & np.array([k == 'snow' for k in nm])[abv])):
        snowk[z, x] = int(io.REG.keys[abv[z, x]].split('layers=')[1].split(']')[0].split(',')[0])
    bio_t = BIO[iz[Z0:Z0+ZS, X0:X0+XS], ix[Z0:Z0+ZS, X0:X0+XS]]
    rng = np.random.default_rng(tz*1000+tx); nz_ = nd.gaussian_filter(rng.standard_normal((ZS, XS)), 1.6); nz_ /= nz_.std()+1e-6
    def region(z, x):
        bi = int(bio_t[z, x])
        if bi in SNOWB: return 'T'
        if bi in DESB or SANDZ[z, x]: return 'D'
        return 'P'
    def natural(z, x):
        r = 6; w = TOPI[max(z-r, 0):z+r+1, max(x-r, 0):x+r+1]; m = natm[max(z-r, 0):z+r+1, max(x-r, 0):x+r+1]
        s = snowk[max(z-r, 0):z+r+1, max(x-r, 0):x+r+1]
        if m.sum() < 5: return None, 0
        v = collections.Counter(int(a) for a in w[m]).most_common(1)[0][0]; sk = collections.Counter(int(a) for a in s[m]).most_common(1)[0][0]
        if nm[v] == 'grass_block': v = io.REG.get('minecraft:grass_block', snowy='true' if sk else 'false')
        return v, sk
    sub = slice(PAD, PAD+T); added = set()
    for z in range(PAD, min(PAD+T, ZS)):
        for x in range(PAD, min(PAD+T, XS)):
            Z, X = Z0+z, X0+x
            if RING[Z, X] or BLD[Z, X] or TY[z, x] < 1: continue
            y = TY[z, x]; t = V[y, z, x]; tn = nm[t]; key = io.REG.keys[t]
            if not (src[z, x] or near[z, x]): continue
            reg = region(z, x)
            isstep = tn in STEP and 'type=top' not in key and 'half=top' not in key and 'type=double' not in key
            if near[z, x]:
                if isstep:
                    g = y-1; nb = V[g, z, x]
                    if reg == 'P':
                        if tn == 'mud_brick_slab': continue
                        put(X, g-64, Z, nb, DIRT, 'A 남은 턱 밑 흙'); put(X, y-64, Z, t, MBS, 'A 남은 턱 → 진흙 벽돌 반블록')
                    elif reg == 'D':
                        put(X, y-64, Z, t, AIR, 'A 사막 남은 턱 걷기')
                        if nm[nb] not in SANDY: put(X, g-64, Z, nb, SAND if not isair[V[g-1, z, x]] else SST, 'A 사막 남은 턱 밑 모래')
                    else:
                        v, sk = natural(z, x)
                        if v is None: note['A 툰드라 둘레 부족'] += 1; continue
                        put(X, g-64, Z, nb, v, 'A 툰드라 남은 턱 밑 둘레 지면'); put(X, y-64, Z, t, SNOWL[max(sk, 4)] if sk else AIR, 'A 툰드라 남은 턱 → 눈/걷기')
                elif reg == 'T' and tn in TRACE:
                    v, sk = natural(z, x)
                    if v is None: continue
                    put(X, y-64, Z, t, v, 'A 툰드라 길 옆 흔적 → 둘레 지면')
                    if sk and (isair[V[y+1, z, x]] or plant[V[y+1, z, x]]): put(X, y+1-64, Z, V[y+1, z, x], SNOWL[sk], 'A 툰드라 길 옆 눈 덮개')
                elif reg == 'D' and tn == 'dirt_path':
                    put(X, y-64, Z, t, SAND if not isair[V[y-1, z, x]] else SST, 'B 모래밭 길 옆 흙길 → 모래')
                elif reg == 'P' and tn in EDGE_OK and nz_[z, x] > 0.25 and (isair[V[y+1, z, x]] or plant[V[y+1, z, x]]):
                    # C: 길 칸과 맞닿고 높이 같은 바깥 칸에만
                    adj = False
                    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        zz2, xx2 = z+dz, x+dx
                        if 0 <= zz2 < ZS and 0 <= xx2 < XS and src[zz2, xx2] and abs(int(TY[zz2, xx2]) - int(y)) <= 1 and nm[V[TY[zz2, xx2], zz2, xx2]] == 'dirt_path': adj = True; break
                    if adj:
                        put(X, y-64, Z, t, DP, 'C 가장자리 덧붙인 흙길'); added.add((z, x))
                        for k in (1, 2):
                            if plant[V[y+k, z, x]]: put(X, y+k-64, Z, V[y+k, z, x], AIR, 'C 덧붙인 흙길 위 풀 걷기')
            else:   # 길 칸: B 모래밭 판정
                if reg == 'D' and int(bio_t[z, x]) not in DESB:
                    if tn == 'dirt_path': put(X, y-64, Z, t, SAND if not isair[V[y-1, z, x]] else SST, 'B 모래밭 흙길 → 모래')
                    elif tn == 'mud_brick_slab':
                        put(X, y-64, Z, t, AIR, 'B 모래밭 턱 걷기'); g = y-1
                        put(X, g-64, Z, V[g, z, x], SAND if not isair[V[g-1, z, x]] else SST, 'B 모래밭 턱 밑 모래')
    for (z, x) in list(added):      # 둘째 칸: 덧붙인 칸 옆으로 덩어리 번짐
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            z2, x2 = z+dz, x+dx
            if not (PAD <= z2 < min(PAD+T, ZS) and PAD <= x2 < min(PAD+T, XS)) or (z2, x2) in added: continue
            Z2, X2 = Z0+z2, X0+x2
            if src[z2, x2] or RING[Z2, X2] or BLD[Z2, X2] or nz_[z2, x2] <= 0.9: continue
            y2 = TY[z2, x2]; t2 = V[y2, z2, x2]
            if nm[t2] not in EDGE_OK or abs(int(y2)-int(TY[z, x])) > 1 or region(z2, x2) != 'P': continue
            if not (isair[V[y2+1, z2, x2]] or plant[V[y2+1, z2, x2]]): continue
            put(X2, y2-64, Z2, t2, DP, 'C 가장자리 덧붙인 흙길(둘째 칸)'); added.add((z2, x2))
            for k in (1, 2):
                if plant[V[y2+k, z2, x2]]: put(X2, y2+k-64, Z2, V[y2+k, z2, x2], AIR, 'C 덧붙인 흙길 위 풀 걷기')
    if n % 25 == 0: print(n, len(tiles), len(cells), flush=True)
json.dump({'칸': list(cells.values())}, open(WS/'Editing/15-2/고침_흙길2.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(cells)); print(note.most_common(30))
