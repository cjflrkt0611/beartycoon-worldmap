"""고원 물길 둑이 뚫린 곳: 전/후 블록, 물이 흐를 길 흉내, 막을 칸"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
from collections import deque
bx = (5100, 5230, 2310, 2440, -40, 170); V, A, ch, I, aa = two('바람벽', *bx); O = (bx[0], bx[4], bx[2])
nm = lambda W, x, y, z: nx(W[y-O[1], z-O[2], x-O[0]]); lv = lambda W, x, y, z: io.REG.props[W[y-O[1], z-O[2], x-O[0]]].get('level', '')
L = [(5145, 130, 2352), (5146, 131, 2351), (5145, 131, 2352), (5145, 131, 2353), (5144, 131, 2354), (5143, 131, 2355), (5142, 131, 2356), (5133, 131, 2380)]
print('지금 뚫린 8칸이 아직 그대로인지·전 블록·이웃')
for x, y, z in L:
    print((x, y, z), '지금', nm(V, x, y, z), '전', nm(A, x, y, z), '밑', nm(V, x, y-1, z), '전 밑', nm(A, x, y-1, z), '물 이웃', [(d, lv(V, x+a, y, z+b)) for d, a, b in (('동', 1, 0), ('서', -1, 0), ('남', 0, 1), ('북', 0, -1)) if nm(V, x+a, y, z+b) == 'water'])
# 물 흉내: 근원 옆 빈칸에서 시작, 밑이 비면 떨어지고 바닥에서 7칸까지 옆으로
air = TT['air'][V] | TT['plant'][V]; w = np.zeros(V.shape, np.int8); q = deque()
for x, y, z in L[:7]: q.append((y-O[1], z-O[2], x-O[0], 7))
n = 0
while q:
    y, z, x, s = q.popleft()
    if not (0 < y < V.shape[0] and 0 <= z < V.shape[1] and 0 <= x < V.shape[2]) or not air[y, z, x] or w[y, z, x] >= s: continue
    w[y, z, x] = s; n += 1
    if air[y-1, z, x]: q.append((y-1, z, x, 8)); continue
    if s > 1:
        t = 7 if s == 8 else s-1
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): q.append((y, z+a, x+b, t))
p = np.argwhere(w > 0); print('흘러 젖을 칸(어림)', len(p), '범위', P3(p.min(0), O), P3(p.max(0), O)); low = p[p[:, 0] < p[:, 0].min()+3]; print('맨 아래 닿는 자리', [P3(t, O) for t in low[:5]], '열', len({tuple(t[1:]) for t in p}))
# 막을 칸: 물(근원)에서 3칸 안, 전에는 바위였는데 지금 빈 칸, y 126~132 + 그 밑이 비면 밑까지
so = lambda W: ~(TT['air'] | TT['fluid'] | TT['plant'])[W]; src = (LN(V) == 'water'); d = ND.distance_transform_cdt(~src.any(0), 'chessboard') if 0 else None
near = ND.binary_dilation(src, np.ones((1, 5, 5))); cut = so(A) & ~so(V)
z0, x0 = 2347-O[2], 5139-O[0]; box = np.zeros(V.shape, bool); box[126-O[1]:133-O[1], z0:z0+13, x0:x0+12] = 1; fix = cut & near & box
for _ in range(8):
    dn = np.zeros_like(fix); dn[:-1] = fix[1:]; dn &= cut & box; fix |= dn
q = np.argwhere(fix); print('막을 칸', len(q)); [print('  ', P3(t, O), nx(A[tuple(t)])) for t in q]
for y in range(127, 134):
    print('y', y, 'x5139~5153 (z 2347~2359) 지금 | 전');
    ch_ = lambda W, x, z: {'air': '.', 'water': '~'}.get(nm(W, x, y, z), '"' if TT['plant'][W[y-O[1], z-O[2], x-O[0]]] else '#')
    for z in range(2347, 2360): print('   ', z, ''.join(ch_(V, x, z) for x in range(5139, 5154)), '|', ''.join(ch_(A, x, z) for x in range(5139, 5154)))
W = V.copy(); W[fix] = A[fix]; op = TT['air'][W] | TT['plant'][W]; s = np.zeros_like(op); s[:, 1:] |= src[:, :-1]; s[:, :-1] |= src[:, 1:]; s[:, :, 1:] |= src[:, :, :-1]; s[:, :, :-1] |= src[:, :, 1:]; s[:-1] |= src[1:]; r = np.argwhere(s & op & box); print('막은 뒤 남는 새는 칸', [P3(t, O) for t in r])
u = np.argwhere(fix); print('막은 칸 중 밑이 빈 것', [P3(t, O) for t in u if op[t[0]-1, t[1], t[2]]][:12])
