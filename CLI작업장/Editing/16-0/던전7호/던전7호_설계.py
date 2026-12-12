r"""16-0 던전7호 '버려진 섬 밀수굴' 칸 설계. 판독_d7.npz(정본 r.5.8) → 던전7호_칸.json, 던전7호_검사.json, 던전7호_장치.json.
① 수레 선로 바꾸기(레버 셋, 종점에 수레를 타고 닿으면 철문) ② 통 화물 맞추기(장부대로 통 셋) ③ 박자 낙하(다락문 세 겹, 밑은 물) ④ 잠긴 상자(열쇠 → 인장 → 금고 문)
판정은 모두 데이터팩(만들기7.py). 바닐라 신호는 동력 선로 밑 레드스톤 블록, 안쪽 단추 → 문, 지름길 레버 → 다락문 뿐.
층: 들머리 바닥 Y63(걷는 64), 선로 마당·창고 Y61(62), 2층 Y57(58), 3층 Y42(43), 물웅덩이 Y41–42.   python -I -X utf8 던전7호_설계.py"""
import os, sys, json, hashlib, collections, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '소재다시'))
import jarchk
d = np.load(os.path.join(HERE, '판독_d7.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
KEYS = json.load(open(os.path.join(HERE, 'names_d7.json'), encoding='utf8')); GG = np.load(os.path.join(HERE, 'd7_G.npy'))
def cur(x, y, z): return KEYS[V[y + 64, z - Z0, x - X0]]
def curn(x, y, z): return cur(x, y, z).split('[')[0].replace('minecraft:', '')
def G(x, z): return int(GG[z - Z0, x - X0])
PLANT = {'short_grass', 'tall_grass', 'short_dry_grass', 'tall_dry_grass', 'bush', 'dead_bush'}
NATURAL = {'stone', 'dirt', 'grass_block', 'gravel'}; AIRS = ('air', 'cave_air')
D = {}; WHY = {}; NOTES = []
def h(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:6], 16)
def S(x, y, z, st, why=''):
    D[(x, y, z)] = st
    if why: WHY[(x, y, z)] = why
def wall(x, y, z, yf):
    if y <= yf + 1: return 'stone_bricks'
    r = h(x // 2, y, z // 2) % 12
    return 'cobblestone' if r < 4 else 'mossy_cobblestone' if r == 4 else 'cracked_stone_bricks' if r == 5 else 'stone_bricks'
def shell(x0, x1, y0, y1, z0, z1, why='벽', yf=None):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or y in (y0, y1) or z in (z0, z1)) and (x, y, z) not in D and curn(x, y, z) in NATURAL and y < G(x, z) - 1:
                    S(x, y, z, 'spruce_planks' if y == y1 else wall(x, y, z, y0 if yf is None else yf), why)
def hollow(x0, x1, y0, y1, z0, z1, why='방'):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1): S(x, y, z, 'cave_air', why)
def FL(band, fill): return lambda x, z, x0, x1, z0, z1: band if x in (x0, x1) or z in (z0, z1) else fill
FL1 = FL('waxed_cut_copper', 'spruce_planks'); FL2 = FL('waxed_weathered_cut_copper', 'spruce_planks'); FL3 = FL('waxed_oxidized_cut_copper', 'stone_bricks'); FY = FL('waxed_cut_copper', 'cobblestone')
def room(x0, x1, z0, z1, yf, h_, why, floor=None, ribs=()):
    shell(x0 - 1, x1 + 1, yf, yf + h_ + 1, z0 - 1, z1 + 1, why + ' 벽'); hollow(x0, x1, yf + 1, yf + h_, z0, z1, why)
    if floor:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): S(x, yf, z, floor(x, z, x0, x1, z0, z1), why + ' 바닥')
    for rx in ribs:                                                              # 갱목: 벽 속 기둥과 천장 들보(튀어나오지 않음)
        for z in (z0 - 1, z1 + 1):
            for y in range(yf + 1, yf + h_ + 1):
                if WHY.get((rx, y, z), '').endswith('벽'): S(rx, y, z, 'spruce_log[axis=y]', why + ' 갱목 벽')
        for z in range(z0, z1 + 1): S(rx, yf + h_ + 1, z, 'stripped_spruce_log[axis=z]', why + ' 들보 벽')
LANT = 'waxed_copper_lantern[hanging=true,waterlogged=false]'; LANT3 = 'waxed_oxidized_copper_lantern[hanging=true,waterlogged=false]'; SOUL = 'soul_lantern[hanging=true,waterlogged=false]'; SIGN = 'spruce_wall_sign'
CHESTS = []; SIGNS = []; STEPS = []
def sign(x, y, z, facing, lines): st = f'{SIGN}[facing={facing},waterlogged=false]'; S(x, y, z, st, '표지'); SIGNS.append(dict(x=x, y=y, z=z, 상태=st, 글=lines))
def lamp(x, y, z, why='등', st=LANT): S(x, y, z, st, why)
def stairs(f): return f'stone_brick_stairs[facing={f},half=bottom,shape=straight,waterlogged=false]'
def pile(cells, y0, pal, why):
    for (x, z, n) in cells:
        for y in range(y0, y0 + n): S(x, y, z, pal[h(x, y, z) % len(pal)], why)
