import os, sys, glob, numpy as np
from pathlib import Path
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); C = os.path.join(B, 'CLI작업장')
sys.path.insert(0, os.path.join(C, 'Source'))
import b31_io as io
D = os.path.dirname(os.path.abspath(__file__))
Z = X = 6144
dH = np.zeros((Z, X), np.int16); chg = np.zeros((Z, X), np.uint8)
for f in glob.glob(os.path.join(D, 'b3', 'v11_r.*.npz')):
    rx, rz = map(int, os.path.basename(f).split('.')[1:3])
    d = np.load(f); dH[rz*512:rz*512+512, rx*512:rx*512+512] = d['dH']; chg[rz*512:rz*512+512, rx*512:rx*512+512] = d['chg']
blk = (chg & 1) > 0; top = (chg & 2) > 0; tree = (chg & 4) > 0; bio = (chg & 8) > 0; anyc = blk | bio
print('B3 바뀐 열: 블록', blk.sum(), '맨위', top.sum(), '나무', tree.sum(), '바이옴', bio.sum())
print('지형 변경 열', (dH != 0).sum(), '최대', int(np.abs(dH).max()))
# B1∪B2 cells in overlapping regions: original vs pre-B3 backup
O = os.path.join(B, '통합월드_W07', 'Minecraft', 'BearTycoon_W07_6000', 'dimensions', 'minecraft', 'overworld', 'region')
BK = os.path.join(C, '백업', '03-2B3')
prev = np.zeros((Z, X), bool)
for f in ('r.4.4.mca', 'r.6.3.mca', 'r.7.3.mca'):
    rx, rz = map(int, f.split('.')[1:3]); ro = open(os.path.join(O, f), 'rb').read(); rb = open(os.path.join(BK, f), 'rb').read()
    for i in range(1024):
        po, pb = io.payload(ro, i), io.payload(rb, i)
        if po == pb: continue
        _, a = io.parse(po); _, b = io.parse(pb)
        cx, cz = i % 32, i // 32; z0, x0 = rz*512+cz*16, rx*512+cx*16
        m = (io.chunk_volume(a) != io.chunk_volume(b)).any(0)
        bd = (io.chunk_biomes(a) != io.chunk_biomes(b)).reshape(24, 4, 4, 4).any((0, 1))
        prev[z0:z0+16, x0:x0+16] |= m | np.kron(bd, np.ones((4, 4), bool))
b3regs = set(l.strip() for l in open(os.path.join(C, '산출물', '03-2B3_변경리전.txt')) if l.strip())
print('B1·B2 바뀐 열(겹치는 3리전)', prev.sum(), '그중 B3가 또 바꾼 열: 블록', (blk & prev).sum(), '바이옴', (bio & prev).sum())
Dg = np.load(os.path.join(C, 'Editing', '03-2A_진단.npz'))
core = np.zeros((Z, X), bool); core[:6000, :6000] = Dg['core31']; c9 = np.zeros((Z, X), bool); c9[:6000, :6000] = Dg['chg9']
print('03-1 핵심층', (anyc & core).sum(), '9차 열', (anyc & c9).sum())
import b23_접경 as b23
lk, lcore = b23.wind_entry_lock(Path(C) / 'Editing')
L = np.zeros((Z, X), bool); L[:6000, :6000] = lk
print('바람 진입로 잠금(16칸)', L.sum(), '그중 바뀜', (anyc & L).sum())
# my own independent lock: E boxes from 04-1A report + 16
from scipy import ndimage as ndi
ys, xs = np.nonzero(anyc); print('바뀐 범위 X', xs.min(), xs.max(), 'Z', ys.min(), ys.max())
# distance from changes to wind cave entrances M1, M2
for nm, (x, z) in {'M1': (4314, 1977), 'M2': (5352, 2251), 'E1': (4420, 2080)}.items():
    dd = np.hypot(xs - x, ys - z).min(); print(nm, '가장 가까운 변경까지', round(float(dd), 1))
np.savez_compressed(os.path.join(D, 'b3_full.npz'), chg=chg, prev=prev)
