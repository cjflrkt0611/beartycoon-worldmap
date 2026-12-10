"""318° 안부와 엘프 폭포 윗못 거리(읽기만)."""
import numpy as np, json
from scipy import ndimage as nd
d = np.load('엘프/판독.npz'); s = np.load('엘프/설계.npz'); BX0, BZ0 = s['origin']
G, NEW, WAT, WTOP = s['G'], s['NEW'], d['WAT'], d['WTOP']
ZZ, XX = np.mgrid[BZ0:BZ0+G.shape[0], BX0:BX0+G.shape[1]]
TH = np.degrees(np.arctan2(ZZ-2880, XX-960)) % 360
POOL = WAT & (WTOP >= 128) & (XX > 1150) & (XX < 1450) & (ZZ > 2700) & (ZZ < 2950)
lab, n = nd.label(POOL, np.ones((3, 3), bool)); sz = nd.sum(POOL, lab, range(1, n+1))
print('윗물 덩어리', n, '크기', sorted(sz.astype(int).tolist())[-5:])
zz, xx = np.nonzero(POOL); print('윗못 범위 x', XX[zz, xx].min(), XX[zz, xx].max(), 'z', ZZ[zz, xx].min(), ZZ[zz, xx].max(), '물높이', np.unique(WTOP[POOL]))
dist = nd.distance_transform_edt(~POOL)
low = (NEW < G)
for nm, m in [('전체 깎인 칸', low), ('318 안부 깎인 칸', low & (np.abs((TH-318+180) % 360-180) < 30))]:
    print(nm, '윗못까지 최소', round(float(dist[m].min()), 1) if m.any() else None,
          '윗못 30칸 안에서 물높이(%d) 밑으로 내려간 칸' % WTOP[POOL].min(), int((m & (dist < 30) & (NEW < WTOP[POOL].min())).sum()))
# 윗못 둘레 둑: 못 3칸 밖 링의 새 높이 최소
ring = (dist > 0) & (dist <= 3)
print('윗못 둘레 3칸 둑 높이 최소 전/후', int(G[ring].min()), int(NEW[ring].min()), '바뀐 둑 칸', int((ring & (NEW != G)).sum()))
