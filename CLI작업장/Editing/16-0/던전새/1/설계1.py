r"""16-0 던전새 1호 '지하 왕묘' — 얽힌 지하 맵(3층). 판독_1.npz(정본 r.7.4, N=옛 던전 칸을 '전'으로 되돌린 땅) → 던전새1_칸.json, 던전새1_검사.json, 던전새1_장치.json.
층: 1층 바닥 Y51(걷는 52) · 2층 Y39(40) · 3층 Y23(24, 일곱 증표 제단 바닥과 같음). 가운데 '왕의 우물'(3682, 2478) 반지름 4.5 가 Y24–58 을 꿰뚫음.
퍼즐(판정은 데이터팩 만들기1.py): ① 종지기 탑 액자 넷(옛 ④) → 우물 다리 덧문 ② 물에 잠긴 묘 물길(옛 ②) → 수문 → 우물 바닥 물 빠짐(잠긴 문)
③ 순장 행렬(2층 벽화의 차례 → 3층 석상 단추 넷) → 왕의 묘실 문(잠긴 문) ④ 묘지기 열쇠(사제 숙소) → 봉인된 보물방(잠긴 문)
지름길: 납골당 사다리 다락문(밑 레버), 사슬 승강기(묘실 레버), 물 밖 길 철문 둘(안쪽 레버). 떨어지는 길: 무너진 예배실 바닥, 우물 덧문.
python -I -X utf8 설계1.py"""
import os, sys, json, hashlib, collections, zipfile, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(E, '소재다시'))
import jarchk
d = np.load(os.path.join(HERE, '판독_1.npz')); VV = d['V']; NN = d['N']; X0, Z0 = int(d['X0']), int(d['Z0'])
KEYS = json.load(open(os.path.join(HERE, 'names_1.json'), encoding='utf8')); GG = np.load(os.path.join(HERE, 'g1.npy'))
ALT = {(c['x'], c['y'], c['z']) for c in json.load(open(os.path.join(E, '던전모음/제단_칸.json'), encoding='utf8'))['칸']}
OLD = {(c['x'], c['y'], c['z']) for c in json.load(open(os.path.join(E, '던전옮김/옮김1_칸.json'), encoding='utf8'))['칸']}
def bare(s): return s.split('[')[0].replace('minecraft:', '')
def nat(x, y, z): return KEYS[NN[y + 64, z - Z0, x - X0]].replace('minecraft:', '')
def now(x, y, z): return KEYS[VV[y + 64, z - Z0, x - X0]]
def G(x, z): return int(GG[z - Z0, x - X0])
PLANT = {'short_grass', 'tall_grass', 'short_dry_grass', 'tall_dry_grass', 'bush', 'dead_bush', 'fern', 'large_fern', 'leaf_litter', 'dandelion', 'poppy', 'wildflowers', 'firefly_bush'}
NATURAL = {'stone', 'dirt', 'grass_block', 'gravel', 'andesite', 'granite', 'diorite', 'tuff', 'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'clay', 'deepslate_iron_ore', 'deepslate_coal_ore', 'deepslate_copper_ore', 'lapis_ore', 'deepslate_lapis_ore', 'redstone_ore', 'deepslate_redstone_ore', 'gold_ore', 'deepslate_gold_ore', 'diamond_ore', 'deepslate_diamond_ore', 'emerald_ore'}
AIRS = ('air', 'cave_air')
F1, F2, F3 = 51, 39, 23
WC = (3682, 2478)                                                               # 왕의 우물 가운데
def dw(x, z): return math.hypot(x - WC[0], z - WC[1])
def inwell(x, z): return dw(x, z) <= 4.5
def wellring(x, z): return 4.5 < dw(x, z) <= 5.5
D = {}; WHY = {}; NOTES = []
def h(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:6], 16)
def S(x, y, z, st, why=''):
    if (x, y, z) in ALT: return                                                 # 제단 칸은 그대로
    D[(x, y, z)] = st
    if why: WHY[(x, y, z)] = why
# ---------------- 재질
def mat(lv, x, y, z, yf):
    r = h(x // 2, y, z // 2) % 12
    if lv == 1: return 'polished_deepslate' if y == yf + 1 and r < 3 else 'deepslate_tiles' if r < 6 else 'deepslate_bricks' if r < 9 else 'cracked_deepslate_tiles' if r < 11 else 'cracked_deepslate_bricks'
    if lv == 2: return 'stone_bricks' if r < 6 else 'mossy_stone_bricks' if r < 9 else 'cracked_stone_bricks' if r < 11 else 'tuff_bricks'
    return 'polished_blackstone_bricks' if r < 8 else 'cracked_polished_blackstone_bricks' if r < 11 else 'gilded_blackstone'
CEIL = {1: 'deepslate_tiles', 2: 'stone_bricks', 3: 'polished_blackstone_bricks'}
def shell(x0, x1, y0, y1, z0, z1, lv, why='벽', yf=None):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or y in (y0, y1) or z in (z0, z1)) and (x, y, z) not in D and (x, y, z) not in ALT:
                    S(x, y, z, CEIL[lv] if y == y1 else mat(lv, x, y, z, y0 if yf is None else yf), why)
def hollow(x0, x1, y0, y1, z0, z1, why='방'):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1): S(x, y, z, 'cave_air', why)
def FLOOR(lv):
    if lv == 1: return lambda x, z, x0, x1, z0, z1: 'polished_deepslate' if x in (x0, x1) or z in (z0, z1) else ('deepslate_tiles' if (x + z) % 2 else 'deepslate_bricks')
    if lv == 2: return lambda x, z, x0, x1, z0, z1: 'polished_andesite' if x in (x0, x1) or z in (z0, z1) else 'stone_bricks'
    return lambda x, z, x0, x1, z0, z1: 'gilded_blackstone' if (x in (x0, x1) or z in (z0, z1)) and (x + z) % 4 == 0 else 'polished_blackstone' if x in (x0, x1) or z in (z0, z1) else 'polished_blackstone_bricks'
ROOMS = {}
def room(key, name, x0, x1, z0, z1, yf, hh, lv, floor=True):
    shell(x0 - 1, x1 + 1, yf, yf + hh + 1, z0 - 1, z1 + 1, lv, name + ' 벽'); hollow(x0, x1, yf + 1, yf + hh, z0, z1, name)
    if floor:
        f = FLOOR(lv)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): S(x, yf, z, f(x, z, x0, x1, z0, z1), name + ' 바닥')
    if key: ROOMS[key] = dict(이름=name, 상자=[x0, x1, yf + 1, yf + hh, z0, z1], 층=lv)
def corr(name, x0, x1, z0, z1, yf, hh, lv): room(None, name, x0, x1, z0, z1, yf, hh, lv)
LANT = 'lantern[hanging=true,waterlogged=false]'; SOUL = 'soul_lantern[hanging=true,waterlogged=false]'; LANTF = 'lantern[hanging=false,waterlogged=false]'
CHESTS = []; SIGNS = []; STEPS = []; FRAMES = []
SIGN = 'dark_oak_wall_sign'
def sign(x, y, z, facing, lines, color='black'):
    st = f'{SIGN}[facing={facing},waterlogged=false]'; S(x, y, z, st, '표지'); SIGNS.append(dict(x=x, y=y, z=z, 상태=st, 글=lines + [''] * (4 - len(lines)), 색=color))
def hang(x, y, z, why='등', st=LANT): S(x, y, z, st, why)
def stair(mat_, f, half='bottom', wl='false'): return f'{mat_}_stairs[facing={f},half={half},shape=straight,waterlogged={wl}]'
def door(x, y, z, f, why, hinge='left'):
    for i, hf in enumerate(('lower', 'upper')): S(x, y + i, z, f'iron_door[facing={f},half={hf},hinge={hinge},open=false,powered=false]', why)
def step(name, x, y, z): STEPS.append((name, x, y, z))

# ===================================================================== 입구(봉분, 거울 x=3642)
MX = 3642; MC = (3642, 2525); MA, MB = 11.0, 9.0
def mound_h(x, z):
    u = ((x - MC[0]) / MA) ** 2 + ((z - MC[1]) / MB) ** 2
    if u >= 1: return None
    return 64 + int(round(6.2 * (1 - u) ** 0.62 + 0.45 * math.sin(abs(x - MX) * 1.7 + z * 0.9) * (u < .9)))
ENT = (MC[0] - 13, MC[0] + 13, 2515, 2543)
bad_flat = []
GATE_Z = 2534                                                                    # 문지방 줄
for x in range(ENT[0], ENT[1] + 1):                                              # 봉분 흙(문 앞쪽 z>2530 은 비움)
    for z in range(ENT[2], GATE_Z):
        t = mound_h(x, z)
        if t is None or t <= 64: continue
        for y in range(65, t + 1): S(x, y, z, 'grass_block[snowy=false]' if y == t else 'dirt', '봉분')
        S(x, 64, z, 'dirt', '봉분 밑')
# 문 앞 돌벽(앞면 z=2531, 거울 대칭)
def facade(dx, y):
    if dx <= 1: return None                                                      # 문 구멍(가운데 3칸)은 따로
    if dx == 2: return 'polished_deepslate' if y < 70 else 'chiseled_deepslate'
    if dx in (3, 4): return ('deepslate_tiles', 'deepslate_bricks', 'cracked_deepslate_tiles')[(dx + y) % 3] if y <= 70 - (dx - 2) else None
    if dx in (5, 6): return ('mossy_stone_bricks', 'stone_bricks')[(dx + y) % 2] if y <= 67 - (dx - 5) else None
    return None
