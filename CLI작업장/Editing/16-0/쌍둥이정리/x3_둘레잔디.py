"""흙길 조각마다 바로 둘레(3칸) 잔디 비율 분포(읽기만). python -I -X utf8 x3_둘레잔디.py"""
import json, numpy as np
from scipy import ndimage as nd
from pathlib import Path
HERE = Path(__file__).resolve().parent
P = np.load(HERE/'판독3.npz'); gn = P['gnames']; GB = P['GB']; OX, OZ = [int(v) for v in P['origin']]
Nm = np.where(GB >= 0, gn[np.clip(GB, 0, None)], '')
U = np.load(HERE/'u1_대상.npz'); lab = U['lab']; T = U['T']
grass = np.isin(Nm, ('grass_block', 'podzol', 'mycelium')); pathish = (Nm == 'dirt_path') | np.char.endswith(Nm.astype(str), '_slab')
u = json.load(open(HERE/'u1_수치.json', encoding='utf8'))
objs = nd.find_objects(lab); rows = []
for i, sl in enumerate(objs, 1):
    zs = slice(sl[0].start-4, sl[0].stop+4); xs = slice(sl[1].start-4, sl[1].stop+4)
    m = lab[zs, xs] == i; ring = nd.binary_dilation(m, np.ones((3, 3)), iterations=3) & ~m & ~pathish[zs, xs]
    gr = float(grass[zs, xs][ring].mean()) if ring.any() else 0
    rows.append((i, int(m.sum()), round(gr, 2), int(np.median(np.nonzero(m)[1]))+xs.start+OX, int(np.median(np.nonzero(m)[0]))+zs.start+OZ))
rows.sort(key=lambda r: -r[1])
for th in (0.3, 0.35, 0.4, 0.45, 0.5):
    k = [r for r in rows if r[2] >= th]; print(f'둘레3칸 잔디 ≥{th}: 무리 {len(k)} 칸 {sum(r[1] for r in k)}')
for r in rows[:16]: print(r)
