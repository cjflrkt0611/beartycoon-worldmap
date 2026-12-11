"""B 시선 통로 3줄 안 나무 칸·나무 덮임·마을·학원 거리(읽기만)"""
import json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; UP = HERE.parent
d = np.load(UP/'판독_늪개선.npz'); M = np.load(UP/'늪_마스크.npz')
X0, Z0 = int(d['box'][0]), int(d['box'][1]); SW = M['SW']
dist = lambda m: nd.distance_transform_edt(~m)
def corridor(p, q, w):
    m = np.zeros_like(SW)
    for t in np.linspace(0, 1, int(math.dist(p, q))):
        x = int(p[0]+(q[0]-p[0])*t)-X0; z = int(p[1]+(q[1]-p[1])*t)-Z0
        if 0 <= z < m.shape[0] and 0 <= x < m.shape[1]: m[z, x] = True
    return dist(m) <= w/2
CORR = corridor((1907, 4112), (1800, 4600), 34) | corridor((2032, 4299), (1830, 4560), 30) | corridor((1940, 4430), (1840, 4480), 20)
B = json.load(open(HERE/'늪숲_칸.json', encoding='utf8'))['칸']
tree = [c for c in B if c['부분'] == '나무']
inC = sum(1 for c in tree if CORR[c['z']-Z0, c['x']-X0])
crown = np.zeros_like(SW)
for c in tree: crown[c['z']-Z0, c['x']-X0] = True
crown0 = d['tree'].astype(bool)
DV, DA = dist(M['VIL']), dist(d['art'].astype(bool))
ACAD = np.zeros_like(SW); ACAD[4524-Z0:4914-Z0, 1549-X0:1868-X0] = True; DAC = dist(ACAD)
out = dict(통로안_나무칸=inC, 나무덮임_전=round(float((crown0 & SW).sum()/SW.sum()*100), 2), 나무덮임_후=round(float(((crown0 | crown) & SW).sum()/SW.sum()*100), 2),
           나무칸_장대마을까지_최소=round(float(min(DV[c['z']-Z0, c['x']-X0] for c in tree)), 1), 나무칸_인공까지_최소=round(float(min(DA[c['z']-Z0, c['x']-X0] for c in tree)), 1),
           나무칸_학원상자까지_최소=round(float(min(DAC[c['z']-Z0, c['x']-X0] for c in tree)), 1),
           B칸_장대마을까지_최소=round(float(min(DV[c['z']-Z0, c['x']-X0] for c in B)), 1))
json.dump(out, open(HERE/'늪숲_통로.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(out)
