"""바람 고원 밑 구역(가·다·라) 재기(읽기만). 나무·눈·모래·경사·지킬 곳 비율."""
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\숲과빈들')
import c0_공통 as C
d = C.load('바람'); G = d['G'].astype(float); SZ, SX = G.shape; X0, Z0 = d['X0'], d['Z0']
ZZ, XX = np.mgrid[Z0:Z0+SZ, X0:X0+SX]
PLAT = nd.binary_opening(G >= 175, iterations=3); lab, n = nd.label(PLAT); sz = nd.sum(PLAT, lab, range(1, n+1)); PLAT = np.isin(lab, 1+np.nonzero(sz > 20000)[0])
LOW = (G < 140) & ~d['WAT'] & ~PLAT
ZONES = {'가': (4600, 1980, 4900, 2420), '다': (5540, 1300, 5860, 2350), '라': (4790, 1250, 5310, 1540)}
gz, gx = np.gradient(nd.uniform_filter(G, 5)); SL = np.hypot(gx, gz)
res = {}
for k, (a, b, c, e) in ZONES.items():
    m = (XX >= a) & (XX < c) & (ZZ >= b) & (ZZ < e) & LOW
    res[k] = dict(낮은땅=int(m.sum()), 나무=round(float(d['TREE'][m].mean()), 3), 눈=round(float(d['SNOW'][m].mean()), 3), 완만=round(float((SL[m] < 0.3).mean()), 2),
                  높이=[int(np.percentile(G[m], 5)), int(np.median(G[m])), int(np.percentile(G[m], 95))], 윗면=collections.Counter(d['TOPS'][m].tolist()).most_common(6))
print(json.dumps(res, ensure_ascii=False, indent=1))