BALE, WOOD = 'hay_block[axis=y]', 'stripped_spruce_wood[axis=y]'
# ============ 지상 입구: 언덕 풀밭에 반쯤 묻힌 돌 테와 열린 뚜껑문, 짐 올리던 나무틀 ============
EZ = (4411, 4412, 4413); ENT = (2953, 2963, 4407, 4417)
RIM = ('stone_bricks', 'mossy_stone_bricks', 'cobblestone', 'mossy_cobblestone')
for i, x in enumerate(range(2957, 2966)):                                        # 첫 계단 9단(동쪽으로 내려감)
    T = 81 - i
    for z in EZ:
        S(x, T, z, stairs('west'), '입구 계단 1')
        for y in range(T + 1, T + 4):
            if y <= G(x, z) or curn(x, y, z) not in AIRS: S(x, y, z, 'cave_air' if y < G(x, z) - 1 else 'air', '입구 계단 1 머리')
    shell(x, x, T - 1, T + 4, 4410, 4414, '입구 계단 1 벽', yf=T)
for x in range(2957, 2962):                                                      # 돌 테(땅에 반쯤 묻힘)
    for z in (4410, 4414):
        for y in range(min(81 - (x - 2957), G(x, z)) - 1, 83): S(x, y, z, RIM[h(x, y, z) % 4] if y > 79 else 'stone_bricks', '입구 돌 테')
for x in range(2957, 2961):                                                      # 뚜껑문 사이 하늘이 트이게
    for z in EZ:
        for y in (82, 83, 84):
            if curn(x, y, z) not in AIRS and (x, y, z) not in D: S(x, y, z, 'air', '입구 구멍 위')
for z in EZ:
    for y in (81, 82): S(2961, y, z, 'stone_bricks' if y == 81 else 'chiseled_stone_bricks', '입구 윗돌')
    S(2956, 81, z, 'cobblestone' if z != 4412 else 'mossy_cobblestone', '입구 문턱')
    if curn(2956, 82, z) not in AIRS: S(2956, 82, z, 'air', '입구 문턱 위')
for x in (2958, 2959, 2960):                                                     # 양쪽으로 젖힌 뚜껑문
    S(x, 83, 4410, 'spruce_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]', '열린 뚜껑문'); S(x, 83, 4414, 'spruce_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]', '열린 뚜껑문')
for z in (4410, 4414):
    for y in (83, 84, 85): S(2961, y, z, 'spruce_log[axis=y]', '짐틀 기둥')
for z in range(4409, 4416): S(2961, 86, z, 'stripped_spruce_log[axis=z]', '짐틀 들보')
S(2961, 85, 4412, 'iron_chain[axis=y,waterlogged=false]', '짐틀 사슬'); S(2961, 84, 4412, LANT, '입구 등')
sign(2960, 82, 4412, 'west', ['버려진 섬', '밀수굴', '↓ 내려가는 길', ''])
for (x, z, s) in ((2957, 4415, BALE), (2958, 4415, 'spruce_planks'), (2957, 4409, 'spruce_planks')): S(x, G(x, z) + 1, z, s, '입구 짐')
STEPS.append(('입구 앞(바깥)', 2955, G(2955, 4412) + 1, 4412))
room(2966, 2968, 4411, 4417, 72, 4, '계단참', FL1); lamp(2967, 76, 4412, '계단참 등'); lamp(2967, 76, 4416, '계단참 등')
hollow(2965, 2965, 74, 76, 4411, 4413, '입구 계단 1 머리')
for i, x in enumerate(range(2965, 2956, -1)):                                    # 둘째 계단 9단(서쪽으로)
    T = 72 - i
    for z in (4415, 4416, 4417):
        S(x, T, z, stairs('east'), '입구 계단 2')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '입구 계단 2 머리')
    shell(x, x, T - 1, T + 4, 4414, 4418, '입구 계단 2 벽', yf=T)
for (x, y, z) in ((2963, 78, 4412), (2963, 73, 4416), (2959, 69, 4416)): lamp(x, y, z, '계단 등')
STEPS.append(('계단참', 2967, 73, 4414))
# ============ 1층 들머리 ============
room(2949, 2956, 4409, 4418, 63, 4, '들머리', FL1, ribs=(2952,))
hollow(2957, 2957, 65, 67, 4415, 4417, '입구 계단 2 머리')
STEPS.append(('들머리', 2954, 64, 4413))
for (x, z) in ((2951, 4411), (2954, 4412), (2954, 4416), (2950, 4415)): lamp(x, 67, z, '들머리 등')
sign(2956, 65, 4412, 'west', ['밀수굴 넷', '수레 · 화물', '박자 낙하', '잠긴 상자']); sign(2955, 65, 4409, 'south', ['← 북쪽 문', '선로 마당부터', '차례로 간다', ''])
TRAP = (2951, 63, 4416); LEV = (2950, 62, 4416)
room(2952, 2954, 4406, 4408, 63, 3, '마당 통로', FL1); lamp(2953, 66, 4407, '통로 등')
# ============ ① 선로 마당 ============
room(2937, 2969, 4393, 4405, 61, 7, '선로 마당', FY, ribs=(2942, 2950, 2958, 2966))
for x in range(2937, 2970):                                                      # 남쪽 난간마루(걷는 Y64)
    for z in (4403, 4404, 4405): S(x, 62, z, 'stone_bricks', '난간마루 밑'); S(x, 63, z, FL1(x, z, 2937, 2969, 4403, 4405), '난간마루 바닥')
hollow(2952, 2954, 64, 66, 4406, 4406, '마당 통로')
STX = (2949, 2950, 2951)
J = [dict(n='붉은', c='red', p=(2946, 62, 4400), 곧게='east_west', 꺾어='north_west', L=(2946, 65, 4403)), dict(n='노란', c='yellow', p=(2954, 62, 4395), 곧게='east_west', 꺾어='south_west', L=(2954, 65, 4403)),
     dict(n='푸른', c='blue', p=(2962, 62, 4398), 곧게='east_west', 꺾어='south_west', L=(2962, 65, 4403))]
for x in range(2937, 2970):
    if x not in STX: S(x, 64, 4403, f'spruce_fence[east={"false" if x in (2948, 2969) else "true"},north=false,south=false,waterlogged=false,west={"false" if x in (2952, 2937) else "true"}]', '난간')
