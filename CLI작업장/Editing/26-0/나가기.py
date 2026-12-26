from 걸음 import *
V = snap('신전'); x0, x1, z0, z1, y0, y1 = BOX['신전']; H, K = feet(V)
def at(x, z, ymax=200): c = [y for y in range(ymax-y0) if H[y, z-z0, x-x0] >= 0]; return (c[-1], z-z0, x-x0)
s = at(5066, 1880); D, P = dist(H, K, [s])
for t, (x, z) in {'남문 밖': (5062, 1975), '북문 밖': (5062, 1590), '서문 밖': (4838, 1780), '동문 밖': (5325, 1780), '남문 안': (5062, 1932)}.items():
    v = at(x, z); E, _ = dist(H, K, [v]); print(t, '땅', v[0]+y0, '안→밖', D.get(v), '밖→안', E.get(s))
