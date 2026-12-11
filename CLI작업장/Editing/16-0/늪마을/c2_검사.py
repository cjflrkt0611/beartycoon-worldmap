"""16-0 늪마을 검사(읽기만): 늪마을_칸.json·늪마을_새블록.pkl 을 정본 판독(판독_늪마을.npz) 위에 얹어 잰다. 결과 → 늪마을_검사.json
1 걷기: 세 들머리 흙길에서 반 칸 오르내림(계단 1칸)·사다리·문으로 닿는 곳(뛰기 없음). 집마다 안 바닥·위층, 널판 길 칸.
2 뜬 블록: 새 블록이 정본 땅(단단한 블록)에 26방으로 이어지는지 + 등·사다리·문·카펫 받침.
3 장대: 세로 기둥 맨 밑 바로 아래가 땅(물 바닥 포함, 물·공기 아님).
4 물: 물 칸 → 공기 0, 물 칸이 바뀐 것은 장대·받침돌·물 잠긴 사다리만.
5 보존: 전 블록이 기존 인공 블록(짙은 참나무·참나무·진흙 벽돌 반블록·돌벽돌 계단·흙길)인 칸 0, 설치 건물 상자와 겹침 0, 학원까지 거리.
6 블록 상태: 26.2 jar 의 blockstates 에 이름이 있고 속성 이름이 맞는지. 블록 엔티티 블록 0."""
import sys, json, pickle, collections, zipfile, math
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import m0_공통 as M
W = M.World()
D = json.load(open(HERE/'늪마을_칸.json', encoding='utf8')); P = pickle.load(open(HERE/'늪마을_새블록.pkl', 'rb'))
NEW, PART, deck, HOUSES, house_box = P['NEW'], P['PART'], P['deck'], P['HOUSES'], P['house_box']
nm = M.nm
def post(x, y, z):
    s = NEW.get((x, y, z))
    if s is not None: return s
    if not (W.X0 <= x <= W.X1 and W.Z0 <= z <= W.Z1 and W.Y0 <= y <= W.Y1): return 'air'
    return W.at(x, y, z)
PASSN = ('air', 'water', 'ladder', 'cobweb', 'moss_carpet', 'lily_pad')
def passable(s):
    n = nm(s)
    return n in PASSN or n in M.SOFT or n.endswith(('_door', '_carpet', '_pressure_plate', '_sapling')) or n == 'candle'
def surf(s, Y):
    """블록 윗면(반 칸 단위), 설 수 없으면 None."""
    n = nm(s)
    if passable(s) or n.endswith(('_fence', 'glass_pane', 'lantern', '_trapdoor')) or n in ('potted_fern', 'flower_pot'): return None
    if n.endswith('_slab'): return 2*Y+1 if 'type=bottom' in s else 2*Y+2
    return 2*Y+2
def stand(x, z, s):
    Y = (s-1)//2 if s % 2 else s//2-1
    b = post(x, Y, z)
    if surf(b, Y) != s: return False
    return passable(post(x, Y+1, z)) and passable(post(x, Y+2, z)) and nm(post(x, Y+1, z)) != 'water'
def is_stairs(x, z, s):
    Y = s//2-1
    return s % 2 == 0 and nm(post(x, Y, z)).endswith('_stairs')
# ---------------------------------------------------------------- 1 걷기
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
starts = []
for (sx, sz) in ((1908, 4138), (1908, 4202), (1844, 4318)):
    for x in range(sx-1, sx+2):
        for z in range(sz-1, sz+2):
            if W.topname[z-W.Z0, x-W.X0] == 'dirt_path':
                g = W.ground(x, z)
                if stand(x, z, 2*g+2): starts.append((x, z, 2*g+2))
seen = set(starts); q = collections.deque(starts); lad_seen = set()
BOX = (1830, 4080, 2135, 4405)
def push(p):
    if p not in seen: seen.add(p); q.append(p)
while q:
    p = q.popleft()
    if p[0] == 'L':
        _, x, y, z = p
        for yy in (y-1, y+1):
            if nm(post(x, yy, z)) == 'ladder': push(('L', x, yy, z))
        for dx, dz in D4:
            for s2 in range(2*y-1, 2*y+3):
                if stand(x+dx, z+dz, s2): push((x+dx, z+dz, s2))
        continue
    x, z, s = p
    for dx, dz in D4:
        nx, nz = x+dx, z+dz
        if not (BOX[0] <= nx <= BOX[2] and BOX[1] <= nz <= BOX[3]): continue
        for s2 in range(s-2, s+3):
            if abs(s2-s) == 2 and not (is_stairs(nx, nz, s2) if s2 > s else is_stairs(x, z, s)): continue
            if stand(nx, nz, s2): push((nx, nz, s2))
        fy = s//2
        for yy in (fy, fy+1):
            if nm(post(nx, yy, nz)) == 'ladder' and passable(post(nx, yy+1, nz)): push(('L', nx, yy, nz))
    fy = s//2                                                              # 서 있는 칸이 사다리 밑(같은 칸 사다리)
    if nm(post(x, fy, z)) == 'ladder': push(('L', x, fy, z))
