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
