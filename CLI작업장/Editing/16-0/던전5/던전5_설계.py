r"""16-0 던전5 '별똥 샘 밑 굴' 칸 설계(황혼의 숲, 호박색 꽃봉오리 샘 남쪽). 판독_d5.npz → 던전5_칸.json, 던전5_검사.json, 던전5_장치.json(함수·시험이 쓰는 자리).
퍼즐 판정은 모두 데이터팩(만들기5.py). 바닐라가 하는 일은 셋뿐: 문 안쪽 단추 → 철문, 천장 레버 → 다락문, 단추 → 소리 블록 소리.
층: 1층 바닥 Y64(걷는 65), 2층 바닥 Y54(걷는 55), 3층 바닥 Y45(걷는 46).  python -I -X utf8 던전5_설계.py"""
import os, sys, json, hashlib, collections, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
d = np.load(os.path.join(HERE, '판독_d5.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
KEYS = json.load(open(os.path.join(HERE, 'names_d5.json'), encoding='utf8')); GG = np.load(os.path.join(HERE, 'd5_G.npy'))
JB = json.load(open(os.path.join(HERE, 'jar블록속성.json')))          # 26.2 데이터 생성기(--reports)의 blocks.json
def cur(x, y, z): return KEYS[V[y + 64, z - Z0, x - X0]]
def curn(x, y, z): return cur(x, y, z).split('[')[0].replace('minecraft:', '')
def G(x, z): return int(GG[z - Z0, x - X0])
NATURAL = {'stone', 'andesite', 'dirt', 'gravel', 'grass_block', 'coarse_dirt', 'tuff', 'moss_block'}
AIRS = ('air', 'cave_air'); SOFT = {'leaf_litter', 'short_grass', 'fern', 'short_dry_grass', 'tall_dry_grass', 'azure_bluet', 'lily_of_the_valley', 'oxeye_daisy', 'allium', 'pink_tulip'}
D = {}; WHY = {}; NOTES = []
F1, F2, F3 = 64, 54, 45
def h(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:6], 16)
def S(x, y, z, st, why=''):
    D[(x, y, z)] = st
    if why: WHY[(x, y, z)] = why
def wall(x, y, z, yf):                                  # 밑단 두 줄 = 심층암 타일, 그 위 = 응회암 벽돌(큰 덩이로 매끄러운 응회암), 드문 자수정 알
    if y <= yf + 1: return 'deepslate_tiles'
    if h('a', x, y, z) % 41 == 0: return 'amethyst_block'
    return 'polished_tuff' if h(x // 3, y // 2, z // 3) % 6 == 0 else 'tuff_bricks'
def shell(x0, x1, y0, y1, z0, z1, why='벽', yf=None):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or y in (y0, y1) or z in (z0, z1)) and (x, y, z) not in D and curn(x, y, z) in NATURAL and y < G(x, z) - 1:
                    S(x, y, z, 'deepslate_tiles' if y == y1 else wall(x, y, z, y0 if yf is None else yf), why)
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
FL1 = band('orange_terracotta', 'deepslate_tiles')       # 1층 띠 = 주황(샘 색)
FL2 = band('purple_terracotta', 'deepslate_tiles')       # 2층 띠 = 보라
FL3 = band('amethyst_block', 'polished_deepslate')       # 3층 띠 = 자수정
LANT = 'lantern[hanging=true,waterlogged=false]'; SIGN = 'dark_oak_wall_sign'; GLOW = 'ochre_froglight[axis=y]'
CHESTS = []; SIGNS = []; STEPS = []; DOORS = []; BTN = {}; LAMP = {}
def sign(x, y, z, facing, lines):
    st = f'{SIGN}[facing={facing},waterlogged=false]'; S(x, y, z, st, '표지'); SIGNS.append(dict(x=x, y=y, z=z, 상태=st, 글=lines))
def lamp(x, y, z, why='등'): S(x, y, z, LANT, why)
def button(k, x, y, z, facing, why): BTN[k] = (x, y, z); S(x, y, z, f'stone_button[face=wall,facing={facing},powered=false]', why)
def BULB(on=False): return f'waxed_copper_bulb[lit={str(bool(on)).lower()},powered=false]'
def bulb(k, x, y, z, why, on=False): LAMP[k] = (x, y, z); S(x, y, z, BULB(on), why)
def door(n, x, y, z, facing, inner, inf):               # 철문 + 안쪽 단추(안에 남은 사람이 되돌려진 뒤에도 나옴). 문 안쪽 방을 판 뒤에 부를 것
    for yy, hf in ((y, 'lower'), (y + 1, 'upper')): S(x, yy, z, f'iron_door[facing={facing},half={hf},hinge=left,open=false,powered=false]', f'문{n}')
    S(x, y - 1, z, 'polished_deepslate', f'문{n} 문턱'); S(x, y + 2, z, 'polished_deepslate', f'문{n} 윗돌')
    S(*inner, f'stone_button[face=wall,facing={inf},powered=false]', f'문{n} 안쪽 단추'); DOORS.append(dict(번호=n, x=x, y=y, z=z, facing=facing, 안단추=inner, 안단추향=inf))
def stair(x, y, z, facing, why): S(x, y, z, f'deepslate_tile_stairs[facing={facing},half=bottom,shape=straight,waterlogged=false]', why)
INSIDE = ['문이 닫혀 있으면', '문 옆 단추를', '눌러라', '(잠깐 열린다)']
# ============ 지상 입구: 샘 남쪽 둔덕에 박힌 별똥 바위. 북쪽(샘 쪽)을 보는 문 → 남쪽 계단 10단 → 꺾어 서쪽 11단 ============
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
            if curn(x, y, z) not in set(AIRS) | SOFT: NOTES.append(f'바위 자리에 다른 것 {(x, y, z, curn(x, y, z))}'); break
            k = h('m', x // 2, y // 2, z // 2) % 10
            S(x, y, z, 'smooth_basalt' if k < 3 else ('cobbled_deepslate' if k < 5 else 'tuff'), '별똥 바위')
        if h('am', x, z) % 9 == 0: S(x, t, z, 'amethyst_block', '별똥 바위 자수정')
        elif z >= 1305 and h('mo', x // 2, z // 2) % 3: S(x, t, z, 'moss_block', '별똥 바위 이끼')
        if curn(x, G(x, z), z) == 'grass_block': S(x, G(x, z), z, 'dirt', '바위 밑 흙')
for (x, z, n) in ((2914, 1303, 4), (2913, 1304, 2), (2908, 1302, 2)):     # 바위에 꽂힌 별 조각(자수정 기둥) 큰 것 하나, 작은 것 둘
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
for (x, z, y1) in ((2908, 1299, 87), (2907, 1299, 86), (2908, 1298, 86), (2914, 1299, 88)):   # 문 옆 굴러온 돌
    for y in range(G(x, z) + 1, y1 + 1): S(x, y, z, 'smooth_basalt' if h('b', x, z) % 2 else 'tuff', '문 옆 돌')
    if curn(x, G(x, z), z) == 'grass_block': S(x, G(x, z), z, 'dirt', '바위 밑 흙')
sign(2909, 87, 1299, 'north', ['별똥 샘 밑 굴', '소리와 빛으로', '여는 조용한 곳', '아래로 내려가라'])
STEPS.append(('입구 앞(바깥)', 2911, 86, 1298))
for z in range(1301, 1311):
    T = 85 - (z - 1301)
    for x in EX:
        stair(x, T, z, 'north', '입구 계단 1')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '입구 계단 1 머리')
        S(x, T + 4, z, GLOW if (x == 2911 and z in (1301, 1305, 1309)) else 'deepslate_tiles', '입구 계단 1 천장'); S(x, T - 1, z, 'deepslate_tiles', '입구 계단 1 밑')
    for x in (2909, 2913):
        for y in range(T - 1, T + 5): S(x, y, z, wall(x, y, z, T - 1), '입구 계단 1 벽')
room(2910, 2912, 1311, 1313, 75, 4, '계단참', FL1); lamp(2911, 79, 1312, '계단참 등')
for x in range(2909, 2898, -1):
    T = 75 - (2909 - x)
    for z in (1311, 1312, 1313):
        stair(x, T, z, 'east', '입구 계단 2')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '입구 계단 2 머리')
    if x in (2906, 2902): S(x, T + 4, 1312, GLOW, '계단 천장 빛')
    shell(x, x, T - 1, T + 4, 1310, 1314, '입구 계단 2 벽', yf=T)
STEPS.append(('계단참', 2911, 76, 1312))
# ============ 1층 A 들머리 ============
room(2887, 2898, 1308, 1316, F1, 5, '들머리', FL1)
STEPS.append(('들머리', 2893, 65, 1312))
for (x, z) in ((2890, 1310), (2895, 1310), (2890, 1314), (2895, 1314)): lamp(x, 69, z, '들머리 등')
sign(2891, 66, 1316, 'north', ['메아리 홀 →', '첫째 시험', '소리를 내지', '말고 건너라']); sign(2893, 66, 1316, 'north', ['시험은 넷', '메아리 · 전구', '별 책 · 가락', '차례로 열린다'])
TRAP, LEV = (2896, F1, 1309), (2897, 63, 1309)
S(*TRAP, 'iron_trapdoor[facing=east,half=top,open=false,powered=false,waterlogged=false]', '지름길 철 다락문(밑에서만 열림)')
S(2897, F1, 1309, 'polished_deepslate', '다락문 옆 바닥(밑 레버가 힘을 줌)')
sign(2896, 66, 1308, 'south', ['나오는 문', '아래층 끝에서만', '열린다', ''])
# ============ 1층 ① 메아리 홀 ============
HX0, HZ0 = 2890, 1319                                    # 격자 왼쪽 위 칸(c0, r0)
room(2887, 2911, 1319, 1331, F1, 6, '메아리 홀', lambda *a: 'deepslate_tiles')
hollow(2887, 2889, 65, 68, 1317, 1318, '들머리→홀 통로')
for x in (2887, 2888, 2889):
    for z in (1317, 1318): S(x, F1, z, 'orange_terracotta' if x != 2888 else 'deepslate_tiles', '들머리→홀 통로 바닥'); S(x, 69, z, 'deepslate_tiles', '통로 천장')
MAP = ['KKKKKKKKKWSKKKKKKKKK',   # 단추 앞 한 칸은 양털: 손에 물건을 든 채 웅크리면 단추가 안 눌리므로 일어서서 누르게
       'KKWWKKKKSSSSKKKKKKKK',
       'KKWWKKKSSKKSSKKKKKKK',
       'KKKKKKKSKKKKSSKKWWKK',
       'KKKKWWKSKKKKKSKKWWKK',
       'WWKKWWSSKKKKKSSKKKKK',
       'WWKKKKKKKKKKKKSWKKKK',
       'WWKKWWSSKKKKKSSKKKKK',
       'KKKKWWKSKKKKKSKKWWKK',
       'KKKKKKKSKKKKSSKKWWKK',
       'KKWWKKKSSKKSSKKKKKKK',
       'KKWWKKKKSSSSKKKKKKKK',
       'KKKKKKKKKSWKKKKKKKKK']
assert len(MAP) == 13 and all(len(r) == 20 for r in MAP)
FLK = {'K': 'sculk', 'S': 'polished_tuff', 'W': 'white_wool'}; CELLF = {}
for r, row in enumerate(MAP):
    for c, k in enumerate(row): CELLF[(HX0 + c, HZ0 + r)] = k; S(HX0 + c, F1, HZ0 + r, FLK[k], {'K': '①스컬크(늘 들킴)', 'S': '①돌(웅크려야 조용)', 'W': '①양털(걸어도 조용)'}[k])
for x in (2887, 2888, 2889, 2910, 2911):
    for z in range(1319, 1332): S(x, F1, z, 'orange_terracotta' if x in (2889, 2910) else 'deepslate_tiles', '①안전한 바닥')
SENS = [(HX0 + c, 65, HZ0 + r) for c, r in ((10, 6), (9, 4), (9, 8), (2, 6), (18, 1), (18, 11), (5, 1), (5, 11))]
for p in SENS: assert CELLF[(p[0], p[2])] == 'K'; S(*p, 'sculk_sensor[power=0,sculk_sensor_phase=inactive,waterlogged=false]', '①스컬크 감지체(꾸밈)')
for z in (1318, 1332):                                   # 홀 벽에 스컬크 결
    for x in range(2890, 2911):
        for y in (65, 66, 67):
            if h('sk', x // 2, y, z) % 4 == 0: S(x, y, z, 'sculk', '홀 벽 스컬크 결')
for x in (2898, 2899, 2900, 2901):                       # 단추 자리 벽은 자수정 테로 눈에 띄게
    for y in (65, 66, 67, 68):
        for z in (1318, 1332): S(x, y, z, 'amethyst_block' if x in (2898, 2901) or y in (65, 68) else 'polished_deepslate', '①단추 둘레 자수정')
button('e1', 2899, 66, 1319, 'south', '①북쪽 단추'); button('e2', 2900, 66, 1331, 'north', '①남쪽 단추')
bulb('e1', 2912, 68, 1322, '①북쪽 단추 등'); bulb('e2', 2912, 68, 1328, '①남쪽 단추 등')
sign(2911, 67, 1322, 'west', ['북쪽 단추', '(왼쪽 벽)', '누르면 위 등이', '켜진다']); sign(2911, 67, 1328, 'west', ['남쪽 단추', '(오른쪽 벽)', '누르면 위 등이', '켜진다'])
sign(2887, 67, 1321, 'east', ['흰 양털', '걸어도 뛰어도', '조용하다', '']); sign(2887, 67, 1323, 'east', ['회색 돌', '웅크려야(Shift)', '조용하다', '']); sign(2887, 67, 1325, 'east', ['검푸른 스컬크', '밟으면 늘', '들킨다', '뛰어넘어라'])
sign(2887, 67, 1327, 'east', ['양쪽 벽 가운데', '단추 둘을 눌러', '등 둘을 켜면', '건너편 문 열림']); sign(2887, 67, 1329, 'east', ['들키면 종이 울고', '여기로 돌아온다', '켠 등도 꺼진다', '(다치지 않음)'])
for (z, b) in ((1321, 'white_wool'), (1323, 'polished_tuff'), (1325, 'sculk')): S(2886, 66, z, b, '①바닥 보기(표지 밑)')
for x in (2888, 2893, 2898, 2903, 2908):
    for z in (1321, 1325, 1329): lamp(x, 70, z, '홀 등')
STEPS += [('①홀 들머리', 2888, 65, 1325), ('①북쪽 단추 앞', 2899, 65, 1320), ('①남쪽 단추 앞', 2900, 65, 1330), ('①홀 문 앞', 2911, 65, 1325)]
BACK = (2888.5, 65, 1325.5)
# ============ 1층 ② 구리 전구 방 ============
room(2915, 2928, 1318, 1330, F1, 7, '전구 방', FL1)
room(2913, 2914, 1324, 1326, F1, 3, '홀→② 통로', FL1); lamp(2914, 67, 1325, '통로 등')
door(1, 2912, 65, 1325, 'west', (2913, 66, 1324), 'east'); sign(2913, 66, 1326, 'east', INSIDE)
BX, BY = (2918, 2920, 2922), (70, 68, 66)
for x in range(2917, 2924):
    for y in range(65, 72): S(x, y, 1317, 'waxed_cut_copper' if x in (2917, 2923) or y in (65, 71) else 'polished_deepslate', '②전구판 바탕')
PRESS = (0, 2, 4, 5, 7)                                  # 처음 모양을 만드는 누름(0–8, 왼쪽 위부터) = 풀이
def nb(i): r, c = divmod(i, 3); return [i] + [(r + a) * 3 + c + b for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= r + a < 3 and 0 <= c + b < 3]
INIT = [1] * 9
for p in PRESS:
    for q in nb(p): INIT[q] ^= 1
for i in range(9): r, c = divmod(i, 3); bulb(f'b{i}', BX[c], BY[r], 1317, f'②전구 {i + 1}', INIT[i])
for x in range(2924, 2929):
    for y in range(65, 70): S(x, y, 1317, 'waxed_cut_copper' if x in (2924, 2928) or y in (65, 69) else 'polished_deepslate', '②단추판 바탕')
for i in range(9): r, c = divmod(i, 3); button(f'b{i}', 2925 + c, 68 - r, 1318, 'south', f'②단추 {i + 1}')
S(2929, 66, 1320, 'waxed_cut_copper', '②처음 모양 단추 바탕'); button('br', 2928, 66, 1320, 'west', '②처음 모양으로 단추')
sign(2928, 67, 1320, 'west', ['꼬였으면', '아래 단추', '= 처음 모양으로', '']); sign(2917, 67, 1318, 'south', ['전구 아홉을', '모두 켜면', '남쪽 문이', '열린다'])
sign(2924, 68, 1318, 'south', ['단추 아홉은', '왼쪽 전구판과', '같은 자리', '']); sign(2924, 67, 1318, 'south', ['누르면 그 전구와', '위·아래·양옆이', '함께 뒤집힌다', '(켜짐 ↔ 꺼짐)'])
for (x, z) in ((2917, 1321), (2922, 1321), (2926, 1322), (2917, 1327), (2922, 1327), (2926, 1327)): lamp(x, 71, z, '전구 방 등')
for (x0, z0) in ((2915, 1318), (2915, 1330), (2928, 1330)):
    for y in range(65, 72): S(x0, y, z0, 'polished_deepslate' if y in (65, 71) else 'amethyst_block' if y == 68 else 'tuff_bricks', '전구 방 기둥')
STEPS.append(('②단추판 앞', 2925, 65, 1320))
# ============ 2층으로: 문2 → 계단 10단(서쪽) ============
room(2925, 2928, 1332, 1336, F1, 4, '문2 안', FL1); lamp(2927, 68, 1334, '문2 안 등')
door(2, 2926, 65, 1331, 'south', (2925, 66, 1332), 'south'); sign(2927, 66, 1332, 'south', INSIDE)
for x in range(2924, 2914, -1):
    T = 64 - (2924 - x)
    for z in (1333, 1334, 1335):
        stair(x, T, z, 'east', '2층 계단')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '2층 계단 머리')
    if x in (2921, 2917): S(x, T + 4, 1334, GLOW, '계단 천장 빛')
    shell(x, x, T - 1, T + 4, 1332, 1336, '2층 계단 벽', yf=T)
# ============ 2층 ③ 별 책 서고 ============
room(2900, 2913, 1328, 1340, F2, 7, '서고', FL2)
for z in (1333, 1334, 1335): hollow(2914, 2914, 55, 57, z, z, '서고 들머리'); S(2914, F2, z, 'purple_terracotta', '서고 문턱')
STEPS.append(('서고 들머리', 2912, 55, 1334))
PAT = {'orange': ['#...#', '.....', '..#..', '#....', '...#.'],                  # 벽에 보이는 별자리(보는 사람 기준 왼쪽 위부터)
       'purple': ['.#...', '...#.', '#....', '..#..', '....#'],
       'cyan':   ['..#..', '#...#', '...#.', '.....', '.#...']}
KO = {'orange': '주황', 'purple': '보라', 'cyan': '청록'}
PIC = {'orange': [(2904 + i, 1327) for i in range(7)], 'purple': [(2910 - i, 1341) for i in range(7)], 'cyan': [(2899, 1340 - i) for i in range(7)]}     # 왼쪽 → 오른쪽(방 안에서 볼 때)
for k, cols in PIC.items():
    for i, (x, z) in enumerate(cols):
        for y in range(55, 62):
            e = i in (0, 6) or y in (55, 61)
            S(x, y, z, f'{k}_concrete' if e else (GLOW if PAT[k][60 - y][i - 1] == '#' else 'black_concrete'), f'③{KO[k]} 별자리')
LECT = {'purple': (2904, 55, 1334), 'cyan': (2907, 55, 1334), 'orange': (2910, 55, 1334)}
for k, (x, y, z) in LECT.items():
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1): S(x + dx, F2, z + dz, f'{k}_concrete' if abs(dx) + abs(dz) < 2 else 'deepslate_tiles', f'③{KO[k]} 책받침 둘레')
    S(x, y, z, 'lectern[facing=north,has_book=true,powered=false]', f'③{KO[k]} 독서대')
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
for k, L in PAGES.items(): assert len({tuple(p) for p in L}) == 6, k; ANS[k] = 1 + L.index(P_[k])      # 0 = 첫 쪽(안내), 1–6 = 그림
sign(2913, 57, 1332, 'west', ['벽의 별자리 셋', '독서대의 책 셋', '바닥 색과', '테두리 색이 짝']); sign(2913, 57, 1336, 'west', ['책을 넘겨', '벽과 똑같은', '그림이 있는 쪽을', '펴 두어라'])
sign(2913, 57, 1338, 'west', ['셋 다 맞으면', '서쪽 문이 열린다', '뒤집힌 그림에', '속지 마라'])
sign(2900, 57, 1332, 'east', ['가락 방 →', '책 셋을 맞히면', '열린다', ''])
for (x, z) in ((2902, 1330), (2907, 1330), (2912, 1330), (2902, 1338), (2907, 1338), (2912, 1338), (2902, 1334)): lamp(x, 61, z, '서고 등')
for (x0, z0) in ((2912, 1328), (2913, 1328), (2912, 1340), (2913, 1340), (2900, 1328), (2901, 1328)):
    for y in (55, 56, 57): S(x0, y, z0, 'bookshelf', '서고 책장')
