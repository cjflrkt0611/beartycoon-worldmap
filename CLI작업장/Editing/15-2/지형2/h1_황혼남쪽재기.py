"""황혼 분화구 남쪽 테(85–115°)를 지금 정본에서 읽어 마루·개울 물 높이·안팎 바닥을 잰다(읽기만) + 눈높이 그림."""
import sys, os, json, numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
HERE = os.path.dirname(os.path.abspath(__file__))
x0, z0, x1, z1 = 2300, 1000, 3300, 2150
V, (OX, OZ) = L.read_box(x0, z0, x1, z1); V = V[:, z0-OZ:z1-OZ+1, x0-OX:x1-OX+1]
nm = io.REG.names
NAT = np.array([n in ('grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud', 'deepslate', 'cobblestone', 'mossy_cobblestone', 'diorite', 'calcite', 'pale_moss_block', 'dirt_path') or n.endswith('_ore') for n in nm])
WATL = np.array([n == 'water' for n in nm]); TRL = np.array([n.endswith(('_leaves', '_log', '_wood')) for n in nm])
G = 383-np.argmax(NAT[V][::-1], 0)-64; W = WATL[V].any(0); WT = np.where(W, 383-np.argmax(WATL[V][::-1], 0)-64, -999); TR = TRL[V].any(0)
np.savez_compressed(os.path.join(HERE, '황혼/남쪽판독.npz'), G=G, W=W, WT=WT, TR=TR, origin=np.array([x0, z0]))
CX, CZ = 2800, 1440; Gs = nd.median_filter(G, 5).astype(float)
res = []
for a in range(80, 121, 2):
    r = np.radians(a); rs = np.arange(330, 560); xs = (CX+rs*np.cos(r)).astype(int)-x0; zs = (CZ+rs*np.sin(r)).astype(int)-z0
    ok = (xs >= 0) & (xs <= x1-x0) & (zs >= 0) & (zs <= z1-z0); h = Gs[zs[ok], xs[ok]]; i = int(np.argmax(h))
    wl = WT[zs[ok], xs[ok]]; ww = wl[wl > -999]
    res.append(dict(각=a, 마루r=int(rs[ok][i]), 마루Y=int(h[i]), 물있음=bool(len(ww)), 물Y=int(ww.max()) if len(ww) else None))
for r_ in res: print(r_)
