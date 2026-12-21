"""22-5 독립 검토 5: 케른에서 남겨 둔 20칸이 길 열 위인지 옆인지(읽기만)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
K = io.REG.keys; D = json.load(open(WS/'Editing/22-5/빠진칸.json', encoding='utf8'))
FX = {(e['x'], e['y'], e['z']) for e in json.load(open(WS/'QA/22-5/되돌림.json', encoding='utf8'))}
V, (ox, oz) = L.read_box(2278, 2888, 2312, 2942)
def W(x, y, z): return K[V[y+64, z-oz, x-ox]]
def nm(s): return s.split('[')[0].split(':')[-1]
path = {}
for x in range(2280, 2311):
    for z in range(2890, 2941):
        for y in range(-16, 4):
            if nm(W(x, y, z)) == 'dirt_path': path[(x, z)] = y
left = [e for e in D['40']['다른칸'] if nm(e['지금']) in ('air', 'cave_air') and (e['x'], e['y'], e['z']) not in FX]
for e in left:
    x, y, z = e['x'], e['y'], e['z']; on = (x, z) in path
    near = [path[(x+a, z+b)] for a in (-1, 0, 1) for b in (-1, 0, 1) if (x+a, z+b) in path]
    print((x, y, z), nm(e['설계']), '길 열 위' if on else '길 옆', '길 높이', near[:3], '아래', nm(W(x, y-1, z)), '지금', nm(W(x, y, z)))
