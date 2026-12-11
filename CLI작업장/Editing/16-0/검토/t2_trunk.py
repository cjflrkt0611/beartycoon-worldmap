"""벚나무 줄기 칸: 그루별 원목 칸 높이순, 밑 블록, 면으로 이어진 덩어리 수(대각선으로만 붙은 줄기 찾기)."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
from common import *
keys = json.load(open(HERE/'d1_keys.json', encoding='utf8'))
p = np.load(HERE/'d1_16-0_쌍둥이산.npz')
logs = [(x, y, z, keys[a]) for x, y, z, a in zip(p['x'].tolist(), p['y'].tolist(), p['z'].tolist(), p['a'].tolist()) if 'cherry_log' in keys[a] or 'cherry_wood' in keys[a]]
A = np.array([(x, y, z) for x, y, z, _ in logs])
x0, x1, z0, z1 = A[:, 0].min()-3, A[:, 0].max()+3, A[:, 2].min()-3, A[:, 2].max()+3
V, (X0, Z0) = state_box('now', x0, z0, x1, z1)
N = np.array(io.REG.names); nm_ = N[V]
log = np.isin(nm_, ('cherry_log', 'cherry_wood'))
# 그루 = 26이웃 덩어리
l26, n26 = nd.label(log, np.ones((3, 3, 3))); l6, n6 = nd.label(log)
res = []
for i in range(1, n26+1):
    m = l26 == i; yy, zz, xx = np.nonzero(m)
    k6 = len(np.unique(l6[m]))
    y0 = yy.min(); sel = yy == y0
    below = collections.Counter(nm_[y0-1, zz[sel], xx[sel]].tolist())
    # 면 덩어리 중 가장 낮은 칸 밑이 빈 것
    hang = []
    for j in np.unique(l6[m]):
        mm = l6 == j; a, b, c = np.nonzero(mm); s = a == a.min()
        bb = nm_[a.min()-1, b[s], c[s]]
        if not any((v not in AIRS and v not in PLANTS) for v in bb): hang.append((int(c[s][0]+X0), int(a.min()-64), int(b[s][0]+Z0), int(mm.sum())))
    res.append(dict(원목=int(m.sum()), 면덩어리=k6, x=int(xx.mean()+X0), z=int(zz.mean()+Z0), 밑동y=int(y0-64), 밑동밑=dict(below), 밑빈면덩어리=hang))
res.sort(key=lambda r: -r['원목'])
for r in res: print(r)
json.dump(res, open(HERE/'t2_줄기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
