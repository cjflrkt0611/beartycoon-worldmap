"""다리 7개: 다리 가운데에서 양쪽 고원 안으로 걸어 들어가는지 전/후 + 인공물 밑이 빈 곳·위가 덮인 곳"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
B = [('북서-서', 4633, 1755, 'z', 1590, 1905), ('북서-가운데', 4774, 1625, 'z', 1555, 1700), ('서-가운데', 4692, 1893, 'x', 4615, 4770), ('가운데-남', 5054, 2060, 'z', 1965, 2145), ('가운데-남동', 5277, 2010, 'z', 1890, 2125), ('북동-가운데', 5354, 1688, 'z', 1615, 1750), ('남-남동', 5225, 2177, 'x', 5170, 5290)]
for t, bx, bz, ax, p0, p1 in B:
    x0, x1, z0, z1 = (bx-35, bx+36, p0-25, p1+25) if ax == 'z' else (p0-25, p1+25, bz-35, bz+36)
    V, A, ch, _, _ = two('바람벽', x0, x1, z0, z1, 90, 200); O = (x0, 90, z0); r = []
    for n, W in (('전', A), ('후', V)):
        W = W.copy(); W[LN(W) == 'cave_air'] = AIR; ar = TT['art'][W]; s = None
        for d in range(0, 14):
            for e in (d, -d):
                x, z = (bx+e, bz) if ax == 'z' else (bx, bz+e); i, j = z-z0, x-x0; c = [y for y in range(1, W.shape[0]-3) if ar[y-1, i, j] and TT['air'][W[y, i, j]] and TT['air'][W[y+1, i, j]]]
                if c: s = (c[0], i, j); break
            if s: break
        if s is None: r.append((n, '다리 자리 못 찾음')); continue
        D, _ = walk(W, s); g = (D >= 0).any(0); e1, e2 = (g[:20].sum(), g[-20:].sum()) if ax == 'z' else (g[:, :20].sum(), g[:, -20:].sum()); r.append((n, '시작', P3(s, O), '걷는 열', int(g.sum()), '양 끝 20칸 안쪽', int(e1), int(e2)))
    print(t, *r); a = TT['art'][V]; em = lambda W: (TT['air'] | TT['plant'] | TT['fluid'])[W]
    u = np.zeros_like(a); u[1:] = a[1:] & em(V)[:-1] & ~em(A)[:-1]; o = np.zeros_like(a); o[:-1] = a[:-1] & ~em(V)[1:] & em(A)[1:]
    print('   인공물 밑이 새로 빔', int(u.sum()), [(P3(p, O), nx(V[tuple(p)])) for p in np.argwhere(u)[:6]], '| 위가 새로 덮임', int(o.sum()), [(P3(p, O), nx(V[tuple(p)])) for p in np.argwhere(o)[:6]]); sys.stdout.flush()
# 전체에서 인공물 밑 빔·위 덮임(다리 말고)
c, b, a = chg('바람벽'); eb, ea = (TT['air'] | TT['plant'])[b], (TT['air'] | TT['plant'])[a]; U = []; Q = []
for x in range(4270, 5640, 200):
    for z in range(1290, 2420, 200):
        m = (c[:, 0] >= x) & (c[:, 0] < x+200) & (c[:, 2] >= z) & (c[:, 2] < z+200)
        if not m.any(): continue
        V = rdw(x, x+200, z, z+200, -40, 200); k = c[m]; y, i, j = k[:, 1]+40, k[:, 2]-z, k[:, 0]-x; up = TT['art'][V[y+1, i, j]] & ea[m] & ~eb[m]; dn = TT['art'][V[y-1, i, j]] & ~ea[m] & eb[m]
        U += [(tuple(int(v) for v in t+[0, 1, 0]), nx(V[p+1, q, r])) for t, p, q, r in zip(k[up], y[up], i[up], j[up])]; Q += [(tuple(int(v) for v in t-[0, 1, 0]), nx(V[p-1, q, r])) for t, p, q, r in zip(k[dn], y[dn], i[dn], j[dn])]
print('모두: 인공물 밑이 새로 빔', len(U), cnt([n for _, n in U], 10), U[:40]); print('위가 덮임', len(Q), cnt([n for _, n in Q], 10), Q[:30])
