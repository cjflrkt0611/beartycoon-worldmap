import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
d = read_box('M10', 100, 0, 2050, 2400); x0, z0 = 100, 0
B = d['biome'][::4, ::4]; bn = [str(s) for s in d['biomes']]; print(B.shape, bn)
u, c = np.unique(B, return_counts=True); print({bn[i] if i >= 0 else '없음': int(n) for i, n in zip(u, c)})
P = B == bn.index('pale_garden'); lab, k = nd.label(P); sz = np.bincount(lab.ravel()); sz[0] = 0; big = lab == sz.argmax(); print('pale 덩어리', k, '가장 큰', int(sz.max()), '전체', int(P.sum()))
filled = nd.binary_fill_holes(big); zz, xx = np.nonzero(filled); cz, cx = zz.mean(), xx.mean(); print('중심(블록)', cx*4+x0, cz*4+z0, '넓이 칸', int(filled.sum()))
per = (filled & ~nd.binary_erosion(filled)).sum(); print('원형도 4πA/P²(8이웃 근사)', 4*np.pi*filled.sum()/per**2)
R = []
for a in np.radians(np.arange(0, 360, 2)):
    rr = np.arange(0, 330, 0.5); xs = np.clip((cx+rr*np.cos(a)).astype(int), 0, B.shape[1]-1); zs = np.clip((cz+rr*np.sin(a)).astype(int), 0, B.shape[0]-1)
    v = filled[zs, xs]; R.append(rr[np.nonzero(v)[0].max()]*4)
R = np.array(R); print('바깥 반지름 평균', R.mean(), '변동', R.std()/R.mean(), 'min/max', R.min(), R.max())
print('각도별(30°)', [int(v) for v in R[::15]])
# 둘레 바이옴
ring = nd.binary_dilation(filled, iterations=12) & ~filled; u, c = np.unique(B[ring], return_counts=True); print('둘레 48칸 바이옴', {bn[i]: int(n) for i, n in zip(u, c)})
# 높이별 바이옴(세로로 다른가): 생략. 색 지도
pal = {'pale_garden': (150, 150, 140), 'windswept_hills': (120, 160, 200), 'ocean': (40, 60, 160), 'forest': (60, 170, 60), 'dark_forest': (20, 90, 30), 'taiga': (60, 120, 110), 'plains': (150, 210, 90)}
im = np.zeros(B.shape+(3,), np.uint8)
for i, n in enumerate(bn): im[B == i] = pal.get(n, (200, 80, 200))
Image.fromarray(im).resize((B.shape[1]*2, B.shape[0]*2), Image.NEAREST).save(ED/'dbg_M10_biome.png')
G = d['ground']; print('pale 안 지면 높이 분위', np.percentile(G[d['biome'] == bn.index('pale_garden')], [1, 50, 99]), 'windswept 높이', np.percentile(G[d['biome'] == bn.index('windswept_hills')], [1, 50, 99]))
