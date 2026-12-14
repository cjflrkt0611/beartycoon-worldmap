"""상자 안 비자연 블록 목록(읽기만): python -I -X utf8 조사4b.py x0 x1 z0 z1 [y0 y1]"""
import sys, json, collections, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
d = np.load(HERE / '판독4.npz'); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(HERE / 'names4.json', encoding='utf8')); B = np.array([k.split('[')[0].replace('minecraft:', '') for k in K])
G = np.load(HERE / 'G4.npy')
exec(open(HERE / '조사4.py', encoding='utf8').read().split("nat = ")[0].split("NAT = ")[1].join(['NAT = ', '']) if False else '')
NAT = {'stone', 'deepslate', 'dirt', 'grass_block', 'coarse_dirt', 'air', 'cave_air', 'short_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion', 'tuff', 'granite', 'diorite', 'andesite',
       'gravel', 'clay', 'mud', 'sand', 'water', 'oak_leaves', 'mangrove_leaves', 'vine', 'oak_log', 'mangrove_log', 'mangrove_roots', 'muddy_mangrove_roots', 'lily_pad', 'seagrass', 'tall_seagrass', 'moss_carpet', 'mangrove_propagule', 'moss_block'}
a = list(map(int, sys.argv[1:5])); y0, y1 = (map(int, sys.argv[5:7])) if len(sys.argv) > 6 else (-64, 200)
c = collections.Counter(); ex = collections.defaultdict(list)
for x in range(a[0], a[1] + 1):
    for z in range(a[2], a[3] + 1):
        for y in range(y0, y1 + 1):
            b = B[V[y + 64, z - Z0, x - X0]]
            if b not in NAT and 'ore' not in b:
                c[b] += 1
                if len(ex[b]) < 3: ex[b].append((x, y, z))
for k, v in c.most_common(30): print(k, v, ex[k])
xs = [p[0] for k in ex for p in ex[k]]
