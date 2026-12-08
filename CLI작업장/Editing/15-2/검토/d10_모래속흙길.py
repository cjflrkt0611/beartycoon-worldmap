"""15-2 독립검토 10: 사막 바이옴 밖인데 둘레(길 밖 3칸)가 모래인 흙길 칸 = 모래밭 위 흙길 띠(읽기만)."""
import sys, json, collections
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
from scipy import ndimage as ndi
D = np.load(WS/'Editing/15-2/길지도.npz'); SRC = D['SRC'] > 0; BIO = D['BIO']
BN = json.load(open(WS/'QA/15-2/길재질조사.json', encoding='utf8'))['바이옴이름']
FX = json.load(open(WS/'Editing/15-2/고침_흙길.json', encoding='utf8'))['칸']
DP = np.zeros_like(SRC)
for c in FX:
    if c['후'] == 'minecraft:dirt_path': DP[c['z'], c['x']] = True
SK = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'leaf_litter', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'bush', 'firefly_bush', 'wildflowers', 'pink_petals', 'cactus', 'cactus_flower'}
SANDS = {'sand', 'red_sand', 'sandstone', 'smooth_sandstone', 'cut_sandstone', 'suspicious_sand'}
T = 128; hits = []; tiles = sorted({(z//T, x//T) for z, x in zip(*np.nonzero(DP))})
for tz, tx in tiles:
    x0, z0 = tx*T, tz*T
    V, (X0, Z0) = L.read_box(x0-4, z0-4, x0+T+3, z0+T+3); nm = io.REG.names
    skip = np.array([k in SK or k.endswith('_leaves') for k in nm]); isS = np.array([k in SANDS for k in nm])
    sv = ~skip[V]; t = V.shape[0]-1-np.argmax(sv[::-1], 0)
    top = np.take_along_axis(V, t[None], 0)[0]
    sand = isS[top]; off = ~SRC[Z0:Z0+V.shape[1], X0:X0+V.shape[2]]
    k = np.ones((7, 7))
    ns = ndi.convolve((sand & off).astype(float), k, mode='constant'); no = ndi.convolve(off.astype(float), k, mode='constant')
    for z, x in zip(*np.nonzero(DP[z0:z0+T, x0:x0+T])):
        zi, xi = z0+z-Z0, x0+x-X0
        if no[zi, xi] >= 6 and ns[zi, xi] >= .6*no[zi, xi]: hits.append((int(x0+x), int(z0+z), BN[BIO[z0+z, x0+x]]))
M = np.zeros_like(SRC)
for x, z, _ in hits: M[z, x] = True
lab, n = ndi.label(ndi.binary_dilation(M, np.ones((7, 7), bool)))
cl = []
for i, sl in enumerate(ndi.find_objects(lab), 1):
    zz, xx = np.nonzero(M[sl] & (lab[sl] == i))
    if len(zz): cl.append(dict(칸=len(zz), x=int(xx.mean())+sl[1].start, z=int(zz.mean())+sl[0].start, 바이옴=collections.Counter(BN[BIO[a+sl[0].start, b+sl[1].start]] for a, b in zip(zz, xx)).most_common(1)[0][0]))
cl.sort(key=lambda t: -t['칸'])
json.dump(dict(칸=len(hits), 묶음=cl), open(Path(__file__).with_name('d10_모래속흙길.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(hits), len(cl)); [print(c) for c in cl[:15]]
