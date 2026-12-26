"""산허리를 감는 완만한 길턱: 노선 찾기(기울기 벌점 최단거리) → 높이 고르기(기울기 상한) → 둘레를 비탈로 깎고 메움. 길을 깔지 않고 지형만 냄."""
import numpy as np; from scipy import ndimage as ndi; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
ST = 2; FILL = 1.2
def _off():
    o = []
    for a in range(-6, 7):
        for b in range(-6, 7):
            if np.gcd(a, b) == 1 and 3.9 <= np.hypot(a, b) <= 6.2: o.append((a, b))
    return o
class Router:
    def __init__(s, N, bad, g0=.17):     # N 높이, bad 칸별 추가 벌점(0 이상)
        s.sm = ndi.gaussian_filter(N.astype(float), 2.); S = s.sm[::ST, ::ST]; B = ndi.uniform_filter(bad.astype(float), 5)[::ST, ::ST]; s.sh = S.shape; nz, nx = S.shape; I = np.arange(nz*nx).reshape(nz, nx); r, c, w = [], [], []
        for a, b in _off():
            z0, z1, x0, x1 = max(0, -a), min(nz, nz-a), max(0, -b), min(nx, nx-b); A = S[z0:z1, x0:x1]; E = S[z0+a:z1+a, x0+b:x1+b]; M = S[(np.arange(z0, z1)+a//2)[:, None], (np.arange(x0, x1)+b//2)[None]]; ln = np.hypot(a, b)*ST; g = np.abs(E-A)/ln; dv = np.abs(M-(A+E)/2)
            r.append(I[z0:z1, x0:x1].ravel()); c.append(I[z0+a:z1+a, x0+b:x1+b].ravel()); w.append((ln*(1+(np.maximum(g-g0, 0)/.055)**2+(np.maximum(dv-2.5, 0)/2.5)**2+B[z0:z1, x0:x1]+B[z0+a:z1+a, x0+b:x1+b])).ravel())
        s.A = coo_matrix((np.concatenate(w), (np.concatenate(r), np.concatenate(c))), (nz*nx,)*2).tocsr()
    def go(s, pts):          # pts [(z,x),...] 배열 좌표 → 매끈한 1칸 간격 점
        out = []
        for p, q in zip(pts, pts[1:]):
            i, j = [int(round(a/ST))*s.sh[1]+int(round(b/ST)) for a, b in (p, q)]; D, pr = dijkstra(s.A, indices=i, return_predecessors=True); k = [j]
            while pr[k[-1]] >= 0: k.append(pr[k[-1]])
            k = np.array(k[::-1]); seg = np.c_[k//s.sh[1], k % s.sh[1]]*float(ST); seg[0], seg[-1] = p, q; out.append(seg if not out else seg[1:]); print('   구간', p, q, '벌점 거리', round(D[j]), '점', len(k))
        P = np.concatenate(out); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.arange(0, d[-1], 1.); Q = np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]; F = ndi.gaussian_filter1d(Q, 4., axis=0, mode='nearest'); k = np.clip(np.minimum(np.arange(len(Q)), np.arange(len(Q))[::-1])/12, 0, 1)[:, None]; return F*k+Q*(1-k)
def level(N, Q, g=.24, ends=(None, None)):
    h = ndi.map_coordinates(ndi.gaussian_filter(N.astype(float), 1.5), Q.T, order=1); n0 = h.copy(); h = ndi.gaussian_filter1d(h, 6, mode='nearest'); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; A = np.abs(s[:, None]-s[None])*g; h = ((h[None]+A).min(1)+(h[None]-A).max(1))/2; h = np.minimum(h, (n0[None]+FILL+A).min(1))      # 땅보다 돋우지 않음(둑 금지)
    lo = np.full(len(h), -999.); hi = -lo
    for e, i in ((ends[0], 0), (ends[1], -1)):
        if e is not None: lo = np.maximum(lo, e-A[:, i]); hi = np.minimum(hi, e+A[:, i])
    bad = lo > hi; m = (lo+hi)/2; lo[bad] = hi[bad] = m[bad]; h = np.clip(h, lo, hi); print('   길이', round(s[-1]), '높이', round(h[0], 1), '→', round(h[-1], 1), '가장 가파름', round(float(np.abs(np.diff(h)/np.diff(s)).max()), 2)); return h
def carve(N, Q, h, wid, up=2.1, dn=1.5, reach=46):
    """wid 점별 반폭. 길턱 안은 h, 밖은 위로 up·아래로 dn 기울기 안에 들게 지형을 자름"""
    nz, nx = N.shape; hi = np.full(N.shape, 1e9); lo = -hi; near = np.full(N.shape, 1e9); hp = N.astype(float).copy(); wn = np.zeros(N.shape)
    for (z, x), y, w in zip(Q, h, wid):
        a, b = max(0, int(z)-reach), min(nz, int(z)+reach+1); c, d = max(0, int(x)-reach), min(nx, int(x)+reach+1); zz, xx = np.mgrid[a:b, c:d]; r = np.hypot(zz-z, xx-x); e = np.maximum(r-w, 0); s_ = np.s_[a:b, c:d]
        hi[s_] = np.minimum(hi[s_], y+up*e+e*e*.07); lo[s_] = np.maximum(lo[s_], y-dn*e-e*e*.07); m = r < near[s_]; near[s_] = np.where(m, r, near[s_]); hp[s_] = np.where(m, y, hp[s_]); wn[s_] = np.where(m, w, wn[s_])
    out = np.where(lo > hi, N, np.clip(N, lo, hi)); t = near <= wn; return np.where(t, hp, out), t, near
