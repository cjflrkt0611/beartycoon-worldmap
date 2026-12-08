"""15-2 길을 흙길로(읽기만 → 목록). 사용자 12/08: "길은 흙 길 블럭으로 전부 바꿔줘. 사막과 툰드라는 해당 지역에 맞게 모래와 눈덮힌 블럭 등으로 길을 따로 표시하지 않을게."
- 길 칸 = 14-0 로비 KEEP + 14-2 + 15-0 + 15-1 R4끝 + 15-1 엘프 돌아가는 길·버섯 밑 길
- 윗면이 길 재질이면: 사막 바이옴 → 모래(밑이 비면 사암), 툰드라(눈 바이옴) → 둘레 길 밖 자연 지면 최빈 재질(+눈 덮개 최빈),
  그 밖 → 흙길. 길 칸 안 풀 틈·거친 흙·자갈·조약돌·벽돌 포장도 모두 흙길.
- 오르는 턱 조각(반블록·로비 돌벽돌 계단): 사막 → 걷음(모래 언덕처럼 1칸), 툰드라 → 눈 4켜, 그 밖 → 진흙 벽돌 반블록(흙빛, 반 칸 턱 유지)
- 로비 중앙 고리(RING, 나무 둘레 돌벽돌 광장)·다리·울타리·랜턴 기둥은 그대로. 흙길 위가 막혀 있으면(단단한 블록) 건너뜀.
출력 Editing/15-2/고침_흙길.json"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
D = np.load(WS/'Editing/15-2/길지도.npz'); J = json.load(open(WS/'QA/15-2/길재질조사.json', encoding='utf8'))
SRC = D['SRC'].copy(); RH = D['RH']; BIO = D['BIO']; BN = J['바이옴이름']
G = json.load(open(WS/'Editing/15-1/고침_길.json', encoding='utf8'))['칸']
for c in G:
    if c['왜'][0] in '79' and c['후'].split('[')[0].split(':')[1] in ('dirt_path', 'coarse_dirt', 'rooted_dirt', 'gravel', 'mossy_cobblestone_slab'):
        if SRC[c['z'], c['x']] == 0: SRC[c['z'], c['x']] = 5
b = np.load(WS/'Editing/14-0/길_v2.npz'); ox, oz = b['origin']
RING = np.zeros_like(SRC, bool); zz, xx = np.nonzero(b['RING']); RING[zz+oz, xx+ox] = True
SNOWB = {i for i, n in enumerate(BN) if n.split(':')[1] in ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'frozen_peaks', 'frozen_river', 'grove', 'ice_spikes', 'jagged_peaks', 'snowy_beach')}
DESB = {i for i, n in enumerate(BN) if n.split(':')[1] == 'desert'}
ROADM = {'dirt_path', 'grass_block', 'coarse_dirt', 'gravel', 'rooted_dirt', 'sand', 'sandstone', 'smooth_sandstone', 'cut_sandstone', 'tuff_bricks', 'packed_mud', 'mud', 'mossy_cobblestone', 'cobblestone', 'terracotta', 'brown_terracotta', 'red_terracotta', 'red_sand', 'snow_block', 'dirt', 'podzol', 'stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks', 'mud_bricks'}
STEP = {'mossy_cobblestone_slab', 'sandstone_slab', 'mud_brick_slab', 'cobblestone_slab', 'tuff_brick_slab', 'stone_brick_slab', 'mossy_stone_brick_slab', 'smooth_sandstone_slab', 'stone_brick_stairs', 'mossy_cobblestone_stairs', 'sandstone_stairs', 'cobblestone_stairs', 'tuff_brick_stairs'}
NATG = {'snow_block', 'grass_block', 'dirt', 'stone', 'gravel', 'coarse_dirt', 'packed_ice', 'ice', 'powder_snow', 'calcite', 'andesite', 'tuff', 'podzol', 'moss_block', 'diorite', 'granite', 'cobblestone', 'deepslate'}
DP = io.REG.get('minecraft:dirt_path'); SAND = io.REG.get('minecraft:sand'); SST = io.REG.get('minecraft:sandstone')
DIRT = io.REG.get('minecraft:dirt'); MBS = io.REG.get('minecraft:mud_brick_slab', type='bottom', waterlogged='false'); AIR = io.AIR
SNOWL = {k: io.REG.get('minecraft:snow', layers=str(k)) for k in range(1, 9)}
cells = {}; note = collections.Counter()
def put(X, y, Z, old, new, why):
    if old == new: return
    cells[(X, y, Z)] = dict(x=int(X), y=int(y), z=int(Z), 전=io.REG.keys[old], 후=io.REG.keys[new], 왜=why); note[why] += 1
T = 128
tiles = sorted({(z//T, x//T) for z, x in zip(*np.nonzero(SRC))})
for n, (tz, tx) in enumerate(tiles):
    x0, z0 = tx*T, tz*T
    V, (X0, Z0) = L.read_box(x0-8, z0-8, x0+T+7, z0+T+7)
    nm = io.REG.names; NN = len(nm)
    isair = np.array([k in ('air', 'cave_air', 'void_air') for k in nm])
    plant = np.array([k in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'sweet_berry_bush', 'red_tulip', 'white_tulip', 'pink_tulip', 'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow') or k.endswith('_sapling') for k in nm])
    soft = isair | plant | np.array([k.endswith('_leaves') or k in ('lantern', 'torch') for k in nm])
    ZS, XS = V.shape[1], V.shape[2]
    # 툰드라용 자연 지면(길 밖) 윗면·눈 덮개
    sub_src = SRC[Z0:Z0+ZS, X0:X0+XS]; sub_bio = BIO[Z0:Z0+ZS, X0:X0+XS]
    need_t = bool(np.isin(sub_bio, list(SNOWB)).any())
    if need_t:
        nat_top = np.full((ZS, XS), -1); nat_snow = np.zeros((ZS, XS), int)
        isnat = np.array([k in NATG for k in nm])
        for z in range(ZS):
            for x in range(XS):
                if sub_src[z, x]: continue
                c = V[:, z, x]; nz = np.nonzero(~soft[c])[0]
                if not len(nz): continue
                y = nz[-1]
                if isnat[c[y]]:
                    nat_top[z, x] = c[y]
                    if nm[c[y+1]] == 'snow': nat_snow[z, x] = int(io.REG.keys[c[y+1]].split('layers=')[1].split(']')[0].split(',')[0])
    for z, x in zip(*np.nonzero(SRC[z0:z0+T, x0:x0+T])):
        Z, X = z0+z, x0+x
        if RING[Z, X]: note['로비 중앙 고리 그대로'] += 1; continue
        zi, xi = Z-Z0, X-X0; c = V[:, zi, xi]; rh = RH[Z, X]
        lo, hi = (max(rh-6, -63), min(rh+8, 318)) if rh > -900 else (-63, 318)
        y = None
        for yy in range(hi, lo-1, -1):
            if not soft[c[yy+64]]: y = yy; break
        if y is None: note['윗면 못 찾음'] += 1; continue
        a = y+64; top = nm[c[a]]; bi = int(BIO[Z, X])
        reg = 'T' if bi in SNOWB else 'D' if bi in DESB else 'P'
        step = top in STEP and 'type=top' not in io.REG.keys[c[a]] and 'half=top' not in io.REG.keys[c[a]]
        if step:
            g = a-1; gname = nm[c[g]]
            if gname not in ROADM: note['턱 밑이 길 재질 아님'] += 1; continue
        elif top in ROADM: g = a
        else: note['길 재질 아님 ' + top] += 1; continue
        # 새 지면
        if reg == 'P':
            if not (isair[c[g+1]] or plant[c[g+1]] or step):
                note['위가 막혀 건너뜀'] += 1; continue
            put(X, g-64, Z, c[g], DIRT if step else DP, '턱 밑 흙' if step else '흙길')
            if step: put(X, a-64, Z, c[a], MBS, '턱 → 진흙 벽돌 반블록')
            for k in (1, 2):
                q = (a if step else g)+k
                if plant[c[q]]: put(X, q-64, Z, c[q], AIR, '흙길 위 풀·눈 걷기')
        elif reg == 'D':
            new = SAND if not isair[c[g-1]] else SST
            put(X, g-64, Z, c[g], new, '사막 길 → 모래')
            if step: put(X, a-64, Z, c[a], AIR, '사막 턱 조각 걷기')
        else:
            r = 6; w = nat_top[max(zi-r, 0):zi+r+1, max(xi-r, 0):xi+r+1]; s = nat_snow[max(zi-r, 0):zi+r+1, max(xi-r, 0):xi+r+1]
            vals = w[w >= 0]
            if len(vals) < 5: note['툰드라 둘레 자연 지면 부족'] += 1; continue
            cnt = collections.Counter(int(v) for v in vals); m = cnt.most_common(1)[0][0]
            mn = nm[m]
            if mn == 'powder_snow': m = io.REG.get('minecraft:snow_block'); nm = io.REG.names
            sv = s[w >= 0]; snow_k = int(collections.Counter(int(v) for v in sv).most_common(1)[0][0])
            if mn == 'grass_block': m = io.REG.get('minecraft:grass_block', snowy='true' if snow_k else 'false'); nm = io.REG.names
            put(X, g-64, Z, c[g], m, '툰드라 길 → 둘레 지면')
            above = g+1
            if step: k_ = max(snow_k, 4); put(X, a-64, Z, c[a], SNOWL[min(k_, 8)], '툰드라 턱 → 눈')
            elif snow_k and (isair[c[above]] or plant[c[above]]): put(X, above-64, Z, c[above], SNOWL[snow_k], '툰드라 길 위 눈 덮개')
            elif plant[c[above]] and nm[c[above]] != 'snow' and not snow_k: pass
    if n % 20 == 0: print(n, len(tiles), len(cells), flush=True)
json.dump({'칸': list(cells.values())}, open(WS/'Editing/15-2/고침_흙길.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(cells)); print(note.most_common(40))
print(collections.Counter((v['전'].split('[')[0][10:], v['후'].split('[')[0][10:]) for v in cells.values()).most_common(40))