for dx in range(0, 7):
    for sgn in ((1, -1) if dx else (1,)):
        x = MX + sgn * dx
        for y in range(65, 72):
            b = facade(dx, y)
            if b: S(x, y, GATE_Z, b, '문 앞벽')
        for z in (GATE_Z - 1, GATE_Z - 2):                                       # 앞벽 뒤 두 줄(봉분과 이음)
            for y in range(65, 70):
                if dx >= 2 and (x, y, z) not in D: S(x, y, z, 'deepslate_bricks', '문 둘레')
for x in range(MX - 1, MX + 2):                                                  # 문 구멍 위 상인방·왕관
    for y in (69, 70): S(x, y, GATE_Z, 'chiseled_deepslate' if y == 69 else 'polished_deepslate', '상인방')
    for z in (GATE_Z - 1, GATE_Z - 2): S(x, 69, z, 'deepslate_tiles', '문 지붕'); S(x, 70, z, 'deepslate_tiles', '문 지붕')
S(MX, 71, GATE_Z, 'gold_block', '왕관'); S(MX - 1, 71, GATE_Z, 'gilded_blackstone', '왕관'); S(MX + 1, 71, GATE_Z, 'gilded_blackstone', '왕관')
S(MX - 2, 72, GATE_Z, 'gold_block', '왕관'); S(MX + 2, 72, GATE_Z, 'gold_block', '왕관'); S(MX, 72, GATE_Z, 'gold_block', '왕관')
for sgn in (1, -1): hang(MX + sgn * 3, 68, GATE_Z + 1, '문 등', 'lantern[hanging=false,waterlogged=false]') if False else None
for sgn in (1, -1):                                                              # 문 옆 등(받침 위)
    S(MX + sgn * 4, 65, GATE_Z + 1, 'polished_deepslate', '등 받침'); S(MX + sgn * 4, 66, GATE_Z + 1, LANTF, '문 등')
for x in range(MX - 2, MX + 3):                                                  # 앞길 판석(땅 높이 Y64)
    for z in range(GATE_Z, 2542):
        if abs(x - MX) <= 1 or z % 2 == 0: S(x, 64, z, ('polished_deepslate', 'deepslate_tiles')[(abs(x - MX) + z) % 2] if abs(x - MX) <= 1 else 'cobbled_deepslate', '앞길')
for z in (2537, 2541):                                                           # 선돌 넷
    for sgn in (1, -1):
        for y in range(65, 68 + (z == 2537)): S(MX + sgn * 4, y, z, 'polished_deepslate' if y < 67 + (z == 2537) else 'chiseled_deepslate', '선돌')
# 계단(북쪽으로 내려감) x3641–3643
for x in range(MX - 1, MX + 2):
    S(x, 64, GATE_Z, 'polished_deepslate', '문지방')
    for y in range(65, 69): S(x, y, GATE_Z, 'air', '문 구멍')
    for k in range(1, 13):
        z = GATE_Z - k; T = 64 - k
        S(x, T, z, stair('deepslate_brick', 'south'), '입구 계단')
        for y in range(T + 1, T + 5): S(x, y, z, 'cave_air' if y < 64 else 'air', '입구 계단 머리')
for k in range(0, 13):                                                           # 계단 벽·천장
    z = GATE_Z - k; T = 64 - k
    for x in (MX - 2, MX + 2):
        for y in range(T - 1, T + 6):
            if (x, y, z) not in D or bare(D[(x, y, z)]) in ('dirt', 'grass_block'): S(x, y, z, ('deepslate_bricks', 'deepslate_tiles', 'cracked_deepslate_bricks')[h(abs(x - MX), y, z) % 3], '입구 계단 벽')
    for x in range(MX - 1, MX + 2):
        if k: S(x, T - 1, z, 'deepslate_tiles', '입구 계단 밑') if (x, T - 1, z) not in D else None
        S(x, T + 5, z, 'deepslate_tiles', '입구 계단 천장') if bare(D.get((x, T + 5, z), 'x')) in ('dirt', 'grass_block', 'x') else None
for z in (2526, 2522):
    for sgn in (1, -1): pass
hang(MX, 63, GATE_Z - 5, '계단 등'); hang(MX, 59, GATE_Z - 9, '계단 등')
sign(MX + 2, 66, GATE_Z + 1, 'south', ['지하 왕묘', '왕의 우물이', '세 층을 꿰뚫는', '얽힌 무덤'], 'yellow') if False else None
step('입구 앞(바깥)', MX, 65, 2540)

# ===================================================================== 1층
corr('입구 회랑', 3641, 3643, 2486, 2521, F1, 4, 1)
for z in (2492, 2500, 2508, 2516): hang(3642, 55, z, '회랑 등', SOUL)
for z in (2496, 2504, 2512):                                                     # 벽감(양쪽)
    for x in (3640, 3644):
        for y in (53, 54): S(x, y, z, 'cave_air', '회랑 벽감')
        S(x, 52, z, 'polished_deepslate', '벽감 받침')
step('입구 회랑', 3642, 52, 2510)
room('h1', '대회랑', 3636, 3664, 2471, 2485, F1, 7, 1)
for x in range(3638, 3664, 5):                                                   # 기둥 두 줄
    for z in (2474, 2482):
        for y in range(52, 59): S(x, y, z, 'polished_deepslate' if y in (52, 58) else 'deepslate_tiles', '대회랑 기둥')
        hang(x, 58, z + (1 if z == 2474 else -1), '대회랑 등', SOUL) if False else None
for x in range(3640, 3664, 5):
    for z in (2474, 2482): hang(x, 58, z, '대회랑 등', SOUL)
step('대회랑', 3650, 52, 2478)
sign(3636, 54, 2478, 'east', ['지하 왕묘', '왕의 우물이', '세 층을 꿰뚫는다', '→ 동쪽 우물'], 'yellow')
sign(3646, 54, 2471, 'south', ['↑ 묘지기 방', '', '↓ 무너진 예배실', '(바닥 조심)'], 'yellow')
# 묘지기 방
corr('묘지기 방 길', 3648, 3650, 2459, 2470, F1, 4, 1)
room('gk', '묘지기 방', 3644, 3656, 2446, 2458, F1, 5, 1)
TRAP_GK = (3647, F1, 2446); LEV_GK = (3648, 50, 2446)
for (x, z) in ((3646, 2452), (3654, 2450), (3650, 2456), (3654, 2456)): hang(x, 56, z, '묘지기 방 등')
for x in range(3652, 3656): S(x, 52, 2446, 'spruce_planks', '묘지기 탁자') if x != 3655 else None
sign(3651, 53, 2446, 'south', ['묘지기 방', '바닥 철 다락문은', '밑에서만 열린다', '(납골당 사다리)'])
sign(3656, 53, 2452, 'west', ['묘지기의 글', '봉인된 보물방의', '열쇠는 사제가', '숨겨 두었다'])
step('묘지기 방', 3650, 52, 2452)
# 무너진 예배실
corr('예배실 길', 3654, 3656, 2486, 2491, F1, 4, 1)
room('ch', '무너진 예배실', 3650, 3662, 2492, 2504, F1, 6, 1)
CRACK = [(x, F1, z) for x in (3655, 3656, 3657) for z in (2497, 2498, 2499)]
for p in CRACK: S(*p, 'cracked_deepslate_tiles', '금 간 바닥(밟으면 꺼짐)')
for x in range(3651, 3662):
    if x in (3655, 3656, 3657): continue
    for z in (2495, 2497, 2499, 2501): S(x, 52, z, 'deepslate_tile_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]' if False else 'dark_oak_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]', '예배실 걸상') if (x + z) % 3 else None
for x in range(3654, 3659): S(x, 52, 2504, 'polished_deepslate', '예배 단')
S(3656, 53, 2504, 'chiseled_deepslate', '예배 단')
for (x, z) in ((3652, 2494), (3660, 2494), (3652, 2502), (3660, 2502), (3656, 2493)): hang(x, 57, z, '예배실 등')
for z in range(2492, 2505, 3):                                                   # 무너진 기둥 조각
    S(3650, 52, z, 'cobbled_deepslate', '무너진 조각'); S(3662, 52, z + 1, 'cobbled_deepslate', '무너진 조각')
sign(3656, 53, 2503, 'north', ['무너진 예배실', '가운데 금 간 바닥은', '밟으면 꺼진다', '밑은 사제 숙소'])
step('예배실 앞', 3656, 52, 2494); step('예배실 단 앞', 3656, 52, 2502)
# 우물 방(1층)
corr('우물 방 길', 3665, 3667, 2477, 2479, F1, 4, 1)
room('sh', '왕의 우물 위 다리', 3668, 3696, 2464, 2492, F1, 7, 1)
for x in range(3668, 3697):
    for z in range(2464, 2493):
        if inwell(x, z):
            for y in range(F1, 59): S(x, y, z, 'cave_air', '우물')
BRIDGE = [(x, F1, z) for x in range(3677, 3688) for z in range(2476, 2481) if inwell(x, z)]
for p in BRIDGE: S(*p, 'polished_deepslate' if p[2] in (2476, 2480) else 'deepslate_tiles', '우물 위 다리')
GATE_B = (3682, 52, 2480)
for x in range(3678, 3687):
    for z in (2476, 2480):
        if (x, z) != (GATE_B[0], GATE_B[2]) and inwell(x, z): S(x, 52, z, 'deepslate_brick_wall', '다리 난간')
