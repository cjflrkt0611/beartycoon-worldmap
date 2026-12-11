"""북쪽 가지 계단 찾기(정본 읽기만): x4600-5500, z1900-2489 의 돌벽돌 계단(Y 전체), 무리·높이·둘레 인공 블록."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io
pts = []
for x0 in range(4608, 5504, 128):
    for z0 in range(1888, 2489, 128):
        V, (X0, Z0) = L.read_box(x0, z0, x0+127, min(z0+127, 2489))
        st = np.array([n == 'stone_brick_stairs' for n in io.REG.names]); ys, zs, xs = np.nonzero(st[V])
        for y, z, x in zip(ys, zs, xs):
            X, Z = int(x+X0), int(z+Z0)
            if 1900 <= Z <= 2489 and 4600 <= X <= 5500: pts.append((X, int(y-64), Z, io.REG.keys[V[y, z, x]]))
pts = sorted(set(pts)); print(len(pts))
g = collections.Counter((p[0]//50*50, p[2]//50*50, (p[1]//20)*20) for p in pts); print(sorted(g.items()))
json.dump(pts, open('북가지_정본계단.json', 'w', encoding='utf8'), ensure_ascii=False)
