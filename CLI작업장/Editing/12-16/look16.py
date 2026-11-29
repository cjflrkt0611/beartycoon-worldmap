import sys, os
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(H), '12-7'))
from lib7 import *
import entrycheck as E
k = sys.argv[1]
B = Schem(os.path.join(SCH, k + '.schem')).blocks()
S = Schem(os.path.join(SCH, k + '.schem'))
xs = [p[0] for p in B]; ys = [p[1] for p in B]; zs = [p[2] for p in B]
print(k, S.name, 'off', S.off, 'x', min(xs), max(xs), 'y', min(ys), max(ys), 'z', min(zs), max(zs))


def ch(s):
    if s is None: return '.'
    n = E.nm(s)
    if n == 'ladder': return 'H'
    if n.endswith('_trapdoor'): return 't'
    if n.endswith('_fence'): return 'f'
    if n.endswith('_slab'): return '_' if 'type=bottom' in s else '^' if 'type=top' in s else '='
    if n.endswith('_stairs'): return 's'
    if n in ('vine', 'moss_carpet'): return ','
    return '#'


for a in sys.argv[2:]:
    ax, v = a[0], int(a[1:])
    print(a)
    if ax == 'y':
        for z in range(min(zs), max(zs) + 1):
            print('%4d ' % z + ''.join(ch(B.get((x, v, z))) for x in range(min(xs), max(xs) + 1)))
    elif ax == 'x':
        for y in range(max(ys), -2, -1):
            print('%4d ' % y + ''.join(ch(B.get((v, y, z))) for z in range(min(zs), max(zs) + 1)))
print([(p, v) for p, v in sorted(B.items()) if 'ladder' in v or 'trapdoor' in v][:6], sum('ladder' in v for v in B.values()), [(p, v) for p, v in sorted(B.items()) if 'trapdoor' in v])
