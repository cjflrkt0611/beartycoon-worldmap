"""맵 전체: 면으로는 땅에 안 이어지고 모서리·꼭짓점 1~3칸으로만 매달린 작은 덩이(읽기만). <몫> <나눔> <시작행> <끝행> → 모_<rx>_<rz>.json"""
import sys, json, time, collections
sys.path.insert(0, '../../26-0')
from 공통 import *
AR = Path(L.AR); M = 32; S = np.ones((3, 3, 3), bool); Y0, Y1 = -64, 319
a, b, r0, r1 = map(int, sys.argv[1:5]); R = [(x, z) for x in range(r0, r1) for z in range(12)]
for rx, rz in R[a::b]:
    f = Path(f'모_{rx}_{rz}.json')
    if f.exists() or not (AR/f'r.{rx}.{rz}.mca').exists(): continue
    X, Z = rx*512, rz*512; x0, z0 = X-M, Z-M; V = C.load_box(AR, x0, X+512+M, z0, Z+512+M, Y0, Y1); T = C.tables(); N = np.array(io.REG.names+['?']); n = len(N); g = lambda k: np.resize(T[k], n)
    so = (~(g('air') | g('fluid') | g('plant')) | (N == 'mangrove_roots')); so &= ~np.isin(N, ['light', 'fire', 'soul_fire']); so[-1] = 0; s = so[V]; top = np.flatnonzero(s.any((1, 2)))
    if not len(top): continue
    s = s[:top[-1]+2]; l, k = ndi.label(s); an = np.zeros(k+1, bool); an[0] = 1
    for e in (l[0], l[:, 0], l[:, -1], l[:, :, 0], l[:, :, -1]): an[np.unique(e)] = 1
    fl = ~an[l]; anc = s & ~fl; m, q = ndi.label(fl, S); sz = np.bincount(m.ravel()); out = []
    for i, s0 in enumerate(ndi.find_objects(m), 1):
        y, z, x = s0[0].start+Y0, s0[1].start+z0, s0[2].start+x0
        if not (X <= x < X+512 and Z <= z < Z+512) or sz[i] > 400: continue
        w = tuple(slice(max(t.start-1, 0), t.stop+1) for t in s0); d = m[w] == i; c = int((d & ndi.binary_dilation(anc[w], S)).sum())
        if c > 3 and c > .15*sz[i]: continue
        kd = collections.Counter(N[V[:len(s)][w][d]].tolist()); out.append(dict(n=int(sz[i]), lo=[int(x), int(y), int(z)], size=[s0[j].stop-s0[j].start for j in (2, 0, 1)], c26=c, kind=dict(kd.most_common(5))))
    json.dump(out, open(f, 'w', encoding='utf8'), ensure_ascii=False)
print('끝', a)
