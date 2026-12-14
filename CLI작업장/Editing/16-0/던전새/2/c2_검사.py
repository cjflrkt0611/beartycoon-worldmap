"""2호 검사(읽기만): 걷기 모델(장치 상태별 닿는 방), 떨어질·받침 없는 블록, 물 샘, 자연 아닌 칸, 자작, 26.2 블록, 덮개, 입구 대칭, 빛.
python -I -X utf8 c2_검사.py → 검사.json"""
import sys, json, collections, itertools; from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
BL = json.load(open(WS/'QA/12-4/reports/reports/blocks.json', encoding='utf8'))
D = json.load(open(HERE/'설계.json', encoding='utf8')); D['ROOMS']['sc1']['상자'] = [4426, 4454, 58, 61, 3626, 3628]
C = json.load(open(HERE/'던전새2_칸.json', encoding='utf8'))['칸']
OLD = json.load(open(HERE.parents[1]/'던전옮김/옮김2_칸.json', encoding='utf8'))['칸']
OLDP = {(c['x'], c['y'], c['z']): c['전'] for c in OLD}
X0, X1, YA, YB, Z0, Z1 = 4390, 4486, 26, 92, 3612, 3716
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1)
K = io.REG.keys
FIN = {(c['x'], c['y'], c['z']): c['후'] for c in C}
def cur(p): return K[V[p[1]+64, p[2]-oz, p[0]-ox]]
def blk(p, ov=None):
    if ov and p in ov: return ov[p]
    return FIN.get(p) or cur(p)
nm = lambda s: s.split('[')[0].replace('minecraft:', '')
R = {}
# ---------- 1. 26.2 블록·속성, 자작 ----------
bad = []
for c in C:
    s = c['후']; n = s.split('[')[0]
    if n not in BL: bad.append(s); continue
    if '[' in s:
        pr = dict(kv.split('=') for kv in s[:-1].split('[', 1)[1].split(','))
        if any(k not in BL[n].get('properties', {}) or v not in BL[n]['properties'][k] for k, v in pr.items()): bad.append(s)
R['26.2에 없는 블록·속성'] = len(bad)
R['자작'] = sum('birch' in c['후'] for c in C)
# ---------- 2. 자연 아닌 칸을 바꾼 것(옛 2호 칸 빼고) ----------
NAT = {'air', 'cave_air', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'terracotta', 'stone', 'dirt', 'coarse_dirt', 'gravel', 'granite', 'diorite', 'andesite', 'deepslate', 'tuff', 'clay', 'cactus', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'calcite', 'water'}
def natural(n): return n in NAT or n.endswith('_terracotta') or n.endswith('_ore')
R['자연 아닌 칸 바꿈(옛 2호 칸 밖)'] = [(c['x'], c['y'], c['z'], c['전']) for c in C if (c['x'], c['y'], c['z']) not in OLDP and not natural(nm(c['전']))][:20]
# ---------- 3. 떨어질 블록·받침 ----------
GRAV = ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel')
AIRS = ('air', 'cave_air', 'water')
area = [(x, y, z) for x in range(4398, 4480) for y in range(30, 86) for z in range(3620, 3710)]
fall = [p for p in area if nm(blk(p)) in GRAV and nm(blk((p[0], p[1]-1, p[2]))) in AIRS]
R['떨어질 블록(밑 빈칸)'] = fall[:20]
DIR = dict(north=(0, 0, -1), south=(0, 0, 1), west=(-1, 0, 0), east=(1, 0, 0))
noatt = []
for p, s in FIN.items():
    n = nm(s)
    if n in ('ladder', 'acacia_wall_sign') or (n in ('stone_button', 'lever') and 'face=wall' in s):
        f = s.split('facing=')[1].split(',')[0].split(']')[0]; d = DIR[f]; q = (p[0]-d[0], p[1], p[2]-d[2])
        if nm(blk(q)) in AIRS + ('ladder',): noatt.append((p, n))
    if n in ('cactus',) and nm(blk((p[0], p[1]-1, p[2]))) not in ('sand', 'red_sand', 'cactus'): noatt.append((p, n))