for x in range(3668, 3697):
    for z in range(2464, 2493):
        if wellring(x, z) and not (z in range(2476, 2481) and abs(x - WC[0]) >= 5): S(x, 52, z, 'deepslate_brick_wall', '우물 난간')
door(GATE_B[0], 52, GATE_B[2], 'north', '우물 덧문(종이 울리면 열림)')
for (x, z) in ((3672, 2468), (3692, 2468), (3672, 2488), (3692, 2488), (3682, 2467), (3682, 2489), (3671, 2478), (3693, 2478)): hang(x, 58, z, '우물 방 등', SOUL)
for (x, z) in ((3675, 2471), (3689, 2471), (3675, 2485), (3689, 2485)):          # 기둥
    for y in range(52, 59): S(x, y, z, 'polished_deepslate', '우물 방 기둥')
sign(3676, 53, 2471, 'east', ['왕의 우물', '처음엔 밑으로', '못 내려간다', '납골당을 돌아라'], 'yellow')
sign(3682, 54, 2481, 'south', ['우물 덧문', '종지기 탑의 종이', '울리면 열린다', '(밑은 깊은 물)'], 'yellow') if False else None
step('다리 서쪽', 3676, 52, 2478); step('다리 가운데', 3682, 52, 2478); step('우물 방 북동', 3692, 52, 2466)
# 봉인된 보물방
corr('보물방 길', 3692, 3694, 2450, 2463, F1, 4, 1); corr('보물방 길', 3695, 3698, 2450, 2452, F1, 4, 1)
room('sl', '봉인된 보물방', 3700, 3712, 2445, 2456, F1, 5, 1)
DOOR_SL = (3699, 52, 2451); door(*DOOR_SL, 'east', '봉인된 보물방 문')
sign(3698, 54, 2450, 'west', ['봉인된 보물방', '묘지기 열쇠를', '지니고 문 앞에', '서면 열린다'], 'yellow')
for (x, z) in ((3703, 2448), (3709, 2448), (3703, 2454), (3709, 2454)): hang(x, 57 - 1, z, '보물방 등')
for x in range(3704, 3709): S(x, 52, 2445, 'gold_block' if x == 3706 else 'polished_deepslate', '보물 단')
CHESTS.append(dict(곳='봉인된 보물방(보물표)', 키='sl_loot', x=3706, y=53, z=2446, 상태='chest[facing=south,type=single,waterlogged=false]', 보물표='minecraft:chests/simple_dungeon', Items=[]))
CHESTS.append(dict(곳='봉인된 보물방(금)', 키='sl_gold', x=3711, y=52, z=2450, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_ingot', 4, None), (13, 'minecraft:golden_carrot', 4, None), (15, 'minecraft:gold_nugget', 12, None)]))
step('봉인된 보물방', 3706, 52, 2451); step('보물방 문 앞', 3697, 52, 2451)
# 종지기 탑
corr('종지기 탑 길', 3697, 3703, 2488, 2490, F1, 4, 1); corr('종지기 탑 길', 3701, 3703, 2491, 2493, F1, 4, 1)
room('bt', '종지기 탑', 3700, 3710, 2494, 2504, F1, 8, 1)
BELL = (3705, 59, 2499); S(*BELL, 'bell[attachment=ceiling,facing=north,powered=false]', '종')
for y in range(57, 59):                                                          # 종 둘레 들보
    pass
FR = [dict(곳='북벽', p=(3705, 55, 2494), f='south', 처음=5), dict(곳='동벽', p=(3710, 55, 2499), f='west', 처음=4), dict(곳='남벽', p=(3705, 55, 2504), f='north', 처음=2), dict(곳='서벽', p=(3700, 55, 2499), f='east', 처음=4)]
FACE = {'south': 3, 'north': 2, 'west': 4, 'east': 5}
for fr in FR:
    x, y, z = fr['p']; ax = {'south': (0, -1), 'north': (0, 1), 'west': (1, 0), 'east': (-1, 0)}[fr['f']]
    S(x + ax[0], y, z + ax[1], 'polished_deepslate', '액자 벽'); S(x + ax[0], y + 1, z + ax[1], 'chiseled_deepslate', '액자 위 표시')
    FRAMES.append(dict(fr, Facing=FACE[fr['f']], 벽=(x + ax[0], y, z + ax[1])))
for (x, z) in ((3701, 2495), (3709, 2495), (3701, 2503), (3709, 2503)): hang(x, 59, z, '탑 등')
for y in range(52, 60):                                                          # 탑 모서리 기둥
    for (x, z) in ((3700, 2494), (3710, 2494), (3700, 2504), (3710, 2504)): S(x, y, z, 'polished_deepslate', '탑 기둥')
sign(3704, 53, 2494, 'south', ['종지기 탑', '네 액자의 화살이', '모두 종을 보면', '종이 울린다'], 'yellow')
sign(3708, 53, 2494, 'south', ['종이 울리면', '우물 다리의', '덧문이 열린다', '(뛰어들면 2층)'], 'yellow')
step('종지기 탑', 3705, 52, 2499)
# 사슬 승강기 위(1층 곁방)
corr('승강기 곁방', 3659, 3665, 2452, 2470, F1, 5, 1)
LIFT = [(x, z) for x in (3661, 3662, 3663) for z in (2455, 2456, 2457)]
LIFT_TOP = [(x, F1, z) for (x, z) in LIFT]
for p in LIFT_TOP: S(*p, 'iron_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]', '승강기 덮개(묘실에서 켜면 열림)')
for x in range(3660, 3665):
    for z in range(2454, 2459):
        if (x, z) not in LIFT and (x, z) != (3662, 2458): S(x, 52, z, 'deepslate_brick_wall', '승강기 난간')
for (x, z) in ((3660, 2454), (3664, 2454), (3660, 2458), (3664, 2458)):
    for y in range(53, 57): S(x, y, z, 'iron_chain[axis=y,waterlogged=false]', '승강기 사슬')
hang(3662, 56, 2462, '곁방 등'); hang(3662, 56, 2466, '곁방 등'); hang(3660, 56, 2453, '곁방 등') if False else None
sign(3662, 53, 2470, 'north', ['사슬 승강기', '왕의 묘실에서', '사슬을 풀면', '움직인다'], 'yellow') if False else None
sign(3665, 53, 2460, 'west', ['사슬 승강기', '왕의 묘실에서', '레버를 당기면', '덮개가 열린다'], 'yellow')
LIFT_LAND = (3662, 52, 2461); step('승강기 곁방', *LIFT_LAND)

# ===================================================================== 2층
room('pr', '사제 숙소', 3649, 3663, 2491, 2505, F2, 5, 2)
hollow(3655, 3657, 45, 50, 2497, 2499, '꺼지는 바닥 밑 굴'); shell(3654, 3658, 45, 51, 2496, 2500, 2, '꺼지는 바닥 굴 벽')
for p in CRACK: S(*p, 'cracked_deepslate_tiles', '금 간 바닥(밟으면 꺼짐)')
POOL = [(x, F2, z) for x in (3655, 3656, 3657) for z in (2497, 2498, 2499)]
for p in POOL: S(*p, 'water[level=0]', '떨어지는 곳 물웅덩이')
for (x, z) in ((3651, 2493), (3661, 2493), (3651, 2503), (3661, 2503)): hang(x, 44, z, '사제 숙소 등')
for z in range(2492, 2505, 2): S(3663, 40, z, 'bookshelf', '사제 책장'); S(3663, 41, z, 'bookshelf', '사제 책장')
for x in (3650, 3651, 3652): S(x, 40, 2505, 'spruce_planks', '사제 탁자')
KEYC = '"minecraft:item_name":"묘지기 열쇠","minecraft:lore":["봉인된 보물방의 열쇠","지니고 문 앞에 서면 열린다","왕묘를 나가면 사라진다"],"minecraft:max_stack_size":1,"minecraft:custom_data":{bt_d1:1b,bt_k1:1b}'
CHESTS.append(dict(곳='사제의 상자(묘지기 열쇠)', 키='key', x=3651, y=41, z=2505, 상태='chest[facing=north,type=single,waterlogged=false]', Items=[(13, 'minecraft:trial_key', 1, KEYC)]))
sign(3650, 42, 2505, 'north', ['사제의 상자', '묘지기 열쇠는', '1층 동쪽', '봉인된 보물방에'])
sign(3649, 41, 2499, 'east', ['← 관 창고', '납골당으로', '이어진다', '']); sign(3662, 41, 2496, 'west', ['위에서 떨어졌다면', '서쪽 문으로', '돌아 나간다', ''])
step('사제 숙소', 3652, 40, 2498)
corr('숙소 길', 3637, 3648, 2495, 2497, F2, 4, 2); corr('숙소 길', 3637, 3639, 2491, 2494, F2, 4, 2)
room('cf', '관 창고', 3630, 3642, 2477, 2490, F2, 5, 2)
for (x, z) in ((3632, 2479), (3632, 2483), (3632, 2487), (3640, 2479), (3640, 2483)):   # 관 더미
    for y in (40, 41): S(x, y, z, 'stripped_dark_oak_wood[axis=y]' if y == 40 else 'dark_oak_planks', '관')
    S(x, 40, z + 1, 'stripped_dark_oak_wood[axis=y]', '관')
for (x, z) in ((3634, 2480), (3638, 2480), (3634, 2487), (3638, 2487)): hang(x, 44, z, '관 창고 등')
sign(3638, 41, 2477, 'south', ['관 창고', '↑ 북쪽 길은', '납골당', ''])
step('관 창고', 3636, 40, 2484)
corr('창고 길', 3634, 3636, 2457, 2476, F2, 4, 2)
room('os', '납골당', 3636, 3650, 2446, 2456, F2, 5, 2)
for x in range(3637, 3650, 2):                                                   # 뼈 선반
    for y in (40, 41): S(x, y, 2456, 'bone_block[axis=y]', '뼈 선반') if x not in (3647,) else None
for z in range(2448, 2455, 2): S(3636, 40, z, 'bone_block[axis=x]', '뼈 더미')
for (x, z) in ((3639, 2449), (3644, 2449), (3639, 2453), (3644, 2453), (3649, 2453)): hang(x, 44, z, '납골당 등', SOUL)
for y in range(40, 51): S(TRAP_GK[0], y, 2446, 'ladder[facing=south,waterlogged=false]', '납골당 사다리')
hollow(3647, 3648, 45, 50, 2446, 2446, '사다리 굴'); shell(3646, 3649, 45, 51, 2445, 2447, 2, '사다리 굴 벽')
for y in range(45, 51): S(TRAP_GK[0], y, 2446, 'ladder[facing=south,waterlogged=false]', '납골당 사다리')
S(3648, 51, 2446, 'polished_deepslate', '다락문 옆 바닥(레버가 힘을 줌)')
S(*TRAP_GK, 'iron_trapdoor[facing=south,half=top,open=false,powered=false,waterlogged=false]', '묘지기 방 다락문(밑에서만 열림)')
S(*LEV_GK, 'lever[face=ceiling,facing=south,powered=false]', '다락문 레버')
sign(3645, 41, 2446, 'south', ['사다리 위', '레버를 당기면', '묘지기 방', '다락문이 열린다'])
sign(3650, 41, 2454, 'west', ['→ 동쪽 길은', '우물 둘레 회랑', '', ''])
step('납골당', 3642, 40, 2451); step('납골당 사다리 밑', 3647, 40, 2447)
corr('납골당 길', 3651, 3667, 2449, 2451, F2, 4, 2); corr('납골당 길', 3665, 3667, 2452, 2469, F2, 4, 2)
for z in (2456, 2463): hang(3666, 43, z, '길 등', SOUL)
hang(3658, 43, 2450, '길 등', SOUL)
# 우물 둘레 회랑
room('ring', '우물 둘레 회랑', 3668, 3696, 2464, 2492, F2, 6, 2)
for x in range(3668, 3697):
    for z in range(2464, 2493):
        if inwell(x, z):
            for y in range(24, 51): S(x, y, z, 'cave_air', '우물')
LAD_W = [(3686, y, 2478) for y in range(24, 40)]
for x in range(3668, 3697):
    for z in range(2464, 2493):
        if wellring(x, z) and (x, z) != (3687, 2478): S(x, 40, z, 'stone_brick_wall', '우물 둘레 난간')
for (x, z) in ((3673, 2469), (3691, 2469), (3673, 2487), (3691, 2487)):
    for y in range(40, 46): S(x, y, z, 'polished_andesite' if y in (40, 45) else 'stone_bricks', '회랑 기둥')
for (x, z) in ((3671, 2466), (3682, 2466), (3693, 2466), (3671, 2490), (3682, 2490), (3693, 2490), (3670, 2478), (3694, 2478)): hang(x, 45, z, '회랑 등', SOUL)
sign(3687, 41, 2477, 'east', ['우물 바닥 사다리', '물이 빠지면', '내려갈 수 있다', '(물에 잠긴 묘의 수문)'], 'yellow') if False else None
sign(3692, 41, 2469, 'east', ['우물 바닥', '물에 잠긴 묘의', '수문을 열면', '물이 빠진다'], 'yellow')
step('우물 둘레 회랑', 3672, 40, 2478); step('우물 사다리 위', 3688, 40, 2478)
# 순장 행렬 방
corr('행렬 방 길', 3692, 3694, 2453, 2463, F2, 4, 2); corr('행렬 방 길', 3695, 3699, 2452, 2454, F2, 4, 2)
room('nb', '순장 행렬 방', 3700, 3712, 2441, 2454, F2, 6, 2)
ORDER = [dict(n='횃불잡이', c='orange', head='jack_o_lantern[facing=west]'), dict(n='악사', c='light_blue', head='note_block[instrument=harp,note=0,powered=false]'),
         dict(n='사제', c='white', head='bookshelf'), dict(n='관을 멘 이', c='brown', head='dark_oak_planks')]
def statue(x, z, fig, why, face):
    S(x, 40, z, 'polished_blackstone', why + ' 받침'); S(x, 41, z, fig['c'] + '_terracotta', why); S(x, 42, z, fig['c'] + '_terracotta', why); S(x, 43, z, fig['head'].replace('facing=west', f'facing={face}'), why)
for i, fig in enumerate(ORDER):                                                  # 벽화: 북 → 남 차례(동벽)
    z = 2443 + i * 3; statue(3711, z, fig, f'행렬 {i + 1}', 'west')
    sign(3710, 41, z, 'west', [f'{i + 1}째', fig['n'], '', ''], 'yellow')
for z in range(2443, 2453):
    S(3712, 40, z, 'polished_blackstone', '행렬 길')
for (x, z) in ((3703, 2444), (3703, 2451), (3708, 2444), (3708, 2451)): hang(x, 45, z, '행렬 방 등')
sign(3700, 42, 2447, 'east', ['순장 행렬 방', '왕을 따르던 행렬은', '동쪽 벽 북쪽부터', '이 차례로 걸었다'], 'yellow')
sign(3700, 42, 2449, 'east', ['순장 회랑(3층)의', '석상 단추를', '같은 차례로 누르면', '왕의 묘실이 열린다'], 'yellow')
step('순장 행렬 방', 3705, 40, 2448)
# 행렬 방 → 3층 돌계단(서쪽으로 내려감)
corr('돌계단 참', 3700, 3703, 2436, 2440, F2, 4, 2)
for x in range(3700, 3704): S(x, F2 + 1, 2440, 'cave_air', '돌계단 참')
for k in range(1, 17):
    x = 3700 - k; T = 39 - k
    for z in (2436, 2437, 2438):
        S(x, T, z, stair('stone_brick' if T > 31 else 'polished_blackstone_brick', 'east'), '돌계단')
        for y in range(T + 1, T + 5): S(x, y, z, 'cave_air', '돌계단 머리')
    shell(x, x, T - 1, T + 5, 2435, 2439, 2 if T > 31 else 3, '돌계단 벽', yf=T)
for k in (4, 9, 14): hang(3700 - k, 39 - k + 4, 2437, '돌계단 등', SOUL)
step('돌계단 위', 3701, 40, 2438)
# 물에 잠긴 묘(물길 미로)
corr('물 묘 길', 3697, 3703, 2488, 2490, F2, 4, 2); corr('물 묘 길', 3701, 3703, 2491, 2493, F2, 4, 2)
FLX, FLZ = (3700, 3709), (2494, 2510)
shell(3699, 3715, 35, 44, 2493, 2511, 2, '물 묘 벽')
for x in range(3700, 3715):
    for z in range(2494, 2511):
        for y in range(36, 44): S(x, y, z, 'prismarine_bricks' if (x + y + z) % 3 else 'dark_prismarine', '물 묘 속(벽)') if not (x >= 3710 and z >= 2505 and y >= 39) else None
PATH_MAIN = [(3702, 2494), (3701, 2494), (3701, 2495)] + [(3701, z) for z in range(2496, 2503)] + [(x, 2502) for x in range(3702, 3707)] + [(3706, z) for z in range(2503, 2510)] + [(x, 2509) for x in range(3707, 3710)]
PATH_DEAD = [(3703, 2494)] + [(x, 2495) for x in range(3702, 3708)] + [(3701, z) for z in range(2503, 2509)] + [(3702, 2508), (3703, 2508)] + [(3707, 2505), (3708, 2505), (3708, 2504), (3708, 2503)] + [(3703, z) for z in range(2497, 2501)] + [(3702, 2498)]
PATH_DEAD = [p for p in PATH_DEAD if p not in PATH_MAIN]
WATER = set(PATH_MAIN) | set(PATH_DEAD)
for (x, z) in WATER:
    for y in range(36, 40): S(x, y, z, 'water[level=0]', '물 묘 물길')
    S(x, 35, z, 'prismarine_bricks', '물 묘 바닥')
for i, (x, z) in enumerate(PATH_MAIN):
    if i % 3 == 1: S(x, 35, z, 'sea_lantern', '바른 길 바다 등불')
DEADEND = [(3707, 2495), (3703, 2508), (3708, 2503), (3703, 2497), (3702, 2498)]
for (x, z) in DEADEND: S(x, 36, z, 'sea_pickle[pickles=1,waterlogged=true]', '막다른 길 바다 피클')
for (x, z) in ((3701, 2494), (3702, 2494), (3703, 2494)):                       # 뛰어드는 곳(위가 트임)
    for y in range(40, 44): S(x, y, z, 'cave_air', '물 묘 들머리')
POCKET = [(3701, 2499), (3704, 2502), (3706, 2506)]
for (x, z) in POCKET:
    for y in (40, 41): S(x, y, z, 'cave_air', '숨 쉬는 틈')
    S(x, 42, z, 'sea_lantern', '숨 쉬는 틈 등')
for y in (40, 41, 42, 43): S(3709, y, 2509, 'cave_air', '물길 끝 구멍')
room(None, '수문 곁방', 3710, 3714, 2505, 2510, F2, 4, 2)
for z in range(2505, 2511):                                                      # 곁방과 물 사이 벽(물 높이까지)
    for y in range(35, 39): S(3710, y, z, 'prismarine_bricks', '곁방 밑')
for x in range(3710, 3715):
    for z in range(2505, 2511):
        for y in range(35, 39): S(x, y, z, 'prismarine_bricks', '곁방 밑')
LEV_FL = (3714, 41, 2507); S(*LEV_FL, 'lever[face=wall,facing=west,powered=false]', '수문 레버')
S(3715, 41, 2507, 'waxed_oxidized_copper', '수문 레버 받침')
sign(3714, 41, 2509, 'west', ['수문', '레버를 당기면', '우물 바닥의', '물이 빠진다'], 'yellow')
hang(3712, 43, 2507, '곁방 등'); hang(3712, 43, 2510, '곁방 등') if False else None
DOOR_AL = (3712, 40, 2511); door(*DOOR_AL, 'south', '곁방 철문(안쪽 레버)')
LEV_AL = (3713, 41, 2510); S(*LEV_AL, 'lever[face=wall,facing=north,powered=false]', '곁방 철문 레버')
sign(3711, 41, 2510, 'north', ['물 밖 길', '레버를 당기면', '철문이 열린다', '(안쪽에서만)'])
step('수문 곁방', 3712, 40, 2507)
sign(3700, 41, 2492, 'east', ['물에 잠긴 묘', '바다 등불을 따라', '헤엄쳐라. 피클은', '막다른 길'], 'yellow') if False else None
sign(3703, 41, 2492, 'west', ['물에 잠긴 묘', '바다 등불 = 바른 길', '피클 = 막다른 길', '숨은 천장 틈에서'], 'yellow')
step('물 묘 들머리', 3702, 40, 2492)
corr('물 밖 길', 3688, 3713, 2512, 2514, F2, 4, 2); corr('물 밖 길', 3688, 3690, 2494, 2511, F2, 4, 2)
DOOR_RG = (3689, 40, 2493); door(*DOOR_RG, 'north', '회랑 남쪽 철문(바깥쪽 레버)')
LEV_RG = (3690, 41, 2494); S(*LEV_RG, 'lever[face=wall,facing=south,powered=false]', '회랑 남쪽 철문 레버')
for x in (3693, 3700, 3707): hang(x, 43, 2513, '물 밖 길 등', SOUL)
for z in (2498, 2505): hang(3689, 43, z, '물 밖 길 등', SOUL)
sign(3688, 41, 2494, 'south', ['레버를 당기면', '우물 둘레 회랑', '철문이 열린다', ''])
step('물 밖 길', 3689, 40, 2505)

# ===================================================================== 3층
for x in range(3676, 3689):                                                      # 우물 바닥·우물 벽
    for z in range(2472, 2485):
        if inwell(x, z): S(x, F3, z, 'gilded_blackstone' if (x, z) == WC else 'polished_deepslate' if dw(x, z) > 3 else 'deepslate_tiles', '우물 바닥')
        elif wellring(x, z):
            for y in range(F3, 39): S(x, y, z, 'polished_deepslate' if y % 5 == 0 else 'deepslate_tiles', '우물 벽')
        else:
            if (x, F3, z) not in D: S(x, F3 - 1, z, 'deepslate_tiles', '우물 밑') if False else None
for x in range(3677, 3688):
    for z in range(2473, 2484):
        if inwell(x, z): S(x, F3 - 1, z, 'deepslate_tiles', '우물 밑')
GATES = {'서': [(3677, y, z) for y in (24, 25, 26) for z in (2477, 2478, 2479)], '남': [(x, y, 2483) for y in (24, 25, 26) for x in (3681, 3682, 3683)]}
for g in GATES.values():
    for p in g: S(*p, 'waxed_oxidized_copper', '수문(물이 빠지면 열림)')
WELLW = [(x, y, z) for x in range(3677, 3688) for z in range(2473, 2484) for y in range(24, 39) if inwell(x, z) and (x, y, z) not in set(LAD_W)]
for p in WELLW: S(*p, 'water[level=0]', '우물 물')
for p in LAD_W: S(*p, f'ladder[facing=west,waterlogged={"true" if p[1] < 39 else "false"}]', '우물 사다리')
corr('왕의 길 들목', 3681, 3683, 2484, 2485, F3, 4, 3)
room('kw', '왕의 길', 3679, 3695, 2486, 2518, F3, 7, 3)
for z in range(2489, 2518, 5):
    for x in (3681, 3693):
        for y in range(24, 31): S(x, y, z, 'polished_blackstone' if y in (24, 30) else 'polished_blackstone_bricks', '왕의 길 기둥')
for z in range(2487, 2518):
    for x in range(3688, 3693): S(x, F3, z, 'gilded_blackstone' if x == 3690 and z % 3 == 0 else 'polished_blackstone', '왕의 길 가운데 길')
for z in range(2491, 2518, 5):
    for x in (3683, 3691): hang(x, 30, z, '왕의 길 등', SOUL)
for z in (2493, 2508): hang(3687, 30, z, '왕의 길 등')
for (x, z) in ((3680, 2487), (3694, 2487), (3680, 2517), (3694, 2517)): hang(x, 30, z, '왕의 길 구석 등')
for a in range(8):                                                               # 우물 벽 바다 등불(물속과 마른 바닥을 밝힘)
    t = math.radians(45 * a + 22.5); x, z = int(round(WC[0] + 5 * math.cos(t))), int(round(WC[1] + 5 * math.sin(t)))
    if wellring(x, z) and (x, z) not in ((3687, 2478),):
        for y in (26, 32): S(x, y, z, 'sea_lantern', '우물 벽 등')
sign(3686, 25, 2486, 'south', ['왕의 길', '남쪽 끝은', '일곱 증표의 제단', ''], 'yellow')
step('우물 바닥', 3680, 24, 2478); step('왕의 길', 3690, 24, 2500); step('제단 앞', 3690, 24, 2516); step('제단 방', 3690, 24, 2530)
corr('순장 회랑 길', 3648, 3676, 2477, 2479, F3, 4, 3); corr('순장 회랑 길', 3648, 3650, 2471, 2476, F3, 4, 3)
for x in (3655, 3663, 3671): hang(x, 27, 2478, '길 등', SOUL)
step('순장 회랑 길', 3665, 24, 2478)
room('sp', '순장 회랑', 3642, 3657, 2442, 2470, F3, 6, 3)
SP_ORDER = [3, 0, 2, 1]                                                          # 석상 자리(북→남)에 선 사람
SPOT = [(3643, 2447, 'east'), (3656, 2453, 'west'), (3643, 2459, 'east'), (3656, 2465, 'west')]
BUTTONS = []
for (x, z, face), oi in zip(SPOT, SP_ORDER):
    fig = ORDER[oi]; S(x, 24, z, 'polished_blackstone', '석상 받침'); S(x, 25, z, fig['c'] + '_terracotta', '석상'); S(x, 26, z, fig['c'] + '_terracotta', '석상'); S(x, 27, z, fig['head'].replace('facing=west', f'facing={face}'), '석상')
    bx = x + (1 if face == 'east' else -1); S(bx, 24, z, 'polished_blackstone_button[face=floor,facing=' + face + ',powered=false]', f'{fig["n"]} 석상 단추')
    BUTTONS.append(dict(n=fig['n'], 차례=oi + 1, p=(bx, 24, z), 석상=(x, 25, z)))
    sign(x, 25, z + 1 if face == 'east' else z - 1, 'south' if face == 'east' else 'north', [fig['n'], '석상', '', ''], 'yellow') if False else None
for (x, z) in ((3646, 2445), (3653, 2445), (3646, 2456), (3653, 2456), (3646, 2467), (3653, 2467)): hang(x, 29, z, '순장 회랑 등', SOUL)
sign(3649, 25, 2442, 'south', ['순장 회랑', '석상 발밑 단추를', '행렬의 차례로', '눌러라'], 'yellow')
sign(3651, 25, 2442, 'south', ['틀리면 처음부터', '차례는 2층', '순장 행렬 방', '벽화에 있다'], 'yellow')
step('순장 회랑', 3650, 24, 2456); step('순장 회랑 북', 3649, 24, 2444)
corr('순장 회랑 북길', 3644, 3683, 2436, 2438, F3, 4, 3); corr('순장 회랑 북길', 3644, 3646, 2439, 2441, F3, 4, 3)
for x in (3652, 3662, 3676): hang(x, 27, 2437, '북길 등', SOUL)
for x in range(3670, 3675):                                                      # 묘실 엿보는 창
    for y in (25, 26):
        S(x, y, 2439, 'iron_bars', '묘실 창살'); S(x, y, 2440, 'iron_bars', '묘실 창살'); S(x, y, 2441, 'iron_bars', '묘실 창살')
step('북길', 3672, 24, 2437)
room('fin', '왕의 묘실', 3661, 3684, 2442, 2458, F3, 7, 3)
DOOR_FIN = (3658, 24, 2447); door(*DOOR_FIN, 'east', '왕의 묘실 문(순장 행렬)')
hollow(3659, 3660, 24, 26, 2446, 2448, '묘실 문간')
for x in range(3669, 3677):                                                      # 석관
    for z in (2449, 2450, 2451):
        S(x, 24, z, 'polished_blackstone' if x in (3669, 3676) or z != 2450 else 'gilded_blackstone', '석관')
        if x not in (3669, 3676): S(x, 25, z, 'polished_blackstone_slab[type=bottom,waterlogged=false]', '석관 뚜껑')
S(3672, 25, 2450, 'gold_block', '석관 왕관'); S(3673, 25, 2450, 'gold_block', '석관 왕관')
for z in range(2443, 2458, 4):
    for x in (3666, 3680): hang(x, 30, z, '묘실 등')
CHESTS.append(dict(곳='묘실 보물(금·음식)', 키='fin_gold', x=3671, y=24, z=2443, 상태='chest[facing=south,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_ingot', 6, None), (15, 'minecraft:bread', 6, None)]))
CHESTS.append(dict(곳='묘실 보물(보물표)', 키='fin_loot', x=3674, y=24, z=2443, 상태='chest[facing=south,type=single,waterlogged=false]', 보물표='minecraft:chests/simple_dungeon', Items=[]))
for x in range(3670, 3676): S(x, F3, 2442, 'gold_block' if x in (3672, 3673) else 'gilded_blackstone', '보물 단')
LEV_LIFT = (3665, 25, 2458); S(*LEV_LIFT, 'lever[face=wall,facing=north,powered=false]', '사슬 승강기 레버')
for (x, z) in LIFT: S(x, F3, z, 'waxed_copper_block' if (x, z) != (3662, 2456) else 'gilded_blackstone', '승강기 발판')
hollow(3661, 3663, 31, 50, 2455, 2457, '승강기 굴'); shell(3660, 3664, 31, 51, 2454, 2458, 1, '승강기 굴 벽')
for y in range(24, 31): S(3662, y, 2458, 'polished_blackstone', '사다리 받침 기둥')
for y in range(24, 51): S(3662, y, 2457, 'ladder[facing=north,waterlogged=false]', '승강기 사다리')
for (x, z) in ((3661, 2455), (3663, 2455), (3661, 2457), (3663, 2457)):
    for y in range(31, 51): S(x, y, z, 'iron_chain[axis=y,waterlogged=false]', '승강기 사슬')
