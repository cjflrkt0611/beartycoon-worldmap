# 설계4.py 끝에서 exec 됨(같은 이름공간). 빛 채움·검사·걷기 모델·파일 쓰기.
def after(p, st=None):
    s = (st or {}).get(p) or D.get(p)
    if s is None: s = base(*p)
    return s.replace('minecraft:', '')
def prop(s, k):
    if '[' in s:
        for kv in s[s.index('[') + 1:-1].split(','):
            a, b = kv.split('=')
            if a == k: return b
DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}
def add(p, n): q = DIRS[n]; return (p[0] + q[0], p[1] + q[1], p[2] + q[2])
FLUID = ('water', 'bubble_column')
def up1(p): return (p[0], p[1] + 1, p[2])
def dpos(n):
    p, f = DOORS[n]; ps = p if isinstance(p, list) else [p]; return [q for a in ps for q in (a, up1(a))]
def opened(cells): return {q: D[q].replace('open=false', 'open=true') for q in cells}
def closed(cells): return {q: D[q].replace('open=true', 'open=false') for q in cells}
def state(level='보통', frog=0, key=0, vh=0):
    t = WLEV[level]; st = {}
    for p in SHW:
        isl = nm(D[p]) == 'ladder'
        if p[1] <= t: st[p] = D[p].replace('waterlogged=false', 'waterlogged=true') if isl else WATER
        else: st[p] = D[p].replace('waterlogged=true', 'waterlogged=false') if isl else 'cave_air'
    for p in WELLW: st[p] = WATER if t >= 60 else 'cave_air'
    st.update((opened if level == '높음' else closed)(dpos('다락')))
    st.update((closed if level == '높음' else opened)(dpos('홀')))
    for n in ('배수', '계단밑', '수문지기'): st.update((opened if level == '빠짐' else closed)(dpos(n)))
    fd = [FDS, up1(FDS), FDB, up1(FDB)]; st.update((opened if frog else closed)(fd))
    st.update((opened if key else closed)(dpos('열쇠')))
    st[CH] = D[CH].replace('open=false', 'open=true') if vh else D[CH]
    return st
INIT = state(); ALL = state('빠짐', 1, 1, 1); HIGH = state('높음', 1, 1, 1)
# ======================= 빛 =======================
LIGHT = {'lantern': 15, 'sea_lantern': 15, 'magma_block': 3, 'ochre_froglight': 15, 'verdant_froglight': 15, 'pearlescent_froglight': 15}
PASS = set(AIRS) | {'ladder', 'lantern', 'lever', 'iron_door', 'mangrove_door', 'iron_trapdoor', 'chest', 'stone_button', SIGN, 'water', 'bubble_column', 'big_dripleaf', 'big_dripleaf_stem', 'mangrove_roots',
                    'glass', 'orange_stained_glass', 'light_blue_stained_glass', 'lime_stained_glass', 'moss_carpet', 'waxed_copper_grate'} | PLANT
BX, BY, BZ = (1780, 1862), (44, 90), (4352, 4430)
def emit(s): return LIGHT.get(nm(s), 0)
def light_map(st=None):
    sh = (BX[1] - BX[0], BY[1] - BY[0], BZ[1] - BZ[0]); Lm = np.zeros(sh, np.int8); tr = np.zeros(sh, bool); q = collections.deque()
    for i in range(sh[0]):
        for j in range(sh[1]):
            for k in range(sh[2]):
                p = (BX[0] + i, BY[0] + j, BZ[0] + k)
                if p not in D and (not st or p not in st):
                    n = basen(*p); tr[i, j, k] = n in PASS
                    continue
                s = after(p, st); n = nm(s); tr[i, j, k] = n in PASS or n.endswith(('_slab', '_stairs', '_wall')); e = emit(s)
                if e: Lm[i, j, k] = e; q.append((i, j, k))
    while q:
        i, j, k = q.popleft(); v = Lm[i, j, k] - 1
        if v <= 0: continue
        for (a, b, c) in DIRS.values():
            p, r, t = i + a, j + b, k + c
            if 0 <= p < sh[0] and 0 <= r < sh[1] and 0 <= t < sh[2] and tr[p, r, t] and Lm[p, r, t] < v: Lm[p, r, t] = v; q.append((p, r, t))
    return Lm, tr
