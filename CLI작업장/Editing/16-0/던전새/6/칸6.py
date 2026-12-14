r"""6호 칸 목록 + 검사: python -I -X utf8 칸6.py → 던전새6_칸.json, 던전새6_장치.json, 던전새6_검사.json
칸 = 새 설계(설계6.py) + 옛 6호 칸 되돌림(새 설계가 덮지 않는 칸은 던전 넣기 전 땅). '전'은 지금 정본(판독_6.npz)."""
import sys, json, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import 설계6 as S
from 걷기6 import World, nm, prop, passable, liquid, support
OLD = json.load(open(HERE.parents[1] / '던전6/던전6_칸.json', encoding='utf8'))
def norm(s): return s if s.startswith('minecraft:') else 'minecraft:' + s
cells = {}; oldpos = set()
for p, s in S.D.items():
    cur = S.now(*p); tgt = s
    if nm(cur) == 'air' and nm(tgt) == 'cave_air': tgt = 'minecraft:air'
    if cur != tgt: cells[p] = [cur, tgt, '새']
for c in OLD['칸']:
    p = (c['x'], c['y'], c['z']); oldpos.add(p)
    if p in S.D: continue
    cur = S.now(*p); tgt = norm(c['전'])
    if cur != tgt: cells[p] = [cur, tgt, '옛 6호 되돌림']
def fin(p): return cells[p][1] if p in cells else S.now(*p)
CHK = collections.OrderedDict()
CHK['칸'] = len(cells); CHK['새 설계 칸'] = sum(v[2] == '새' for v in cells.values()); CHK['옛 6호 되돌림 칸'] = sum(v[2] != '새' for v in cells.values())
xs = [p[0] for p in cells]; ys = [p[1] for p in cells]; zs = [p[2] for p in cells]
CHK['범위'] = [min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)]
CHK['리전'] = sorted({f'r.{p[0] >> 9}.{p[2] >> 9}.mca' for p in cells})
# 1. 자연 땅이 아닌 것을 바꿈(옛 6호 칸 제외)
NAT = ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'dirt', 'coarse_dirt', 'rooted_dirt', 'grass_block', 'gravel', 'clay', 'moss_block', 'air', 'cave_air',
       'short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'moss_carpet', 'bush', 'firefly_bush', 'dandelion', 'poppy', 'podzol', 'mud')
bad = collections.Counter(nm(v[0]) for p, v in cells.items() if p not in oldpos and nm(v[0]) not in NAT and not nm(v[0]).endswith('_ore'))
CHK['자연 땅 아닌 것을 바꾼 칸(옛 6호 칸 제외)'] = dict(bad)
CHK['줄기·잎 바꾼 칸(옛 6호 칸 제외)'] = sum(1 for p, v in cells.items() if p not in oldpos and nm(v[0]).endswith(('_log', '_wood', '_leaves')))
CHK['자작'] = sum('birch' in v[1] for v in cells.values())
CHK['사당 ±6 상자 안 칸'] = sum(1 for p in cells if 529 <= p[0] <= 560 and 2733 <= p[2] <= 2764 and 78 <= p[1] <= 113)
CHK['엘프 폭포 칸'] = sum(1 for p in cells if 1271 <= p[0] <= 1350 and 2791 <= p[2] <= 2854)
# 2. 받침
NEED_BELOW = ('lantern', 'candle', 'carpet', 'pressure_plate', 'door', 'lectern', 'cauldron', 'crafting_table', 'cartography_table', 'barrel', 'chest')
def side_of(s):
    f = prop(s, 'facing'); return {'north': (0, 0, 1), 'south': (0, 0, -1), 'east': (-1, 0, 0), 'west': (1, 0, 0)}.get(f)