for y in (36, 42, 48): S(3664, y, 2456, 'sea_lantern', '승강기 굴 등'); S(3662, y, 2454, 'sea_lantern', '승강기 굴 등')
S(3660, 26, 2456, 'sea_lantern', '발판 등'); S(3660, 26, 2455, 'polished_blackstone', '발판 등 옆') if False else None
sign(3666, 25, 2458, 'north', ['사슬 승강기', '레버를 당기면', '발판이 1층 대회랑', '곁방으로 올린다'], 'yellow')
sign(3684, 25, 2450, 'west', ['왕의 묘실', '증표는 들어서면', '저절로 받는다', '(한 사람에 한 번)'], 'yellow')
step('왕의 묘실', 3672, 24, 2454); step('승강기 발판', 3662, 24, 2456)
for k in list(D):
    if k in ALT: D.pop(k)

# ===================================================================== 공용
def after(p, st=None): s = (st or {}).get(p) or D.get(p); return (s if s else nat(*p)).replace('minecraft:', '')
def nm(s): return s.split('[')[0]
def prop(s, k):
    if '[' in s:
        for kv in s[s.index('[') + 1:-1].split(','):
            a, b = kv.split('=')
            if a == k: return b
DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}; OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
def add(p, n): q = DIRS[n]; return (p[0] + q[0], p[1] + q[1], p[2] + q[2])
THINP = ('_wall', '_fence', 'iron_bars', '_pane')
NONFULL = {'ladder', 'lever', 'iron_door', 'iron_trapdoor', 'chest', 'polished_blackstone_button', SIGN, 'water', 'iron_chain', 'soul_lantern', 'lantern', 'sea_pickle', 'bell', 'iron_bars', 'polished_blackstone_slab', 'cave_air', 'air'} | PLANT
def full(n): return n not in NONFULL and not n.endswith(('_stairs', '_slab', '_wall', '_fence', '_button', '_sign'))
for p, s in list(D.items()):                                                     # 담·창살 이음
    n = nm(s)
    if n.endswith('_wall') or n == 'iron_bars':
        con = {}
        for dn in ('north', 'south', 'east', 'west'):
            q = nm(after(add(p, dn))); con[dn] = q.endswith(('_wall',)) or q == 'iron_bars' or full(q)
        if n == 'iron_bars': D[p] = 'iron_bars[' + ','.join(f'{k}={str(con[k]).lower()}' for k in ('east', 'north', 'south', 'west')) + ',waterlogged=false]'
        else:
            up = not ((con['north'] and con['south'] and not con['east'] and not con['west']) or (con['east'] and con['west'] and not con['north'] and not con['south']))
            D[p] = f'{n}[east={"low" if con["east"] else "none"},north={"low" if con["north"] else "none"},south={"low" if con["south"] else "none"},up={str(up).lower()},waterlogged=false,west={"low" if con["west"] else "none"}]'
