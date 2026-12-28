"""맵 전체: 바로 아래가 공기인 풀·낙엽·눈·꽃(물풀·매다는 것 빼고), 걸 데 없는 매단 이끼·등 세기(읽기만). <몫> <나눔>. 몫 0이면 흙기둥 자리의 솎기 전 줄기도 잼"""
import sys, collections
sys.path.insert(0, '../../26-0')
from 공통 import *
AR = Path(L.AR); a, b = int(sys.argv[1]), int(sys.argv[2]); R = [(x, z) for x in range(12) for z in range(12) if (AR/f'r.{x}.{z}.mca').exists()]
if a == 0:
    for x, y, z in ((1125, -3, 2739), (1132, -4, 2742), (1155, -8, 2914), (1132, -8, 2822), (980, -6, 3002), (967, -5, 2900), (1083, -4, 2862)):
        o = []
        for D in (Path('../솎기전'), AR): V = C.load_box(D, x-4, x+5, z-4, z+5, y-2, y+8); N = np.array(io.REG.names); o.append(int(np.isin(V, np.flatnonzero([k.endswith(('_log', '_wood')) for k in N])).sum()))
        print('흙기둥', (x, y, z), '둘레 줄기 칸 솎기 전', o[0], '지금', o[1])
tot = collections.Counter(); ex = collections.defaultdict(list)
for rx, rz in R[a::b]:
    V = C.load_box(AR, rx*512, rx*512+512, rz*512, rz*512+512, -64, 319); T = C.tables(); N = np.array(io.REG.names+['?']); n = len(N); g = lambda k: np.resize(T[k], n)
    air = g('air'); p = g('plant') & ~np.isin(N, ['vine', 'glow_lichen', 'pale_hanging_moss', 'hanging_roots', 'cobweb', 'spore_blossom', 'cave_vines', 'cave_vines_plant', 'weeping_vines', 'weeping_vines_plant', 'light', 'tripwire', 'fire', 'soul_fire', 'mangrove_roots', 'resin_clump', 'lily_pad']) & ~np.array([k.endswith(('_fan',)) for k in N]); p[-1] = 0
    q = p[V]; q[1:] &= air[V[:-1]]; q[0] = 0; h = np.isin(N, ['pale_hanging_moss', 'hanging_roots', 'spore_blossom'])[V]; h[:-1] &= air[V[1:]]; ln = np.isin(N, ['lantern', 'soul_lantern'])[V]
    for nm, m in (('풀', q), ('매단 것', h)):
        for y, z, x in np.argwhere(m): k = (nm, str(N[V[y, z, x]])); tot[k] += 1; len(ex[k]) < 4 and ex[k].append((int(x+rx*512), int(y-64), int(z+rz*512)))
    for y, z, x in np.argwhere(ln):
        up = io.REG.props[V[y, z, x]].get('hanging') == 'true'; w = V[y+1 if up else y-1, z, x]
        if air[w] or g('plant')[w]: k = ('등', '매단' if up else '놓인'); tot[k] += 1; len(ex[k]) < 4 and ex[k].append((int(x+rx*512), int(y-64), int(z+rz*512)))
print(dict(tot), dict(ex))