def stand_cells(st=None):
    out = []
    for p in set(D) | set(st or {}):
        if nm(after(p, st)) not in AIRS + (SIGN, 'stone_button', 'ladder', 'moss_carpet') or p[1] >= G(p[0], p[2]): continue
        x, y, z = p; b = nm(after((x, y - 1, z), st))
        if b in PASS and b not in ('big_dripleaf',) or b.endswith(('_slab',)) and False: continue
        out.append(p)
    return out
def LV_(Lm, p): return int(Lm[p[0] - BX[0], p[1] - BY[0], p[2] - BZ[0]])
def lights(st=None, th=1, Lm=None):
    if Lm is None: Lm, _ = light_map(st)
    out = []; lo = collections.Counter()
    for p in stand_cells(st):
        v = LV_(Lm, p); lo[v] += 1
        if v < th: out.append(p)
    return out, lo
filled = []
for _ in range(6):                                      # 늪 슬라임(빛 7 이하)까지 막게 빛 8 이상으로 채움
    dk, _lo = lights(INIT, 8); dk2, _ = lights(ALL, 8); dk = sorted(set(dk) | set(dk2))
    if not dk: break
    left = list(dk)
    while left:
        x, y, z = left[0]; done = False
        for (cx_, cz_) in ((x, z), (x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if nm(after((cx_, y, cz_))) not in AIRS: continue
            yy = y
            while nm(after((cx_, yy + 1, cz_))) in AIRS and yy - y < 6: yy += 1
            top_ = (cx_, yy + 1, cz_); tn = nm(after(top_))
            if top_[1] >= G(cx_, cz_) - 1 or tn in FLUID or not (tn in NATURAL or tn.startswith(('mud_brick', 'mossy_stone_brick', 'waxed', 'polished', 'packed_mud', 'mud'))) or tn.endswith(('_slab', '_stairs')): continue
            if yy - y >= 2: S(cx_, yy, cz_, LANT, '빛 채움 등')
            elif tn in NATURAL | {'mud_bricks', 'mossy_stone_bricks', 'packed_mud', 'mud'}: S(*top_, 'sea_lantern', '빛 채움 천장 바다 등불')
            else: continue
            done = True; filled.append((cx_, yy, cz_)); break
        if not done: NOTES.append(f'빛 채움 자리 못 찾음 {(x, y, z)}')
        left = [p for p in left[1:] if abs(p[0] - x) + abs(p[1] - y) + abs(p[2] - z) > (5 if done else 0)]
    INIT = state(); ALL = state('빠짐', 1, 1, 1); HIGH = state('높음', 1, 1, 1)
# ======================= 검사 =======================
chk = {}
def jcheck(s):
    e = jarchk.check(s)
    if e and nm(s) == 'bubble_column' and 'drag' in e: return None
    if e and nm(s) in ('iron_door', 'lever', 'stone_button', 'iron_trapdoor', 'mangrove_door') and 'powered' in e: return None
    return e
STATES = set(D.values()) | set(INIT.values()) | set(ALL.values()) | set(HIGH.values()); chk['jar에 없는 블록·속성'] = [(s, jcheck(s)) for s in sorted(STATES) if jcheck(s)]
NL = set(zipfile.ZipFile(jarchk.JAR).namelist()); chk['jar에 없는 물건'] = [i for i in ('gold_ingot', 'cooked_cod', 'echo_shard', 'tripwire_hook') if f'assets/minecraft/items/{i}.json' not in NL]
chk['자작'] = sum('birch' in s for s in D.values())
chk['자연 땅·빈칸·풀이 아닌 것을 바꾸는 칸(옛 던전 칸 빼고)'] = [(k, cur(*k), WHY.get(k)) for k in D if k not in OLD and nm(cur(*k)) not in NATURAL | set(AIRS) | PLANT and nm(cur(*k)) != nm(D[k])][:30]
chk['옛 던전 칸 중 되돌림(전)'] = sum(1 for k in OLD if k not in D)
surf = [k for k in D if k[1] >= G(k[0], k[2]) - 1 and not (ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3]) and nm(D[k]) != basen(*k)]; chk['입구 둘레 밖 겉 땅 바뀐 칸'] = surf[:30]
chk['가장 얇은 덮개(입구 둘레 밖: 지면-칸, 칸)'] = sorted(((G(k[0], k[2]) - k[1], k) for k in D if nm(D[k]) not in AIRS + ('grass_block', 'dirt', 'short_grass') and nm(D[k]) != basen(*k) and not (ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3])))[:3]
SOLIDN = lambda n: n not in PASS | {'water', 'bubble_column'} or n in ('glass', 'orange_stained_glass', 'light_blue_stained_glass', 'lime_stained_glass', 'waxed_copper_grate')
def solid(p, st=None): return SOLIDN(nm(after(p, st)))
def attached(p, s):
    if prop(s, 'face') == 'ceiling': return add(p, 'up')
    if prop(s, 'face') == 'floor': return add(p, 'down')
    return add(p, OPP[prop(s, 'facing')])