for x in STX: S(x, 63, 4403, stairs('south'), '마당 계단'); S(x, 62, 4402, stairs('south'), '마당 계단')
RY = 62; RAIL = {}; E_, N_ = 'east_west', 'north_south'
def rail(x, z, shape): RAIL[(x, RY, z)] = f'rail[shape={shape},waterlogged=false]'
UNDER = {}
def prail(x, z, shape, on): RAIL[(x, RY, z)] = f'powered_rail[powered={str(on).lower()},shape={shape},waterlogged=false]'; UNDER[(x, RY - 1, z)] = 'redstone_block' if on else 'polished_andesite'
for x in range(2940, 2951): rail(x, 4400, E_)
for z in range(4396, 4400): rail(2946, z, N_)
rail(2946, 4395, 'south_east')
for x in range(2947, 2961): rail(x, 4395, E_)
for z in (4396, 4397): rail(2954, z, N_)
rail(2954, 4398, 'north_east')
for x in range(2955, 2974): rail(x, 4398, E_)
for z in (4399, 4400): rail(2962, z, N_)
rail(2974, 4398, 'south_west')
for z in range(4399, 4412): rail(2974, z, N_)
ST = (2940, RY, 4400); END = (2974, RY, 4411)
prail(2940, 4400, E_, False); prail(2974, 4411, N_, False)
for (x, z, s) in ((2943, 4400, E_), (2950, 4400, E_), (2946, 4398, N_), (2949, 4395, E_), (2960, 4395, E_), (2957, 4398, E_), (2962, 4400, N_), (2966, 4398, E_), (2974, 4402, N_)): prail(x, z, s, True)
for j in J:
    x, y, z = j['p']; S(x, y - 1, z, j['c'] + '_concrete', f'갈림 {j["n"]} 바닥'); lx, ly, lz = j['L']
    S(lx, 64, lz, j['c'] + '_concrete', f'{j["n"]} 레버 받침'); S(lx, ly, lz, 'lever[face=floor,facing=north,powered=false]', f'{j["n"]} 갈림 레버')
    sign(lx, 64, lz + 1, 'south', [f'{j["n"]} 갈림', '끔 = 곧게', '켬 = 꺾어', '(선로를 보라)'])
sign(2951, 62, 4399, 'north', ['막힌 길', '부딪혀', '되돌아간다', '']); sign(2961, 62, 4396, 'south', ['막힌 길', '부딪혀', '되돌아간다', '']); sign(2963, 62, 4401, 'east', ['막힌 길', '부딪혀', '되돌아간다', ''])
sign(2951, 65, 4405, 'north', ['수레를 타고', '푸른 등 걸린', '동쪽 굴 끝까지', '레버로 길을 내라']); sign(2955, 65, 4405, 'north', ['수레가 떠나면', '선로는 잠긴다', '돌아온 뒤에', '레버를 바꿔라'])
sign(2939, 62, 4399, 'north', ['수레 승강장', '타면 3초 뒤', '저절로 떠난다', '내리기: 웅크리기']); S(2939, 63, 4400, 'waxed_copper_bulb[lit=true,powered=false]', '승강장 등')
STEPS += [('선로 마당 난간마루', 2953, 64, 4404), ('수레 승강장', 2940, 62, 4401)]
for x in (2939, 2945, 2951, 2957, 2963, 2968):
    for z in (4395, 4401): lamp(x, 68, z, '마당 등')
for x in (2941, 2947, 2955, 2961, 2967): lamp(x, 68, 4404, '난간마루 등')
pile(((2938, 4394, 2), (2939, 4394, 1), (2967, 4394, 2), (2968, 4394, 1), (2968, 4395, 1), (2967, 4401, 1), (2958, 4401, 1)), 62, ('spruce_planks', 'cobblestone', WOOD), '마당 짐')
# 동쪽 굴과 종점
room(2970, 2975, 4396, 4400, 61, 3, '선로 굴', FY); room(2973, 2975, 4401, 4406, 61, 3, '선로 굴', FY); room(2970, 2975, 4407, 4413, 61, 4, '종점', FY)
hollow(2973, 2975, 62, 64, 4400, 4401, '선로 굴'); hollow(2973, 2975, 62, 64, 4406, 4407, '선로 굴')
for z in range(4396, 4401):                                                      # 굴 어귀 = 푸른 구리 테
    for y in range(61, 66): S(2970, y, z, 'cave_air' if z in (4397, 4398, 4399) and y in (62, 63, 64) else 'waxed_oxidized_cut_copper', '푸른 등 굴 어귀')
