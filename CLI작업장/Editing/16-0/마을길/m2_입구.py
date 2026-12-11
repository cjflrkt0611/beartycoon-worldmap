"""16-0 마을길: 집마다 들어가는 자리(문 앞 바깥 칸) 판독(세계 읽기만). python -I -X utf8 m2_입구.py <마을>
문이 있으면 문 앞(지붕 없는 첫 칸), 문이 없으면 상자 둘레에서 지붕 밑으로 걸어 들어가는 틈, 높은 문(나무 위 집)은 계단·사다리 밑.
출력 입구_<마을>.json"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mg_lib as M, route_lib as R
from cfg import CFG
import b31_io as io
VIL = sys.argv[1]; C = CFG[VIL]; D = M.load(VIL); X0, Z0 = D['X0'], D['Z0']; SZ, SX = D['GN'].shape
recs = {r['i']: r for r in M.records()}
blds = [dict(이름=recs[i]['이름'], i=i, x0=recs[i]['x0'], z0=recs[i]['z0'], x1=recs[i]['x1'], z1=recs[i]['z1']) for i in C['houses']]+[dict(b, i=-1-k) for k, b in enumerate(C.get('extra', []))]
cx, cz = C['center']['pt']
def gn(x, z): return int(D['GN'][z-Z0, x-X0])
out = []
for b in blds:
    ds = [d for d in D['doors'] if b['x0']-1 <= d['x'] <= b['x1']+1 and b['z0']-1 <= d['z'] <= b['z1']+1]
    pad = 12
    V, o = R.read3(b['x0']-pad, b['z0']-pad, b['x1']+pad, b['z1']+pad)
    gy = int(np.median([gn(x, z) for x in (b['x0']-2, b['x1']+2) for z in range(b['z0'], b['z1']+1, 3) if 0 <= x-X0 < SX and 0 <= z-Z0 < SZ]+[0]))
    fr = []
    for d in ds:
        r = R.door_front(V, o, d, GNw=lambda x, z: gn(x, z) if 0 <= x-X0 < SX and 0 <= z-Z0 < SZ else -999)
        if r is None: continue
        x, z, fy, k, sgn = r
        fr.append(dict(x=x, z=z, y=fy, 종류='문', 문=(d['x'], d['y'], d['z'], d['facing']), 걸음=k, 지면=gn(x, z)))
    if not fr and not ds:
        for op in R.openings(V, o, (b['x0'], b['z0'], b['x1'], b['z1']), gy, (cx, cz))[:4]:
            fr.append(dict(x=op['x'], z=op['z'], y=op['y'], 종류='틈', 폭=op['폭'], 지면=gn(op['x'], op['z'])))
    # 높은 문(바닥이 지면보다 3칸↑): 상자 둘레의 계단·사다리 밑 칸으로
    N = io.REG.names
    st = np.array([n.endswith('_stairs') or n == 'ladder' for n in N])
    for f in fr:
        dy_ = f['문'][1]-1 if '문' in f else f['y']
        if f['y']-f['지면'] < 3 and dy_-f['y'] < 3: continue
        best = None
        ys, zz, xx = np.nonzero(st[V])
        for y, z, x in zip(ys, zz, xx):
            X, Z = x+o[0], z+o[1]; Y = y-64
            if not (0 <= X-X0 < SX and 0 <= Z-Z0 < SZ): continue
            if Y > gn(X, Z)+2: continue
            dd = abs(X-f['x'])+abs(Z-f['z'])
            if dd > 30: continue
            if best is None or dd < best[0]: best = (dd, X, Z, Y)
        if best:
            _, X, Z, Y = best
            # 계단 밑의 바깥(인공 아닌) 이웃 칸
            nb = [(X+a, Z+c) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= X+a-X0 < SX and 0 <= Z+c-Z0 < SZ and not D['ART'][Z+c-Z0, X+a-X0]]
            if nb:
                nx, nz = min(nb, key=lambda p: abs(gn(*p)-(Y-1)))
                f.update(x=int(nx), z=int(nz), y=gn(nx, nz), 종류=f['종류']+'·계단밑', 높은문바닥=int(dy_))
    if not fr:   # 문·틈 없음(동상·제단 등): 상자 둘레 2칸 밖에서 가운데 쪽 칸
        ring = [(x, z) for x in range(b['x0']-2, b['x1']+3) for z in (b['z0']-2, b['z1']+2)]+[(x, z) for z in range(b['z0']-2, b['z1']+3) for x in (b['x0']-2, b['x1']+2)]
        ring = [p for p in ring if 0 <= p[0]-X0 < SX and 0 <= p[1]-Z0 < SZ and not D['ART'][p[1]-Z0, p[0]-X0]]
        if ring:
            x, z = min(ring, key=lambda p: np.hypot(p[0]-cx, p[1]-cz))
            fr.append(dict(x=int(x), z=int(z), y=gn(x, z), 종류='둘레', 지면=gn(x, z)))
    out.append(dict(b, 입구=fr, 지면=gy))
    print(b['i'], b['이름'], '문', len(ds), '→', [(f['종류'], f['x'], f['z'], f['y'], f['지면']) for f in fr])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'입구_{VIL}.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