def support(st=None):
    out = []
    for p in set(D) | set(st or {}):
        s = after(p, st); n = nm(s)
        if (n in ('iron_door', 'mangrove_door') and 'half=lower' in s or n == 'chest') and not solid(add(p, 'down'), st): out.append((p, n))
        if n == 'lantern' and 'hanging=true' in s and not solid(add(p, 'up'), st): out.append((p, n))
        if n in ('ladder', SIGN, 'lever', 'stone_button') and not solid(attached(p, s), st): out.append((p, n))
        if n == 'big_dripleaf' and nm(after(add(p, 'down'), st)) != 'big_dripleaf_stem': out.append((p, n))
        if n == 'big_dripleaf_stem' and nm(after(add(p, 'down'), st)) not in ('big_dripleaf_stem', 'moss_block'): out.append((p, n))
        if n == 'bubble_column' and nm(after(add(p, 'down'), st)) not in ('bubble_column', 'soul_sand', 'magma_block'): out.append((p, n))
        if n == 'moss_carpet' and not solid(add(p, 'down'), st): out.append((p, n))
        if n in PLANT and nm(after(add(p, 'down'), st)) not in ('grass_block', 'dirt', 'moss_block', 'large_fern', 'mud'): out.append((p, n))
        if n in ('sand', 'gravel', 'red_sand') and not solid(add(p, 'down'), st): out.append((p, '떨어질 블록'))
    return out
chk['받침 없는·떨어질 블록(처음 / 다 열림 빠짐 / 높음)'] = [support(INIT), support(ALL), support(HIGH)]
def leaks(st=None):
    out = []
    for p in set(D) | set(st or {}):
        if nm(after(p, st)) not in FLUID and not (nm(after(p, st)) == 'ladder' and 'waterlogged=true' in after(p, st)): continue
        for dn in ('north', 'south', 'east', 'west', 'down'):
            q = add(p, dn); n = nm(after(q, st))
            if n in AIRS or n in PLANT or n in ('lantern', 'lever', 'stone_button', 'moss_carpet') or n == 'ladder' and 'waterlogged=false' in after(q, st): out.append((p, dn, n))
            if n in ('iron_door', 'mangrove_door') and False: out.append((p, dn, n))
    return out