reach = {(p[0], p[1]): p[2] for p in seen if p[0] != 'L'}
reach_s = {p for p in seen if p[0] != 'L'}
walk = {}
for hi, H in HOUSES.items():
    d = pickle.load(open(HERE/'집스냅숏'/f'h{hi}.pkl', 'rb')); mt = d['meta']
    ax, az, F = H['ax'], H['az'], H['F']; w, l = mt['w'], mt['l']
    inner = [(ax+x, az+z) for x in range(1, w-1) for z in range(1, l-1)]
    lv = {}
    for (x, z) in inner:
        for s in range(2*(F+1), 2*(F+1)+30):
            if (x, z, s) in reach_s: lv[s] = lv.get(s, 0)+1
    floors_ = collections.Counter()
    for (x, z) in inner:
        for s in range(2*(F+1), 2*(F+1)+30):
            if stand(x, z, s): floors_[s] += 1
    walk[hi] = dict(안_설자리={str(k/2): v for k, v in sorted(floors_.items()) if v >= 4}, 닿는곳={str(k/2): v for k, v in sorted(lv.items())},
                    층수=sum(1 for k, v in floors_.items() if v >= 4), 닿는층=sum(1 for k, v in floors_.items() if v >= 4 and lv.get(k, 0) > 0))
dk_all = len(deck); dk_ok = sum(1 for (x, z), (h, wi, s) in deck.items() if (x, z, h) in reach_s)
dk_by = collections.Counter(); dk_by_ok = collections.Counter()
for (x, z), (h, wi, s) in deck.items():
    dk_by[wi] += 1; dk_by_ok[wi] += (x, z, h) in reach_s
miss = [(x, z, h/2, wi+1) for (x, z), (h, wi, s) in deck.items() if (x, z, h) not in reach_s][:40]
# 물 사다리: 사다리 밑(물 속)에서 마루로 오를 수 있나(밑 칸에서 시작한 걷기)
lad_ok = {}
for hi, H in HOUSES.items():
    if not H.get('ladder'): continue
    (lx, lz), f = H['ladder']
    ys = sorted(y for (x, y, z), s in NEW.items() if (x, z) == (lx, lz) and nm(s) == 'ladder')
    top = ys[-1]; F = H['F']
    ox, oz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[f]
    lad_ok[hi] = dict(밑=ys[0], 꼭대기=top, 마루로나감=stand(lx-ox, lz-oz, 2*(F+1)), 밑에서물=nm(W.at(lx, ys[0], lz)) == 'water',
                      붙은칸_꽉참=all(nm(post(lx-ox, y, lz-oz)) not in ('air', 'water') for y in ys))
# ---------------------------------------------------------------- 2 뜬 블록
SOLIDW = W.issolid
newsolid = {k for k, s in NEW.items() if nm(s) not in ('air',)}
anch = set()
N26 = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
def world_solid(x, y, z):
    if (x, y, z) in NEW: return False
    if not (W.X0 <= x <= W.X1 and W.Z0 <= z <= W.Z1 and W.Y0 <= y <= W.Y1): return False
    return bool(SOLIDW[W.i(x, y, z)])
dq = collections.deque()
for k in newsolid:
    if any(world_solid(k[0]+a, k[1]+b, k[2]+c) for a, b, c in N26): anch.add(k); dq.append(k)
while dq:
    x, y, z = dq.popleft()
    for a, b, c in N26:
        k = (x+a, y+b, z+c)
        if k in newsolid and k not in anch: anch.add(k); dq.append(k)
floating = sorted(newsolid-anch)
att = []
FULLB = lambda s: nm(s) not in ('air', 'water', 'ladder', 'lantern', 'cobweb') and not nm(s).endswith(('_slab', '_stairs', '_fence', '_door', '_trapdoor', '_carpet', 'glass_pane', 'candle')) and nm(s) not in M.SOFT
for (x, y, z), s in NEW.items():
    n = nm(s)
    if n == 'lantern':
        ok = nm(post(x, y+1, z)) not in ('air', 'water') if 'hanging=true' in s else nm(post(x, y-1, z)) not in ('air', 'water')
    elif n == 'ladder':
        f = s.split('facing=')[1].split(',')[0].split(']')[0]; ox, oz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[f]
        ok = FULLB(post(x-ox, y, z-oz))
    elif n.endswith('_door') and 'half=lower' in s: ok = nm(post(x, y-1, z)) not in ('air', 'water')
    elif n.endswith('_carpet') or n in ('candle', 'potted_fern', 'flower_pot'): ok = nm(post(x, y-1, z)) not in ('air', 'water')
    else: continue
    if not ok: att.append(((x, y, z), s))
# ---------------------------------------------------------------- 3 장대
POSTS = ('spruce_log', 'mossy_cobblestone', 'dark_oak_log')
cols = collections.defaultdict(list)
for (x, y, z), s in NEW.items():
    if nm(s) in POSTS and ('axis=y' in s or nm(s) == 'mossy_cobblestone') and ('장대' in PART.get((x, y, z), '') or '기둥' in PART.get((x, y, z), '') or '등' in PART.get((x, y, z), '')):
        cols[(x, z)].append(y)
