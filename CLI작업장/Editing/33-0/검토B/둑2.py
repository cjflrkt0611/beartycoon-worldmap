"""둑 최소 고침안(물길 가장자리 한 칸을 둑으로) 확인 + 그림"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
bx = (5060, 5260, 2290, 2450, -40, 170); V, A, ch, I, aa = two('바람벽', *bx); O = (bx[0], bx[4], bx[2])
G, D_ = io.REG.get('grass_block', snowy='false'), io.REG.get('dirt')
F = [((5145, 131, 2351), G), ((5144, 131, 2352), G), ((5144, 130, 2352), D_), ((5144, 131, 2353), G), ((5143, 131, 2354), G), ((5142, 131, 2355), G), ((5142, 131, 2356), G), ((5133, 131, 2380), D_)]
W = V.copy()
for (x, y, z), k in F: print((x, y, z), '지금', nx(V[y-O[1], z-O[2], x-O[0]]), '→', nx(k), '| 밑', nx(V[y-1-O[1], z-O[2], x-O[0]])); W[y-O[1], z-O[2], x-O[0]] = k
def leak(U):
    s = LN(U) == 'water'; op = TT['air'][U] | TT['plant'][U]; r = np.zeros_like(s); r[:, 1:] |= s[:, :-1]; r[:, :-1] |= s[:, 1:]; r[:, :, 1:] |= s[:, :, :-1]; r[:, :, :-1] |= s[:, :, 1:]; r[:-1] |= s[1:]; r &= op; r[:125-O[1]] = 0; return [P3(p, O) for p in np.argwhere(r)]
print('고치기 전 새는 칸', len(leak(V)), leak(V)[:12]); print('고친 뒤', len(leak(W)), leak(W)[:12])
f, _ = floats(W); print('뜬 칸', int(f.sum()-floats(V)[0].sum()))
h = hmap(V, O); print('둑 바깥 벼랑: x별 땅 높이(z=2352)', {x: int(h[2352-O[2], x-O[0]]) for x in range(5143, 5156)})
eyes(V, O, [('물길 둑 뚫린 곳 (바깥에서)', (5172, 128, 2372), (5144, 130, 2353), 50), ('물길 둑 뚫린 곳 (위에서)', (5150, 146, 2366), (5143, 130, 2352), 70)], '_검토B_둑.png')
