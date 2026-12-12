# 세 제안을 얹어 걷기 함정·턱 다시 재기 + '전' 이 정본 사본과 같은지
from fld import *
P = [json.load(open(HERE/f'보정제안_{n}_칸.json', encoding='utf8'))['칸'] for n in ('용암고리', '응회암언덕', '턱구멍')]; al = [c for p in P for c in p]; print('칸', [len(p) for p in P], '겹침', len(al)-len({(c['x'], c['y'], c['z']) for c in al}))
for k, bx in (('5', (1590, 790, 1730, 1060)), ('3', (280, 1860, 340, 1920)), ('3', (840, 1795, 880, 1830))):
    V, _, X0, Z0 = load(k, False); A = V.copy(); bad = n = 0
    for c in al:
        if bx[0] <= c['x'] <= bx[2] and bx[1] <= c['z'] <= bx[3]: i = c['y']-Y0, c['z']-Z0, c['x']-X0; bad += K[V[i]] != c['전']; A[i] = ps(c['후']); n += 1
    s = slice(bx[1]-Z0-10, bx[3]-Z0+10), slice(bx[0]-X0-10, bx[2]-X0+10)
    for t, W_ in (('지금', V), ('제안', A)):
        h = ground(W_[(slice(None), *s)]); a, b = int(h.min())-3, int(h.max())+6; w = Walk(kl()[W_[(slice(a, b), *s)]]); zi, xi = np.indices(h.shape); i = w.id[h-a, zi, xi]; G = w.graph(up=1.25, down=3.0); nc, lab = connected_components(G, connection='strong'); big = np.bincount(lab).argmax(); f = reach(G, [np.nonzero(lab == big)[0][0]]); tr = (i >= 0) & (lab[i] != big) & f[i]; print(k, bx, t, '칸', n, '전 다름', bad, '함정 열', int(tr.sum()), [(int(x+s[1].start+X0), int(h[z, x]+Y0+1), int(z+s[0].start+Z0)) for z, x in np.argwhere(tr)[:5]])
