"""06-4 조사2(읽기만): 이어 쓸 기존 용암(동쪽 줄기·남서 줄기·남쪽·남동·서남 웅덩이)의 용암면 높이·범위·잠금 겹침.
실행: python -I Source/06-4_조사2.py"""
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
A = np.load(ED/'06-4_전판독.npz'); g = A['g'].astype(int); fl = A['fl'].astype(int); lava = (fl > g) & A['flv']
K = np.load(ED/'06-4_잠금.npz'); m0 = K['m0']; FB = K['FB']; WD = K['WD']
lab, n = nd.label(lava, structure=np.ones((3, 3)))
m0d = nd.binary_dilation(m0, iterations=2)
for nm, (x, z) in dict(east=(1530, 1062), sw=(722, 1276), S=(1230, 1830), SE=(1730, 1609), W=(630, 1780)).items():
    zz, xx = np.nonzero(lava[z-80:z+80, x-80:x+80])
    j = np.argmin(np.hypot(zz-80, xx-80)); i = lab[z-80+zz[j], x-80+xx[j]]
    m = lab == i; zz, xx = np.nonzero(m)
    u, c = np.unique(fl[m], return_counts=True)
    print(nm, '칸', int(m.sum()), 'X', xx.min(), xx.max(), 'Z', zz.min(), zz.max(), '면', dict(zip(u.tolist(), c.tolist())))
    print('   m0밖', int((m & ~m0d).sum()), 'FB밖', int((m & ~FB).sum()), '물거리최소', float(WD[m].min()))
    o = m & ~m0d
    if o.any():
        oz, ox = np.nonzero(o)
        for lv in sorted(set(fl[o].tolist()))[:6]:
            s = o & (fl == lv); sz_, sx_ = np.nonzero(s)
            print(f'     m0밖 면 Y{lv}: {int(s.sum())}칸 중심 ({sx_.mean():.0f},{sz_.mean():.0f}) 범위 X{sx_.min()}-{sx_.max()} Z{sz_.min()}-{sz_.max()}')
