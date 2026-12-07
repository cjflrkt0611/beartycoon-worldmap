"""길 열끼리 이웃 높이차 ≥2(반블록 0.5 반영) 세기. python g_노면차.py 이름 x0 z0 x1 z1 [before|after]"""
import sys, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
import scan151 as S
name = sys.argv[1]; x0, z0, x1, z1 = map(int, sys.argv[2:6]); w = sys.argv[6] if len(sys.argv) > 6 else 'after'
V, (X0, Z0) = read_box(x0, z0, x1, z1, w); T = S.tables(); nm = io.REG.names; pr = io.REG.props
PATHM = ('dirt_path', 'coarse_dirt', 'rooted_dirt', 'gravel', 'dirt', 'mud', 'packed_mud', 'cobblestone', 'mossy_cobblestone', 'sandstone', 'smooth_sandstone', 'cut_sandstone', 'terracotta', 'sand', 'red_sand', 'podzol', 'moss_block', 'stone_bricks', 'mossy_stone_bricks')
ispath = np.array([(n in PATHM) or n.endswith('_slab') or n.endswith('_stairs') for n in nm])
solid = T['ground'][V] & ~T['snow'][V]
isslab = np.array([n.endswith('_slab') and pr[i].get('type') == 'bottom' for i, n in enumerate(nm)])
hg = np.where(solid.any(0), 383-np.argmax(solid[::-1], 0), 0); top = np.take_along_axis(V, hg[None], 0)[0]
H = hg+1-np.where(isslab[top], 0.5, 0)-64
sl = (slice(z0-Z0, z1-Z0+1), slice(x0-X0, x1-X0+1))
pm = ispath[top][sl]; Hs = H[sl]; tp = top[sl]
res = []
for ax in (0, 1):
    d = np.diff(Hs, axis=ax)
    both = (pm[:-1] & pm[1:]) if ax == 0 else (pm[:, :-1] & pm[:, 1:])
    for z, x in zip(*np.nonzero(both & (np.abs(d) >= 2))):
        z2, x2 = (z+1, x) if ax == 0 else (z, x+1)
        res.append([int(x+x0), float(Hs[z, x]), int(z+z0), nm[tp[z, x]], int(x2+x0), float(Hs[z2, x2]), int(z2+z0), nm[tp[z2, x2]], float(d[z, x])])
pairs = int(((pm[:-1] & pm[1:]).sum())+((pm[:, :-1] & pm[:, 1:]).sum()))
out = dict(이름=name, 판=w, 길열=int(pm.sum()), 이웃쌍=pairs, 차2이상=len(res), 목록=res[:60])
json.dump(out, open(ED/f'재검토/g_노면차_{name}_{w}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(name, w, '길열', int(pm.sum()), '이웃쌍', pairs, '차≥2', len(res))
for r in res[:30]: print(r)
