r"""16-0 던전새 7호 '버려진 섬 밀수굴' — 얽힌 지하 맵(3층). 바탕 = 옛 7호를 땅으로 되돌린 것(기반.py).
가운데 장치 = 수레 선로 지도: 승강장 하나에서 레버 셋으로 '화물 창고 종점'(2층, 내리막) · '망루 종점'(1층) · 막힌 길 여섯.
퍼즐: ① 수레 선로 ② 통 화물(→ 열쇠 방 문) ③ 신호등 색(망루 깃발 → 숨은 창고 문) ④ 박자 낙하 ⑤ 잠긴 상자 + 인장(→ 금고)
지름길(한쪽에서만 처음 엶): 창고→갈래 굴 문, 열쇠 방→주점 술통 문, 부두→숨은 창고 밧줄 사다리, 금고 앞방→들머리 돌음 계단.
떨어지는 길: 박자 낙하(낙하 방→물웅덩이), 잠수(부두→가라앉은 배, 물속 덮개는 부두 쪽에서만 열림).
층(걷는 높이): 1층 64(선로 마당 60), 2층 54(낙하 방 55), 3층 43.
python -I -X utf8 설계7.py → 던전새7_칸.json, 던전새7_검사.json, 던전새7_장치.json"""
import os, sys, json, hashlib, collections, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', '소재다시'))
import jarchk
from 기반 import cur, base, basen, curn, G, OLD, NATURAL, AIRS, PLANT, nm as nm0
D = {}; WHY = {}; NOTES = []
def h(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:6], 16)
def S(x, y, z, st, why=''):
    D[(x, y, z)] = st
    if why: WHY[(x, y, z)] = why
def soft_base(p): return basen(*p) in NATURAL or basen(*p) in AIRS or basen(*p) in PLANT
def wall(x, y, z, yf):
    if y <= yf + 1: return 'stone_bricks'
    r = h(x // 2, y, z // 2) % 12
    return 'cobblestone' if r < 4 else 'mossy_cobblestone' if r == 4 else 'cracked_stone_bricks' if r == 5 else 'stone_bricks'
def shell(x0, x1, y0, y1, z0, z1, why='벽', yf=None, top='spruce_planks'):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or y in (y0, y1) or z in (z0, z1)) and (x, y, z) not in D and soft_base((x, y, z)) and y < G(x, z) - 1:
                    S(x, y, z, top if (y == y1 and top) else wall(x, y, z, y0 if yf is None else yf), why)
def hollow(x0, x1, y0, y1, z0, z1, why='방'):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1): S(x, y, z, 'cave_air', why)
def FL(band, fill): return lambda x, z, x0, x1, z0, z1: band if x in (x0, x1) or z in (z0, z1) else fill
FL1 = FL('waxed_cut_copper', 'spruce_planks'); FL2 = FL('waxed_weathered_cut_copper', 'spruce_planks'); FL3 = FL('waxed_oxidized_cut_copper', 'stone_bricks'); FY = FL('waxed_cut_copper', 'cobblestone')
FD = FL('stripped_spruce_wood[axis=y]', 'spruce_planks')
def room(x0, x1, z0, z1, yf, h_, why, floor=None, ribs=(), top='spruce_planks'):
    shell(x0 - 1, x1 + 1, yf, yf + h_ + 1, z0 - 1, z1 + 1, why + ' 벽', top=top); hollow(x0, x1, yf + 1, yf + h_, z0, z1, why)
    if floor:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): S(x, yf, z, floor(x, z, x0, x1, z0, z1), why + ' 바닥')
    for rx in ribs:                                                              # 갱목: 벽 속 기둥과 천장 들보
        for z in (z0 - 1, z1 + 1):
            for y in range(yf + 1, yf + h_ + 1):
                if WHY.get((rx, y, z), '').endswith('벽'): S(rx, y, z, 'spruce_log[axis=y]', why + ' 갱목 벽')
        for z in range(z0, z1 + 1):
            if WHY.get((rx, yf + h_ + 1, z), '').endswith('벽') or (rx, yf + h_ + 1, z) not in D: S(rx, yf + h_ + 1, z, 'stripped_spruce_log[axis=z]', why + ' 들보 벽')
LANT = 'waxed_copper_lantern[hanging=true,waterlogged=false]'; LANT3 = 'waxed_oxidized_copper_lantern[hanging=true,waterlogged=false]'; SOUL = 'soul_lantern[hanging=true,waterlogged=false]'; SIGN = 'spruce_wall_sign'
CHESTS = []; SIGNS = []; STEPS = []
def sign(x, y, z, facing, lines): st = f'{SIGN}[facing={facing},waterlogged=false]'; S(x, y, z, st, '표지'); SIGNS.append(dict(x=x, y=y, z=z, 상태=st, 글=lines))
def lamp(x, y, z, why='등', st=LANT): S(x, y, z, st, why)
def stairs(f, wl='false'): return f'stone_brick_stairs[facing={f},half=bottom,shape=straight,waterlogged={wl}]'
def pile(cells, y0, pal, why):
    for (x, z, n) in cells:
        for y in range(y0, y0 + n): S(x, y, z, pal[h(x, y, z) % len(pal)], why)
BALE, WOOD = 'hay_block[axis=y]', 'stripped_spruce_wood[axis=y]'
def step(n, x, y, z): STEPS.append((n, x, y, z))

# ===================== 지상 입구: 언덕 비탈의 돌 테(z=4403 거울 대칭) =====================
ZC = 4403; EZ = (ZC - 1, ZC, ZC + 1); ENT = (2952, 2969, ZC - 5, ZC + 5)
RIM = ('stone_bricks', 'mossy_stone_bricks', 'cobblestone', 'mossy_cobblestone')
for x in range(2953, 2965):                                                      # 입구 둘레 풀 걷기
    for z in range(ZC - 5, ZC + 6):
        for y in range(G(x, z) + 1, G(x, z) + 4):
            if basen(x, y, z) in PLANT: S(x, y, z, 'air', '입구 둘레 풀 걷음')
for i, x in enumerate(range(2957, 2966)):                                        # 첫 계단 9단(동쪽으로 내려감)
    T = 81 - i
    for z in EZ:
        S(x, T, z, stairs('west'), '입구 계단 1')
        for y in range(T + 1, T + 4):
            if y <= G(x, z) or basen(x, y, z) not in AIRS: S(x, y, z, 'cave_air' if y < G(x, z) - 1 else 'air', '입구 계단 1 머리')
    shell(x, x, T - 1, T + 4, ZC - 2, ZC + 2, '입구 계단 1 벽', yf=T, top=None)
for x in range(2957, 2962):                                                      # 돌 테(땅에 반쯤 묻힘), 재질은 거울 자리끼리 같게
    for z in (ZC - 2, ZC + 2):
        for y in range(min(81 - (x - 2957), G(x, z)) - 1, 83): S(x, y, z, RIM[h(x, y, abs(z - ZC)) % 4] if y > 79 else 'stone_bricks', '입구 돌 테')
for x in range(2957, 2961):
    for z in EZ:
        for y in (82, 83, 84):
            if basen(x, y, z) not in AIRS and (x, y, z) not in D: S(x, y, z, 'air', '입구 구멍 위')
for z in EZ:
    for y in (81, 82): S(2961, y, z, 'stone_bricks' if y == 81 else 'chiseled_stone_bricks', '입구 윗돌')
    S(2956, 81, z, 'mossy_cobblestone' if z == ZC else 'cobblestone', '입구 문턱')
    if basen(2956, 82, z) not in AIRS: S(2956, 82, z, 'air', '입구 문턱 위')
for x in (2958, 2959, 2960):                                                     # 양쪽으로 젖힌 뚜껑문
    S(x, 83, ZC - 2, 'spruce_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]', '열린 뚜껑문'); S(x, 83, ZC + 2, 'spruce_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]', '열린 뚜껑문')
for z in (ZC - 2, ZC + 2):
    for y in (83, 84, 85): S(2961, y, z, 'spruce_log[axis=y]', '짐틀 기둥')
for z in range(ZC - 3, ZC + 4): S(2961, 86, z, 'stripped_spruce_log[axis=z]', '짐틀 들보')
S(2961, 85, ZC, 'iron_chain[axis=y,waterlogged=false]', '짐틀 사슬'); S(2961, 84, ZC, LANT, '입구 등')
sign(2960, 82, ZC, 'west', ['버려진 섬', '밀수굴', '↓ 내려가는 길', ''])
for (x, s) in ((2957, BALE), (2958, 'spruce_planks')):
    for z in (ZC - 3, ZC + 3): S(x, G(x, z) + 1, z, s, '입구 짐(양쪽 같게)')
step('입구 앞(바깥)', 2955, G(2955, ZC) + 1, ZC)
room(2966, 2968, ZC - 1, ZC + 7, 72, 4, '계단참', FL1); lamp(2967, 76, ZC, '계단참 등'); lamp(2967, 76, ZC + 6, '계단참 등')
hollow(2965, 2965, 74, 76, ZC - 1, ZC + 1, '입구 계단 1 머리')
Z2 = (ZC + 5, ZC + 6, ZC + 7)                                                    # 둘째 계단 9단(서쪽으로) → 들머리
for i, x in enumerate(range(2965, 2956, -1)):
    T = 72 - i
    for z in Z2:
        S(x, T, z, stairs('east'), '입구 계단 2')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '입구 계단 2 머리')
    shell(x, x, T - 1, T + 4, Z2[0] - 1, Z2[2] + 1, '입구 계단 2 벽', yf=T)
