"""22-6 독립검토 2: 분수 층별 지도(지금/백업)"""
import sys
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
base = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != 'now' else None
if base: base = WS/base
V, (ox, oz) = L.read_box(3105, 3207, 3129, 3231, base=base); K = io.REG.keys
def ch(s):
    n = s.split('[')[0][10:]
    if n == 'water':
        lv = s.split('level=')[1][0]; return 'W' if lv == '0' else ('|' if lv == '8' else lv)
    if n.endswith('air'): return '.'
    m = {'stone_bricks':'s','mossy_stone_bricks':'m','cracked_stone_bricks':'c','chiseled_stone_bricks':'C'}
    if n in m: return m[n]
    if 'slab' in n: return '_'
    if 'stairs' in n: return '^'
    if 'wall' in n: return '#'
    if 'leaves' in n: return '*'
    if 'lantern' in n: return 'L'
    return n[0].upper()
leg = {}
for y in range(int(sys.argv[2]) if len(sys.argv)>2 else 86, 96):
    print('y', y, '   x3106..3128 →, 줄=z')
    for z in range(3208, 3231):
        row = ''
        for x in range(3106, 3129):
            s = K[V[y+64, z-oz, x-ox]]; c = ch(s); row += c
            if c.isupper() and c not in 'WLC': leg[c] = s.split('[')[0][10:]
        print(f'{z} {row}')
print(leg)
