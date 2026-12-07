"""물밑 바닥(맨 위 단단한 땅, 물 무시) 재질을 줄(z)마다 세기. python h_바닥줄.py x0 z0 x1 z1"""
import sys, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
import scan151 as S
x0, z0, x1, z1 = map(int, sys.argv[1:5])
for w in ('before', 'after'):
    V, (X0, Z0) = read_box(x0, z0, x1, z1, w); T = S.tables(); nm = io.REG.names
    g = T['ground'][V] & ~T['art'][V]
    h = np.where(g.any(0), 383-np.argmax(g[::-1], 0), 0); top = np.take_along_axis(V, h[None], 0)[0]
    fl = T['fluid'][V]; wd = fl.sum(0)
    print('====', w)
    for z in range(z0, z1+1):
        row = top[z-Z0, x0-X0:x1-X0+1]; hh = h[z-Z0, x0-X0:x1-X0+1]-64; ww = wd[z-Z0, x0-X0:x1-X0+1]
        c = collections.Counter(nm[b] for b in row)
        s = ''.join({'grass_block': 'G', 'sand': 's', 'gravel': 'g', 'dirt': 'd', 'coarse_dirt': 'c', 'stone': 'S', 'clay': 'C', 'mud': 'm', 'terracotta': 't', 'sandstone': 'T'}.get(nm[b], '?') for b in row)
        print(z, f'y{hh.min()}-{hh.max()} 물깊이{ww.min()}-{ww.max()}', s, dict(c.most_common(4)))
