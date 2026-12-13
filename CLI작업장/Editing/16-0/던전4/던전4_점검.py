# 던전4_설계.py 끝에서 exec 됨(같은 이름공간). 빛 채움·검사·걷기 모델·파일 쓰기.
def after(p, st=None):
    s = (st or {}).get(p) or D.get(p); return (s if s else cur(*p)).replace('minecraft:', '')
def nm(s): return s.split('[')[0]
def prop(s, k):
    if '[' in s:
        for kv in s[s.index('[') + 1:-1].split(','):
            a, b = kv.split('=')
            if a == k: return b
DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}
def add(p, n): q = DIRS[n]; return (p[0] + q[0], p[1] + q[1], p[2] + q[2])
FLUID = ('water', 'bubble_column')
# 다 풀린 상태(OPEN): 철문 둘 열림, 못 물 빠짐(cave_air), 다락문 열림
OPEN = {}
for p in (DF, (DF[0], DF[1] + 1, DF[2]), DP, (DP[0], DP[1] + 1, DP[2])): OPEN[p] = D[p].replace('open=false', 'open=true')
for x in range(POOL[0], POOL[3] + 1):
    for y in range(POOL[1], POOL[4] + 1):
        for z in range(POOL[2], POOL[5] + 1):
            if D.get((x, y, z)) == WATER: OPEN[(x, y, z)] = 'cave_air'
OPEN[TRAP] = D[TRAP].replace('open=false', 'open=true'); OPEN[LEV] = D[LEV].replace('powered=false', 'powered=true')
# ======================= 빛 =======================
LIGHT = {'lantern': 15, 'sea_lantern': 15, 'magma_block': 3, 'ochre_froglight': 15, 'verdant_froglight': 15, 'pearlescent_froglight': 15}
PASS = set(AIRS) | {'ladder', 'lantern', 'lever', 'iron_door', 'iron_trapdoor', 'chest', 'stone_button', SIGN, 'water', 'bubble_column', 'big_dripleaf', 'big_dripleaf_stem', 'mangrove_roots',
                    'glass', 'orange_stained_glass', 'light_blue_stained_glass', 'lime_stained_glass'} | PLANT
BX, BY, BZ = (1808, 1863), (50, 92), (4384, 4432)
def emit(s): return LIGHT.get(nm(s), 0)
def light_map(st=None):
    sh = (BX[1] - BX[0], BY[1] - BY[0], BZ[1] - BZ[0]); Lm = np.zeros(sh, np.int8); tr = np.zeros(sh, bool); q = collections.deque()
    for i in range(sh[0]):
        for j in range(sh[1]):
            for k in range(sh[2]):
                s = after((BX[0] + i, BY[0] + j, BZ[0] + k), st); n = nm(s); tr[i, j, k] = n in PASS or n.endswith(('_slab', '_stairs', '_wall')); e = emit(s)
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
        if nm(after(p, st)) not in AIRS + (SIGN, 'stone_button', 'ladder') or p[1] >= G(p[0], p[2]): continue
        x, y, z = p; b = nm(after((x, y - 1, z), st))
        if b in PASS and b != 'big_dripleaf': continue
        out.append(p)
    return out
def lights(st=None, th=1):
    Lm, tr = light_map(st); out = []; lo = collections.Counter()
    for p in stand_cells(st):
        x, y, z = p
        if not (BX[0] <= x < BX[1] and BY[0] <= y < BY[1] and BZ[0] <= z < BZ[1]): continue
        v = int(Lm[x - BX[0], y - BY[0], z - BZ[0]]); lo[v] += 1
        if v < th: out.append(p)
    return out, lo
