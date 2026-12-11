"""길 둘레 5칸 띠(지형 포함)로 넓혀 같은 병목 검사."""
import sys, json, collections, heapq
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
import pathlib2 as PL
D = np.load('v1_판독.npz'); OX, OZ = 128, 128
K = np.array(json.load(open('v1_keys.json', encoding='utf8')))
Q = np.load('v3d.npz'); M = Q['M']
STOPN = np.vectorize(lambda k: k.split('[')[0][10:])(K[D['STOP_now']])
E = PL.eff_height(D['H_now'], K[D['TOP_now']])
for r in (5, 8):
    C = nd.binary_dilation(M, iterations=r) & ~np.isin(STOPN, ('water', 'lava'))
    wl = PL.links(C, E, 1.0)
    def lab_at(x, z):
        zi, xi = z-OZ, x-OX
        for d in range(4):
            sub = wl[zi-d:zi+d+1, xi-d:xi+d+1]
            if (sub >= 0).any():
                a, b = np.nonzero(sub >= 0); i = np.argmin((a-d)**2+(b-d)**2); return int(sub[a[i], b[i]])
    v = lab_at(1092, 1586); g = lab_at(1222, 1251); h3 = lab_at(927, 1471)
    print('띠', r, '마을=성문', v == g, '마을=온천3', v == h3)
