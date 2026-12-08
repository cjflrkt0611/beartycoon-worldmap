"""정본검토 4: 틈 3곳 걷기(비탈 시작 → 방), 머리 공간, 랜턴, 깊이. 지금 정본 읽기만. 위에서 본 그림도 남김."""
import collections, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\검토2\5판')
from rc import *
import h_read as H
from PIL import Image, ImageDraw
T = trace(); sp = spots()['틈']
car = collections.defaultdict(list)
for c in T:
    if c['왜'].startswith('틈') and c['후'] == 'minecraft:air': car[c['왜'].split()[0]].append((c['x'], c['y'], c['z']))
out = []
for i, s in enumerate(sp, 1):
    name = f'틈{i}'; pts = np.array(car[name])
    x0, z0 = pts[:, 0].min()-6, pts[:, 2].min()-6; x1, z1 = pts[:, 0].max()+6, pts[:, 2].max()+6
    y0, y1 = int(pts[:, 1].min())-3, int(pts[:, 1].max())+8
    A = H.read_crop(int(x0), int(z0), int(x1), int(z1), y0, y1).astype(np.int64)
    Bf = H.read_crop(int(x0), int(z0), int(x1), int(z1), y0, y1, base=B2).astype(np.int64)
    K = kinds()[A]; names = np.array(io.REG.names)[A]
    tall = np.vectorize(lambda n: n.endswith('_fence') or n.endswith('_wall') or n.endswith('fence_gate'))(names)
    PASS = (K == 0) | (K == 2)
    SOL = (K >= 3) & ~tall
    ny, nz, nx = A.shape
    def P(y, z, x): return 0 <= y < ny and 0 <= z < nz and 0 <= x < nx and PASS[y, z, x]
    def walk(y, z, x): return 1 <= y < ny-1 and 0 <= z < nz and 0 <= x < nx and PASS[y, z, x] and PASS[y+1, z, x] and SOL[y-1, z, x]
    def near(p, r=4):
        X, Y, Zz = p; best = None
        for dy in range(-r, r+1):
            for dz in range(-r, r+1):
                for dx in range(-r, r+1):
                    q = (Y-y0+dy, Zz-z0+dz, X-x0+dx)
                    if walk(*q):
                        d = abs(dx)+abs(dz)+abs(dy)*2
                        if best is None or d < best[0]: best = (d, q)
        return best[1] if best else None
    st, go = near(s['비탈시작']), near(s['방중심'], 6)
    RD = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    CS = {(z-z0+a, x-x0+b) for (x, y, z) in car[name] for a in range(-RD, RD+1) for b in range(-RD, RD+1)}
    INSIDE = len(sys.argv) > 1 and sys.argv[1] == 'inside'
    prev = {st: None}; dq = collections.deque([st])
    while dq:
        y, z, x = dq.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1):
                q = (y+dy, z+dz, x+dx)
                if q in prev or not walk(*q): continue
                if INSIDE and (q[1], q[2]) not in CS and q != go: continue
                if dy == 1 and not P(y+2, z, x): continue
                if dy == -1 and not P(y+1, z+dz, x+dx): continue
                prev[q] = (y, z, x); dq.append(q)
    colmin = {}
    for (x, y, z) in car[name]:
        k_ = (z-z0, x-x0); colmin[k_] = min(colmin.get(k_, 999), y-y0)
    fcell = [(yy, zz, xx) for (zz, xx), yy in colmin.items() if walk(yy, zz, xx)]
    stuck = [(int(q[2]+x0), int(q[0]+y0), int(q[1]+z0)) for q in fcell if q not in prev]
    path = []
    if go in prev:
        q = go
        while q: path.append(q); q = prev[q]
        path.reverse()
    def head(q):
        y, z, x = q; n = 0
        while P(y+n, z, x) and n < 6: n += 1
        return n
    steps = [path[j+1][0]-path[j][0] for j in range(len(path)-1)]
    # 파낸 기둥의 깊이(쓰기 전 지면 - 지금 바닥)
    depth = []
    cols = collections.defaultdict(list)
    for (x, y, z) in car[name]: cols[(x, z)].append(y)
    gb = ground_top(np.zeros((384, 1, 1), np.int32)) if False else None
    KB = kinds()[Bf]
    for (x, z), ys in cols.items():
        col = KB[:, z-z0, x-x0]; top = np.where(col >= 4)[0]
        gtop = int(top.max())+y0 if len(top) else None
        colA = K[:, z-z0, x-x0]
        ab = [j for j in range(ny) if colA[j] >= 3]
        fl = max([j+y0 for j in ab if j+y0 < min(ys)], default=None)
        if gtop is not None and fl is not None: depth.append(gtop-fl)
    # 랜턴
    L_ = s['랜턴']; lan = io.REG.keys[A[L_[1]-y0, L_[2]-z0, L_[0]-x0]]
    rc_ = s['방중심']; boxl = names[max(0, rc_[1]-y0-4):rc_[1]-y0+5, rc_[2]-z0-8:rc_[2]-z0+9, rc_[0]-x0-8:rc_[0]-x0+9]
    nlan = int(np.isin(boxl, ['lantern', 'soul_lantern']).sum())
    # 그림: 위에서 본 바닥 높이 + 길
    floor = np.full((nz, nx), np.nan)
    for zz in range(nz):
        for xx in range(nx):
            for yy in range(ny-2, 0, -1):
                if walk(yy, zz, xx) and (yy < ny-2 and not PASS[min(ny-1, yy+2):, zz, xx].all() or True):
                    floor[zz, xx] = yy+y0; break
    lowest = np.full((nz, nx), np.nan)
    for (x, y, z) in car[name]:
        v = lowest[z-z0, x-x0]; lowest[z-z0, x-x0] = y if np.isnan(v) else min(v, y)
    sc = 6; img = Image.new('RGB', (nx*sc, nz*sc), (40, 40, 40)); dr = ImageDraw.Draw(img)
    lo, hi = np.nanmin(lowest), np.nanmax(floor)
    for zz in range(nz):
        for xx in range(nx):
            if not np.isnan(lowest[zz, xx]):
                t = (lowest[zz, xx]-lo)/max(1, hi-lo); c = (int(60+180*t), int(60+120*t), 200)
            elif not np.isnan(floor[zz, xx]): c = (90, 120, 80)
            else: continue
            dr.rectangle([xx*sc, zz*sc, xx*sc+sc-1, zz*sc+sc-1], fill=c)
    for q in path: dr.rectangle([q[2]*sc+1, q[1]*sc+1, q[2]*sc+sc-2, q[1]*sc+sc-2], fill=(255, 220, 60))
    if st: dr.rectangle([st[2]*sc, st[1]*sc, st[2]*sc+sc, st[1]*sc+sc], outline=(255, 0, 0), width=2)
    if go: dr.rectangle([go[2]*sc, go[1]*sc, go[2]*sc+sc, go[1]*sc+sc], outline=(0, 255, 255), width=2)
    img.save(OUT/f'{name}_위에서_길{"_틈안"+str(RD) if INSIDE else ""}.png')
    w = lambda q: (int(q[2]+x0), int(q[0]+y0), int(q[1]+z0)) if q else None
    r = dict(틈=name, 이름=s['이름'], tp=f"/tp {s['비탈시작'][0]} {s['비탈시작'][1]} {s['비탈시작'][2]}", 출발발칸=w(st), 방발칸=w(go), 이어짐=bool(path),
             길이=len(path), 오름=steps.count(1), 내림=steps.count(-1), 최대한걸음=max([abs(v) for v in steps], default=0),
             머리공간최소=min([head(q) for q in path], default=None), 높이변화=[w(q)[1] for q in path][::3],
             방발높이=w(go)[1] if go else None, 랜턴자리=L_, 랜턴블록=lan, 방둘레랜턴수=nlan,
             파낸깊이최대=max(depth, default=None), 파낸깊이평균=round(float(np.mean(depth)), 1) if depth else None, 닿는칸수=len(prev), 바닥발칸=len(fcell), 바닥발칸_출발에서닿음=len(fcell)-len(stuck), 못닿는바닥예=stuck[:15])
    out.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
dump(out, f'd3_틈걷기_틈안{RD}.json' if INSIDE else 'd3_틈걷기.json')
