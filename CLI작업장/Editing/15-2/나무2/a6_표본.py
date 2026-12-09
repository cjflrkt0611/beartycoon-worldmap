"""가문비 덩어리 표본: 구성·둘레 다른 잎(읽기만)."""
import sys, os, json, collections, random
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, scipy.ndimage as nd, b31_io as io, b94_lib as L
H = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(H, '가문비_황혼_바이옴.json'), encoding='utf8'))
TW = ('maple', 'amber', 'copper', 'russet', 'olive', 'old_lakebed')
tr = [r for r in R if r['줄기'] and r['바이옴'].endswith(TW)]
random.seed(1); smp = random.sample(tr, 8) + sorted(tr, key=lambda r: -r['칸'])[:4]
for r in smp:
    V, (OX, OZ) = L.read_box(r['x'] - 12, r['z'] - 12, r['x'] + 12, r['z'] + 12)
    sub = V[r['ymin'] + 64 - 2:r['ymax'] + 64 + 3, r['z'] - 12 - OZ:r['z'] + 13 - OZ, r['x'] - 12 - OX:r['x'] + 13 - OX]
    c = collections.Counter(io.REG.names[i].split('[')[0] for i in sub.ravel())
    keep = {k: v for k, v in c.items() if any(s in k for s in ('log', 'wood', 'leaves'))}
    gr = V[r['ymin'] + 64 - 1, r['z'] - OZ, r['x'] - OX]
    print(r['x'], r['ymin'], r['z'], r['바이옴'], '칸', r['칸'], '줄기', r['줄기'], '높이', r['ymax'] - r['ymin'] + 1, '밑', io.REG.names[gr], keep)
