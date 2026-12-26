"""26-0 쌍둥이 산 검토 지적 1~12·14 고침: 두산오름 → 두산손질. (13 바이옴은 바이옴고침2.py)"""
from 공통 import *; import heapq, shutil
x0, x1, z0, z1, y0, y1 = BOX['쌍둥이']; V = load('두산오름')[0].copy(); V1 = V.copy(); S = snap('쌍둥이'); T = C.tables(); rng = np.random.default_rng(268); sh = V.shape[1:]; zz, xx = np.mgrid[z0:z1, x0:x1].astype(float)
def fd(s, a=1.): q = ndi.gaussian_filter(rng.standard_normal(sh), s, mode='nearest'); return q/q.std()*a
G = (ground(V)+y0).astype(float); N = G.copy(); d = np.load(ED/'길_두산오름.npz'); trail = np.zeros(sh, bool)
for i in range(6):
    for a, b, _ in d[f'q{i}']: trail[int(round(a)), int(round(b))] = True
trail = ndi.binary_dilation(trail, iterations=3) & d['mask'] | ndi.binary_dilation(trail, iterations=1); done = (V != S).any(0); tree = ndi.binary_dilation(T['tree'][V].any(0), iterations=2); wat = T['water'][V[-14-y0]] & (G < 0) | (T['fluid'][V[:75-y0]] & (np.arange(75-y0)[:, None, None]+y0 >= G[None])).any(0); shelf = (((xx-1893)/60)**2+((zz-3868)/56)**2 < 1) & (G < 75) & ~done
yv = np.arange(V.shape[0])[:, None, None]+y0; art = ndi.binary_dilation((T['art'][V] & (np.abs(yv-G[None]) < 4)).any(0), iterations=1); keep = art | trail | tree | ndi.binary_dilation(wat, iterations=2) | shelf; kd = ndi.distance_transform_edt(~keep); fade = np.clip((kd-1)/7, 0, 1); fade = fade*fade*(3-2*fade)
# 굴 천장
al = T['air'][V] & (np.arange(V.shape[0])[:, None, None]+y0 < G[None]) & (np.arange(V.shape[0])[:, None, None] > 70-y0); cv = al[:, 3735-z0:3800-z0, 1625-x0:1732-x0]; ceil = np.full(sh, -99.); sub = np.where(cv.any(0), cv.shape[0]-1-np.argmax(cv[::-1], 0)+y0, -99); ceil[3735-z0:3800-z0, 1625-x0:1732-x0] = sub; ceil = ndi.maximum_filter(ceil, 7)+4
def line(pts, w):
    m = np.zeros(sh, bool)
    for (a, b), (c, e) in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, int(np.hypot(c-a, e-b))+2): m[int(b+(e-b)*t)-z0, int(a+(c-a)*t)-x0] = True
    q = np.clip(1.25-ndi.distance_transform_edt(~m)/w+fd(8, .12), 0, 1); return q*q*(3-2*q)
def rework(m, warp, scale, smooth, rib, step=0., rep=1):
    """마스크 안을 구불구불 물리고(비틀기) 풀어 주고(번지기) 바위 결을 더함"""
    global N
    m = m*fade
    for _ in range(rep):
        a, b = fd(scale, warp)+fd(scale/2.6, warp*.35), fd(scale, warp)+fd(scale/2.6, warp*.35); w = ndi.map_coordinates(N, [zz-z0+a*m, xx-x0+b*m], order=1, mode='nearest'); g = ndi.gaussian_filter(w, smooth); mixk = np.clip(.72+fd(9, .22), .25, 1.); t = w+(g-w)*mixk*m; sl = np.hypot(*np.gradient(ndi.gaussian_filter(t, 2))); k = np.clip(sl/1.0, 0, 1); t = t+m*k*((1-np.abs(fd(6)))*rib+fd(1.7, .9)-rib*.45)
        if step: t = t+m*k*(np.round(t/step+fd(5, .3))*step-t)*.3
        N = np.where(m > .01, t, N)
