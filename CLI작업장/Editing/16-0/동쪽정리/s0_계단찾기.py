import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io
names = np.array(io.REG.names)
out = []
for x0 in range(4352, 5320, 128):
    V, (X0, Z0) = L.read_box(x0, 2500, x0+127, 2620)
    isst = np.array([n == 'stone_brick_stairs' for n in io.REG.names])
    ys, zs, xs = np.nonzero(isst[V])
    for y, z, x in zip(ys, zs, xs):
        out.append((int(x+X0), int(y-64), int(z+Z0), io.REG.keys[V[y, z, x]]))
print(len(out))
out = sorted(set(out))
c = collections.Counter(o[3] for o in out); print(c)
print('x', min(o[0] for o in out), max(o[0] for o in out), 'z', collections.Counter(o[2] for o in out), 'y', collections.Counter(o[1] for o in out))
json.dump(out, open('계단_정본.json', 'w', encoding='utf8'), ensure_ascii=False)
# 무리
xs = sorted(set(o[0] for o in out)); runs = []; s = xs[0]; p = xs[0]
for x in xs[1:]:
    if x != p+1: runs.append((s, p)); s = x
    p = x
runs.append((s, p)); print(len(runs), runs)
