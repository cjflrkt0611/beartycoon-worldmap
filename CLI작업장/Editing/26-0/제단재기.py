"""네 돌문 밖 → 꼭대기 걷기: 걸음 수·점프·끊김, 뜬 덩이, 새는 물. 제단재기.py 지금|<이름>"""
import sys, math; from 걸음 import *
nm = sys.argv[1]; V0 = snap('신전'); V = V0 if nm == '지금' else load(nm)[0]; x0, x1, z0, z1, y0, y1 = BOX['신전']; H, K = feet(V)
def at(x, z): c = np.nonzero(H[:, z-z0, x-x0] >= 0)[0]; return (int(c[-1]), z-z0, x-x0)
if nm == '지금': t = np.where(H >= 0, H, -1)[:, 1740-z0:1770-z0, 5050-x0:5085-x0]; q = np.unravel_index(np.argmax(t), t.shape); top = (q[0], q[1]+1740-z0, q[2]+5050-x0)
else: top = at(5062, 1787)
print(nm, '목적지', top[2]+x0, top[0]+y0, top[1]+z0)
for k, (x, z) in {'남': (5062, 1930), '북': (5062, 1622), '서': (4872, 1780), '동': (5290, 1780)}.items():
    s = at(x, z); D, Pv = dist(H, K, [s])
    if top not in D: print(k, '못 닿음, 최고', max(v[0] for v in D)+y0); continue
    r = []; u = top
    while u != s: r.append(u); u = Pv[u]
    r = r[::-1]; j = sum(1 for a, b in zip(r, r[1:]) if H[b]-H[a] == 2 and K[b] != 3 and K[a] != 3); st = math.hypot(x-top[2]-x0, z-top[1]-z0); print(k, '걸음', len(r), '직선', round(st), '점프', j)
if nm != '지금':
    T = C.tables(); so = ~(T['air'][V] | T['plant'][V]); lb, n = ndi.label(so, np.ones((3, 3, 3))); sz = np.bincount(lb.ravel()); ch = V != V0; f = [i for i in np.unique(lb[ch & so]) if i and sz[i] < 20000]; print('뜬 덩이', len(f), [(int(sz[i]), [int(a.mean()+o) for a, o in zip(np.nonzero(lb == i), (y0, z0, x0))]) for i in f[:8]])
    w = np.array([io.REG.names[i] == 'water' for i in range(len(io.REG.names))])[V]; a = T['air'][V]; e = [(int(X+x0), int(Y+y0), int(Z+z0)) for Y, Z, X in np.argwhere(w & ch) if any(a[Y, Z+p, X+q] for p, q in ((0, 1), (0, -1), (1, 0), (-1, 0))) or a[Y-1, Z, X]]; print('물 옆 빈 칸', len(e), e[:12])