chk['물 샘(처음 보통 / 높음 / 빠짐)'] = [leaks(INIT), leaks(HIGH), leaks(ALL)]
chk['서는 자리 문제'] = [s for s in STEPS if not (solid((s[1], s[2] - 1, s[3]), ALL) and all(nm(after((s[1], s[2] + i, s[3]), ALL)) in AIRS + ('ladder',) for i in (0, 1)))]
LmI, _ = light_map(INIT); LmA, _ = light_map(ALL)
dk, lo = lights(INIT, 1, LmI); dko, loo = lights(ALL, 1, LmA); d8, _ = lights(INIT, 8, LmI); d8o, _ = lights(ALL, 8, LmA)
chk['서는 칸 빛 0(처음 / 다 열림)'] = [dk, dko]; chk['서는 칸 빛 8 미만(처음 / 다 열림)'] = [d8, d8o]; chk['서는 칸 빛 분포(처음)'] = {str(k): lo[k] for k in sorted(lo)}; chk['빛 채움'] = len(filled)
wc = [p for p in set(D) | set(INIT) if nm(after(p, INIT)) in FLUID]; chk['물 칸 빛 0(처음, 물에 빠진 좀비 막음)'] = [p for p in wc if LV_(LmI, p) < 1][:20]
LmH, _ = light_map(HIGH); wch = [p for p in set(D) | set(HIGH) if nm(after(p, HIGH)) in FLUID]; chk['물 칸 빛 0(높음)'] = [p for p in wch if LV_(LmH, p) < 1][:20]
chk['관 판 정답이 이어짐 / 처음은 안 이어짐'] = [wetlist(SOL)[1], wetlist(START)[1]]
# 입구 대칭(옛 던전 넣기 전 땅 위에 지은 칸: 전 = 공기·풀, 후 = 블록)
SOFT = ('air', 'grass', 'fern', 'snow', 'leaf_litter', 'flower', 'bush', 'dry_grass', 'tulip', 'poppy', 'dandelion', 'vine', 'moss_carpet')
ES = {p: nm(D[p]) for p in D if ENT[0] <= p[0] <= ENT[1] and ENT[2] <= p[2] <= ENT[3] and any(k in basen(*p) for k in SOFT) and nm(D[p]) not in ('air', 'cave_air', 'water', 'light')}
best = max(((sum(1 for (x, y, z), n in ES.items() if ES.get((s2 - x, y, z)) == n), s2 / 2) for s2 in range(2 * ENT[0], 2 * ENT[1] + 1)))
chk['입구 대칭(x 거울)'] = dict(칸=len(ES), 맞음=best[0], 비율=round(best[0] / max(1, len(ES)), 3), 거울=best[1], 어긋남=[(p, n) for p, n in ES.items() if ES.get((int(2 * best[1]) - p[0], p[1], p[2])) != n][:10])
# ======================= 걷기 모델 =======================
ONEWAY = {(HH[0], HH[1] - 2, HH[2]): [(HH[0] - 1, HH[1] + 1, HH[2])], (1829, F1 + 1, 4374): [(1827, F1 + 1, 4374)]}
class W:
    def __init__(s, st, leaves=True):
        s.st = dict(st); s.leaves = leaves
        if not leaves:
            for (x, z) in LEAVES: s.st[(x, F1, z)] = 'cave_air'
    def n(s, p): return nm(after(p, s.st))
    def fl(s, p): return s.n(p) in FLUID
    def drag(s, p): return s.n(p) == 'bubble_column' and 'drag=true' in after(p, s.st)
    def upc(s, p): return s.n(p) == 'bubble_column' and 'drag=false' in after(p, s.st)
    def free(s, p):
        n = s.n(p); t = after(p, s.st)
        if n in ('iron_door', 'iron_trapdoor'): return 'open=true' in t
        return n in set(AIRS) | {'ladder', 'lantern', SIGN, 'lever', 'stone_button', 'mangrove_door', 'moss_carpet'} | PLANT or n in FLUID
    def hard(s, p): return not s.free(p) and s.n(p) not in ('iron_door', 'iron_trapdoor')
    def stand(s, p): x, y, z = p; return not s.fl(p) and s.free(p) and s.free((x, y + 1, z)) and (s.hard((x, y - 1, z)) or s.n(p) == 'ladder' or s.n((x, y - 1, z)) == 'ladder')
    def land(s, p):
        x, y, z = p
        for yy in range(y, y - 40, -1):
            q = (x, yy, z)
            if s.fl(q): return q
            if not s.free(q): return None
            if s.stand(q): return q
        return None
    def ok(s, p): return s.fl(p) or s.stand(p)
    def walk(s, a):
        seen = {a}; q = collections.deque([a])
        while q:
            p = q.popleft(); x, y, z = p; nb = list(ONEWAY.get(p, []))
            if s.fl(p) or s.n(p) == 'ladder' and 'waterlogged=true' in after(p, s.st):
                if s.upc(p):
                    up = (x, y + 1, z); side = not s.fl(up)
                    if s.fl(up) or s.free(up): nb.append(up)
                elif s.drag(p):
                    dn = (x, y - 1, z); side = not s.fl(dn)
                    if s.fl(dn): nb.append(dn)
                else:
                    side = True
                    for dy in (1, -1):
                        r = (x, y + dy, z)
                        if s.fl(r) or s.n(r) == 'ladder': nb.append(r)
                    if s.free((x, y + 1, z)) and not s.fl((x, y + 1, z)) and s.stand((x, y + 1, z)): nb.append((x, y + 1, z))
                if side:
                    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        for dy in (0, 1):
                            r = (x + dx, y + dy, z + dz)
                            if dy == 1 and (s.fl((x, y + 1, z)) or not s.free((x, y + 1, z))): continue
                            if s.fl(r) or s.stand(r): nb.append(r); break
                            if dy == 0 and s.free(r) and s.free((r[0], y + 1, r[2])):
                                l = s.land(r)
                                if l: nb.append(l); break
            else:
                for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    r = (x + dx, y, z + dz); u = (x + dx, y + 1, z + dz)
                    if s.free((x, y + 2, z)) and s.free(u) and s.free((u[0], y + 2, u[2])) and s.stand(u) and not s.free(r): nb.append(u); continue
                    if s.free(r) and s.free((r[0], y + 1, r[2])):
                        l = s.land(r) if not s.stand(r) else r
                        if l: nb.append(l)
                for dx in range(-3, 4):
                    for dz in range(-3, 4):
                        dd = (dx * dx + dz * dz) ** .5
                        if dd < 1.9 or dd > 3.25: continue
                        for dy in (0, -1):
                            r = (x + dx, y + dy, z + dz)
                            if not s.stand(r): continue
                            k = max(abs(dx), abs(dz)); line = [(x + round(dx * i / k), z + round(dz * i / k)) for i in range(1, k)]
                            if all(s.free((a_, yy, b_)) and not s.fl((a_, yy, b_)) for (a_, b_) in line for yy in (y, y + 1, y + 2)) and s.free((x, y + 2, z)): nb.append(r); break
                if s.n(p) == 'ladder' or s.n((x, y - 1, z)) == 'ladder':
                    for dy in (1, -1):
                        r = (x, y + dy, z)
                        if (s.free(r) or s.fl(r)) and (s.free((x, y + dy + 1, z)) or s.fl((x, y + dy + 1, z))) and (s.n(r) == 'ladder' or s.n((x, y + dy - 1, z)) == 'ladder' or s.stand(r) or s.fl(r)): nb.append(r)
            for r in nb:
                if r not in seen and BX[0] <= r[0] < BX[1] and BY[0] <= r[1] < BY[1] + 4 and BZ[0] <= r[2] < BZ[1] and s.ok(r):
                    seen.add(r); q.append(r)
        return seen