filled = []
for _ in range(8):                                      # 늪 바이옴 슬라임(빛 7 이하)까지 막게 빛 8 이상으로 채움
    dk, _lo = lights(None, 8); dk2, _ = lights(OPEN, 8); dk = sorted(set(dk) | set(dk2))
    if not dk: break
    left = list(dk)
    while left:
        x, y, z = left[0]; done = False
        for (cx_, cz_) in ((x, z), (x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if nm(after((cx_, y, cz_))) not in AIRS: continue
            yy = y
            while nm(after((cx_, yy + 1, cz_))) in AIRS: yy += 1
            top_ = (cx_, yy + 1, cz_); tn = nm(after(top_))
            if top_[1] >= G(cx_, cz_) - 1 or tn in FLUID or not (tn in NATURAL or tn.startswith(('mud_brick', 'mossy_stone_brick', 'waxed', 'polished'))) or tn.endswith(('_slab', '_stairs')): continue
            if yy - y >= 2: S(cx_, yy, cz_, LANT, '빛 채움 등')
            elif tn in NATURAL | {'mud_bricks', 'mossy_stone_bricks'}: S(*top_, 'sea_lantern', '빛 채움 천장 바다 등불')
            else: continue
            done = True; filled.append((cx_, yy, cz_)); break
        if not done: NOTES.append(f'빛 채움 자리 못 찾음 {(x, y, z)}')
        left = [p for p in left[1:] if abs(p[0] - x) + abs(p[1] - y) + abs(p[2] - z) > (5 if done else 0)]
# ======================= 검사 =======================
chk = {}
def jcheck(s):
    e = jarchk.check(s)
    if e and nm(s) == 'bubble_column' and 'drag' in e: return None
    if e and nm(s) in ('iron_door', 'lever', 'stone_button', 'iron_trapdoor') and 'powered' in e: return None
    return e
STATES = set(D.values()) | set(OPEN.values()); chk['jar에 없는 블록·속성'] = [(s, jcheck(s)) for s in sorted(STATES) if jcheck(s)]
NL = set(zipfile.ZipFile(jarchk.JAR).namelist()); chk['jar에 없는 물건'] = [i for i in ('gold_ingot', 'cooked_cod', 'echo_shard') if f'assets/minecraft/items/{i}.json' not in NL]
chk['자작'] = sum('birch' in s for s in D.values())
chk['자연 땅·빈칸·풀이 아닌 것을 바꾸는 칸'] = [(k, cur(*k), WHY.get(k)) for k in D if curn(*k) not in NATURAL | set(AIRS) | PLANT]
orig_built = [(x, y, z, curn(x, y, z)) for x in range(1810, 1862) for z in range(4386, 4434) for y in range(50, 90) if curn(x, y, z) not in NATURAL | set(AIRS) | PLANT]
chk['던전 둘레 원래 지은 것(기계 끝)'] = orig_built[:40]
chk['기계 끝까지 가장 가까운 바뀐 칸 거리'] = min((max(abs(a - b) for a, b in zip(k, o[:3])), k, o) for k in D for o in orig_built) if orig_built else None
surf = [k for k in D if k[1] >= G(k[0], k[2]) - 1 and not (ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3])]; chk['입구 둘레 밖 겉 땅 바뀐 칸'] = surf
chk['가장 얇은 덮개(입구 둘레 밖: 지면-칸, 칸)'] = sorted(((G(k[0], k[2]) - k[1], k) for k in D if nm(D[k]) not in AIRS and not (ENT[0] <= k[0] <= ENT[1] and ENT[2] - 6 <= k[2] <= ENT[3])))[:3]
SOLIDN = lambda n: n not in PASS | {'water', 'bubble_column'} or n in ('glass', 'orange_stained_glass', 'light_blue_stained_glass', 'lime_stained_glass')
def solid(p, st=None): return SOLIDN(nm(after(p, st)))
def attached(p, s):
    if prop(s, 'face') == 'ceiling': return add(p, 'up')
    if prop(s, 'face') == 'floor': return add(p, 'down')
    return add(p, OPP[prop(s, 'facing')])
def support(st=None):
    out = []
    for p in set(D) | set(st or {}):
        s = after(p, st); n = nm(s)
        if (n in ('iron_door',) and 'half=lower' in s or n == 'chest') and not solid(add(p, 'down'), st): out.append((p, n))
        if n == 'lantern' and 'hanging=true' in s and not solid(add(p, 'up'), st): out.append((p, n))
        if n in ('ladder', SIGN, 'lever', 'stone_button') and not solid(attached(p, s), st): out.append((p, n))
        if n == 'big_dripleaf' and nm(after(add(p, 'down'), st)) != 'big_dripleaf_stem': out.append((p, n))
        if n == 'big_dripleaf_stem' and nm(after(add(p, 'down'), st)) not in ('big_dripleaf_stem', 'moss_block'): out.append((p, n))
        if n == 'bubble_column' and nm(after(add(p, 'down'), st)) not in ('bubble_column', 'soul_sand', 'magma_block'): out.append((p, n))
        if n in PLANT and nm(after(add(p, 'down'), st)) not in ('grass_block', 'dirt', 'moss_block', 'large_fern'): out.append((p, n))
        if n == 'large_fern' and 'half=lower' in s and nm(after(add(p, 'up'), st)) != 'large_fern': out.append((p, '큰 고사리 반쪽'))
        if n in ('sand', 'gravel', 'red_sand') and not solid(add(p, 'down'), st): out.append((p, '떨어질 블록'))
    return out
chk['받침 없는·떨어질 블록(처음)'] = support(); chk['받침 없는·떨어질 블록(다 풀린 뒤)'] = support(OPEN)
def leaks(st=None):                                     # 물·물기둥 칸의 옆·아래가 빈칸·풀이면 샘
    out = []
    for p in set(D) | set(st or {}):
        if nm(after(p, st)) not in FLUID: continue
        for dn in ('north', 'south', 'east', 'west', 'down'):
            q = add(p, dn); n = nm(after(q, st))
            if n in AIRS or n in PLANT or n in ('lantern', 'lever', 'stone_button'): out.append((p, dn, n))
    return out
chk['물 샘(처음)'] = leaks(); chk['물 샘(다 풀린 뒤)'] = leaks(OPEN)
chk['서는 자리 문제'] = [s for s in STEPS if not (solid((s[1], s[2] - 1, s[3])) and all(nm(after((s[1], s[2] + i, s[3]), OPEN)) in AIRS for i in (0, 1)))]
dk, lo = lights(None, 1); dko, loo = lights(OPEN, 1); d8, _ = lights(None, 8); d8o, _ = lights(OPEN, 8)
chk['서는 칸 빛 0(처음 / 다 풀린 뒤)'] = [dk, dko]; chk['서는 칸 빛 8 미만(처음 / 다 풀린 뒤)'] = [d8, d8o]; chk['서는 칸 빛 분포(처음)'] = {str(k): lo[k] for k in sorted(lo)}; chk['빛 채움'] = len(filled)
chk['관 판 정답이 이어짐 / 처음은 안 이어짐'] = [wetlist(SOL)[1], wetlist(START)[1]]
# ======================= 걷기 모델 =======================
class W:
    """st = 덮어쓸 상태. 서기/걷기/1칸 오르기/떨어지기/빈틈 뛰기(대각 포함 거리 3.2)/사다리/헤엄(물기둥은 오르는 것만 위로, 끄는 것은 아래로만)"""
    def __init__(s, st, leaves=True):
        s.st = dict(st); s.leaves = leaves
        if not leaves:
            for (x, z) in LEAVES: s.st[(x, 66, z)] = 'cave_air'
    def n(s, p): return nm(after(p, s.st))
    def fl(s, p): return s.n(p) in FLUID
    def drag(s, p): return s.n(p) == 'bubble_column' and 'drag=true' in after(p, s.st)
    def upc(s, p): return s.n(p) == 'bubble_column' and 'drag=false' in after(p, s.st)
    def free(s, p):
        n = s.n(p); t = after(p, s.st)
        if n in ('iron_door', 'iron_trapdoor'): return 'open=true' in t
        return n in set(AIRS) | {'ladder', 'lantern', SIGN, 'lever', 'stone_button'} | PLANT or n in FLUID
    def hard(s, p): return not s.free(p) and s.n(p) not in ('iron_door', 'iron_trapdoor')
    def stand(s, p): x, y, z = p; return not s.fl(p) and s.free(p) and s.free((x, y + 1, z)) and (s.hard((x, y - 1, z)) or s.n(p) == 'ladder' or s.n((x, y - 1, z)) == 'ladder' or s.fl((x, y - 1, z)) and False)
    def land(s, p):                                      # p 에서 떨어지기
        x, y, z = p
        for yy in range(y, y - 30, -1):
            q = (x, yy, z)
            if s.fl(q): return q
            if not s.free(q): return None
            if s.stand(q): return q
        return None
    def ok(s, p): return s.fl(p) or s.stand(p)
    def walk(s, a):
        seen = {a}; q = collections.deque([a])
        while q:
            p = q.popleft(); x, y, z = p; nb = []
            if s.fl(p):
                if s.upc(p):
                    up = (x, y + 1, z)
                    if s.fl(up) or s.free(up): nb.append(up if s.fl(up) else up)
                    if not s.fl(up): side = True
                    else: side = False
                elif s.drag(p):
                    dn = (x, y - 1, z); side = not s.fl(dn)
                    if s.fl(dn): nb.append(dn)
                else:
                    side = True
                    for dy in (1, -1):
                        r = (x, y + dy, z)
                        if s.fl(r): nb.append(r)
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
                for dx in range(-3, 4):                  # 빈틈 뛰기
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
                        if s.free(r) and s.free((x, y + dy + 1, z)) and (s.n(r) == 'ladder' or s.n((x, y + dy - 1, z)) == 'ladder' or s.stand(r)): nb.append(r)
            for r in nb:
                if r not in seen and 1808 <= r[0] <= 1862 and 52 <= r[1] <= 90 and 4386 <= r[2] <= 4430 and s.ok(r): seen.add(r); q.append(r)
        return seen
SP = {s_[0]: tuple(s_[1:]) for s_ in STEPS}; WK = {}
def stt(frog=0, pool=0, trap=0):
    st = {}
    if frog: st.update({k: v for k, v in OPEN.items() if k in (DF, (DF[0], DF[1] + 1, DF[2]))})
    if pool: st.update({k: v for k, v in OPEN.items() if k not in (DF, (DF[0], DF[1] + 1, DF[2]), TRAP, LEV)})
    if trap: st.update({TRAP: OPEN[TRAP]})
    return st
def reach(st, a='입구 앞(바깥)', leaves=True): R = W(st, leaves).walk(SP[a]); return [n_ for n_, p in SP.items() if p in R], R
WK['모두 닫힘'] = reach(stt())[0]; WK['흘림잎 없이(모두 떨어진 때)'] = reach(stt(), leaves=False)[0]
WK['③문만 열림'] = reach(stt(1))[0]; WK['③문+못 물 빠짐'] = reach(stt(1, 1))[0]
WK['못 물만 빠짐(③문 닫힘)'] = reach(stt(0, 1))[0]
low = reach(stt(), '②쉬는 섬')[1]; WK['②구덩이(떨어진 곳) → 들머리 턱'] = SP['②들머리 턱'] in W(stt()).walk((1832, 62, 4402))
WK['②구덩이 → 끝 턱(거짓이어야)'] = SP['②끝 턱'] in W(stt(), False).walk((1832, 62, 4402))
WK['④낮은 턱 → 물가'] = SP['④물가'] in W(stt(1, 1)).walk(SP['④낮은 턱(막다름)'])
R4 = W(stt(1, 1)).walk(SP['④물가']); WK['④물가에서 갈 수 있는 곳'] = [n_ for n_, p in SP.items() if p in R4]
for nn, t in TUBE.items():
    if not t['up']:
        b = (t['x'], 57 if True else 0, t['z']); r_ = W(stt(1, 1)).walk((t['x'], 66, t['z']))
        WK[f'④{nn} 관에 들어가면 닿는 곳'] = [n_ for n_, p in SP.items() if p in r_ and n_.startswith('④') or p in r_ and n_ == '가라앉은 저장고']
wg = stt(1, 1); wg.update({(x, 66, z): 'mud_bricks' for x in (1820, 1821) for z in (4393, 4394)})
WK['④초록 관을 막으면 물가 → 창 너머 방(거짓이어야)'] = SP['④창 너머 방'] in W(wg).walk(SP['④물가'])
wh = stt(1, 1); wh.update({(x, 60, z): 'mud_bricks' for x in (1818, 1819) for z in (4402, 4403)}); wh.update({(x, y, z): 'water[level=0]' for x in (1818, 1819) for z in (4402, 4403) for y in range(55, 60)})
WK['④높은 관을 막으면 물가 → 위 복도(거짓이어야)'] = SP['④위 복도'] in W(wh).walk(SP['④물가'])
WK['저장고 → 바깥(다락문 엶)'] = '입구 앞(바깥)' in reach(stt(1, 1, 1), '가라앉은 저장고')[0]; WK['저장고 → 바깥(다락문 닫힘, 거짓이어야)'] = '입구 앞(바깥)' in reach(stt(1, 1, 0), '가라앉은 저장고')[0]
WK['들머리 → 지름길(다락문 닫힘, 거짓이어야)'] = '지름길 사다리 밑' in reach(stt(), '들머리')[0]
WK['③방 → 처음으로 되돌아감(③문 닫힘)'] = '들머리' in reach(stt(), '③개구리불 방')[0]
WK['조종실 → 처음으로 되돌아감(물 참)'] = '들머리' in reach(stt(1), '①수문 조종실')[0]
WK['2층 복도 → 앞으로 감(물 다시 참·문 닫힘: 접속 끊었다 온 사람)'] = '가라앉은 저장고' in reach(stt(0, 0), '2층 복도')[0]
chk['동선'] = WK; chk['메모'] = NOTES
fixes = [dict(x=k[0], y=k[1], z=k[2], 전=cur(*k), 후='minecraft:' + s, 무엇=WHY.get(k, '')) for k, s in sorted(D.items()) if cur(*k).replace('minecraft:', '') != s]
chk['바뀌는 칸'] = len(fixes); chk['리전'] = sorted({f"r.{f['x'] >> 9}.{f['z'] >> 9}.mca" for f in fixes}); chk['청크'] = len({(f['x'] >> 4, f['z'] >> 4) for f in fixes}); chk['범위'] = [[min(f[a] for f in fixes), max(f[a] for f in fixes)] for a in 'xyz']
chk['바뀌는 칸의 지금 블록'] = collections.Counter(curn(f['x'], f['y'], f['z']) for f in fixes).most_common()
J = lambda n, o, i=None: json.dump(o, open(os.path.join(HERE, n), 'w', encoding='utf8'), ensure_ascii=False, indent=i, default=str)
J('던전4_칸.json', dict(칸=fixes, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS)); J('던전4_검사.json', chk, 1)
J('던전4_장치.json', dict(레버=LEVERS, 색판=CONC, 레버상태=LEVST, 개구리불=FROG, 개구리불블록=FB_, 꺼짐=OFF, 차례=ORDER, 관=TILES, 관정답=SOL, 관처음=START, 관배경=BG, 관블록=PIPE, 젖음=WET, 물통=SRC, 배수구=OUTP, 단추=BTNST,
                          못=POOL, 못물=[[x, y, z] for x in range(POOL[0], POOL[3] + 1) for y in range(POOL[1], POOL[4] + 1) for z in range(POOL[2], POOL[5] + 1) if D.get((x, y, z)) == WATER],
                          문3=DF, 문못=DP, 문3상태=[D[DF], D[(DF[0], DF[1] + 1, DF[2])]], 문못상태=[D[DP], D[(DP[0], DP[1] + 1, DP[2])]], 다락문=TRAP, 지름레버=LEV, 다락상태=D[TRAP], 지름레버상태=D[LEV], 흘림잎=LEAVES), 1)
for k, v in chk.items():
    if k == '동선':
        for a, b in v.items(): print('  동선', a, ':', b)
    else: print(k, ':', json.dumps(v, ensure_ascii=False, default=str)[:900])
