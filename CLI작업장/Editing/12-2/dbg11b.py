import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
d = read_box('M11', 500, 2380, 1470, 3350); G = d['ground'].astype(np.float32)
base = nd.gaussian_filter(nd.maximum_filter(nd.minimum_filter(G, 151), 151), 25); rel = G-base
zz, xx = np.mgrid[0:970, 0:970]; r = np.hypot(xx+500-985, zz+2380-2870)
m = d['tree'] & (rel > 15) & (r > 190)
lab, k = nd.label(nd.binary_dilation(m, iterations=2)); print('능선 위 수관 열', int(m.sum()), '무리', k)
names = [str(s) for s in d['names']]
u, c = np.unique(d['topname'][m], return_counts=True); print({names[i]: int(n) for i, n in zip(u, c)})
print('높이차(top-ground) 분포', np.percentile((d['top']-d['ground'])[m], [0, 25, 50, 75, 100]))
for i in range(1, min(k, 40)+1):
    q = np.argwhere(lab == i); print(i, len(q), 'x', q[:, 1].min()+500, q[:, 1].max()+500, 'z', q[:, 0].min()+2380, q[:, 0].max()+2380)
