"""세로 단면. python f_단면.py z|x 고정값 a0 a1 y0 y1 [after|before] — 축 z면 z 고정, x a0..a1"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
ax = sys.argv[1]; c, a0, a1, y0, y1 = map(int, sys.argv[2:7]); w = sys.argv[7] if len(sys.argv) > 7 else 'after'
if ax == 'z': V, (X0, Z0) = read_box(a0, c, a1, c, w)
else: V, (X0, Z0) = read_box(c, a0, c, a1, w)
nm = io.REG.names
def ab(n):
    for a, b in (('stripped_', 's'), ('mossy_', 'm'), ('cobblestone', 'cob'), ('dark_oak', 'DO'), ('_leaves', 'L'), ('_log', 'g'), ('_wood', 'W'), ('grass_block', 'GRS'), ('coarse_dirt', 'cDt'), ('rooted_dirt', 'rDt'), ('dirt_path', 'PTH'), ('short_grass', 'sg'), ('_slab', 'sl'), ('_stairs', 'st')):
        n = n.replace(a, b)
    return '' if n in ('air', 'cave_air') else n[:6]
print(f'{ax}={c}', '     '+''.join(f'{a:>7d}' for a in range(a0, a1+1)))
for y in range(y1, y0-1, -1):
    r = f'y{y:4d}'
    for a in range(a0, a1+1):
        v = V[y+64, c-Z0, a-X0] if ax == 'z' else V[y+64, a-Z0, c-X0]
        r += f'{ab(nm[v]):>7s}'
    print(r)
