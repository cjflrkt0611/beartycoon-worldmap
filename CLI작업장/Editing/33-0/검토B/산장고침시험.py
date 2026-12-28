"""골짜기 산장 고침안을 메모리에서만 넣어 보고 걷기·반칸 틈·뜬 칸을 다시 잼"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *; from collections import deque
from 그림도구 import half
bx = (3950, 4075, 268, 378, 5, 75); V = rdw(*bx); O = (3950, 5, 268); W = V.copy(); ix = lambda x, y, z: (y-5, z-268, x-3950)
pl = io.REG.get('dark_oak_planks')
rm = [(x, y, z) for x, y in ((4005, 34), (4006, 35), (4008, 37), (4011, 37)) for z in range(314, 318)]+[(x, 38, z) for x in (4009, 4010) for z in (314, 315, 316)]+[(x, 39, z) for x in (4009, 4010) for z in (314, 315)]
fill = [(4005, 34, 318), (4006, 35, 318), (4007, 36, 318), (4008, 37, 318), (4009, 39, 316), (4010, 39, 316), (4009, 38, 317), (4010, 38, 317), (4011, 37, 318), (4012, 36, 318)]
door = [(4009, 35, 318), (4010, 35, 318)]
print('걷을 칸', len(rm), cnt([nx(V[ix(*p)]) for p in rm]), '막을 칸', len(fill), cnt([nx(V[ix(*p)]) for p in fill]), '통로', [nx(V[ix(*p)]) for p in door])
for p in rm+door: W[ix(*p)] = AIR
for p in fill: W[ix(*p)] = pl
f, _ = floats(W); f0, _ = floats(V); print('새 뜬 칸', int((f & ~f0).sum())); f, _ = floats(W, 6); f0, _ = floats(V, 6); print('면으로 안 붙은 칸 전/후', int(f0.sum()), int(f.sum()))
for n, U in (('지금', V), ('고친 뒤', W)):
    D, S = walk(np.where(LN(U).isin(['cave_air']), AIR, U), (29-5, 283-268, 4013-3950)); print(n, '2층 본채 닿음', int((D[29, 310-268:318-268, 3994-3950:4013-3950] >= 0).sum()), '날개 방', int((D[29, 319-268:325-268, 4007-3950:4013-3950] >= 0).sum()))
    G = half(U).copy(); N = LN(U); s = N.end('_door') | N.end('_pane') | N.isin(['glass', 'white_stained_glass']) | N.end('_trapdoor'); G |= np.repeat(np.repeat(np.repeat(s, 2, 0), 2, 1), 2, 2); l, k = ND.label(~G); sky = np.unique(l[-1]); print('   반칸 격자로 방이 하늘과 이어짐', bool(l[2*(34-5)+1, 2*(313-268), 2*(4000-3950)] in sky))