rework(line([(1683, 3776), (1682, 3800), (1681, 3822)], 26), 7, 9, 9, 7, 6)                                        # 3 서봉 남동 벼랑
rework(line([(1700, 3760), (1722, 3775), (1738, 3785)], 26), 6, 8, 5, 6, 7)                                        # 3 옆 원뿔 면
rework(line([(1800, 3905), (1812, 3892), (1826, 3868), (1845, 3836), (1862, 3815), (1880, 3805)], 24), 8, 10, 8, 6, 7, 2)      # 4
ne = art & (xx > 1895) & (xx < 1998) & (zz > 3636) & (zz < 3760) & (G < 45); da, (iz, ix) = ndi.distance_transform_edt(~ne, return_indices=True); w5 = np.clip((1996-xx)/8, 0, 1)*np.clip((zz-3634)/8, 0, 1)*np.clip((xx-1880)/18, 0, 1)*np.clip((3768-zz)/22, 0, 1)*np.clip((62-da)/14, 0, 1); lim = ndi.gaussian_filter(G[iz, ix], 4)+np.maximum(da-3+fd(9, 2.5), 0)*(1.18+fd(16, .2))+np.clip(da/12, 0, 1)*((1-np.abs(fd(6)))*6-2+fd(1.7, .9)); up5 = (N > lim) & ~ne; N = np.where(up5 & ~keep, N+(lim-N)*w5, N)          # 5 돌길 위 벼랑 → 산 쪽으로 물러나는 비탈
rework(line([(1694, 3750), (1701, 3766), (1694, 3784)], 14), 5, 7, 4, 4, 4); rework(line([(1889, 3726), (1878, 3738), (1880, 3752), (1884, 3780), (1883, 3806)], 18), 7, 7, 5, 6, 6, 2)   # 6
rework(line([(1712, 3870), (1716, 3898), (1732, 3914), (1754, 3923), (1780, 3927)], 18), 6, 8, 6, 3, 0); rework(line([(1713, 3800), (1709, 3835), (1712, 3872)], 14), 5, 7, 4, 3, 0)     # 7
bx = lambda a, b, c, e: (xx >= a) & (xx <= b) & (zz >= c) & (zz <= e)
fin = (bx(1684, 1696, 3667, 3678) | bx(1736, 1749, 3740, 3759)) & ~trail; N = np.where(fin, np.minimum(N, ndi.grey_opening(N, size=(7, 7))), N); slot = (bx(1634, 1650, 3729, 3750) | bx(1682, 1697, 3666, 3679)) & ~trail; N = np.where(slot, np.maximum(N, ndi.grey_closing(N, size=(5, 5))), N)       # 9, 10
N = np.where(N < ceil, np.where(G < ceil, G, np.maximum(N, np.minimum(ceil, G))), N)
N = np.where(wat, G, N); N = np.where(~wat & (N < -13), np.maximum(N, np.minimum(G, -13)), N); inside = (ndi.binary_dilation(done, iterations=10) | ((xx > 1885) & (xx < 1998) & (zz > 3634) & (zz < 3775))) & (zz > 3560) & (zz < 4040); N = np.where(inside, N, G); N = np.where(art, G, np.rint(N))
for _ in range(2): op = ndi.grey_opening(N, size=(3, 3)); N = np.where((np.abs(N-G) > .5) & ~keep & (N-op > 2), op+1, N)          # 바늘 바위
# 1·8·9·11 구덩이: 어느 쪽으로도 못 나가는 자리를 넘치는 높이까지 메움
zone = (zz > 3562) & (zz < 4038) & (xx > 1562) & (xx < 2038); Nf = np.where(wat, -14, N); F_ = np.full(sh, 9999.); q = []
for z, x in np.argwhere(~zone | wat): F_[z, x] = Nf[z, x]
for z, x in np.argwhere((~zone | wat) & ndi.binary_dilation(zone & ~wat)): heapq.heappush(q, (F_[z, x], int(z), int(x)))
while q:
    h, z, x = heapq.heappop(q)
    if h > F_[z, x]: continue
    for a, b in ((z+1, x), (z-1, x), (z, x+1), (z, x-1)):
        if 0 <= a < sh[0] and 0 <= b < sh[1]:
            v = max(Nf[a, b], h-1)               # 한 칸씩 오르며 나올 수 있는 높이까지만
            if v < F_[a, b]: F_[a, b] = v; heapq.heappush(q, (v, a, b))
