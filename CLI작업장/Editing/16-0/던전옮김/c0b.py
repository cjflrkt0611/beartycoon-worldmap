import sys, json; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
def sec(V, o, fix, vals, a0, a1, y0, y1, ax, C):
    leg = {}; S = '.#abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    for v in vals:
        print(f'--- {ax}={v}  ({a0}..{a1}) 대문자 표시 [*]=json 칸')
        for y in range(y1, y0-1, -1):
            r = ''
            for a in range(a0, a1+1):
                x, z = (a, v) if ax == 'z' else (v, a); n = N[V[y+64, z-o[1], x-o[0]]]
                r += (' ' if n in ('air', 'cave_air') else leg.setdefault(n, S[(len(leg)+1) % len(S)])) + ('*' if (x, y, z) in C else ' ')
            print(f'{y:3d} {r}')
    print(leg)
C = {(c['x'], c['y'], c['z']) for c in json.load(open(E0/'소재다시/영묘던전_칸.json', encoding='utf8'))['칸']}
V, o = box(L.AR, 2100, 2680, 2212, 2764); sec(V, o, 0, (2722, 2720, 2727), 2128, 2150, 56, 76, 'z', C); sec(V, o, 0, (2134, 2136), 2716, 2730, 56, 76, 'x', C)
C = {(c['x'], c['y'], c['z']) for c in json.load(open(E0/'던전2/던전2_칸.json', encoding='utf8'))['칸']}
V, o = box(L.AR, 4700, 3070, 4776, 3160); sec(V, o, 0, (4742, 4740, 4746), 3110, 3152, 50, 72, 'x', C); sec(V, o, 0, (3145, 3146, 3141), 4732, 4752, 50, 72, 'z', C)