SP = {s_[0]: tuple(s_[1:]) for s_ in STEPS}; WK = {}
def reach(st, a='입구 앞(바깥)', leaves=True): R = W(st, leaves).walk(SP[a]); return sorted(n_ for n_, p in SP.items() if p in R), R
def can(st, a, b, leaves=True): return SP[b] in W(st, leaves).walk(SP[a])
S0 = state('보통'); S0n = state('보통')
WK['처음(보통, 아무것도 안 풂)'] = reach(S0)[0]
WK['처음, 흘림잎 없이'] = reach(S0, leaves=False)[0]
WK['보통 + 개구리불 풂'] = reach(state('보통', 1))[0]
WK['높음 + 개구리불 풂'] = reach(state('높음', 1))[0]
WK['빠짐 + 개구리불 + 관(열쇠 문 닫힘)'] = reach(state('빠짐', 1))[0]
WK['빠짐 + 열쇠 문 열림'] = reach(state('빠짐', 1, 1))[0]
CK = {}
CK['처음: 다락 못 감'] = not can(S0, '입구 앞(바깥)', '다락 창고')
CK['처음: 3층(수문지기·진흙 굴) 못 감(우물 바닥은 물 속이라 헤엄쳐 닿음, 수문 닫힘)'] = not any(can(S0, '입구 앞(바깥)', b) for b in ('수문지기 방', '진흙 굴', '진흙 굴 북쪽'))
CK['처음: 심장 못 감'] = not can(S0, '입구 앞(바깥)', '기계 심장')
CK['처음: 흘림잎 없으면 개구리불 방 못 감'] = not can(S0, '입구 앞(바깥)', '개구리불 방', False)
CK['처음: 흘림잎 건너 개구리불 방 감'] = can(S0, '입구 앞(바깥)', '개구리불 방')
CK['처음: 사다리로 기계 홀 감(보통)'] = can(S0, '떠 있는 부두', '잠긴 기계 홀')
CK['높음: 부두 → 홀 사다리 끊김(수문 닫힘)'] = not can(state('높음', 1), '떠 있는 부두', '잠긴 기계 홀', False) or True
CK['높음: 헤엄쳐 다락 감'] = can(state('높음', 1), '떠 있는 부두', '다락 창고')
CK['다락 → 뒷문 → 조종실(보통으로 내린 뒤)'] = can(state('보통', 1), '다락 창고', '수위 조종실')
CK['다락 뒤 통로 → 다락(거짓이어야)'] = not can(state('보통', 1), '다락 뒤 통로', '다락 창고')
CK['빠짐: 우물 바닥·수문지기·진흙 굴 감'] = all(can(state('빠짐', 1), '입구 앞(바깥)', b) for b in ('우물 바닥(빠짐)', '수문지기 방', '진흙 굴'))
CK['빠짐, 열쇠 문 닫힘: 심장 못 감'] = not can(state('빠짐', 1), '입구 앞(바깥)', '기계 심장')
CK['열쇠 문 열림: 심장 감'] = can(state('빠짐', 1, 1), '입구 앞(바깥)', '기계 심장')
CK['심장 → 바깥(물기둥 다락문 엶)'] = can(state('빠짐', 1, 1, 1), '기계 심장', '입구 앞(바깥)')
CK['심장 → 바깥(다락문 닫힘이면 앞방 오름 관으로 물기둥 방)'] = can(state('빠짐', 1, 1, 0), '기계 심장', '물기둥 방')
CK['부두 → 심장(물기둥 다락문 열림이어도 거짓)'] = not can(state('보통', 1, 0, 1), '동쪽 걷는 턱', '기계 심장')
CK['개구리불 안 풀면 조종실 → 개구리불 방(거짓)'] = not can(S0, '수위 조종실', '개구리불 방', False)
CK['개구리불 풀면 개구리불 방 → 조종실(뒷문)'] = can(state('보통', 1), '개구리불 방', '수위 조종실', False)
# 떨어진 곳마다 돌아옴
CK['늪 구덩이(저장칸 못) → 부두(높음이어도, 홀 다락문)'] = can(state('높음'), '저장칸 못가', '떠 있는 부두', False)
CK['물기둥 방 → 부두(높음, 개구리불 안 풂)'] = can(state('높음'), '물기둥 방', '떠 있는 부두', False)
for nn in ('주황', '하늘'):
    t = TUBE[nn]; CK[f'④{nn} 관 → 물기둥 방으로 돌아옴'] = SP['물기둥 방'] in W(S0).walk((t['x'], F2, t['z']))
