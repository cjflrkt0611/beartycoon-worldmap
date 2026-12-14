r"""16-0 던전 5호 새 개념 '별똥 샘 밑 굴' — 얽힌 지하 맵(가운데 별똥 구덩이를 세 높이 선반이 감음). 판독.npz → 던전새5_칸.json, 던전새5_검사.json, 던전새5_장치.json
층: 1층 바닥 Y62(걷는 63) · 2층 바닥 Y50(걷는 51) · 3층 바닥 Y38(걷는 39). 구덩이 가운데 (2906, 1347), 반지름 12.5.
지금 던전(던전5/던전5_칸.json) 칸은 새 설계가 덮지 않으면 '전'(던전 넣기 전 땅)으로. 칸의 '전' = 지금 정본, '후' = 새 블록.
옛 퍼즐 넷(① 메아리 홀·② 전구·③ 별 책·④ 가락)은 옛 설계(던전5_설계.py)의 배치를 옮겨 쓴다(OFF = 옮긴 만큼).  python -I -X utf8 설계5.py"""
import os, sys, json, hashlib, collections, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
d = np.load(os.path.join(HERE, '판독.npz')); V = d['V']; PRE = d['P']; X0, Z0 = int(d['X0']), int(d['Z0'])
KEYS = json.load(open(os.path.join(HERE, 'names.json'), encoding='utf8')); GG = np.load(os.path.join(HERE, 'G.npy'))
JB = json.load(open(os.path.join(HERE, '..', '..', '던전5', 'jar블록속성.json')))       # 26.2 데이터 생성기(--reports)의 blocks.json
OLD = json.load(open(os.path.join(HERE, '..', '..', '던전5', '던전5_칸.json'), encoding='utf8'))['칸']
OLDK = {(c['x'], c['y'], c['z']) for c in OLD}
def now(x, y, z): return KEYS[V[y + 64, z - Z0, x - X0]].replace('minecraft:', '')          # 지금 정본
def pre(x, y, z): return KEYS[PRE[y + 64, z - Z0, x - X0]].replace('minecraft:', '')        # 옛 던전 넣기 전 땅
def pren(x, y, z): return pre(x, y, z).split('[')[0]
def G(x, z): return int(GG[z - Z0, x - X0])
NATURAL = {'stone', 'andesite', 'dirt', 'gravel', 'grass_block', 'coarse_dirt', 'tuff', 'moss_block', 'diorite', 'granite'}
AIRS = ('air', 'cave_air'); SOFT = {'leaf_litter', 'short_grass', 'fern', 'short_dry_grass', 'tall_dry_grass', 'azure_bluet', 'lily_of_the_valley', 'oxeye_daisy', 'allium', 'pink_tulip'}
D = {}; WHY = {}; NOTES = []; OFF = [0, 0, 0]
F1, F2, F3 = 62, 50, 38
PCX, PCZ, RIN, ROUT = 2906, 1347, 8.5, 12.5
def h(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:6], 16)
def tr(x, y, z): return (x + OFF[0], y + OFF[1], z + OFF[2])
def S(x, y, z, st, why=''):
    p = tr(x, y, z); D[p] = st
    if why: WHY[p] = why
def SW(p, st, why=''): D[tuple(p)] = st; WHY[tuple(p)] = why
def wall(x, y, z, yf):
    if y <= yf + 1: return 'deepslate_tiles'
    if h('a', x, y, z) % 41 == 0: return 'amethyst_block'
    return 'polished_tuff' if h(x // 3, y // 2, z // 3) % 6 == 0 else 'tuff_bricks'
def shell(x0, x1, y0, y1, z0, z1, why='벽', yf=None):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or y in (y0, y1) or z in (z0, z1):
                    p = tr(x, y, z)
                    if p not in D and pren(*p) in NATURAL and p[1] < G(p[0], p[2]) - 1:
                        D[p] = 'deepslate_tiles' if y == y1 else wall(x, y, z, y0 if yf is None else yf); WHY[p] = why
def hollow(x0, x1, y0, y1, z0, z1, why='방'):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1): S(x, y, z, 'cave_air', why)
def room(x0, x1, z0, z1, yf, h_, why, floor=None):
    shell(x0 - 1, x1 + 1, yf, yf + h_ + 1, z0 - 1, z1 + 1, why + ' 벽')
    hollow(x0, x1, yf + 1, yf + h_, z0, z1, why)
    if floor:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): S(x, yf, z, floor(x, z, x0, x1, z0, z1), why + ' 바닥')
def band(b, f): return lambda x, z, x0, x1, z0, z1: b if x in (x0, x1) or z in (z0, z1) else f
FL1 = band('orange_terracotta', 'deepslate_tiles'); FL2 = band('purple_terracotta', 'deepslate_tiles'); FL3 = band('amethyst_block', 'polished_deepslate')
LANT = 'lantern[hanging=true,waterlogged=false]'; SIGN = 'dark_oak_wall_sign'; GLOW = 'ochre_froglight[axis=y]'; STAR = 'pearlescent_froglight[axis=y]'
CHESTS = []; SIGNS = []; STEPS = []; DOORS = []; BTN = {}; LAMP = {}; TRAPS = {}
def sign(x, y, z, facing, lines):
    st = f'{SIGN}[facing={facing},waterlogged=false]'; S(x, y, z, st, '표지'); p = tr(x, y, z); SIGNS.append(dict(x=p[0], y=p[1], z=p[2], 상태=st, 글=lines))
def lamp(x, y, z, why='등'): S(x, y, z, LANT, why)
def button(k, x, y, z, facing, why): BTN[k] = tr(x, y, z); S(x, y, z, f'stone_button[face=wall,facing={facing},powered=false]', why)
def BULB(on=False): return f'waxed_copper_bulb[lit={str(bool(on)).lower()},powered=false]'
def bulb(k, x, y, z, why, on=False): LAMP[k] = tr(x, y, z); S(x, y, z, BULB(on), why)
def door(n, x, y, z, facing, inner, inf, top=None):    # 철문 + 안쪽 단추. top = 문 위 표시 전구 이름(없으면 윗돌)
    for yy, hf in ((y, 'lower'), (y + 1, 'upper')): S(x, yy, z, f'iron_door[facing={facing},half={hf},hinge=left,open=false,powered=false]', f'문{n}')
    S(x, y - 1, z, 'polished_deepslate', f'문{n} 문턱')
    if top: bulb(top, x, y + 2, z, f'문{n} 위 표시 전구')
    else: S(x, y + 2, z, 'polished_deepslate', f'문{n} 윗돌')
    S(*inner, f'stone_button[face=wall,facing={inf},powered=false]', f'문{n} 안쪽 단추'); p = tr(x, y, z)
    DOORS.append(dict(번호=n, x=p[0], y=p[1], z=p[2], facing=facing, 안단추=tr(*inner), 안단추향=inf))
def stair(x, y, z, facing, why): S(x, y, z, f'deepslate_tile_stairs[facing={facing},half=bottom,shape=straight,waterlogged=false]', why)
def step(name, x, y, z): STEPS.append((name,) + tr(x, y, z))
def hatch(k, top, lad_face, lever, why):                # 지름길: 사다리 굴(Y39–61) + 맨 위 철 다락문(위층 바닥) + 그 옆 천장 레버(밑에서만 닿음)
    x, yt, z = top
    for y in range(F3 + 1, yt): S(x, y, z, f'ladder[facing={lad_face},waterlogged=false]', why + ' 사다리')
    S(x, yt, z, 'iron_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]', why + ' 철 다락문(밑에서만 열림)')
    lx, ly, lz = lever; S(lx, ly, lz, 'lever[face=ceiling,facing=north,powered=false]', why + ' 레버'); S(lx, ly + 1, lz, 'polished_deepslate', why + ' 레버 윗돌(다락문에 힘)')
    S(lx, ly - 1, lz, 'deepslate_tiles', why + ' 레버 밑 막이')
    for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        q = (lx + a, ly, lz + b)
        if q != (x, ly, z): S(*q, 'deepslate_tiles', why + ' 레버 칸 벽')
    TRAPS[k] = dict(다락문=tr(*top), 레버=tr(*lever), 사다리밑=tr(x, F3 + 1, z))
