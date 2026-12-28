"""층 평면을 글자로: 걸어 닿음 o, 설 수 있으나 못 감 x, 막힘 #, 빈칸 ., 물 ~, 문 D, 사다리 H, 등 L, 계단 s, 반블록 -"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
Q = {'골짜기': ((3962, 4065, 280, 366, 8, 66), (4013, 29, 283), [((3994, 4014, 300, 324), (29, 30, 34, 35)), ((4028, 4041, 293, 305), (35, 39, 43, 46))]),
     '호수': ((3637, 3750, 452, 545, 34, 81), (3693, 53, 455), [((3690, 3712, 468, 493), (52, 58)), ((3698, 3710, 516, 532), (49, 50, 51)), ((3724, 3738, 500, 512), (52, 56))]),
     '탑': ((1437, 1508, 4162, 4234, -22, 58), (1472, 0, 4165), [((1460, 1488, 4182, 4210), (1, 14, 27, 28, 30, 35))])}
bx, s0, P_ = Q[sys.argv[1]]; V = rdw(*bx); O = (bx[0], bx[4], bx[2]); N = LN(V); W = np.where(N.isin(['cave_air']), AIR, V); D, S = walk(W, (s0[1]-O[1], s0[2]-O[2], s0[0]-O[0])); so = ~(TT['air'] | TT['fluid'] | TT['plant'])[V]
def g(y, z, x):
    n = N.nm[V[y, z, x]]
    if n.endswith('_door'): return 'D'
    if n == 'ladder': return 'H'
    if 'lantern' in n or 'froglight' in n or n == 'shroomlight': return 'L'
    if n == 'water': return '~'
    if D[y, z, x] >= 0: return 'o'
    if S[y, z, x]: return 'x'
    if n.endswith('_stairs'): return 's'
    if n.endswith('_slab'): return '-'
    if n.endswith(('_trapdoor',)): return 't'
    if n.endswith(('_fence', '_wall', '_pane')): return 'f'
    return '#' if so[y, z, x] else '.'
for (x0, x1, z0, z1), ys in P_:
    for y in ys:
        print(f'y{y} x{x0}~{x1-1}')
        for z in range(z0, z1): print('  ', z, ''.join(g(y-O[1], z-O[2], x-O[0]) for x in range(x0, x1)))
