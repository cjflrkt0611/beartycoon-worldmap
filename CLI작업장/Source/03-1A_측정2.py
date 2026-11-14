"""03-1A 측정 2: 동쪽 해안, 바람 고원 분리, C1 단면, 성채·칼날·길 위치. 읽기 전용(npy만)."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
g = np.load(ED/'03-1A_ground.npy').astype(np.int32); top = np.load(ED/'03-1A_top.npy').astype(np.int32)
fl = np.load(ED/'03-1A_fluid.npy').astype(np.int32); cls = np.load(ED/'03-1A_cls.npy')
sea = np.load(ED/'03-1A_현황_tmp.npz')['sea']
H, W = g.shape
print('== 동쪽 해안 (Z별 마지막 육지 X) ==')
for z in range(300, 2048, 100):
    xs = np.nonzero(~sea[z, 4800:])[0]
    print(f'Z{z}: 동해안 X{4800+xs.max() if len(xs) else -1}')
print('== 고원 분리 (Z1250-2047, X4500-5700, Y>=200, 침식 6) ==')
m = np.zeros_like(sea); m[1250:, 4500:5700] = True
hi = m & (g >= 200)
lab, n = ndi.label(ndi.binary_erosion(hi, iterations=6))
lab = ndi.grey_dilation(lab, size=13) * hi
for i in range(1, n+1):
    mm = lab == i
    if mm.sum() < 3000: continue
    zz, xx = np.nonzero(mm); hv = g[mm]
    print(f'  X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()} 칸{mm.sum()} 중앙{np.median(hv):.0f} p95 {np.percentile(hv,95):.0f} 최고{hv.max()} 중심({xx.mean():.0f},{zz.mean():.0f})')
print('== C1 동서 단면 (Z별, X4700-5600 50간격) ==')
for z in (1150, 1200, 1250, 1300, 1350, 1400, 1450, 1500):
    print(f'Z{z}:', ' '.join(f'{g[z,x]}' for x in range(4700, 5650, 50)))
print('== 남북 단면 X4850-5800 (Z300-1500, 100간격) ==')
for x in range(4850, 5850, 100):
    print(f'X{x}:', ' '.join(f'{g[z,x]}' for z in range(300, 1600, 100)))
print('== 성채 후보: X4300-4650 Z450-750 인공재질·높이차 ==')
sub = (cls[450:750, 4300:4650] == 8) | ((top-g)[450:750, 4300:4650] >= 4) & (cls[450:750, 4300:4650] != 4)
zz, xx = np.nonzero(sub); print(' 칸', len(zz), 'X', 4300+xx.min() if len(xx) else '-', 4300+xx.max() if len(xx) else '-', 'Z', 450+zz.min() if len(zz) else '-', 450+zz.max() if len(zz) else '-')
print(' 성채 부근 지반 Y 분포', np.percentile(g[530:650, 4380:4560], [5, 50, 95]))
print('== dirt_path(cls8, Y<120 아닌 것 포함) 군: X>=4500 ==')
p = (cls == 8); p[:, :4400] = False
lab, n = ndi.label(ndi.binary_dilation(p, iterations=3))
for i in range(1, n+1):
    zz, xx = np.nonzero((lab == i) & p)
    if len(zz) < 30: continue
    print(f'  X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()} 칸{len(zz)} Y{g[zz,xx].min()}–{g[zz,xx].max()}')
print('== 얼음 칼날(top-ground>=15 & 얼음 재질 지반 또는 높은 얼음) ==')
icehi = (cls == 2) & (g >= 120)
lab, n = ndi.label(ndi.binary_dilation(icehi, iterations=4))
for i in range(1, n+1):
    zz, xx = np.nonzero((lab == i) & icehi)
    if len(zz) < 40: continue
    print(f'  X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()} 칸{len(zz)} Y{g[zz,xx].min()}–{g[zz,xx].max()}')
print('== 북부 해안 경사: 해안에서 Y100 도달까지 거리 (X 3400-4900) ==')
coast = np.load(ED/'03-1A_coast.npy')
for x in range(3400, 4900, 50):
    c = coast[x]; col = g[c:c+400, x]; k = np.nonzero(col >= 100)[0]
    print(f'X{x} 해안Z{c} Y100까지 {k[0] if len(k) else ">400"}  Y@+25 {g[c+25,x]} Y@+100 {g[c+100,x]}')