for z in (4397, 4399): lamp(2969, 68, z, '굴 어귀 푸른 등', SOUL)
for (x, y, z) in ((2971, 64, 4399), (2973, 64, 4403), (2973, 65, 4408), (2971, 65, 4412)): lamp(x, y, z, '굴 등')
for p in ((2939, 4400), (2951, 4400), (2961, 4395), (2962, 4401), (2974, 4412)): S(p[0], RY, p[1], 'chiseled_stone_bricks', '선로 끝막이')
for p, s in list(RAIL.items()) + list(UNDER.items()): S(*p, s, '선로' if p[1] == RY else '동력 선로 밑')
DOOR = {1: [(2972, 62, 4414), 'south'], 2: [(2963, 62, 4425), 'west'], 3: [(2952, 43, 4406), 'north']}
STEPS.append(('종점', 2972, 62, 4411))
sign(2971, 63, 4413, 'north', ['수레를 타고', '종점에 닿으면', '철문이 열린다', '(걸어오면 안 됨)'])
# ============ ② 화물 창고 ============
room(2964, 2976, 4415, 4428, 61, 5, '화물 창고', FL1, ribs=(2966, 2974))
for (x, z) in ((2966, 4417), (2970, 4417), (2974, 4418), (2966, 4422), (2970, 4422), (2974, 4423), (2966, 4426), (2970, 4426), (2974, 4426)): lamp(x, 66, z, '창고 등')
STEPS.append(('화물 창고', 2970, 62, 4420))
NEED = {'붉은': dict(g=3, l=2, s=0), '노란': dict(g=1, l=0, s=4), '푸른': dict(g=2, l=3, s=2)}; BARR = []
for (n, c, x) in (('붉은', 'red', 2967), ('노란', 'yellow', 2970), ('푸른', 'blue', 2973)):
    S(x, 62, 4428, 'barrel[facing=north,open=false]', f'{n} 통'); S(x, 63, 4428, c + '_concrete', f'{n} 통 색'); S(x, 64, 4428, 'waxed_copper_bulb[lit=false,powered=false]', f'{n} 통 등(맞으면 켜짐)'); S(x, 65, 4428, c + '_concrete', f'{n} 통 색'); S(x, 61, 4427, c + '_concrete', f'{n} 통 앞바닥 색')
    sign(x, 63, 4427, 'north', [f'{n} 배의 통', '맞으면 위 등이', '켜진다', '']); BARR.append(dict(n=n, p=(x, 62, 4428), 등=(x, 64, 4428), 수=NEED[n]))
ITEM = {'g': ('minecraft:gunpowder', '화약 자루', 6), 'l': ('minecraft:leather', '가죽 두루마리', 5), 's': ('minecraft:sugar', '설탕 자루', 6)}
def CAR(k): return f'"minecraft:item_name":"{ITEM[k][1]}","minecraft:lore":["밀수굴 화물 · 창고의 통에 넣는다","굴을 나가면 사라진다"],"minecraft:custom_data":{{bt_d7:1b,bt_c7:"{k}"}}'
CHESTS.append(dict(곳='② 화물 상자', 키='cargo', x=2976, y=62, z=4421, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[(11, ITEM['g'][0], 6, CAR('g')), (13, ITEM['l'][0], 5, CAR('l')), (15, ITEM['s'][0], 6, CAR('s'))]))
for z, t in ((4419, ['화물 장부', '배 색과 같은', '색의 통에', '적힌 만큼 넣기']), (4420, ['붉은 배', '화약 3', '가죽 2', '']), (4421, ['노란 배', '설탕 4', '화약 1', '']), (4422, ['푸른 배', '나머지 화물', '모두', '']), (4423, ['화물은 밑의', '상자에 있다', '세 통이 맞으면', '서쪽 문이 열림'])): sign(2976, 64, z, 'west', t)
pile(((2964, 4416, 3), (2965, 4416, 2), (2964, 4417, 1), (2976, 4416, 2), (2975, 4416, 1), (2976, 4426, 2), (2964, 4420, 2), (2964, 4421, 1)), 62, ('spruce_planks', BALE, WOOD), '창고 짐')
# ============ 2층으로 ============
room(2962, 2962, 4424, 4426, 61, 3, '문 안', FL1)
for x in range(2961, 2957, -1):
    T = 61 - (2961 - x)
    for z in (4424, 4425, 4426):
        S(x, T, z, stairs('east'), '2층 계단')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '2층 계단 머리')
    shell(x, x, T - 1, T + 4, 4423, 4427, '2층 계단 벽', yf=T)
lamp(2962, 64, 4426, '2층 계단 등')
room(2946, 2957, 4421, 4429, 57, 4, '열쇠 방', FL2, ribs=(2949, 2954))
hollow(2958, 2958, 59, 61, 4424, 4426, '2층 계단 머리')
STEPS.append(('열쇠 방', 2952, 58, 4425))
for (x, z) in ((2948, 4423), (2952, 4423), (2956, 4423), (2948, 4427), (2952, 4427), (2956, 4427)): lamp(x, 61, z, '열쇠 방 등')
KEYC = '"minecraft:item_name":"녹슨 금고 열쇠","minecraft:lore":["맨 아래층 잠긴 상자의 열쇠","손에 들고 상자를 연다","굴을 나가면 사라진다"],"minecraft:max_stack_size":1,"minecraft:custom_data":{bt_d7:1b,bt_k7:1b}'
CHESTS.append(dict(곳='열쇠 상자', 키='key', x=2952, y=58, z=4429, 상태='chest[facing=north,type=single,waterlogged=false]', Items=[(13, 'minecraft:trial_key', 1, KEYC)]))
sign(2951, 59, 4429, 'north', ['금고 열쇠', '꼭 챙겨라', '맨 아래층에서', '쓴다']); sign(2953, 59, 4429, 'north', ['다음은 서쪽', '박자 낙하', '열쇠 없이', '뛰지 마라'])
pile(((2946, 4429, 2), (2947, 4429, 1), (2957, 4429, 2), (2957, 4421, 1), (2946, 4421, 2)), 58, ('spruce_planks', WOOD), '열쇠 방 짐')
# ============ ③ 박자 낙하 ============
room(2944, 2945, 4424, 4426, 57, 3, '낙하 방 통로', FL2)
room(2936, 2943, 4420, 4428, 57, 4, '낙하 방', FL2, ribs=(2937, 2942))
hollow(2944, 2945, 58, 60, 4424, 4426, '낙하 방 통로')
HX, HZ_ = (2939, 2940), (4420, 4421); GATE = [54, 51, 48]
shell(2938, 2941, 48, 57, 4419, 4422, '낙하 굴 벽', yf=40)
def plate(x, op): return f'iron_trapdoor[facing={"east" if x == 2939 else "west"},half=bottom,open={str(op).lower()},powered=false,waterlogged=false]'
for y in range(48, 58):
    for x in HX:
        for z in HZ_: S(x, y, z, plate(x, y not in GATE), '다락문' if y in GATE else '낙하 굴 안 철판(벽에 붙음)')
