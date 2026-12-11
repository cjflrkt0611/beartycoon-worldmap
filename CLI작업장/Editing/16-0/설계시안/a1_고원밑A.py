"""16-0 고원 밑 A '흙 탑 군락(흰개미 언덕 들)' 칸 설계(읽기만, 세계 쓰기 0).
정본을 직접 읽어 칸마다 전 블록을 적고 → 고원밑A_칸.json(apply_고원밑A.py), 수치 고원밑A_수치.json, 그림 Preview/16-0/고원밑A_*.png
- 탑 32개(안 A와 같은 씨앗·무리 셋): 굳은 진흙·거친 흙·뿌리 흙 띠, 밑이 넓고 위로 가늘며 울퉁불퉁, 조금 기욺.
- 큰 탑(높이 12↑)은 속이 빈 방 + 밑동 들머리 둘, 같은 무리 큰 탑끼리 땅속 굴(폭 3·높이 3, 비탈 1칸씩)로 이음.
- 가장 큰 탑 속 '여왕 방'에 상자 하나(보물 목록은 mcfunction), 방 천장에 늘어진 뿌리.
- 가장 큰 탑 셋은 바깥쪽 한 면에 덩굴을 올려 꼭대기에 오름(둘레를 내려다보는 자리).
- 검사: 걷기(바깥 → 방마다·여왕 상자·덩굴 탑 꼭대기), 굴 천장 덮개, 물·용암 닿음 0, 설치 상자·흙길·인공 0, B·C 칸 겹침 0, 폭포 동굴 입구 둘레 0."""
import sys, json, math, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import g0_고원밑공통 as g
import c0_공통 as C
S = g.ctx(5280, 2370, 5720, 2670); W2 = S.W2; HG = S.HG; K = S.K
TREE = (K['LOG'] | K['LF'])[S.VV].any(axis=0)
BANd = nd.binary_dilation(S.ART | S.PATHc | S.BOXM, iterations=8) | nd.binary_dilation(S.WET, iterations=2) | nd.binary_dilation(TREE, iterations=2)
rng = np.random.default_rng(31)
spec = [(22, 6.0)]*1+[(19, 5.5)]*2+[(13, 4.2)]*7+[(8, 3.0)]*12+[(5, 2.2)]*10
CL3 = [(5470, 2480, 70), (5560, 2545, 45), (5395, 2555, 35)]
cen = []; drop = 0
for h, R in spec:
    for _ in range(600):
        ci = int(rng.choice(3, p=[0.55, 0.28, 0.17])); c0 = CL3[ci]
        x = c0[0]+rng.normal(0, c0[2]*0.6); z = c0[1]+rng.normal(0, c0[2]*0.45)
        i, j = W2(int(x), int(z))
        if BANd[max(0, i-int(R)-1):i+int(R)+2, max(0, j-int(R)-1):j+int(R)+2].any(): continue
        if all(math.hypot(x-a, z-b) > R+r+3 for a, b, r, _, _ in cen): break
    else:
        drop += 1; continue
    cen.append((x, z, R, h, ci))
