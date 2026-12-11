"""16-0 검토2보정 공용(읽기만): 상자 읽기, 블록 분류."""
import sys, json
from pathlib import Path
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing'/'12-2'))
import numpy as np
import b94_lib as L, b31_io as io
from c12 import kind_of, is_tree, is_art
HERE = Path(__file__).parent
def key(i): return io.REG.keys[int(i)]
def name(i): return io.REG.names[int(i)]
_c = {}
def tab(nm, f):
    t = _c.get(nm)
    if t is None or len(t) < len(io.REG.names):
        t = np.array([bool(f(n)) for n in io.REG.names]); _c[nm] = t
    return t
def AIR(): return tab('air', lambda n: n.endswith('air'))
def WATER(): return tab('water', lambda n: n in ('water', 'bubble_column'))
def FLUID(): return tab('fluid', lambda n: n in ('water', 'lava', 'bubble_column'))
def SOLID(): return tab('solid', lambda n: kind_of(n) == 3 and not is_tree(n) and not is_art(n) and n not in ('snow', 'water', 'lava'))
def TREE(): return tab('tree', is_tree)
def ART(): return tab('art', is_art)
def PLANT(): return tab('plant', lambda n: kind_of(n) == 1)
def WLOG(): return tab('wlog', lambda n: False)
def read(x0, z0, x1, z1, base=None): return L.read_box(x0, z0, x1, z1, base=base)
def ground(V, solid=None):
    """열마다 맨 위 지반(SOLID) y(세계). 없으면 -65"""
    s = (solid if solid is not None else SOLID())[V]
    t = 383-np.argmax(s[::-1], axis=0); t[~s.any(0)] = -1
    return t-64
def statestr(i):
    """parse_state 가 읽는 문자열: 이름[k=v,...]"""
    return io.REG.keys[int(i)]
