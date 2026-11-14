import os, sys, json, numpy as np
from scipy import ndimage as ndi
D = os.path.dirname(os.path.abspath(__file__))
import importlib.util
spec = importlib.util.spec_from_file_location('v14d', os.path.join(D, 'v14d.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
io = m.io
x0, x1, z0, z1, y0, y1 = 5280, 5600, 2110, 2300, 70, 236
A = m.load(m.SN, x0, x1, z0, z1, y0, y1); Bv = m.load(m.BK, x0, x1, z0, z1, y0, y1)
em, tr, wat, air, col, top = m.tables(np.unique(np.concatenate([np.unique(A), np.unique(Bv)])))
names = np.array(io.REG.names, object)
pas = ~col[A]
opaque = ~tr[A]
cov = np.flip(np.maximum.accumulate(np.flip(opaque, 0), 0), 0)
cov = np.concatenate([cov[1:], np.zeros_like(cov[:1])], 0)
lab, n = ndi.label(pas)
skyc = set(np.unique(lab[pas & ~cov])) - {0}
pts = {'E5 동쪽': (5571, 106, 2180), 'X5568 Y110': (5566, 110, 2168), 'E4/E5 남쪽 5415': (5415, 91, 2260), '5467': (5467, 101, 2240), 'R1 방': (5372, 82, 2234), 'R3': (5412, 138, 2201)}
for k, (x, y, z) in pts.items():
    c = lab[y-y0, z-z0, x-x0]
    if c == 0: print(k, '고체'); continue
    sel = lab == c
    zz = np.nonzero(sel.any((0, 2)))[0]; xx = np.nonzero(sel.any((0, 1)))[0]; yy = np.nonzero(sel.any((1, 2)))[0]
    new = (sel & col[Bv]).sum()
    print(k, '공간 크기', int(sel.sum()), '하늘과 이어짐', c in skyc, f'X{xx.min()+x0}–{xx.max()+x0} Y{yy.min()+y0}–{yy.max()+y0} Z{zz.min()+z0}–{zz.max()+z0}', '04-1B가 새로 판 칸', int(new))
# enclosed new pockets: components with no sky contact made mostly of carved cells
carved = pas & col[Bv]
ids, cnt = np.unique(lab[carved], return_counts=True)
pk = []
for i, c in zip(ids, cnt):
    if i == 0 or i in skyc: continue
    tot = int((lab == i).sum())
    zz, yy, xx = None, None, None
    pk.append((tot, int(c), i))
pk.sort(reverse=True)
for tot, c, i in pk[:12]:
    sel = lab == i; yy, zz, xx = [np.nonzero(sel.any(a))[0] for a in ((1, 2), (0, 2), (0, 1))]
    print('하늘과 안 이어진 공간', tot, '새로 판', c, f'X{xx.min()+x0}–{xx.max()+x0} Y{yy.min()+y0}–{yy.max()+y0} Z{zz.min()+z0}–{zz.max()+z0}')
