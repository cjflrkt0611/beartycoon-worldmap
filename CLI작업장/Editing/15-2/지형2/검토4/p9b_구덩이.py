"""검토4 p9b: 이웃 4칸보다 2칸↑ 낮은 외톨이 구덩이 열, 전/후(바뀐 열 둘레). 읽기만."""
import os, sys, json
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
io = rd.io
out = {}
for R in ('빈1', '빈2'):
    m = np.load(rd.HERE/f'p2_{R}_지도.npz'); X0, Z0 = [int(v) for v in m['origin']]; names = m['names']; o = {}
    CH = nd.binary_dilation(m['CHG'] > 0, iterations=2)
    for st in ('b', 'a'):
        G = m['GY'+st].astype(int); W = m['WT'+st]; P = np.pad(G, 1, mode='edge')
        nb = np.stack([P[2:, 1:-1], P[:-2, 1:-1], P[1:-1, 2:], P[1:-1, :-2]])
        pit = (nb.min(0)-G >= 2) & (W < G) & CH
        o['구덩이2칸_'+st] = int(pit.sum())
        if st == 'a':
            pb = (np.stack([np.pad(m['GYb'].astype(int), 1, mode='edge')[2:, 1:-1]]).min(0))
            zz, xx = np.nonzero(pit)
            o['구덩이_후_자리'] = [[int(xx[i]+X0), int(G[zz[i], xx[i]]), int(zz[i]+Z0), int(nb.min(0)[zz[i], xx[i]]-G[zz[i], xx[i]]), int(m['GYb'][zz[i], xx[i]]), int(m['CHG'][zz[i], xx[i]])] for i in range(min(20, len(zz)))]
    out[R] = o
# (3324,2631) 열 전후
for st in ('before', 'after'):
    V, (RX, RZ) = rd.read_box(3324, 2631, 3324, 2631, st); col = V[:, 2631-RZ, 3324-RX]
    out['3324,2631_'+st] = [(y, io.REG.keys[col[y+64]].replace('minecraft:', '')) for y in range(66, 78)]
print(json.dumps(out, ensure_ascii=False))
