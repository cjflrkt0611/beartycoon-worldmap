"""검토2-8: 지형 상자(x1640–3279, z1800–2439, 둘레 8칸 더) 전·후 지면 판독과 3차원 검사.
판독(npz): G 자연 지면 맨 위 높이, S 걸을 면(자연 땅·물 맨 위), TOP 맨 위 자연 블록 이름 번호, W 물 표면.
3차원: 흙 옆면 드러남(흙·거친흙이 옆 4칸 중 하나가 공기·풀이고 그 칸이 하늘로 트임 가까이), 걸린 모래·자갈(밑이 공기·풀·물).
python -I -X utf8 d8_지면.py"""
import sys, json, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import h_read as H
OUT = Path(__file__).parent
BX0, BZ0, BX1, BZ1 = 1632, 1792, 3287, 2447
Y0, Y1 = 15, 175
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud', 'deepslate',
       'snow_block', 'red_sand', 'diorite', 'calcite', 'dirt_path', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'coal_ore', 'iron_ore', 'copper_ore', 'dripstone_block'}
SOFTN = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'moss_carpet', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'firefly_bush',
         'snow', 'oxeye_daisy', 'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'red_tulip',
         'white_tulip', 'pink_tulip', 'orange_tulip', 'peony', 'rose_bush', 'lilac', 'brown_mushroom', 'red_mushroom'}
SX, SZ = BX1-BX0+1, BZ1-BZ0+1
out = {}
cnt = collections.Counter(); ex = collections.defaultdict(list)
for tag, base in (('전', H.TER), ('후', None)):
    G = np.zeros((SZ, SX), np.int16); S = np.zeros((SZ, SX), np.int16); TOP = np.zeros((SZ, SX), np.int16); W = np.zeros((SZ, SX), np.int16)
    EXP = np.zeros((SZ, SX), np.int16); HANG = np.zeros((SZ, SX), np.int16)
    for tz in range(BZ0, BZ1+1, 128):
        for tx in range(BX0, BX1+1, 128):
            ex_, ez_ = min(tx+127, BX1), min(tz+127, BZ1)
            A = H.read_crop(tx-1, tz-1, ex_+1, ez_+1, Y0, Y1, base=base)
            nm = np.array(H.names())
            nat = np.isin(nm, list(NAT)) | np.char.endswith(nm, '_ore'); wat = nm == 'water'
            soft = np.isin(nm, list(SOFTN)) | np.char.endswith(nm, '_sapling')
            Hh = A.shape[0]
            na = nat[A]; g = Hh-1-np.argmax(na[::-1], 0)
            sw = na | wat[A]; s = Hh-1-np.argmax(sw[::-1], 0)
            wa = wat[A]; w = np.where(wa.any(0), Hh-1-np.argmax(wa[::-1], 0), -1)
            topid = np.take_along_axis(A, g[None], 0)[0]
            sl = (slice(1, -1), slice(1, -1))
            G[tz-BZ0:ez_-BZ0+1, tx-BX0:ex_-BX0+1] = (g+Y0)[sl]; S[tz-BZ0:ez_-BZ0+1, tx-BX0:ex_-BX0+1] = (s+Y0)[sl]
            TOP[tz-BZ0:ez_-BZ0+1, tx-BX0:ex_-BX0+1] = topid[sl]; W[tz-BZ0:ez_-BZ0+1, tx-BX0:ex_-BX0+1] = np.where(w >= 0, w+Y0, -999)[sl]
            # 흙 옆면: 흙·거친흙·자갈 칸, 옆(4방) 칸이 공기·풀, 그 옆 칸 위 2칸도 공기(트인 면), 그 칸 높이가 그 열 지면 위 근처(지면-3 이상)
            dirt = np.isin(nm, ['dirt', 'coarse_dirt', 'rooted_dirt'])[A]
            sf = soft[A]
            e = np.zeros_like(dirt)
            for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = np.roll(np.roll(sf, dz, 1), dx, 2)
                e |= nb
            yy = np.arange(Hh)[:, None, None]
            e &= dirt & (yy >= g[None]-4)
            EXP[tz-BZ0:ez_-BZ0+1, tx-BX0:ex_-BX0+1] = e.sum(0)[sl]
            # 걸린 모래·자갈
            grav = np.isin(nm, ['sand', 'gravel', 'red_sand'])[A]
            below = np.zeros_like(grav); below[1:] = (soft | wat)[A][:-1]
            hg = grav & below
            HANG[tz-BZ0:ez_-BZ0+1, tx-BX0:ex_-BX0+1] = hg[:, 1:-1, 1:-1].sum(0)
            if tag == '후':
                for p in np.argwhere(hg[:, 1:-1, 1:-1])[:20]:
                    if len(ex['걸린']) < 200: ex['걸린'].append((int(p[2]+tx), int(p[0]+Y0), int(p[1]+tz), str(nm[A[p[0]-1, p[1]+1, p[2]+1]])))
            print(tag, tx, tz, flush=True)
    keys = H.keys()
    out[tag] = dict(G=G, S=S, TOP=TOP, W=W, EXP=EXP, HANG=HANG)
    json.dump(keys, open(OUT/f'd8_keys_{tag}.json', 'w', encoding='utf8'), ensure_ascii=False)
np.savez_compressed(OUT/'d8_지면.npz', **{f'{k}_{t}': v for t, d in out.items() for k, v in d.items()}, origin=np.array([BX0, BZ0]))
json.dump(ex, open(OUT/'d8_걸린예.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('끝')