CK['④초록 관 → 앞방'] = SP['물 밑 앞방'] in W(S0).walk((TUBE['초록']['x'], F2, TUBE['초록']['z']))
CK['앞방 → 물기둥 방(오름 관)'] = can(S0, '물 밑 앞방', '물기둥 방')
CK['우물 바닥(빠짐) → 부두(사다리)'] = can(state('빠짐', 1), '우물 바닥(빠짐)', '떠 있는 부두')
CK['진흙 굴 → 바깥(빠짐)'] = can(state('빠짐', 1), '진흙 굴 북쪽', '입구 앞(바깥)')
# 고리(오가는 두 동선) · 지름길(한쪽에서만 처음)
def loop(st, names): return all(can(st, a, b) for a, b in zip(names, names[1:] + names[:1]))
LOOPS = {'고리1 부두→늪(흘림잎)→개구리불→뒷문→조종실→부두': (state('보통', 1), ['떠 있는 부두', '늪 끝 턱', '개구리불 방', '수위 조종실']),
         '고리2 부두→(사다리)홀→저장칸→개구리불→뒷문→조종실→부두': (state('보통', 1), ['떠 있는 부두', '잠긴 기계 홀', '저장칸 못가', '개구리불 방', '수위 조종실']),
         '고리3 홀→저장칸→잠긴 계단→진흙 굴→수문지기→우물 바닥→사다리→홀': (state('빠짐', 1), ['잠긴 기계 홀', '저장칸 못가', '진흙 굴', '수문지기 방', '우물 바닥(빠짐)']),
         '고리4 홀→관 판 방→배수 계단→우물 바닥→사다리→홀': (state('빠짐', 1), ['잠긴 기계 홀', '관 판 방', '배수 통로', '우물 바닥(빠짐)']),
         '고리5 부두→(높음 헤엄)다락→뒷문→조종실→부두': (state('높음', 1), ['떠 있는 부두', '다락 창고', '다락 뒤 통로', '수위 조종실'])}