# ---- 열림 상태(다 풀린 뒤)
OPEN = {}
def opendoor(p, f, hinge='left'):
    for i, hf in enumerate(('lower', 'upper')): OPEN[(p[0], p[1] + i, p[2])] = f'iron_door[facing={f},half={hf},hinge={hinge},open=true,powered=false]'
OD = dict(gate=(GATE_B, 'north'), sl=(DOOR_SL, 'east'), fin=(DOOR_FIN, 'east'), al=(DOOR_AL, 'south'), rg=(DOOR_RG, 'north'))
for k, (p, f) in OD.items(): opendoor(p, f)
OPEN[TRAP_GK] = 'iron_trapdoor[facing=south,half=top,open=true,powered=true,waterlogged=false]'; OPEN[LEV_GK] = 'lever[face=ceiling,facing=south,powered=true]'
for p in LIFT_TOP: OPEN[p] = 'iron_trapdoor[facing=north,half=top,open=true,powered=false,waterlogged=false]'
for p in CRACK: OPEN[p] = 'cave_air'
for p in WELLW: OPEN[p] = 'cave_air'
for p in LAD_W: OPEN[p] = 'ladder[facing=west,waterlogged=false]'
for g in GATES.values():
    for p in g: OPEN[p] = 'cave_air'
OPEN[LEV_FL] = 'lever[face=wall,facing=west,powered=true]'; OPEN[LEV_AL] = 'lever[face=wall,facing=north,powered=true]'; OPEN[LEV_RG] = 'lever[face=wall,facing=south,powered=true]'; OPEN[LEV_LIFT] = 'lever[face=wall,facing=north,powered=true]'
# ======================= 빛
LIGHT = {'soul_lantern': 10, 'sea_lantern': 15, 'lantern': 15, 'jack_o_lantern': 15}
PASS = set(AIRS) | {'ladder', 'lever', 'iron_door', 'iron_trapdoor', 'chest', 'polished_blackstone_button', SIGN, 'water', 'iron_chain', 'soul_lantern', 'lantern', 'sea_pickle', 'bell', 'iron_bars'} | PLANT
BX, BY, BZ = (3624, 3720), (20, 74), (2432, 2545)
def emit(s): n = nm(s); return 6 if n == 'sea_pickle' else LIGHT.get(n, 0)
NB_ = np.array([bare(k) for k in KEYS]); PM_ = np.isin(NB_, list(PASS))
def light_map(st=None):
    tr = PM_[NN[BY[0] + 64:BY[1] + 64, BZ[0] - Z0:BZ[1] - Z0, BX[0] - X0:BX[1] - X0]].copy(); Lm = np.zeros(tr.shape, np.int8); q = collections.deque()
    for p in set(D) | set(st or {}):
        x, y, z = p
        if not (BX[0] <= x < BX[1] and BY[0] <= y < BY[1] and BZ[0] <= z < BZ[1]): continue
        s = after(p, st); n = nm(s); j, k, i = y - BY[0], z - BZ[0], x - BX[0]
        tr[j, k, i] = n in PASS or n.endswith(('_slab', '_stairs', '_wall')); e = emit(s)
        if e: Lm[j, k, i] = e; q.append((j, k, i))
    sh = tr.shape
    while q:
        j, k, i = q.popleft(); v = Lm[j, k, i] - 1
        if v <= 0: continue
        for (a, b, c) in ((0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)):
            r, t, p_ = j + a, k + b, i + c
            if 0 <= r < sh[0] and 0 <= t < sh[1] and 0 <= p_ < sh[2] and tr[r, t, p_] and Lm[r, t, p_] < v: Lm[r, t, p_] = v; q.append((r, t, p_))
    return Lm
