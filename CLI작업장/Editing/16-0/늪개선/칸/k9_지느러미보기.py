"""지느러미 둘레 높이·윗면 재질 표(읽기만)"""
import sys, collections
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
a, b, c, e = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
V, (OX, OZ) = L.read_box(a, b, c, e); N = io.REG.names
soft = np.array([n in ('air', 'cave_air', 'water') or n.endswith(('_leaves', '_log', '_wood', '_fence')) or n in ('short_grass', 'fern', 'large_fern', 'moss_carpet', 'firefly_bush', 'bush', 'blue_orchid', 'lily_pad', 'vine', 'leaf_litter', 'mangrove_roots', 'sugar_cane', 'tall_grass', 'seagrass', 'tall_seagrass') for n in N])
S = ~soft[V]; H = V.shape[0]-1-np.argmax(S[::-1], 0)
W = np.array([n == 'water' for n in N])[V[130]]
ab = {'stone': 'S', 'andesite': 'A', 'cobblestone': 'C', 'mossy_cobblestone': 'M', 'mud': 'm', 'grass_block': 'g', 'dirt': 'd', 'tuff': 'T', 'gravel': 'v', 'moss_block': 'o', 'coarse_dirt': 'c', 'clay': 'y', 'diorite': 'D', 'granite': 'G'}
print('x', a, '..', c, ' (숫자=윗면Y-60, 소문자 뒤=재질, ~=물 위)')
for z in range(b, e+1):
    row = []
    for x in range(a, c+1):
        zi, xi = z-OZ, x-OX; h = H[zi, xi]; nm = N[V[h, zi, xi]]
        row.append(f"{h-64-60:2d}{ab.get(nm, '?')}{'~' if W[zi, xi] and h-64 < 66 else ' '}")
    print(z, ''.join(row))
cnt = collections.Counter(N[V[H[zi, xi], zi, xi]] for zi in range(b-OZ, e-OZ+1) for xi in range(a-OX, c-OX+1) if H[zi, xi]-64 >= 68)
print(cnt)