STEPS += [('③주황 책 앞', 2910, 55, 1333), ('③청록 책 앞', 2907, 55, 1333), ('③보라 책 앞', 2904, 55, 1333)]
# ============ 2층 ④ 가락 방 ============
room(2886, 2895, 1318, 1333, F2, 7, '가락 방', FL2)
room(2896, 2898, 1329, 1331, F2, 3, '③→④ 통로', FL2); lamp(2897, 57, 1330, '통로 등')
door(3, 2899, 55, 1330, 'west', (2898, 56, 1331), 'west'); sign(2897, 56, 1331, 'north', INSIDE)
SCORE = (3, 1, 4, 2, 5, 3, 1)
for z in range(1319, 1334):
    for y in range(55, 62): S(2885, y, z, 'deepslate_tiles' if y != 58 else 'polished_deepslate', '④악보 바탕')
SCZ = [1332 - 2 * i for i in range(7)]
for i, z in enumerate(SCZ):
    for lv in range(1, 6): S(2885, 55 + lv, z, GLOW if SCORE[i] == lv else 'black_concrete', f'④악보 {i + 1}째')
    bulb(f'm{i}', 2885, 55, z, f'④{i + 1}째 등')
NOTE = {1: 5, 2: 8, 3: 10, 4: 12, 5: 15}                 # 높이 → 소리 블록 음(높을수록 높은 소리)
STN = {}                                                 # 높이: 소리 블록 칸
for lv, (x, z, fc, dx, dz) in {4: (2888, 1334, 'north', 1, 0), 1: (2892, 1334, 'north', 1, 0), 5: (2896, 1326, 'west', 0, -1), 2: (2896, 1321, 'west', 0, -1), 3: (2893, 1317, 'south', 1, 0)}.items():
    n = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0)}[fc]
    for a in (-1, 0, 1, 2):
        for y in range(55, 62): S(x + dx * a, y, z + dz * a, 'waxed_cut_copper' if a in (-1, 2) or y in (55, 61) else 'polished_deepslate', f'④소리 자리 {lv} 바탕')
    S(x, 56, z, 'packed_ice', f'④소리 자리 {lv} 받침(맑은 종소리)'); S(x, 57, z, f'note_block[instrument=chime,note={NOTE[lv]},powered=false]', f'④소리 블록 {lv}'); S(x, 58, z, 'cave_air', f'④소리 블록 {lv} 위 빈칸(비어야 소리남)')
    for q in range(1, 6): S(x + dx, 55 + q, z + dz, GLOW if q == lv else 'black_concrete', f'④소리 자리 {lv} 별 높이')
    button(f'n{lv}', x + n[0], 56, z + n[1], fc, f'④소리 단추 {lv}'); STN[lv] = (x, 57, z)
