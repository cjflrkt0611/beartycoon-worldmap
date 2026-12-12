from field import *
from walk import *
k = sys.argv[1]; V, B, X0, Z0 = load(k); d = np.load(HERE/f'c1_{k}.npz'); hv, hb, M, D = [d[q] for q in ('hv','hb','M','D')]; out = {}
for t, W_, h in (('전', B, hb), ('후', V, hv)):
    KD = kinds(W_)[20:75]; W = Walk(KD); zi, xi = np.indices(h.shape); g = h-20; s = np.where((g >= 0) & (g < 55), W.id[np.clip(g, 0, 54), zi, xi], -1); G = W.graph(up=1.25, down=3.0); nc, lab = connected_components(G, connection='strong'); big = np.bincount(lab).argmax(); stand = s >= 0; inn = np.zeros(h.shape, bool); inn[stand] = lab[s[stand]] == big
    near = nd.binary_dilation(D, iterations=2); bad = stand & ~inn & near & ~(W_[np.clip(h+1,0,NY-1), zi, xi] == -1); l, n = nd.label(bad, np.ones((3,3))); z = np.bincount(l.ravel()); z[0] = 0; e = []
    for q in np.argsort(-z)[:12]:
        if z[q] == 0: break
        c = np.argwhere(l == q); m = c[len(c)//2]; e.append((int(z[q]), int(m[1]+X0), int(h[tuple(m)]+Y0+1), int(m[0]+Z0), N[W_[h[tuple(m)], m[0], m[1]]]))
    out[t] = dict(설수있는열=int((stand & near).sum()), 못설열=int((~stand & near).sum()), 큰덩어리밖=int(bad.sum()), 묶음=n, 예=e); print(t, out[t], flush=True); del W, G
json.dump(out, open(HERE/f'c3_{k}_결과.json','w',encoding='utf8'), ensure_ascii=False, indent=1, default=str)
