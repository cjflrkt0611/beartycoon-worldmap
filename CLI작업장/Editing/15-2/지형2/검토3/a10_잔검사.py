"""독립 검토 a10: 옆면돌 어림(배열로), 빈2 나무열 바뀐 자리, 동쪽 들 높이(제안 골 시작점→구멍 단면), 새 1칸 웅덩이 큰 무리 꼴. 읽기만."""
import os, json, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
out = {}
for r in ('빈1', '빈2'):
    s = np.load(os.path.join(UP, r, '설계.npz')); d = np.load(os.path.join(UP, r, '판독.npz'))
    G = s['G'].astype(int); N = s['NEW'].astype(int); RK = s['ROCKM']; W = s['WLV']; BX0, BZ0 = [int(v) for v in s['origin']]
    C = (N != G) | (W > -999); FZ = nd.binary_dilation(C, np.ones((5, 5), bool))
    Np = np.pad(N, 1, mode='edge'); low = np.minimum.reduce([Np[2:, 1:-1], Np[:-2, 1:-1], Np[1:-1, 2:], Np[1:-1, :-2]])
    dd = N-low; m = FZ & (dd >= 3)
    o = dict(옆면3칸이상열=int(m.sum()), 그중바위열=int((m & RK).sum()), 그중안바뀐열=int((m & ~C).sum()), 어림돌칸_바위아닌열=int(((dd-1)*(m & ~RK)).sum()))
    zz, xx = np.nonzero(m & ~RK & ~C); o['안바뀐열_예'] = [(int(BX0+x), int(BZ0+z), int(dd[z, x])) for z, x in list(zip(zz, xx))[:8]]
    zz, xx = np.nonzero(m & ~RK & C); o['바뀐열_예'] = [(int(BX0+x), int(BZ0+z), int(dd[z, x]), int(N[z, x]-G[z, x])) for z, x in list(zip(zz, xx))[:8]]
    tz, tx = np.nonzero(d['TREE'] & C); o['나무열바뀜'] = [(int(BX0+x), int(BZ0+z), int(N[z, x]-G[z, x])) for z, x in zip(tz, tx)][:10]
    if r == '빈1':
        def prof(a, b):
            n = int(np.hypot(b[0]-a[0], b[1]-a[1])); return [int(G[int(a[1]+(b[1]-a[1])*t/n)-BZ0, int(a[0]+(b[0]-a[0])*t/n)-BX0]) for t in range(0, n+1, max(n//12, 1))]
        o['제안골_원래땅단면(시작→구멍)'] = {f'{st}': prof(st, (3262, 2324)) for st in ((3700, 2110), (3710, 2440), (3560, 2610))}
        o['설계골_원래땅단면(시작→끝)'] = {'북': prof((3292, 1993), (3241, 2284)), '북동': prof((3477, 2001), (3258, 2287)), '남서': prof((3048, 2487), (3223, 2362))}
        fl = np.load(os.path.join(HERE, 'a2_빈1_흐름.npz')); P1 = fl['F1']-fl['H1']; P0 = fl['F0']-fl['H0']
        lb, n = nd.label((P1 >= 1) & (P0 < 1)); sz = nd.sum(np.ones(G.shape), lb, range(1, n+1)); big = lb == (np.argmax(sz)+1)
        zz, xx = np.nonzero(big); o['가장큰새웅덩이'] = dict(칸=int(big.sum()), x=[int(BX0+xx.min()), int(BX0+xx.max())], z=[int(BZ0+zz.min()), int(BZ0+zz.max())],
                                                    바닥높이분포={int(k): int(v) for k, v in zip(*np.unique(N[big], return_counts=True))}, 원래높이분포={int(k): int(v) for k, v in zip(*np.unique(G[big], return_counts=True))},
                                                    바뀐칸비율=round(float(C[big].mean()), 2))
    out[r] = o; print(r, json.dumps(o, ensure_ascii=False))
json.dump(out, open(os.path.join(HERE, 'a10_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
