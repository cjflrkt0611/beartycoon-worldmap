from 걸음 import *
V = snap('신전'); x0, x1, z0, z1, y0, y1 = BOX['신전']; H, K = feet(V); G = ground(V)
def at(x, z): 
    c = np.nonzero(H[:, z-z0, x-x0] >= 0)[0]; return (int(c[-1]), z-z0, x-x0)
gates = {'남': (5062, 1930), '북': (5062, 1622), '서': (4872, 1780), '동': (5290, 1780)}
top = np.unravel_index(np.argmax(np.where(H >= 0, H, -1)[:, 1740-z0:1770-z0, 5050-x0:5085-x0]), (V.shape[0], 30, 35)); top = (top[0], top[1]+1740-z0, top[2]+5050-x0); print('꼭대기', top[2]+x0, H[top]/2+y0, top[1]+z0)
# 북쪽 문 안 땅 높이 단면
print('남축 단면 z:높이', [(z, int(G[z-z0, 5062-x0])+y0) for z in range(1950, 1700, -6)])
print('서축', [(x, int(G[1780-z0, x-x0])+y0) for x in range(4860, 5062, 6)])
D0, P0 = dist(H, K, [top])   # 거꾸로는 아니지만 길이 어림
for k, (x, z) in gates.items():
    s = at(x, z); D, P = dist(H, K, [s])
    if top not in D: print(k, s[0]+y0, '꼭대기 못 닿음', '최고', max(v[0] for v in D)+y0); continue
    r = []; u = top
    while u != s: r.append(u); u = P[u]
    r = r[::-1]; j = sum(1 for a, b in zip(r, r[1:]) if H[b]-H[a] == 2 and K[b] != 3 and K[a] != 3)
    import math; st = math.hypot(x-top[2]-x0, z-top[1]-z0); print(k, '땅', s[0]+y0, '걸음', len(r), '직선', round(st), '점프', j); np.save(ED/f'길_{k}.npy', np.array(r))
