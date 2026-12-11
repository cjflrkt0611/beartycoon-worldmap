# 석재 바닥 서쪽 갈색 띠(약 2230–2258, 2150–2220)가 무엇인지, 새 구릉이 얼마나 올리는지(읽기만)
import collections
from pathlib import Path
import numpy as np
k = np.load(Path(__file__).parent/'k4_설계.npz'); keys = k['keys']; X0, Z0 = int(k['C_X0']), int(k['C_Z0'])
gB, gA, tB = k['C_gB'], k['C_gA'], k['C_topB']
sl = (slice(2140-Z0, 2225-Z0), slice(2225-X0, 2262-X0))
nm = np.array([q.split('[')[0].split(':')[-1] for q in keys])
T = nm[tB[sl]]; D = (gA-gB)[sl]
print('맨위 재질', collections.Counter(T.ravel()).most_common(8))
brown = np.isin(T, ['dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'dirt_path'])
print('갈색 칸', int(brown.sum()), '그중 올림', int((brown & (D > 0)).sum()), '올림 최대', int(D[brown].max()) if brown.any() else 0)
zz, xx = np.nonzero(brown); print('갈색 범위 x', xx.min()+2225, xx.max()+2225, 'z', zz.min()+2140, zz.max()+2140)
print('갈색 칸 높이(전)', collections.Counter(gB[sl][brown].tolist()).most_common(6), '둘레 잔디 높이', collections.Counter(gB[sl][~brown].tolist()).most_common(6))
for z in range(2150, 2225, 8):
    row = ''.join(('#' if brown[z-2140, x-2225] else '.') + ('' if D[z-2140, x-2225] == 0 else '') for x in range(2225, 2262))
    print(z, row, ' 올림', ''.join(str(min(int(D[z-2140, x-2225]), 9)) for x in range(2225, 2262)))
