"""22-6 독립검토 8: 우물 3x3 바닥·벽 막힘, 설계 물 빠짐, 공기 칸 분류(동굴 안/돌 속)"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
F = json.load(open(WS/'QA/22-6/물고침.json', encoding='utf8'))
for i, (fx, fy, fz) in ((17, (3533, 87, 3086)), (19, (3228, 121, 3231))):
    V, (ox, oz) = L.read_box(fx-6, fz-6, fx+6, fz+6); K = io.REG.keys
    g = lambda x, y, z: K[V[y+64, z-oz, x-ox]][10:]
    print('== 우물', fx, fy, fz)
    fl = {(a, c): g(fx+a, fy, fz+c).split('[')[0] for a in (-1, 0, 1) for c in (-1, 0, 1)}
    print('   바닥 3x3:', collections.Counter(fl.values()))
    inner = [(fx+a, y, fz+c) for a in (-1,0,1) for c in (-1,0,1) for y in range(fy+1, fy+4)]
    print('   안쪽 y', fy+1, '..', fy+3, collections.Counter(g(*p) for p in inner))
    ring = collections.Counter(g(fx+a, y, fz+c).split('[')[0] for y in range(fy+1, fy+4) for a in range(-2, 3) for c in range(-2, 3) if max(abs(a), abs(c)) == 2)
    print('   둘레 벽 y', fy+1, '..', fy+3, dict(ring))
    d = json.load(open(WS/f'Editing/22-6/물_{i}.json', encoding='utf8'))
    dw = [e for e in d['빠짐'] if e['설계'].startswith('minecraft:water')]
    print('   설계상 물인데 지금 물 아님(판독 때):', len(dw), dw[:3])
    A = [(e['x'], e['y'], e['z']) for e in F if abs(e['x']-fx) <= 2 and abs(e['z']-fz) <= 2 and e['후'].endswith('air')]
    As = set(A); cls = collections.defaultdict(list)
    for (x, y, z) in A:
        hn = [g(x+a, y, z+c).split('[')[0] for a, c in ((1,0),(-1,0),(0,1),(0,-1)) if (x+a, y, z+c) not in As]
        k = '동굴에 닿음' if any(t in ('cave_air', 'air') for t in hn) else '돌 속(옆이 막힘)'
        cls[k].append(y)
    for k, ys in cls.items(): print('   ', k, len(ys), '칸 y', min(ys), '..', max(ys), sorted(collections.Counter(ys).items()))
