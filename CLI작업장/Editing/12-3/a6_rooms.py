"""① 창 없는 방 직접 판독: 방 칸(R)과 그 높이+1 단면, 방 위 천장, 둘레 유리."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import entrycheck as E, check09
import windowplan as W
from schemlib import Build
import a5_slice_fn as F
for k in sys.argv[1:]:
    B = load(k)
    b = Build('c', 1); b.b = B
    ctx = W.Ctx(b)
    rooms = [c for c in W._rooms(b, ctx) if len(c) >= 9]
    bad = check09.no_window_rooms(B)
    print('=====', k, '방', len(rooms), '창 없는 방', [(tuple(c), n) for c, n in bad])
    for c, n in bad:
        comp = [r for r in rooms if tuple(c) in set(map(tuple, r))][0]
        S_ = set(comp); y = comp[0][1]
        xs = [p[0] for p in comp]; zs = [p[2] for p in comp]
        hs = sorted(W._clear_h(B, x, y, z) for (x, _, z) in comp)
        print('  방 바닥 y', y, '칸', n, 'x', min(xs), max(xs), 'z', min(zs), max(zs), '층고 중간', hs[len(hs)//2], '최대', hs[-1])
        for yy in (y, y + 1, y + 2):
            print('   y =', yy)
            for z in range(min(zs) - 4, max(zs) + 5):
                print('   %4d ' % z + ''.join(('r' if (x, y, z) in S_ and F.ch(B.get((x, yy, z))) == '.' else F.ch(B.get((x, yy, z)))) for x in range(min(xs) - 4, max(xs) + 5)))
