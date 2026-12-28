"""골짜기 산장 방 안으로 튀어나온 날개 지붕, 걸어 닿는 어두운 칸, 달문 오르기, 2층 방 막힘"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
bx = (3950, 4080, 268, 378, 5, 75); V = rdw(*bx); O = (3950, 5, 268); N = LN(V); so = ~(TT['air'] | TT['fluid'] | TT['plant'])[V]
g = lambda y, z, x: V[y-5, z-268, x-3950]; rs = N.end('_stairs') | N.end('_slab'); above = np.zeros_like(so); above[:-1] = np.cumsum(so[::-1], 0)[::-1][1:] > 0
P_ = [(x, y, z) for y in range(34, 40) for z in range(311, 318) for x in range(4004, 4015) if rs[y-5, z-268, x-3950] and above[y-5, z-268, x-3950]]; L = {}
for x, y, z in P_: L.setdefault((x, y), []).append(z)
print('본채 2층 안쪽 지붕 조각', len(P_), {k: (min(v), max(v), nx(g(k[1], v[0], k[0]))) for k, v in L.items()})
for z in (315, 317): print('z', z, 'x3993~4014 단면'); [print('  y', y, ''.join('s' if rs[y-5, z-268, x-3950] else '#' if so[y-5, z-268, x-3950] else '.' for x in range(3993, 4015))) for y in range(43, 32, -1)]
# 어두운 칸
for t, bx, s in (('산장호수', (3637, 3750, 452, 545, 34, 85), (3693, 53, 455)), ('산장골짜기', (3962, 4065, 280, 366, 8, 66), (4013, 29, 283)), ('늪온실', (1995, 2066, 4499, 4570, -24, 40), (2030, -9, 4502)), ('늪탑', (1437, 1508, 4162, 4234, -22, 58), (1472, 0, 4165))):
    V, A, ch, _, _ = two(t, *bx); O = (bx[0], bx[4], bx[2]); W = np.where(LN(V).isin(['cave_air']), AIR, V); D, S = walk(W, (s[1]-O[1], s[2]-O[2], s[0]-O[0])); LG = light(W); so = ~(TT['air'] | TT['fluid'] | TT['plant'])[W]; ab = np.zeros_like(so); ab[:-3] = np.cumsum(so[::-1], 0)[::-1][3:] > 0; ft = ND.binary_closing((TT['art'][V] & ch).any(0), iterations=2); k = (D >= 0) & ab & ft[None] & (np.arange(len(V))[:, None, None]+O[1] >= s[1]-4); d = k & (LG == 0); q = np.argwhere(d); print(t, '걸어 닿는 덮인 칸', int(k.sum()), '그중 블록 빛 0', len(q), '빛 1~3', int((k & (LG > 0) & (LG < 4)).sum()), [P3(p, O) for p in q[:14]])
# 달문: 물 위에서 올라서는 칸
bx = (1545, 1635, 4630, 4725, -30, 45); V, A, ch, _, _ = two('늪달문', *bx); O = (bx[0], bx[4], bx[2]); N = LN(V); w = N.isin(['water']); surf = w.copy(); surf[:-1] &= TT['air'][V][1:] | N.isin(['lily_pad'])[1:]; ys = np.argwhere(surf)[:, 0]; Y = int(np.median(ys)); print('물 표면 y', Y+O[1]); W = V.copy(); s = None
i, j = 4672-O[2], 1592-O[0]
for y in range(-14-O[1], 0-O[1]):
    if TT['air'][V[y, i, j]] and TT['air'][V[y+1, i, j]] and not TT['air'][V[y-1, i, j]]: s = (y, i, j); break
D, S = walk(W, s); m = D >= 0; print('달문 바닥 걷기 시작', P3(s, O), '칸', int(m.sum()), '높이별', {int(y+O[1]): int(m[y].sum()) for y in range(len(m)) if m[y].sum()}); fl = m[Y+1] & ND.binary_dilation(surf[Y], iterations=1); print('물에서 바로 올라설 칸(물높이와 같은 바닥)', int(fl.sum())); jm = m[Y+2] & ND.binary_dilation(surf[Y]); print('한 칸 높은 자리', int(jm.sum())); sh = np.argwhere(surf[Y]); land = ~w.any(0) & (hmap(V, O) >= Y+O[1]); d = ND.distance_transform_edt(~(land & ~ND.binary_dilation(ch.any(0), iterations=3))); print('가장 가까운 물가까지', round(float(d[ch.any(0)].min()), 1), '칸')
