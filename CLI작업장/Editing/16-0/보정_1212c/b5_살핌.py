import sys, json, collections; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
C = json.load(open(E0/'보정_1212c/보정_아칼라_칸.json', encoding='utf8'))['칸']; g = collections.defaultdict(list)
for c in C: g[(c['x'], c['z'])].append(c['y'])
ims = []
for (x, z), ys in sorted(g.items()):
    V, o = box(L.AR, x-1, z-1, x+1, z+1); col = V[:, z-o[1], x-o[0]]; print((x, z), sorted(ys), [N[col[y+64]] for y in range(min(ys)-3, max(ys)+3)])
SN = Path(r'C:\Users\처리\AppData\Local\Temp\claude\s\471763884332\scratchpad\snap_1212d\region')
q = np.load(E0/'평야/칸3_2.npz'); xs, zs = q['x'].astype(int), q['z'].astype(int); lo, hi = [], []; tot = same = 0; ks = collections.Counter(); wh = []
pal = [str(p)[10:].split('[')[0] for p in q['pal']]; D = {(a, b, c): pal[e] for a, b, c, e in zip(xs.tolist(), q['y'].tolist(), zs.tolist(), q['후'])}
for X in range(xs.min()//256*256, xs.max()+1, 256):
    for Z in range(zs.min()//256*256, zs.max()+1, 256):
        m = (xs >= X) & (xs < X+256) & (zs >= Z) & (zs < Z+256)
        if not m.any(): continue
        M = np.zeros((256, 256), bool); M[zs[m]-Z, xs[m]-X] = True; H = []
        for r in (L.AR, SN):
            V, o = box(r, X, Z, min(X+255, 5999), Z+255); V = V[:, Z-o[1]:Z-o[1]+256, X-o[0]:X-o[0]+256]; MM = M[:V.shape[1], :V.shape[2]]
            s = lut(lambda n: n in ('air','cave_air','water','vine','bee_nest') or n in PLANT or n.endswith(('_leaves','_log','_wood','_fence','carpet','_tulip'))); h = 383-np.argmax(~s[V][::-1], 0); zi, xi = np.indices(h.shape); n = np.array(N); H.append((MM & (n[V[h, zi, xi]] == 'grass_block') & np.isin(n[V[h-1, zi, xi]], ['stone','andesite','tuff']), h))
        A, B = H; tot += A[0].sum(); same += (A[0] & B[0] & (A[1] == B[1])).sum()
        for z, x in np.argwhere(A[0] & ~(B[0] & (A[1] == B[1]))): y = int(A[1][z, x])-64; ks[(int(A[1][z, x]-B[1][z, x]), D.get((int(x+X), y, int(z+Z))), D.get((int(x+X), y-1, int(z+Z))))] += 1; wh.append((int(x+X), y, int(z+Z)))
print('잔디 밑 돌', tot, '쓰기 전부터 같던 것', same); print(ks.most_common(8)); print(wh[::max(1, len(wh)//6)][:7])