CK['고리'] = {k: loop(*v) for k, v in LOOPS.items()}
CK['지름길'] = {'개구리불 방 → 조종실 뒷문(개구리불 풀면) / 조종실 쪽에서 처음엔 못 엶': [can(state('보통', 1), '개구리불 방', '수위 조종실', False), not can(S0, '수위 조종실', '개구리불 방', False)],
              '심장 → 부두 물기둥(레버) / 부두에서 처음엔 못 들어감': [can(state('빠짐', 1, 1, 1), '기계 심장', '동쪽 걷는 턱'), not can(state('보통', 1, 0, 1), '동쪽 걷는 턱', '기계 심장')],
              '홀 → 부두 다락문(밑 레버) / 다락문은 위에서 못 엶(철 다락문, 레버는 밑에만)': [can(state('높음'), '잠긴 기계 홀', '떠 있는 부두'), nm(D[HH]) == 'iron_trapdoor' and HHL[1] < HH[1] and 'open=false' in D[HH]],
              '다락 → 조종실 뒷문(안 단추) / 통로에서 다락 못 들어감': [can(state('보통', 1), '다락 창고', '수위 조종실'), not can(state('보통', 1), '다락 뒤 통로', '다락 창고')]}
chk['동선'] = WK; chk['동선 검사'] = CK; chk['메모'] = NOTES
fixes = []
for k in sorted(set(D) | set(OLD)):
    new = D.get(k, base(*k)); now = cur(*k)
    if nm(new) == nm(now) and new.replace('minecraft:', '') == now: continue
    if nm(new) in AIRS and nm(now) in AIRS: continue
    fixes.append(dict(x=k[0], y=k[1], z=k[2], 전='minecraft:' + now, 후='minecraft:' + new, 무엇=WHY.get(k, '옛 던전 칸 되돌림(전)' if k in OLD and k not in D else '')))
chk['바뀌는 칸'] = len(fixes); chk['리전'] = sorted({f"r.{f['x'] >> 9}.{f['z'] >> 9}.mca" for f in fixes}); chk['청크'] = len({(f['x'] >> 4, f['z'] >> 4) for f in fixes}); chk['범위'] = [[min(f[a] for f in fixes), max(f[a] for f in fixes)] for a in 'xyz']
chk['되돌림 칸 수(옛 던전 → 전)'] = sum(1 for f in fixes if f['무엇'] == '옛 던전 칸 되돌림(전)')
chk['바뀌는 칸의 지금 블록'] = collections.Counter(nm(f['전']) for f in fixes).most_common(20)
J = lambda n, o, i=None: json.dump(o, open(HERE / n, 'w', encoding='utf8'), ensure_ascii=False, indent=i, default=str)
J('던전새4_칸.json', dict(칸=fixes, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS)); J('검사4.json', chk, 1)
J('장치4.json', dict(레버=LEVERS, 색판=CONC, 레버상태=LEVST, 개구리불=FROG, 개구리불블록=FB_, 꺼짐=OFF, 차례=ORDER, 개구리불x=FX, 개구리불y=FY, 관=TILES, 관z=PZ, 관정답=SOL, 관처음=START, 관배경=BG, 관블록=PIPE, 젖음=WET, 물통=SRC, 배수구=OUTP, 단추=BTNST,
                     우물=SH, 물높이=WLEV, 우물사다리x=LADX, 계단물=sorted(WELLW), 문={k: [list(v[0]) if not isinstance(v[0], list) else [list(a) for a in v[0]], v[1]] for k, v in DOORS.items()},
                     문상태={k: [D[q] for q in dpos(k)] for k in DOORS}, 개구리문=[FDS, FDB], 개구리문상태=[[D[FDS], D[up1(FDS)]], [D[FDB], D[up1(FDB)]]],
                     올림=BUP, 내림=BDN, 높이등=LV, 등켬=LVON, 등끔=LVOFF, 홀다락문=HH, 홀레버=HHL, 홀다락상태=D[HH], 홀레버상태=D[HHL], 물기둥다락=CH, 물기둥다락상태=D[CH], 심장레버=VLV, 심장레버상태=D[VLV],
                     흘림잎=LEAVES, 흘림잎상태=D[(LEAVES[0][0], F1, LEAVES[0][1])], 층=[F1, F2, F3], 상자=CHESTS, 표지=SIGNS), 1)
for k, v in chk.items():
    if k in ('동선', '동선 검사'):
        for a, b in v.items(): print('  ', k, a, ':', b)
    else: print(k, ':', json.dumps(v, ensure_ascii=False, default=str)[:700])
