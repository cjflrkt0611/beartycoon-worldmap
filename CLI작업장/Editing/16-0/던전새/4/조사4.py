"""자리 조사(읽기만): 땅 높이·지은 것(비자연)·물 분포를 4칸 격자로 찍음."""
import json, collections, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
d = np.load(HERE / '판독4.npz'); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(HERE / 'names4.json', encoding='utf8')); B = np.array([k.split('[')[0].replace('minecraft:', '') for k in K])
G = np.load(HERE / 'G4.npy')
NAT = {'stone', 'deepslate', 'dirt', 'grass_block', 'coarse_dirt', 'air', 'cave_air', 'short_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion', 'tuff', 'granite', 'diorite', 'andesite',
       'gravel', 'clay', 'mud', 'sand', 'coal_ore', 'iron_ore', 'copper_ore', 'gold_ore', 'redstone_ore', 'lapis_ore', 'diamond_ore', 'emerald_ore', 'deepslate_iron_ore', 'deepslate_copper_ore',
       'deepslate_coal_ore', 'deepslate_gold_ore', 'deepslate_redstone_ore', 'deepslate_lapis_ore', 'deepslate_diamond_ore', 'calcite', 'smooth_basalt', 'amethyst_block', 'budding_amethyst', 'dripstone_block', 'moss_block'}
nat = np.isin(B, list(NAT))
x0, x1, z0, z1 = 1760, 1919, 4330, 4440
print('땅 높이(4칸마다, 열=x', x0, '부터 4칸)')
for z in range(z0, z1, 4):
    print(z, ' '.join(f'{G[z - Z0, x - X0]:3d}' for x in range(x0, x1, 4)))
# 지하(Y30..G-1) 비자연 칸
print('비자연(지면 아래 Y30~) 칸 수 4x4 격자: . 0, 숫자 = 칸 수 로그')
built = collections.Counter()
for z in range(z0, z1, 4):
    row = []
    for x in range(x0, x1, 4):
        n = 0
        for dz in range(4):
            for dx in range(4):
                xx, zz = x + dx - X0, z + dz - Z0; t = G[zz, xx]
                col = V[30 + 64:t + 64, zz, xx]; m = ~nat[col]; n += int(m.sum())
                for i in col[m]: built[B[i]] += 1
        row.append('.' if n == 0 else str(min(9, int(np.log2(n + 1)))))
    print(z, ''.join(row))
print(built.most_common(40))
# 지면 위 지은 것(지면+1..+40) 격자
print('지면 위 지은 것(G+1..G+40)')
for z in range(z0, z1, 4):
    row = []
    for x in range(x0, x1, 4):
        n = 0
        for dz in range(4):
            for dx in range(4):
                xx, zz = x + dx - X0, z + dz - Z0; t = G[zz, xx]
                col = V[t + 65:t + 105, zz, xx]; n += int((~nat[col] & ~np.isin(B[col], ['water', 'oak_leaves', 'mangrove_leaves', 'vine', 'oak_log', 'mangrove_log', 'mangrove_roots', 'muddy_mangrove_roots', 'lily_pad', 'seagrass', 'tall_seagrass', 'moss_carpet', 'mangrove_propagule'])).sum())
        row.append('.' if n == 0 else str(min(9, int(np.log2(n + 1)))))
    print(z, ''.join(row))
