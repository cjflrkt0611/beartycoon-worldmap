"""옆에서 본 그림 도우미: side(V, nm, X0, Z0, x0, x1, zfrom, zto, ylo, yhi) → RGB 배열. 시선은 zfrom→zto(첫 비공기 블록), 가로축 x."""
import numpy as np
C = {'grass_block': (95, 150, 60), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'stone': (125, 125, 125), 'andesite': (136, 136, 136), 'water': (60, 90, 200), 'mud': (60, 55, 60), 'sand': (219, 207, 163), 'red_sand': (190, 102, 33), 'gravel': (130, 125, 125), 'moss_block': (90, 110, 50)}
TC = {'terracotta': (152, 94, 67), 'red_terracotta': (143, 61, 46), 'orange_terracotta': (161, 83, 37), 'yellow_terracotta': (186, 133, 35), 'white_terracotta': (209, 178, 161), 'light_gray_terracotta': (135, 106, 97), 'brown_terracotta': (77, 51, 35), 'pink_terracotta': (161, 78, 78)}
def color(n):
    n = n.split('[')[0].split(':')[-1]
    if n in C: return C[n]
    if n in TC: return TC[n]
    if n.endswith('_leaves'): return (50, 100, 40)
    if n.endswith(('_log', '_wood')): return (100, 70, 40)
    return (60, 60, 70)
def side(V, N, X0, Z0, x0, x1, zfrom, zto, ylo, yhi, axis='z'):
    cache = {}
    sk = set(i for i, n in enumerate(N) if n.split('[')[0].split(':')[-1] in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'short_dry_grass', 'tall_dry_grass', 'dead_bush'))
    img = np.full((yhi - ylo + 1, x1 - x0 + 1, 3), (170, 200, 240), np.uint8)
    step = 1 if zto >= zfrom else -1
    for i, x in enumerate(range(x0, x1 + 1)):
        for j, y in enumerate(range(yhi, ylo - 1, -1)):
            for z in range(zfrom, zto + step, step):
                b = int(V[64 + y, z - Z0, x - X0]) if axis == 'z' else int(V[64 + y, x - Z0, z - X0])
                if b in sk: continue
                if b not in cache: cache[b] = color(N[b])
                c = np.array(cache[b]); d = abs(z - zfrom); img[j, i] = (c * max(0.45, 1 - d / 90)).astype(np.uint8); break
    return img
