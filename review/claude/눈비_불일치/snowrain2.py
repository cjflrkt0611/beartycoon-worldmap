import numpy as np, os
from scipy import ndimage as ndi
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
W = np.load(os.path.join(D, 'snowrain_ws.npy')); O = np.load(os.path.join(D, 'snowrain_or.npy'))
F = np.load(os.path.join(D, 'v11_full.npz')); b1 = F['chg'][:2560] > 0
core = F['core'][:2560]; c9 = F['c9'][:2560]
for k, nm in ((1, '눈밭에 비(확실)'), (3, '추운 바이옴의 드러난 땅(눈 쌓임)'), (4, '추운 바이옴 물(결빙)')):
    w = W == k; o = O == k
    print(f'== {nm}: 원본 {o.sum():,} → 작업장 {w.sum():,} | 새로 생김 {(w & ~o).sum():,} (B1 바뀐 열 안 {(w & ~o & b1).sum():,}) | 없어짐 {(o & ~w).sum():,} | 03-1 핵심층 안 {(w & core).sum():,}')
    lab, n = ndi.label(ndi.binary_closing(w, iterations=2))
    sizes = ndi.sum(w, lab, range(1, n + 1)); order = np.argsort(sizes)[::-1][:6]
    for i in order:
        sl = ndi.find_objects(lab == i + 1)[0] if False else None
        zz, xx = np.nonzero(lab == i + 1)
        print(f'   덩어리 {int(sizes[i]):,}칸  X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()}  새로 생긴 비율 {((w & ~o)[zz, xx]).mean():.0%}')
# image: 1px = 4 blocks
img = np.zeros((2560 // 4, 6144 // 4, 3), np.uint8) + 30
cols = {5: (200, 200, 210), 3: (90, 140, 70), 4: (60, 110, 220), 1: (255, 60, 60), 2: (255, 170, 60)}
for k, c in cols.items():
    m = (W == k).reshape(640, 4, 1536, 4).mean((1, 3)) > 0.2
    img[m] = c
new1 = ((W == 1) & (O != 1)).reshape(640, 4, 1536, 4).any((1, 3))
img[new1] = (255, 0, 255)
Image.fromarray(img).save(os.path.join(D, 'snowrain_map.png'))