for (x, y, z) in ((2963, 78, ZC), (2963, 73, ZC + 6), (2959, 69, ZC + 6)): lamp(x, y, z, '계단 등')
step('계단참', 2967, 73, ZC + 3)

# ===================== 1층 =====================
room(2945, 2956, 4407, 4417, 63, 4, '들머리', FL1, ribs=(2950,))
step('들머리', 2953, 64, 4412)
for (x, z) in ((2947, 4409), (2953, 4409), (2947, 4415), (2953, 4415)): lamp(x, 67, z, '들머리 등')
sign(2956, 65, 4413, 'west', ['밀수굴 지도', '북: 선로 마당', '남: 밀수꾼 주점', '맨 끝 금고에 증표']); sign(2945, 65, 4407, 'south', ['↑ 선로 마당', '수레를 타면', '굴 곳곳에 닿는다', ''])
sign(2952, 65, 4417, 'north', ['↓ 밀수꾼 주점', '지하실 계단은', '갈래 굴로', ''])
room(2946, 2948, 4400, 4406, 63, 3, '마당 통로', FL1); lamp(2947, 66, 4403, '통로 등')
room(2949, 2951, 4418, 4421, 63, 3, '주점 통로', FL1); lamp(2950, 66, 4419, '통로 등')
# ---- ① 선로 마당(가운데 장치)
room(2916, 2950, 4380, 4399, 59, 7, '선로 마당', FY, ribs=(2922, 2930, 2938, 2946))
for x in range(2916, 2951):                                                      # 남쪽 난간마루(걷는 64)
    for z in range(4396, 4400):
        for y in (60, 61, 62): S(x, y, z, 'stone_bricks', '난간마루 밑')
        S(x, 63, z, FL1(x, z, 2916, 2950, 4396, 4399), '난간마루 바닥')
hollow(2946, 2948, 64, 66, 4400, 4400, '마당 통로')
STX = (2946, 2947, 2948)
J = [dict(n='붉은', c='red', p=(2925, 60, 4392), 곧게='east_west', 꺾어='north_west', L=(2925, 65, 4396)),
     dict(n='노란', c='yellow', p=(2932, 60, 4385), 곧게='east_west', 꺾어='south_west', L=(2932, 65, 4396)),
     dict(n='푸른', c='blue', p=(2940, 60, 4389), 곧게='east_west', 꺾어='north_west', L=(2940, 65, 4396))]
LX = {j['L'][0] for j in J}
for x in range(2916, 2951):
    if x not in STX and x not in LX:
        S(x, 64, 4396, f'spruce_fence[east={"false" if x + 1 in STX or x + 1 in LX or x == 2950 else "true"},north=false,south=false,waterlogged=false,west={"false" if x - 1 in STX or x - 1 in LX or x == 2916 else "true"}]', '난간')
for x in STX:
    for k, y in enumerate((63, 62, 61, 60)):
        S(x, y, 4396 - k, stairs('south'), '마당 계단')
        for yy in range(60, y): S(x, yy, 4396 - k, 'stone_bricks', '마당 계단 밑')
        for yy in range(y + 1, 67): S(x, yy, 4396 - k, 'cave_air', '마당 계단 머리')
RY = 60; RAIL = {}; UNDER = {}; E_, N_ = 'east_west', 'north_south'
def rail(x, z, shape, y=RY): RAIL[(x, y, z)] = f'rail[shape={shape},waterlogged=false]'
def prail(x, z, shape, on, y=RY): RAIL[(x, y, z)] = f'powered_rail[powered={str(on).lower()},shape={shape},waterlogged=false]'; UNDER[(x, y - 1, z)] = 'redstone_block' if on else 'polished_andesite'
for x in range(2920, 2931): rail(x, 4392, E_)                                     # 승강장 줄 + 붉은 곧게(막힘)
for z in range(4386, 4392): rail(2925, z, N_)                                    # 붉은 꺾어 → 북
rail(2925, 4385, 'south_east')
for x in range(2926, 2938): rail(x, 4385, E_)                                    # 노란 곧게(막힘)
for z in (4386, 4387, 4388): rail(2932, z, N_)                                   # 노란 꺾어 → 남
rail(2932, 4389, 'north_east')
for x in range(2933, 2953): rail(x, 4389, E_)                                    # 푸른 곧게 → 창고 내리막
for i, x in enumerate(range(2953, 2959)): rail(x, 4389, 'ascending_west', 59 - i)
for x in range(2959, 2972): rail(x, 4389, E_, 54)
rail(2972, 4389, 'south_west', 54)
for z in range(4390, 4399): rail(2972, z, N_, 54)
for z in range(4383, 4389): rail(2940, z, N_)                                    # 푸른 꺾어 → 망루
rail(2940, 4382, 'south_east')
for x in range(2941, 2973): rail(x, 4382, E_)
ST = (2919, RY, 4392); END_S = (2972, 54, 4399); END_L = (2973, RY, 4382)
prail(*ST[::2], E_, False); prail(2972, 4399, N_, False, 54); prail(2973, 4382, E_, False)
for (x, z, s) in ((2922, 4392, E_), (2930, 4392, E_), (2925, 4388, N_), (2928, 4385, E_), (2937, 4385, E_), (2936, 4389, E_), (2945, 4389, E_), (2950, 4389, E_),
                  (2940, 4386, N_), (2945, 4382, E_), (2952, 4382, E_), (2959, 4382, E_), (2966, 4382, E_)): prail(x, z, s, True)
for (x, z) in ((2964, 4389), (2969, 4389)): prail(x, z, E_, True, 54)
prail(2972, 4394, N_, True, 54)
STOPS = [(2918, RY, 4392), (2931, RY, 4392), (2938, RY, 4385), (2972, 54, 4400), (2974, RY, 4382)]
# 선로 굴(망루): 마당 동벽 → 망루 앞방
room(2951, 2974, 4381, 4383, 59, 3, '망루 선로 굴', FY)
for x in range(2954, 2974, 6): lamp(x, 62, 4381 if x % 12 else 4383, '망루 선로 굴 등')
# 창고 내리막 굴
def yr(x): return 60 if x <= 2952 else 59 - (x - 2953) if x <= 2958 else 54
for x in range(2951, 2969):
    y0 = yr(x); shell(x, x, y0 - 1, y0 + 4, 4387, 4391, '창고 선로 굴 벽', yf=y0 - 1)
for x in range(2951, 2969):
    y0 = yr(x)
    for z in (4388, 4389, 4390):
        S(x, y0 - 1, z, 'cobblestone' if z != 4389 else 'stone_bricks', '창고 선로 굴 바닥')
        for y in range(y0, y0 + 3): S(x, y, z, 'cave_air', '창고 선로 굴')
    if x > 2952 and x <= 2959:
        for z in (4388, 4389, 4390):
            for y in range(y0 + 3, yr(x - 1) + 3): S(x, y, z, 'cave_air', '창고 선로 굴')
room(2969, 2975, 4388, 4400, 53, 3, '창고 종점', FY)
for x in range(2954, 2969, 5): lamp(x, max(yr(x), yr(x - 1)) + 2, 4388 if x % 2 else 4390, '창고 선로 굴 등')
for p in STOPS: S(*p, 'chiseled_stone_bricks', '선로 끝막이')
for p, s in list(RAIL.items()) + list(UNDER.items()): S(*p, s, '선로' if 'rail' in s else '동력 선로 밑')
for j in J:
    x, y, z = j['p']; S(x, y - 1, z, j['c'] + '_concrete', f'갈림 {j["n"]} 바닥'); lx, ly, lz = j['L']
    S(lx, 64, lz, j['c'] + '_concrete', f'{j["n"]} 레버 받침'); S(lx, ly, lz, 'lever[face=floor,facing=north,powered=false]', f'{j["n"]} 갈림 레버')
    sign(lx, 64, lz + 1, 'south', [f'{j["n"]} 갈림', '끔 = 곧게', '켬 = 꺾어', '(밑 선로를 보라)'])
sign(2932, 60, 4392, 'east', ['막힌 길', '부딪혀', '되돌아간다', '']); sign(2939, 60, 4385, 'east', ['막힌 길', '부딪혀', '되돌아간다', ''])
sign(2944, 65, 4399, 'north', ['선로 지도', '푸른 등: 화물 창고', '초록 테: 망루', '다른 길은 막혔다']); sign(2936, 65, 4399, 'north', ['수레가 떠나면', '선로는 잠긴다', '돌아온 뒤에', '레버를 바꿔라'])
sign(2916, 61, 4393, 'east', ['수레 승강장', '타면 3초 뒤', '저절로 떠난다', '내리기: 웅크리기']); S(2916, 62, 4392, 'waxed_copper_bulb[lit=true,powered=false]', '승강장 등')
for z in (4388, 4390):                                                           # 굴 어귀 표식: 창고 = 푸른 등, 망루 = 초록(구리 녹)
    lamp(2950, 66, z, '창고 굴 어귀 푸른 등', SOUL)