stilt_bad = []; stilt_n = 0
for (x, z), ys in cols.items():
    ys = sorted(ys); runs = [[ys[0]]]
    for y in ys[1:]:
        if y == runs[-1][-1]+1: runs[-1].append(y)
        else: runs.append([y])
    for r in runs:
        stilt_n += 1
        below = (x, r[0]-1, z)
        if below in NEW and nm(NEW[below]) not in ('air',): continue          # 다른 새 블록 위(마루·널판)
        if not world_solid(*below): stilt_bad.append((x, r[0], z, nm(post(*below))))
# ---------------------------------------------------------------- 4 물
cells = D['칸']
w2air = [c for c in cells if nm(c['전']) == 'water' and nm(c['후']) == 'air']
w2x = collections.Counter(nm(c['후'])+('(물잠김)' if 'waterlogged=true' in c['후'] else '') for c in cells if nm(c['전']) == 'water')
# ---------------------------------------------------------------- 5 보존
ARTN = {'dark_oak_planks', 'dark_oak_wood', 'oak_log', 'oak_leaves', 'mud_brick_slab', 'stone_brick_stairs', 'dirt_path'}
art_hit = [c for c in cells if nm(c['전']) in ARTN]
pre_kind = collections.Counter(nm(c['전']) for c in cells)
bx = json.load(open(M.WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
xs = [c['x'] for c in cells]; zs = [c['z'] for c in cells]; ys_ = [c['y'] for c in cells]
X0, X1, Z0, Z1 = min(xs), max(xs), min(zs), max(zs)
def bdist(b):
    x0, z0, x1, z1 = b['box'][:4]
    dx = max(x0-X1, X0-x1, 0); dz = max(z0-Z1, Z0-z1, 0); return math.hypot(dx, dz)
box_hit = [b['label'] for b in bx if bdist(b) == 0 and any(b['box'][0] <= c['x'] <= b['box'][2] and b['box'][1] <= c['z'] <= b['box'][3] for c in cells)]
near = sorted(bx, key=bdist)[:5]
academy = [b for b in bx if '학원' in b['label']]
acad = sorted(((round(bdist(b)), b['label'], b['box']) for b in academy))[:3]
# ---------------------------------------------------------------- 6 블록 상태
JAR = Path(r'C:\Users\처리\AppData\Roaming\.minecraft\versions\26.2\26.2.jar')
zf = zipfile.ZipFile(JAR); bs = {}
for n_ in {nm(c['후']) for c in cells}:
    try: bs[n_] = json.loads(zf.read(f'assets/minecraft/blockstates/{n_}.json'))
    except KeyError: bs[n_] = None
bad_state = []
for c in cells:
    s = c['후']; n_ = nm(s)
    if n_ == 'air': continue
    j = bs.get(n_)
    if j is None: bad_state.append((n_, '이름 없음')); continue
    if 'variants' in j and '[' in s:
        props = dict(kv.split('=') for kv in s.split('[')[1][:-1].split(','))
        vk = next(iter(j['variants'])); keys = {kv.split('=')[0] for kv in vk.split(',') if kv}
        extra = set(props)-keys-{'waterlogged', 'powered', 'open', 'hinge', 'occupied', 'signal_fire', 'lit', 'distance', 'persistent'}
        if extra: bad_state.append((n_, sorted(extra)))
BE = ('chest', 'barrel', 'bed', 'lectern', 'sign', 'banner', 'furnace', 'smoker', 'campfire', 'bell', 'brewing_stand', 'decorated_pot', 'chiseled_bookshelf', 'hopper', 'shulker')
be_hit = sorted({nm(c['후']) for c in cells if any(nm(c['후']).endswith(t) for t in BE)})
regions = sorted({f"r.{c['x'] >> 9}.{c['z'] >> 9}.mca" for c in cells})
after = collections.Counter(nm(c['후']) for c in cells)
res = dict(칸=len(cells), 리전=regions, 범위=[X0, Z0, X1, Z1], 높이=[min(ys_), max(ys_)],
           걷기=dict(시작칸=len(starts), 집=walk, 널판칸=dk_all, 널판닿음=dk_ok, 길별=[(i+1, dk_by_ok[i], dk_by[i]) for i in sorted(dk_by)], 못닿는널판예=miss),
           물사다리=lad_ok, 뜬블록=len(floating), 뜬블록예=floating[:20], 받침없음=len(att), 받침없음예=att[:20], 장대기둥=stilt_n, 뜬장대=len(stilt_bad), 뜬장대예=stilt_bad[:20],
           물에서공기=len(w2air), 물칸바뀜=dict(w2x), 인공블록바뀜=len(art_hit), 전블록종류=dict(pre_kind), 설치상자겹침=box_hit,
           가까운설치상자=[(round(bdist(b)), b['label']) for b in near], 학원=acad, 블록상태오류=bad_state[:20], 블록엔티티=be_hit, 후블록수=dict(after.most_common()))
json.dump(res, open(HERE/'늪마을_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
for k, v in res.items():
    if k not in ('후블록수',): print(k, ':', json.dumps(v, ensure_ascii=False, default=str)[:900])
