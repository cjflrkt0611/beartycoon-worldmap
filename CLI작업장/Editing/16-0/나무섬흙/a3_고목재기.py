"""16-0 나무섬흙 1: 엘프 고목 판독(읽기만). 둘레 상자를 읽어 짙은 참나무 원목 덩어리(고목)·층별 단면·잎·조명 나무를 잰다.
python -I -X utf8 a3_고목재기.py x0 z0 x1 z1  → a3_고목.npz(원목·잎 마스크, 원점), 화면에 요약"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
OUT = Path(__file__).parent
x0, z0, x1, z1 = (int(a) for a in sys.argv[1:5])
V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
DW = L.lut(lambda i, n: n in ('dark_oak_wood', 'dark_oak_log'))
DL = L.lut(lambda i, n: n == 'dark_oak_leaves')
LOG = L.lut(lambda i, n: n.endswith('_log') or n.endswith('_wood'))
m0 = DW[V]
lab, n = nd.label(m0, structure=np.ones((3, 3, 3)))
sz = nd.sum(m0, lab, range(1, n+1)); k = int(np.argmax(sz))+1
M = lab == k; del lab
yy, zz, xx = np.nonzero(M)
print('고목 원목', int(M.sum()), 'x', xx.min()+X0, xx.max()+X0, 'z', zz.min()+Z0, zz.max()+Z0, 'y', yy.min()-64, yy.max()-64)
print('상자', X0, Z0, V.shape)
# 잎: 고목 원목에서 8칸 안의 짙은 참나무 잎
Lf = DL[V]
near = nd.binary_dilation(M, iterations=6)
LM = Lf & near
ly, lz, lx = np.nonzero(LM)
print('고목 잎(원목 6칸 안)', int(LM.sum()), 'y', ly.min()-64, ly.max()-64)
# 밑동: 가장 아래 20층의 원목 무게중심
low = yy < yy.min()+25
print('밑동 중심', round(xx[low].mean()+X0, 1), round(zz[low].mean()+Z0, 1))
for y in range(yy.min(), yy.max()+1, 8):
    s = M[y]; z_, x_ = np.nonzero(s)
    if len(z_): print(f'Y{y-64}: 원목 {s.sum():5d} 칸, x {x_.min()+X0}-{x_.max()+X0} z {z_.min()+Z0}-{z_.max()+Z0}, 덩어리 {nd.label(s, np.ones((3,3)))[1]}')
np.savez_compressed(OUT/'a3_고목.npz', M=M, LM=LM, origin=np.array([X0, Z0]))