sign(2886, 57, 1333, 'north', ['서쪽 벽 = 악보', '왼쪽부터 차례로', '별의 높이가', '소리의 높이']); sign(2891, 57, 1333, 'north', ['단추 자리 다섯', '별 높이가 다르다', '악보와 같은 높이', '단추를 눌러라'])
sign(2895, 57, 1328, 'west', ['일곱 소리를', '차례로 맞히면', '북쪽 문이', '열린다']); sign(2895, 57, 1332, 'west', ['맞으면 악보 밑', '등이 하나씩 켜짐', '틀리면 다 꺼지고', '처음부터 다시'])
for (x, z) in ((2888, 1320), (2893, 1321), (2888, 1325), (2893, 1326), (2888, 1330), (2893, 1331)): lamp(x, 61, z, '가락 방 등')
STEPS += [('④가락 방 들머리', 2894, 55, 1330), ('④악보 앞', 2890, 55, 1326)]
# ============ 3층으로: 문4 → 계단 9단(동쪽) ============
room(2887, 2891, 1313, 1316, F2, 4, '문4 안', FL2); lamp(2889, 58, 1314, '문4 안 등')
door(4, 2888, 55, 1317, 'north', (2889, 56, 1316), 'north'); sign(2890, 56, 1316, 'north', INSIDE)
for x in range(2892, 2901):
    T = 54 - (x - 2892)
    for z in (1313, 1314, 1315):
        stair(x, T, z, 'west', '3층 계단')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '3층 계단 머리')
    if x in (2894, 2898): S(x, T + 4, 1314, GLOW, '계단 천장 빛')
    shell(x, x, T - 1, T + 4, 1312, 1316, '3층 계단 벽', yf=T)
