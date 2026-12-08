"""나·가 8판 구역 속 구멍이 무엇인지(읽기만): 바이옴·나무·물·인공·경사·높이. python -I -X utf8 k5_구멍속.py"""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent
R = np.load(HERE / 'k1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]
E = np.load(HERE / 'r3_뒤.npz'); ZP = E['ZP']; B1 = E['B1']
K3 = np.load(HERE / 'k3_구역모양.npz')
BN = [str(b).split(':')[-1] for b in R['bionames']]
gy = R['gy'].astype(float); sl = np.hypot(*np.gradient(nd.uniform_filter(gy, 3)))
out = {}
for z in ('나', '가'):
    mm = ZP == z; holes = nd.binary_fill_holes(mm) & ~mm; lab, n = nd.label(holes)
    lst = []
    for i in range(1, n + 1):
        h = lab == i; zs, xs = np.nonzero(h)
        ring = nd.binary_dilation(h, iterations=6) & ~h
        lst.append(dict(칸=int(h.sum()), 자리=f'/tp @s {int(np.median(xs) + OX)} {int(np.median(gy[h])) + 1} {int(np.median(zs) + OZ)}',
                        바이옴_후=collections.Counter(B1[zs // 4, xs // 4].tolist()).most_common(3), 나무열=round(float(R['f_tree'][h].mean()), 2), 물=round(float(R['f_wat'][h].mean()), 2),
                        인공=round(float(R['f_art'][h].mean()), 2), 길=round(float(R['f_path'][h].mean()), 2), 경사=round(float(sl[h].mean()), 2), 둘레경사=round(float(sl[ring].mean()), 2),
                        높이차_구멍_둘레=round(float(gy[h].mean() - gy[ring].mean()), 1)))
    out[z] = sorted(lst, key=lambda d: -d['칸'])
json.dump(out, open(HERE / 'k5_구멍속.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for z, l in out.items():
    for d in l: print(z, json.dumps(d, ensure_ascii=False))
