"""숲 상자: 나무 덩이(잎·줄기·유리·발광석, 26방)마다 줄기 칸·잎 칸·땅에 닿은 줄기 칸을 재고, 솎기 전 같은 자리 덩이보다 크게 줄었거나 줄기가 없는 것 → 나무조각.json
또 줄기 덩이마다 둘레 3칸 잎 수를 솎기 전과 지금으로 견줘 잎을 잃은 줄기를 찾음"""
import sys, json, collections, time
sys.path.insert(0, '../../26-0')
from 공통 import *
t0 = time.time()
B = (600, 1420, 2500, 3240, -40, 230); S = np.ones((3, 3, 3), bool)
A = C.load_box(Path('../솎기전'), *B); V = C.load_box(Path(L.AR), *B); T = C.tables(); N = np.array(io.REG.names+['?']); n = len(N); g = lambda k: np.resize(T[k], n)
so = ~(g('air') | g('fluid') | g('plant')); so[-1] = 0
lf = np.array([a.endswith('_leaves') for a in N]); wd = np.array([a.endswith(('_log', '_wood', '_fence')) for a in N])
gl = np.array([a.endswith('stained_glass') or a in ('glowstone', 'shroomlight') or a.endswith('froglight') for a in N]); tr = lf | wd | gl
l, k = ndi.label(tr[V], S); SV = so[V]; gr = SV & ~tr[V]
cn = lambda m, w=None: np.bincount(l[m], minlength=k+1)
z = cn(l > 0); zw = cn(wd[V]); zl = cn(lf[V]); dg = ndi.binary_dilation(gr, S); zt = cn(dg & (l > 0)); ztw = cn(dg & wd[V]); sl = ndi.find_objects(l)
was = cn(ndi.binary_dilation(tr[A] & ~tr[V], S) & (l > 0))   # 솎은 칸에 닿아 있던 칸
P = lambda i: ([int(sl[i-1][2].start+B[0]), int(sl[i-1][0].start+B[4]), int(sl[i-1][1].start+B[2])], [sl[i-1][j].stop-sl[i-1][j].start for j in (2, 0, 1)])
out = []
print('== 줄기 없는 나무 덩이(땅에는 닿음)')
q = [i for i in range(1, k+1) if zw[i] == 0]
for i in sorted(q, key=lambda i: -z[i]):
    e = dict(n=int(z[i]), at=P(i), leaf=int(zl[i]), touch=int(zt[i]), cut=int(was[i])); out.append(e)
print(len(q), '칸', int(sum(z[i] for i in q))); [print(e) for e in out[:45]]
print('== 줄기가 땅·건물에 안 닿는 덩이(줄기 있음)')
q = [i for i in range(1, k+1) if zw[i] > 0 and ztw[i] == 0]; o2 = []
for i in sorted(q, key=lambda i: -z[i]): o2.append(dict(n=int(z[i]), at=P(i), wood=int(zw[i]), leaf=int(zl[i]), touch=int(zt[i]), cut=int(was[i])))
print(len(q)); [print(e) for e in o2[:45]]
print('== 잎이 줄기보다 아주 적은 덩이(둥치만)')
q = [i for i in range(1, k+1) if zw[i] >= 4 and zl[i] < 1.0*zw[i] and z[i] < 6000 and was[i] > 0]; o3 = []
for i in sorted(q, key=lambda i: -z[i]): o3.append(dict(n=int(z[i]), at=P(i), wood=int(zw[i]), leaf=int(zl[i]), touch=int(zt[i]), cut=int(was[i])))
print(len(q)); [print(e) for e in o3[:45]]
json.dump(dict(no=out, hang=o2, stub=o3), open('나무조각.json', 'w', encoding='utf8'), ensure_ascii=False)
# 줄기 덩이 둘레 잎
W = wd[V]; lw, kw = ndi.label(W, S); zz = np.bincount(lw.ravel()); sw = ndi.find_objects(lw); LV, LA = lf[V], lf[A]; o4 = []
for i, s0 in enumerate(sw, 1):
    if zz[i] < 4 or zz[i] > 20000: continue
    s = tuple(slice(max(q.start-3, 0), q.stop+3) for q in s0); m = ndi.binary_dilation(lw[s] == i, S, iterations=3); a, v = int((LA[s] & m).sum()), int((LV[s] & m).sum())
    if a > 20 and v < .5*a: o4.append((v/a, int(zz[i]), [int(s0[2].start+B[0]), int(s0[0].start+B[4]), int(s0[1].start+B[2])], [s0[j].stop-s0[j].start for j in (2, 0, 1)], a, v))
print('== 잎을 반 넘게 잃은 줄기', len(o4)); [print(e) for e in sorted(o4)[:50]]
print(round(time.time()-t0), '초')