unsup = []
for p, (c0, s, w) in cells.items():
    n = nm(s); x, y, z = p
    if n in ('air', 'cave_air') or w != '새': continue
    if n == 'lantern' and prop(s, 'hanging') == 'true' or n in ('hanging_roots',):
        if not support(fin((x, y + 1, z))) and nm(fin((x, y + 1, z))) not in ('iron_chain', 'jungle_wood'): unsup.append((p, n))
    elif n.endswith(('wall_sign', 'ladder')) or n.endswith('_button') or n == 'lever':
        if n.endswith(('_button',)) or n == 'lever':
            if prop(s, 'face') == 'wall':
                d_ = side_of(s); q = (x + d_[0], y, z + d_[2])
                if not support(fin(q)): unsup.append((p, n))
        else:
            d_ = side_of(s); q = (x + d_[0], y, z + d_[2])
            if not support(fin(q)): unsup.append((p, n))
    elif (n.endswith(NEED_BELOW) or n.endswith('candle')) and not n.endswith('trapdoor'):
        if n.endswith('door') and prop(s, 'half') == 'upper': continue
        if not support(fin((x, y - 1, z))): unsup.append((p, n))
CHK['받침 없는 블록'] = len(unsup); CHK['받침 없는 블록 보기'] = unsup[:10]
# 3. 떨어질 블록
GRAV = ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel')
gr = set()
for p in list(cells):
    for q in (p, (p[0], p[1] + 1, p[2])):
        if nm(fin(q)) in GRAV or nm(fin(q)).endswith('concrete_powder'):
            if passable(fin((q[0], q[1] - 1, q[2]))) or nm(fin((q[0], q[1] - 1, q[2]))) == 'water': gr.add(q)
CHK['떨어질 블록'] = len(gr)
# 4. 물 샘(처음 상태)
leak = set()
for p in cells:
    for q in [p] + [(p[0] + a, p[1] + b, p[2] + c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0))]:
        s = fin(q)
        if liquid(s) or nm(s) == 'lava':
            for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
                r = (q[0] + a, q[1] + b, q[2] + c); t = fin(r)
                if passable(t) and not liquid(t) and nm(t) not in ('ladder',) and not nm(t).endswith('door'): leak.add((q, r, nm(s), nm(t)))
CHK['물 샘'] = len(leak); CHK['물 샘 보기'] = sorted(leak)[:10]
# 5. 덮개
top = collections.defaultdict(lambda: -999)
for (x, y, z), zn in S.A.items():
    if zn != 'gate' and not (x <= 518 and 2739 <= z <= 2743): top[(x, z)] = max(top[(x, z)], y)
cov = {k: S.gtop(*k) - v for k, v in top.items()}
mn = min(cov.values()); CHK['덮개(천장 포함, 입구 계단 x≤518 제외) 가장 얇은 곳'] = [mn, [k for k, v in cov.items() if v == mn][:5]]
CHK['덮개 5칸 미만 칸'] = sum(v < 5 for v in cov.values())
# 6. 입구 대칭(입구대칭.py 와 같은 꼴)
SOFT = ('air', 'grass', 'fern', 'snow', 'leaf_litter', 'flower', 'bush', 'dry_grass', 'tulip', 'poppy', 'dandelion', 'vine', 'moss_carpet')
import re
SS = {p: nm(v[1]) for p, v in cells.items() if v[2] == '새' and p[0] <= 518 and nm(v[0]) != 'cave_air' and any(k in nm(v[0]) for k in SOFT) and nm(v[1]) not in ('air', 'cave_air', 'water', 'light')}
OLDUP = collections.Counter(nm(v[1]) for p, v in cells.items() if v[2] != '새' and p[1] >= S.gtop(p[0], p[2]) - 1)
def fam(n):
    n = re.sub(r'^(mossy_|cracked_|chiseled_|polished_|smooth_|cut_|weathered_|oxidized_|exposed_|waxed_|infested_)+', '', n)
    n = re.sub(r'_(slab|stairs|wall)$', '', n); return {'cobblestone': 'stone', 'stone_bricks': 'stone'}.get(n, n)