# ============ 3층 별똥 묘실 ============
room(2904, 2916, 1308, 1322, F3, 7, '별똥 묘실', FL3)
room(2901, 2903, 1313, 1315, F3, 3, '묘실 통로', FL3); lamp(2902, 48, 1314, '통로 등')
CX, CZ = 2910, 1315                                      # 바닥에 박힌 별똥: 그을린 자국 + 별 조각
for x in range(2905, 2916):
    for z in range(1309, 1322):
        r = math.hypot(x - CX, z - CZ) + (h('c', x, z) % 3) * 0.4
        if r < 5: S(x, F3, z, 'smooth_basalt' if r > 3.2 else 'blackstone', '묘실 별똥 자국')
for (dx, dz, n) in ((0, 0, 4), (1, 0, 3), (0, 1, 2), (-1, 0, 2), (0, -1, 1), (1, 1, 1), (-1, -1, 1)):
    for i in range(1, n + 1): S(CX + dx, F3 + i, CZ + dz, GLOW if (dx, dz, i) in ((0, 0, 4), (1, 0, 2), (0, 1, 1), (-1, 0, 2)) else ('amethyst_block' if (dx + dz + i) % 2 else 'calcite'), '별똥')
S(CX, F3 + 5, CZ, 'amethyst_cluster[facing=up,waterlogged=false]', '별똥 끝'); S(CX + 1, F3 + 4, CZ, 'amethyst_cluster[facing=up,waterlogged=false]', '별똥 끝')
for (x, z) in ((2904, 1308), (2916, 1308), (2904, 1322), (2916, 1322)):
    for y in range(46, 53): S(x, y, z, 'polished_deepslate' if y in (46, 52) else 'amethyst_block' if y == 49 else 'tuff_bricks', '묘실 기둥')
