"""배치 후 세계(목록 얹음)를 건물마다 잘라 설계도 그림 방식(schemlib.render)으로. 세계 읽기만."""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; ROOT = WS.parent
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(ROOT/'review/claude/07-2_마을건축'))
import numpy as np, b94_lib as L, b31_io as io, scan151
import kit2, schemlib
lst = json.load(open(WS/'QA/22-0/산장2.json', encoding='utf8'))
S = json.load(open(WS/'QA/22-0/산장_요약.json', encoding='utf8'))
FX = {(f['x'], f['y'], f['z']): f['후'] for f in lst}
for nm, (key, cx, cz, k) in S['자리'].items():
    if len(sys.argv) > 1 and nm not in sys.argv[1:]: continue
    y0 = S['요약'][nm]['바닥y']; R = 16 if key != 'snow_bear_den' else 22
    x0, z0, x1, z1 = cx - R, cz - R, cx + R, cz + R
    V, (ox, oz) = L.read_box(x0, z0, x1, z1); T = scan151.tables(); keys = io.REG.keys
    bl = {}
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y0 - 14, y0 + 22):
                s = FX.get((x, y, z))
                if s is None:
                    c = V[y + 64, z - oz, x - ox]
                    if T['air'][c]: continue
                    s = keys[c]
                if s.endswith(':air'): continue
                bl[(x - cx, y - (y0 - 14), z - cz)] = s.split(':', 1)[-1]
    schemlib.render(bl, str(Path(__file__).parent/f'확대_{nm}.png'), f'{nm} (정본 지형에 앉힌 모습, 바닥 Y{y0})', a=9)
    print(nm, len(bl))