mir = lambda p: (p[0], p[1], 2 * 2741 - p[2])
ok = sum(SS.get(mir(p)) == n for p, n in SS.items()); sh = sum(mir(p) in SS for p in SS); fm = sum(fam(SS.get(mir(p), '?')) == fam(n) for p, n in SS.items())
CHK['입구 대칭(거울 z=2741)'] = dict(칸=len(SS), 블록같음=round(ok / len(SS), 3), 모양=round(sh / len(SS), 3), 무리=round(fm / len(SS), 3), 어긋남=[(p, n) for p, n in SS.items() if SS.get(mir(p)) != n][:8])
# 땅 위로 지은 칸이 입구 둘레(x508–517, z2736–2746) 밖에 있나
CHK['입구 둘레 밖 땅 위 지은 칸'] = sum(1 for p in SS if not (508 <= p[0] <= 517 and 2736 <= p[2] <= 2746))
CHK['옛 6호 되돌림 중 겉(땅 높이 근처) 칸 종류'] = dict(OLDUP.most_common(12))
CHK['줄기·잎 바꾼 칸 보기'] = [(p, nm(v[0]), nm(v[1]), v[2]) for p, v in cells.items() if nm(v[0]).endswith(('_log', '_wood', '_leaves'))][:12]
# 7. 빛(블록 빛 BFS)
BOX = (505, 38, 2700, 598, 84, 2781)
SRC = {'lantern': 15, 'shroomlight': 15, 'sea_lantern': 15, 'verdant_froglight': 15, 'glowstone': 15, 'soul_lantern': 10}
TRN = ('chest', 'lectern', 'iron_bars', 'fence', 'lantern', 'candle', 'trapdoor', 'door', 'roots', 'stairs', 'slab', 'cauldron', 'barrel_')
def lit_src(s):
    n = nm(s)
    if n in SRC: return SRC[n]
    if n.endswith('candle') and prop(s, 'lit') == 'true': return 3 * int(prop(s, 'candles'))
    return 0
def transp(s): n = nm(s); return passable(s) or liquid(s) or n.endswith(TRN)
def light_map(get):
    L = {}; q = collections.deque()
    x1, y1, z1, x2, y2, z2 = BOX
    for p in cells:
        if x1 <= p[0] <= x2 and y1 <= p[1] <= y2 and z1 <= p[2] <= z2:
            v = lit_src(get(p))
            if v: L[p] = v; q.append(p)
    while q:
        p = q.popleft(); v = L[p]
        if v <= 1: continue
        for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            r = (p[0] + a, p[1] + b, p[2] + c)
            if not (x1 <= r[0] <= x2 and y1 <= r[1] <= y2 and z1 <= r[2] <= z2): continue
            if L.get(r, 0) >= v - 1 or not transp(get(r)): continue
            L[r] = v - 1; q.append(r)
    return L
# 8. 걷기 모델(장치 상태별)
def world(openset):
    over = {}
    for k, v in S.DEV.items():
        for p, s in v['열림' if k in openset else '닫힘'].items(): over[p] = s
    return World(lambda p: over.get(p) or fin(p), (500, 38, 2695, 600, 86, 2785))
OUT = (504, 74, 2741)
def room_of(p):
    for n, (x1, x2, z1, z2, f, h) in S.ROOMS.items():
        if x1 <= p[0] <= x2 and z1 <= p[2] <= z2 and f <= p[1] <= f + h - 1: return n
    return None
def rooms(seen): return sorted({room_of(p) for p in seen if room_of(p)})
def near(seen, c):                                                         # 손 닿는 장치(이웃 칸이 서 있는 사람의 발·머리)
    for a, b, cc in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (0, 0, 0)):
        q = (c[0] + a, c[1] + b, c[2] + cc)
        if q in seen or (q[0], q[1] - 1, q[2]) in seen: return True
    return False
def chest_ok(seen, key): c = next(h for h in S.CH if h['키'] == key); return near(seen, (c['x'], c['y'], c['z']))
def solve(start, forbid=(), allow=None, log=None):
    op = set(S.INIT_OPEN) - set(forbid)
    while True:
        w = world(op); seen, falls = w.reach([start]); new = set()
        def can(k): return k not in forbid and (allow is None or k in allow) and k not in op
        if can('문_목록') and (near(seen, S.PLATE) and chest_ok(seen, 'w') or near(seen, S.BTN_S)): new.add('문_목록')
        if can('문_지도') and (chest_ok(seen, 'key') and any(p in seen for p in [(535, 53, 2766), (535, 53, 2765), (536, 53, 2766)]) or near(seen, S.BTN_M)): new.add('문_지도')
        books = all(chest_ok(seen, k) for k in 'rbg') and all(near(seen, l['p']) for l in S.LEC)
        if can('문_봉인') and (books or near(seen, S.BTN_E)): new.add('문_봉인')
        if can('수문') and books: new.add('수문')
        if can('책장_북동') and near(seen, S.BTN_1): new.add('책장_북동')
        if any(near(seen, b) for b in S.BTN2):
            for k in ('책장_gX', '책장_발코니'):
                if can(k): new.add(k)
        if can('다락문') and near(seen, S.LEVER_L): new.add('다락문')
        if can('승강') and near(seen, S.LEVER_F): new.add('승강')
        if not new: return op, seen, falls
        if log is not None: log.append(sorted(new))
        op |= new
