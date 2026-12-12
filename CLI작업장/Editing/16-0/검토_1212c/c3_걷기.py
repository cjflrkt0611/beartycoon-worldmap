# 타일(512+여백 48)마다 걷기 그래프(오름 1칸·내림 3칸). 큰 덩어리와 오갈 수 없는 열 묶음
from fld import *
k = sys.argv[1]; MK = {}; V, B, X0, Z0 = load(k); hb, hv, D, M = geo(k); KLU = kl(); out = {}
for t, W_, h in (('전', B, hb), ('후', V, hv)):
    Q = np.zeros(h.shape, bool); O2 = np.zeros(h.shape, bool); S_ = np.zeros(h.shape, bool)
    for tz in range(0, h.shape[0], 512):
        for tx in range(0, h.shape[1], 512):
            s = slice(max(0,tz-48), min(h.shape[0], tz+560)), slice(max(0,tx-48), min(h.shape[1], tx+560)); d = D[s]
            if not D[tz:tz+512, tx:tx+512].any(): continue
            hh = h[s]; a = max(0, int(hh[d].min())-8); b = min(NY, int(hh[d].max())+8); KD = KLU[W_[(slice(a, b), *s)]]; w = Walk(KD); zi, xi = np.indices(hh.shape); g = hh-a; i = np.where((g >= 0) & (g < b-a), w.id[np.clip(g, 0, b-a-1), zi, xi], -1); G = w.graph(up=1.25, down=3.0); nc, lab = connected_components(G, connection='strong'); big = np.bincount(lab).argmax(); st = i >= 0
            bad = st & (lab[i] != big); # 한 방향으로라도 닿는지: 큰 덩어리에서 들어갈 수 있는데 못 나오면 함정
            f = reach(G, [np.nonzero(lab == big)[0][0]]); trap = bad & f[i]; c = slice(tz-s[0].start, min(tz+512, h.shape[0])-s[0].start), slice(tx-s[1].start, min(tx+512, h.shape[1])-s[1].start); o = slice(tz, tz+512), slice(tx, tx+512); Q[o] = bad[c]; O2[o] = trap[c]; S_[o] = st[c]; del w, G, KD
    near = nd.binary_dilation(D, iterations=1); r = {}
    for nm_, q in (('큰 덩어리와 못 오감', Q & near), ('들어가면 못 나옴', O2 & near)):
        l, n = nd.label(q, np.ones((3,3))); z = np.bincount(l.ravel()); z[0] = 0; e = []
        for i in np.argsort(-z)[:14]:
            if z[i] < 1: break
            c = np.argwhere(l == i); m = c[len(c)//2]; y, p, r_ = h[tuple(m)], *m; sl = slice(max(0,p-2), p+3), slice(max(0,r_-2), r_+3); e.append((int(z[i]), int(r_+X0), int(y+Y0+1), int(p+Z0), N[W_[y, p, r_]], '나무옆' if lut(lambda n: n.endswith(('_log','_wood','_leaves','_fence')))[W_[(slice(y+1, y+3), *sl)]].any() else '땅'))
        r[nm_] = [int(q.sum()), n, e]
    MK[t] = O2 & near
    r['설 수 있는 열 비율'] = round(float(S_[D].mean()), 3); out[t] = r; print(k, NAME[k], t, json.dumps(r, ensure_ascii=False), flush=True)
json.dump(out, open(HERE/f'c3_{k}.json','w',encoding='utf8'), ensure_ascii=False, indent=1)

q = np.argwhere(MK['후'] & ~MK['전']); l, n = nd.label(MK['후'] & ~MK['전'], np.ones((3,3))); e = []
for i in range(1, n+1):
    c = np.argwhere(l == i); z, x = c[0]; y = hv[z, x]; sl = slice(max(0,z-1), z+2), slice(max(0,x-1), x+2); e.append(dict(칸=len(c), x=int(x+X0), y=int(y+Y0+1), z=int(z+Z0), 높이바뀜=bool(M[z, x]), 둘레3x3=(hv[sl]-y).tolist(), 나무막음=bool(lut(lambda n: n.endswith(('_log','_wood','_leaves','_fence')))[V[(slice(y+1, y+3), *sl)]].any())))
out['새로 생긴 함정'] = e; json.dump(out, open(HERE/f'c3_{k}.json','w',encoding='utf8'), ensure_ascii=False, indent=1); print('새 함정', k, e)
