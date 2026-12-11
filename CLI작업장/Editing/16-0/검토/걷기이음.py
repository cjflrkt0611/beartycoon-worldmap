# 화산 큰길: 길 칸끼리 이웃 높이 차 1칸 이하로만 걸어서 마을 쪽(1165,1566 둘레) → 성문 앞(1209,1252) 이어지는지(읽기만)
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, collections
V, (X0, Z0) = L.read_box(1040, 1230, 1260, 1600)
N = L.io.REG.names
road = L.lut(lambda i, n: any(k in n for k in ('basalt', 'blackstone')))
soft = L.lut(lambda i, n: n.endswith('air') or 'water' in n or 'lava' in n or n.split('[')[0].split(':')[-1] in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'snow') or 'flower' in n)
nz, nx = V.shape[1:]
H = np.full((nz, nx), -999.0); R = np.zeros((nz, nx), bool)
for z in range(nz):
    for x in range(nx):
        c = np.nonzero(~soft[V[:, z, x]])[0]
        if len(c):
            t = c[-1]; n = N[V[t, z, x]]
            H[z, x] = t-64+(0.5 if 'slab' in n and 'type=bottom' in n else 1.0); R[z, x] = road[V[t, z, x]]
lab = -np.ones((nz, nx), int); k = 0
for z0, x0 in zip(*np.nonzero(R)):
    if lab[z0, x0] >= 0: continue
    q = collections.deque([(z0, x0)]); lab[z0, x0] = k
    while q:
        z, x = q.popleft()
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = z+dz, x+dx
            if 0 <= a < nz and 0 <= b < nx and R[a, b] and lab[a, b] < 0 and abs(H[a, b]-H[z, x]) <= 1.0:
                lab[a, b] = k; q.append((a, b))
    k += 1
sz = collections.Counter(lab[R].tolist())
def near(x, z):
    ys, xs = np.nonzero(R); d = (xs+X0-x)**2+(ys+Z0-z)**2; i = d.argmin(); return lab[ys[i], xs[i]], (int(xs[i]+X0), int(ys[i]+Z0), H[ys[i], xs[i]])
a = near(1209, 1252); b = near(1165, 1566); c = near(1100, 1290)
print('덩이', k, '큰 덩이', sz.most_common(5)); print('성문', a, '마을', b, '굽잇길', c, '이어짐', a[0] == b[0])