def lights(st=None, th=1):
    Lm = light_map(st); out = []; lo = collections.Counter()
    for p in D:
        if nm(after(p, st)) not in AIRS or p[1] >= G(p[0], p[2]): continue
        x, y, z = p
        b = nm(after((x, y - 1, z), st))
        if b in PASS - {'iron_trapdoor'} or b.endswith(('_wall', '_fence')): continue
        if not (BX[0] <= x < BX[1] and BY[0] <= y < BY[1] and BZ[0] <= z < BZ[1]): continue
        v = int(Lm[y - BY[0], z - BZ[0], x - BX[0]]); lo[v] += 1
        if v < th: out.append(p)
    return out, lo
filled = []
for _ in range(8):                                                               # 서는 칸 빛 4 이상 되게 등 채움
    left, _lo = lights(None, 3)
    left += [p for p in lights(OPEN, 3)[0] if p not in left]
    if not left: break
    while left:
        x, y, z = left[0]; yy = y
        while nm(after((x, yy + 1, z))) in AIRS and yy < y + 7: yy += 1
        if yy - y >= 2 and not nm(after((x, yy + 1, z))) in AIRS: S(x, yy, z, SOUL if y < 45 else LANT, '빛 채움 등'); filled.append((x, yy, z))
        else: NOTES.append(f'빛 채움 못 함 {left[0]}')
        left = [p for p in left if abs(p[0] - x) + abs(p[1] - y) + abs(p[2] - z) > 6]