lamp(2950, 66, 4381, '망루 굴 어귀 등'); lamp(2950, 66, 4383, '망루 굴 어귀 등')
for y in (60, 61, 62, 63):
    for z in (4387, 4391): S(2951, y, z, 'waxed_oxidized_cut_copper' if y < 63 else 'waxed_oxidized_cut_copper', '창고 굴 어귀 푸른 테')
    for z in (4380, 4384): S(2951, y, z, 'waxed_weathered_cut_copper', '망루 굴 어귀 초록 테')
step('선로 마당 난간마루', 2944, 64, 4398); step('수레 승강장', 2919, 60, 4393); step('선로 마당 바닥', 2944, 60, 4394)
for x in (2918, 2926, 2934, 2942, 2949):
    for z in (4383, 4391): lamp(x, 66, z, '마당 등')
for x in (2919, 2927, 2935, 2943): lamp(x, 66, 4398, '난간마루 등')
pile(((2917, 4381, 2), (2918, 4381, 1), (2917, 4382, 1), (2949, 4381, 1), (2917, 4395, 1), (2944, 4392, 1), (2928, 4395, 1)), 60, ('spruce_planks', 'cobblestone', WOOD), '마당 짐')
for x in range(2934, 2938):                                                      # 마당 바닥 창살 → 밑 갈래 굴이 보임
    for z in range(4392, 4396): S(x, 59, z, 'waxed_copper_grate', '마당 바닥 창살(갈래 굴이 보임)')
step('창고 종점', 2971, 54, 4398)
sign(2973, 55, 4400, 'north', ['수레를 타고', '종점에 닿으면', '철문이 열린다', '(걸어오면 안 됨)']); lamp(2970, 56, 4394, '종점 등'); lamp(2974, 56, 4391, '종점 등')
# ---- 망루(곁가지): 수레로만 처음 열림. 숨은 창고 신호 깃발
room(2976, 2988, 4378, 4390, 59, 5, '바다 망루 굴', FL1, ribs=(2982,))
step('망루 종점', 2972, 60, 4381); step('바다 망루', 2982, 60, 4385)
FLAG = [('blue', '푸른'), ('red', '붉은'), ('yellow', '노란')]
for i, (c, n) in enumerate(FLAG):
    for y in (62, 63): S(2989, y, 4383 + i, c + '_wool', '신호 깃발')
sign(2988, 61, 4384, 'west', ['숨은 창고 신호', '왼쪽부터 이 색', '주점 등을', '똑같이 맞춰라']); sign(2988, 61, 4383, 'west', ['밀수꾼 망루', '배가 오면', '깃발로 알렸다', ''])
sign(2974, 61, 4383, 'west', ['수레로 와야', '망루 문이 열린다', '', ''])
for (x, z) in ((2978, 4380), (2986, 4380), (2978, 4388), (2986, 4388)): lamp(x, 64, z, '망루 등')
pile(((2988, 4378, 2), (2987, 4378, 1), (2988, 4390, 1), (2977, 4390, 2)), 60, ('spruce_planks', BALE, WOOD), '망루 짐')
# ---- 밀수꾼 주점
room(2940, 2956, 4422, 4434, 63, 4, '밀수꾼 주점', FD, ribs=(2945, 2951))
step('밀수꾼 주점', 2948, 64, 4428)
for (x, z) in ((2943, 4424), (2949, 4424), (2954, 4424), (2943, 4432), (2949, 4432), (2954, 4432)): lamp(x, 67, z, '주점 등')
for x in range(2944, 2953): S(x, 64, 4431, 'spruce_planks' if x not in (2944, 2952) else 'stripped_spruce_wood[axis=y]', '주점 계산대')
for (x, z) in ((2945, 4426), (2952, 4426)): S(x, 64, z, 'barrel[facing=up,open=false]', '주점 술통 탁자'); S(x, 65, z, 'spruce_slab[type=bottom,waterlogged=false]', '주점 술통 탁자')
for (x, z) in ((2941, 4434), (2942, 4434), (2941, 4433), (2955, 4434), (2954, 4434), (2955, 4433)): S(x, 64, z, 'barrel[facing=up,open=false]', '주점 술통(장식)')
for z in (4426, 4428):                                                           # 서벽 술통 무더기(가운데가 숨은 문)
    for y in (64, 65): S(2940, y, z, 'barrel[facing=east,open=false]', '주점 술통 무더기')
S(2940, 66, 4427, 'barrel[facing=east,open=false]', '주점 술통 무더기')
BARD = [(2939, 64, 4427), (2939, 65, 4427)]
sign(2956, 65, 4423, 'west', ['밀수꾼 주점', '창고 문 신호등', '단추로 색을 바꿔', '망루 신호대로']); sign(2956, 65, 4431, 'west', ['→ 숨은 창고 문', '신호등 셋이 맞으면', '열린다', ''])
CL = [(2957, 66, 4424), (2957, 66, 4425), (2957, 66, 4426)]; CCOL = ['red', 'yellow', 'blue', 'lime']; CODE = [2, 0, 1]; C0 = 3
for p in CL: S(*p, CCOL[C0] + '_concrete', '신호등'); S(p[0], p[1] + 1, p[2], 'sea_lantern', '신호등 빛'); S(p[0] - 1, p[1] - 1, p[2], 'stone_button[face=wall,facing=west,powered=false]', '신호등 단추')
# 지하실 계단(→ 2층 갈래 굴)
for i in range(10):
    z = 4421 - i; T = 63 - i
    for x in (2941, 2942, 2943):
        S(x, T, z, stairs('south'), '지하실 계단')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '지하실 계단 머리')
    shell(2940, 2944, T - 1, T + 4, z, z, '지하실 계단 벽', yf=T)
room(2941, 2943, 4399, 4411, 53, 3, '지하실 굴', FL2)
lamp(2942, 66, 4420, '지하실 계단 등'); lamp(2942, 61, 4415, '지하실 계단 등'); lamp(2942, 56, 4405, '지하실 굴 등')
sign(2944, 65, 4422, 'south', ['지하실 계단', '↓ 갈래 굴', '(2층)', ''])
# ---- 숨은 창고(곁가지): 신호등 문 → 밧줄 사다리로 부두
room(2958, 2963, 4428, 4430, 63, 3, '숨은 창고 통로', FL1); room(2961, 2963, 4431, 4437, 63, 3, '숨은 창고 통로', FL1); lamp(2960, 66, 4429, '통로 등'); lamp(2962, 66, 4434, '통로 등')
room(2962, 2976, 4438, 4450, 63, 4, '숨은 창고', FL1, ribs=(2969,))
step('숨은 창고', 2968, 64, 4444)
for (x, z) in ((2964, 4440), (2972, 4440), (2964, 4448), (2972, 4448)): lamp(x, 67, z, '숨은 창고 등')
pile(((2962, 4450, 3), (2963, 4450, 2), (2962, 4449, 2), (2976, 4450, 3), (2975, 4450, 1), (2976, 4449, 2), (2976, 4438, 2), (2962, 4438, 1)), 64, ('spruce_planks', BALE, WOOD, 'barrel[facing=up,open=false]'), '숨은 창고 짐')
ROPE = (2973, 63, 4441); LEVR = (2972, 62, 4441)
sign(2974, 65, 4441, 'west', ['밧줄 사다리', '밑 부두에서만', '열린다', '']) if False else None
CHESTS.append(dict(곳='숨은 창고 상자', 키='stash', x=2969, y=64, z=4450, 상태='chest[facing=north,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_nugget', 9, None), (15, 'minecraft:cooked_cod', 4, None)]))
sign(2970, 65, 4450, 'north', ['밀수꾼 몫', '나눠 가져라', '바닥 뚜껑은', '밑에서 연다'])

# ===================== 2층 =====================
room(2926, 2942, 4386, 4398, 53, 5, '갈래 굴', FL2, ribs=(2930, 2938))
step('갈래 굴', 2933, 54, 4396)
for (x, z) in ((2928, 4388), (2940, 4388), (2928, 4397), (2940, 4397)): lamp(x, 58, z, '갈래 굴 등')
lamp(2933, 58, 4393, '갈래 굴 창살 옆 등'); lamp(2938, 58, 4394, '갈래 굴 창살 옆 등')
sign(2933, 55, 4386, 'south', ['갈래 굴', '서: 낙하 방', '남: 열쇠 방(잠김)', '동: 화물 창고']); sign(2926, 55, 4398, 'north', ['열쇠 방 문', '창고의 통 셋이', '맞으면 열린다', ''])
# 낙하 방(③ 박자) — 갈래 굴 서쪽, 한 단 위
room(2914, 2924, 4384, 4398, 54, 4, '낙하 방', FL2, ribs=(2919,))
for z in (4390, 4391, 4392):
    S(2925, 54, z, stairs('west'), '낙하 방 들목 계단')
    for y in (55, 56, 57): S(2925, y, z, 'cave_air', '낙하 방 들목')
