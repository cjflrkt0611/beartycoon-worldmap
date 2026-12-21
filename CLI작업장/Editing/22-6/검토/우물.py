"""22-6 독립검토 4: 우물 두 곳 — 바꾼 칸의 옛 상태(09-4 건축배치 전), 남은 물, 바닥 막힘"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
F = json.load(open(WS/'QA/22-6/물고침.json', encoding='utf8'))
K = io.REG.keys
OLD = {'09-4': WS/'백업/09-4/건축배치_전/region', '14-0조경전': WS/'백업/14-0/정본_조경전/region', '18-0샘전': WS/'백업/15-1/18-0_샘_전/region', '22-2소품전': WS/'백업/15-1/22-2_소품_전/region'}
def W(t): return t.startswith('minecraft:water[')
for (fx, fy, fz) in ((3533, 87, 3086), (3228, 121, 3231)):
    R = 42
    now, (ox, oz) = L.read_box(fx-R, fz-R, fx+R, fz+R)
    olds = {k: L.read_box(fx-R, fz-R, fx+R, fz+R, base=b)[0] for k, b in OLD.items()}
    K = io.REG.keys
    def g(V, x, y, z): return K[V[y+64, z-oz, x-ox]][10:]
    E = [e for e in F if abs(e['x']-fx) <= R and abs(e['z']-fz) <= R]
    print(f'== 우물 {fx},{fy},{fz}  바꾼 칸 {len(E)}  y범위 {min(e["y"] for e in E)}..{max(e["y"] for e in E)}  x {min(e["x"] for e in E)}..{max(e["x"] for e in E)} z {min(e["z"] for e in E)}..{max(e["z"] for e in E)}')
    for k, V in olds.items():
        c = collections.Counter(g(V, e['x'], e['y'], e['z']).split('[')[0] for e in E); print('  ', k, '때 그 칸들:', dict(c))
    # 남은 물: 공기로 바꾼 칸에 닿은 물
    A = {(e['x'], e['y'], e['z']) for e in E if e['후'].endswith('air')}
    rem = collections.Counter(); samples = []
    for (x, y, z) in A:
        for a, b_, c in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0)):
            p = (x+a, y+b_, z+c)
            if p in A: continue
            t = g(now, *p)
            if t.startswith('water'):
                rem[t] += 1; samples.append((p, t, '09-4:', g(olds['09-4'], *p)))
    print('   공기 칸에 닿은 남은 물:', dict(rem))
    for sm in sorted(set(samples))[:40]: print('     ', sm)
    # 우물 기둥
    print('   기둥 (지금 | 22-6 전은 목록 전 | 09-4)')
    for y in range(fy+6, fy-8, -1):
        print('    ', y, ' '.join(f'{g(now, fx+dx, y, fz):14.14}' for dx in (-1, 0, 1)), '| 09-4', g(olds['09-4'], fx, y, fz)[:20])
    # 지금 우물 바닥 둘레
    print('   바닥 둘레(지금) y', fy, ':', [g(now, fx+a, fy, fz+c)[:16] for a, c in ((1,0),(-1,0),(0,1),(0,-1))], '아래', g(now, fx, fy-1, fz))