BULB = [[(x, y, 4419) for x in HX] for y in (61, 60, 59)]
for i, g in enumerate(BULB):
    for p in g: S(*p, 'waxed_copper_bulb[lit=false,powered=false]', f'박자 등 {i + 1}')
for (x, z) in ((2937, 4423), (2942, 4423), (2937, 4427), (2942, 4427)): lamp(x, 61, z, '낙하 방 등')
STEPS.append(('③뛰는 곳', 2940, 58, 4423))
sign(2938, 60, 4420, 'south', ['등 셋 =', '밑 다락문 셋', '켜짐 = 열림', '']); sign(2941, 60, 4420, 'south', ['등 셋이 다', '켜지는 순간', '구멍으로', '뛰어내려라']); sign(2936, 59, 4425, 'east', ['밑은 깊은 물', '다치지 않는다', '닫힌 문에 걸리면', '여기로 돌아온다'])
# ============ 3층 물웅덩이 ============
room(2936, 2943, 4417, 4426, 42, 5, '물웅덩이 방', FL3)
for x in range(2937, 2943):
    for z in range(4418, 4424):
        edge = x in (2937, 2942) or z in (4418, 4423); S(x, 40, z, 'stone_bricks', '물웅덩이 밑')
        for y in (41, 42): S(x, y, z, ('waxed_oxidized_cut_copper' if y == 42 else 'stone_bricks') if edge else 'water[level=0]', '물웅덩이 테' if edge else '물웅덩이')
for x in range(2938, 2942): S(x, 42, 4422, 'stone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=true]', '물에서 나오는 계단')
for (x, z) in ((2937, 4418), (2942, 4418), (2937, 4425), (2942, 4425), (2940, 4424)): lamp(x, 47, z, '물웅덩이 등', LANT3)
STEPS.append(('물웅덩이 옆', 2940, 43, 4424))
room(2939, 2945, 4411, 4413, 42, 3, '3층 통로', FL3); room(2939, 2941, 4414, 4416, 42, 3, '3층 통로', FL3)
hollow(2939, 2941, 43, 45, 4413, 4417, '3층 통로')
lamp(2940, 45, 4415, '3층 통로 등', LANT3); lamp(2943, 45, 4412, '3층 통로 등', LANT3)
sign(2942, 44, 4417, 'south', ['금고 앞방', '← 북쪽 굴로', '', ''])
# ============ ④ 금고 앞방·금고 ============
room(2946, 2958, 4407, 4414, 42, 5, '금고 앞방', FL3, ribs=(2949, 2955))
hollow(2945, 2945, 43, 45, 4411, 4413, '3층 통로')
STEPS.append(('금고 앞방', 2952, 43, 4410))
for (x, z) in ((2948, 4408), (2952, 4409), (2956, 4408), (2948, 4413), (2952, 4413), (2956, 4413)): lamp(x, 47, z, '금고 앞방 등', LANT3)
SEAL = '"minecraft:item_name":"밀수꾼의 인장","minecraft:lore":["지니고 금고 문 앞에 서면","문이 열린다","굴을 나가면 사라진다"],"minecraft:max_stack_size":1,"minecraft:custom_data":{bt_d7:1b,bt_s7:1b}'
CHESTS.append(dict(곳='④ 잠긴 상자', 키='locked', x=2958, y=43, z=4410, 상태='chest[facing=west,type=single,waterlogged=false]', 잠금='{items:"minecraft:trial_key",predicates:{"minecraft:custom_data":{bt_k7:1b}}}', Items=[(13, 'minecraft:nautilus_shell', 1, SEAL)]))
sign(2958, 45, 4410, 'west', ['잠긴 상자', '녹슨 금고 열쇠를', '손에 들고', '열어라']); sign(2958, 45, 4412, 'west', ['열쇠가 없으면', '남쪽 계단으로', '올라가 2층에서', '가져와라'])
sign(2953, 45, 4407, 'south', ['금고 문', '밀수꾼의 인장을', '지니고 앞에', '서면 열린다']); sign(2951, 45, 4414, 'north', ['나가는 계단', '맨 위 레버를', '당기면 들머리', '다락문이 열림'])
room(2946, 2958, 4395, 4405, 42, 5, '밀수꾼 금고', FL3, ribs=(2949, 2955))
STEPS.append(('밀수꾼 금고', 2952, 43, 4401))
for (x, z) in ((2948, 4397), (2952, 4397), (2956, 4397), (2948, 4403), (2952, 4402), (2956, 4403)): lamp(x, 47, z, '금고 등', LANT3)
CHESTS.append(dict(곳='금고 보물 상자(금·음식)', 키='treasure', x=2951, y=43, z=4396, 상태='chest[facing=south,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_ingot', 6, None), (15, 'minecraft:bread', 6, None)]))
CHESTS.append(dict(곳='금고 보물 상자(보물표)', 키='loot', x=2953, y=43, z=4396, 상태='chest[facing=south,type=single,waterlogged=false]', 보물표='minecraft:chests/simple_dungeon', Items=[]))
for x in range(2950, 2955): S(x, 42, 4396, 'waxed_copper_block', '보물 단')
pile(((2946, 4395, 3), (2947, 4395, 2), (2946, 4396, 1), (2958, 4395, 3), (2957, 4395, 1), (2958, 4396, 2), (2946, 4405, 2), (2958, 4405, 2), (2958, 4404, 1), (2946, 4400, 1), (2958, 4400, 1)), 43, ('spruce_planks', 'waxed_copper_block', WOOD, BALE), '금고 짐')
sign(2950, 44, 4395, 'south', ['보물은', '나눠 가져라', '조각은 저절로', '들어온다'])
# ============ 지름길: 앞방 남쪽 → 3×3 돌음 계단 → 사다리 → 들머리 바닥 다락문 ============
shell(2948, 2952, 42, 62, 4415, 4419, '돌음 계단 벽', yf=40); hollow(2949, 2951, 43, 62, 4416, 4418, '돌음 계단')
for x in range(2949, 2952):
    for z in range(4416, 4419): S(x, 42, z, 'stone_bricks', '돌음 계단 바닥')
