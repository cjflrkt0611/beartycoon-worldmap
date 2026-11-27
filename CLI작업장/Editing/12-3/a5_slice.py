"""① 직접 판독용 단면 찍기: python a5_slice.py key y|x|z 값 [범위...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import entrycheck as E
def ch(s):
    if s is None: return '.'
    n = E.nm(s)
    if n.endswith('glass_pane'):
        c = sum(f'{d}=true' in s for d in E.D4)
        return 'o-LT+'[c] if c < 5 else '+'
    if n.endswith('_stairs'): return 's'
    if n.endswith('_slab'): return '_' if 'type=bottom' in s else '^' if 'type=top' in s else '#'
    if n.endswith('_door'): return 'D'
    if 'lantern' in n: return '*'
    if n.endswith(('bars',)): return 'i'
    if n.endswith(('_wall', '_fence')): return 'w'
    if n == 'ladder': return 'H'
    if n.endswith('_trapdoor'): return 't'
    if n.endswith('leaves'): return 'l'
    if E.passable(s): return ','
    return '#'
key, ax, v = sys.argv[1], sys.argv[2], int(sys.argv[3])
r = list(map(int, sys.argv[4:]))
B = load(key)
xs = [p[0] for p in B]; ys = [p[1] for p in B]; zs = [p[2] for p in B]
print(key, 'x', min(xs), max(xs), 'y', min(ys), max(ys), 'z', min(zs), max(zs), '  기호 o-LT+ = 유리판 저장 연결 수 0·1·2·3·4, #꽉찬 s계단 _^반블록 D문 *등 i철창 w담 H사다리')
if ax == 'y':
    x0, x1, z0, z1 = r if r else (min(xs), max(xs), min(zs), max(zs))
    for z in range(z0, z1 + 1):
        print('%4d ' % z + ''.join(ch(B.get((x, v, z))) for x in range(x0, x1 + 1)))
elif ax == 'x':
    z0, z1, y0, y1 = r if r else (min(zs), max(zs), min(ys), max(ys))
    for y in range(y1, y0 - 1, -1):
        print('%4d ' % y + ''.join(ch(B.get((v, y, z))) for z in range(z0, z1 + 1)))
else:
    x0, x1, y0, y1 = r if r else (min(xs), max(xs), min(ys), max(ys))
    for y in range(y1, y0 - 1, -1):
        print('%4d ' % y + ''.join(ch(B.get((x, y, v))) for x in range(x0, x1 + 1)))
