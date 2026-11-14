"""04-1B 다리 검사: 다리 상자마다 한쪽 끝 지면 → 반대쪽 끝 지면 걷기(점프 없음) 시간, C 다리 칸별 오름(반 칸/계단).
실행: python -I Source/04-1B_다리검사.py [world]"""
import sys, json, time
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_lib import *
WORLD = 'world' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'
R = {}
PTS = {'다리5': [(4636, 1606), (4631, 1876)], '다리3': [(5278, 1980), (5278, 2090)], '다리6': [(5256, 2176), (5190, 2176)], 'C다리': [(4683, 1935), (4729, 1935)]}
for name, (a, c) in PTS.items():
    e, old, Z = load_edits(ED/f'04-1B_편집_{name}.npz')
    x0, z0, x1, z1, y0, y1 = map(int, Z['box'])
    # 끝 지면까지 닿게 상자를 넓혀 읽음
    X0, Z0_, X1, Z1_ = min(x0, a[0]-3, c[0]-3), min(z0, a[1]-3, c[1]-3), max(x1, a[0]+4, c[0]+4), max(z1, a[1]+4, c[1]+4)
    V = load_box(X0, Z0_, X1, Z1_, y0, y1, src=(REGION if WORLD else BK41))
    if not WORLD:
        V[e[:, 1]-y0, e[:, 2]-Z0_, e[:, 0]-X0] = e[:, 3]
    P = props()
    sf, ss = stand_cells(V)
    def node(x, z):
        ys = [y for y in range(V.shape[0]-1, -1, -1) if sf[y, z-Z0_, x-X0] or ss[y, z-Z0_, x-X0]]
        return (x-X0, ys[0]+y0, z-Z0_) if ys else None
    s, g = node(*a), node(*c)
    res = {}
    for sp, nm_ in ((4.3, '걷기'), (5.6, '달리기')):
        out, _ = walk_graph(V, y0, [s], [g], speed=sp)
        res[nm_] = out[0]['시간'] if out else None
    out, _ = walk_graph(V, y0, [g], [s], speed=4.3)
    res['반대로_걷기'] = out[0]['시간'] if out else None
    res['시작'] = (a[0], s[1] if s else None, a[1]); res['끝'] = (c[0], g[1] if g else None, c[1])
    R[name] = res
    print(name, res, flush=True)
(QA/f'04-1B_다리검사{"_저장후" if WORLD else ""}.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf8')
