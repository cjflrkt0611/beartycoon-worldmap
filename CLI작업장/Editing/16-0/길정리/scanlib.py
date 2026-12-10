"""16-0 길정리: 리전 하나를 읽어 열 정보와 흙길 칸 목록을 돌려준다(읽기만). scan.py 가 병렬로 부른다.
돌려주는 것(리전 512×512, [z,x]):
  G   : 자연·인공 가리지 않은 '땅' 꼭대기 y (풀·꽃·잎·원목·눈 층·물 뺌), 없으면 -999
  GB  : 그 칸 블록 이름(문자열 표 번호)
  W   : 땅 위 물 꼭대기 y (없으면 -999)   L: 용암 있음
  TR  : 땅 위 1–40칸에 원목·잎 있음(나무)   TK: 땅 위 1–3칸 원목(밑동)
  ART : 땅 −2..+6 에 인공 블록 있음
  BI  : 땅 높이 바이옴 번호(문자열 표)
  P   : 흙길 칸 목록 (x, y, z, 위 블록, 밑 블록, 그 열 땅 y)
"""
import sys, struct
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io

PLANT_END = ('grass', 'fern', 'flower', 'tulip', 'sapling', 'petals', 'bush', '_carpet', 'mushroom', 'vine', 'vines', 'lichen',
             'eyeblossom', 'propagule', 'dripleaf', 'roots_hanging')
PLANT = {'air', 'cave_air', 'void_air', 'snow', 'leaf_litter', 'wildflowers', 'sugar_cane', 'lily_pad', 'cobweb', 'torch', 'wall_torch',
         'dandelion', 'poppy', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'peony', 'rose_bush', 'lilac',
         'sunflower', 'torchflower', 'pitcher_plant', 'spore_blossom', 'azalea', 'flowering_azalea', 'pale_hanging_moss', 'hanging_roots',
         'sweet_berry_bush', 'cactus_flower', 'firefly_bush', 'bamboo', 'cocoa', 'pink_petals', 'glow_berries', 'cave_vines', 'cave_vines_plant',
         'weeping_vines', 'twisting_vines', 'big_dripleaf_stem', 'tall_seagrass', 'seagrass', 'kelp', 'kelp_plant', 'sea_pickle', 'bubble_column',
         'redstone_wire', 'rail', 'tripwire', 'light', 'structure_void', 'barrier_x'}
FLUID = {'water', 'lava', 'bubble_column'}
NAT = {'stone', 'dirt', 'grass_block', 'snow_block', 'gravel', 'andesite', 'diorite', 'granite', 'tuff', 'coarse_dirt', 'podzol', 'rooted_dirt',
       'moss_block', 'pale_moss_block', 'clay', 'sand', 'red_sand', 'suspicious_sand', 'suspicious_gravel', 'calcite', 'deepslate', 'powder_snow',
       'mud', 'dirt_path', 'mycelium', 'sandstone', 'red_sandstone', 'cobblestone', 'mossy_cobblestone', 'basalt', 'smooth_basalt', 'blackstone',
       'bedrock', 'packed_mud', 'dripstone_block', 'pointed_dripstone', 'amethyst_block', 'budding_amethyst', 'obsidian', 'magma_block', 'sulfur',
       'potent_sulfur', 'ice', 'packed_ice', 'blue_ice', 'farmland', 'terracotta', 'netherrack', 'soul_sand', 'soul_soil', 'cactus',
       'muddy_mangrove_roots', 'mangrove_roots', 'gold_ore', 'iron_ore', 'coal_ore', 'copper_ore', 'raw_iron_block', 'crying_obsidian',
       'bone_block', 'sculk', 'cobbled_deepslate', 'infested_stone', 'tuff_bricks_x'}
def is_nat(n):
    return n in NAT or n.endswith(('_ore', '_terracotta')) and not n.endswith('glazed_terracotta') or n.endswith('_concrete_powder_x')
def is_plant(n):
    return n in PLANT or n.endswith(PLANT_END) and n not in ('grass_block', 'tall_grass_block')
def is_tree(n):
    return n.endswith(('_leaves', '_log', '_wood', '_hyphae', '_stem')) or n in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block', 'bee_nest')

_TC = {}
def _tabs():
    N = io.REG.names
    if _TC.get('n') == len(N): return _TC['t']
    _TC['n'] = len(N); _TC['t'] = _tabs0(); return _TC['t']