for (x, z) in ((2907, 1311), (2913, 1311), (2907, 1319), (2913, 1319), (2910, 1309), (2910, 1321)): lamp(x, 52, z, '묘실 등')
for (x, z) in ((2915, 1312), (2915, 1318)): S(x, 46, z, 'candle[candles=4,lit=true,waterlogged=false]', '묘실 촛불')
CHESTS += [dict(곳='별똥 묘실 보물 상자 1', 키='gold', x=2916, y=46, z=1314, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_ingot', 8), (13, 'minecraft:golden_carrot', 8), (15, 'minecraft:amethyst_shard', 8)]),
           dict(곳='별똥 묘실 보물 상자 2(보물표)', 키='loot', x=2916, y=46, z=1316, 상태='chest[facing=west,type=single,waterlogged=false]', 보물표='minecraft:chests/simple_dungeon')]
sign(2904, 48, 1311, 'east', ['나가는 길 →', '사다리 맨 위', '레버를 당기면', '다락문이 열린다']); sign(2916, 48, 1315, 'west', ['별똥이', '떨어진 자리', '보물은', '누구나'])
STEPS += [('별똥 묘실', 2906, 46, 1314), ('보물 상자 앞', 2915, 46, 1315)]
# ============ 지름길: 묘실 서쪽 통로 → 사다리 18단 → 들머리 바닥 다락문 ============
room(2896, 2903, 1308, 1310, F3, 3, '지름길 통로', FL3); lamp(2899, 48, 1309, '지름길 등'); lamp(2902, 48, 1309, '지름길 등')
shell(2895, 2897, 49, 63, 1308, 1310, '사다리 굴 벽', yf=45)
for y in range(46, 64): S(2895, y, 1309, 'deepslate_tiles', '사다리 받침 벽'); S(2896, y, 1309, 'ladder[facing=east,waterlogged=false]', '지름길 사다리')
for y in range(49, 62): S(2897, y, 1309, 'sea_lantern' if y in (51, 56, 61) else 'deepslate_tiles', '사다리 굴 벽')
S(*LEV, 'lever[face=ceiling,facing=east,powered=false]', '다락문 레버(사다리 꼭대기 옆)'); S(2897, 62, 1309, 'deepslate_tiles', '레버 밑 막이')
for (a, b) in ((2898, 1309), (2897, 1308), (2897, 1310)): S(a, 63, b, 'deepslate_tiles', '레버 칸 벽')
STEPS.append(('지름길 사다리 밑', 2898, 46, 1309))
for c in CHESTS: S(c['x'], c['y'], c['z'], c['상태'], c['곳'])
for sg in SIGNS: S(sg['x'], sg['y'], sg['z'], sg['상태'], '표지')
for (x, y, z) in list(D):                                # 겉에서 바뀐 칸 위의 풀·낙엽 치움
    for yy in (y + 1, y + 2):
        if (x, yy, z) not in D and yy > G(x, z) and curn(x, yy, z) in SOFT: S(x, yy, z, 'air', '뜬 풀 치움')

# ======================= 공용 =======================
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
def attached(p, s): return add(p, 'up') if prop(s, 'face') == 'ceiling' else add(p, OPP[prop(s, 'facing')])
OPEN = {}
for dd in DOORS:
    for yy in (dd['y'], dd['y'] + 1): OPEN[(dd['x'], yy, dd['z'])] = D[(dd['x'], yy, dd['z'])].replace('open=false', 'open=true')
OPEN[TRAP] = D[TRAP].replace('open=false', 'open=true')
for k, p in LAMP.items(): OPEN[p] = BULB(True)
# 단추·레버·감지체가 힘을 주는 블록 둘레에 있는 장치(뜻하지 않은 작동 검사)
SENSE = ('waxed_copper_bulb', 'iron_door', 'iron_trapdoor', 'note_block'); PWR = {}
for p, s in D.items():
    if nm(s) in ('stone_button', 'lever'):
        b = attached(p, s); t = sorted({(nm(after(q)), q) for c in (p, b) for dn in DIRS for q in (add(c, dn),) if nm(after(q)) in SENSE})
        if t: PWR[str(p) + ' ' + WHY[p]] = t
for p in SENS:
    t = [q for dn in DIRS for q in (add(p, dn), add(add(p, 'down'), dn)) if nm(after(q)) in SENSE]
    if t: PWR['감지체 ' + str(p)] = t
# ======================= 빛 =======================
LIGHT = {'lantern': 15, 'sea_lantern': 15, 'ochre_froglight': 15, 'amethyst_cluster': 5, 'sculk_sensor': 1}
PASS = set(AIRS) | SOFT | {'ladder', 'candle', 'lantern', 'lever', 'iron_door', 'iron_trapdoor', 'chest', 'stone_button', 'amethyst_cluster', 'lectern', 'sculk_sensor', SIGN}
BXB, BYB, BZB = (2880, 2936), (40, 100), (1290, 1346)
def emit(s):
    n = nm(s)
    if n == 'candle' and 'lit=true' in s: return 3 * int(prop(s, 'candles'))
    if n == 'waxed_copper_bulb': return 15 if 'lit=true' in s else 0
    return LIGHT.get(n, 0)
def light_map(st=None):
    sh = (BXB[1] - BXB[0], BYB[1] - BYB[0], BZB[1] - BZB[0]); Lm = np.zeros(sh, np.int8); tr = np.zeros(sh, bool); q = collections.deque()
    for i in range(sh[0]):
        for j in range(sh[1]):
            for k in range(sh[2]):
                s = after((BXB[0] + i, BYB[0] + j, BZB[0] + k), st); n = nm(s); tr[i, j, k] = n in PASS or n.endswith(('_slab', '_stairs', '_wall')); e = emit(s)
                if e: Lm[i, j, k] = e; q.append((i, j, k))
    while q:
        i, j, k = q.popleft(); v = Lm[i, j, k] - 1
        if v <= 0: continue
        for (a, b, c) in DIRS.values():
            p, r, t = i + a, j + b, k + c
            if 0 <= p < sh[0] and 0 <= r < sh[1] and 0 <= t < sh[2] and tr[p, r, t] and Lm[p, r, t] < v: Lm[p, r, t] = v; q.append((p, r, t))
    return Lm
def lights(st=None, th=1):
    Lm = light_map(st); out = []; lo = collections.Counter()
    for p in D:
        if nm(after(p, st)) not in AIRS or p[1] >= G(p[0], p[2]) + 1: continue
        x, y, z = p
        if nm(after((x, y - 1, z), st)) in PASS: continue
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
chk['자작'] = sum('birch' in s for s in D.values()); chk['물 칸'] = sum('water' == nm(s) or 'waterlogged=true' in s for s in D.values()); chk['스컬크 비명체·촉매'] = sum(nm(s) in ('sculk_shrieker', 'sculk_catalyst') for s in D.values())
chk['자연 땅·빈칸·풀이 아닌 것을 바꾸는 칸'] = [(k, cur(*k), WHY.get(k)) for k in D if curn(*k) not in NATURAL | set(AIRS) | SOFT]
chk['샘 쪽(z1292 이북) 바뀐 칸'] = sum(k[2] <= 1292 for k in D)
def inE(k): return ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3]
chk['입구 둘레 밖 겉 땅 바뀐 칸'] = [k for k in D if k[1] >= G(k[0], k[2]) - 1 and not inE(k)]
chk['가장 얇은 덮개(입구 둘레 밖)'] = sorted(((G(k[0], k[2]) - k[1], k) for k in D if not inE(k)))[:3]
chk['바뀌는 칸에 닿은 물'] = [k for k in D for dn in DIRS if curn(*add(k, dn)) == 'water']
def solid(p, st=None): n = nm(after(p, st)); return n not in PASS | {'water'}
def support(st=None):
    out = []
    for p in D:
        s = after(p, st); n = nm(s)
        if (n in ('candle', 'lectern', 'amethyst_cluster') or (n == 'iron_door' and 'half=lower' in s)) and not solid(add(p, 'down'), st): out.append((p, n))
        if n == 'lantern' and not solid(add(p, 'up'), st): out.append((p, n))
        if n in ('ladder', SIGN, 'lever', 'stone_button') and not solid(attached(p, s), st): out.append((p, n, after(attached(p, s))))
        if n in AIRS and nm(after(add(p, 'up'), st)) in ('gravel', 'sand') + tuple(SOFT): out.append((add(p, 'up'), '떨어질·뜬 것'))
    return out
