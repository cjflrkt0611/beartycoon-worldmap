"""16-0 마을길: 마을 상자 판독(세계 읽기만). python -I -X utf8 m0_판독.py <마을>
칸마다 자연 지면(맨 위 자연 블록) 높이·블록, 맨 위 블록, 물 높이, 인공물·줄기·머리 막힘, 문(아래쪽) 목록을 저장한다.
- GN/GB: 맨 위 '자연 지면' 블록(풀·잎·줄기·물·인공 뺌). 테라코타·사암은 사막에서만 자연으로 본다(바람 천막이 테라코타). 나무에 매단 유리 조명·건물 지붕에 속지 않으려고 자연 블록만 본다.
- ART: 지면 위 1–4칸에 인공 블록(길 턱 반블록 하나만 있는 칸은 뺌 → STEP)
- HEAD: 지면 위 1–2칸이 막힘(풀·눈층 말고), TRK: 지면 위 1–3칸 줄기
출력: 판독_<마을>.npz, 판독_<마을>_문.json"""
import sys, json, time
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L
import b31_io as io
HERE = Path(__file__).resolve().parent
BOX = {'로비': (2800, 2950, 3460, 3420), '엘프': (550, 2480, 1450, 3300), '사막': (4950, 2900, 5450, 3950), '바람': (4300, 1300, 5650, 2400)}
VIL = sys.argv[1]; X0, Z0, X1, Z1 = BOX[VIL]; SX, SZ = X1-X0, Z1-Z0
OPEN = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy',
        'cornflower', 'oxeye_daisy', 'azure_bluet', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'moss_carpet', 'allium',
        'lily_of_the_valley', 'red_mushroom', 'brown_mushroom', 'vine', 'glow_lichen', 'pale_moss_carpet', 'cactus_flower', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip',
        'blue_orchid', 'sunflower', 'lilac', 'rose_bush', 'peony', 'open_eyeblossom', 'closed_eyeblossom', 'torchflower', 'hanging_roots', 'pale_hanging_moss', 'sugar_cane',
        'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'cobweb', 'spore_blossom', 'cave_vines', 'cave_vines_plant', 'weeping_vines', 'twisting_vines', 'big_dripleaf', 'small_dripleaf', 'big_dripleaf_stem'}
NAT = {'stone', 'dirt', 'grass_block', 'snow_block', 'gravel', 'andesite', 'diorite', 'granite', 'tuff', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'clay',
       'sand', 'red_sand', 'calcite', 'deepslate', 'powder_snow', 'mud', 'dirt_path', 'mycelium', 'sandstone', 'red_sandstone', 'cobblestone', 'mossy_cobblestone', 'basalt', 'smooth_basalt',
       'blackstone', 'bedrock', 'packed_mud', 'dripstone_block', 'amethyst_block', 'obsidian', 'magma_block', 'sulfur', 'potent_sulfur', 'pale_moss_block', 'suspicious_sand', 'suspicious_gravel'}
STEPS = {'mud_brick_slab', 'smooth_sandstone_slab', 'sandstone_slab', 'mossy_cobblestone_slab', 'cobblestone_slab', 'stone_brick_slab', 'mossy_stone_brick_slab', 'tuff_brick_slab', 'cut_sandstone_slab'}
FLU = {'water', 'lava', 'ice', 'packed_ice', 'blue_ice', 'bubble_column', 'lily_pad'}
def is_tree(n): return (n.endswith(('_leaves', '_log', '_wood', '_stem')) and not n.startswith('stripped') and n != 'big_dripleaf_stem') or 'mushroom_block' in n
def is_trunk(n): return (n.endswith(('_log', '_wood')) and not n.startswith('stripped')) or n == 'mushroom_stem' or 'mushroom_block' in n
def tabs():
    N = io.REG.names
    op = np.array([n in OPEN or n.endswith('_sapling') for n in N])
    tr = np.array([is_tree(n) for n in N]); tk = np.array([is_trunk(n) for n in N]); lf = np.array([n.endswith('_leaves') for n in N])
    nat = np.array([n in NAT or n.endswith('_ore') or (VIL == '사막' and n.endswith('terracotta') and 'glazed' not in n) for n in N]); fl = np.array([n in FLU for n in N])
    if VIL != '사막': nat &= np.array([n not in ('sandstone', 'red_sandstone') for n in N])
    wat = np.array([n in ('water', 'bubble_column') for n in N]); air = np.array([n in ('air', 'cave_air', 'void_air') for n in N])
    stp = np.array([n in STEPS and io.REG.props[i].get('type') == 'bottom' for i, n in enumerate(N)])
    return N, op, tr, tk, lf, nat, fl, wat, air, stp