for y in range(43, 62): S(2950, y, 4417, 'stripped_spruce_log[axis=y]', '돌음 계단 가운데 기둥')
hollow(2950, 2950, 43, 45, 4415, 4415, '돌음 계단 어귀'); S(2950, 42, 4415, 'stone_bricks', '돌음 계단 어귀 바닥')
RING = [(2950, 4416), (2951, 4416), (2951, 4417), (2951, 4418), (2950, 4418), (2949, 4418), (2949, 4417), (2949, 4416)]
for k in range(1, 33):                                                           # 한 바퀴 4칸, 반 칸씩 오름
    x, z = RING[k % 8]; S(x, (43 + (k - 1) // 2) if k % 2 else (42 + k // 2), z, 'stone_brick_slab[type=bottom,waterlogged=false]' if k % 2 else 'stone_bricks', '돌음 계단')
S(2951, 58, 4416, 'stone_bricks', '사다리 밑')
for y in (46, 50, 54, 58): S(2952, y, 4417, 'sea_lantern', '돌음 계단 벽 등'); S(2948, y + 2, 4417, 'sea_lantern', '돌음 계단 벽 등')
for y in range(59, 63): S(2951, y, 4416, 'ladder[facing=west,waterlogged=false]', '지름길 사다리')
S(*TRAP, 'iron_trapdoor[facing=west,half=top,open=false,powered=false,waterlogged=false]', '지름길 다락문(밑에서만 열림)'); S(2950, 63, 4416, 'polished_andesite', '다락문 옆 바닥(밑 레버가 힘을 줌)')
S(*LEV, 'lever[face=ceiling,facing=west,powered=false]', '다락문 레버'); sign(2949, 65, 4416, 'east', ['바닥 다락문', '밑에서만', '열린다', ''])
STEPS += [('돌음 계단 밑', 2950, 43, 4416), ('돌음 계단 맨 위', 2950, 59, 4416)]
for n, (p, f) in DOOR.items():                                                   # 철문 + 안쪽 단추
    x, y, z = p; S(x, y - 1, z, 'polished_andesite', f'문 {n} 밑')
    for i, hf in enumerate(('lower', 'upper')): S(x, y + i, z, f'iron_door[facing={f},half={hf},hinge=left,open=false,powered=false]', f'철문 {n}')
BTN = {1: ((2971, 63, 4415), 'south'), 2: ((2962, 63, 4424), 'west'), 3: ((2951, 44, 4405), 'north')}
for n, (p, f) in BTN.items(): S(*p, f'stone_button[face=wall,facing={f},powered=false]', f'문 {n} 안쪽 단추')
sign(2970, 63, 4415, 'south', ['닫혀 있으면', '단추로 나간다', '', '']); sign(2962, 63, 4426, 'west', ['닫혀 있으면', '건너편 단추로', '나간다', '']); sign(2950, 44, 4405, 'north', ['닫혀 있으면', '단추로 나간다', '', ''])
for c in CHESTS: S(c['x'], c['y'], c['z'], c['상태'], c['곳'])
for sg in SIGNS: S(sg['x'], sg['y'], sg['z'], sg['상태'], '표지')


# ======================= 공용 =======================
def after(p, st=None): s = (st or {}).get(p) or D.get(p); return (s if s else cur(*p)).replace('minecraft:', '')
def nm(s): return s.split('[')[0]
def prop(s, k):
    if '[' in s:
        for kv in s[s.index('[') + 1:-1].split(','):
            a, b = kv.split('=')
            if a == k: return b
DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}; OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
def add(p, n): q = DIRS[n]; return (p[0] + q[0], p[1] + q[1], p[2] + q[2])
OPEN = {}
for n, (p, f) in DOOR.items():
    for i, hf in enumerate(('lower', 'upper')): OPEN[(p[0], p[1] + i, p[2])] = f'iron_door[facing={f},half={hf},hinge=left,open=true,powered=false]'
OPEN[TRAP] = 'iron_trapdoor[facing=west,half=top,open=true,powered=true,waterlogged=false]'; OPEN[LEV] = 'lever[face=ceiling,facing=west,powered=true]'
for y in GATE:
    for x in HX:
        for z in HZ_: OPEN[(x, y, z)] = plate(x, True)
for b in BARR: OPEN[b['등']] = 'waxed_copper_bulb[lit=true,powered=false]'
for g in BULB:
    for p in g: OPEN[p] = 'waxed_copper_bulb[lit=true,powered=false]'
for j in J: OPEN[j['p']] = f'rail[shape={j["꺾어"]},waterlogged=false]'; OPEN[j['L']] = 'lever[face=floor,facing=north,powered=true]'
# ======================= 빛 =======================
LIGHT = {'soul_lantern': 10, 'sea_lantern': 15, 'waxed_copper_lantern': 15, 'waxed_oxidized_copper_lantern': 15}
THIN = {'ladder', 'lever', 'rail', 'powered_rail', 'iron_door', 'iron_trapdoor', 'spruce_trapdoor', 'chest', 'stone_button', SIGN, 'water', 'spruce_fence', 'iron_chain', 'soul_lantern', 'waxed_copper_lantern', 'waxed_oxidized_copper_lantern'} | PLANT
PASS = set(AIRS) | THIN
BX, BY, BZ = (2930, 2981), (36, 92), (4389, 4435)
def emit(s): n = nm(s); return 15 if n == 'waxed_copper_bulb' and 'lit=true' in s else LIGHT.get(n, 0)
def light_map(st=None):
    sh = (BX[1] - BX[0], BY[1] - BY[0], BZ[1] - BZ[0]); Lm = np.zeros(sh, np.int8); tr = np.zeros(sh, bool); q = collections.deque()
    for i in range(sh[0]):
        for j in range(sh[1]):
            for k in range(sh[2]):
                s = after((BX[0] + i, BY[0] + j, BZ[0] + k), st); n = nm(s); tr[i, j, k] = n in PASS or n.endswith(('_slab', '_stairs')); e = emit(s)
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
        if nm(after(p, st)) not in AIRS + ('rail', 'powered_rail') or p[1] >= G(p[0], p[2]) - 1: continue
        x, y, z = p
        if nm(after((x, y - 1, z), st)) in PASS - {'iron_trapdoor'}: continue
        v = int(Lm[x - BX[0], y - BY[0], z - BZ[0]]); lo[v] += 1
        if v < th: out.append(p)
    return out, lo
filled = []
for _ in range(6):                                                               # 글과 길이 보이게 빛 6 이상까지 채움
    left, _lo = lights(None, 6)
    if not left: break
    while left:
        x, y, z = left[0]; yy = y
        while nm(after((x, yy + 1, z))) in AIRS: yy += 1
        if yy - y >= 2: S(x, yy, z, LANT3 if y < 50 else LANT, '빛 채움 등'); filled.append((x, yy, z))
        else: NOTES.append(f'빛 채움 못 함 {left[0]}')
        left = [p for p in left if abs(p[0] - x) + abs(p[1] - y) + abs(p[2] - z) > 7]
for p in list(D):                                                                # 바뀐 땅 위에 남는 풀 치움
    u = add(p, 'up')
    if curn(*u) in PLANT and u not in D and nm(after(p)) not in ('grass_block', 'dirt', 'gravel'):
        while curn(*u) in PLANT: S(*u, 'air', '풀 치움'); u = add(u, 'up')
# ======================= 검사 =======================
chk = {}
STATES = set(D.values()) | set(OPEN.values()); chk['jar에 없는 블록·속성'] = [(s, jarchk.check(s)) for s in sorted(STATES) if jarchk.check(s)]
NL = set(zipfile.ZipFile(jarchk.JAR).namelist()); chk['jar에 없는 물건'] = [i for i in ('gunpowder', 'leather', 'sugar', 'trial_key', 'nautilus_shell', 'gold_ingot', 'bread', 'echo_shard', 'minecart') if f'assets/minecraft/items/{i}.json' not in NL]
chk['자작'] = sum('birch' in s for s in D.values())
def tw(t): return sum(9 if ord(c) > 0x1100 and c not in '←→↓·' else 4 if c == ' ' else 6 for c in t)
chk['표지 한 줄 90칸 넘음'] = [(t, tw(t)) for s in SIGNS for t in s['글'] if tw(t) > 90]
chk['자연 땅·빈칸이 아닌 것을 바꾸는 칸'] = [(k, cur(*k), WHY.get(k)) for k in D if curn(*k) not in NATURAL | set(AIRS) | PLANT]
chk['입구 둘레 밖 겉 땅 바뀐 칸'] = [k for k in D if k[1] >= G(k[0], k[2]) - 1 and not (ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3])]
chk['가장 얇은 덮개(입구 둘레 밖)'] = sorted(((G(k[0], k[2]) - k[1], k) for k in D if not (ENT[0] <= k[0] <= ENT[1] + 3 and ENT[2] <= k[2] <= ENT[3])))[:3]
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
chk['물 샘(물 옆·밑이 빈칸)'] = [(p, dn) for p, s in D.items() if nm(s) == 'water' or 'waterlogged=true' in s for dn in ('north', 'south', 'east', 'west', 'down') if not (solid(add(p, dn)) or nm(after(add(p, dn))) == 'water')]
chk['서는 자리 문제'] = [s for s in STEPS if not (solid((s[1], s[2] - 1, s[3])) and all(nm(after((s[1], s[2] + i, s[3]))) in AIRS for i in (0, 1)))]
dk, lo = lights(); dko, loo = lights(OPEN); chk['서는 칸 빛 0(처음)'] = dk; chk['서는 칸 빛 0(다 풀린 뒤)'] = dko; chk['서는 칸 블록 빛 분포'] = {str(k): lo[k] for k in sorted(lo)}; chk['빛 채움 등'] = filled
SH = {E_: ('east', 'west'), N_: ('north', 'south'), 'south_east': ('south', 'east'), 'south_west': ('south', 'west'), 'north_east': ('north', 'east'), 'north_west': ('north', 'west')}
def route(levers):                                                               # 선로를 따라가 봄
    shp = {p: prop(s, 'shape') for p, s in RAIL.items()}
    for j, on in zip(J, levers): shp[j['p']] = j['꺾어'] if on else j['곧게']
    p, frm, path = ST, 'west', [ST]
    for _ in range(200):
        a, b = SH[shp[p]]
        if frm not in (a, b): return '어긋남', p, path
        o = b if frm == a else a; q = add(p, o)
        if q not in shp: return ('종점' if p == END else '막힌 길' if solid(q) else '끝막이 없음'), p, path
        p, frm = q, OPP[o]; path.append(p)
