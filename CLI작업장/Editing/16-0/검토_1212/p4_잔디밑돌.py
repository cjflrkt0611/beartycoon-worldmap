from walk import *
from scipy import ndimage as nd
X0, Z0 = 1552, 2768; V, o = box(SNAP, X0, Z0, 2015, 3231); d = np.load(HERE/'p1.npz'); hv, hb, M = d['hv'], d['hb'], d['M']; zi, xi = np.indices(hv.shape); nm = np.array(N)
s = (nm[V[hv+64, zi, xi]] == 'grass_block') & M & np.isin(nm[V[hv+63, zi, xi]], ['stone', 'andesite', 'tuff', 'granite', 'diorite']); l, n = nd.label(s, np.ones((3,3))); z = np.bincount(l.ravel()); z[0] = 0
print('합', int(s.sum()), '덩어리', n, '깎은 자리', int((s & (hv < hb)).sum()), '돋은 자리', int((s & (hv > hb)).sum()))
for k in np.argsort(-z)[:6]:
    c = np.argwhere(l == k); c = [q for q in c if nm[V[hv[tuple(q)]+65, q[0], q[1]]] in ('air', 'short_grass') and nm[V[hv[tuple(q)]+66, q[0], q[1]]] == 'air']; q = c[len(c)//2]; print(z[k], f'/tp @s {q[1]+X0} {hv[tuple(q)]+1} {q[0]+Z0}')
bad = collections.Counter()
for c in cells('평야_합친'):
    a = V[c['y']+64, c['z']-Z0, c['x']-X0]
    if a != ps(c['후']): bad[(N[a], N[V[c['y']+65, c['z']-Z0, c['x']-X0]])] += 1
print('설계와 다른 71칸의 위 블록', bad)
