"""바뀐 칸의 전→후 이름 집계 + 떨어지는 블록·공기로 바뀐 칸 위 뜬 것 확인."""
import sys, json, collections
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io, scan151
QA = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\22-2')
nm = lambda s: s.split('[')[0].split(':')[-1]
for v in ['로비', '사막', '바람천막', '바람유목', '스팀', '설원']:
    lst = json.load(open(QA/f'{v}.json', encoding='utf8'))
    c = collections.Counter(nm(e['전']) for e in lst)
    print(v, len(lst), '전:', dict(c.most_common(14)))
    print('   후 떨어지는:', collections.Counter(nm(e['후']) for e in lst if scan151.FALL(nm(e['후']))))
    # 공기로 바뀐 칸 바로 위에 남은 것(뜬 풀 윗동·눈 등)
    xs = [e['x'] for e in lst]; zs = [e['z'] for e in lst]
    V, (ox, oz) = L.read_box(min(xs) - 1, min(zs) - 1, max(xs) + 1, max(zs) + 1); T = scan151.tables(); K = io.REG.keys
    bad = []
    for e in lst:
        if nm(e['후']) != 'air': continue
        up = K[V[e['y'] + 65, e['z'] - oz, e['x'] - ox]]
        if not T['air'][V[e['y'] + 65, e['z'] - oz, e['x'] - ox]] and (T['plant'][V[e['y'] + 65, e['z'] - oz, e['x'] - ox]] or up.startswith('minecraft:snow[') or scan151.FALL(nm(up))):
            bad.append((e['x'], e['y'] + 1, e['z'], up))
    print('   공기 위 남은 풀·눈·모래:', bad[:10], len(bad))
    # 바뀐 칸(건물 아닌 새 칸)의 둘레 6방에 있던 풀·꽃·횃불 등이 받침을 잃었는지
    lost = []
    S = {(e['x'], e['y'], e['z']): e for e in lst}
    for e in lst:
        if nm(e['후']) == 'air' or True:
            x, y, z = e['x'], e['y'], e['z']
            up = V[y + 65, z - oz, x - ox]
            if (x, y + 1, z) in S: continue
            n = io.REG.names[up]
            if (T['plant'][up] or n in ('torch', 'lantern', 'snow')) and nm(e['후']) in ('air',) :
                lost.append((x, y + 1, z, n))
    print('   받침 잃은 것:', lost[:10], len(lost))