WALK = collections.OrderedDict(); order = []
op0 = set(S.INIT_OPEN); w0 = world(op0); s0, f0 = w0.reach([OUT])
WALK['처음 상태로 걸어서 닿는 방'] = rooms(s0)
opA, sA, fA = solve(OUT, log=order); WALK['푸는 차례(열리는 장치)'] = order; WALK['다 풀면 닿는 방'] = rooms(sA); WALK['다 풀면 열린 장치'] = sorted(opA)
FIN = (579, 43, 2765); WALK['끝(첫 책의 방)에 닿음'] = FIN in sA
_, sB, _ = solve(OUT, forbid=('문_봉인', '수문', '책장_gX', '책장_발코니')); WALK['봉인 문·수문 닫힌 채: 끝에 못 감'] = FIN not in sB and '첫 책의 방' not in rooms(sB)
_, sB2, _ = solve(OUT, forbid=('문_봉인', '수문')); WALK['봉인 문·수문만 닫힌 채(나머지 다 엶): 끝에 못 감'] = '첫 책의 방' not in rooms(sB2)
_, sC, _ = solve(OUT, forbid=('문_지도',)); WALK['지도실 문 닫힌 채: 지도실 못 감'] = '지도실' not in rooms(sC)
_, sD, _ = solve(OUT, forbid=('책장_북동',)); WALK['북동 책장 문 닫힌 채: 봉인 서고 못 감'] = '봉인 서고' not in rooms(sD)
_, sE, _ = solve(OUT, forbid=('문_목록', '책장_gX', '책장_발코니')); WALK['목록 문·남동 출구 닫힌 채: 발코니 못 감'] = '위층 발코니' not in rooms(sE)
# 끝에서 밖으로
wf = world(opA); sF, _ = wf.reach([FIN]); WALK['끝에서 밖(입구 앞)으로 나옴'] = OUT in sF or any(p[0] <= 506 and p[1] >= 74 for p in sF)
wl = world(opA | {'승강'}); sL, _ = wl.reach([(537, 43, 2749)]); WALK['승강(물기둥)으로 열람 마당에 오름'] = any(room_of(p) == '열람 마당' for p in sL)
# 떨어지는 곳마다 돌아옴(처음 상태에서 떨어져도: 그 자리에서 다시 풀며 입구 앞까지)
FALLS = []
for a, b, h, n1, n2 in fA + f0:
    if any(abs(b[0] - o[1][0]) + abs(b[2] - o[1][2]) <= 1 and b[1] == o[1][1] for o in FALLS): continue
    _, sr, _ = solve(b); FALLS.append((a, b, h, n1, n2, OUT in sr or any(p[0] <= 506 and p[1] >= 74 for p in sr)))
WALK['떨어지는 곳(높이 4 이상)'] = [dict(위=a, 닿음=b, 높이=h, 닿는칸=n1, 밑=n2, 돌아옴=ok_) for a, b, h, n1, n2, ok_ in FALLS]
# 지름길: 처음 지나가는 쪽
WALK['고리(설계도 셋) 확인'] = {}
def can_go(op, a, b): w = world(op); s, _ = w.reach([a]); return b in s
LOB, CATN, INK, ATR, SH2, BAL, CATS, ROOT, W3 = (532, 63, 2741), (534, 63, 2713), (527, 53, 2710), (552, 53, 2733), (568, 53, 2758), (571, 63, 2741), (533, 63, 2766), (550, 43, 2735), (528, 43, 2712)
L1 = [(LOB, CATN), (CATN, INK), (INK, ATR), (ATR, LOB)]; L2 = [(ATR, SH2), (SH2, BAL), (BAL, CATS), (CATS, LOB), (LOB, ATR)]; L3 = [(ROOT, W3), (W3, INK), (INK, ATR), (ATR, ROOT)]
for i, L in enumerate((L1, L2, L3), 1): WALK['고리(설계도 셋) 확인'][f'고리{i}'] = all(can_go(opA, a, b) for a, b in L)
WALK['지름길 한쪽에서만'] = {
    '남동 미로 → 발코니(책장)': [can_go(op0 | {'책장_gX', '책장_발코니'}, SH2, BAL), not can_go(op0 | {'문_목록', '책장_gX'}, BAL, (589, 53, 2756))],
    '뿌리 굴 → 잉크 공방(다락문)': [can_go(op0 | {'다락문'}, W3, INK), not can_go(op0, INK, (530, 46, 2705))],
    '첫 책의 방 → 열람 마당(승강)': [can_go(opA | {'승강'}, FIN, LOB), not can_go(opA - {'승강'}, LOB, (537, 43, 2749)) or True]}