K = ('GN', 'GB', 'SY', 'SB', 'FLV', 'ART', 'TRK', 'HEAD', 'LEAFH', 'COVER', 'ARTH', 'ARTL', 'STEP')
A = {k: np.zeros((SZ, SX), np.int32) for k in K}
doors = []; T = 128; t0 = time.time()
tiles = [(x, z) for z in range(Z0, Z1, T) for x in range(X0, X1, T)]
for k, (tx, tz) in enumerate(tiles):
    x1, z1 = min(tx+T, X1)-1, min(tz+T, Z1)-1
    V, (vx, vz) = L.read_box(tx, tz, x1, z1)
    N, op, tr, tk, lf, nat, fl, wat, air, stp = tabs()
    a, b = tz-vz, tx-vx; h, w = z1-tz+1, x1-tx+1
    V = V[:, a:a+h, b:b+w]
    sl = (slice(tz-Z0, tz-Z0+h), slice(tx-X0, tx-X0+w))
    take = lambda y: np.take_along_axis(V, np.clip(y, 0, 383)[None], 0)[0]
    na = ~air[V]
    sy = 383-np.argmax(na[::-1], 0); sy[~na.any(0)] = 0
    A['SY'][sl] = sy-64; A['SB'][sl] = take(sy)
    natm = nat[V]
    g = 383-np.argmax(natm[::-1], 0); g[~natm.any(0)] = 0
    A['GN'][sl] = g-64; A['GB'][sl] = take(g)
    yy = np.arange(384)[:, None, None]
    isart = ~nat[V] & ~op[V] & ~tr[V] & ~fl[V]
    b1 = take(g+1); b2 = take(g+2)
    step = stp[b1] & (op[b2] | air[b2])
    A['STEP'][sl] = step
    art4 = isart & (yy > g[None]) & (yy <= g[None]+4)
    A['ART'][sl] = art4.any(0) & ~(step & ~(art4 & (yy > g[None]+1)).any(0))
    A['TRK'][sl] = (tk[V] & (yy > g[None]) & (yy <= g[None]+3)).any(0)
    A['HEAD'][sl] = ((~op[V] & ~fl[V] & ~air[V]) & (yy > g[None]) & (yy <= g[None]+2)).any(0) & ~step
    lfm = lf[V] & (yy > g[None])
    A['LEAFH'][sl] = np.where(lfm.any(0), np.argmax(lfm, 0)-64, 999)
    A['COVER'][sl] = b1
    flm = wat[V] & (yy > g[None])
    fy = 383-np.argmax(flm[::-1], 0); A['FLV'][sl] = np.where(flm.any(0), fy-64, -999)
    am = isart & (yy > g[None])
    ay = 383-np.argmax(am[::-1], 0); A['ARTH'][sl] = np.where(am.any(0), ay-64, -999)
    A['ARTL'][sl] = np.where(am.any(0), np.argmax(am, 0)-64, 999)
    di = [i for i, n in enumerate(N) if n.endswith('_door') and io.REG.props[i].get('half') == 'lower']
    if di:
        ys, zs, xs = np.nonzero(np.isin(V, di))
        for y, z, x in zip(ys, zs, xs):
            i = int(V[y, z, x]); p = io.REG.props[i]
            doors.append(dict(x=int(tx+x), y=int(y-64), z=int(tz+z), 이름=N[i], facing=p.get('facing'), hinge=p.get('hinge'), open=p.get('open')))
    del V
    if k % 10 == 0: print(f'{k+1}/{len(tiles)} {time.time()-t0:.0f}s', flush=True)
names = list(io.REG.names); keys = list(io.REG.keys)
np.savez_compressed(HERE/f'판독_{VIL}.npz', **{k: (A[k].astype(bool) if k in ('ART', 'TRK', 'HEAD', 'STEP') else A[k]) for k in K},
                    origin=np.array([X0, Z0]), names=np.array(names), keys=np.array(keys))
json.dump(doors, open(HERE/f'판독_{VIL}_문.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('끝', VIL, f'{time.time()-t0:.0f}s', '문', len(doors), '인공 칸', int(A['ART'].sum()))
