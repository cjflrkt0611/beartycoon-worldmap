import sys; from 걸음 import *
nm = sys.argv[1]; V, d = load(nm); V0 = snap('쌍둥이'); x0, x1, z0, z1, y0, y1 = BOX['쌍둥이']; T = C.tables(); ch = V != V0
T = C.tables(); air = T['air'][V]; nonair = ~air
def flo(A):
    s = ~(T['air'][A] | T['plant'][A] | T['fluid'][A]); s = s[:, 160:560, 220:460]; lab, n = ndi.label(s, np.ones((3, 3, 3))); g = np.unique(lab[0]); c = np.bincount(lab.ravel()); c[0] = 0; c[g] = 0; k = np.nonzero(c)[0]; ob = ndi.find_objects(lab)
    return [(int(c[i]), ob[i-1][2].start+x0+220, ob[i-1][0].start+y0, ob[i-1][1].start+z0+160) for i in k]
a, b = flo(V0), flo(V); print('뜬 덩어리 전/후', len(a), len(b), [q for q in b if q not in a][:12])
w = T['water'][V]; lk = np.zeros(V.shape, bool); lk[:-1] |= air[:-1] & w[1:]; 
for ax, s in ((1, 1), (1, -1), (2, 1), (2, -1)): lk |= air & np.roll(w, s, ax)
lk[:, [0, -1]] = 0; lk[:, :, [0, -1]] = 0; print('물 옆 빈칸(전에 없던 것)', int((lk & ch).sum()), [(int(x)+x0, int(y)+y0, int(z)+z0) for y, z, x in np.argwhere(lk & ch)[:6]])
pl = T['plant'][V]; nh = np.array([any(k in n for k in ('vine', 'lichen', 'dripstone', 'roots')) for n in io.REG.names]+[False])[V]; bad = pl & ~nh; bad[1:] &= air[:-1]; print('받침 없는 풀', int((bad & ndi.binary_dilation(ch, iterations=1)).sum()))
fl = T['fall'][V]; f2 = fl.copy(); f2[1:] &= air[:-1] | w[:-1]; print('떨어질 자갈', int((f2 & ch).sum()))
art = T['art'][V0] & ch; import collections; ys = np.argwhere(art); print('바뀐 인공 칸', int(art.sum()), '분지 밖', [(int(x)+x0, int(y)+y0, int(z)+z0, io.REG.names[V0[y, z, x]]) for y, z, x in ys if not (1705 < x+x0 < 1830 and 3790 < z+z0 < 3916)][:20])
print('남은 룬 블록', collections.Counter(io.REG.names[i] for i in V[:60, 3795-z0:3915-z0, 1708-x0:1828-x0][T['art'][V[:60, 3795-z0:3915-z0, 1708-x0:1828-x0]]]).most_common(6))
for t, A in (('전', V0), ('후', V)):
    H, K = feet(A); sub = np.s_[:70]
    s = [(y, 3646-z0, 1812-x0) for y in range(60) if H[y, 3646-z0, 1812-x0] >= 0][-1:]; D, P = dist(H[:70], K[:70], s); q = [v for v in D if v[1]+z0 == 3985 and 1770 < v[2]+x0 < 1840]
    print(t, '북쪽 길→남쪽 끝 걸음', min((round(D[v]) for v in q), default=None), '', '닿은 가장 남쪽', max(v[1] for v in D)+z0)
    if q: v = min(q, key=D.get); r = []; 
    while q and v in P: r.append(v); v = P[v]
    if q: j = sum(1 for a_, b_ in zip(r[1:], r) if H[b_]-H[a_] >= 2 and K[b_] != 3); print('   점프', j, '가장 서/동', min(v[2] for v in r)+x0, max(v[2] for v in r)+x0, '높이', min(v[0] for v in r)+y0, max(v[0] for v in r)+y0)