step('③뛰는 곳', 2920, 55, 4389)
HX, HZ_ = (2917, 2918), (4389, 4390); GATE = [52, 49, 46]; GC = (2918, 55, 4389)
shell(2916, 2919, 44, 53, 4388, 4391, '낙하 굴 벽', yf=40, top=None)
for x in range(2916, 2920):                                                      # 물웅덩이 방 안에 매달린 굴 벽(Y44–47)
    for z in range(4388, 4392):
        if (x, z) not in [(a, b) for a in HX for b in HZ_]:
            for y in range(44, 48): S(x, y, z, 'stone_bricks', '낙하 굴 벽(매달림)')
def plate(x, op): return f'iron_trapdoor[facing={"east" if x == HX[0] else "west"},half=bottom,open={str(op).lower()},powered=false,waterlogged=false]'
for y in range(44, 55):
    for x in HX:
        for z in HZ_: S(x, y, z, plate(x, False) if y in GATE else 'cave_air', '다락문' if y in GATE else '낙하 굴')
BULB = [[(2913, y, z) for z in HZ_] for y in (57, 56, 55)]
for i, g in enumerate(BULB):
    for p in g: S(*p, 'waxed_copper_bulb[lit=false,powered=false]', f'박자 등 {i + 1}')
for (x, z) in ((2915, 4385), (2923, 4385), (2915, 4397), (2923, 4397)): lamp(x, 58, z, '낙하 방 등')
sign(2914, 56, 4388, 'east', ['등 셋 =', '밑 다락문 셋', '켜짐 = 열림', '']); sign(2914, 56, 4391, 'east', ['등 셋이 다', '켜지는 순간', '구멍으로', '뛰어내려라'])
sign(2924, 56, 4387, 'west', ['밑은 깊은 물', '다치지 않는다', '닫힌 문에 걸리면', '여기로 돌아온다']); sign(2924, 56, 4394, 'west', ['금고 열쇠를', '먼저 챙겨라', '(열쇠 방)', ''])
for x in range(2920, 2923):                                                      # 바닥 창살 → 밑 물웅덩이 방이 보임
    for z in range(4394, 4397): S(x, 54, z, 'waxed_copper_grate', '낙하 방 바닥 창살(물웅덩이가 보임)')
shell(2919, 2923, 48, 53, 4393, 4397, '창살 우물 벽', top=None); hollow(2920, 2922, 48, 53, 4394, 4396, '창살 우물')
# 열쇠 방(D1 잠김: ② 통)
room(2926, 2928, 4400, 4419, 53, 3, '열쇠 방 굴', FL2); lamp(2927, 56, 4405, '굴 등'); lamp(2927, 56, 4414, '굴 등')
room(2914, 2928, 4420, 4430, 53, 4, '열쇠 방', FL2, ribs=(2918, 2924))
step('열쇠 방', 2921, 54, 4425)
for (x, z) in ((2916, 4422), (2921, 4422), (2926, 4422), (2916, 4428), (2921, 4428), (2926, 4428)): lamp(x, 57, z, '열쇠 방 등')
KEYC = '"minecraft:item_name":"녹슨 금고 열쇠","minecraft:lore":["맨 아래층 잠긴 상자의 열쇠","손에 들고 상자를 연다","굴을 나가면 사라진다"],"minecraft:max_stack_size":1,"minecraft:custom_data":{bt_d7:1b,bt_k7:1b}'
CHESTS.append(dict(곳='열쇠 상자', 키='key', x=2914, y=54, z=4425, 상태='chest[facing=east,type=single,waterlogged=false]', Items=[(13, 'minecraft:trial_key', 1, KEYC)]))
sign(2914, 55, 4424, 'east', ['금고 열쇠', '꼭 챙겨라', '맨 아래층에서', '쓴다']); sign(2914, 55, 4426, 'east', ['다음은', '갈래 굴 서쪽', '박자 낙하', ''])
pile(((2914, 4420, 2), (2915, 4420, 1), (2914, 4430, 2), (2915, 4430, 1), (2928, 4430, 2)), 54, ('spruce_planks', WOOD), '열쇠 방 짐')
# 술통 문 지름길: 열쇠 방 동벽 → 오르막 → 주점 서벽(술통 문, 이쪽 레버로만 엶)
for i, x in enumerate(range(2929, 2939)):
    T = 54 + i
    for z in (4426, 4427, 4428):
        S(x, T, z, stairs('west'), '술통 문 오르막')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '술통 문 오르막 머리')
    shell(x, x, T - 1, T + 4, 4425, 4429, '술통 문 오르막 벽', yf=T)
for z in (4426, 4428): S(2939, 64, z, 'stone_bricks', '주점 서벽') if (2939, 64, z) in D and 'air' in D[(2939, 64, z)] else None
LEVB = (2938, 65, 4426)
lamp(2933, 61, 4427, '오르막 등'); lamp(2937, 65, 4428, '오르막 등') if False else None
sign(2928, 55, 4425, 'west', ['오르막 끝 레버', '= 주점 술통 문', '한 번 열면', '주점으로 바로 간다'])
# 화물 창고(② 통) — 수레로만 처음 들어옴
room(2966, 2984, 4402, 4418, 53, 5, '화물 창고', FL1, ribs=(2971, 2979))
step('화물 창고', 2975, 54, 4410)
for (x, z) in ((2968, 4404), (2975, 4404), (2982, 4404), (2968, 4416), (2975, 4416), (2982, 4416), (2975, 4410)): lamp(x, 58, z, '창고 등')
NEED = {'붉은': dict(g=3, l=2, s=0), '노란': dict(g=1, l=0, s=4), '푸른': dict(g=2, l=3, s=2)}; BARR = []
for (n, c, z) in (('붉은', 'red', 4407), ('노란', 'yellow', 4410), ('푸른', 'blue', 4413)):
    S(2984, 54, z, 'barrel[facing=west,open=false]', f'{n} 통'); S(2984, 55, z, c + '_concrete', f'{n} 통 색'); S(2984, 56, z, 'waxed_copper_bulb[lit=false,powered=false]', f'{n} 통 등(맞으면 켜짐)'); S(2984, 57, z, c + '_concrete', f'{n} 통 색'); S(2983, 53, z, c + '_concrete', f'{n} 통 앞바닥 색')
    sign(2983, 55, z, 'west', [f'{n} 배의 통', '맞으면 위 등이', '켜진다', '']); BARR.append(dict(n=n, p=(2984, 54, z), 등=(2984, 56, z), 수=NEED[n]))
ITEM = {'g': ('minecraft:gunpowder', '화약 자루', 6), 'l': ('minecraft:leather', '가죽 두루마리', 5), 's': ('minecraft:sugar', '설탕 자루', 6)}
def CAR(k): return f'"minecraft:item_name":"{ITEM[k][1]}","minecraft:lore":["밀수굴 화물 · 창고의 통에 넣는다","굴을 나가면 사라진다"],"minecraft:custom_data":{{bt_d7:1b,bt_c7:"{k}"}}'
CHESTS.append(dict(곳='② 화물 상자', 키='cargo', x=2966, y=54, z=4415, 상태='chest[facing=east,type=single,waterlogged=false]', Items=[(11, ITEM['g'][0], 6, CAR('g')), (13, ITEM['l'][0], 5, CAR('l')), (15, ITEM['s'][0], 6, CAR('s'))]))
for z, t in ((4413, ['화물 장부', '배 색과 같은', '색의 통에', '적힌 만큼 넣기']), (4414, ['붉은 배', '화약 3', '가죽 2', '']), (4416, ['노란 배', '설탕 4', '화약 1', '']), (4417, ['푸른 배', '나머지 화물', '모두', ''])): sign(2966, 56, z, 'east', t)
sign(2966, 55, 4417, 'east', ['세 통이 맞으면', '갈래 굴 남쪽', '열쇠 방 문이', '열린다'])
sign(2966, 56, 4408, 'east', ['갈래 굴 문', '단추로 연다', '한 번 열면', '늘 열려 있다'])
pile(((2984, 4402, 3), (2983, 4402, 2), (2984, 4403, 1), (2984, 4418, 2), (2983, 4418, 1), (2966, 4402, 1), (2966, 4418, 2)), 54, ('spruce_planks', BALE, WOOD), '창고 짐')
# 창고 → 갈래 굴 지름길 굴(S1, 창고 쪽 단추로만 처음 엶)
room(2943, 2955, 4394, 4396, 53, 3, '창고 지름길 굴', FL2); room(2956, 2958, 4394, 4410, 53, 3, '창고 지름길 굴', FL2); room(2959, 2964, 4408, 4410, 53, 3, '창고 지름길 굴', FL2)
for (x, z) in ((2949, 4395), (2957, 4401), (2961, 4409)): lamp(x, 56, z, '지름길 굴 등')
sign(2944, 55, 4396, 'north', ['→ 화물 창고', '문은 창고 쪽에서', '연다', ''])
# 바다 동굴 부두 — 깊은 물(Y40–53), 바닥 물속 굴(덮개)로 가라앉은 배
room(2970, 2990, 4420, 4440, 53, 6, '바다 동굴 부두', FD, top='stone_bricks')
for x in range(2976, 2979): S(x, 54, 4419, 'cave_air', '창고→부두'); S(x, 55, 4419, 'cave_air', '창고→부두'); S(x, 56, 4419, 'cave_air', '창고→부두'); S(x, 53, 4419, 'spruce_planks', '창고→부두 바닥')
step('바다 동굴 부두', 2972, 54, 4430)
BX0, BX1, BZ0, BZ1 = 2974, 2986, 4426, 4436
for x in range(BX0 - 1, BX1 + 2):
    for z in range(BZ0 - 1, BZ1 + 2):
        edge = not (BX0 <= x <= BX1 and BZ0 <= z <= BZ1)
        for y in range(39, 54):
            if edge: S(x, y, z, 'waxed_oxidized_cut_copper' if y == 53 else ('mossy_stone_bricks' if h(x, y, z) % 3 == 0 else 'stone_bricks'), '부두 물 벽' if y < 53 else '부두 둑')
            else: S(x, y, z, 'stone_bricks' if y == 39 else 'water[level=0]', '부두 물 바닥' if y == 39 else '부두 물')