for p in list(D):                                                                # 바뀐 땅 위 풀 치움
    u = add(p, 'up')
    if nat(*u).split('[')[0] in PLANT and u not in D and nm(after(p)) not in ('grass_block', 'dirt'):
        while nat(*u).split('[')[0] in PLANT: S(*u, 'air', '풀 치움'); u = add(u, 'up')
# ======================= 검사
chk = {}
STATES = set(D.values()) | set(OPEN.values()) | {'bell[attachment=ceiling,facing=north,powered=false]'}
chk['jar에 없는 블록·속성'] = [(s, jarchk.check(s)) for s in sorted(STATES) if jarchk.check(s) and not ('_wall[' in s and '=none' in jarchk.check(s)) and not s.startswith('note_block[')]
chk['jar 검사 못 하는 것(담 none·소리 블록 악기, 게임에 있는 값)'] = sorted({s.split('[')[0] for s in STATES if jarchk.check(s)} - {c[0].split('[')[0] for c in chk['jar에 없는 블록·속성']})
NL = set(zipfile.ZipFile(jarchk.JAR).namelist()); chk['jar에 없는 물건'] = [i for i in ('trial_key', 'gold_ingot', 'bread', 'echo_shard', 'golden_carrot', 'gold_nugget', 'arrow', 'item_frame', 'golden_helmet') if f'assets/minecraft/items/{i}.json' not in NL]
chk['자작'] = sum('birch' in s for s in D.values())
def tw(t): return sum(9 if ord(c) > 0x1100 and c not in '←→↓↑·' else 4 if c == ' ' else 6 for c in t)
chk['표지 한 줄 90칸 넘음'] = [(t, tw(t)) for s in SIGNS for t in s['글'] if tw(t) > 90]
chk['자연 땅·빈칸이 아닌 것을 바꾸는 칸(옛 던전 칸 제외)'] = [(k, nat(*k), WHY.get(k)) for k in D if bare(nat(*k)) not in NATURAL | set(AIRS) | PLANT and k not in OLD]
chk['제단 칸을 건드림'] = [k for k in D if k in ALT]
chk['입구 자리 땅이 Y64 가 아닌 열'] = bad_flat
def isent(k): return ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3]
chk['입구 둘레 밖 겉 땅 바뀐 칸'] = [k for k in D if k[1] >= G(k[0], k[2]) - 1 and not isent(k) and WHY.get(k) != '풀 치움']
cov = sorted((G(k[0], k[2]) - k[1], k, WHY.get(k)) for k, s in D.items() if nm(s) in AIRS and not isent(k) and k[1] < 62)
chk['가장 얇은 덮개(빈칸 위 땅까지, 입구 둘레 밖)'] = cov[:4]
def solid(p, st=None): n = nm(after(p, st)); return n not in PASS
def attached(p, s): return add(p, 'up') if prop(s, 'face') == 'ceiling' else add(p, 'down') if prop(s, 'face') == 'floor' else add(p, OPP[prop(s, 'facing')])
def support(st=None):
    out = []
    for p in set(D) | set(st or {}):
        s = after(p, st); n = nm(s); u = nm(after(add(p, 'up'), st))
        if (n == 'iron_door' and 'half=lower' in s) and not solid(add(p, 'down'), st): out.append((p, n))
        if n.endswith('lantern') and n != 'sea_lantern' and n != 'jack_o_lantern' and 'hanging=true' in s and not (solid(add(p, 'up'), st) or u == 'iron_chain'): out.append((p, n))
        if n.endswith('lantern') and 'hanging=false' in s and not solid(add(p, 'down'), st): out.append((p, n))
        if n in ('ladder', SIGN, 'lever', 'polished_blackstone_button') and not solid(attached(p, s), st): out.append((p, n, attached(p, s), after(attached(p, s), st)))
        if n == 'bell' and not solid(add(p, 'up'), st): out.append((p, n))
        if n in ('sea_pickle',) and not solid(add(p, 'down'), st): out.append((p, n))
        if n in PASS and u in ('gravel', 'sand'): out.append((add(p, 'up'), '떨어질 ' + u))
        if u in PLANT and n not in ('grass_block', 'dirt') and n not in PLANT: out.append((add(p, 'up'), '뜬 풀 ' + u))
    return out
chk['받침 없는·떨어질·뜬 풀'] = support() + support(OPEN)
def water_ok(st=None):
    out = []
    for p in set(D) | set(st or {}):
        s = after(p, st)
        if nm(s) == 'water' or 'waterlogged=true' in s:
            for dn in ('north', 'south', 'east', 'west', 'down'):
                q = add(p, dn); t = after(q, st)
                if not (solid(q, st) or nm(t) == 'water' or 'waterlogged=true' in t or nm(t) in ('iron_door',)): out.append((p, dn, t))
    return out
chk['물 샘(처음)'] = water_ok(); chk['물 샘(다 풀린 뒤)'] = water_ok(OPEN)
chk['서는 자리 문제'] = [s for s in STEPS if not (solid((s[1], s[2] - 1, s[3])) and all(nm(after((s[1], s[2] + i, s[3]))) in AIRS for i in (0, 1)))]
dk, lo = lights(); dko, loo = lights(OPEN); chk['서는 칸 빛 0(처음)'] = dk; chk['서는 칸 빛 0(다 풀린 뒤)'] = dko; chk['서는 칸 블록 빛 분포'] = {str(k): lo[k] for k in sorted(lo)}; chk['빛 채움 등'] = len(filled)
# ======================= 걷기
class Wk:
    def __init__(s, st, lift=False): s.st = st; s.lift = lift
    def a(s, p): return after(p, s.st)
    def free(s, p):
        t = s.a(p); n = nm(t)
        if n in ('iron_door', 'iron_trapdoor'): return 'open=true' in t
        return n in set(AIRS) | {'ladder', SIGN, 'lever', 'polished_blackstone_button', 'water', 'iron_chain', 'sea_pickle', 'polished_blackstone_slab'} | PLANT
    def hard(s, p): n = nm(s.a(p)); return (not s.free(p) or n == 'polished_blackstone_slab') and not n.endswith(('_wall', '_fence')) and n not in ('iron_door', 'iron_bars')
    def lad(s, p): t = s.a(p); n = nm(t); return n in ('ladder', 'water') or (n == 'iron_trapdoor' and 'open=true' in t and nm(s.a(add(p, 'down'))) == 'ladder')
    def stand(s, p): x, y, z = p; return s.free(p) and s.free((x, y + 1, z)) and (s.hard((x, y - 1, z)) or s.lad(p))
    def walk(s, a0):
        seen = {a0}; q = collections.deque([a0])
        while q:
            x, y, z = q.popleft(); nb = []
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for dy in (1, 0, -1, -2, -3):
                    p = (x + dx, y + dy, z + dz)
                    if dy == 1 and not s.free((x, y + 2, z)): continue
                    if s.stand(p) and all(s.free((p[0], yy, p[2])) for yy in range(p[1], y + 2)): nb.append(p); break
                a_, b_ = x + dx, z + dz                                          # 깊이 떨어지기
                if s.free((a_, y, b_)) and s.free((a_, y + 1, b_)):
                    yy = y
                    while yy > 20 and not s.stand((a_, yy, b_)) and s.free((a_, yy - 1, b_)): yy -= 1
                    if s.stand((a_, yy, b_)): nb.append((a_, yy, b_))
            if s.lad((x, y, z)) or s.lad((x, y - 1, z)):
                if s.free((x, y + 1, z)) and s.free((x, y + 2, z)): nb.append((x, y + 1, z))
                if s.free((x, y - 1, z)): nb.append((x, y - 1, z))
            if s.lift and (x, z) in LIFT and y <= 25: nb.append(LIFT_LAND)
            for p in nb:
                if p not in seen and BX[0] < p[0] < BX[1] - 1 and 21 <= p[1] <= 72 and BZ[0] < p[2] < BZ[1] - 1 and s.stand(p): seen.add(p); q.append(p)
        return seen
