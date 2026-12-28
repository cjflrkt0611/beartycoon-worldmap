"""(1036,0,3051) 둘레 층별 글자 지도: L 잎, W 줄기, g 유리, # 땅, 소문자 l = 이번에 지운 잎, x = 앞서 솎인 나무 칸"""
import sys
sys.path.insert(0, '../../26-0')
from 공통 import *
b = (1022, 1062, 3038, 3066, -8, 14); A = C.load_box(Path('../솎기전'), *b); P = C.load_box(WS/'백업/15-1/31-0_뜬것_전/region', *b); V = C.load_box(Path(L.AR), *b); N = io.REG.names; T = C.tables()
def ch(a, p, v):
    n = N[v]
    if n.endswith('_leaves'): return 'L'
    if n.endswith(('_log', '_wood')): return 'W'
    if 'glass' in n or n == 'glowstone': return 'g'
    if not (T['air'][v] or T['plant'][v] or T['fluid'][v]): return '#'
    if N[p].endswith('_leaves'): return 'l'
    return 'x' if T['tree'][a] else '.'
for y in (-3, -2, -1, 0, 1, 2, 4, 6, 9):
    print('y', y, 'x', b[0], '→'); [print(b[2]+z, ''.join(ch(A[y+8, z, x], P[y+8, z, x], V[y+8, z, x]) for x in range(b[1]-b[0]))) for z in range(b[3]-b[2])]
