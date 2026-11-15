"""05-0B1b 조사(읽기만): r.3.7·r.4.7 바이옴·판·높이·남긴띠·지역. 출력 QA/05-0B1b_조사.json + Preview/05-0B1b_조사_바이옴.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
S, names, bn = load_read('05-0B1b_전'); S0, n0, bn0 = load_read('05-0B2_적용후')
X0, Z0, X1, Z1 = 1456, 3504, 2640, 4176
sl = (slice(Z0, Z1), slice(X0, X1))
g = S['g'][sl].astype(int); bio = S['bio'][sl]; FL = S['fl'][sl].astype(int); gid = S['gid'][sl]; cov = S['cov'][sl]
o = {}
# 다시 읽은 것과 이전 판독 차이(이름으로)
bnA = np.array(bn, dtype=object); bnB = np.array(bn0, dtype=object)
o['재판독_바이옴다름_r47'] = int((bnA[S['bio'][3584:4096, 2048:2560]] != bnB[S0['bio'][3584:4096, 2048:2560]]).sum())
o['재판독_높이다름_r47'] = int((S['g'][3584:4096, 2048:2560] != S0['g'][3584:4096, 2048:2560]).sum())
o['재판독_바이옴다름_r37'] = int((bnA[S['bio'][3584:4096, 1536:2048]] != bnB[S0['bio'][3584:4096, 1536:2048]]).sum())
RM = region_map()[0][sl]
zz, xx = np.mgrid[Z0:Z1, X0:X1]
land = (g > -64) & ~(FL > g)
def comp(m):
    v, c = np.unique(bnA[bio[m]], return_counts=True); s = c.sum()
    return {a: int(b) for a, b in sorted(zip(v, c), key=lambda q: -q[1])}
r37 = (xx >= 1536) & (xx < 2048) & (zz >= 3584) & (zz < 4096); r47 = (xx >= 2048) & (xx < 2560) & (zz >= 3584) & (zz < 4096)
o['r37_바이옴'] = comp(r37 & land); o['r47_바이옴'] = comp(r47 & land)
o['r47_지역'] = {RNAME.get(int(k), str(k)): int(c) for k, c in zip(*np.unique(RM[r47], return_counts=True))}
o['r37_지역'] = {RNAME.get(int(k), str(k)): int(c) for k, c in zip(*np.unique(RM[r37], return_counts=True))}
E = np.load(ED/'05-0B1_경계.npz'); w = E['창']
left = np.zeros_like(r37); left[:, :] = False
L = E['남긴띠']; ZMb = E['ZM']
lz0, lx0 = Z0-w[1], X0-w[0]
sub = L[max(lz0, 0):lz0+(Z1-Z0), lx0:lx0+min(X1-X0, w[2]-X0)]
left[max(-lz0, 0):max(-lz0, 0)+sub.shape[0], :sub.shape[1]] = sub
left &= r37
o['r37_남긴띠칸'] = int(left.sum()); o['남긴띠_바이옴'] = comp(left)
ws = bnA[bio] == 'windswept_hills'
o['창_windswept'] = int(ws.sum())
lab, n = ndi.label(ws); szs = np.bincount(lab.ravel()); szs[0] = 0
for j in np.argsort(-szs)[:5]:
    if szs[j] == 0: continue
    m = lab == j; o.setdefault('windswept덩어리', []).append(dict(칸=int(szs[j]), x=[int(xx[m].min()), int(xx[m].max())], z=[int(zz[m].min()), int(zz[m].max())],
        r37=int((m & r37).sum()), r37남긴띠=int((m & left).sum()), r47=int((m & r47).sum()), 높이=[int(np.median(g[m])), int(g[m].max())]))
# 판 둘레 r.4.7 바이옴(판에서 0–120칸)
plate = (lab == np.argmax(szs))
d = ndi.distance_transform_edt(~plate)
o['판둘레r47_0_60'] = comp(r47 & land & (d > 0) & (d <= 60)); o['판둘레r47_60_150'] = comp(r47 & land & (d > 60) & (d <= 150))
o['판둘레r37_B1칠한_0_60'] = comp(r37 & ~left & land & (d > 0) & (d <= 60))
# 판 행별 x 범위(곧은 변 확인)
o['판_z행'] = {int(z): [int(xx[plate & (zz == z)].min()), int(xx[plate & (zz == z)].max())] for z in range(3660, 3970, 20) if (plate & (zz == z)).any()}
o['판_r47_높이'] = dict(중앙=int(np.median(g[plate & r47])), 최고=int(g[plate & r47].max()), p95=int(np.percentile(g[plate & r47], 95)))
o['눈덮개_창'] = int((np.array(names, dtype=object)[cov] == 'snow').sum())
(QA/'05-0B1b_조사.json').write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(o, ensure_ascii=False, indent=1))
# 그림
from PIL import Image
cols = {}
rng = np.random.default_rng(1)
pal = {'windswept_hills': (200, 60, 200), 'meadow': (150, 220, 90), 'forest': (30, 120, 40), 'plains': (180, 210, 110), 'stony_peaks': (150, 150, 150),
       'swamp': (70, 90, 60), 'dark_forest': (10, 70, 20), 'cherry_grove': (250, 170, 210), 'river': (40, 80, 200), 'flower_forest': (90, 170, 60)}
img = np.zeros(bio.shape+(3,), np.uint8)
for i, nm in enumerate(bn):
    m = bio == i
    if m.any(): img[m] = pal.get(nm, tuple(int(v) for v in rng.integers(60, 255, 3)))
img[~land] = (30, 50, 160)
img[left & ((xx+zz) % 6 == 0)] = (255, 255, 0)
img[(xx == 2048) | (zz == 3584) | (zz == 4096)] = (0, 0, 0)
Image.fromarray(img).save(PV/'05-0B1b_조사_바이옴.png')
print({nm: pal.get(nm) for nm in np.unique(bnA[bio])})
