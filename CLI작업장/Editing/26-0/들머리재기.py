from 걸음 import *; import collections
V = snap('신전'); x0, x1, z0, z1, y0, y1 = BOX['신전']; H, K = feet(V); G = ground(V)+y0; nm = io.REG.names
def line(t, pts):
    s = []; 
    for x, z in pts: g = G[z-z0, x-x0]; b = nm[V[g-y0, z-z0, x-x0]]; s.append((g, {'stone_brick_stairs': 'S', 'andesite_stairs': 'S', 'polished_andesite_stairs': 'S'}.get(b, 's' if 'stairs' in b else '_' if 'slab' in b else '.')))
    print(t, ' '.join(f'{g}{c}' for g, c in s))
line('남 z1960→1826', [(5062, z) for z in range(1960, 1825, -1)]); line('북 z1596→1716', [(5062, z) for z in range(1596, 1717)]); line('서 x4846→4998', [(x, 1780) for x in range(4846, 4999)]); line('동 x5318→5148', [(x, 1780) for x in range(5318, 5147, -1)])
print('남축 폭', [(z, [int(G[z-z0, x-x0]) for x in range(5052, 5074)]) for z in (1950, 1938, 1925, 1914, 1890, 1873, 1860)])
q = V[:, 1690-z0:1870-z0, 4930-x0:5200-x0]; print(collections.Counter({nm[i]: int(c) for i, c in zip(*np.unique(q[184-y0-1:], return_counts=True))}).most_common(25))