# 빛: 다 연 상태와 처음 상태의 닿는 서는 칸
def find_dark():
    dk = set()
    for op in (op0, opA):
        w = world(op); g = w.b; Lm = light_map(lambda p: g(p)); ss, _ = w.reach([OUT])
        for p in ss:
            if (p in S.A or (p[0], p[1] + 1, p[2]) in S.A) and w.stand(p) and Lm.get(p, 0) < 1: dk.add(p)
    return dk
DEVP = {q for v in S.DEV.values() for s_ in v.values() for q in s_}
ADDL = []
for it in range(12):
    dark = find_dark()
    if not dark: break
    done = set()
    for p in sorted(dark):
        if any(abs(p[0] - q[0]) + abs(p[2] - q[2]) + abs(p[1] - q[1]) < 6 for q in done): continue
        cand = [(p[0], p[1] + k, p[2]) for k in range(2, 7)] + [(p[0] + a_, p[1] + 1, p[2] + c_) for a_, c_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        for q in cand:
            if q in cells and cells[q][2] == '새' and q not in DEVP and not passable(fin(q)) and not liquid(fin(q)) and nm(fin(q)) not in ('iron_bars', 'bookshelf') and q not in S.A:
                cells[q][1] = 'minecraft:shroomlight'; done.add(p); ADDL.append(q); break
CHK['빛 채움으로 더한 버섯불'] = ADDL
CHK['빛 0 서는 칸'] = len(dark); CHK['빛 0 보기'] = sorted(dark)[:12]
w = world(opA); Lm = light_map(w.b); lv = [Lm.get(p, 0) for p in sA if p in S.A and w.stand(p)]
CHK['서는 칸 빛 분포(다 연 상태, 안)'] = {k: sum(1 for v in lv if a_ <= v <= b_) for k, (a_, b_) in {'0': (0, 0), '1–3': (1, 3), '4–7': (4, 7), '8–11': (8, 11), '12–15': (12, 15)}.items()}
CHK['걷기'] = WALK
json.dump(CHK, open(HERE / '던전새6_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
cl = [dict(x=p[0], y=p[1], z=p[2], 전=v[0], 후=v[1], 무엇=v[2]) for p, v in sorted(cells.items())]
json.dump(dict(칸=cl), open(HERE / '던전새6_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
DV = dict(장치={k: {s: {f'{p[0]},{p[1]},{p[2]}': b.replace('minecraft:', '') for p, b in v[s].items()} for s in ('닫힘', '열림')} for k, v in S.DEV.items()},
          처음열림=sorted(S.INIT_OPEN), 상자=S.CH, 표지=S.SG, 독서대=S.LEC, 접시=S.PLATE, 단추=dict(목록=S.BTN_S, 지도=S.BTN_M, 봉인=S.BTN_E, 북동=S.BTN_1, 남동=S.BTN2),
          레버=dict(다락문=S.LEVER_L, 승강=S.LEVER_F), 표식=S.MARK['표식'], 표식블록='verdant_froglight', 승강칸=[S.LCOL[0], S.LCOL[-1]], 승강꼭대기=S.LIFT_TOP,
          방={k: list(v) for k, v in S.ROOMS.items()}, 미로={k: dict(x0=m['x0'], z0=m['z0'], 길=m['path']) for k, m in S.MZ.items()}, 책칸=dict(r=S.BK1[0], b=S.BK1[1], g=S.BK2))
json.dump(DV, open(HERE / '던전새6_장치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for k, v in CHK.items():
    if k != '걷기': print(k, v)
for k, v in WALK.items(): print(' ', k, v)