chk['받침 없는·떨어질 블록'] = support()
chk['서는 자리 문제'] = [s for s in STEPS if not (solid((s[1], s[2] - 1, s[3])) and all(nm(after((s[1], s[2] + i, s[3]))) in AIRS for i in (0, 1)))]
dk, lo = lights(DARK, 5); chk['서는 칸 빛 0(전구 다 꺼짐)'] = lights(DARK, 1)[0]; chk['서는 칸 빛 5 미만(전구 다 꺼짐)'] = [len(dk), dk[:12]]; chk['빛 분포'] = {str(k): lo[k] for k in sorted(lo)}
chk['단추·레버·감지체 힘이 닿는 장치'] = PWR
def width(s): return sum(9 if ord(c) > 0x2000 else 4 if c == ' ' else 3 if c in '.,·()' else 6 for c in s)
chk['표지 90px 넘는 줄'] = [(t, width(t)) for s in SIGNS for t in s['글'] if width(t) > 90]
# ======================= 동선(걷기) =======================
class W:
    def __init__(s, doors=(), trap=0):
        s.st = {}
        for dd in DOORS:
            if dd['번호'] in doors:
                for yy in (dd['y'], dd['y'] + 1): s.st[(dd['x'], yy, dd['z'])] = OPEN[(dd['x'], yy, dd['z'])]
        if trap: s.st[TRAP] = OPEN[TRAP]
    def free(s, p):
        t = after(p, s.st); n = nm(t)
        if n in ('iron_door', 'iron_trapdoor'): return 'open=true' in t
        return n in set(AIRS) | SOFT | {'ladder', 'candle', SIGN, 'lever', 'stone_button', 'amethyst_cluster', 'sculk_sensor'}
    def hard(s, p): return not s.free(p) and nm(after(p, s.st)) not in ('iron_door', 'iron_trapdoor', 'lantern')
    def lad(s, p): return nm(after(p, s.st)) == 'ladder' or (p == TRAP and TRAP in s.st)
    def stand(s, p): x, y, z = p; return s.free(p) and s.free((x, y + 1, z)) and (s.hard((x, y - 1, z)) or s.lad(p))
    def walk(s, a):
        seen = {a}; q = collections.deque([a])
        while q:
            x, y, z = q.popleft(); nbs = []
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for dy in (1, 0, -1, -2, -3):
                    p = (x + dx, y + dy, z + dz)
                    if dy == 1 and not s.free((x, y + 2, z)): continue
                    if s.stand(p) and all(s.free((p[0], yy, p[2])) for yy in range(p[1], y + 2)): nbs.append(p); break
            for dy in (1, -1):
                p = (x, y + dy, z)
                if (s.lad((x, y, z)) or s.lad((x, y - 1, z))) and s.free(p) and s.free((x, y + dy + 1, z)): nbs.append(p)
            for p in nbs:
                if p not in seen and BXB[0] <= p[0] < BXB[1] and 42 <= p[1] <= 97 and 1291 <= p[2] < 1345: seen.add(p); q.append(p)
        return seen