plants = [p for p in area if nm(blk(p)) in ('cactus', 'dead_bush', 'short_dry_grass', 'tall_dry_grass') and nm(blk((p[0], p[1]-1, p[2]))) in AIRS]
R['받침 없는 붙임 블록'] = noatt[:20]; R['뜬 풀·선인장'] = plants[:20]
cact = [p for p in area if nm(blk(p)) == 'cactus' and any(nm(blk((p[0]+dx, p[1], p[2]+dz))) not in AIRS for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
R['옆이 막힌 선인장(부서짐)'] = cact[:10]
# ---------- 4. 물 샘 ----------
leak = []
for p, s in FIN.items():
    if nm(s) != 'water': continue
    for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        q = (p[0]+d[0], p[1]+d[1], p[2]+d[2])
        if nm(blk(q)) in ('air', 'cave_air'): leak.append(q)
R['물 샘(물 옆·밑 빈칸)'] = leak[:20]
# ---------- 5. 덮개: 방 천장 위 땅(서는 칸 위 막힌 칸 수) ----------
top = {}
for p in set(FIN) | set(OLDP):
    st = blk(p)
    if p[1] < 70 and nm(st) in ('air', 'cave_air', 'ladder', 'water', 'stone_button', 'lever', 'acacia_wall_sign', 'stone_pressure_plate', 'iron_door', 'chest', 'decorated_pot', 'iron_trapdoor') and not (4437 <= p[0] <= 4439 and p[2] >= 3687):
        top[(p[0], p[2])] = max(top.get((p[0], p[2]), -99), p[1])
cov = []
for (x, z), y0 in top.items():
    n = 0
    for y in range(y0+1, 100):
        if nm(blk((x, y, z))) in ('air', 'cave_air'): break
        n += 1
    cov.append((n, x, z, y0))
cov.sort(); R['던전 빈칸 위 막힌 칸 최소(땅까지, 입구 계단 빼고)'] = cov[:3]
# 땅 위로 드러난 땅속 방 칸(땅 Y69 이하 방이 하늘과 바로 닿음)
# ---------- 6. 입구 대칭(땅 위, 원래 땅 = 옛 칸이면 '전') ----------
def orig(p): return OLDP.get(p) or cur(p)
SOFT = ('air', 'cave_air', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'cactus')
G = {}
for x in range(4426, 4451):
    for y in range(70, 86):
        for z in range(3688, 3710):
            b_ = nm(blk((x, y, z)))
            if b_ not in ('air', 'cave_air', 'water') and ((x, y, z) in FIN or (2*D['MX']-x, y, z) in FIN): G[(x, y, z)] = b_
for p in list(G):
    if p[0] < 4426 or p[0] > 4450 or nm(blk(p)) in ('sand', 'sandstone', 'dead_bush', 'short_dry_grass', 'tall_dry_grass'): del G[p]          # 모래·풀 = 땅(옛 칸 되돌림 포함), 탑문 아님
MX = D['MX']; mir = lambda p: (2*MX-p[0], p[1], p[2])
fullst = {p: blk(p) for p in G}
R['입구 비대칭 칸'] = [(p, n, G.get(mir(p))) for p, n in G.items() if G.get(mir(p)) != n][:12]
R['입구 대칭'] = dict(칸=len(G), 모양=round(sum(mir(p) in G for p in G)/len(G), 3), 재질=round(sum(G.get(mir(p)) == n for p, n in G.items())/len(G), 3),
                    상태까지=round(sum(fullst.get(mir(p)) == s for p, s in fullst.items())/len(G), 3), 거울=f'x={MX}', 범위=[min(p[0] for p in G), max(p[0] for p in G), min(p[1] for p in G), max(p[1] for p in G), min(p[2] for p in G), max(p[2] for p in G)])
# ---------- 7. 걷기 모델 ----------
PASS = ('air', 'cave_air', 'ladder', 'stone_button', 'lever', 'acacia_wall_sign', 'stone_pressure_plate', 'water')
WRONG = {(x, 48, z) for x, z in D['GRID'] if (x-4463, 3639-z) not in {tuple(r) for r in D['RIGHT']}}
def state(open_):
    ov = {}
    for k in ('N', 'S', 'E'):
        on = (k in 'NS' and 'br' not in open_) or (k == 'E' and 'br' not in open_ and False) or 'br' in open_ and True
        for x, y, z, s in D['ARMCELLS'][k]: ov[(x, y, z)] = s if (k == 'E' or 'br' in open_) else 'minecraft:cave_air'
    sx1, sx2, sz1, sz2 = D['SCALE']
    if 'scale' in open_:
        for x in range(sx1, sx2+1):
            for z in range(sz1, sz2+1):
                for y in range(53, 58): ov[(x, y, z)] = 'minecraft:air'
    px1, px2, pz1, pz2 = D['PLUG']
    if 'sand' in open_:
        for x in range(px1, px2+1):
            for z in range(pz1, pz2+1):
                for y in (46, 47): ov[(x, y, z)] = 'minecraft:air'
    if 'lift' in open_: ov[tuple(D['TRAP'])] = 'minecraft:ladder'
    for k in ('plate', 'key', 'se', 'fin'):
        if k in open_:
            x, y, z, _ = D['DOORS'][k]; ov[(x, y, z)] = ov[(x, y+1, z)] = 'minecraft:air'
    return ov
def walk(starts, ov):
    def ps(p): return nm(blk(p, ov)) in PASS and p not in WRONG
    def solid(p): b = nm(blk(p, ov)); return b not in PASS and not b.endswith('_wall')
    def stand(p): return ps(p) and ps((p[0], p[1]+1, p[2]))
    def support(p): b = blk((p[0], p[1]-1, p[2]), ov); return nm(blk(p, ov)) in ('ladder', 'water') or (nm(b) not in PASS and not nm(b).endswith('_wall')) or (p[0], p[1]-1, p[2]) in WRONG
    def land(p):
        y = p[1]; n = 0
        while not support((p[0], y, p[2])) and y > YA: y -= 1; n += 1
        return (p[0], y, p[2]), n
    seen = set(); dq = collections.deque(); dmg = []
    for s in starts: seen.add(s); dq.append(s)
    while dq:
        p = dq.popleft(); x, y, z = p; nx = []
        b = nm(blk(p, ov))
        if b in ('ladder', 'water') and stand((x, y+1, z)): nx.append((x, y+1, z))
        if b == 'ladder' and stand((x, y-1, z)): nx.append((x, y-1, z))
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x+dx, y, z+dz)
            if stand(q):
                q2, n = land(q)
                if n > 3 and nm(blk(q2, ov)) != 'water': dmg.append((q, n))
                nx.append(q2)
            elif solid(q) and stand((x+dx, y+1, z+dz)) and ps((x, y+2, z)): nx.append((x+dx, y+1, z+dz))
        for q in nx:
            if q not in seen and X0 < q[0] < X1 and YA < q[1] < YB and Z0 < q[2] < Z1: seen.add(q); dq.append(q)
    return seen, dmg
def inbox(p, b): x1, x2, y1, y2, z1, z2 = b; return x1 <= p[0] <= x2 and y1 <= p[1] <= y2 and z1 <= p[2] <= z2
def rooms(seen): return sorted(k for k, r in D['ROOMS'].items() if any(inbox(p, r['상자']) for p in seen))
def near(seen, p, r=1): return any(abs(q[0]-p[0]) <= r and abs(q[2]-p[2]) <= r and -1 <= p[1]-q[1] <= 2 for q in seen)
START = (4438, 71, 3709)
def can(dev, seen):
    c = D['CHESTS']
    if dev == 'br': return any(near(seen, b[:3]) for b in D['BTN_BR'])
    if dev == 'scale': return near(seen, c['items'][:3]) and near(seen, D['POTS'][0][0])
    if dev == 'sand': return near(seen, c['disc'][:3]) and near(seen, D['JUKE'])
    if dev == 'lift': return near(seen, D['LEVER'])
    if dev == 'plate': return near(seen, D['BTN']['start'][:3]) or near(seen, D['BTN']['north'][:3])
    if dev == 'key': return near(seen, c['key'][:3]) and any(inbox(p, [4462, 4468, 48, 51, 3625, 3628]) for p in seen)
    if dev in ('se', 'fin'): return near(seen, D['BTN'][dev][:3])
DEVS = ['br', 'scale', 'sand', 'lift', 'plate', 'key', 'se', 'fin']
def fix(starts, open0=(), ban=()):
    op = set(open0); order = []
    while True:
        seen, dmg = walk(starts, state(op)); new = [d for d in DEVS if d not in op and d not in ban and can(d, seen)]
        if not new: return op, seen, order, dmg
        op |= set(new); order.append(new)
W = {}
s0, _ = walk([START], state(set()))
W['모두 닫힘(다리 동서)'] = rooms(s0)
op, seen, order, dmg = fix([START])
W['푸는 차례(열린 장치)'] = order; W['다 풀면 닿는 방'] = rooms(seen); W['떨어져 다치는 곳(4칸 넘게, 물 아님)'] = dmg[:10]
W['끝 방 닿음'] = 'fin' in rooms(seen)
for b in ['br', 'scale', 'sand', 'lift', 'plate', 'key']:
    o2, s2, _, _ = fix([START], ban=(b,)); W[f'{b} 못 열면: 끝 방'] = 'fin' in rooms(s2); W[f'{b} 못 열면: 닿는 방'] = rooms(s2)
# 끝에서 밖
fin_p = (4434, 36, 3636)
o3, s3, _, _ = fix([fin_p], open0={'plate', 'key'})
W['끝 방 → 밖(탑문 앞)'] = START in s3 or any(p[2] >= 3706 and p[1] >= 71 for p in s3)
# 떨어진 곳마다 돌아옴
LAND = {'톱니 홀 물구덩이': ((4445, 43, 3654), ()), '부품 창고 웅덩이(바람 구멍)': ((4406, 47, 3639), ()),
        '도르래 방 웅덩이(저울)': ((4471, 47, 3681), ('scale',)), '모래 늪 웅덩이(모래시계)': ((4408, 35, 3680), ('sand',))}
for k, (p, o) in LAND.items():
    o4, s4, _, _ = fix([p], open0=o); W[f'떨어진 곳 → 밖: {k}'] = any(q[2] >= 3706 and q[1] >= 71 for q in s4)
# 지름길이 한쪽에서만: 닫힌 채 바깥 쪽에서 단추에 닿는지
o5, s5, _, _ = fix([START], ban=('se', 'fin', 'lift'))
W['지름길 단추(닫힌 채 바깥에서 닿음)'] = {k: near(s5, D['BTN'][k][:3]) for k in ('se', 'fin')} | {'lift': near(s5, D['LEVER'])}
W['지름길 단추(다 열기 전, 끝 방 쪽에서 닿음)'] = '위 푸는 차례에 se·fin·lift 가 열린 것으로 봄'
R['걷기'] = W
# ---------- 8. 고리(방 그래프, 다 연 상태) ----------
ov = state(set(DEVS)); seen, _ = walk([START], ov)
def room_of(p):
    for k in ('gh', 'top'):
        pass
    for k, r in D['ROOMS'].items():
        if k in ('top', 'gh'): continue
        if inbox(p, r['상자']): return k
    if inbox(p, D['ROOMS']['gh']['상자']): return 'top' if p[1] >= 57 else 'gh'
    return None
R['방 수'] = len(D['ROOMS'])
json.dump(R, open(HERE/'검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
for k, v in R.items(): print(k, ':', json.dumps(v, ensure_ascii=False, default=str)[:600])
