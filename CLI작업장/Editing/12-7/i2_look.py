"""12-7 조사 2: 단면 글자 그림(light 구멍 보정)과 전 그림."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib7 import *
import entrycheck as E
orig, passable = fix_light()
import render09


def ch(s):
    if s is None: return '.'
    n = E.nm(s)
    if n.endswith('glass_pane'): return 'o-LT+'[sum(f'{d}=true' in s for d in E.D4)]
    if n == 'glass' or n.endswith('_glass'): return 'G'
    if n.endswith('_stairs'): return 's'
    if n.endswith('_slab'): return '_' if 'type=bottom' in s else '^' if 'type=top' in s else '#'
    if n.endswith('_door'): return 'D'
    if 'lantern' in n: return '*'
    if n.endswith('bars'): return 'i'
    if n.endswith(('_wall', '_fence')): return 'w'
    if n == 'ladder': return 'H'
    if n.endswith('_trapdoor'): return 't'
    if passable(s): return ','
    return '#'


def sl(B, ax, v, a0, a1, b0, b1):
    if ax == 'y':
        print('   y=%d  x %d..%d' % (v, a0, a1))
        for z in range(b0, b1 + 1):
            print('   %4d ' % z + ''.join(ch(B.get((x, v, z))) for x in range(a0, a1 + 1)))
    elif ax == 'x':
        print('   x=%d  z %d..%d (위가 높은 y)' % (v, a0, a1))
        for y in range(b1, b0 - 1, -1):
            print('   %4d ' % y + ''.join(ch(B.get((v, y, z))) for z in range(a0, a1 + 1)))
    else:
        print('   z=%d  x %d..%d (위가 높은 y)' % (v, a0, a1))
        for y in range(b1, b0 - 1, -1):
            print('   %4d ' % y + ''.join(ch(B.get((x, y, v))) for x in range(a0, a1 + 1)))


os.makedirs(os.path.join(HERE, 'before'), exist_ok=True)
J = {'bt_des3_d6_alchemy': [('y', 16, -11, 3, -19, 1), ('y', 12, -11, 3, -19, 1), ('x', -8, -19, 1, 9, 20), ('x', 0, -19, 1, 9, 20), ('z', -9, -11, 10, 9, 22)],
     'bt_sp3_p4_shop_tea': [('y', 1, -16, 17, -9, -3), ('y', 2, -16, 17, -9, -3)],
     'bt_sp3_p21_arcade': [('x', -17, -35, 3, 0, 12), ('x', -18, -35, 3, 0, 12), ('x', -16, -35, 3, 0, 12), ('y', 6, -18, 18, -35, 3)],
     'bt_sp3_p5_lighthouse': [('y', 37, -6, 6, -15, -5), ('y', 39, -6, 6, -15, -5), ('y', 1, 9, 16, -4, 2)],
     'bt_sp3_p13_alchemy': [('y', 12, -14, -1, -16, -4), ('y', 13, -14, -1, -16, -4), ('y', 15, -14, -1, -16, -4)],
     'bt_sp3_p2_trade': [('z', -7, -14, 9, -1, 3), ('y', 0, -14, 9, -9, -5)],
     'bt_des3_d15_shrine': [('y', 10, -6, 6, -14, -2)], 'bt_des3_d8_house_dome': [('y', 8, -6, 6, -17, -5)],
     'bt_lob10_s4_guild_o': [('y', 14, -18, -5, -33, -21), ('y', 15, -18, -5, -33, -21), ('x', -15, -33, -21, 9, 18)],
     'bt_elf_e2_stump_big': [('y', 1, -9, 9, -15, 1), ('y', 2, -9, 9, -15, 1)]}
only = set(sys.argv[1:])
for k, js in J.items():
    if only and k not in only:
        continue
    B = Schem(src_path(k)).blocks()
    print('=====', k)
    for j in js:
        sl(B, *j)
    render09.elev_sheet(B, os.path.join(HERE, 'before', k + '.png'), k)