sink = zone & ~wat & (F_ > N+.5) & (done | (np.abs(N-G) > .5)) & ~tree & ~art & (N < 200); print('메운 구덩이 열', int(sink.sum()), '칸', int((F_-N)[sink].sum()), '가장 깊음', int((F_-N)[sink].max())); N = np.where(sink, F_, N)
# 2 강둑 두 칸 턱
lowb = (N == -13) & ~wat & (zz > 3780) & (zz < 3920); dd = ndi.distance_transform_edt(~lowb); wv = 1.6+np.clip(fd(6, 1.1), -.6, 2.4); wv = np.where(np.abs(zz-3856) < 9, np.maximum(wv, 2.3), wv); bk = ~art & (N == -11) & (dd <= wv) & (xx > 1738) & (xx < 1812) & (zz > 3780) & (zz < 3920); N = np.where(bk, -12, N); print('강둑 단', int(bk.sum()))
# ---- 블록으로
N = N.astype(int); Gi = G.astype(int); chg = (N != Gi) & ~wat; yy = np.arange(y0, y1)[:, None, None]; ST, AN, TU, CO, GV, DI, AIR = [R(n) for n in ('stone', 'andesite', 'tuff', 'cobblestone', 'gravel', 'dirt', 'air')]; GR = R('grass_block', snowy='false')
lo_ = ndi.gaussian_filter(rng.standard_normal((V.shape[0]//2+1, sh[0]//2+1, sh[1]//2+1)), (1.2, 3, 3)); lo_ /= lo_.std(); m3 = np.repeat(np.repeat(np.repeat(lo_, 2, 0), 2, 1), 2, 2)[:V.shape[0], :sh[0], :sh[1]]; rock = np.where(m3 > .9, AN, np.where(m3 < -1.05, TU, ST)).astype(np.int32)
print('고친 열', int(chg.sum()), '높아짐', int((N > Gi).sum()), '낮아짐', int((N < Gi).sum()), '가장', int((N-Gi).max()), int((N-Gi).min()))
c = chg[None]; V[c & (yy > np.minimum(N, Gi)[None]) & (yy > N[None])] = AIR; f = c & (yy > Gi[None]) & (yy <= N[None]); V[f] = rock[f]; h = c & (yy <= N[None]) & (yy > N[None]-4) & ~T['ground'][V]; V[h] = rock[h]
sl = np.hypot(*np.gradient(ndi.gaussian_filter(N.astype(float), 1.5))); gn = fd(7)+fd(2.5, .35); gr = chg & ((gn-(sl-.8)*1.5 > 0) | ((N < 6) & (sl < .7))); ta = chg & ~gr & (ndi.gaussian_laplace(N.astype(float), 3.) > .5) & (fd(3) > .2); zi, xi = np.nonzero(chg); n = N[zi, xi]-y0; g, t = gr[zi, xi], ta[zi, xi]; V[n, zi, xi] = np.where(g, GR, np.where(t, np.where(rng.random(len(n)) < .5, GV, CO), rock[n, zi, xi]))
for k in (1, 2): V[n-k, zi, xi] = np.where(g, DI, rock[n-k, zi, xi])
# 자갈 밑 받침
# 12 골짜기 바닥 밑 틈
u = ~art[None] & T['air'][V] & (yy < N[None]) & (yy <= -8) & zone[None] & (np.hypot(xx-1770, zz-3853) < 90)[None]; print('바닥 밑 틈', int(u.sum())); V[u] = rock[u]
# 14 방해석 네모
ca = (V == R('calcite')) & (V != S); print('방해석', int(ca.sum())); V[ca] = rock[ca]
# 풀
T = C.tables(); nr = ndi.binary_dilation(chg, iterations=2)[None]; hv = np.array([any(w in s for w in ('vine', 'lichen')) for s in io.REG.names]+[False])
for _ in range(3): p = T['plant'][V] & nr; b = p.copy(); b[1:] &= T['air'][V[:-1]] | np.isin(V[:-1], [ST, AN, TU, CO, GV]) & chg[None]; b &= ~hv[V]; V[b] = AIR
so = T['ground'][V] | T['tree'][V]; side = np.zeros(V.shape, bool)
for ax, s_ in ((1, 1), (1, -1), (2, 1), (2, -1), (0, -1)): side |= np.roll(so, s_, ax)
lv = hv[V] & nr & ~side; lv[:-1] &= ~hv[V][1:]; V[lv] = AIR
y = n; ok = (V[y, zi, xi] == GR) & (V[y+1, zi, xi] == AIR); p = rng.random(len(y)); v = np.where(p < .44, R('short_grass'), np.where(p < .51, R('fern'), np.where(p < .53, R('bush'), AIR))); V[y[ok]+1, zi[ok], xi[ok]] = v[ok]
T = C.tables(); s = ~(T['air'][V] | T['plant'][V] | T['fluid'][V]); lb, m = ndi.label(s, np.ones((3, 3, 3))); cn = np.bincount(lb.ravel()); bad = (cn[lb] < 400) & s & nr; print('뜬 조각', int(bad.sum())); V[bad] = AIR
print('바뀐 칸', int((V != V1).sum())); np.savez_compressed(ED/'새_두산손질.npz', **dict(zip(('v', 'keys'), (lambda r: (r[1].reshape(V.shape).astype(np.uint16), np.array([io.REG.keys[k] for k in r[0]])))(np.unique(V, return_inverse=True))))); shutil.copy2(ED/'길_두산오름.npz', ED/'길_두산손질.npz')
def hs(H): gy, gx = np.gradient(ndi.gaussian_filter(H.astype(float), .5)); q = np.clip(128+(gx+gy)*-22, 0, 255); im = np.repeat(q[..., None], 3, 2); H = H.astype(int); c_ = np.maximum(np.abs(np.diff(H, axis=0, prepend=H[:1])), np.abs(np.diff(H, axis=1, prepend=H[:, :1]))) >= 5; im[c_] = (225, 40, 30); return Image.fromarray(im.astype(np.uint8)).crop((130, 130, 560, 560)).resize((860, 860), 0)
grid_im([label(hs(G), '검토 전', 24), label(hs(N), '고친 뒤', 24)]).save(PV/'_손질음영.png')