def _tabs0():
    N = io.REG.names
    pl = np.array([is_plant(n) and n not in FLUID for n in N]); tr = np.array([is_tree(n) for n in N]); fl = np.array([n in FLUID for n in N])
    lava = np.array([n == 'lava' for n in N]); wat = np.array([n in ('water', 'bubble_column', 'kelp', 'kelp_plant', 'seagrass', 'tall_seagrass') for n in N])
    nat = np.array([is_nat(n) for n in N]); log_ = np.array([n.endswith(('_log', '_wood')) and not n.startswith('stripped') for n in N])
    dp = np.array([n == 'dirt_path' for n in N])
    return N, pl, tr, fl, lava, wat, nat, log_, dp

def scan_region(args):
    base, rx, rz = args
    f = Path(base)/f'r.{rx}.{rz}.mca'
    out = dict(rx=rx, rz=rz, ok=False)
    if not f.exists(): return out
    raw = f.read_bytes()
    S = 512
    G = np.full((S, S), -999, np.int16); GBi = np.full((S, S), -1, np.int32); W = np.full((S, S), -999, np.int16)
    LV = np.zeros((S, S), bool); TR = np.zeros((S, S), bool); TK = np.zeros((S, S), bool); ART = np.zeros((S, S), bool)
    BIi = np.full((S, S), -1, np.int32); P = []
    yy = np.arange(384)[:, None, None]
    for cz in range(32):
        for cx in range(32):
            i = cz*32+cx
            p = io.payload(raw, i)
            if not p: continue
            root = io.parse(p)[1]
            v = io.chunk_volume(root)                      # (384,16,16)
            bio = io.chunk_biomes(root)                    # (24,64)
            N, pl, tr, fl, lava, wat, nat, log_, dp = _tabs()
            solid = ~pl[v] & ~tr[v] & ~fl[v]
            anys = solid.any(0)
            g = 383-np.argmax(solid[::-1], 0); g[~anys] = -1
            gb = np.take_along_axis(v, np.clip(g, 0, 383)[None], 0)[0]
            above = yy > g[None]
            wv = (wat[v] | lava[v]) & above
            wt = np.where(wv.any(0), 383-np.argmax(wv[::-1], 0), -1)
            lv_ = (lava[v] & above).any(0)
            trv = tr[v] & above & (yy <= g[None]+40)
            tk = (log_[v] & above & (yy <= g[None]+3)).any(0)
            art = (~nat[v] & solid & (yy >= g[None]-2) & (yy <= g[None]+6)).any(0)
            sl = (slice(cz*16, cz*16+16), slice(cx*16, cx*16+16))
            G[sl] = np.where(anys, g-64, -999); GBi[sl] = gb; W[sl] = np.where(wt >= 0, wt-64, -999)
            LV[sl] = lv_; TR[sl] = trv.any(0); TK[sl] = tk; ART[sl] = art
            # 바이옴: 땅 높이 섹션의 4×4 칸
            gy = np.clip(g, 0, 383)
            sec = gy//16; y4 = (gy % 16)//4
            zl, xl = np.mgrid[0:16, 0:16]
            bidx = bio[sec, (y4 << 4) | ((zl//4) << 2) | (xl//4)]
            BIi[sl] = bidx
            # 흙길
            dz_, dzz, dxx = np.nonzero(dp[v])
            for y_, z_, x_ in zip(dz_.tolist(), dzz.tolist(), dxx.tolist()):
                up = v[y_+1, z_, x_] if y_ < 383 else io.AIR; dn = v[y_-1, z_, x_] if y_ > 0 else io.AIR
                P.append((rx*512+cx*16+x_, y_-64, rz*512+cz*16+z_, N[up], N[dn], int(g[z_, x_])-64))
    N = io.REG.names
    # 번호 → 이름 문자열(프로세스마다 번호표가 다르므로 이름으로 돌려줌)
    ug = np.unique(GBi); names_g = {int(u): (N[u] if u >= 0 else '') for u in ug}
    ub = np.unique(BIi); names_b = {int(u): (io.BIO.names[u] if u >= 0 else '') for u in ub}
    out.update(ok=True, G=G, GB=GBi, GBn=names_g, W=W, LV=LV, TR=TR, TK=TK, ART=ART, BI=BIi, BIn=names_b, P=P)
    return out
