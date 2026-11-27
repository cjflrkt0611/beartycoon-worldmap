"""세로 단면: sl.py <bk|wd> z x1 x2 y1 y2  (동서 단면) / 'x' 붙이면 남북 단면: sl.py wd x X z1 z2 y1 y2"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
W = World(BK if sys.argv[1] == 'bk' else WD)
ab = {}
def sym(k):
    b = k.split('[')[0].replace('minecraft:', '')
    if b == 'air': return '.'
    if b not in ab: ab[b] = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'[len(ab) % 62]
    return ab[b]
if sys.argv[2] == 'x':
    X, a, b, y1, y2 = map(int, sys.argv[3:8]); V = W.box(X, y1, a, X, y2, b)[:, :, 0]; print('남북 단면 x=', X, 'z', a, '..', b)
else:
    Z, a, b, y1, y2 = map(int, sys.argv[2:7]); V = W.box(a, y1, Z, b, y2, Z)[:, 0, :]; print('동서 단면 z=', Z, 'x', a, '..', b)
for y in range(y2, y1 - 1, -1): print(f'{y:4d} ' + ''.join(sym(io.REG.keys[v]) for v in V[y - y1]))
print({v: k for k, v in ab.items()})
