# 높이를 바꾼 열에 닿은 2칸↑ 턱 중 바위·물 아닌 것(전보다 커지지 않은 것까지)
from fld import *
import gc
for k in F:
    V, _, X0, Z0 = load(k, False); hb, hv, D, M = geo(k); hv = ground(V); n = np.array(N)[at(V, hv)]; rk = np.isin(n, ROCKN); wt = (kl() == 5)[V].any(0); P = []; both = 0; cr = collections.Counter()
    for a in (0, 1):
        f = lambda A: (np.delete(A, -1, a), np.delete(A, 0, a)); t = np.abs(np.diff(hv, axis=a)); u = np.abs(np.diff(hb, axis=a)); m = f(M); q = (t > 1) & (m[0] | m[1]) & ~(f(rk)[0] | f(rk)[1] | f(wt)[0] | f(wt)[1]); both += int((q & m[0] & m[1]).sum()); cr.update(t[q].tolist()); P += np.argwhere(q).tolist()
    P = np.array(P, int).reshape(-1, 2); m = np.zeros(M.shape, bool); m[P[:, 0], P[:, 1]] = True; l, c = nd.label(nd.binary_dilation(m, iterations=4)); e = []
    for i in range(1, c+1): q = np.argwhere((l == i) & m); e.append((len(q), int(q[0, 1]+X0), int(hv[tuple(q[0])]+Y0+1), int(q[0, 0]+Z0)))
    print(k, NAME[k], '남은 턱 변', len(P), '양쪽 다 바꾼 열', both, dict(cr), '묶음', c, sorted(e, reverse=True)[:8], flush=True); del V; gc.collect()