SP = {s[0]: tuple(s[1:]) for s in STEPS}; WK = {}
def reach(doors, a='입구 앞(바깥)', trap=0): R = W(doors, trap).walk(SP[a]); return [n for n, p in SP.items() if p in R]
AREA = {0: ['입구 앞(바깥)', '계단참', '들머리', '①홀 들머리', '①북쪽 단추 앞', '①남쪽 단추 앞', '①홀 문 앞'], 1: ['②단추판 앞'], 2: ['서고 들머리', '③주황 책 앞', '③청록 책 앞', '③보라 책 앞'], 3: ['④가락 방 들머리', '④악보 앞'], 4: ['별똥 묘실', '보물 상자 앞', '지름길 사다리 밑']}
for n in range(5):
    r = reach(range(1, n + 1)); want = [x for i in range(n + 1) for x in AREA[i]]; WK[f'문 {n}개 열림: 닿는 곳이 꼭 그만큼'] = sorted(r) == sorted(want) or sorted(set(r) ^ set(want))
WK['다른 문이 다 열려도 문k가 닫히면 그 너머 못 감'] = not any(set(reach([i for i in range(1, 5) if i != k])) & set(AREA[k]) for k in range(1, 5))
WK['묘실 → 바깥(다락문 엶, 문 넷 다 닫힘)'] = '입구 앞(바깥)' in reach((), '별똥 묘실', 1); WK['다락문 닫힘이면 사다리로 못 나감(레버로 엶)'] = '입구 앞(바깥)' not in reach((), '별똥 묘실')
WK['방마다 문 안쪽 단추 앞에 설 수 있음'] = all(W().stand((dd['안단추'][0], dd['안단추'][1] - 1, dd['안단추'][2])) for dd in DOORS)
WK['사다리 꼭대기에서 레버까지 칸'] = 1
chk['동선'] = WK
# 조용히 건너기 모델: 양털·돌·안전 바닥만 디딤. 뛰어내리는 곳은 양털·안전 바닥만(돌은 웅크려야 하므로 걷기만)
def fl(x, z): return 'A' if x in (2887, 2888, 2889, 2910, 2911) and 1319 <= z <= 1331 else CELLF.get((x, z))
def quiet(jump):
    q = collections.deque([(2888, 1325)]); seen = {(2888, 1325)}
    while q:
        x, z = q.popleft()
        for dx in range(-jump - 1, jump + 2):
            for dz in range(-jump - 1, jump + 2):
                n = (x + dx, z + dz); k = fl(*n)
                if n in seen or k in (None, 'K') or (dx, dz) == (0, 0): continue
                if max(abs(dx), abs(dz)) > 1 and (math.hypot(max(abs(dx) - 1, 0), max(abs(dz) - 1, 0)) > jump or k not in 'WA'): continue
                seen.add(n); q.append(n)
    return seen