for (x, z) in ((2972, 4422), (2988, 4422), (2972, 4438), (2988, 4438), (2980, 4422), (2980, 4438), (2972, 4430), (2988, 4430)): lamp(x, 59, z, '부두 등')
for (x, y, z) in ((BX0 - 1, 48, 4431), (BX1 + 1, 48, 4431), (2980, 48, BZ0 - 1), (2980, 48, BZ1 + 1), (BX0 - 1, 43, 4428), (BX1 + 1, 43, 4434)): S(x, y, z, 'sea_lantern', '부두 물속 등')
for z in range(4428, 4435, 3): S(2989, 54, z, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]', '부두 말뚝')
sign(2970, 55, 4426, 'east', ['바다 동굴 부두', '물 밑 북쪽 굴로', '잠수하면 가라앉은', '배에 닿는다']); sign(2970, 55, 4434, 'east', ['부두에서는', '숨이 길어진다', '물속 덮개는', '이쪽에서만 열림'])
sign(2975, 55, 4420, 'south', ['↑ 화물 창고', '', '', ''])
# 밧줄 사다리(부두 남벽 → 숨은 창고 바닥 뚜껑)
for y in range(54, 63): S(ROPE[0], y, 4441, 'ladder[facing=north,waterlogged=false]', '밧줄 사다리')
shell(2972, 2974, 54, 62, 4441, 4442, '밧줄 사다리 벽', top=None)
S(*LEVR, 'lever[face=ceiling,facing=east,powered=false]', '밧줄 뚜껑 레버'); S(LEVR[0], 63, LEVR[2], 'polished_andesite', '뚜껑 옆 바닥(밑 레버가 힘을 줌)')
S(*ROPE, 'iron_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]', '밧줄 뚜껑(밑에서만 열림)')
S(2974, 55, 4440, 'iron_chain[axis=y,waterlogged=false]', '밧줄 꾸밈') if False else None
sign(2974, 55, 4440, 'west', ['밧줄 사다리', '꼭대기 레버로', '숨은 창고', '바닥이 열린다']) if False else None
sign(2972, 56, 4440, 'north', ['↑ 밧줄 사다리', '꼭대기 레버로', '숨은 창고가', '열린다'])

# ===================== 3층 =====================
room(2914, 2926, 4384, 4398, 42, 5, '물웅덩이 방', FL3)
for x in range(2915, 2921):
    for z in range(4387, 4393):
        inner = 2916 <= x <= 2919 and 4388 <= z <= 4391
        S(x, 39, z, 'stone_bricks', '물웅덩이 밑')
        for y in (40, 41, 42): S(x, y, z, 'water[level=0]' if inner else ('waxed_oxidized_cut_copper' if y == 42 else 'stone_bricks'), '물웅덩이' if inner else '물웅덩이 테')
for (x, z) in ((2915, 4385), (2925, 4385), (2915, 4397), (2925, 4397), (2924, 4390)): lamp(x, 47, z, '물웅덩이 등', LANT3)
step('물웅덩이 옆', 2922, 43, 4389)
for (x, y, z) in ((2920, 48, 4394), (2922, 48, 4396)): pass
room(2922, 2924, 4399, 4406, 42, 3, '3층 굴', FL3); room(2925, 2932, 4405, 4407, 42, 3, '3층 굴', FL3)
lamp(2923, 45, 4402, '3층 굴 등', LANT3); lamp(2929, 45, 4406, '3층 굴 등', LANT3)
sign(2921, 44, 4398, 'north', ['→ 금고 앞방', '', '', ''])
# 금고 앞방(⑤ 잠긴 상자)
room(2933, 2947, 4404, 4416, 42, 5, '금고 앞방', FL3, ribs=(2937, 2943))
step('금고 앞방', 2940, 43, 4410)
for (x, z) in ((2935, 4406), (2940, 4406), (2945, 4406), (2935, 4414), (2940, 4414), (2945, 4414)): lamp(x, 47, z, '금고 앞방 등', LANT3)
SEAL = '"minecraft:item_name":"밀수꾼의 인장","minecraft:lore":["지니고 금고 문 앞에 서면","문이 열린다","굴을 나가면 사라진다"],"minecraft:max_stack_size":1,"minecraft:custom_data":{bt_d7:1b,bt_s7:1b}'
CHESTS.append(dict(곳='⑤ 잠긴 상자', 키='locked', x=2933, y=43, z=4410, 상태='chest[facing=east,type=single,waterlogged=false]', 잠금='{items:"minecraft:trial_key",predicates:{"minecraft:custom_data":{bt_k7:1b}}}', Items=[(13, 'minecraft:nautilus_shell', 1, SEAL)]))
sign(2933, 45, 4410, 'east', ['잠긴 상자', '녹슨 금고 열쇠를', '손에 들고', '열어라']); sign(2933, 45, 4412, 'east', ['열쇠는 2층', '열쇠 방에 있다', '돌음 계단으로', '올라가 가져와라'])
sign(2939, 45, 4416, 'north', ['금고 문', '밀수꾼의 인장을', '지니고 앞에', '서면 열린다']); sign(2947, 45, 4408, 'west', ['→ 돌음 계단', '맨 위 레버로', '들머리 바닥이', '열린다'])
sign(2947, 45, 4412, 'west', ['→ 가라앉은 배', '', '', ''])
# 밀수꾼 금고(맨 끝, 증표)
room(2933, 2947, 4418, 4430, 42, 5, '밀수꾼 금고', FL3, ribs=(2937, 2943))
step('밀수꾼 금고', 2940, 43, 4424)
for (x, z) in ((2935, 4420), (2940, 4420), (2945, 4420), (2935, 4428), (2940, 4427), (2945, 4428)): lamp(x, 47, z, '금고 등', LANT3)
CHESTS.append(dict(곳='금고 보물 상자(금·음식)', 키='treasure', x=2939, y=43, z=4430, 상태='chest[facing=north,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_ingot', 6, None), (15, 'minecraft:bread', 6, None)]))
CHESTS.append(dict(곳='금고 보물 상자(보물표)', 키='loot', x=2941, y=43, z=4430, 상태='chest[facing=north,type=single,waterlogged=false]', 보물표='minecraft:chests/simple_dungeon', Items=[]))
for x in range(2938, 2943): S(x, 42, 4430, 'waxed_copper_block', '보물 단')
pile(((2933, 4430, 3), (2934, 4430, 2), (2933, 4429, 1), (2947, 4430, 3), (2946, 4430, 1), (2947, 4429, 2), (2933, 4418, 2), (2947, 4418, 2), (2933, 4424, 1), (2947, 4424, 1)), 43, ('spruce_planks', 'waxed_copper_block', WOOD, BALE), '금고 짐')
sign(2938, 44, 4430, 'north', ['보물은', '나눠 가져라', '증표는 저절로', '들어온다'])
# 돌음 계단 지름길(금고 앞방 동쪽 → 들머리 바닥 다락문, 밑에서만 엶)
shell(2948, 2952, 42, 62, 4407, 4411, '돌음 계단 벽', yf=40, top=None); hollow(2949, 2951, 43, 62, 4408, 4410, '돌음 계단')
for x in range(2949, 2952):
    for z in range(4408, 4411): S(x, 42, z, 'stone_bricks', '돌음 계단 바닥')
