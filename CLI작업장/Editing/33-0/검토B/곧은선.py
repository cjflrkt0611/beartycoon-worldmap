"""바뀐 열 가장자리의 곧은 선 + 그 선에서 높이 턱(네모 흉터). 인자: 묶음"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
def run_(tag, bx):
    V, A, ch, _, _ = two(tag, *bx); O = (bx[0], bx[4], bx[2]); h, ha = hmap(V, O), hmap(A, O); m = ch.any(0); o = []; top = np.take_along_axis(LN(V).nm[V], (h-O[1])[None], 0)[0]
    for ax in (0, 1):
        e = np.diff(m.astype(int), axis=ax) != 0; st = np.abs(np.diff(h, axis=ax)); s0 = np.abs(np.diff(ha, axis=ax)); a = np.moveaxis(e, ax, 0); b = np.moveaxis(st, ax, 0); b0 = np.moveaxis(s0, ax, 0); T1 = np.moveaxis(top[:-1] if ax == 0 else top[:, :-1], ax, 0); T2 = np.moveaxis(top[1:] if ax == 0 else top[:, 1:], ax, 0)
        for r in range(len(a)):
            c = np.r_[0, a[r].astype(int), 0]; s = np.nonzero(np.diff(c) == 1)[0]; t = np.nonzero(np.diff(c) == -1)[0]
            for p, q in zip(s, t):
                if q-p >= 9: tk = b[r][p:q]; mt = T1[r][p:q] != T2[r][p:q]; o.append((int(q-p), ('z' if ax == 0 else 'x')+f'={r+(O[2] if ax==0 else O[0])}', (int(p+(O[0] if ax == 0 else O[2])), int(q-1+(O[0] if ax == 0 else O[2]))), '턱 가운데값', float(np.median(tk)), '3칸↑', int((tk >= 3).sum()), '재질 다름', int(mt.sum()), '전 3칸↑', int((b0[r][p:q] >= 3).sum())))
    o.sort(key=lambda t: -t[0]); return o
if __name__ == '__main__':
    if sys.argv[1] == '베른': [print('  ', *q) for q in run_('베른기둥', (2860, 3390, 4840, 5330, -45, 110))[:16]]
    else:
        M = [(4742, 3158), (1838, 4454), (590, 1406), (3062, 3758), (4382, 1118), (350, 3134), (1646, 350), (5630, 1838), (5582, 4070)]
        for k, (x, z) in enumerate(M): print('기계', k+1, (x, z)); [print('  ', *q) for q in run_('기계철거', (x-60, x+60, z-60, z+60, -50, 150))[:5]]
