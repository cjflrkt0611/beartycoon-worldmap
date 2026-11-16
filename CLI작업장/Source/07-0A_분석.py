"""07-0A 읽기만: 열 판독(npz)에서 덩어리(연결 성분) 찾기."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]

def comps(name, thr=1, dil=6):
    d = np.load(WS/f'Editing/07-0A_{name}_열.npz'); X0, Z0 = int(d['X0']), int(d['Z0'])
    art = d['art']; m = art >= thr
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=dil))
    lab = lab*m
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        if sl is None: continue
        mm = lab[sl] == i; a = art[sl][mm].sum()
        out.append(dict(n=int(a), cols=int(mm.sum()), X=[sl[1].start+X0, sl[1].stop-1+X0], Z=[sl[0].start+Z0, sl[0].stop-1+Z0],
                        Y=[int(d['aymin'][sl][mm].min()), int(d['aymax'][sl][mm].max())]))
    out.sort(key=lambda r: -r['n'])
    return out, d

if __name__ == '__main__':
    name = sys.argv[1]
    out, d = comps(name)
    for r in out[:25]: print(r)
    g = d['gtop']; r = g > -9999; zz, xx = np.nonzero(r)
    print('지반 열', int(r.sum()), 'X', xx.min()+int(d['X0']), xx.max()+int(d['X0']), 'Z', zz.min()+int(d['Z0']), zz.max()+int(d['Z0']), 'Y', np.percentile(g[r], [0, 10, 50, 90, 100]))
    print('full chunk cols', int((d['has'] == 2).sum()), 'proto', int((d['has'] == 1).sum()))
