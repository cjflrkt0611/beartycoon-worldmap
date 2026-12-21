"""22-6 독립검토 6: 우물 아래 공기 칸이 막힌 빈 굴인지, 16-0→18-0 사이 돌→물 바뀐 범위"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
F = json.load(open(WS/'QA/22-6/물고침.json', encoding='utf8'))
A0 = WS/'백업/16-0/16-0_길지우기_로비_전/region'; A1 = WS/'백업/15-1/18-0_떠있음_전/region'
for (fx, fy, fz) in ((3533, 87, 3086), (3228, 121, 3231)):
    R = 12
    now, (ox, oz) = L.read_box(fx-R, fz-R, fx+R, fz+R)
    a0, _ = L.read_box(fx-R, fz-R, fx+R, fz+R, base=A0); a1, _ = L.read_box(fx-R, fz-R, fx+R, fz+R, base=A1); K = io.REG.keys
    g = lambda V, x, y, z: K[V[y+64, z-oz, x-ox]][10:]
    A = {(e['x'], e['y'], e['z']) for e in F if abs(e['x']-fx) <= R and abs(e['z']-fz) <= R and e['후'].endswith('air')}
    out = collections.Counter()
    for (x, y, z) in A:
        for a, b_, c in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0)):
            p = (x+a, y+b_, z+c)
            if p not in A: out[g(now, *p).split('[')[0]] += 1
    print('== 우물', fx, fy, fz, '공기로 바꾼 칸', len(A), '바깥 이웃:', dict(out))
    # 16-0 → 18-0 사이 바뀐 칸 (반경 20)
    import numpy as np
    d = np.argwhere(a0 != a1); ch = collections.Counter()
    ys = []
    for y, z, x in d:
        ch[(K[a0[y,z,x]][10:].split('[')[0], K[a1[y,z,x]][10:].split('[')[0])] += 1
        if K[a1[y,z,x]].startswith('minecraft:water'): ys.append((int(x)+ox, int(y)-64, int(z)+oz))
    print('   16-0길지우기전→18-0떠있음전 반경12 바뀐 칸:', ch.most_common(8))
    if ys:
        xs = [p[0] for p in ys]; yy = [p[1] for p in ys]; zs = [p[2] for p in ys]
        print('   물로 된 칸', len(ys), 'x', min(xs), max(xs), 'y', min(yy), max(yy), 'z', min(zs), max(zs))
    # 남은 물(바닥) 크기
    rem = [(x, y, z) for x in range(fx-2, fx+3) for z in range(fz-2, fz+3) for y in range(fy-50, fy) if g(now, x, y, z).startswith('water')]
    print('   우물 아래 ±2 남은 물:', len(rem), sorted(rem)[:12])
