"""① 유리판 지적 직접 판독: 지적된 판마다 저장 속성·옆 칸 블록을 모아 무늬별로 센다."""
import sys, os, json
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import entrycheck as E
KEYS = sys.argv[1:]
nm = E.nm
def cat(s):
    if s is None: return '빈칸'
    n = nm(s)
    if n.endswith('glass_pane'): return '판'
    if n == 'iron_bars': return '철창'
    if n.endswith('_wall'): return '담'
    if n.endswith('_stairs'): return '계단'
    if n.endswith('_slab'): return '반블록' if 'double' not in s else '겹반블록'
    if n.endswith('leaves'): return '잎'
    if n.endswith(('_fence','_trapdoor','_door','lantern','chain','_rod','ladder','torch','_carpet','_button','_sign','candle')): return '얇은것:' + n
    return '꽉찬'
res = {}
for k in KEYS:
    B = load(k)
    wi = E.window_issues(B)
    by = {}
    for p, kind, d in wi:
        by.setdefault(p, []).append((kind, d))
    pat = Counter(); ex = {}
    npane = sum(1 for s in B.values() if nm(s).endswith('glass_pane'))
    for p, ks in by.items():
        x, y, z = p; s = B[p]
        nb = {d: cat(B.get((x + dx, y, z + dz))) for d, (dx, dz) in E.D4.items()}
        st_ = ''.join(d[0] if f'{d}=true' in s else '-' for d in ('north', 'east', 'south', 'west'))
        up = cat(B.get((x, y + 1, z))); dn = cat(B.get((x, y - 1, z)))
        kk = '+'.join(sorted(a for a, _ in ks))
        key = (kk, 'N:%s E:%s S:%s W:%s' % (nb['north'], nb['east'], nb['south'], nb['west']), '저장=' + st_, '위:%s 아래:%s' % (up, dn))
        pat[key] += 1; ex.setdefault(key, (p, [d for _, d in ks]))
    print('=====', k, '유리판 전체', npane, '지적 칸', len(by))
    for key, c in pat.most_common(14):
        print(' ', c, key, '예', ex[key][0], ex[key][1][-1][:40])
