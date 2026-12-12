from walk import *
from scipy import ndimage as nd
d = np.load(HERE/'e2.npz'); H, Lb, RN, KE = d['H'], d['Lb'], d['RN'], d['KE']; X0, Z0 = 688, 2544
V, o = box(SNAP, X0, Z0, 1311, 3151); KD = kinds(V[119:199]); W = Walk(KD); G = W.graph(up=1.25, down=1.25)
A = Lb >= 0; print('길 열', A.sum(), '8이웃 덩어리', nd.label(A, np.ones((3,3)))[1], '4이웃', nd.label(A)[1])
l8, n8 = nd.label(A, np.ones((3,3))); print(np.sort(np.bincount(l8.ravel())[1:])[::-1][:10])
# 길 + 둘레 2칸까지 걸어서: 길 칸 둘레 2칸 안 자리 허용
near = nd.binary_dilation(A, np.ones((3,3)), iterations=2); s = np.bincount(Lb[A])
hh = np.where(A, H, np.nan); ok = np.zeros(W.n, bool); y, z, x = W.pos.T
lo = nd.generic_filter(np.where(A, H, 999), np.min, size=5); hi = nd.generic_filter(np.where(A, H, -999), np.max, size=5)
ok = near[z, x] & (W.h+55 >= lo[z, x]-1) & (W.h+55 <= hi[z, x]+1)
idx = np.nonzero(ok)[0]; sub = G[idx][:, idx]; nc, lab = connected_components(sub, connection='strong')
L2 = np.full(A.shape, -1); L2[z[idx], x[idx]] = lab; t = np.bincount(lab); print('길과 둘레 2칸으로 걷기 덩어리 큰 것', np.sort(t)[::-1][:8]); b = np.argmax(t); print('큰 덩어리에 드는 길 열', int((L2[A] == b).sum()), '/', A.sum(), '새 길', int((L2[RN] == b).sum()), '/', RN.sum())
rest = np.argwhere(A & (L2 != b)); print([(int(q[1]+X0), float(H[tuple(q)]), int(q[0]+Z0)) for q in rest[:20]])
# 4이웃 덩어리 사이 자리: 어긋난 대각만인지
l4, n4 = nd.label(A); sz = np.bincount(l4.ravel())
pairs = collections.defaultdict(list)
for dz, dx in ((1,1),(1,-1)):
    for z0, x0 in np.argwhere(A[:-1, 1:-1]):
        x0 += 1
        if A[z0+1, x0+dx] and l4[z0, x0] != l4[z0+1, x0+dx]: pairs[tuple(sorted((int(l4[z0,x0]), int(l4[z0+1,x0+dx]))))].append((int(x0+X0), float(H[z0,x0]), int(z0+Z0), float(H[z0+1,x0+dx])))
print('대각으로만 닿는 덩어리 쌍', len(pairs)); 
for k, v in sorted(pairs.items(), key=lambda t: -min(sz[t[0][0]], sz[t[0][1]]))[:14]: print(sz[k[0]], sz[k[1]], len(v), v[:2])
