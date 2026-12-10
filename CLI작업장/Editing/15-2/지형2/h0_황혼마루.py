"""황혼 분화구 테 마루 각도별(15-1 모자이크, 읽기만) + 분홍 샘·개울·길 자리."""
import numpy as np, json
from scipy import ndimage as nd
m = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\모자이크_후.npz')
H = nd.median_filter(m['hg'][900:2100, 2200:3400].astype(float), 5); X0, Z0 = 2200, 900; CX, CZ = 2800, 1440
SRC = np.load(r'..\길지도.npz')['SRC'][900:2100, 2200:3400] > 0; W = (m['hf'] > m['hg'])[900:2100, 2200:3400]
out = []
for a in range(0, 360, 5):
    r = np.radians(a); rs = np.arange(250, 561); xs = (CX+rs*np.cos(r)).astype(int)-X0; zs = (CZ+rs*np.sin(r)).astype(int)-Z0
    ok = (xs >= 0) & (xs < 1200) & (zs >= 0) & (zs < 1200); h = H[zs[ok], xs[ok]]; i = int(np.argmax(h))
    ri = np.arange(60, 220); fl = np.median(H[(CZ+ri*np.sin(r)).astype(int)-Z0, (CX+ri*np.cos(r)).astype(int)-X0])
    ro = np.arange(rs[ok][i]+60, rs[ok][i]+140); xo = (CX+ro*np.cos(r)).astype(int)-X0; zo = (CZ+ro*np.sin(r)).astype(int)-Z0; ok2 = (xo >= 0) & (xo < 1200) & (zo >= 0) & (zo < 1200)
    outer = np.median(H[zo[ok2], xo[ok2]]) if ok2.any() else -1
    road = bool(SRC[zs[ok], xs[ok]][max(i-15, 0):i+15].any()); wat = bool(W[zs[ok], xs[ok]].any())
    out.append((a, int(rs[ok][i]), int(h[i]), int(fl), int(outer), road, wat))
for o in out: print(o)
P = np.array(json.load(open(r'..\지형\개울점.json', encoding='utf8')))
th = (np.degrees(np.arctan2(P[:, 1]-CZ, P[:, 0]-CX)) % 360).astype(int); rr = np.hypot(P[:, 0]-CX, P[:, 1]-CZ).astype(int)
print('개울점 각도·반지름 처음 8', list(zip(th[:8].tolist(), rr[:8].tolist())))
