"""기계 2 (1838,4454): 평평한 판 크기와 곧은 높이 선"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
bx = (1768, 1908, 4384, 4524, -60, 120); V, A, ch, _, _ = two('기계철거', *bx); O = (bx[0], bx[4], bx[2]); h, ha = hmap(V, O), hmap(A, O); c = ch.any(0)
for v in sorted(set(h[c].tolist())):
    l, n = ND.label((h == v)); z = np.bincount(l.ravel()); z[0] = 0; i = int(z.argmax()); q = np.argwhere(l == i)
    if z[i] >= 300: a, b = q.min(0), q.max(0); print('같은 높이 y', v, '칸', int(z[i]), 'x', a[1]+O[0], b[1]+O[0], 'z', a[0]+O[2], b[0]+O[2], '상자 채움', round(float(z[i])/((b-a+1).prod()), 2), '그중 바뀐 열', int(c[l == i].sum()))
for ax in (0, 1):
    e = np.diff(h, axis=ax) != 0; a = np.moveaxis(e, ax, 0); o = []
    for r in range(len(a)):
        d = np.diff(np.r_[0, a[r].astype(int), 0]); s, t = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]; o += [(int(q-p), ('z' if ax == 0 else 'x')+str(r+(O[2] if ax == 0 else O[0])), int(p+(O[0] if ax == 0 else O[2]))) for p, q in zip(s, t) if q-p >= 14]
    print('곧은 높이 선(14칸↑)', sorted(o, key=lambda t: -t[0])[:12])
print('높이 z=4450', h[4450-O[2], ::4].tolist()); print('높이 x=1830', h[::4, 1830-O[0]].tolist()); print('전 높이 z=4450', ha[4450-O[2], ::4].tolist())
s = 4; im = (h-h.min())*18 % 256; I = Image.fromarray(im.astype(np.uint8)).resize((560, 560), 0);
E = eyes(V, O, [('기계 2 자리 위에서', (1800, 42, 4400), (1840, 0, 4460), 75), ('기계 2 자리 눈높이', (1838.5, 3.7, 4405.5), (1838, 1, 4470), 80)], '_검토B_기계2.png');
