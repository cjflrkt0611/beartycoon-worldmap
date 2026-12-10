"""검토4 p9: 이웃 4칸보다 2칸↑ 솟은 외톨이 열(기둥)·1칸 폭 담, 전/후. 남쪽 그림(3330,2640→북) 앞 회색 기둥 자리 판독. 읽기만."""
import os, sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
out = {}
for R in ('빈1', '빈2'):
    m = np.load(rd.HERE/f'p2_{R}_지도.npz'); X0, Z0 = [int(v) for v in m['origin']]; names = m['names']
    o = {}
    for st in ('b', 'a'):
        G = m['GY'+st].astype(int); P = np.pad(G, 1, mode='edge')
        nb = np.stack([P[2:, 1:-1], P[:-2, 1:-1], P[1:-1, 2:], P[1:-1, :-2]])
        spike = (G-nb.max(0) >= 2); spike1 = (G-nb.max(0) >= 1)
        wallx = (G-np.maximum(P[1:-1, 2:], P[1:-1, :-2]) >= 2); wallz = (G-np.maximum(P[2:, 1:-1], P[:-2, 1:-1]) >= 2)
        CH = nd.binary_dilation(m['CHG'] > 0, iterations=2)
        o['기둥2칸_'+st] = int((spike & CH).sum()); o['기둥1칸_'+st] = int((spike1 & CH).sum()); o['1칸폭담2칸_'+st] = int(((wallx | wallz) & CH).sum())
        if st == 'a':
            zz, xx = np.nonzero(spike & CH)
            o['기둥2칸_후_자리'] = [[int(xx[i]+X0), int(G[zz[i], xx[i]]), int(zz[i]+Z0), str(names[m['TOPa'][zz[i], xx[i]]]), int(G[zz[i], xx[i]]-nb.max(0)[zz[i], xx[i]])] for i in range(min(30, len(zz)))]
            zz, xx = np.nonzero((wallx | wallz) & CH & ~spike)
            o['1칸폭담_후_자리'] = [[int(xx[i]+X0), int(G[zz[i], xx[i]]), int(zz[i]+Z0), str(names[m['TOPa'][zz[i], xx[i]]])] for i in range(min(30, len(zz)))]
    out[R] = o
m = np.load(rd.HERE/'p2_빈1_지도.npz'); X0, Z0 = [int(v) for v in m['origin']]; names = m['names']
win = (slice(2600-Z0, 2641-Z0), slice(3318-X0, 3343-X0))
Ga, Gb, T = m['GYa'][win], m['GYb'][win], m['TOPa'][win]
rows = []
for j in range(Ga.shape[0]-1, -1, -3):
    rows.append(f'z{2600+j}: '+' '.join(f'{Ga[j, i]}{names[T[j, i]][0]}' for i in range(0, Ga.shape[1], 2)))
out['남쪽그림앞_지면(x3318..3342 2칸마다, 글자=윗면첫글자)'] = rows
print(json.dumps(out, ensure_ascii=False, indent=0)[:7000])
json.dump(out, open(rd.HERE/'p9_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
