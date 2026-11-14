import os, sys, glob, numpy as np
from pathlib import Path
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); C = os.path.join(B, 'CLI작업장')
sys.path.insert(0, os.path.join(C, 'Source'))
import b31_io as io
from scipy import ndimage as ndi
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
Z = X = 6144
dH = np.zeros((Z, X), np.int16); chg = np.zeros((Z, X), np.uint8)
for f in glob.glob(os.path.join(D, 'b4', 'v11_r.*.npz')):
    rx, rz = map(int, os.path.basename(f).split('.')[1:3])
    d = np.load(f); dH[rz*512:rz*512+512, rx*512:rx*512+512] = d['dH']; chg[rz*512:rz*512+512, rx*512:rx*512+512] = d['chg']
blk = (chg & 1) > 0; bio = (chg & 8) > 0; anyc = blk | bio
print('바뀐 열', blk.sum(), '바이옴', bio.sum(), '지면 높이 바뀐 열', (dH != 0).sum())
# previous changes B1/B2/B3 = original vs backup 04-1
O = os.path.join(B, '통합월드_W07', 'Minecraft', 'BearTycoon_W07_6000', 'dimensions', 'minecraft', 'overworld', 'region')
BK = os.path.join(C, '백업', '04-1')
prev = np.zeros((Z, X), bool)
for f in os.listdir(BK):
    rx, rz = map(int, f.split('.')[1:3]); ro = open(os.path.join(O, f), 'rb').read(); rb = open(os.path.join(BK, f), 'rb').read()
    for i in range(1024):
        po, pb = io.payload(ro, i), io.payload(rb, i)
        if po == pb: continue
        _, a = io.parse(po); _, b = io.parse(pb)
        cx, cz = i % 32, i // 32; z0, x0 = rz*512+cz*16, rx*512+cx*16
        m = (io.chunk_volume(a) != io.chunk_volume(b)).any(0)
        bd = (io.chunk_biomes(a) != io.chunk_biomes(b)).reshape(24, 4, 4, 4).any((0, 1))
        prev[z0:z0+16, x0:x0+16] |= m | np.kron(bd, np.ones((4, 4), bool))
import b23_접경 as b23
lk, lcore = b23.wind_entry_lock(Path(C) / 'Editing')
L = np.zeros((Z, X), bool); L[:6000, :6000] = lk
ov = anyc & prev
print('B1·B2·B3 바뀐 열', prev.sum(), '그중 04-1B가 바꾼 열', ov.sum(), '그중 진입로 잠금(16칸) 밖', (ov & ~L).sum())
Dg = np.load(os.path.join(C, 'Editing', '03-2A_진단.npz'))
core = np.zeros((Z, X), bool); core[:6000, :6000] = Dg['core31']; c9 = np.zeros((Z, X), bool); c9[:6000, :6000] = Dg['chg9']
print('core31 겹침', (anyc & core).sum(), '9차 열 겹침', (anyc & c9).sum())
lab, n = ndi.label(ndi.binary_dilation(anyc, iterations=8))
for i in range(1, n+1):
    zz, xx = np.nonzero((lab == i) & anyc)
    print(f' 덩어리 {i}: 열 {len(xx)} X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()} 진입로잠금 안 비율 {L[zz, xx].mean():.2f} 9차 {c9[zz, xx].sum()} core31 {core[zz, xx].sum()} 높이변화 {int(dH[zz, xx].min())}..{int(dH[zz, xx].max())}')
# map
x0, x1, z0, z1 = 4250, 5650, 1550, 2450
img = np.zeros((z1-z0, x1-x0, 3), np.uint8) + 30
img[L[z0:z1, x0:x1]] = (60, 60, 90)
img[c9[z0:z1, x0:x1]] = (90, 60, 60)
img[(anyc & (dH == 0))[z0:z1, x0:x1]] = (230, 200, 60)
img[(dH > 0)[z0:z1, x0:x1]] = (60, 200, 60)
img[(dH < 0)[z0:z1, x0:x1]] = (220, 60, 60)
img[ov[z0:z1, x0:x1] & ~L[z0:z1, x0:x1]] = (255, 0, 255)
Image.fromarray(img).save(os.path.join(D, 'b4_chgmap.png'))
np.savez_compressed(os.path.join(D, 'b4_full.npz'), chg=chg, dH=dH, prev=prev)
