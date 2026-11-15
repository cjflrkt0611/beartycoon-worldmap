import os, sys, glob, numpy as np
from pathlib import Path
from scipy import ndimage as ndi
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); C = os.path.join(B, 'CLI작업장')
sys.path.insert(0, os.path.join(C, 'Source'))
import b31_io as io
D = os.path.dirname(os.path.abspath(__file__))
Z = X = 6144
dH = np.zeros((Z, X), np.int16); chg = np.zeros((Z, X), np.uint8)
for f in glob.glob(os.path.join(D, 'b5', 'v11_r.*.npz')):
    rx, rz = map(int, os.path.basename(f).split('.')[1:3])
    d = np.load(f); dH[rz*512:rz*512+512, rx*512:rx*512+512] = d['dH']; chg[rz*512:rz*512+512, rx*512:rx*512+512] = d['chg']
blk = (chg & 1) > 0; top = (chg & 2) > 0; tree = (chg & 4) > 0; bio = (chg & 8) > 0; anyc = blk | bio
print('바뀐 열: 블록', blk.sum(), '맨위', top.sum(), '나무', tree.sum(), '바이옴', bio.sum(), '지면높이', (dH != 0).sum())
lab, n = ndi.label(ndi.binary_dilation(anyc, iterations=16))
for i in range(1, n+1):
    zz, xx = np.nonzero((lab == i) & anyc)
    print(f' 구역 {i}: 블록열 {int(blk[zz, xx].sum())} 바이옴열 {int(bio[zz, xx].sum())} X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()}')
import b23_접경 as b23
lk, _ = b23.wind_entry_lock(Path(C) / 'Editing')
L = np.zeros((Z, X), bool); L[:6000, :6000] = lk
print('바람 진입로 잠금 16칸 안 변경', int((anyc & L).sum()))
Dg = np.load(os.path.join(C, 'Editing', '03-2A_진단.npz'))
c9 = np.zeros((Z, X), bool); c9[:6000, :6000] = Dg['chg9']; core = np.zeros((Z, X), bool); core[:6000, :6000] = Dg['core31']
print('9차 열', int((anyc & c9).sum()), 'core31', int((anyc & core).sum()))
F4 = np.load(os.path.join(D, 'b4_full.npz'))
c4 = ((F4['chg'] & 9) > 0)
print('04-1B 바꾼 열과 겹침', int((anyc & c4).sum()), ' 04-1B 열 32칸 안', int((anyc & (ndi.distance_transform_edt(~c4[1400:2600, 3700:5000]) <= 32)).sum() if False else 0))
sub = np.zeros((Z, X), bool); sub[1400:2600, 3700:5000] = ndi.distance_transform_edt(~c4[1400:2600, 3700:5000]) <= 32
print('04-1B 열 32칸 안 변경', int((anyc & sub).sum()))
np.savez_compressed(os.path.join(D, 'b5_full.npz'), chg=chg, dH=dH)