chk['레버 여덟 가지(붉·노·푸)'] = {''.join('켬' if v else '끔' for v in c): [route(c)[0], route(c)[1], len(route(c)[2])] for c in [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]}
chk['수레 길 머리 위 막힘'] = [(p, dy) for p in RAIL for dy in (1, 2) if nm(after((p[0], p[1] + dy, p[2]))) not in AIRS]


# ======================= 걷기 =======================
class W:
    def __init__(s, doors=(), trap=0, gate=0): s.st = {k: v for k, v in OPEN.items() if (nm(v) == 'iron_door' and any(k[0] == DOOR[n][0][0] and k[2] == DOOR[n][0][2] for n in doors)) or (trap and k == TRAP) or (gate and k[1] in GATE and k[0] in HX and k[2] in HZ_)}
    def free(s, p):
        t = after(p, s.st); n = nm(t)
        if n in ('iron_door', 'iron_trapdoor', 'spruce_trapdoor'): return 'open=true' in t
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
                a_, b_ = x + dx, z + dz                                          # 깊이 떨어지기(낙하 굴)
                if s.free((a_, y, b_)) and s.free((a_, y + 1, b_)):
                    yy = y
                    while yy > 38 and not s.stand((a_, yy, b_)) and s.free((a_, yy - 1, b_)): yy -= 1
                    if s.stand((a_, yy, b_)): nb.append((a_, yy, b_))
            for dy in (1, -1):
                p = (x, y + dy, z)
                if (s.lad((x, y, z)) or s.lad((x, y - 1, z))) and s.free(p) and s.free((x, y + dy + 1, z)): nb.append(p)
            for p in nb:
                if p not in seen and BX[0] < p[0] < BX[1] - 1 and 39 <= p[1] <= 90 and BZ[0] < p[2] < BZ[1] - 1: seen.add(p); q.append(p); s.par[p] = (x, y, z)
        return seen