for y in range(43, 62): S(2950, y, 4409, 'stripped_spruce_log[axis=y]', '돌음 계단 가운데 기둥')
hollow(2948, 2948, 43, 45, 4409, 4409, '돌음 계단 어귀'); S(2948, 42, 4409, 'stone_bricks', '돌음 계단 어귀 바닥')
RING = [(2949, 4409), (2949, 4408), (2950, 4408), (2951, 4408), (2951, 4409), (2951, 4410), (2950, 4410), (2949, 4410)]
for k in range(1, 33):
    x, z = RING[k % 8]; S(x, (43 + (k - 1) // 2) if k % 2 else (42 + k // 2), z, 'stone_brick_slab[type=bottom,waterlogged=false]' if k % 2 else 'stone_bricks', '돌음 계단')
S(2949, 58, 4408, 'stone_bricks', '사다리 밑')
for y in (46, 50, 54, 58): S(2952, y, 4409, 'sea_lantern', '돌음 계단 벽 등'); S(2950, y + 2, 4411, 'sea_lantern', '돌음 계단 벽 등')
for y in range(59, 63): S(2949, y, 4408, 'ladder[facing=east,waterlogged=false]', '지름길 사다리')
TRAP = (2949, 63, 4408); LEV = (2950, 62, 4408)
S(*TRAP, 'iron_trapdoor[facing=east,half=top,open=false,powered=false,waterlogged=false]', '지름길 다락문(밑에서만 열림)'); S(2950, 63, 4408, 'polished_andesite', '다락문 옆 바닥(밑 레버가 힘을 줌)')
S(*LEV, 'lever[face=ceiling,facing=east,powered=false]', '다락문 레버'); sign(2945, 65, 4409, 'east', ['바닥 다락문', '밑에서만', '열린다', ''])
step('돌음 계단 밑', 2949, 43, 4409); step('돌음 계단 맨 위', 2949, 59, 4409)
# 가라앉은 배(곁가지 보물) + 물속 굴 끝 솟는 물
room(2948, 2967, 4413, 4415, 42, 3, '배로 가는 굴', FL3); lamp(2953, 45, 4414, '굴 등', LANT3); lamp(2961, 45, 4414, '굴 등', LANT3)
room(2968, 2988, 4400, 4420, 42, 5, '가라앉은 배 굴', FL3)
step('가라앉은 배', 2972, 43, 4410)
for (x, z) in ((2970, 4402), (2986, 4402), (2970, 4418), (2986, 4418), (2978, 4402)): lamp(x, 47, z, '배 굴 등', LANT3)
HULL = 'spruce_planks'; HX0, HX1, HZ0, HZ1 = 2973, 2985, 4405, 4413                  # 기운 배 몸통(가문비 판자), 가운데 갑판에 보물 상자
for x in range(HX0, HX1 + 1):
    for z in range(HZ0, HZ1 + 1):
        edge = z in (HZ0, HZ1) or x in (HX0, HX1)
        if edge and not (x == HX0 and z in (4408, 4409, 4410)):
            S(x, 43, z, HULL if (x + z) % 5 else 'stripped_spruce_wood[axis=y]', '가라앉은 배 몸통')
            if (x * 7 + z) % 3: S(x, 44, z, 'spruce_slab[type=bottom,waterlogged=false]', '가라앉은 배 뱃전')
for z in range(HZ0 + 1, HZ1): S(2979, 44, z, 'stripped_spruce_log[axis=z]', '쓰러진 돛대') if z != 4409 else None
CHESTS.append(dict(곳='가라앉은 배 보물(곁가지)', 키='wreck', x=2981, y=43, z=4409, 상태='chest[facing=west,type=single,waterlogged=false]', 보물표='minecraft:chests/simple_dungeon', Items=[]))
sign(2968, 44, 4416, 'east', ['가라앉은 배', '← 금고 앞방', '', '']) if False else None
sign(2968, 45, 4412, 'east', ['← 금고 앞방', '', '', ''])
WX = (2979, 2980)
for x in range(2978, 2982):                                                      # 솟는 물(바닥 Y42) ← 물속 굴(Y40–41, 덮개) ← 부두 바닥
    for z in range(4418, 4426):
        for y in range(39, 43):
            inner = x in WX and ((4419 <= z <= 4420 and y >= 40) or (4421 <= z <= 4425 and y in (40, 41)))
            if inner: S(x, y, z, 'water[level=0]', '물속 굴')
            elif y < 42 or z >= 4421: S(x, y, z, 'stone_bricks', '물속 굴 벽')
for x in (2978, 2981):
    for z in (4419, 4420): S(x, 42, z, 'waxed_oxidized_cut_copper', '솟는 물 테')
for x in WX: S(x, 42, 4418, 'waxed_oxidized_cut_copper', '솟는 물 테')
FLAP = [(x, y, 4423) for x in WX for y in (40, 41)]
def flap(p, passable): return 'water[level=0]' if passable else f'iron_trapdoor[facing=north,half={"bottom" if p[1] == 40 else "top"},open=true,powered=false,waterlogged=true]'   # 열림 = 덮개가 물로 바뀜(두 칸 높이 굴은 누운 철 다락문 둘 사이로 사람이 못 지나감: 서버 시험)
for p in FLAP: S(*p, flap(p, False), '물속 덮개(부두 쪽에서만 열림)')
sign(2982, 44, 4420, 'north', ['솟는 물', '부두에서 잠수해', '여기로 나온다', '돌아가는 덮개 없음'])
step('솟는 물 옆', 2980, 43, 4417)
# ===================== 문 =====================
DOOR = {'DS': [(2970, 54, 4401), 'south'], 'DL': [(2975, 60, 4381), 'east'], 'D1': [(2927, 54, 4399), 'south'], 'D2': [(2957, 64, 4429), 'east'], 'D3': [(2940, 43, 4417), 'south'], 'S1': [(2965, 54, 4409), 'west']}
BTN = {'DS': ((2971, 55, 4402), 'south'), 'DL': ((2976, 61, 4382), 'east'), 'D1': ((2928, 55, 4400), 'south'), 'D2': ((2958, 65, 4430), 'east'), 'D3': ((2941, 44, 4418), 'south'), 'S1': ((2966, 55, 4410), 'east')}
for n, (p, f) in DOOR.items():
    x, y, z = p; S(x, y - 1, z, 'polished_andesite', f'문 {n} 밑')
    for i, hf in enumerate(('lower', 'upper')): S(x, y + i, z, f'iron_door[facing={f},half={hf},hinge=left,open=false,powered=false]', f'철문 {n}')
for n, (p, f) in BTN.items(): S(*p, f'stone_button[face=wall,facing={f},powered=false]', f'문 {n} 안쪽 단추' if n != 'S1' else '창고 지름길 문 단추')
sign(2969, 55, 4402, 'south', ['닫혀 있으면', '단추로 나간다', '', '']) if False else None
sign(2942, 44, 4418, 'south', ['닫혀 있으면', '단추로 나간다', '', '']); sign(2929, 55, 4400, 'south', ['닫혀 있으면', '단추로 나간다', '', '']); sign(2958, 66, 4430, 'east', ['닫혀 있으면', '단추로 나간다', '', ''])
for p in BARD: S(*p, 'barrel[facing=east,open=false]', '술통 문(닫힘)')
S(*LEVB, 'lever[face=wall,facing=west,powered=false]', '술통 문 레버')
for c in CHESTS: S(c['x'], c['y'], c['z'], c['상태'], c['곳'])
for sg in SIGNS: S(sg['x'], sg['y'], sg['z'], sg['상태'], '표지')
MARK = END_S                                                                      # 자리 표식(새 칸이 정본에 있는지)

# ======================= 공용 =======================
def after(p, st=None): s = (st or {}).get(p) or D.get(p); return (s if s else base(*p)).replace('minecraft:', '')
def nm(s): return s.split('[')[0]
def prop(s, k):
    if '[' in s:
        for kv in s[s.index('[') + 1:-1].split(','):
            a, b = kv.split('=')
            if a == k: return b
DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}; OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}
def add(p, n): q = DIRS[n]; return (p[0] + q[0], p[1] + q[1], p[2] + q[2])
OPEN = {}; MECH = collections.defaultdict(dict)                                    # MECH[이름][칸] = 열린 상태
for n, (p, f) in DOOR.items():
    for i, hf in enumerate(('lower', 'upper')): MECH[n][(p[0], p[1] + i, p[2])] = f'iron_door[facing={f},half={hf},hinge=left,open=true,powered=false]'
MECH['TRAP'][TRAP] = 'iron_trapdoor[facing=east,half=top,open=true,powered=true,waterlogged=false]'; MECH['TRAP'][LEV] = 'lever[face=ceiling,facing=east,powered=true]'
MECH['ROPE'][ROPE] = 'iron_trapdoor[facing=north,half=top,open=true,powered=true,waterlogged=false]'; MECH['ROPE'][LEVR] = 'lever[face=ceiling,facing=east,powered=true]'
for p in BARD: MECH['BAR'][p] = 'air'
MECH['BAR'][LEVB] = 'lever[face=wall,facing=west,powered=true]'
for y in GATE:
    for x in HX:
        for z in HZ_: MECH['GATE'][(x, y, z)] = plate(x, True)
for p in FLAP: MECH['FLAP'][p] = flap(p, True)
for b in BARR: MECH['CARGO'][b['등']] = 'waxed_copper_bulb[lit=true,powered=false]'
for g in BULB:
    for p in g: MECH['GATE'][p] = 'waxed_copper_bulb[lit=true,powered=false]'
