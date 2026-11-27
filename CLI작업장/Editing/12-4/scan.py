"""지표 판독: scan.py x1 z1 x2 z2 [세계=bk] → 지표 높이·물·인공 블록 지도(npz)와 8칸 묶음 글자 지도"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
x1, z1, x2, z2 = map(int, sys.argv[1:5]); W = World(BK if len(sys.argv) < 6 or sys.argv[5] == 'bk' else WD)
V = W.box(x1, 40, z1, x2, 260, z2); nm = names()
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'sand', 'gravel', 'clay', 'mud', 'snow_block', 'rooted_dirt', 'moss_block', 'deepslate', 'calcite', 'sandstone', 'red_sand', 'terracotta', 'mycelium', 'packed_ice', 'ice', 'dripstone_block','cobbled_deepslate','smooth_basalt','basalt','blackstone','magma_block','obsidian'}
SKIP = lambda n: n in ('air', 'cave_air') or n.endswith(('_leaves', '_log', '_wood')) or n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'vine', 'bush', 'leaf_litter', 'dead_bush', 'firefly_bush','short_dry_grass','tall_dry_grass') or 'tulip' in n or n in ('dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'wildflowers', 'pink_petals','lilac','peony','rose_bush','sunflower','blue_orchid','lily_of_the_valley','moss_carpet','sweet_berry_bush','sugar_cane','cactus','bamboo','mangrove_roots','mangrove_propagule','pale_hanging_moss','hanging_roots','glow_lichen','cocoa','bee_nest','pumpkin','melon','brown_mushroom','red_mushroom','seagrass','tall_seagrass','kelp','kelp_plant','lily_pad')
skip = np.array([SKIP(n) for n in nm]); wat = np.array([n == 'water' for n in nm]); nat = np.array([n in NAT for n in nm]); tree = np.array([n.endswith(('_leaves', '_log', '_wood')) for n in nm])
S = ~skip[np.clip(V, 0, None)] & (V >= 0)
H = V.shape[0]; top = H - 1 - np.argmax(S[::-1], 0); has = S.any(0)
tk = np.take_along_axis(V, top[None], 0)[0]
h = np.where(has, top + 40, -1); water = wat[tk]; art = has & ~nat[tk] & ~water; tr = tree[np.clip(V, 0, None)].any(0)
np.savez_compressed(E / f'scan_{x1}_{z1}_{x2}_{z2}.npz', h=h, water=water, art=art, tree=tr, x1=x1, z1=z1)
g = 8
print('범위', x1, z1, x2, z2, '높이', h[has].min(), h.max(), '물', int(water.sum()), '인공', int(art.sum()))
print('글자: ~ 물, # 인공, 숫자 = (높이-기준)//2 한 자리, 기준', int(np.percentile(h[has & ~water], 5)) if (has & ~water).any() else 0)
b0 = int(np.percentile(h[has & ~water], 5)) if (has & ~water).any() else 0
print('     ' + ''.join(f'{(x1 + i * g) % 1000 // 100}' if i % 4 == 0 else ' ' for i in range((x2 - x1 + 1) // g)))
for j in range(0, (z2 - z1 + 1) // g):
    row = ''
    for i in range(0, (x2 - x1 + 1) // g):
        sl = (slice(j * g, j * g + g), slice(i * g, i * g + g))
        if art[sl].mean() > 0.15: c = '#'
        elif water[sl].mean() > 0.3: c = '~'
        else:
            d = (int(np.median(h[sl])) - b0) // 2; c = str(d) if 0 <= d <= 9 else ('+' if d > 9 else '-')
            if h[sl].max() - h[sl].min() > 4 and c not in '+-': c = c  # 그대로
        row += c
    print(f'{z1 + j * g:5d}', row)
