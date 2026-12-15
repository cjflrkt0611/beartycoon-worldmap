"""걷기 모델(읽기만): 정본 + 칸_<N>.json '후' 를 얹은 세계에서 입구 → 목적지 이어짐, 떨어진 곳 → 밖, 지름길(한쪽에서만).
python -I -X utf8 걷기.py 2|5 → 던전길찾기/<N>/걷기_<N>.json
사람 동작: 걷기, 1칸 오르기(머리 위 2칸 빔), 떨어지기(물 아니면 4칸 넘으면 '다침'으로 셈), 사다리·물 오르내리기. 퍼즐 장치는 없음(문은 칸 그대로)."""
import sys, json, collections; from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
N = int(sys.argv[1]); OUT = HERE.parent/str(N)
C = json.load(open(OUT/f'칸_{N}.json', encoding='utf8'))
FIN = {(c['x'], c['y'], c['z']): c['후'] for c in C} if sys.argv[2:] != ['전'] else {}
if sys.argv[2:] == ['전']: OUT = OUT/'_전'; OUT.mkdir(exist_ok=True)
if N == 2:
    BOX = (4396, 3612, 4480, 3716); YA, YB = -20, 40
    START = (4438, 23, 3708)
    GOAL = (4426, 4442, -12, -7, 3626, 3638)
    SC = {'승강기 다락문': dict(open={(4474, -1, 3686): 'minecraft:ladder[facing=west]'}, at=(4472, -11, 3686)),
          '도르래 방 북 문': dict(open={(4465, 0, 3673): 'minecraft:air', (4465, 1, 3673): 'minecraft:air'}, at=(4463, 1, 3674)),
          '관 뒤 굴 들머리 문': dict(open={(4445, 10, 3677): 'minecraft:air', (4445, 11, 3677): 'minecraft:air'}, at=(4446, 11, 3678))}
    LAND = {'바람 구멍 → 부품 창고': (4406, -1, 3639), '저울 바닥 → 도르래 방': (4471, -1, 3681), '모래시계 → 모래 늪': (4408, -13, 3680), '톱니 홀 물구덩이': (4445, -5, 3654)}
    OUTSIDE = lambda p: p[2] >= 3700 and p[1] >= 20
else:
    BOX = (2860, 1288, 2944, 1384); YA, YB = -14, 50
    START = (2911, 38, 1297)
    GOAL = (2900, 2912, -9, -3, 1363, 1377)
    SC = {'별빛 사다리(묘실 → 윗테)': dict(open={(2911, 14, 1361): 'minecraft:ladder[facing=north]'}, at=(2910, 13, 1361)),
          '굴뚝(밑굴 → 전구 방)': dict(open={(2916, 14, 1329): 'minecraft:ladder[facing=north]'}, at=(2917, 13, 1329)),
          '숨은 길(수정 정원 → 수정 틈)': dict(open={(2874, 14, 1328): 'minecraft:ladder[facing=north]'}, at=(2875, 13, 1328))}
    LAND = {'수정 틈 구멍 → 서쪽 선반 샘': None, '다리 구멍 → 심장 샘': None}
    OUTSIDE = lambda p: p[2] <= 1298 and p[1] >= 36
V, (ox, oz) = L.read_box(*BOX); K = io.REG.keys
nm = lambda s: s.split('[')[0].replace('minecraft:', '')
def blk(p, ov):
    if p in ov: return ov[p]
    if p in FIN: return FIN[p]
    x, y, z = p
    if not (0 <= x-ox < V.shape[2] and 0 <= z-oz < V.shape[1] and -64 <= y < 320): return 'minecraft:stone'
    return K[V[y+64, z-oz, x-ox]]
SOFT_END = ('_button', '_sign', '_wall_sign', '_pressure_plate', '_carpet', 'torch', '_banner', 'vine', 'lichen', '_roots', 'sapling')
SOFT = {'air', 'cave_air', 'ladder', 'lever', 'water', 'light', 'redstone_wire', 'rail', 'short_grass', 'fern', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'sculk_vein', 'glow_lichen', 'moss_carpet', 'spore_blossom', 'hanging_roots', 'pink_petals', 'leaf_litter', 'tripwire', 'cobweb', 'snow', 'small_amethyst_bud', 'medium_amethyst_bud', 'firefly_bush', 'bush', 'pale_hanging_moss'}
def ps(p, ov):
    s = blk(p, ov); n = nm(s)
    if n in SOFT or n.endswith(SOFT_END): return True
    if n.endswith('_door') and 'open=true' in s: return True
    if n.endswith('trapdoor') and 'open=true' in s: return True
    return False