SP = {s_[0]: tuple(s_[1:]) for s_ in STEPS}
def stateof(*keys):
    st = {}
    for k in keys:
        if k in OD: p, f = OD[k]; st.update({q: v for q, v in OPEN.items() if q[0] == p[0] and q[2] == p[2] and q[1] in (p[1], p[1] + 1)})
        elif k == 'trap': st[TRAP_GK] = OPEN[TRAP_GK]; st[LEV_GK] = OPEN[LEV_GK]
        elif k == 'lift': st.update({p: OPEN[p] for p in LIFT_TOP})
        elif k == 'crack': st.update({p: OPEN[p] for p in CRACK})
        elif k == 'drain': st.update({p: OPEN[p] for p in WELLW + LAD_W + GATES['서'] + GATES['남']})
    return st
def reach(a='입구 앞(바깥)', *keys, lift=False): R = Wk(stateof(*keys), lift).walk(SP[a]); return sorted(n for n, p in SP.items() if p in R)
WK = {}
WK['처음(모두 닫힘, 바닥 그대로)'] = reach()
WK['예배실 바닥 꺼짐'] = reach('입구 앞(바깥)', 'crack')
WK['+ 덧문(종)'] = reach('입구 앞(바깥)', 'gate')
WK['+ 물 빠짐'] = reach('입구 앞(바깥)', 'crack', 'drain')
WK['+ 물 빠짐 + 묘실 문'] = reach('입구 앞(바깥)', 'crack', 'drain', 'fin')
WK['+ 모두'] = reach('입구 앞(바깥)', 'crack', 'drain', 'fin', 'sl', 'gate', 'trap', 'al', 'rg', 'lift', lift=True)
WK['묘지기 방 → 납골당(다락문 닫힘, 빈 목록)'] = [n for n in reach('묘지기 방') if n in ('납골당', '사제 숙소')]
WK['승강기 곁방 → 묘실(덮개 닫힘, 빈 목록)'] = [n for n in reach('승강기 곁방') if n == '왕의 묘실']
WK['우물 둘레 → 물 밖 길(철문 닫힘, 빈 목록)'] = [n for n in reach('우물 둘레 회랑', 'crack') if n == '물 밖 길']
OUT = '입구 앞(바깥)'
WK['나가기: 사제 숙소 → 바깥(다락문 레버)'] = OUT in reach('사제 숙소', 'trap')
WK['나가기: 사제 숙소 → 바깥(다락문 없이, 거짓이어야)'] = OUT in reach('사제 숙소')
WK['나가기: 우물 바닥 → 바깥(물 빠짐+다락문)'] = OUT in reach('우물 바닥', 'drain', 'trap')
WK['나가기: 제단 방 → 바깥'] = OUT in reach('제단 방', 'drain', 'trap')
WK['나가기: 묘실 → 바깥(승강기)'] = OUT in reach('왕의 묘실', 'lift', lift=True)
WK['나가기: 묘실 → 바깥(문으로 돌아)'] = OUT in reach('왕의 묘실', 'fin', 'trap')
WK['나가기: 수문 곁방 → 회랑(곁방·회랑 철문)'] = '우물 둘레 회랑' in reach('수문 곁방', 'al', 'rg')
WK['나가기: 수문 곁방 → 회랑(물길로 되돌아)'] = '우물 둘레 회랑' in reach('수문 곁방', 'crack')
WK['나가기: 우물에 뛰어든 뒤 → 회랑(사다리)'] = '우물 둘레 회랑' in reach('다리 가운데', 'gate')
WK['나가기: 순장 회랑 → 바깥'] = OUT in reach('순장 회랑', 'trap')
WK['나가기: 종지기 탑 → 바깥'] = OUT in reach('종지기 탑')
WK['나가기: 보물방 → 바깥'] = OUT in reach('봉인된 보물방', 'sl')
chk['동선'] = WK
fixes = []
seen = set()
for k, s in sorted(D.items()):
    seen.add(k); n0 = now(*k)
    if n0.replace('minecraft:', '') != s: fixes.append(dict(x=k[0], y=k[1], z=k[2], 전=n0, 후='minecraft:' + s, 무엇=WHY.get(k, '')))
for k in sorted(OLD - set(D) - ALT):                                             # 옛 던전 칸 중 새 설계가 안 덮는 곳 → 땅으로
    n0 = now(*k); n1 = KEYS[NN[k[1] + 64, k[2] - Z0, k[0] - X0]]
    if n0 != n1: fixes.append(dict(x=k[0], y=k[1], z=k[2], 전=n0, 후=n1, 무엇='옛 던전 → 땅'))
chk['바뀌는 칸'] = len(fixes); chk['그중 옛 던전 → 땅'] = sum(f['무엇'] == '옛 던전 → 땅' for f in fixes); chk['리전'] = sorted({f"r.{f['x'] >> 9}.{f['z'] >> 9}.mca" for f in fixes}); chk['청크'] = len({(f['x'] >> 4, f['z'] >> 4) for f in fixes}); chk['범위'] = [[min(f[a] for f in fixes), max(f[a] for f in fixes)] for a in 'xyz']
chk['새 설계 범위(땅 되돌림 빼고)'] = [[min(k[i] for k in D), max(k[i] for k in D)] for i in range(3)]
chk['바뀌는 칸의 지금 블록'] = collections.Counter(bare(f['전']) for f in fixes).most_common(12)
SOFT = ('air', 'grass', 'fern', 'snow', 'leaf_litter', 'flower', 'bush', 'dry_grass', 'tulip', 'poppy', 'dandelion', 'vine', 'moss_carpet')
SY = {(f['x'], f['y'], f['z']): bare(f['후']) for f in fixes if f['y'] >= 64 and isent((f['x'], f['y'], f['z'])) and f['무엇'] != '옛 던전 → 땅' and any(k_ in bare(f['전']) for k_ in SOFT) and bare(f['후']) not in ('air', 'cave_air', 'water', 'light')}
import re as _re
def fam(n):
    n = _re.sub(r'^(mossy_|cracked_|chiseled_|polished_|smooth_|cut_|weathered_|oxidized_|exposed_|waxed_|infested_)+', '', n)
    n = _re.sub(r'_(slab|stairs|wall)$', '', n); return {'cobblestone': 'stone', 'stone_bricks': 'stone', 'cobbled_deepslate': 'deepslate', 'deepslate_bricks': 'deepslate', 'deepslate_tiles': 'deepslate', 'copper': 'cut_copper'}.get(n, n)
mir = lambda p: (2 * MX - p[0], p[1], p[2])
chk['입구 대칭(거울 x=3642, 입구대칭.py 꼴)'] = dict(칸=len(SY), 블록같음=round(sum(SY.get(mir(p)) == n for p, n in SY.items()) / max(1, len(SY)), 3), 모양=round(sum(mir(p) in SY for p in SY) / max(1, len(SY)), 3),
    무리=round(sum(fam(SY.get(mir(p), '-')) == fam(n) for p, n in SY.items()) / max(1, len(SY)), 3), 어긋남=[(p, n, SY.get(mir(p))) for p, n in SY.items() if SY.get(mir(p)) != n][:10])
chk['입구 자리 땅이 Y64 가 아닌 열(지은 칸 밑)'] = sorted({(k[0], k[2], G(k[0], k[2])) for k in SY if G(k[0], k[2]) != 64})[:20]
chk['메모'] = NOTES
def JD(n, o, i=None): json.dump(o, open(os.path.join(HERE, n), 'w', encoding='utf8'), ensure_ascii=False, indent=i, default=str)
JD('던전새1_칸.json', dict(칸=fixes, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS, 액자=FRAMES))
JD('던전새1_검사.json', chk, 1)
JD('던전새1_열림.json', {f'{k[0]},{k[1]},{k[2]}': v for k, v in OPEN.items()})
P = lambda p: list(p)
JD('던전새1_장치.json', dict(문={k: dict(p=P(p), f=f, 닫힘=[D[(p[0], p[1] + i, p[2])] for i in (0, 1)], 열림=[OPEN[(p[0], p[1] + i, p[2])] for i in (0, 1)]) for k, (p, f) in OD.items()},
    다락문=dict(p=P(TRAP_GK), 레버=P(LEV_GK), 닫힘=D[TRAP_GK], 레버끔=D[LEV_GK]), 승강기=dict(덮개=[P(p) for p in LIFT_TOP], 닫힘=D[LIFT_TOP[0]], 열림=OPEN[LIFT_TOP[0]], 레버=P(LEV_LIFT), 레버끔=D[LEV_LIFT], 발판=[P(p) for p in LIFT], 내림=P(LIFT_LAND)),
    예배실=dict(바닥=[P(p) for p in CRACK]), 우물=dict(가운데=P(WC), 물=[P(p) for p in WELLW], 사다리=[P(p) for p in LAD_W], 수문={k: [P(p) for p in v] for k, v in GATES.items()}, 수문블록='waxed_oxidized_copper'),
    수문레버=P(LEV_FL), 레버={'곁방': [P(LEV_AL), D[LEV_AL]], '회랑': [P(LEV_RG), D[LEV_RG]], '수문': [P(LEV_FL), D[LEV_FL]], '승강기': [P(LEV_LIFT), D[LEV_LIFT]], '다락문': [P(LEV_GK), D[LEV_GK]]},
    종=P(BELL), 단추=BUTTONS, 행렬=[o['n'] for o in ORDER], 방={k: v for k, v in ROOMS.items()}, 표식=dict(p=P((WC[0], F3, WC[1])), 블록='gilded_blackstone')), 1)
print(json.dumps({k: v for k, v in chk.items()}, ensure_ascii=False, default=str)[:12000])
