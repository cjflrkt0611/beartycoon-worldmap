"""살핌: mis <자리> = 설계도 불일치 칸 / col x z y0 y1 = 열 블록 / box x0 z0 x1 z1 y = 한 층 평면"""
import sys, json, importlib.util, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
a = sys.argv[1:]
def nm(v): return io.REG.keys[v].replace('minecraft:', '')
if a[0] == 'mis':
    spec = importlib.util.spec_from_file_location('inst', WS/'Source/15-0_가운데들설치.py')
    sa = sys.argv[:]; sys.argv = ['x', 'none', '__nothing__']; inst = importlib.util.module_from_spec(spec); spec.loader.exec_module(inst); sys.argv = sa
    R = {r['자리']: r for r in json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))['자리']}[a[1]]
    key = a[1].rsplit('_', 1)[0] if a[1][-1].isdigit() else a[1]
    cells = inst.design(key, R['돌림']); cx, cz, foot = R['x'], R['z'], R['발Y'] + 64
    xs = [c[0] for c in cells]; zs = [c[2] for c in cells]
    V, (X0, Z0) = L.read_box(cx + min(xs), cz + min(zs), cx + max(xs), cz + max(zs))
    c = collections.Counter(); ex = []
    for (dx, dy, dz, n, v) in cells:
        if n in ('air', 'cave_air'): continue
        w = V[foot + dy, cz + dz - Z0, cx + dx - X0]
        if w != v:
            c[(nm(v)[:40], nm(w)[:40])] += 1
            if len(ex) < 12: ex.append((cx + dx, foot + dy - 64, cz + dz, nm(v)[:50], nm(w)[:50]))
    print('설계', sum(1 for x in cells if x[3] not in ('air', 'cave_air')), '불일치', sum(c.values()))
    for k, n in c.most_common(15): print(' ', n, k)
    for e in ex: print(' ', e)
elif a[0] == 'col':
    x, z, y0, y1 = map(int, a[1:5]); V, (X0, Z0) = L.read_box(x, z, x, z)
    for y in range(y1, y0 - 1, -1): print(y, nm(V[y + 64, z - Z0, x - X0]))
elif a[0] == 'box':
    x0, z0, x1, z1, y = map(int, a[1:6]); V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
    leg = {}; rows = []
    for z in range(z0, z1 + 1):
        s = ''
        for x in range(x0, x1 + 1):
            n = nm(V[y + 64, z - Z0, x - X0]).split('[')[0]
            if n not in leg: leg[n] = '.' if n in ('air', 'cave_air') else chr(65 + len(leg)) if len(leg) < 26 else chr(97 + len(leg) - 26)
            s += leg[n]
        rows.append(f'{z} {s}')
    print('x', x0, '..', x1, 'y', y); print('\n'.join(rows)); print(leg)
