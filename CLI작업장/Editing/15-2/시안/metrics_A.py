"""시안 A 경사 수치(σ=2 칸 매끈 기울기): 바뀐 열에서 원래(길 전)·지금·후"""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-2/시안'
S = np.load(OUT/'scan.npz'); D = np.load(OUT/'design_A.npz')
H, HB, H2, chg = S['H'], S['HB'], D['H2'], D['chg']
lab, n = nd.label(nd.binary_dilation(chg, iterations=6))
sm = lambda A: np.hypot(*np.gradient(nd.gaussian_filter(A.astype(np.float32), 2.0)))
a = []; h = []; o = []
for sl in nd.find_objects(lab):
    m = chg[sl]; a += sm(H2[sl])[m].tolist(); h += sm(H[sl])[m].tolist(); o += sm(HB[sl])[m].tolist()
a, h, o = map(np.array, (a, h, o))
pc = lambda v: {f'{p}%': round(float(np.percentile(v, p)), 2) for p in (50, 90, 99)} | {'최대': round(float(v.max()), 2)}
g = o <= 0.45; m1 = (o > 0.45) & (o <= 1.0)
R = dict(바뀐열=int(chg.sum()), 후=pc(a), 지금=pc(h), 원래=pc(o),
         원래완만열수=int(g.sum()), 원래완만열_후045이하=round(float((a[g] <= 0.45).mean()), 3), 원래완만열_후=pc(a[g]), 원래완만열_지금=pc(h[g]),
         원래중간열수=int(m1.sum()), 원래중간열_후=pc(a[m1]), 원래중간열_지금=pc(h[m1]),
         후가_원래보다_03넘게가파름=round(float((a > o+0.3).mean()), 3), 지금이_원래보다_03넘게가파름=round(float((h > o+0.3).mean()), 3))
print(json.dumps(R, ensure_ascii=False, indent=1))
json.dump(R, open(OUT/'metrics_A.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