PLAN = {}                         # (x,y,z) -> 상태(바뀐 뒤)
MATS = ['minecraft:packed_mud', 'minecraft:coarse_dirt', 'minecraft:packed_mud', 'minecraft:rooted_dirt']
TOWERS = []
for ti, (x, z, R, h, ci) in enumerate(cen):
    h = int(h*rng.uniform(0.85, 1.2)); g0 = int(HG[W2(int(x), int(z))]); lx, lz = rng.normal(0, 0.12, 2)
    an = g.noise1(24, 2, 100+ti); levels = []
    for k in range(h+1):
        t = k/h; r = R*(1-t)**0.75+0.6; cx, cz = x+lx*k, z+lz*k; levels.append((cx, cz, r))
        for xx in range(int(cx-r-2), int(cx+r+3)):
            for zz in range(int(cz-r-2), int(cz+r+3)):
                a = (math.degrees(math.atan2(zz+0.5-cz, xx+0.5-cx)) % 360)/15
                rr = r*(1+0.22*an[int(a) % 24])
                if (xx+0.5-cx)**2+(zz+0.5-cz)**2 > rr*rr: continue
                gb = int(HG[W2(xx, zz)])
                for y in range(gb+1, g0+2+k):
                    if (xx, y, zz) not in PLAN: PLAN[(xx, y, zz)] = MATS[((y//3)+ti) % 4]
    TOWERS.append(dict(i=ti, x=x, z=z, R=R, h=h, g0=g0, ci=ci, lv=levels, top=g0+1+h))
BIG = [t for t in TOWERS if t['h'] >= 12]
QUEEN = max(TOWERS, key=lambda t: t['h'])
# ---------------- 속 빈 방 + 들머리
def solidp(x, y, z):
    s = PLAN.get((x, y, z))
    if s is not None: return s not in ('minecraft:air',)
    return g.is_solid(S, x, y, z)
CHAMB = {}
for t in BIG:
    cap = t['R']*(0.68 if t is QUEEN else 0.55); hc = min(int(t['h']*0.5), 9 if t is QUEEN else 7); cells = set()
    for k in range(0, hc):
        cx, cz, r = t['lv'][k]; rc = min(cap, r-2.6)*(1-0.35*(k/hc)**2)
        if rc < 1.2: break
        for xx in range(int(cx-rc-1), int(cx+rc+2)):
            for zz in range(int(cz-rc-1), int(cz+rc+2)):
                if (xx+0.5-cx)**2+(zz+0.5-cz)**2 <= rc*rc:
                    PLAN[(xx, t['g0']+1+k, zz)] = 'minecraft:air'; cells.add((xx, zz))
    for (xx, zz) in cells:                                     # 바닥 고르기(방 바닥 = g0)
        gb = int(HG[W2(xx, zz)])
        for y in range(gb+1, t['g0']+1): PLAN[(xx, y, zz)] = 'minecraft:packed_mud'
        for y in range(t['g0']+1, gb+1): PLAN[(xx, y, zz)] = 'minecraft:air'
    CHAMB[t['i']] = cells
    # 들머리 둘: 바깥 땅 높이가 g0±1 이고 금지 칸이 아닌 방향
    ok_dirs = []
    for a in np.linspace(0, 2*math.pi, 36, endpoint=False):
        ca, sa = math.cos(a), math.sin(a); ex = ez = None
        for s_ in np.arange(0, t['R']*1.6+4, 0.5):
            px, pz = int(math.floor(t['x']+ca*s_)), int(math.floor(t['z']+sa*s_))
            if (px, t['g0']+1, pz) not in PLAN: ex, ez = px, pz; break
        if ex is None: continue
        i, j = W2(ex, ez)
        if abs(int(HG[i, j])-t['g0']) <= 1 and not BANd[i, j] and not S.WET[i, j]: ok_dirs.append(a)
    picks = []
    for a in ok_dirs:
        if all(abs((a-b+math.pi) % (2*math.pi)-math.pi) > 1.6 for b in picks): picks.append(a)
        if len(picks) == 2: break
    t['gates'] = []; t['gang'] = list(picks)
    for a in picks:
        ca, sa = math.cos(a), math.sin(a); px_ = -sa; pz_ = ca
        for s_ in np.arange(0, t['R']*1.6+4, 0.4):
            for o in (-0.5, 0.5):
                px, pz = int(math.floor(t['x']+ca*s_+px_*o)), int(math.floor(t['z']+sa*s_+pz_*o))
                if (px, t['g0']+1, pz) in PLAN or (px, t['g0']+2, pz) in PLAN:
                    PLAN[(px, t['g0']+1, pz)] = 'minecraft:air'; PLAN[(px, t['g0']+2, pz)] = 'minecraft:air'
                    gb = int(HG[W2(px, pz)])
                    for y in range(gb+1, t['g0']+1): PLAN[(px, y, pz)] = 'minecraft:packed_mud'
        t['gates'].append([int(t['x']+ca*(t['R']+2)), t['g0']+1, int(t['z']+sa*(t['R']+2))])
# ---------------- 땅속 굴(같은 무리 큰 탑끼리 최소 이음 나무, 80칸 안)
edges = []
for ci in range(3):
    nodes = [t for t in BIG if t['ci'] == ci]; inn = [nodes[0]] if nodes else []
    while nodes and len(inn) < len(nodes):
        best = min(((math.hypot(a['x']-b['x'], a['z']-b['z']), a, b) for a in inn for b in nodes if b not in inn), key=lambda q: q[0])
        inn.append(best[2])
        if best[0] <= 80: edges.append((best[1], best[2]))
tun_ok = []; tun_bad = []
def fluid_near(x, y, z):
    return any(g.is_fluid(S, x+dx, y+dy, z+dz) for dx, dy, dz in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
FOOT = {(x, z) for (x, y, z) in PLAN}
for A, B in edges:
    L_ = math.hypot(B['x']-A['x'], B['z']-A['z']); n = int(L_)+1; ux, uz = (B['x']-A['x'])/L_, (B['z']-A['z'])/L_; px_, pz_ = -uz, ux
    amp = 3.5*(1 if (A['i']+B['i']) % 2 else -1); pts = []
    for s_ in range(n+1):
        tt = s_/n; off = amp*math.sin(math.pi*tt)+1.2*math.sin(3*math.pi*tt+A['i'])
        pts.append((A['x']+ux*s_+px_*off, A['z']+uz*s_+pz_*off))
    def cross(p):
        out = set()
        for o in (-1.3, -0.65, 0, 0.65, 1.3):
            out.add((int(math.floor(p[0]+px_*o)), int(math.floor(p[1]+pz_*o))))
        return out
    Cs = [cross(p) for p in pts]
    gmin = [min(int(HG[W2(a, b)]) for a, b in cs) for cs in Cs]
    infoot = [any((a, b) in FOOT for a, b in cs) for cs in Cs]
    D = min(gmin)-6
    f = np.array([max(D, A['g0']-2-k, B['g0']-2-(n-k)) for k in range(n+1)], float)
    lim = np.array([1e9 if infoot[k] else gmin[k]-5 for k in range(n+1)]); f = np.minimum(f, lim)
    for _ in range(n):
        f2 = f.copy(); f2[1:] = np.minimum(f2[1:], f[:-1]+1); f2[:-1] = np.minimum(f2[:-1], f[1:]+1)
        if (f2 == f).all(): break
        f = f2
    f = f.astype(int); bad = False; add = {}
    for k in range(n+1):
        for (a, b) in Cs[k]:
            add[(a, int(f[k]), b)] = add.get((a, int(f[k]), b), 'floor')
            for y in range(int(f[k])+1, int(f[k])+4): add[(a, y, b)] = 'minecraft:air'
    for (a, y, b), s_ in add.items():
        if s_ == 'minecraft:air' and fluid_near(a, y, b): bad = True; break
    if bad: tun_bad.append([A['i'], B['i']]); continue
    for (a, y, b), s_ in add.items():
        if s_ == 'floor':
            if not solidp(a, y, b) and (a, y, b) not in add or (PLAN.get((a, y, b)) == 'minecraft:air' and False): PLAN[(a, y, b)] = 'minecraft:packed_mud'
            elif not g.is_solid(S, a, y, b) and (a, y, b) not in PLAN: PLAN[(a, y, b)] = 'minecraft:packed_mud'
        else: PLAN[(a, y, b)] = 'minecraft:air'
    km = n//2; tun_ok.append(dict(가운데=[int(math.floor(pts[km][0])), int(f[km])+1, int(math.floor(pts[km][1]))], 이음=[A['i'], B['i']], 길이=n, 깊은바닥Y=int(f.min()), 이음자리=[[int(A['x']), int(A['z'])], [int(B['x']), int(B['z'])]]))
# 굴 바닥 다시 확인: 굴 공기 칸 밑이 비면 굳은 진흙
for (a, y, b), s_ in list(PLAN.items()):
    if s_ == 'minecraft:air' and y < HG[W2(a, b)]+1:
        if not solidp(a, y-1, b) and PLAN.get((a, y-1, b)) != 'minecraft:air' and not (a, y-1, b) in PLAN: PLAN[(a, y-1, b)] = 'minecraft:packed_mud'
# ---------------- 여왕 방 상자·늘어진 뿌리
qc = CHAMB[QUEEN['i']]; qx, qz = QUEEN['x'], QUEEN['z']
def angd(a, b): return abs((a-b+math.pi) % (2*math.pi)-math.pi)
def chest_ok(p):
    a = math.atan2(p[1]+0.5-qz, p[0]+0.5-qx)
    return all(angd(a, b) > 1.1 for b in QUEEN['gang']) and PLAN.get((p[0], QUEEN['g0'], p[1])) != 'minecraft:air' and PLAN.get((p[0], QUEEN['g0']+1, p[1])) == 'minecraft:air'
far = max(qc, key=lambda p: math.hypot(p[0]+0.5-qx, p[1]+0.5-qz)*(1 if chest_ok(p) else 0.01))
dirx = int(np.sign(round(qx-far[0]))); dirz = int(np.sign(round(qz-far[1])))
chest = (far[0], QUEEN['g0']+1, far[1])
fac = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}.get((dirx, 0) if abs(qx-far[0]) >= abs(qz-far[1]) else (0, dirz), 'south')
PLAN[chest] = f'minecraft:chest[facing={fac},type=single,waterlogged=false]'
rr_ = np.random.default_rng(9); roots = 0
for (a, y, b), s_ in list(PLAN.items()):
    if s_ == 'minecraft:air' and y > HG[W2(a, b)]-6 and solidp(a, y+1, b) and not solidp(a, y-1, b) and not solidp(a, y-2, b) and rr_.random() < 0.15:
        PLAN[(a, y, b)] = 'minecraft:hanging_roots[waterlogged=false]'; roots += 1
# ---------------- 덩굴: 가장 큰 탑 셋, 무리 가운데에서 먼 쪽 동서남북 한 면
VINE = []
for t in sorted(TOWERS, key=lambda t: -t['h'])[:3]:
    c0 = CL3[t['ci']]; vx, vz = t['x']-c0[0], t['z']-c0[1]
    ga = t.get('gang', [])
    d4 = max([(1, 0), (-1, 0), (0, 1), (0, -1)], key=lambda d: (min([angd(math.atan2(d[1], d[0]), b) for b in ga] or [9]) > 1.2, d[0]*vx+d[1]*vz))
    face = {(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[d4]   # 덩굴이 붙는 쪽(탑이 있는 쪽)
    n_ = 0
    for k in range(0, t['h']):
        y = t['g0']+1+k; cx, cz, r = t['lv'][k]; px, pz = int(math.floor(cx)), int(math.floor(cz))
        last = None
        for s_ in range(0, int(r*1.4)+4):
            q = (px+d4[0]*s_, y, pz+d4[1]*s_)
            tw = q in PLAN and PLAN[q] != 'minecraft:air' and 'vine' not in PLAN[q] and 'roots' not in PLAN[q]
            if tw: last = q
            elif last is not None: break
        if last is None: continue
        v = (last[0]+d4[0], y, last[2]+d4[1])
        if PLAN.get(v, None) is None and g.is_free(S, *v):
            pr = dict(east='false', north='false', south='false', up='false', west='false'); pr[face] = 'true'
            PLAN[v] = 'minecraft:vine['+','.join(f'{k_}={v_}' for k_, v_ in pr.items())+']'; n_ += 1; VINE.append(v)
    t['vine'] = n_; t['vineface'] = d4
# ---------------- 칸 목록
CLs = g.Cells(S); skip = collections.Counter()
for (x, y, z), s_ in sorted(PLAN.items()):
    cur = g.blk(S, x, y, z)
    if s_ != 'minecraft:air' and not (K['A'][cur] or K['SOFT'][cur]) and not (K['G'][cur] and y <= HG[W2(x, z)]):
        skip['놓을 자리에 다른 블록'] += 1; continue
    w = '여왕 상자' if 'chest' in s_ else ('덩굴' if 'vine' in s_ else ('늘어진 뿌리' if 'roots' in s_ else ('파냄(방·들머리·굴)' if s_ == 'minecraft:air' else '탑 흙')))
    CLs.add(x, y, z, s_, w)
# 탑 위 풀 윗동·탑 덮인 칸 위의 풀
for (x, y, z), s_ in list(PLAN.items()):
    if s_ not in ('minecraft:air',) and 'vine' not in s_:
        c = g.blk(S, x, y+1, z)
        if (x, y+1, z) not in PLAN and K['SOFT'][c]: CLs.add(x, y+1, z, 'minecraft:air', '위 풀 걷기')
cells = CLs.list()
# ---------------- 검사
fl = sum(1 for c in cells if c['후'] == 'minecraft:air' and fluid_near(c['x'], c['y'], c['z']))
xs = [c['x'] for c in cells]; zs = [c['z'] for c in cells]
x0b, x1b, z0b, z1b = min(xs)-12, max(xs)+12, min(zs)-12, max(zs)+12
ylo = int(min(c['y'] for c in cells))-3; yhi = int(max(t['top'] for t in TOWERS))+4
starts = []
for x in range(x0b, x1b+1, 3):
    for z in (z0b, z1b): starts.append((x, int(HG[W2(x, z)])+1, z))
for z in range(z0b, z1b+1, 3):
    for x in (x0b, x1b): starts.append((x, int(HG[W2(x, z)])+1, z))
Dw, (oy, oz, ox) = g.walk_bfs(S, CLs, x0b, z0b, x1b, z1b, ylo, yhi, starts)
def reach(x, y, z, rad=1):
    best = -1
    for dy in (-1, 0, 1):
        for dx in range(-rad, rad+1):
            for dz in range(-rad, rad+1):
                a, b, c_ = y+dy-oy, z+dz-oz, x+dx-ox
                if 0 <= a < Dw.shape[0] and 0 <= b < Dw.shape[1] and 0 <= c_ < Dw.shape[2] and Dw[a, b, c_] >= 0:
                    best = Dw[a, b, c_] if best < 0 else min(best, Dw[a, b, c_])
    return int(best)
for tu in tun_ok: tu['가운데까지걸음'] = reach(*tu['가운데'], 1)
ch_reach = {t['i']: reach(int(t['x']), t['g0']+1, int(t['z']), 2) for t in BIG}
q_reach = reach(chest[0], chest[1], chest[2], 1)
top_reach = {}
for t in sorted(TOWERS, key=lambda t: -t['h'])[:3]:
    tops = [(x, y, z) for (x, y, z), s_ in PLAN.items() if s_.startswith('minecraft:') and s_ not in ('minecraft:air',) and 'vine' not in s_ and 'roots' not in s_ and math.hypot(x-t['x'], z-t['z']) < t['R']+3]
    ty = max(y for _, y, _ in tops); tc = [(x, y, z) for x, y, z in tops if y >= ty-1]
    top_reach[t['i']] = max(reach(x, y+1, z, 0) for x, y, z in tc)
# 굴 천장 덮개: 탑 밖 굴 공기 칸 위 2칸이 흙인지
open_ceiling = 0
for (a, y, b), s_ in PLAN.items():
    if s_ == 'minecraft:air' and (a, b) not in FOOT and y <= HG[W2(a, b)]:
        if (a, y+1, b) not in PLAN and not g.is_solid(S, a, y+1, b): open_ceiling += 1
st = dict(탑=len(TOWERS), 놓지못한탑=drop, 큰탑=len(BIG), 높이=sorted([t['h'] for t in TOWERS], reverse=True), 여왕탑=[int(QUEEN['x']), QUEEN['g0'], int(QUEEN['z']), QUEEN['h']],
          바꿀칸=len(cells), 까닭=dict(CLs.why), 건너뜀=dict(skip), 굴=tun_ok, 못낸굴=tun_bad, 늘어진뿌리=roots, 덩굴=len(VINE),
          방까지걸음={str(k): v for k, v in ch_reach.items()}, 여왕상자까지걸음=q_reach, 덩굴탑꼭대기까지걸음={str(k): v for k, v in top_reach.items()},
          물용암닿는파냄=fl, 굴천장뚫림=open_ceiling, 맨위Y=max(c['y'] for c in cells),
          설치상자겹침=sum(1 for c in cells if S.BOXM[W2(c['x'], c['z'])]), 흙길겹침=sum(1 for c in cells if S.PATHc[W2(c['x'], c['z'])]), 인공겹침=sum(1 for c in cells if S.ART[W2(c['x'], c['z'])]),
          고원윗면칸=sum(1 for c in cells if c['y'] >= 175), BC겹침=g.overlap_bc(cells), 폭포동굴입구=g.m_check(cells), 리전=g.regions(cells),
          자작=sum(1 for c in cells if 'birch' in c['후']))
st['들머리'] = {str(t['i']): t['gates'] for t in BIG}
print(json.dumps(st, ensure_ascii=False, indent=1))
json.dump(dict(칸=cells), open(C.HERE/'고원밑A_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(dict(수치=st, 탑=[dict(i=t['i'], x=round(t['x'], 1), z=round(t['z'], 1), g0=t['g0'], h=t['h'], R=t['R'], 무리=t['ci']) for t in TOWERS], 여왕상자=list(chest)), open(C.HERE/'고원밑A_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
with open(C.HERE/'고원밑A_보상.mcfunction', 'w', encoding='utf8') as f:
    f.write('# 16-0 고원 밑 A 여왕 방 상자: apply_고원밑A.py 쓰기 뒤 한 번 돌려 상자 블록 엔티티와 보물 목록을 붙임(같은 블록 위 setblock 은 실패하므로 공기로 비운 뒤 놓음, 미실행)\n')
    f.write(f"setblock {chest[0]} {chest[1]} {chest[2]} air replace\n")
    f.write(f"setblock {chest[0]} {chest[1]} {chest[2]} {PLAN[chest].replace('minecraft:', '')}{{LootTable:\"minecraft:chests/simple_dungeon\"}} replace\n")
# ---------------- 그림
COL = {'packed_mud': (142, 106, 78), 'coarse_dirt': (119, 85, 59), 'rooted_dirt': (150, 108, 82), 'vine': (60, 110, 40), 'chest': (200, 140, 40), 'hanging_roots': (160, 120, 90)}
VOX = {}
for c in cells:
    n = c['후'].split('[')[0].replace('minecraft:', '')
    if n in COL and not (n == 'hanging_roots'): VOX[(c['x'], c['y'], c['z'])] = COL[n]
marks = [(int(t['x']), int(t['z']), (230, 30, 30), 5) for t in [QUEEN]] + [(gx, gz, (255, 255, 255), 3) for t in BIG for gx, _, gz in t['gates']]
for tu in tun_ok:
    (ax, az), (bx, bz) = tu['이음자리']
    for s_ in np.linspace(0, 1, 30): marks.append((int(ax+(bx-ax)*s_), int(az+(bz-az)*s_), (255, 200, 0), 1.5))
sz_ = g.topsheet(VOX, 5300, 2390, 5700, 2650, '시안: 흙 탑 군락(빨강 = 여왕 탑, 흰 = 들머리, 노란 점선 = 땅속 굴 이음)',
                 [f"탑 {len(TOWERS)}(큰 탑 {len(BIG)}), 높이 {st['높이'][:5]}…, 바꿀 칸 {len(cells):,}, 땅속 굴 {len(tun_ok)}줄, 덩굴 {len(VINE)}칸",
                  f"걷기: 방 {sum(1 for v in ch_reach.values() if v >= 0)}/{len(ch_reach)} 닿음, 여왕 상자 {q_reach}걸음, 덩굴 탑 꼭대기 {list(top_reach.values())}걸음(-1 못 감)",
                  f"물·용암 닿는 파냄 {fl}, 굴 천장 뚫림 {open_ceiling}, 설치 상자·흙길·인공 {st['설치상자겹침']}·{st['흙길겹침']}·{st['인공겹침']}, B·C 겹침 {st['BC겹침']}"],
                 marks, k=2, out=C.PV/'고원밑A_위.png')
print('위 그림', sz_)
d = np.load(C.HERE/'판독_바람.npz'); X0, Z0 = [int(v) for v in d['box'][:2]]
HR2 = np.maximum(d['hg'], d['vy']).astype(int)
def eye(x, z): return max(int(HR2[z+b-Z0, x+a-X0]) for a in range(-3, 4) for b in range(-3, 4))+1
T2 = sorted(TOWERS, key=lambda t: -t['h'])[1]
qtop = max(y for (x, y, z), s_ in PLAN.items() if math.hypot(x-QUEEN['x'], z-QUEEN['z']) < 3 and s_ not in ('minecraft:air',) and 'vine' not in s_)
views = []
cx, cz = 5318, 2560; cy = eye(cx, cz); views.append(((cx, cy, cz), 335-360, 2, '들 서쪽 끝에서 탑 군락 쪽(동)', (cx+0.5, cy+1.62, cz+0.5)))
qx_, qz_ = int(QUEEN['x']), int(QUEEN['z'])
yaw_q = math.degrees(math.atan2(chest[2]-qz_, chest[0]-qx_))
views.append(((qx_, QUEEN['g0']+1, qz_), yaw_q, -10, '여왕 방 안에서 상자 쪽', (qx_+0.5, QUEEN['g0']+1+1.62, qz_+0.5)))
yaw_c = math.degrees(math.atan2(2480-qz_, 5470-qx_)); views.append(((qx_, qtop+1, qz_), yaw_c, -14, '여왕 탑 꼭대기에서 군락 내려다봄', (qx_+0.5, qtop+1+1.62, qz_+0.5)))
g.eyesheet(VOX, views, C.PV/'고원밑A_눈높이.png', drop=1)
print('눈높이', [v[0] for v in views])
# ---------------- 단면 그림(여왕 탑·덩굴 탑): 동서·남북으로 자른 면
from PIL import Image, ImageDraw
def slice_img(t, axis, k=8):
    cx, cz = int(t['x']), int(t['z']); w = int(t['R'])+10; y0 = t['g0']-14; y1 = t['top']+3
    im = Image.new('RGB', ((2*w+1)*k, (y1-y0+1)*k), (200, 225, 245)); dr = ImageDraw.Draw(im)
    for o in range(-w, w+1):
        x, z = (cx+o, cz) if axis == 'x' else (cx, cz+o)
        for y in range(y0, y1+1):
            s_ = CLs.state(x, y, z); n = s_.split('[')[0].replace('minecraft:', '')
            if n in ('air', 'cave_air'): col = (255, 255, 255) if (x, y, z) in PLAN else None
            elif n in COL: col = COL[n]
            elif n in ('water',): col = (60, 120, 220)
            elif n in ('grass_block', 'short_grass', 'tall_grass'): col = (90, 150, 60)
            else: col = (120, 120, 120) if g.is_solid(S, x, y, z) or (x, y, z) in PLAN else None
            if col: dr.rectangle([(o+w)*k, (y1-y)*k, (o+w+1)*k-1, (y1-y+1)*k-1], fill=col)
    return im
ims = []
for t in [QUEEN, sorted(TOWERS, key=lambda t: -t['h'])[1], sorted(TOWERS, key=lambda t: -t['h'])[2]]:
    for ax in ('x', 'z'): ims.append((t, ax, slice_img(t, ax)))
Wd = sum(im.size[0]+20 for _, _, im in ims); Hd = max(im.size[1] for _, _, im in ims)+40
can = Image.new('RGB', (Wd, Hd), 'white'); dr = ImageDraw.Draw(can); xo = 0
for t, ax, im in ims:
    can.paste(im, (xo, 30)); dr.text((xo, 4), f"탑 {t['i']}(높이 {t['h']}) {'동서' if ax == 'x' else '남북'} 단면", fill='black', font=g.FS); xo += im.size[0]+20
can.save(C.PV/'고원밑A_단면.png'); print('단면', can.size)