def walk(starts, ov, E=None, par=None, safe=False):
    def stand(p): return ps(p, ov) and ps((p[0], p[1]+1, p[2]), ov)
    def support(p):
        n = nm(blk(p, ov)); b = (p[0], p[1]-1, p[2])
        return n in ('ladder', 'water') or not ps(b, ov) and not nm(blk(b, ov)).endswith(('_wall', '_fence'))
    def land(p):
        y = p[1]; n = 0
        while not support((p[0], y, p[2])) and y > YA: y -= 1; n += 1
        return (p[0], y, p[2]), n
    seen = set(starts); dq = collections.deque(starts); dmg = []
    while dq:
        p = dq.popleft(); x, y, z = p; nx = []; b = nm(blk(p, ov))
        if b in ('ladder', 'water') and stand((x, y+1, z)): nx.append((x, y+1, z))
        if b in ('ladder', 'water') and stand((x, y-1, z)): nx.append((x, y-1, z))
        if b == 'ladder' and not stand((x, y+1, z)):                        # 사다리 꼭대기에서 옆 바닥으로
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if stand((x+dx, y+1, z+dz)) and support((x+dx, y+1, z+dz)): nx.append((x+dx, y+1, z+dz))
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x+dx, y, z+dz)
            if stand(q):
                q2, n = land(q)
                if n > 3 and nm(blk(q2, ov)) != 'water': dmg.append((q, n))
                if safe and (n > 2 and nm(blk(q2, ov)) != 'water' or 'candle' in blk(q2, ov) or 'candle' in blk((q2[0], q2[1]-1, q2[2]), ov)): continue
                nx.append(q2)
            elif not ps(q, ov) and not nm(blk(q, ov)).endswith(('_wall', '_fence')) and stand((x+dx, y+1, z+dz)) and ps((x, y+2, z), ov): nx.append((x+dx, y+1, z+dz))
        for q in nx:
            if E is not None: E[q].append(p)
            if par is not None and q not in par: par[q] = p
            if q not in seen and ox < q[0] < ox+V.shape[2]-1 and YA < q[1] < YB and oz < q[2] < oz+V.shape[1]-1: seen.add(q); dq.append(q)
    return seen, dmg
def inbox(p, b): return b[0] <= p[0] <= b[1] and b[2] <= p[1] <= b[3] and b[4] <= p[2] <= b[5]
def near(seen, p): return any(abs(q[0]-p[0]) <= 1 and abs(q[2]-p[2]) <= 1 and -1 <= p[1]-q[1] <= 2 for q in seen)
def fix(starts, opened=()):
    op = set(opened)
    while True:
        ov = {}
        for k in op: ov.update(SC[k]['open'])
        seen, dmg = walk(list(starts), ov)
        new = [k for k in SC if k not in op and near(seen, SC[k]['at'])]
        if not new: return op, seen, dmg
        op |= set(new)
R = {}
s0, d0 = walk([START], {})
R['입구 → 목적지(지름길 모두 닫힘, 퍼즐 없음)'] = any(inbox(p, GOAL) for p in s0)
R['입구에서 닿는 서는 칸'] = len(s0)
R['지름길 여는 단추·레버에 닿음(안쪽 방까지 걸어서)'] = {k: near(s0, v['at']) for k, v in SC.items()}
R['4칸 넘게 떨어져 다치는 곳(물 아님)'] = sorted(set(d0))[:12]
g = [p for p in s0 if inbox(p, GOAL)]
if g:
    op, s1, _ = fix([g[0]])
    R['목적지 → 밖(지름길은 안쪽에서 엶)'] = any(OUTSIDE(p) for p in s1); R['목적지에서 연 지름길'] = sorted(op)
# 닿는 모든 서는 칸에서 밖으로 나갈 수 있는지(갇힘): 지름길 다 연 그래프를 거꾸로 훑음
ova = {}
for k in SC: ova.update(SC[k]['open'])
E = collections.defaultdict(list); s_all, _ = walk([START], ova, E)
outs = [p for p in s_all if OUTSIDE(p)]; back = set(outs); dq = collections.deque(outs)
while dq:
    q = dq.popleft()
    for p in E[q]:
        if p not in back: back.add(p); dq.append(p)
stuck = sorted(p for p in s_all if p not in back and p[1] < 24)
R['다 연 상태에서 닿는 칸'] = len(s_all); R['던전 안(Y24 밑) 밖으로 못 나가는 칸 수'] = len(stuck); R['밖으로 못 나가는 칸(앞 20)'] = stuck[:20]
# 입구 → 목적지 길(봇 시험용, 지름길 닫힘)
par = {START: None}; s_safe, _ = walk([START], {}, par=par, safe=True); g = [p for p in s_safe if inbox(p, GOAL)]
if g:
    path = [g[0]]
    while par[path[-1]] is not None: path.append(par[path[-1]])
    R['길(입구→목적지)'] = path[::-1]
json.dump(R, open(OUT/f'걷기_{N}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
for k, v in R.items():
    if k != '길(입구→목적지)': print(k, ':', json.dumps(v, ensure_ascii=False, default=str)[:400])
print('길 길이', len(R.get('길(입구→목적지)', [])))