SP = {s[0]: tuple(s[1:]) for s in STEPS}; WK = {}
def reach(a='입구 앞(바깥)', **k): R = W(**k).walk(SP[a]); return [n for n, p in SP.items() if p in R]
WK['모두 닫힘'] = reach(); WK['문1'] = reach(doors=(1,)); WK['문1·2(다락문 셋 닫힘)'] = reach(doors=(1, 2)); WK['문1·2 + 박자 맞춤'] = reach(doors=(1, 2), gate=1); WK['문1·2·3 + 박자'] = reach(doors=(1, 2, 3), gate=1)
WK['금고 → 바깥(단추·레버)'] = '입구 앞(바깥)' in reach('밀수꾼 금고', doors=(3,), trap=1); WK['물웅덩이(열쇠 없음) → 바깥'] = '입구 앞(바깥)' in reach('물웅덩이 옆', trap=1)
WK['들머리 → 돌음 계단(다락문 닫힘, 빈 목록이어야)'] = [n for n in reach('들머리') if '돌음' in n]; WK['종점 → 들머리(문1 닫힘)'] = '들머리' in reach('종점')
WK['창고 → 들머리(단추로 문1)'] = '들머리' in reach('화물 창고', doors=(1,)); WK['2층 → 들머리(단추로 문2·1)'] = '들머리' in reach('열쇠 방', doors=(1, 2))
chk['동선'] = WK
G2 = W(doors=(1, 2, 3), gate=1, trap=1); inr = sorted(p for p in G2.walk(SP['입구 앞(바깥)']) if p in D and p[1] < 80); good = set()
chk['안의 닿는 칸'] = len(inr); stuck = []
for p in inr[::23]:
    if SP['입구 앞(바깥)'] not in G2.walk(p): stuck.append(p)
chk['안에서 바깥으로 못 나오는 자리(23칸마다 하나)'] = stuck
chk['메모'] = NOTES
fixes = [dict(x=k[0], y=k[1], z=k[2], 전=cur(*k), 후='minecraft:' + s, 무엇=WHY.get(k, '')) for k, s in sorted(D.items()) if cur(*k).replace('minecraft:', '') != s]
chk['바뀌는 칸'] = len(fixes); chk['리전'] = sorted({f"r.{f['x'] >> 9}.{f['z'] >> 9}.mca" for f in fixes}); chk['청크'] = len({(f['x'] >> 4, f['z'] >> 4) for f in fixes}); chk['범위'] = [[min(f[a] for f in fixes), max(f[a] for f in fixes)] for a in 'xyz']
chk['바뀌는 칸의 지금 블록'] = collections.Counter(curn(f['x'], f['y'], f['z']) for f in fixes).most_common()
def JD(n, o, i=None): json.dump(o, open(os.path.join(HERE, n), 'w', encoding='utf8'), ensure_ascii=False, indent=i, default=str)
JD('던전7호_칸.json', dict(칸=fixes, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS)); JD('던전7호_검사.json', chk, 1); JD('던전7호_열림.json', {f'{k[0]},{k[1]},{k[2]}': v for k, v in OPEN.items()})
JD('던전7호_장치.json', dict(승강장=ST, 종점=END, 갈림=J, 문={str(n): dict(p=p, 닫힘=[D[(p[0], p[1] + i, p[2])] for i in (0, 1)], 열림=[OPEN[(p[0], p[1] + i, p[2])] for i in (0, 1)]) for n, (p, f) in DOOR.items()}, 통=BARR, 화물={k: [v[0], v[1], v[2], CAR(k)] for k, v in ITEM.items()},
   다락문=[[(x, y, z, plate(x, False), plate(x, True)) for x in HX for z in HZ_] for y in GATE], 박자등=BULB, 지름길=[LEV, TRAP], 처음={f'{k[0]},{k[1]},{k[2]}': D[k] for k in OPEN}), 1)
print(json.dumps(chk, ensure_ascii=False, default=str, indent=None).replace('], "', '],\n"').replace('}, "', '},\n"')[:9000])