INSIDE = ['문이 닫혀 있으면', '문 옆 단추를', '눌러라', '(잠깐 열린다)']
def r_(x, z): return math.hypot(x - PCX, z - PCZ)
# ======================= 지상 입구(옛 5호와 같은 별똥 바위. 일부러 울퉁불퉁) =======================
EX = (2910, 2911, 2912); ENT = (2903, 2920, 1294, 1311)
MX, MZ = 2911.3, 1303.2; ROCK = {}
for x in range(2903, 2921):
    for z in range(1300, 1311):
        q = ((x - MX) / 7.2) ** 2 + ((z - MZ) / (6.6 if z > MZ else 5.2)) ** 2
        if q >= 1: continue
        t = 84.2 + 7.2 * (1 - q) ** 0.55 + (h('r', x // 2, z // 2) % 3 - 1) * 0.7
        if z == 1300: t = min(t, 90.4 if 2909 <= x <= 2913 else 88.4)
        t = int(round(t))
        if t <= G(x, z): continue
        ROCK[(x, z)] = t
        for y in range(G(x, z) + 1, t + 1):
            if pren(x, y, z) not in set(AIRS) | SOFT: NOTES.append(f'바위 자리에 다른 것 {(x, y, z, pren(x, y, z))}'); break
            k = h('m', x // 2, y // 2, z // 2) % 10
            S(x, y, z, 'smooth_basalt' if k < 3 else ('cobbled_deepslate' if k < 5 else 'tuff'), '별똥 바위')
        if h('am', x, z) % 9 == 0: S(x, t, z, 'amethyst_block', '별똥 바위 자수정')
        elif z >= 1305 and h('mo', x // 2, z // 2) % 3: S(x, t, z, 'moss_block', '별똥 바위 이끼')
        if pren(x, G(x, z), z) == 'grass_block': S(x, G(x, z), z, 'dirt', '바위 밑 흙')
for (x, z, n) in ((2914, 1303, 4), (2913, 1304, 2), (2908, 1302, 2)):
    t = ROCK[(x, z)]
    for i in range(1, n + 1): S(x, t + i, z, 'calcite' if i == 1 else 'amethyst_block', '별 조각')
    S(x, t + n + 1, z, 'amethyst_cluster[facing=up,waterlogged=false]', '별 조각 끝')
for x in EX:
    for z in (1299, 1300): S(x, 85, z, 'polished_deepslate', '입구 문턱')
    for y in (86, 87, 88): S(x, y, 1300, 'air', '입구 구멍')
    S(x, 86, 1299, 'air', '입구 앞 비움')
for x in (2909, 2913):
    for y in range(min(85, G(x, 1300)), 90): S(x, y, 1300, 'polished_deepslate' if y == 89 else 'deepslate_bricks', '입구 문설주')
for x in EX: S(x, 89, 1300, GLOW if x == 2911 else 'polished_deepslate', '입구 윗돌(가운데 별빛)')
for (x, z) in ((2910, 1298), (2911, 1298), (2911, 1297), (2912, 1297), (2911, 1296), (2912, 1295)):
    if G(x, z) == 85: S(x, 85, z, 'tuff' if h('p', x, z) % 2 else 'polished_tuff', '입구 앞 디딤'); S(x, 86, z, 'air', '입구 앞 낙엽 치움')
for (x, z, y1) in ((2908, 1299, 87), (2907, 1299, 86), (2908, 1298, 86), (2914, 1299, 88)):
    for y in range(G(x, z) + 1, y1 + 1): S(x, y, z, 'smooth_basalt' if h('b', x, z) % 2 else 'tuff', '문 옆 돌')
    if pren(x, G(x, z), z) == 'grass_block': S(x, G(x, z), z, 'dirt', '바위 밑 흙')
sign(2909, 87, 1299, 'north', ['별똥 샘 밑 굴', '별똥 구덩이를', '세 층 선반이', '감아 내려간다'])
step('입구 앞(바깥)', 2911, 86, 1298)
for z in range(1301, 1311):
    T = 85 - (z - 1301)
    for x in EX:
        stair(x, T, z, 'north', '입구 계단 1')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '입구 계단 1 머리')
        S(x, T + 4, z, GLOW if (x == 2911 and z in (1301, 1305, 1309)) else 'deepslate_tiles', '입구 계단 1 천장'); S(x, T - 1, z, 'deepslate_tiles', '입구 계단 1 밑')
    for x in (2909, 2913):
        for y in range(T - 1, T + 5): S(x, y, z, wall(x, y, z, T - 1), '입구 계단 1 벽')
room(2910, 2912, 1311, 1313, 75, 4, '계단참', FL1); lamp(2911, 79, 1312, '계단참 등')
for x in range(2909, 2896, -1):                          # 계단 2: 서쪽으로 13단, Y75 → Y63
    T = 75 - (2909 - x)
    for z in (1311, 1312, 1313):
        stair(x, T, z, 'east', '입구 계단 2')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '입구 계단 2 머리')
    if x in (2906, 2902, 2898): S(x, T + 4, 1312, GLOW, '계단 천장 빛')
    shell(x, x, T - 1, T + 4, 1310, 1314, '입구 계단 2 벽', yf=T)
step('계단참', 2911, 76, 1312)
# ======================= 1층 들머리 =======================
room(2887, 2896, 1308, 1316, F1, 5, '들머리', FL1); step('들머리', 2892, 63, 1312)
for (x, z) in ((2889, 1310), (2894, 1310), (2889, 1314), (2894, 1314)): lamp(x, 67, z, '들머리 등')
sign(2892, 64, 1308, 'south', ['시험은 넷', '메아리 · 전구', '별 책 · 가락', '구덩이 둘레에']); sign(2890, 64, 1308, 'south', ['끝은 맨 밑', '별똥 묘실', '두 봉인을 풀면', '증표가 있다'])
sign(2887, 64, 1315, 'east', ['← 서쪽: 수정 틈', '(아래로 미끄러짐)', '↓ 남쪽:', '메아리 홀'])
# ======================= 1층 ① 메아리 홀(옛 배치 그대로, 2칸 내림) =======================
OFF[:] = [0, -2, 0]; F1o = 64                            # 옛 좌표(F1=64)를 그대로 쓰고 2칸 내림
HX0, HZ0 = 2890, 1319
room(2887, 2911, 1319, 1331, F1o, 6, '메아리 홀', lambda *a: 'deepslate_tiles')
hollow(2887, 2889, 65, 68, 1317, 1318, '들머리→홀 통로')
for x in (2887, 2888, 2889):
    for z in (1317, 1318): S(x, F1o, z, 'orange_terracotta' if x != 2888 else 'deepslate_tiles', '들머리→홀 통로 바닥'); S(x, 69, z, 'deepslate_tiles', '통로 천장')
MAP = ['KKKKKKKKKWSKKKKKKKKK', 'KKWWKKKKSSSSKKKKKKKK', 'KKWWKKKSSKKSSKKKKKKK', 'KKKKKKKSKKKKSSKKWWKK', 'KKKKWWKSKKKKKSKKWWKK', 'WWKKWWSSKKKKKSSKKKKK', 'WWKKKKKKKKKKKKSWKKKK',
       'WWKKWWSSKKKKKSSKKKKK', 'KKKKWWKSKKKKKSKKWWKK', 'KKKKKKKSKKKKSSKKWWKK', 'KKWWKKKSSKKSSKKKKKKK', 'KKWWKKKKSSSSKKKKKKKK', 'KKKKKKKKKSWKKKKKKKKK']
FLK = {'K': 'sculk', 'S': 'polished_tuff', 'W': 'white_wool'}; CELLF = {}
for r, row in enumerate(MAP):
    for c, k in enumerate(row): CELLF[(HX0 + c, HZ0 + r)] = k; S(HX0 + c, F1o, HZ0 + r, FLK[k], {'K': '①스컬크(늘 들킴)', 'S': '①돌(웅크려야 조용)', 'W': '①양털(걸어도 조용)'}[k])
for x in (2887, 2888, 2889, 2910, 2911):
    for z in range(1319, 1332): S(x, F1o, z, 'orange_terracotta' if x in (2889, 2910) else 'deepslate_tiles', '①안전한 바닥')
SENS = [tr(HX0 + c, 65, HZ0 + r) for c, r in ((10, 6), (9, 4), (9, 8), (2, 6), (18, 1), (18, 11), (5, 1), (5, 11))]
for p in SENS: SW(p, 'sculk_sensor[power=0,sculk_sensor_phase=inactive,waterlogged=false]', '①스컬크 감지체(꾸밈)')
for z in (1318, 1332):
    for x in range(2890, 2910):
        for y in (65, 66, 67):
            if h('sk', x // 2, y, z) % 4 == 0: S(x, y, z, 'sculk', '홀 벽 스컬크 결')
for x in (2898, 2899, 2900, 2901):
    for y in (65, 66, 67, 68):
        for z in (1318, 1332): S(x, y, z, 'amethyst_block' if x in (2898, 2901) or y in (65, 68) else 'polished_deepslate', '①단추 둘레 자수정')
button('e1', 2899, 66, 1319, 'south', '①북쪽 단추'); button('e2', 2900, 66, 1331, 'north', '①남쪽 단추')
bulb('e1', 2912, 68, 1322, '①북쪽 단추 등'); bulb('e2', 2912, 68, 1328, '①남쪽 단추 등')
sign(2911, 67, 1322, 'west', ['북쪽 단추', '(왼쪽 벽)', '누르면 위 등이', '켜진다']); sign(2911, 67, 1328, 'west', ['남쪽 단추', '(오른쪽 벽)', '누르면 위 등이', '켜진다'])
sign(2887, 67, 1321, 'east', ['흰 양털', '걸어도 뛰어도', '조용하다', '']); sign(2887, 67, 1323, 'east', ['회색 돌', '웅크려야(Shift)', '조용하다', '']); sign(2887, 67, 1325, 'east', ['검푸른 스컬크', '밟으면 늘', '들킨다', '뛰어넘어라'])
sign(2887, 67, 1327, 'east', ['양쪽 벽 가운데', '단추 둘을 눌러', '등 둘을 켜면', '두 문이 열린다']); sign(2887, 67, 1329, 'east', ['들키면 종이 울고', '여기로 돌아온다', '켠 등도 꺼진다', '(다치지 않음)'])
for (z, b) in ((1321, 'white_wool'), (1323, 'polished_tuff'), (1325, 'sculk')): S(2886, 66, z, b, '①바닥 보기(표지 밑)')
for x in (2888, 2893, 2898, 2903, 2908):
    for z in (1321, 1325, 1329): lamp(x, 70, z, '홀 등')
step('①홀 들머리', 2888, 65, 1325); step('①북쪽 단추 앞', 2899, 65, 1320); step('①남쪽 단추 앞', 2900, 65, 1330); step('①홀 동쪽 끝', 2911, 65, 1325)
BACK = (2888.5, 63, 1325.5)
hollow(2912, 2912, 65, 67, 1324, 1326, '홀 동쪽 트임(→ 전구 방)'); [S(2912, F1o, z, 'orange_terracotta', '홀 동쪽 트임 바닥') for z in (1324, 1325, 1326)]
sign(2911, 67, 1323, 'west', ['→ 동쪽', '전구 방', '(위층 시험 둘째)', '']); sign(2910, 67, 1331, 'north', ['↓ 남쪽 문', '구덩이 윗테', '두 등이 켜지면', '열린다'])
# 문1: 홀 남벽 동쪽 끝 → 구덩이 윗테(①이 열고, 윗테 쪽에서는 안쪽 단추)
room(2910, 2912, 1333, 1335, F1o, 3, '윗테 통로', FL1); lamp(2911, 67, 1334, '윗테 통로 등')
door(1, 2911, 65, 1332, 'north', (2910, 66, 1333), 'south'); sign(2912, 66, 1333, 'south', INSIDE)
# ======================= 1층 ② 구리 전구 방(옛 배치, 2칸 내림) =======================
room(2915, 2928, 1318, 1330, F1o, 7, '전구 방', FL1)
room(2913, 2914, 1324, 1326, F1o, 3, '홀→② 통로', FL1); lamp(2914, 67, 1325, '통로 등')
BX, BY = (2918, 2920, 2922), (70, 68, 66)
for x in range(2917, 2924):
    for y in range(65, 72): S(x, y, 1317, 'waxed_cut_copper' if x in (2917, 2923) or y in (65, 71) else 'polished_deepslate', '②전구판 바탕')
PRESS = (0, 2, 4, 5, 7)
def nb(i): r, c = divmod(i, 3); return [i] + [(r + a) * 3 + c + b for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= r + a < 3 and 0 <= c + b < 3]
INIT = [1] * 9
for p in PRESS:
    for q in nb(p): INIT[q] ^= 1
for i in range(9): r, c = divmod(i, 3); bulb(f'b{i}', BX[c], BY[r], 1317, f'②전구 {i + 1}', INIT[i])
for x in range(2924, 2929):
    for y in range(65, 70): S(x, y, 1317, 'waxed_cut_copper' if x in (2924, 2928) or y in (65, 69) else 'polished_deepslate', '②단추판 바탕')
for i in range(9): r, c = divmod(i, 3); button(f'b{i}', 2925 + c, 68 - r, 1318, 'south', f'②단추 {i + 1}')
S(2929, 66, 1320, 'waxed_cut_copper', '②처음 모양 단추 바탕'); button('br', 2928, 66, 1320, 'west', '②처음 모양으로 단추')
sign(2928, 67, 1320, 'west', ['꼬였으면', '아래 단추', '= 처음 모양으로', '']); sign(2917, 67, 1318, 'south', ['전구 아홉을', '모두 켜면', '아래층 별 서고', '문이 열린다'])
sign(2924, 68, 1318, 'south', ['단추 아홉은', '왼쪽 전구판과', '같은 자리', '']); sign(2924, 67, 1318, 'south', ['누르면 그 전구와', '위·아래·양옆이', '함께 뒤집힌다', '(켜짐 ↔ 꺼짐)'])
for (x, z) in ((2917, 1321), (2922, 1321), (2926, 1322), (2917, 1327), (2922, 1327), (2926, 1327)): lamp(x, 71, z, '전구 방 등')
for (x0, z0) in ((2915, 1318), (2928, 1330)):
    for y in range(65, 72): S(x0, y, z0, 'polished_deepslate' if y in (65, 71) else 'amethyst_block' if y == 68 else 'tuff_bricks', '전구 방 기둥')
step('②단추판 앞', 2925, 65, 1320)
# ② 남쪽: 사다리로 2층 동쪽 선반 방(오감)
room(2925, 2927, 1332, 1334, F1o, 3, '전구 방 남쪽 사다리 칸', FL1); hollow(2926, 2926, 65, 67, 1331, 1331, '전구 방 남쪽 트임'); S(2926, F1o, 1331, 'orange_terracotta', '트임 바닥'); lamp(2925, 67, 1333, '사다리 칸 등')
sign(2927, 66, 1332, 'south', ['↓ 사다리', '동쪽 선반 방', '(아래층)', ''])
OFF[:] = [0, 0, 0]
room(2925, 2927, 1335, 1339, F2, 4, '동쪽 사다리 밑 통로', FL2); hollow(2926, 2926, F2 + 1, F2 + 3, 1334, 1334, '사다리 밑'); S(2926, F2, 1334, 'purple_terracotta', '사다리 밑 바닥')
for y in range(F2 + 1, F1 + 1): S(2926, y, 1334, 'ladder[facing=south,waterlogged=false]', '② → 동쪽 선반 사다리')
S(2926, F1, 1333, 'deepslate_tiles', '사다리 받침'); lamp(2926, F2 + 4, 1337, '사다리 밑 등')
# 굴뚝 지름길 꼭대기(전구 방 남서 구석): 3층 메아리 밑굴에서 올라와 천장 레버로 엶
hatch('굴뚝', (2916, F1, 1329), 'north', (2917, F1 - 1, 1329), '굴뚝')
sign(2915, 64, 1328, 'east', ['바닥 철문 =', '아래 굴로 가는', '굴뚝(밑에서만', '열린다)']) if False else None
# ======================= 1층 서쪽 수정 틈(→ 떨어져 2층 서쪽 선반 방) =======================
room(2868, 2882, 1317, 1332, F1, 5, '수정 틈', FL1)
hollow(2883, 2886, F1 + 1, F1 + 3, 1317, 1318, '들머리 통로 → 수정 틈'); [S(x, F1, z, 'orange_terracotta', '통로 바닥') for x in range(2883, 2887) for z in (1317, 1318)]
for x in range(2868, 2883):                              # 틈 둘레 자수정·방해석 결
    for z in (1316, 1333):
        for y in range(F1 + 1, F1 + 6):
            if (x, y, z) not in D and h('cr', x, y // 2, z) % 3 == 0: S(x, y, z, 'amethyst_block' if h('c2', x, y, z) % 2 else 'calcite', '수정 틈 벽 결')
for (x, z) in ((2871, 1320), (2876, 1320), (2881, 1320), (2871, 1326), (2876, 1325), (2871, 1331), (2881, 1328)): lamp(x, F1 + 5, z, '수정 틈 등')
for (x, z) in ((2869, 1318), (2869, 1323), (2869, 1329), (2880, 1323)): S(x, F1 + 1, z, 'amethyst_cluster[facing=up,waterlogged=false]', '수정 틈 자수정')
room(2878, 2880, 1333, 1339, F1, 4, '수정 틈 미끄럼 길', FL1)
for x in (2878, 2879, 2880):
    for z in (1338, 1339):
        for y in range(F2 + 7, F1 + 1): S(x, y, z, 'cave_air', '수정 틈 떨어지는 구멍')
lamp(2879, F1 + 4, 1335, '미끄럼 길 등')
sign(2880, F1 + 2, 1335, 'west', ['여기서 떨어지면', '아래층 서쪽 선반', '물에 내려앉는다', '(되돌아 못 옴)'])
sign(2879, F1 + 2, 1332, 'south', ['↓ 수정 틈', '아래층으로', '미끄러지는 곳', '']) if False else None
step('수정 틈', 2874, 63, 1322)
hatch('숨은길', (2874, F1, 1328), 'south', (2875, F1 - 1, 1328), '숨은 길')
# ======================= 2층 서쪽 선반 방 =======================
room(2876, 2892, 1338, 1350, F2, 6, '서쪽 선반 방', FL2)
for x in (2878, 2879, 2880):
    for z in (1338, 1339): S(x, F2, z, 'water[level=0]', '떨어지는 곳 물(샘)'); S(x, F2 - 1, z, 'calcite', '물 바닥')
for x in (2877, 2881):
    for z in (1337, 1338, 1339, 1340): S(x, F2, z, 'amethyst_block', '물 둘레')
for z in (1337, 1340):
    for x in (2878, 2879, 2880): S(x, F2, z, 'amethyst_block', '물 둘레')
for (x, z) in ((2884, 1341), (2889, 1341), (2884, 1347), (2889, 1347), (2879, 1346), (2876, 1341)): lamp(x, F2 + 6, z, '서쪽 선반 방 등')
step('서쪽 선반 방(떨어진 곳)', 2882, 51, 1342)
hollow(2893, 2893, F2 + 1, F2 + 3, 1345, 1349, '서쪽 선반 방 → 선반 트임'); [S(2893, F2, z, 'purple_terracotta', '트임 바닥') for z in range(1345, 1350)]
sign(2892, F2 + 3, 1344, 'west', ['→ 동쪽: 서쪽 선반', '자수정 다리로', '구덩이를 건넌다', '']) if False else None
# ======================= 가운데 별똥 구덩이(세 높이) =======================
def CEIL(r): return 68 + int(round(3 * max(0, 1 - (r / ROUT) ** 2)))
def arcW(x, z): return x < PCX and abs(z - PCZ) <= 0.95 * (PCX - x)
def arcE(x, z): return x > PCX and abs(z - PCZ) <= 0.95 * (x - PCX)
PIT = []
for x in range(PCX - 14, PCX + 15):
    for z in range(PCZ - 14, PCZ + 15):
        r = r_(x, z)
        if r <= ROUT:
            PIT.append((x, z))
            for y in range(F3 + 1, CEIL(r)): S(x, y, z, 'cave_air', '별똥 구덩이')
            k = h('dome', x // 2, z // 2) % 9
            S(x, CEIL(r), z, STAR if (h('st', x, z) % 11 == 0 and r < 11) else ('smooth_basalt' if k < 6 else 'calcite'), '구덩이 둥근 천장(별빛)')
        elif r <= ROUT + 1.2:
            for y in range(F3, CEIL(ROUT) + 2):
                p = (x, y, z)
                if p in D or pren(*p) not in NATURAL: continue
                band_ = (y - F3) % 12
                S(x, y, z, 'calcite' if band_ in (5, 6) else ('amethyst_block' if h('gw', x, y, z) % 13 == 0 else ('smooth_basalt' if h('gb', x // 2, y // 3, z // 2) % 4 else 'tuff')), '구덩이 벽(별똥 껍질)')
PITS = set(PIT)
# 3층 별똥 심장: 바닥 + 가운데 샘(다리 구멍 밑)
POOL = [(PCX + a, PCZ + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
for (x, z) in PIT:
    r = r_(x, z)
    if (x, z) in POOL: S(x, F3, z, 'water[level=0]', '별똥 샘(떨어지는 곳)'); S(x, F3 - 1, z, 'calcite', '샘 바닥'); continue
    S(x, F3, z, 'blackstone' if r < 3.2 else ('smooth_basalt' if r < 5.5 + (h('cs', x, z) % 3) * 0.5 else ('polished_deepslate' if r < ROUT - 0.6 else 'amethyst_block')), '별똥 심장 바닥')
for (x, z) in PIT:
    if 1.5 < r_(x, z) < 2.3: S(x, F3 + 1, z, 'amethyst_block' if h('ri', x, z) % 3 else 'calcite', '샘 둘레 별 조각') if h('ri2', x, z) % 3 == 0 else None
for (dx, dz, n) in ((-5, -4, 3), (5, -4, 2), (-4, 5, 2), (6, 4, 3)):     # 심장 둘레 별 조각 기둥
    for i in range(1, n + 1): S(PCX + dx, F3 + i, PCZ + dz, GLOW if i == n else ('amethyst_block' if i % 2 else 'calcite'), '별 조각 기둥')
    S(PCX + dx, F3 + n + 1, PCZ + dz, 'amethyst_cluster[facing=up,waterlogged=false]', '별 조각 끝')
# 2층: 서·동 선반 + 자수정 다리(가운데 둥근 자리, 구멍) + 북쪽 갈래(밧줄 사다리로 윗테)
FLOOR2 = set()
for (x, z) in PIT:
    r = r_(x, z)
    if r > RIN and (arcW(x, z) or arcE(x, z)): FLOOR2.add((x, z))
    if PCZ - 2 <= z <= PCZ + 2: FLOOR2.add((x, z))
    if r <= 4.3: FLOOR2.add((x, z))
    if PCX - 2 <= x <= PCX + 2 and z < PCZ: FLOOR2.add((x, z))
HOLE = set(POOL)
FLOOR2 -= HOLE
ROPE = (PCX, PCZ - 12)                                    # (2906, 1335) 북쪽 벽에 붙은 밧줄 사다리
for (x, z) in FLOOR2:
    r = r_(x, z)
    S(x, F2, z, 'amethyst_block' if (r <= 4.3 and r > 3.2) else ('purple_terracotta' if r > RIN else 'calcite' if (x + z) % 7 == 0 else 'polished_deepslate'), '2층 선반·다리')
FLOOR1 = {(x, z) for (x, z) in PIT if r_(x, z) > RIN}
for (x, z) in FLOOR1: S(x, F1, z, 'orange_terracotta' if r_(x, z) > ROUT - 0.7 else 'deepslate_tiles', '1층 윗테 바닥')
for y in range(F2 + 1, F1 + 1): S(ROPE[0], y, ROPE[1], 'ladder[facing=south,waterlogged=false]', '밧줄 사다리(다리 ↔ 윗테)')
def rail_cells(FL, exempt):
    out = []
    for (x, z) in FL:
        if (x, z) in exempt: continue
        for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, z + b)
            if q in PITS and q not in FL and q != ROPE and q not in HOLE: out.append((x, z)); break
    return out
NEARHOLE = {(PCX + a, PCZ + b) for a in range(-2, 3) for b in range(-2, 3)} - HOLE
R2 = rail_cells(FLOOR2, NEARHOLE); R1 = rail_cells(FLOOR1, set())
RAIL = {}
for (x, z) in R2: RAIL[(x, F2 + 1, z)] = 1
for (x, z) in R1: RAIL[(x, F1 + 1, z)] = 1
# 다리 구멍 둘레는 한 칸 낮은 턱(자수정 반블록 대신 비움): 구멍 옆 2칸은 난간 없음 = 일부러 뛰어드는 곳
lamp_pit = [(PCX - 10, F1 + 4, PCZ), (PCX + 10, F1 + 4, PCZ), (PCX, F1 + 4, PCZ + 10), (PCX - 7, F1 + 4, PCZ - 7), (PCX + 7, F1 + 4, PCZ - 7), (PCX - 7, F1 + 4, PCZ + 7), (PCX + 7, F1 + 4, PCZ + 7)]
# 빛: 선반·다리·심장 바닥에 박힌 별빛, 윗테는 둥근 천장 별 + 벽 등
for (x, z) in FLOOR2:
    r = r_(x, z)
    if r > RIN + 1 and h('l2', x, z) % 9 == 0: S(x, F2, z, GLOW, '선반 바닥 별빛')
for (x, z) in FLOOR2:
    if r_(x, z) <= RIN and (x + 2 * z) % 5 == 0 and (x, z) not in NEARHOLE: S(x, F2, z, GLOW, '다리 바닥 별빛')
for (x, z) in PIT:
    r = r_(x, z)
    if (x, z) not in POOL and 3.5 < r < ROUT - 1 and h('l3', x, z) % 10 == 0: S(x, F3, z, GLOW, '심장 바닥 별빛')
for (x, z) in FLOOR1:
    if r_(x, z) > ROUT - 1 and h('l1', x, z) % 6 == 0: S(x, F1, z, GLOW, '윗테 바닥 별빛')
for (x, y, z) in lamp_pit: pass
step('자수정 다리 가운데', PCX + 3, F2 + 1, PCZ); step('서쪽 선반', PCX - 10, F2 + 1, PCZ); step('동쪽 선반', PCX + 10, F2 + 1, PCZ); step('밧줄 사다리 밑', ROPE[0], F2 + 1, ROPE[1] + 1)
step('구덩이 윗테 북', ROPE[0], F1 + 1, ROPE[1] + 1); step('구덩이 윗테 남', PCX, F1 + 1, PCZ + 11); step('별똥 심장', PCX + 3, F3 + 1, PCZ + 3)
# 윗테 ↔ 별빛 사다리(묘실에서 올라옴) 칸
room(2910, 2912, 1359, 1361, F1, 3, '윗테 남동 사다리 칸', FL1); lamp(2912, F1 + 3, 1360, '사다리 칸 등')
for (x, z) in ((2910, 1358), (2911, 1358), (2912, 1358)):
    if (x, z) not in PITS: S(x, F1, z, 'orange_terracotta', '윗테 → 사다리 칸 바닥')
    for y in range(F1 + 1, F1 + 4): S(x, y, z, 'cave_air', '윗테 → 사다리 칸')
hatch('별빛', (2911, F1, 1361), 'west', (2910, F1 - 1, 1361), '별빛 사다리')
for y in range(F3 + 1, F1): S(2912, y, 1361, 'deepslate_tiles', '별빛 사다리 받침')
# 서·동 선반 방과 선반 사이 트임, 동쪽 선반 방
room(2920, 2932, 1340, 1350, F2, 6, '동쪽 선반 방', FL2)
hollow(2919, 2919, F2 + 1, F2 + 3, 1345, 1349, '동쪽 선반 방 → 선반 트임'); [S(2919, F2, z, 'purple_terracotta', '트임 바닥') for z in range(1345, 1350)]
for (x, z) in ((2923, 1342), (2929, 1342), (2923, 1348), (2929, 1348)): lamp(x, F2 + 6, z, '동쪽 선반 방 등')
step('동쪽 선반 방', 2926, 51, 1345)
# ======================= 2층 남서 ④ 가락 방(옛 배치, 옮김) — 문2(①이 엶) =======================
OFF[:] = [-10, -4, 36]
room(2886, 2895, 1318, 1333, 54, 7, '가락 방', FL2)
room(2896, 2898, 1329, 1331, 54, 3, '가락 방 통로', FL2); lamp(2897, 57, 1330, '통로 등')
SCORE = (3, 1, 4, 2, 5, 3, 1)
for z in range(1319, 1334):
    for y in range(55, 62): S(2885, y, z, 'deepslate_tiles' if y != 58 else 'polished_deepslate', '④악보 바탕')
SCZ = [1332 - 2 * i for i in range(7)]
for i, z in enumerate(SCZ):
    for lv in range(1, 6): S(2885, 55 + lv, z, GLOW if SCORE[i] == lv else 'black_concrete', f'④악보 {i + 1}째')
    bulb(f'm{i}', 2885, 55, z, f'④{i + 1}째 등')
NOTE = {1: 5, 2: 8, 3: 10, 4: 12, 5: 15}; STN = {}
for lv, (x, z, fc, dx, dz) in {4: (2888, 1334, 'north', 1, 0), 1: (2892, 1334, 'north', 1, 0), 5: (2896, 1326, 'west', 0, -1), 2: (2896, 1321, 'west', 0, -1), 3: (2893, 1317, 'south', 1, 0)}.items():
    n = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0)}[fc]
    for a in (-1, 0, 1, 2):
        for y in range(55, 62): S(x + dx * a, y, z + dz * a, 'waxed_cut_copper' if a in (-1, 2) or y in (55, 61) else 'polished_deepslate', f'④소리 자리 {lv} 바탕')
    S(x, 56, z, 'packed_ice', f'④소리 자리 {lv} 받침(맑은 종소리)'); S(x, 57, z, f'note_block[instrument=chime,note={NOTE[lv]},powered=false]', f'④소리 블록 {lv}'); S(x, 58, z, 'cave_air', f'④소리 블록 {lv} 위 빈칸(비어야 소리남)')
    for q in range(1, 6): S(x + dx, 55 + q, z + dz, GLOW if q == lv else 'black_concrete', f'④소리 자리 {lv} 별 높이')
    button(f'n{lv}', x + n[0], 56, z + n[1], fc, f'④소리 단추 {lv}'); STN[lv] = tr(x, 57, z)
sign(2886, 57, 1333, 'north', ['서쪽 벽 = 악보', '왼쪽부터 차례로', '별의 높이가', '소리의 높이']); sign(2891, 57, 1333, 'north', ['단추 자리 다섯', '별 높이가 다르다', '악보와 같은 높이', '단추를 눌러라'])
sign(2895, 57, 1328, 'west', ['일곱 소리를', '차례로 맞히면', '별똥 묘실의', '가락 봉인이 풀림']); sign(2895, 57, 1332, 'west', ['맞으면 악보 밑', '등이 하나씩 켜짐', '틀리면 다 꺼지고', '처음부터 다시'])
for (x, z) in ((2888, 1320), (2893, 1321), (2888, 1325), (2893, 1326), (2888, 1330), (2893, 1331)): lamp(x, 61, z, '가락 방 등')
step('④가락 방 들머리', 2894, 55, 1330); step('④악보 앞', 2890, 55, 1326)
door(2, 2899, 55, 1330, 'west', (2898, 56, 1329), 'west', top='d2'); sign(2897, 56, 1331, 'north', INSIDE)
OFF[:] = [0, 0, 0]
room(2890, 2892, 1351, 1367, F2, 4, '가락 방 가는 길', FL2)
for z in (1353, 1358, 1363): lamp(2891, F2 + 4, z, '가락 방 가는 길 등')
sign(2890, F2 + 2, 1362, 'east', ['가락 방 문', '위층 메아리 홀', '두 등을 켜면', '열린다']) if False else None
sign(2892, F2 + 2, 1367, 'north', ['← 가락 방', '메아리 홀(위층)', '두 등이 켜지면', '문이 열린다'])
step('가락 방 문 앞', 2891, 51, 1365)
# ======================= 2층 남동 ③ 별 책 서고(옛 배치, 옮김) — 문3(②가 엶) =======================
OFF[:] = [20, -4, 28]
room(2900, 2913, 1328, 1340, 54, 7, '서고', FL2)
PAT = {'orange': ['#...#', '.....', '..#..', '#....', '...#.'], 'purple': ['.#...', '...#.', '#....', '..#..', '....#'], 'cyan': ['..#..', '#...#', '...#.', '.....', '.#...']}
KO = {'orange': '주황', 'purple': '보라', 'cyan': '청록'}
PIC = {'orange': [(2904 + i, 1327) for i in range(7)], 'purple': [(2910 - i, 1341) for i in range(7)], 'cyan': [(2899, 1340 - i) for i in range(7)]}
for k, cols in PIC.items():
    for i, (x, z) in enumerate(cols):
        for y in range(55, 62):
            e = i in (0, 6) or y in (55, 61)
            S(x, y, z, f'{k}_concrete' if e else (GLOW if PAT[k][60 - y][i - 1] == '#' else 'black_concrete'), f'③{KO[k]} 별자리')
LECT0 = {'purple': (2904, 55, 1334), 'cyan': (2907, 55, 1334), 'orange': (2910, 55, 1334)}; LECT = {}
for k, (x, y, z) in LECT0.items():
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1): S(x + dx, 54, z + dz, f'{k}_concrete' if abs(dx) + abs(dz) < 2 else 'deepslate_tiles', f'③{KO[k]} 책받침 둘레')
    S(x, y, z, 'lectern[facing=north,has_book=true,powered=false]', f'③{KO[k]} 독서대'); LECT[k] = tr(x, y, z)
def mirror(p): return [r[::-1] for r in p]
def rot(p): return [''.join(p[4 - c][r] for c in range(5)) for r in range(5)]
def flip(p): return p[::-1]
def move(p, a, b):
    q = [list(r) for r in p]; assert q[a[0]][a[1]] == '#' and q[b[0]][b[1]] == '.'; q[a[0]][a[1]] = '.'; q[b[0]][b[1]] = '#'; return [''.join(r) for r in q]
P_ = PAT
PAGES = {'orange': [mirror(P_['orange']), move(P_['orange'], (4, 3), (4, 2)), flip(P_['orange']), rot(P_['orange']), P_['orange'], move(P_['orange'], (3, 0), (3, 1))],
         'purple': [rot(P_['purple']), P_['purple'], move(P_['purple'], (1, 3), (1, 2)), mirror(P_['purple']), move(P_['purple'], (3, 2), (3, 3)), flip(P_['purple'])],
         'cyan': [flip(P_['cyan']), move(P_['cyan'], (2, 3), (2, 2)), mirror(P_['cyan']), P_['cyan'], move(P_['cyan'], (4, 1), (4, 0)), rot(P_['cyan'])]}
ANS = {}
for k, L in PAGES.items(): assert len({tuple(p) for p in L}) == 6, k; ANS[k] = 1 + L.index(P_[k])
sign(2913, 57, 1332, 'west', ['벽의 별자리 셋', '독서대의 책 셋', '바닥 색과', '테두리 색이 짝']); sign(2913, 57, 1336, 'west', ['책을 넘겨', '벽과 똑같은', '그림이 있는 쪽을', '펴 두어라'])
sign(2913, 57, 1338, 'west', ['셋 다 맞으면', '별똥 묘실의', '별자리 봉인이', '풀린다'])
for (x, z) in ((2902, 1330), (2907, 1330), (2912, 1330), (2902, 1338), (2907, 1338), (2912, 1338), (2902, 1334)): lamp(x, 61, z, '서고 등')
for (x0, z0) in ((2912, 1328), (2913, 1328), (2912, 1340), (2913, 1340), (2900, 1328), (2901, 1328), (2900, 1340), (2901, 1340)):
    for y in (55, 56, 57): S(x0, y, z0, 'bookshelf', '서고 책장')
step('③주황 책 앞', 2910, 55, 1333); step('③청록 책 앞', 2907, 55, 1333); step('③보라 책 앞', 2904, 55, 1333)
door(3, 2914, 55, 1334, 'east', (2913, 56, 1333), 'west', top='d3'); sign(2913, 56, 1335, 'west', INSIDE)
OFF[:] = [0, 0, 0]
room(2933, 2937, 1345, 1347, F2, 4, '서고 가는 길(동)', FL2); room(2935, 2937, 1348, 1364, F2, 4, '서고 가는 길(남)', FL2)
hollow(2933, 2933, F2 + 1, F2 + 3, 1345, 1347, '동쪽 선반 방 → 서고 길 트임')
for z in (1350, 1355, 1360): lamp(2936, F2 + 4, z, '서고 가는 길 등')
sign(2935, F2 + 3, 1361, 'east', ['← 별 서고', '전구 방(위층)', '아홉 전구를 켜면', '문이 열린다'])
step('서고 문 앞', 2936, 51, 1362)
# ======================= 3층 별똥 묘실(옛 배치, 옮김) — 문4(③·④ 두 봉인) =======================
OFF[:] = [-4, -7, 55]
room(2904, 2916, 1308, 1322, 45, 7, '별똥 묘실', FL3)
CX, CZ = 2910, 1315
for x in range(2905, 2916):
    for z in range(1309, 1322):
        r = math.hypot(x - CX, z - CZ) + (h('c', x, z) % 3) * 0.4
        if r < 5: S(x, 45, z, 'smooth_basalt' if r > 3.2 else 'blackstone', '묘실 별똥 자국')
for (dx, dz, n) in ((0, 0, 4), (1, 0, 3), (0, 1, 2), (-1, 0, 2), (0, -1, 1), (1, 1, 1), (-1, -1, 1)):
    for i in range(1, n + 1): S(CX + dx, 45 + i, CZ + dz, GLOW if (dx, dz, i) in ((0, 0, 4), (1, 0, 2), (0, 1, 1), (-1, 0, 2)) else ('amethyst_block' if (dx + dz + i) % 2 else 'calcite'), '별똥')
S(CX, 50, CZ, 'amethyst_cluster[facing=up,waterlogged=false]', '별똥 끝'); S(CX + 1, 49, CZ, 'amethyst_cluster[facing=up,waterlogged=false]', '별똥 끝')
for (x, z) in ((2904, 1322), (2916, 1322)):
    for y in range(46, 53): S(x, y, z, 'polished_deepslate' if y in (46, 52) else 'amethyst_block' if y == 49 else 'tuff_bricks', '묘실 기둥')
for (x, z) in ((2907, 1311), (2913, 1311), (2907, 1319), (2913, 1319), (2910, 1309), (2910, 1321)): lamp(x, 52, z, '묘실 등')
for (x, z) in ((2915, 1312), (2915, 1318)): S(x, 46, z, 'candle[candles=4,lit=true,waterlogged=false]', '묘실 촛불')
for c in (dict(곳='별똥 묘실 보물 상자 1', 키='gold', x=2916, y=46, z=1314, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_ingot', 8), (13, 'minecraft:golden_carrot', 8), (15, 'minecraft:amethyst_shard', 8)]),
          dict(곳='별똥 묘실 보물 상자 2(보물표)', 키='loot', x=2916, y=46, z=1316, 상태='chest[facing=west,type=single,waterlogged=false]', 보물표='minecraft:chests/simple_dungeon')):
    p = tr(c['x'], c['y'], c['z']); c.update(x=p[0], y=p[1], z=p[2]); CHESTS.append(c)
sign(2916, 48, 1315, 'west', ['별똥이', '떨어진 자리', '보물은', '누구나']); sign(2913, 48, 1322, 'north', ['나가는 길 →', '동쪽 사다리 위', '레버를 당기면', '구덩이 윗테로'])
step('별똥 묘실', 2906, 46, 1314); step('보물 상자 앞', 2915, 46, 1315)
OFF[:] = [0, 0, 0]
FIN = dict(x0=2900, x1=2912, y0=F3 + 1, y1=F3 + 7, z0=1363, z1=1377)
# 문4: 심장 남쪽 → 묘실. 앞마당(구덩이 벽을 평평하게) + 봉인 전구 둘
hollow(2900, 2906, F3 + 1, F3 + 4, 1358, 1359, '묘실 문 앞마당'); [S(x, F3, z, 'polished_deepslate', '앞마당 바닥') for x in range(2900, 2907) for z in (1358, 1359) if (x, z) not in PITS]
for x in range(2899, 2908):
    for y in range(F3, F3 + 6):
        if (x, y, 1360) not in D: S(x, y, 1360, 'polished_deepslate' if y in (F3, F3 + 5) else ('amethyst_block' if x in (2899, 2907) else 'deepslate_tiles'), '묘실 문 벽')
room(2902, 2904, 1361, 1362, F3, 3, '묘실 문 안', FL3)
door(4, 2903, F3 + 1, 1360, 'south', (2902, F3 + 2, 1361), 'south'); sign(2904, F3 + 2, 1361, 'south', INSIDE)
bulb('seal3', 2901, F3 + 4, 1360, '별자리 봉인 전구'); bulb('seal4', 2905, F3 + 4, 1360, '가락 봉인 전구')
sign(2901, F3 + 3, 1359, 'north', ['별자리 봉인', '(별 서고)', '풀리면 위 등이', '켜진다']); sign(2905, F3 + 3, 1359, 'north', ['가락 봉인', '(가락 방)', '풀리면 위 등이', '켜진다'])
sign(2903, F3 + 4, 1359, 'north', ['별똥 묘실', '두 봉인이 다', '풀리면 열린다', '']) if False else None
for y in range(F3 + 1, F3 + 3): S(2911, y, 1362, 'cave_air', '묘실 → 별빛 사다리')
S(2911, F3, 1362, 'amethyst_block', '별빛 사다리 밑 바닥')
step('묘실 문 앞', 2903, 39, 1358); step('별빛 사다리 밑', 2911, 39, 1363)
# ======================= 3층 북서 수정 정원(곁가지 보물) · 숨은 길 =======================
room(2872, 2884, 1330, 1340, F3, 5, '수정 정원', FL3)
room(2885, 2897, 1338, 1340, F3, 3, '심장 → 수정 정원 길', FL3)
for (x, z) in ((2885, 1339), (2890, 1339), (2895, 1339)): lamp(x, F3 + 3, z, '정원 길 등')
for x in range(2872, 2885):                               # 정원: 자수정 기둥·방해석 둔덕
    for z in range(1330, 1341):
        if h('gd', x, z) % 9 == 0 and 2873 < x < 2883 and 1331 < z < 1339 and (x, z) != (2874, 1330):
            S(x, F3 + 1, z, 'amethyst_block', '정원 자수정'); S(x, F3 + 2, z, 'amethyst_cluster[facing=up,waterlogged=false]', '정원 자수정 끝')
for (x, z) in ((2875, 1333), (2881, 1333), (2875, 1338), (2881, 1338), (2878, 1336)): lamp(x, F3 + 5, z, '정원 등')
CHESTS.append(dict(곳='수정 정원 곁가지 보물', 키='geo', x=2883, y=F3 + 1, z=1331, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[(11, 'minecraft:amethyst_shard', 12), (13, 'minecraft:gold_nugget', 16), (15, 'minecraft:glow_berries', 8)]))
for y in range(F3 + 1, F3 + 3): S(2874, y, 1329, 'cave_air', '숨은 길 틈(정원 북쪽 구석)')
S(2873, F3 + 1, 1330, 'calcite', '틈 가림 기둥'); S(2873, F3 + 2, 1330, 'calcite', '틈 가림 기둥'); S(2873, F3 + 3, 1330, 'amethyst_block', '틈 가림 기둥')
sign(2884, F3 + 2, 1334, 'west', ['수정 정원', '보물은 누구나', '빛이 새는 틈을', '찾아보라'])
step('수정 정원', 2878, 39, 1334); step('숨은 길 밑', 2874, 39, 1329)
# ======================= 3층 북동 메아리 밑굴 · 굴뚝 =======================
room(2913, 2927, 1319, 1328, F3, 5, '메아리 밑굴', FL3)
room(2912, 2914, 1329, 1337, F3, 3, '심장 → 밑굴 길', FL3)
for (x, z) in ((2917, 1321), (2923, 1321), (2917, 1326), (2923, 1326), (2913, 1333)): lamp(x, F3 + 5 if x != 2913 else F3 + 3, z, '밑굴 등')
for (x, z) in ((2926, 1320), (2926, 1327), (2920, 1319)): S(x, F3 + 1, z, 'sculk', '밑굴 스컬크 결')
sign(2915, F3 + 2, 1328, 'north', ['↑ 굴뚝 사다리', '위층 전구 방', '꼭대기 레버로', '철 다락문을 연다']) if False else None
sign(2917, F3 + 3, 1328, 'north', ['굴뚝 사다리 ↑', '위층 전구 방', '꼭대기 레버로', '다락문을 연다'])
step('메아리 밑굴', 2920, 39, 1324)
# 심장의 갈림길 표지
sign(2912, F3 + 3, 1337, 'south', ['↑ 북동: 메아리 밑굴', '굴뚝으로 위층', '', '']) if False else None
OFF[:] = [0, 0, 0]
for c in CHESTS: SW((c['x'], c['y'], c['z']), c['상태'], c['곳'])
# ======================= 난간 상태(이웃 따라 이어짐) =======================
def israil(p): return p in RAIL
for p in RAIL: D[p] = 'tuff_brick_wall'; WHY[p] = '난간(1.5칸, 못 넘음)'
def solidish(p):
    s = D.get(p) or pre(*p); n = s.split('[')[0]
    return n not in AIRS and n not in ('water', 'ladder', 'lantern', SIGN) and not n.endswith(('_button', 'lever'))
for p in RAIL:
    x, y, z = p; con = {}
    for nm_, (a, b) in (('east', (1, 0)), ('west', (-1, 0)), ('south', (0, 1)), ('north', (0, -1))):
        q = (x + a, y, z + b); con[nm_] = 'low' if (q in RAIL or (solidish(q) and D.get(q, '').split('[')[0] not in ('cave_air',))) else 'none'
    straight = (con['east'] == con['west'] == 'low' and con['north'] == con['south'] == 'none') or (con['north'] == con['south'] == 'low' and con['east'] == con['west'] == 'none')
    D[p] = f"tuff_brick_wall[east={con['east']},north={con['north']},south={con['south']},up={'false' if straight else 'true'},waterlogged=false,west={con['west']}]"
# 난간 위 등(선반·윗테·다리를 밝힘)
for i, p in enumerate(sorted(RAIL)):
    if h('rl', *p) % 7 == 0: pass
# 표지 다시 놓기(나중에 덮이지 않게)
for sg in SIGNS: D[(sg['x'], sg['y'], sg['z'])] = sg['상태']
# 갈림길 표지(심장·다리·선반)
def wsign(p, facing, lines, why='갈림길 표지'):
    st = f'{SIGN}[facing={facing},waterlogged=false]'; SW(p, st, why); SIGNS.append(dict(x=p[0], y=p[1], z=p[2], 상태=st, 글=lines))
EXTRA_SIGNS = [((2905, F2 + 2, 1335), 'south', ['↑ 밧줄 사다리', '구덩이 윗테', '(1층)', '']), ]
# ======================= 빛·지지 등 공용 =======================
def after(p, st=None):
    s = (st or {}).get(p) or D.get(p); return (s if s else pre(*p)).replace('minecraft:', '')
def nm(s): return s.split('[')[0]
def prop(s, k):
    if '[' in s:
        for kv in s[s.index('[') + 1:-1].split(','):
            a, b = kv.split('=')
            if a == k: return b
DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}
def add(p, n): q = DIRS[n]; return (p[0] + q[0], p[1] + q[1], p[2] + q[2])
def attached(p, s):
    if prop(s, 'face') == 'ceiling': return add(p, 'up')
    if prop(s, 'face') == 'floor': return add(p, 'down')
    return add(p, OPP[prop(s, 'facing')])
PASS = set(AIRS) | SOFT | {'ladder', 'candle', 'lantern', 'lever', 'iron_door', 'iron_trapdoor', 'chest', 'stone_button', 'amethyst_cluster', 'lectern', 'sculk_sensor', SIGN, 'water'}
def solid(p, st=None): n = nm(after(p, st)); return n not in PASS and not n.endswith('_wall')
# 빈 벽에 매단 등: 구덩이 둘레 벽 (등이 붙을 천장 확인 뒤)
def wall_lamp(p, why):
    if nm(after(add(p, 'up'))) not in PASS and nm(after(p)) in AIRS: SW(p, LANT, why); return True
    return False
for (x, z) in PIT:                                        # 2층 선반 밑(3층 심장 천장)과 1층 윗테 밑에 매단 등
    if (x, z) in FLOOR2 and r_(x, z) > RIN + 0.5 and h('u2', x, z) % 6 == 0: wall_lamp((x, F2 - 1, z), '선반 밑 등')
    if (x, z) in FLOOR1 and RIN + 0.5 < r_(x, z) < ROUT - 1 and h('u1', x, z) % 5 == 0: wall_lamp((x, F1 - 1, z), '윗테 밑 등')
for (p, f, L) in EXTRA_SIGNS:
    if solid(add(p, OPP[f])): wsign(p, f, L)
    else: NOTES.append(f'표지 붙일 벽 없음 {p}')
# 심장 갈림길·다리 표지: 바닥 위 서 있는 받침돌에 붙임
def post(p, faces, why):                                 # p = 받침 기둥 꼭대기 칸(2칸 기둥), faces = {방향: 글}
    x, y, z = p
    for yy in range(y - 1, y + 1): SW((x, yy, z), 'polished_deepslate', why + ' 기둥')
    for f, L in faces.items(): wsign(add((x, y, z), f), f, L, why)
post((PCX - 4, F3 + 2, PCZ - 6), {'north': ['↖ 북서', '수정 정원', '(보물)', ''], 'east': ['↗ 북동', '메아리 밑굴', '굴뚝으로 위층', '전구 방']}, '심장 북쪽 표지')
post((PCX - 2, F3 + 2, PCZ + 7), {'south': ['↓ 남쪽', '별똥 묘실', '봉인 둘을 풀면', '증표가 있다'], 'west': ['샘에 떨어져도', '다치지 않는다', '', '']}, '심장 남쪽 표지')
post((PCX + 3, F2 + 2, PCZ - 3), {'south': ['가운데 구멍 ↓', '별똥 심장(3층)', '샘에 내려앉아', '다치지 않는다'], 'north': ['↑ 북쪽 갈래', '밧줄 사다리로', '구덩이 윗테', '(1층)']}, '다리 가운데 표지')
post((PCX - 11, F2 + 2, PCZ + 3), {'east': ['서쪽 선반', '← 서쪽 방 남쪽', '가락 방', '(메아리 홀이 엶)']}, '서쪽 선반 표지')
post((PCX + 11, F2 + 2, PCZ + 3), {'west': ['동쪽 선반', '→ 동쪽 방 남쪽', '별 서고', '(전구 방이 엶)']}, '동쪽 선반 표지')
for sg in SIGNS: D[(sg['x'], sg['y'], sg['z'])] = sg['상태']
# 겉에서 바뀐 칸 위의 풀·낙엽 치움
for (x, y, z) in list(D):
    for yy in (y + 1, y + 2):
        if (x, yy, z) not in D and yy > G(x, z) and pren(x, yy, z) in SOFT: SW((x, yy, z), 'air', '뜬 풀 치움')
OPEN = {}
for dd in DOORS:
    for yy in (dd['y'], dd['y'] + 1): OPEN[(dd['x'], yy, dd['z'])] = D[(dd['x'], yy, dd['z'])].replace('open=false', 'open=true')
for k, t in TRAPS.items(): OPEN[tuple(t['다락문'])] = D[tuple(t['다락문'])].replace('open=false', 'open=true')
for k, p in LAMP.items(): OPEN[p] = BULB(True)
SENSE = ('waxed_copper_bulb', 'iron_door', 'iron_trapdoor', 'note_block'); PWR = {}
for p, s in D.items():
    if nm(s) in ('stone_button', 'lever'):
        b = attached(p, s); t = sorted({(nm(after(q)), q) for c in (p, b) for dn in DIRS for q in (add(c, dn),) if nm(after(q)) in SENSE})
        if t: PWR[str(p) + ' ' + WHY.get(p, '')] = t
for p in SENS:
    t = [q for dn in DIRS for q in (add(p, dn), add(add(p, 'down'), dn)) if nm(after(q)) in SENSE]
    if t: PWR['감지체 ' + str(p)] = t
# ======================= 빛 =======================
LIGHT = {'lantern': 15, 'sea_lantern': 15, 'ochre_froglight': 15, 'pearlescent_froglight': 15, 'amethyst_cluster': 5, 'sculk_sensor': 1}
BXB, BYB, BZB = (2860, 2945), (34, 92), (1290, 1382)
def emit(s):
    n = nm(s)
    if n == 'candle' and 'lit=true' in s: return 3 * int(prop(s, 'candles'))
    if n == 'waxed_copper_bulb': return 15 if 'lit=true' in s else 0
    return LIGHT.get(n, 0)
def light_map(st=None):
    sh = (BXB[1] - BXB[0], BYB[1] - BYB[0], BZB[1] - BZB[0]); Lm = np.zeros(sh, np.int8); tr_ = np.zeros(sh, bool); q = collections.deque()
    nn = np.array([k.split('[')[0].replace('minecraft:', '') for k in KEYS])
    base = PRE[BYB[0] + 64:BYB[1] + 64, BZB[0] - Z0:BZB[1] - Z0, BXB[0] - X0:BXB[1] - X0]
    tb = np.array([(n in PASS or n.endswith(('_slab', '_stairs', '_wall'))) for n in nn])
    tr_[:] = np.transpose(tb[base], (2, 0, 1))
    for p in set(D) | set((st or {})):
        i, j, k = p[0] - BXB[0], p[1] - BYB[0], p[2] - BZB[0]
        if not (0 <= i < sh[0] and 0 <= j < sh[1] and 0 <= k < sh[2]): continue
        s = after(p, st); n = nm(s); tr_[i, j, k] = n in PASS or n.endswith(('_slab', '_stairs', '_wall')); e = emit(s)
        if e: Lm[i, j, k] = e; q.append((i, j, k))
    while q:
        i, j, k = q.popleft(); v = Lm[i, j, k] - 1
        if v <= 0: continue
        for (a, b, c) in DIRS.values():
            p, r, t = i + a, j + b, k + c
            if 0 <= p < sh[0] and 0 <= r < sh[1] and 0 <= t < sh[2] and tr_[p, r, t] and Lm[p, r, t] < v: Lm[p, r, t] = v; q.append((p, r, t))
    return Lm
def lights(st=None, th=1):
    Lm = light_map(st); out = []; lo = collections.Counter()
    for p in D:
        if nm(after(p, st)) not in AIRS or p[1] >= G(p[0], p[2]) + 1: continue
        x, y, z = p
        if not solid((x, y - 1, z), st): continue
        v = int(Lm[x - BXB[0], y - BYB[0], z - BZB[0]]); lo[v] += 1
        if v < th: out.append(p)
    return out, lo
DARK = {p: BULB(False) for p in LAMP.values()}
# ======================= 검사 =======================
chk = {}
def jcheck(s):
    n = nm(s)
    if n not in JB: return '블록 없음 ' + n
    P = JB[n]; have = dict(kv.split('=') for kv in s[s.index('[') + 1:-1].split(',')) if '[' in s else {}
    if set(have) != set(P): return f'속성 모자람/남음 {s} {sorted(P)}'
    return next((f'값 {k}={v}' for k, v in have.items() if v not in P[k]), None)
chk['26.2 블록표와 다른 블록·속성'] = [(s, jcheck(s)) for s in sorted(set(D.values()) | set(OPEN.values())) if jcheck(s)]
chk['자작'] = sum('birch' in s for s in D.values()); chk['물 칸(샘 둘)'] = sum('water' == nm(s) for s in D.values()); chk['스컬크 비명체·촉매'] = sum(nm(s) in ('sculk_shrieker', 'sculk_catalyst') for s in D.values())
chk['자연 땅·빈칸·풀이 아닌 것을 바꾸는 칸(지금 던전 칸 제외, 던전 전 땅 기준)'] = [(k, pre(*k), WHY.get(k)) for k in D if pren(*k) not in NATURAL | set(AIRS) | SOFT]
chk['샘 쪽(z1292 이북) 바뀐 칸'] = sum(k[2] <= 1292 for k in D)
def inE(k): return ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3]
chk['입구 둘레 밖 겉 땅 바뀐 칸'] = [k for k in D if k[1] >= G(k[0], k[2]) - 1 and not inE(k)]
cov = sorted(((G(k[0], k[2]) - k[1], k, WHY.get(k)) for k in D if not inE(k) and not (2897 <= k[0] <= 2913 and 1310 <= k[2] <= 1314)))
chk['가장 얇은 덮개(입구·계단 밖)'] = cov[:4]; chk['덮개 5칸 미만 칸'] = [c for c in cov if c[0] < 5][:20]
chk['물(샘) 둘레가 막혔나(옆·밑이 단단)'] = [p for p, s in D.items() if nm(s) == 'water' for dn in ('north', 'south', 'east', 'west', 'down') if nm(after(add(p, dn))) not in ('water',) and not solid(add(p, dn))]
chk['바뀌는 칸에 닿은 바깥 물'] = [k for k in D for dn in DIRS if add(k, dn) not in D and pren(*add(k, dn)) == 'water']
def support(st=None):
    out = []
    for p in D:
        s = after(p, st); n = nm(s)
        if (n in ('candle', 'lectern', 'amethyst_cluster', 'chest') or (n == 'iron_door' and 'half=lower' in s)) and not solid(add(p, 'down'), st): out.append((p, n))
        if n == 'lantern' and not solid(add(p, 'up'), st): out.append((p, n))
        if n in ('ladder', SIGN, 'lever', 'stone_button') and not solid(attached(p, s), st): out.append((p, n, after(attached(p, s))))
        if n in AIRS and nm(after(add(p, 'up'), st)) in ('gravel', 'sand') + tuple(SOFT): out.append((add(p, 'up'), '떨어질·뜬 것'))
    return out
chk['받침 없는·떨어질 블록'] = support()
chk['서는 자리 문제'] = [s for s in STEPS if not (solid((s[1], s[2] - 1, s[3])) and all(nm(after((s[1], s[2] + i, s[3]))) in AIRS for i in (0, 1)))]
dk, lo = lights(DARK, 5); chk['서는 칸 빛 0(전구 다 꺼짐)'] = lights(DARK, 1)[0]; chk['서는 칸 빛 5 미만(전구 다 꺼짐)'] = [len(dk), dk[:16]]; chk['빛 분포'] = {str(k): lo[k] for k in sorted(lo)}
chk['단추·레버·감지체 힘이 닿는 장치'] = PWR
def width(s): return sum(9 if ord(c) > 0x2000 else 4 if c == ' ' else 3 if c in '.,·()' else 6 for c in s)
chk['표지 90px 넘는 줄'] = [(t, width(t)) for s in SIGNS for t in s['글'] if width(t) > 90]
# ======================= 걷기 모델 =======================
DOORN = {dd['번호']: dd for dd in DOORS}
def front(dd, inside):                                   # 문 앞뒤 칸(바닥 위 서는 칸). 안 = 안쪽 단추 쪽
    x, y, z = dd['x'], dd['y'], dd['z']; ib = dd['안단추']
    c = [(x + 1, y, z), (x - 1, y, z)] if dd['facing'] in ('east', 'west') else [(x, y, z + 1), (x, y, z - 1)]
    c.sort(key=lambda q: abs(q[0] - ib[0]) + abs(q[2] - ib[2])); return c[0] if inside else c[1]
class W:
    def __init__(s, doors=(), traps=(), inner=False):
        s.st = {}; s.inner = inner
        for n in doors:
            dd = DOORN[n]
            for yy in (dd['y'], dd['y'] + 1): s.st[(dd['x'], yy, dd['z'])] = OPEN[(dd['x'], yy, dd['z'])]
        for k in traps: p = tuple(TRAPS[k]['다락문']); s.st[p] = OPEN[p]
        s.TRP = {tuple(TRAPS[k]['다락문']) for k in traps}
    def free(s, p):
        t = after(p, s.st); n = nm(t)
        if n in ('iron_door', 'iron_trapdoor'): return 'open=true' in t
        return n in set(AIRS) | SOFT | {'ladder', 'candle', SIGN, 'lever', 'stone_button', 'amethyst_cluster', 'sculk_sensor', 'water', 'lantern'}
    def hard(s, p): n = nm(after(p, s.st)); return not s.free(p) and n not in ('iron_door', 'lantern') and not n.endswith('_wall')
    def lad(s, p): return nm(after(p, s.st)) == 'ladder' or p in s.TRP
    def wat(s, p): return nm(after(p, s.st)) == 'water'
    def stand(s, p): x, y, z = p; return s.free(p) and s.free((x, y + 1, z)) and (s.hard((x, y - 1, z)) or s.lad(p))
    def nbrs(s, c):
        x, y, z = c; out = []
        for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            done = False
            for dy in (1, 0, -1, -2, -3):
                p = (x + dx, y + dy, z + dz)
                if dy == 1 and not s.free((x, y + 2, z)): continue
                if s.stand(p) and all(s.free((p[0], yy, p[2])) for yy in range(p[1], y + 2)): out.append((p, max(0, -dy))); done = True; break
            if not done:                                     # 떨어짐: 머리 높이가 비면 밑으로 서는 곳까지
                p = (x + dx, y, z + dz)
                if s.free(p) and s.free((p[0], y + 1, p[2])):
                    yy = y
                    while yy > 30 and s.free((p[0], yy - 1, p[2])) and not s.stand((p[0], yy, p[2])): yy -= 1
                    if s.stand((p[0], yy, p[2])) and y - yy > 3: out.append(((p[0], yy, p[2]), y - yy))
        for dy in (1, -1):
            p = (x, y + dy, z)
            if (s.lad((x, y, z)) or s.lad((x, y - 1, z))) and s.free(p) and s.free((x, y + dy + 1, z)): out.append((p, 0))
        if s.inner:                                          # 안쪽 단추: 문 안쪽 앞 칸 → 바깥 앞 칸
            for dd in DOORS:
                if c == front(dd, True): out.append((front(dd, False), 0))
        return out
    def walk(s, a, falls=None, lim=None):
        seen = {a}; q = collections.deque([a])
        while q:
            c = q.popleft()
            for p, fall in s.nbrs(c):
                if not (BXB[0] <= p[0] < BXB[1] and BYB[0] <= p[1] < BYB[1] and BZB[0] <= p[2] < BZB[1]): continue
                if lim and not lim(p): continue
                if fall > 3 and falls is not None: falls.add((c, p, fall, after(p, s.st), after((p[0], p[1] - 1, p[2]), s.st)))
                if p not in seen: seen.add(p); q.append(p)
        return seen
SP = {s[0]: tuple(s[1:]) for s in STEPS}
def reach(doors=(), traps=(), a='입구 앞(바깥)', inner=False, falls=None): R = W(doors, traps, inner).walk(SP[a], falls); return R, sorted(n for n, p in SP.items() if p in R)
ALLD = (1, 2, 3, 4); ALLT = tuple(TRAPS)
WK = {}
fl = set(); R0, n0 = reach(falls=fl); WK['처음(문·다락문 다 닫힘) 닿는 곳'] = n0
WK['떨어지는 곳(4칸 넘게, 땅 밑): 착지 블록'] = sorted({(f[0], f[1], f[2], nm(f[3]), nm(f[4])) for f in fl if f[0][1] < 75})
WANT0 = {'입구 앞(바깥)', '계단참', '들머리', '①홀 들머리', '①북쪽 단추 앞', '①남쪽 단추 앞', '①홀 동쪽 끝', '②단추판 앞', '수정 틈', '서쪽 선반 방(떨어진 곳)', '자수정 다리 가운데', '서쪽 선반', '동쪽 선반', '밧줄 사다리 밑',
         '구덩이 윗테 북', '구덩이 윗테 남', '별똥 심장', '동쪽 선반 방', '가락 방 문 앞', '서고 문 앞', '묘실 문 앞', '수정 정원', '숨은 길 밑', '메아리 밑굴'}
WK['처음 닿는 곳 = 예상'] = sorted(set(n0) ^ WANT0) or True
WK['문2(가락) 닫히면 가락 방 못 감'] = '④가락 방 들머리' not in reach((1, 3, 4), ALLT)[1]
WK['문3(서고) 닫히면 서고 못 감'] = not ({'③주황 책 앞', '③청록 책 앞', '③보라 책 앞'} & set(reach((1, 2, 4), ALLT)[1]))
WK['문4(봉인) 닫히고 별빛 다락문 닫히면 묘실 못 감'] = '별똥 묘실' not in reach((1, 2, 3), ('굴뚝', '숨은길'))[1]
WK['다 열면 묘실까지'] = '별똥 묘실' in reach(ALLD)[1]
WK['묘실 → 바깥(문 다 닫힘, 별빛 다락문만 엶)'] = '입구 앞(바깥)' in reach((), ('별빛',), '별똥 묘실')[1]
WK['묘실 → 바깥(문4 열림, 굴뚝·숨은 길 다락문을 밑에서 엶)'] = '입구 앞(바깥)' in reach((4,), ('굴뚝', '숨은길'), '별똥 묘실')[1]
WK['심장에 떨어진 뒤 다락문 셋 다 닫혀 있으면 위로 못 감(밑에서 레버를 당겨 엶)'] = '들머리' not in reach((), (), '별똥 심장')[1]
# 되돌린 뒤 어디에 남아도 나옴: 문 닫힘 + 안쪽 단추 + 레버(다락문은 밑에서 열 수 있으니 엶)
Rin = W((), ALLT, True)
allcells = reach(ALLD, ALLT)[0]; rev = collections.defaultdict(set)
for c in allcells:
    for p, f in Rin.nbrs(c): rev[p].add(c)
ok = {SP['입구 앞(바깥)']}; dq = collections.deque(ok)
while dq:
    c = dq.popleft()
    for p in rev[c]:
        if p not in ok: ok.add(p); dq.append(p)
stuck = sorted(c for c in allcells if c not in ok)
WK['되돌림 뒤 어디서든 바깥으로(문 닫힘·안쪽 단추·다락문은 밑 레버로 엶)'] = dict(본칸=len(allcells), 갇힘=len(stuck), 예=stuck[:10])
# 고리·지름길: 방 그래프(걷기 모델로 방 사이 길 종류를 셈)
ROOMS = {'들머리': '들머리', '메아리 홀': '①홀 들머리', '전구 방': '②단추판 앞', '수정 틈': '수정 틈', '서쪽 선반': '서쪽 선반', '동쪽 선반': '동쪽 선반', '자수정 다리': '자수정 다리 가운데', '윗테': '구덩이 윗테 북',
         '가락 방': '④가락 방 들머리', '별 서고': '③청록 책 앞', '별똥 심장': '별똥 심장', '수정 정원': '수정 정원', '메아리 밑굴': '메아리 밑굴', '별똥 묘실': '별똥 묘실'}
WK['지름길(한쪽에서만 처음 지남)'] = {}
for k, t in TRAPS.items():
    up = tuple(t['다락문']); below = tuple(t['사다리밑'])
    top_cell = (up[0], up[1] + 1, up[2]); w0 = W(ALLD, ()); w1 = W(ALLD, (k,)); lev = tuple(t['레버'])
    col = lambda p: (p[0], p[2]) == (up[0], up[2]) or p == below or (abs(p[0] - up[0]) + abs(p[2] - up[2]) == 1 and p[1] in (below[1], up[1] + 1) and (p[1] == below[1]))
    lim = lambda p: (p[0], p[2]) == (up[0], up[2])
    WK['지름길(한쪽에서만 처음 지남)'][k] = dict(닫힘_위에서_굴로=below in w0.walk(top_cell, lim=lim), 닫힘_굴에서_위로=top_cell in w0.walk(below, lim=lim), 엶_위에서_굴로=below in w1.walk(top_cell, lim=lim), 엶_굴에서_위로=top_cell in w1.walk(below, lim=lim),
        레버_굴_꼭대기에서_닿음=max(abs(lev[0] - up[0]), abs(lev[2] - up[2])) == 1 and lev[1] == up[1] - 1, 레버_위층에서_안_보임=solid((lev[0], lev[1] + 1, lev[2])))
chk['동선'] = WK
# 조용히 건너기 모델(옛 것과 같음)
def flc(x, z): return 'A' if x in (2887, 2888, 2889, 2910, 2911) and 1319 <= z <= 1331 else CELLF.get((x, z))
def quiet(jump):
    q = collections.deque([(2888, 1325)]); seen = {(2888, 1325)}
    while q:
        x, z = q.popleft()
        for dx in range(-jump - 1, jump + 2):
            for dz in range(-jump - 1, jump + 2):
                n = (x + dx, z + dz); k = flc(*n)
                if n in seen or k in (None, 'K') or (dx, dz) == (0, 0): continue
                if max(abs(dx), abs(dz)) > 1 and (math.hypot(max(abs(dx) - 1, 0), max(abs(dz) - 1, 0)) > jump or k not in 'WA'): continue
                seen.add(n); q.append(n)
    return seen
chk['조용히 건너기'] = {}
for j in (0, 1, 2, 3):
    r = quiet(j); chk['조용히 건너기'][f'빈틈 {j}칸까지 뛰기'] = dict(북단추=any(math.hypot(x - 2899, z - 1319) <= 3 for x, z in r if x >= 2890), 남단추=any(math.hypot(x - 2900, z - 1331) <= 3 for x, z in r if x >= 2890), 동쪽끝=(2911, 1325) in r)
def solve(init): return [c for c in range(512) if all((init[i] + sum((c >> p) & 1 for p in range(9) if i in nb(p))) % 2 for i in range(9))]
chk['② 풀이(단추 1–9, 해가 하나뿐이어야)'] = [[p + 1 for p in range(9) if c >> p & 1] for c in solve(INIT)]; chk['② 처음 켜진 전구'] = [i + 1 for i in range(9) if INIT[i]]
chk['③ 답 쪽(책에 적힌 쪽 번호)'] = {KO[k]: v + 1 for k, v in ANS.items()}; chk['④ 가락(높이)'] = SCORE
chk['메모'] = NOTES
# ======================= 칸 목록: 새 설계 + 옛 던전 칸 되돌림 =======================
fixes = []
for k in sorted(set(D) | OLDK):
    tgt = D.get(k) or pre(*k)
    cur = now(*k)
    if cur == tgt.replace('minecraft:', ''): continue
    fixes.append(dict(x=k[0], y=k[1], z=k[2], 전='minecraft:' + cur, 후='minecraft:' + tgt, 무엇=WHY.get(k, '옛 던전 칸 → 던전 전 땅' if k in OLDK else '')))
chk['바뀌는 칸'] = len(fixes); chk['그중 옛 던전 칸을 땅으로'] = sum(1 for f in fixes if (f['x'], f['y'], f['z']) not in D)
chk['리전'] = sorted({f"r.{f['x'] >> 9}.{f['z'] >> 9}.mca" for f in fixes}); chk['청크'] = len({(f['x'] >> 4, f['z'] >> 4) for f in fixes}); chk['범위'] = [[min(f[a] for f in fixes), max(f[a] for f in fixes)] for a in 'xyz']
chk['새 설계 범위'] = [[min(p[i] for p in D), max(p[i] for p in D)] for i in range(3)]
chk['바뀌는 칸의 지금 블록'] = collections.Counter(nm(f['전'].replace('minecraft:', '')) for f in fixes).most_common(12)
BOX = dict(x0=2865, x1=2939, y0=37, y1=71, z0=1315, z1=1379)
chk['되돌림 상자'] = BOX; chk['되돌림 상자 위 땅 최소 높이'] = int(min(G(x, z) for x in range(BOX['x0'], BOX['x1'] + 1) for z in range(BOX['z0'], BOX['z1'] + 1)))
chk['되돌림 상자 밖 새 칸(입구·계단·들머리 빼고)'] = [p for p in D if not (BOX['x0'] <= p[0] <= BOX['x1'] and BOX['y0'] <= p[1] <= BOX['y1'] and BOX['z0'] <= p[2] <= BOX['z1']) and not inE(p) and p[2] > 1316 and nm(D[p]) not in ('air',)][:10]
def J(n, o, i=None): json.dump(o, open(os.path.join(HERE, n), 'w', encoding='utf8'), ensure_ascii=False, indent=i, default=str)
J('던전새5_칸.json', dict(칸=fixes, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS)); J('던전새5_설계칸.json', {f'{k[0]},{k[1]},{k[2]}': v for k, v in D.items()}); J('던전새5_검사.json', chk, 1); J('던전새5_열림.json', {f'{k[0]},{k[1]},{k[2]}': v for k, v in OPEN.items()})
J('던전새5_장치.json', dict(문=DOORS, 단추=BTN, 등=LAMP, 전구처음=INIT, 전구풀이=list(PRESS), 전구이웃=[nb(i) for i in range(9)], 독서대=LECT, 쪽그림=PAGES, 쪽답=ANS, 색이름=KO, 가락=SCORE, 음=NOTE, 소리블록=STN, 감지체=SENS,
                          다락문=TRAPS, 돌아감=BACK, 지도=MAP, 상자=BOX, 묘실=FIN, 구덩이=dict(x=PCX, z=PCZ, r=ROUT, F1=F1, F2=F2, F3=F3), 촛불=[p for p in D if nm(D[p]) == 'candle'], 물=[p for p in D if nm(D[p]) == 'water']), 1)
print(json.dumps(chk, ensure_ascii=False, indent=1, default=str)[:15000])
