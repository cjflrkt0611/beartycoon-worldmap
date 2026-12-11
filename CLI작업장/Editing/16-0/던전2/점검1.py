"""(임시) 골 단면: x4737–4747, z3132–3150, y56–72 블록 두 글자"""
import os, json, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
d = np.load(os.path.join(HERE, '판독_d2.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(os.path.join(HERE, 'names_d2.json'), encoding='utf8')); B = [k.split('[')[0].replace('minecraft:', '') for k in K]
AB = {'air': '..', 'cave_air': ',,', 'sand': 'sa', 'terracotta': 'TT', 'cobblestone': 'CO', 'gravel': 'gr', 'vine': 'vi', 'oxidized_copper': 'ox', 'weathered_copper': 'we',
      'oxidized_cut_copper': 'oc', 'deepslate_tiles': 'dt', 'polished_deepslate': 'pd', 'moss_carpet': 'mc', 'polished_blackstone_bricks': 'bb', 'polished_blackstone': 'pb', 'grass_block': 'gb',
      'black_stained_glass': 'gl', 'lantern': 'LA', 'chest': 'CH', 'iron_chain': 'ch', 'lightning_rod': 'lr', 'crying_obsidian': 'cr', 'oxidized_cut_copper_slab': 'os', 'dead_bush': 'db'}
for x in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
    print('== x', x, ' (열 = z', sys.argv[3], '→', sys.argv[4], ')')
    for y in range(int(sys.argv[6]), int(sys.argv[5]) - 1, -1):
        print(f'{y:3d}', ' '.join(AB.get(B[V[y + 64, z - Z0, x - X0]], B[V[y + 64, z - Z0, x - X0]][:2].upper()) for z in range(int(sys.argv[3]), int(sys.argv[4]) + 1)))
