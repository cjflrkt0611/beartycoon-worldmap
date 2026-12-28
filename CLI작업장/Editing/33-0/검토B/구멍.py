"""방 안 빈칸에서 문·유리를 막고도 바깥 하늘로 새는 길(칸 단위)과 새는 칸, 반블록 틈"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *; from collections import deque
R = [('산장골짜기', (3950, 4075, 268, 378, 5, 75), [('1층', (4000, 29, 313)), ('2층', (4000, 34, 313)), ('날개 2층', (4009, 34, 322)), ('날개 1층', (4009, 30, 319))]), ('산장호수', (3640, 3750, 440, 545, 35, 90), [('1층', (3700, 52, 480)), ('다락', (3700, 58, 480)), ('창고', (3730, 52, 505))]), ('늪탑', (1437, 1508, 4162, 4234, -22, 65), [('1층', (1472, 1, 4192)), ('2층', (1475, 14, 4198)), ('3층', (1476, 27, 4199))])]
for t, bx, L in R:
    V = rdw(*bx); O = (bx[0], bx[4], bx[2]); N = LN(V); ai = (TT['air'] | TT['plant'])[V] | N.isin(['ladder', 'lantern', 'iron_chain', 'campfire']) | N.end('_carpet') | N.end('_bed') | N.end('_trapdoor') & False
    for n, p in L:
        s = (p[1]-O[1], p[2]-O[2], p[0]-O[0]);
        if not ai[s]: print(t, n, p, '시작 칸이 막힘', N.nm[V[s]]); continue
        par = {s: None}; q = deque([s]); end = None; top = np.cumsum((~ai)[::-1], 0)[::-1]
        while q:
            u = q.popleft()
            if top[u] == 0 and u[0] < V.shape[0]: end = u; break
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                w = (u[0]+d[0], u[1]+d[1], u[2]+d[2])
                if all(0 <= w[k] < V.shape[k] for k in range(3)) and ai[w] and w not in par: par[w] = u; q.append(w)
        if end is None: print(t, n, '밀폐됨(칸 단위) 방 칸', len(par)); continue
        pth = [end]
        while par[pth[-1]] is not None: pth.append(par[pth[-1]])
        print(t, n, '바깥으로 이어짐, 길', [P3(u, O) for u in pth[::-1]][-9:], '방 칸', len(par))