for j in J: MECH['RAIL'][j['p']] = f'rail[shape={j["꺾어"]},waterlogged=false]'; MECH['RAIL'][j['L']] = 'lever[face=floor,facing=north,powered=true]'
for p, c in zip(CL, CODE): MECH['CODE'][p] = CCOL[c] + '_concrete'
for m in MECH.values(): OPEN.update(m)
# ======================= 빛 =======================
LIGHT = {'soul_lantern': 10, 'sea_lantern': 15, 'waxed_copper_lantern': 15, 'waxed_oxidized_copper_lantern': 15}
THIN = {'ladder', 'lever', 'rail', 'powered_rail', 'iron_door', 'iron_trapdoor', 'spruce_trapdoor', 'chest', 'stone_button', SIGN, 'water', 'spruce_fence', 'iron_chain', 'soul_lantern', 'waxed_copper_lantern', 'waxed_oxidized_copper_lantern', 'waxed_copper_grate'} | PLANT
PASS = set(AIRS) | THIN
BX, BY, BZ = (2908, 2996), (36, 92), (4372, 4458)
def emit(s): n = nm(s); return 15 if n == 'waxed_copper_bulb' and 'lit=true' in s else LIGHT.get(n, 0)
def light_map(st=None):
    sh = (BX[1] - BX[0], BY[1] - BY[0], BZ[1] - BZ[0]); Lm = np.zeros(sh, np.int8); tr = np.zeros(sh, bool); q = collections.deque()
    for p in set(D) | set(st or {}):
        i, j, k = p[0] - BX[0], p[1] - BY[0], p[2] - BZ[0]
        if not (0 <= i < sh[0] and 0 <= j < sh[1] and 0 <= k < sh[2]): continue
        s = after(p, st); n = nm(s); tr[i, j, k] = n in PASS or n.endswith(('_slab', '_stairs')); e = emit(s)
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
    for p, s in D.items():
        n0 = nm(after(p, st))
        if n0 not in AIRS + ('rail', 'powered_rail', 'water') or p[1] >= G(p[0], p[2]) - 1: continue
        x, y, z = p
        if n0 != 'water' and nm(after((x, y - 1, z), st)) in PASS - {'iron_trapdoor', 'waxed_copper_grate'}: continue
        v = int(Lm[x - BX[0], y - BY[0], z - BZ[0]]); lo[v] += 1
        if v < th: out.append(p)
    return out, lo
filled = []
for _ in range(8):                                                               # 글과 길이 보이게 빛 6 이상까지 채움
    left, _lo = lights(None, 6)
    if not left: break
    while left:
        x, y, z = left[0]; yy = y
        while nm(after((x, yy + 1, z))) in AIRS: yy += 1
        if yy - y >= 2 and nm(after((x, yy + 1, z))) not in PASS and not any((x, y_, z) in RAIL for y_ in range(y - 1, yy)): S(x, yy, z, LANT3 if y < 50 else LANT, '빛 채움 등'); filled.append((x, yy, z))
        else: NOTES.append(f'빛 채움 못 함 {left[0]}')
        left = [p for p in left if abs(p[0] - x) + abs(p[1] - y) + abs(p[2] - z) > 7]
for p in list(D):                                                                # 바뀐 땅 위에 남는 풀 치움
    u = add(p, 'up')
    if basen(*u) in PLANT and u not in D and nm(after(p)) not in ('grass_block', 'dirt', 'gravel'):
        while basen(*u) in PLANT: S(*u, 'air', '풀 치움'); u = add(u, 'up')
# ======================= 검사 =======================
chk = {}
STATES = set(D.values()) | set(OPEN.values()) | {f'{c}_concrete' for c in CCOL}; chk['jar에 없는 블록·속성'] = [(s, jarchk.check(s)) for s in sorted(STATES) if jarchk.check(s)]
NL = set(zipfile.ZipFile(jarchk.JAR).namelist()); chk['jar에 없는 물건'] = [i for i in ('gunpowder', 'leather', 'sugar', 'trial_key', 'nautilus_shell', 'gold_ingot', 'bread', 'echo_shard', 'minecart', 'gold_nugget', 'cooked_cod') if f'assets/minecraft/items/{i}.json' not in NL]
chk['자작'] = sum('birch' in s for s in D.values())
def tw(t): return sum(9 if ord(c) > 0x1100 and c not in '←→↓↑·' else 4 if c == ' ' else 6 for c in t)
chk['표지 한 줄 90칸 넘음'] = [(t, tw(t)) for s in SIGNS for t in s['글'] if tw(t) > 90]
chk['자연 땅·빈칸이 아닌 것을 바꾸는 칸(옛 칸 밖)'] = [(k, base(*k), WHY.get(k)) for k in D if k not in OLD and basen(*k) not in NATURAL | set(AIRS) | PLANT]
chk['입구 둘레 밖 겉 땅 바뀐 칸'] = [k for k in D if k[1] >= G(k[0], k[2]) - 1 and not (ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3])]
cov = collections.defaultdict(lambda: -999)
for k, s in D.items():
    if not (ENT[0] <= k[0] <= ENT[1] + 3 and ENT[2] <= k[2] <= ENT[3]) and nm(s) not in NATURAL: cov[(k[0], k[2])] = max(cov[(k[0], k[2])], k[1])
chk['가장 얇은 덮개(입구 둘레 밖, 땅 윗면 - 던전 맨 위 칸)'] = sorted((G(x, z) - y, (x, y, z)) for (x, z), y in cov.items())[:4]
def solid(p, st=None): return nm(after(p, st)) not in PASS
def attached(p, s): return add(p, 'up') if prop(s, 'face') == 'ceiling' else add(p, 'down') if prop(s, 'face') == 'floor' else add(p, OPP[prop(s, 'facing')])
def support(st=None):
    out = []
    for p in D:
        s = after(p, st); n = nm(s); u = nm(after(add(p, 'up'), st))
        if (n in ('rail', 'powered_rail', 'spruce_fence') or (n == 'iron_door' and 'half=lower' in s)) and not solid(add(p, 'down'), st): out.append((p, n))
        if n.endswith('lantern') and 'hanging=true' in s and not (solid(add(p, 'up'), st) or u == 'iron_chain'): out.append((p, n))
        if n in ('ladder', SIGN, 'lever', 'stone_button') and not solid(attached(p, s), st): out.append((p, n))
        if n in PASS and u in ('gravel', 'sand'): out.append((add(p, 'up'), '떨어질 ' + u))
        if u in PLANT and n not in ('grass_block', 'dirt', 'gravel') and n not in PLANT: out.append((add(p, 'up'), '뜬 풀 ' + u))
    return out
chk['받침 없는·떨어질·뜬 풀'] = support() + support(OPEN)
def wet(s): return nm(s) == 'water' or 'waterlogged=true' in s
chk['물 샘(물 옆·밑이 빈칸)'] = sorted({(p, dn) for st in (None, OPEN) for p in D if wet(after(p, st)) for dn in ('north', 'south', 'east', 'west', 'down') if nm(after(add(p, dn), st)) in AIRS or (nm(after(add(p, dn), st)) in PASS and not wet(after(add(p, dn), st)) and nm(after(add(p, dn), st)) not in ('iron_trapdoor',))})
chk['서는 자리 문제'] = [s for s in STEPS if not (solid((s[1], s[2] - 1, s[3])) and all(nm(after((s[1], s[2] + i, s[3]))) in AIRS for i in (0, 1)))]
dk, lo = lights(); dko, loo = lights(OPEN); chk['서는 칸·물 빛 0(처음)'] = dk; chk['서는 칸·물 빛 0(다 풀린 뒤)'] = dko; chk['서는 칸 블록 빛 분포'] = {str(k): lo[k] for k in sorted(lo)}; chk['빛 채움 등'] = len(filled)
SH = {E_: ('east', 'west'), N_: ('north', 'south'), 'south_east': ('south', 'east'), 'south_west': ('south', 'west'), 'north_east': ('north', 'east'), 'north_west': ('north', 'west'), 'ascending_west': ('west', 'east')}
def route(levers):                                                               # 선로를 따라가 봄(층이 바뀌는 내리막 포함)
    shp = {p: prop(s, 'shape') for p, s in RAIL.items()}
    for j, on in zip(J, levers): shp[j['p']] = j['꺾어'] if on else j['곧게']
    p, frm, path = ST, 'west', [ST]
    for _ in range(300):
        a, b = SH[shp[p]]
        if frm not in (a, b): return '어긋남', p, path
        o = b if frm == a else a; q = add(p, o)
        if shp[p] == 'ascending_west' and o == 'west': q = add(q, 'up')
        if q not in shp and add(q, 'down') in shp and shp[add(q, 'down')] == 'ascending_west': q = add(q, 'down')
        if q not in shp and add(q, 'down') in shp: q = add(q, 'down')
        if q not in shp: return ('창고 종점' if p == END_S else '망루 종점' if p == END_L else '막힌 길' if solid(q) else '끝막이 없음'), p, len(path)
        p, frm = q, OPP[o]; path.append(p)
chk['레버 여덟 가지(붉·노·푸)'] = {''.join('켬' if v else '끔' for v in c): route(c) for c in [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]}
chk['수레 길 머리 위 막힘'] = [(p, dy) for p in RAIL for dy in (1, 2) if nm(after((p[0], p[1] + dy, p[2]))) not in AIRS]

