"""검토4 p16: 구멍 테두리 조약돌 담·랜턴 밑 받침과, 담에서 가장 가까운 바뀐 칸. 읽기만."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
V, (RX, RZ) = rd.read_box(3170, 2260, 3290, 2390, 'after'); Lt = rd.luts(); nm = Lt['nm']
d = np.load(rd.HERE/'p1_차이.npz'); X, Y, Z = d['X'], d['Y'], d['Z']
yy, zz, xx = np.nonzero(np.isin(nm[V], ['cobblestone_wall', 'lantern']))
out = []
for y, z, x in zip(yy, zz, xx):
    wx, wz, wy = int(x+RX), int(z+RZ), int(y-64)
    below = nm[V[y-1, z, x]]
    dd = np.sqrt((X-wx)**2+(Z-wz)**2+(Y-wy)**2); i = int(dd.argmin())
    out.append(dict(블록=nm[V[y, z, x]], 자리=[wx, wy, wz], 밑=below, 가장가까운바뀐칸=[int(X[i]), int(Y[i]), int(Z[i])], 거리=round(float(dd[i]), 1)))
bad = [o for o in out if o['밑'] in ('air', 'cave_air', 'water')]
res = dict(수=len(out), 밑이빈곳=len(bad), 가장가까운=min(o['거리'] for o in out), 예=sorted(out, key=lambda o: o['거리'])[:4])
print(json.dumps(res, ensure_ascii=False))
