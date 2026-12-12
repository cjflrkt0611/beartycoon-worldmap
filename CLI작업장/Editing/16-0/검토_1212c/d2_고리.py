# 굳은 용암·언덕이 원호/반구인지 수치로
from fld import *
from scipy.optimize import least_squares
def circ(p):
    f = lambda q: np.hypot(p[:,0]-q[0], p[:,1]-q[1])-q[2]; c = p.mean(0); r = least_squares(f, [*c, 15], loss='soft_l1'); e = f(r.x); a = np.degrees(np.arctan2(p[:,1]-r.x[1], p[:,0]-r.x[0])) % 360; h = np.histogram(a, 36, (0, 360))[0]; return r.x, float(np.abs(e).mean()), int((h > 0).sum()*10)
for k, nm_, x0, z0, x1, z1 in (('5','화산 동쪽 굳은 용암',1620,825,1690,890), ('3','화산 서쪽 굳은 용암',455,1320,540,1430), ('5','응회암 언덕',1655,985,1720,1045), ('2','붉은 언덕 1',5640,2905,5700,2960), ('2','붉은 언덕 2',4225,2295,4275,2330), ('2','붉은 언덕 3',5640,2805,5695,2850), ('7','화강암',3725,2255,3750,2280)):
    V, B, X0, Z0 = load(k, False); hb, hv, D, M = geo(k); n = np.array(N)[at(V, hv)]; s = slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0); r = np.isin(n, ROCKN)[s] & D[s]; l, c = nd.label(nd.binary_closing(r, iterations=1), np.ones((3,3))); z = np.bincount(l.ravel()); z[0] = 0; q = (l == z.argmax()) & r
    dt = nd.distance_transform_edt(np.pad(q, 2))[2:-2, 2:-2]; sk = q & (dt >= nd.maximum_filter(dt, 3)) & (dt > 1.5); p = np.argwhere(sk)[:, ::-1].astype(float); x, e, sp = circ(p); w = 2*dt[sk]
    H = hv[s]; print('##', nm_, '칸', int(q.sum()), '원 맞춤 중심', (round(x[0]+x0), round(x[1]+z0)), '반지름', round(x[2], 1), '평균 어긋남', round(e, 2), '감은 각도', sp, '/ 폭 중앙·표준편차', round(float(np.median(w)), 1), round(float(w.std()), 1), '높이', int(H[q].min()+Y0), int(H[q].max()+Y0))
    # 언덕이 반구인지: 꼭대기 쪽 등고선마다 원형도, 높이-거리 맞춤
    for y in range(int(H[q].min())+1, int(H[q].max())+1):
        b = blobs(H >= y, 12, (x0, z0)); 
        if b: g = b[0]; print('  Y%d 이상' % (y+Y0), {a: g[a] for a in ('칸','흔들림','원형도','길쭉','대칭')})