# ======================= 걷기 =======================
class W:
    def __init__(s, opened=()):
        s.st = {}
        for n in opened: s.st.update(MECH[n])
    def free(s, p):
        t = after(p, s.st); n = nm(t)
        if n in ('iron_door', 'spruce_trapdoor'): return 'open=true' in t
        if n == 'iron_trapdoor':
            if p in FLAP: return 'open=false' in t
            return 'open=true' in t
        return n in set(AIRS) | {'ladder', SIGN, 'lever', 'stone_button', 'rail', 'powered_rail', 'water', 'iron_chain', 'stone_brick_slab'} | PLANT
    def hard(s, p): n = nm(after(p, s.st)); return (n == 'stone_brick_slab' or not s.free(p)) and n not in ('spruce_fence', 'iron_door')
    def lad(s, p): return nm(after(p, s.st)) in ('ladder', 'water')
    def stand(s, p): x, y, z = p; return s.free(p) and s.free((x, y + 1, z)) and nm(after((x, y + 1, z), s.st)) != 'stone_brick_slab' and (s.hard((x, y - 1, z)) or s.lad(p) or nm(after(p, s.st)) == 'stone_brick_slab')
    def walk(s, a):
        seen = {a}; q = collections.deque([a]); s.par = {}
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
                    while yy > 38 and not s.stand((a_, yy, b_)) and s.free((a_, yy - 1, b_)): yy -= 1
                    if s.stand((a_, yy, b_)): nb.append((a_, yy, b_))
            for dy in (1, -1):
                p = (x, y + dy, z)
                if (s.lad((x, y, z)) or s.lad((x, y - 1, z)) or s.lad(p)) and s.free(p) and (s.free((x, y + dy + 1, z)) or s.lad(p)): nb.append(p)
            for p in nb:
                if p not in seen and BX[0] < p[0] < BX[1] - 1 and 38 <= p[1] <= 90 and BZ[0] < p[2] < BZ[1] - 1: seen.add(p); q.append(p); s.par[p] = (x, y, z)
        return seen
SP = {s[0]: tuple(s[1:]) for s in STEPS}; WK = {}
FAST = bool(os.environ.get('D7_FAST'))
def reach(a='입구 앞(바깥)', opened=()): R = W(opened).walk(SP[a]); return sorted(n for n, p in SP.items() if p in R)
ALL = ('DS', 'DL', 'D1', 'D2', 'D3', 'S1', 'BAR', 'TRAP', 'ROPE', 'GATE', 'FLAP')
WK['모두 닫힘'] = reach()
WK['+ 박자'] = reach(opened=('GATE',))
WK['+ 창고 종점 문(수레)'] = reach(opened=('DS',))
WK['+ 창고 종점·S1'] = reach(opened=('DS', 'S1'))
WK['+ 종점·S1·D1(통)'] = reach(opened=('DS', 'S1', 'D1'))
WK['+ 종점·S1·D1·박자'] = reach(opened=('DS', 'S1', 'D1', 'GATE'))
WK['+ 종점·잠수'] = reach(opened=('DS', 'FLAP'))
WK['D3 빼고 모두'] = reach(opened=tuple(n for n in ALL if n != 'D3'))
WK['D2 빼고 모두(ROPE 닫힘)'] = reach(opened=tuple(n for n in ALL if n not in ('D2', 'ROPE')))
WK['D1 빼고 모두(BAR 닫힘)'] = reach(opened=tuple(n for n in ALL if n not in ('D1', 'BAR')))
WK['DS 빼고 모두(S1·덮개·밧줄 닫힘: 창고 쪽에서만 여는 것)'] = reach(opened=tuple(n for n in ALL if n not in ('DS', 'S1', 'FLAP', 'ROPE')))
WK['모두 열림'] = reach(opened=ALL)
def back(a, opened): return '입구 앞(바깥)' in reach(a, opened)
WK['떨어진 곳 → 바깥: 물웅덩이(다락문 레버만)'] = back('물웅덩이 옆', ('TRAP',)); WK['솟는 물 → 바깥(다락문 레버만)'] = back('솟는 물 옆', ('TRAP',))
WK['부두 → 바깥(종점 단추)'] = back('바다 동굴 부두', ('DS',)); WK['금고 → 바깥(D3 단추, 다락문)'] = back('밀수꾼 금고', ('D3', 'TRAP'))
WK['열쇠 방 → 바깥(D1 단추)'] = back('열쇠 방', ('D1',)); WK['숨은 창고 → 바깥(D2 단추)'] = back('숨은 창고', ('D2',)); WK['망루 → 바깥(DL 단추)'] = back('바다 망루', ('DL',))
WK['들머리 → 돌음 계단(다락문 닫힘, 빈 목록)'] = [n for n in reach('들머리') if '돌음' in n]; WK['숨은 창고 → 부두(뚜껑 닫힘, False)'] = '바다 동굴 부두' in reach('숨은 창고', ('D2',))
WK['솟는 물 → 부두(덮개 닫힘, False)'] = '바다 동굴 부두' in reach('솟는 물 옆', ('DS',)); WK['갈래 굴 → 창고(S1 닫힘, False)'] = '화물 창고' in reach('갈래 굴')
WK['주점 → 열쇠 방(술통 문 닫힘·D1 닫힘, False)'] = '열쇠 방' in reach('밀수꾼 주점')
chk['동선'] = WK
# 고리·지름길 세기(방 그래프, 지름길 다 연 뒤)
ROOMS = ['들머리', '선로 마당 바닥', '밀수꾼 주점', '숨은 창고', '갈래 굴', '화물 창고', '열쇠 방', '③뛰는 곳', '바다 동굴 부두', '물웅덩이 옆', '금고 앞방', '밀수꾼 금고', '가라앉은 배']
chk['지름길(한쪽에서만 처음 지나감)'] = {
    '창고→갈래 굴(S1)': ['화물 창고' not in reach('갈래 굴'), '갈래 굴' in reach('화물 창고', ('S1',))],
    '열쇠 방→주점(술통 문)': ['열쇠 방' not in reach('밀수꾼 주점', ('DS', 'S1')), '밀수꾼 주점' in reach('열쇠 방', ('BAR',))],
    '부두→숨은 창고(밧줄)': ['바다 동굴 부두' not in reach('숨은 창고', ('D2',)), '숨은 창고' in reach('바다 동굴 부두', ('ROPE',))],
    '금고 앞방→들머리(돌음 계단)': ['금고 앞방' not in reach('들머리'), '들머리' in reach('금고 앞방', ('TRAP',))]}
G2 = W(ALL); inr = sorted(p for p in G2.walk(SP['입구 앞(바깥)']) if p in D and p[1] < 79) if not FAST else []
chk['안의 닿는 칸'] = len(inr); stuck = []
for p in inr[::41]:
    if SP['입구 앞(바깥)'] not in G2.walk(p): stuck.append(p)
chk['안에서 바깥으로 못 나오는 자리(41칸마다 하나, 다 열림)'] = stuck
chk['메모'] = NOTES
fixes = []
for k in sorted(set(D) | set(OLD)):
    after_ = ('minecraft:' + D[k]) if k in D else OLD[k][0]
    if after_.replace('minecraft:', '') != cur(*k).replace('minecraft:', ''): fixes.append(dict(x=k[0], y=k[1], z=k[2], 전=cur(*k), 후=after_, 무엇=WHY.get(k, '옛 7호 되돌림' if k not in D else '')))
chk['바뀌는 칸'] = len(fixes); chk['새 설계 칸'] = sum(1 for f in fixes if (f['x'], f['y'], f['z']) in D); chk['옛 칸 되돌림만'] = sum(1 for f in fixes if (f['x'], f['y'], f['z']) not in D)
chk['리전'] = sorted({f"r.{f['x'] >> 9}.{f['z'] >> 9}.mca" for f in fixes}); chk['청크'] = len({(f['x'] >> 4, f['z'] >> 4) for f in fixes}); chk['범위'] = [[min(f[a] for f in fixes), max(f[a] for f in fixes)] for a in 'xyz']
chk['새 설계 범위'] = [[min(p[i] for p in D), max(p[i] for p in D)] for i in range(3)]
def JD(n, o, i=None): FAST or json.dump(o, open(os.path.join(HERE, n), 'w', encoding='utf8'), ensure_ascii=False, indent=i, default=str)
JD('던전새7_칸.json', dict(칸=fixes, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS)); JD('던전새7_검사.json', chk, 1)
JD('던전새7_장치.json', dict(승강장=ST, 종점=dict(창고=END_S, 망루=END_L), 표식=MARK, 갈림=J, 문={n: dict(p=p, 닫힘=[D[(p[0], p[1] + i, p[2])] for i in (0, 1)], 열림=[MECH[n][(p[0], p[1] + i, p[2])] for i in (0, 1)]) for n, (p, f) in DOOR.items()}, 단추=BTN,
   통=BARR, 화물={k: [v[0], v[1], v[2], CAR(k)] for k, v in ITEM.items()}, 다락문=[[(x, y, z, plate(x, False), plate(x, True)) for x in HX for z in HZ_] for y in GATE], 박자등=BULB, 낙하굴=[HX, HZ_, GATE], 뛰는곳=GC,
   지름길=dict(TRAP=[LEV, TRAP], ROPE=[LEVR, ROPE], BAR=[LEVB, BARD]), 덮개=[[p, flap(p, False), flap(p, True)] for p in FLAP], 신호등=dict(칸=CL, 색=CCOL, 답=CODE, 처음=C0), 꾸밈통=[[p, s] for p, s in sorted(D.items()) if s.startswith('barrel') and p not in [tuple(b['p']) for b in BARR] and p not in BARD], 처음={f'{k[0]},{k[1]},{k[2]}': D[k] for k in OPEN}), 1)
FAST or print(json.dumps(chk, ensure_ascii=False, default=str, indent=None).replace('], "', '],\n"').replace('}, "', '},\n"')[:12000])