chk['조용히 건너기'] = {}
for j in (0, 1, 2, 3):
    r = quiet(j); chk['조용히 건너기'][f'빈틈 {j}칸까지 뛰기'] = dict(북단추=any(math.hypot(x - 2899, z - 1319) <= 3 for x, z in r if x >= 2890), 남단추=any(math.hypot(x - 2900, z - 1331) <= 3 for x, z in r if x >= 2890), 문앞=(2911, 1325) in r)
def solve(init): return [c for c in range(512) if all((init[i] + sum((c >> p) & 1 for p in range(9) if i in nb(p))) % 2 for i in range(9))]
chk['② 풀이(단추 1–9, 해가 하나뿐이어야)'] = [[p + 1 for p in range(9) if c >> p & 1] for c in solve(INIT)]; chk['② 처음 켜진 전구'] = [i + 1 for i in range(9) if INIT[i]]
chk['③ 답 쪽(책에 적힌 쪽 번호)'] = {KO[k]: v + 1 for k, v in ANS.items()}; chk['④ 가락(높이)'] = SCORE
chk['메모'] = NOTES
fixes = [dict(x=k[0], y=k[1], z=k[2], 전=cur(*k), 후='minecraft:' + s, 무엇=WHY.get(k, '')) for k, s in sorted(D.items()) if cur(*k).replace('minecraft:', '') != s]
chk['바뀌는 칸'] = len(fixes); chk['리전'] = sorted({f"r.{f['x'] >> 9}.{f['z'] >> 9}.mca" for f in fixes}); chk['청크'] = len({(f['x'] >> 4, f['z'] >> 4) for f in fixes}); chk['범위'] = [[min(f[a] for f in fixes), max(f[a] for f in fixes)] for a in 'xyz']
chk['바뀌는 칸의 지금 블록'] = collections.Counter(curn(f['x'], f['y'], f['z']) for f in fixes).most_common()
chk['던전 상자 위 땅 최소 높이'] = int(min(G(x, z) for x in range(2884, 2932) for z in range(1302, 1343)))
def J(n, o, i=None): json.dump(o, open(os.path.join(HERE, n), 'w', encoding='utf8'), ensure_ascii=False, indent=i, default=str)
J('던전5_칸.json', dict(칸=fixes, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS)); J('던전5_검사.json', chk, 1); J('던전5_열림.json', {f'{k[0]},{k[1]},{k[2]}': v for k, v in OPEN.items()})
J('던전5_장치.json', dict(문=DOORS, 단추=BTN, 등=LAMP, 전구처음=INIT, 전구풀이=[p for p in PRESS], 전구이웃=[nb(i) for i in range(9)], 독서대=LECT, 쪽그림=PAGES, 쪽답=ANS, 색이름=KO, 가락=SCORE, 음=NOTE, 소리블록=STN, 감지체=SENS, 레버=LEV, 다락문=TRAP, 돌아감=BACK, 지도=MAP,
                          촛불=[p for p in D if nm(D[p]) == 'candle']), 1)
print(json.dumps(chk, ensure_ascii=False, indent=1, default=str)[:12000])
