r"""16-0 던전3 '돌무덤 밑 얼음 굴' 칸 설계(툰드라, 돌무덤 남쪽 발치). 판독_d3.npz(기준 복사본) → 던전3_칸.json, 던전3_검사.json, 던전3_장치.json(되돌림·시험이 쓰는 자리).
모험 모드 기준: ① 얼음 미끄럼(끝 상자 = 가죽 장화) ② 과녁 활쏘기(과녁마다 기억줄, 셋 다 맞으면 큰 방 북쪽 철문) ③ 가루눈 건너기(장화 없으면 밑 굴로 빠져 복도 들머리로 걸어 돌아옴)
층: 1층 바닥 Y94(걷는 Y95), 미끄럼 방 아래 바닥 Y92(걷는 Y93), 2층 바닥 Y86(걷는 Y87), 가루눈 밑 굴 바닥 Y83(걷는 Y84).
python -I -X utf8 던전3_설계.py"""
import os, sys, json, hashlib, collections, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '소재다시'))
import jarchk
d = np.load(os.path.join(HERE, '판독_d3.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
KEYS = json.load(open(os.path.join(HERE, 'names_d3.json'), encoding='utf8')); GG = np.load(os.path.join(HERE, 'd3_G.npy'))
def cur(x, y, z): return KEYS[V[y + 64, z - Z0, x - X0]]
def curn(x, y, z): return cur(x, y, z).split('[')[0].replace('minecraft:', '')
def G(x, z): return int(GG[z - Z0, x - X0])
NATURAL = {'stone', 'andesite', 'dirt', 'snow_block', 'gravel', 'grass_block', 'coarse_dirt'}
AIRS = ('air', 'cave_air')
TOMB = (4521, 908, 4534, 929, 126, 140)              # 돌무덤 상자(x1 z1 x2 z2 y1 y2)
def near_tomb(x, y, z): return TOMB[0] - 6 <= x <= TOMB[2] + 6 and TOMB[1] - 6 <= z <= TOMB[3] + 6 and TOMB[4] - 6 <= y <= TOMB[5] + 6
D = {}; WHY = {}; NOTES = []
F1, F2 = 94, 86
def h(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:6], 16)
def S(x, y, z, st, why=''):
    D[(x, y, z)] = st
    if why: WHY[(x, y, z)] = why
def wall(x, y, z, yf):                                  # 밑단 두 줄·천장 = 깎은 심층암, 그 위 = 꽁꽁 언 얼음(큰 덩이로 푸른 얼음)
    if y <= yf + 1: return 'deepslate_tiles'
    return 'blue_ice' if h(x // 3, y // 2, z // 3) % 7 == 0 else 'packed_ice'
def shell(x0, x1, y0, y1, z0, z1, why='벽', yf=None):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or y in (y0, y1) or z in (z0, z1)) and (x, y, z) not in D and curn(x, y, z) in NATURAL and not near_tomb(x, y, z) and y < G(x, z) - 1:
                    S(x, y, z, wall(x, y, z, y0 if yf is None else yf), why)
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
def FL1(x, z, x0, x1, z0, z1): return 'polished_deepslate' if x in (x0, x1) or z in (z0, z1) else 'snow_block'     # 1층 띠 = 매끄러운 심층암
def FL2(x, z, x0, x1, z0, z1): return 'dark_prismarine' if x in (x0, x1) or z in (z0, z1) else 'snow_block'          # 2층 띠 = 짙은 프리즈머린
def FD(*a): return 'deepslate_tiles'
LANT = 'soul_lantern[hanging=true,waterlogged=false]'; SIGN = 'spruce_wall_sign'
CHESTS = []; SIGNS = []; STEPS = []; DUST = {}; DEV = {}
def wire(x, y, z, why): DUST[(x, y, z)] = 0; S(x, y, z, 'redstone_wire', why)
def sign(x, y, z, facing, lines):
    st = f'{SIGN}[facing={facing},waterlogged=false]'; S(x, y, z, st, '표지'); SIGNS.append(dict(x=x, y=y, z=z, 상태=st, 글=lines))
def lamp(x, y, z, why='등'): S(x, y, z, LANT, why)
# ============ 지상 입구: 돌무덤 남쪽 발치 가파른 비탈(z936–937)의 돌 문틀 → 북쪽으로 내려가는 계단 11단 → 꺾어 동쪽 11단 ============
EX = (4530, 4531, 4532); ENT = (4527, 4535, 934, 940)
for x in EX:
    for z in (936, 937):
        S(x, 116, z, 'polished_deepslate', '입구 문턱')
        for y in range(117, 120):
            if z == 936 or curn(x, y, z) not in AIRS: S(x, y, z, 'air', '입구 구멍')
for x in (4529, 4533):
    for y in range(114, 121): S(x, y, 936, 'deepslate_bricks' if y < 120 else 'polished_deepslate', '입구 문설주')
for x in EX: S(x, 120, 936, 'polished_deepslate', '입구 윗돌'); S(x, 121, 936, 'packed_ice', '입구 윗돌 위 얼음')
for x in (4529, 4533): S(x, 121, 936, 'snow_block', '문설주 위 눈')
lamp(4531, 119, 936, '입구 등')
sign(4533, 118, 937, 'south', ['돌무덤 밑', '얼음 굴', '↓ 내려가는 길', ''])
STEPS.append(('입구 앞(바깥)', 4531, 117, 938))
for z in range(925, 936):
    T = 116 - (935 - z)
    for x in EX:
        S(x, T, z, 'polished_deepslate_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]', '입구 계단 1')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '입구 계단 1 머리')
    shell(4529, 4533, T - 1, T + 4, z, z, '입구 계단 1 벽', yf=T)
    if z in (927, 931): lamp(4531, T + 3, z, '계단 등')
room(4530, 4532, 922, 924, 105, 4, '계단참', FL1); lamp(4531, 109, 923, '계단참 등')
for x in range(4533, 4544):
    T = 105 - (x - 4533)
    for z in (922, 923, 924):
        S(x, T, z, 'polished_deepslate_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]', '입구 계단 2')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '입구 계단 2 머리')
    shell(x, x, T - 1, T + 4, 921, 925, '입구 계단 2 벽', yf=T)
    if x in (4536, 4540): lamp(x, T + 3, 923, '계단 등')
STEPS.append(('계단참', 4531, 106, 923))
# ============ 1층 A 들머리 ============
room(4544, 4548, 916, 927, F1, 5, '들머리', FL1)
for z in (922, 923, 924): hollow(4543, 4543, 96, 98, z, z, '입구 계단 2 머리')
STEPS.append(('들머리', 4546, 95, 920))
for (x, z) in ((4546, 918), (4546, 922), (4546, 926)): lamp(x, 99, z, '들머리 등')
sign(4548, 96, 920, 'west', ['길 끝 큰 방에서', '미끄럼 방: 장화', '과녁 방: 활쏘기', '둘 다 들러라'])
S(4548, F1, 925, 'iron_trapdoor[facing=west,half=top,open=false,powered=false,waterlogged=false]', '지름길 철 다락문(들머리 바닥, 밑에서만 열림)')
S(4547, F1, 925, 'polished_deepslate', '다락문 옆 바닥(밑 레버가 힘을 줌)')
sign(4548, 96, 927, 'north', ['나오는 문', '안쪽에서만', '열린다', ''])
# ============ 1층 B 얼음 기둥 큰 방 ============
room(4537, 4543, 916, 918, F1, 3, 'A→B 통로', FL1); lamp(4540, 97, 917, '통로 등')
room(4521, 4536, 906, 918, F1, 6, '큰 방', FL1)
STEPS.append(('큰 방', 4529, 95, 912))
for (x0, z0) in ((4524, 908), (4532, 908), (4524, 915), (4532, 915)):
    for x in (x0, x0 + 1):
        for z in (z0, z0 + 1):
            for y in range(95, 101): S(x, y, z, 'polished_deepslate' if y in (95, 100) else ('blue_ice' if y in (97, 98) else 'packed_ice'), '얼음 기둥')
for (x, z) in ((4529, 909), (4529, 915), (4522, 912), (4535, 912), (4522, 907), (4522, 917), (4535, 907)): lamp(x, 100, z, '큰 방 등')
sign(4521, 96, 913, 'east', ['← 미끄럼 방', '끝 상자에', '가죽 장화', '(아래층에서 씀)'])
sign(4536, 96, 913, 'west', ['← 과녁 방', '셋을 맞히면', '이 방 구석의', '철문이 열린다'])
sign(4534, 96, 906, 'south', ['닫힌 철문 →', '옆 과녁 방의', '과녁 셋을 맞히면', '열린다'])
# ============ 1층 ① 얼음 미끄럼 방 ============
room(4519, 4520, 915, 917, F1, 3, 'B→① 통로', FL1)
shell(4507, 4519, 92, 101, 896, 919, '미끄럼 방 벽', yf=93)
hollow(4508, 4518, 93, 100, 897, 918, '미끄럼 방')
for z in (915, 916, 917): hollow(4519, 4519, 95, 97, z, z, 'B→① 통로')
for x in range(4508, 4519):
    for z in range(900, 915): S(x, 92, z, 'snow_block', '①아래 바닥(떨어지면 여기)')
    for z in list(range(915, 919)) + list(range(897, 900)):
        S(x, 93, z, 'deepslate_tiles', '①턱 밑'); S(x, 94, z, FL1(x, z, 4508, 4518, 915 if z >= 915 else 897, 918 if z >= 915 else 899), '①들머리 턱' if z >= 915 else '①끝 턱')
LANE = {}                                              # (a, r) → 'I' 푸른 얼음 / 'P' 눈 디딤. a = x-4508, r = 914-z
def seg(k, a0, a1, r0, r1):
    for a in range(a0, a1 + 1):
        for r in range(r0, r1 + 1): LANE[(a, r)] = k
seg('I', 4, 5, 0, 3); seg('P', 4, 5, 5, 6); seg('I', 6, 8, 5, 6); seg('P', 9, 10, 5, 6); seg('I', 9, 10, 8, 9); seg('P', 9, 10, 10, 11)
seg('I', 3, 7, 10, 11); seg('P', 0, 2, 10, 11); seg('I', 0, 1, 14, 14)
for (a, r), k in LANE.items():
    S(4508 + a, 93, 914 - r, 'packed_ice', '①길 받침'); S(4508 + a, 94, 914 - r, 'blue_ice' if k == 'I' else 'snow_block', '①푸른 얼음 길' if k == 'I' else '①눈 디딤(멈추는 곳)')
for (a, r_) in ((4, 7), (5, 7), (9, 12), (10, 12)):        # 디딤 뒤 얼음 막이: 미끄러져 온 사람이 부딪혀 멈춤(2칸 높이, 위로 못 오름)
    for y in (93, 94, 95, 96): S(4508 + a, y, 914 - r_, 'packed_ice' if y < 96 else 'blue_ice', '①얼음 막이(부딪혀 멈춤)')
for x in (4517, 4518): S(x, 93, 914, 'polished_deepslate_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]', '①돌아오는 디딤')
STEPS += [('①들머리 턱', 4516, 95, 916), ('①아래 바닥', 4515, 93, 911), ('①장화 상자 앞', 4513, 95, 898)]
BOOT_LORE = '"minecraft:lore":["아래층 가루눈 위를 걷게 해 준다","발에 신고 건넌다","굴을 나가면 눈처럼 녹아 사라진다"],"minecraft:unbreakable":{},"minecraft:custom_data":{bt_d3:1b}'
CHESTS.append(dict(곳='① 장화 상자', 키='boots', x=4513, y=95, z=897, 상태='chest[facing=south,type=single,waterlogged=false]', Items=[(11, 'minecraft:leather_boots', 1, '"minecraft:item_name":"눈길 장화",' + BOOT_LORE), (15, 'minecraft:leather_boots', 1, '"minecraft:item_name":"눈길 장화",' + BOOT_LORE)]))
sign(4515, 96, 918, 'north', ['푸른 얼음은', '몹시 미끄럽다', '흰 눈 디딤에서', '멈추며 건너라'])
sign(4517, 96, 918, 'north', ['떨어져도 된다', '아래 구석의', '계단으로 올라와', '다시 하면 된다'])
sign(4511, 96, 897, 'south', ['장화를 꺼내', '발에 신어라', '아래층 가루눈에', '빠지지 않는다'])
sign(4515, 96, 897, 'south', ['돌아갈 때는', '그냥 뛰어내려', '건너편 구석의', '계단으로 간다'])
for (x, z) in ((4510, 917), (4516, 917), (4511, 911), (4516, 906), (4510, 904), (4513, 908), (4510, 898), (4516, 898)): lamp(x, 100, z, '미끄럼 방 등')
# ============ 1층 ② 과녁 방 ============
room(4540, 4548, 901, 913, F1, 6, '과녁 방', FL1)
room(4537, 4539, 910, 912, F1, 3, 'B→② 통로', FL1)
STEPS.append(('②쏘는 곳', 4543, 95, 911))
for x in range(4540, 4549):
    cs = ','.join(f'{k}={"low" if (k == "east" and x < 4548) or (k == "west" and x > 4540) else "none"}' for k in ('east', 'north', 'south', 'west'))
    if x == 4540: cs = 'east=low,north=none,south=none,west=low'
    if x == 4548: cs = 'east=low,north=none,south=none,west=low'
    S(x, 95, 908, f'deepslate_tile_wall[{cs},up=true,waterlogged=false]', '②낮은 담')
S(4540, 95, 907, 'snow_block', '②담 너머에서 돌아오는 디딤')
BOW = '"minecraft:lore":["과녁 방의 낮은 담 너머","과녁 셋을 맞힌다","굴을 나가면 눈처럼 녹아 사라진다"],"minecraft:custom_data":{bt_d3:1b}'
CHESTS.append(dict(곳='② 활 상자', 키='bow', x=4548, y=95, z=912, 상태='chest[facing=west,type=single,waterlogged=false]',
                   Items=[(11, 'minecraft:bow', 1, '"minecraft:item_name":"얼음 굴의 활","minecraft:unbreakable":{},' + BOW), (15, 'minecraft:arrow', 16, '"minecraft:item_name":"얼음 굴의 화살",' + BOW)]))
TX = (4541, 4544, 4547); TY = 97
for i, x in enumerate(TX):
    n = f'②과녁{i + 1}'
    S(x, TY, 900, 'target[power=0]', n); S(x + 1, TY, 900, 'redstone_lamp[lit=false]', n + ' 등(맞으면 켜진 채 남음)')
    S(x, TY, 899, 'repeater[delay=1,facing=south,locked=false,powered=false]', n + ' 중계기(과녁 → 기억줄)')
    for (dx, z) in ((0, 898), (1, 898), (0, 896), (1, 896), (1, 899)): wire(x + dx, TY, z, n + ' 기억줄')
    S(x, TY, 897, 'repeater[delay=1,facing=south,locked=false,powered=false]', n + ' 기억 중계기 1'); S(x + 1, TY, 897, 'repeater[delay=1,facing=north,locked=false,powered=false]', n + ' 기억 중계기 2')
    for dx in (0, 1):
        for z in (896, 897, 898, 899):
            S(x + dx, TY - 1, z, 'polished_deepslate', n + ' 장치 받침'); S(x + dx, TY + 1, z, 'deepslate_tiles', n + ' 장치 덮개')
    S(x + 2, TY - 1, 896, 'redstone_wall_torch[facing=east,lit=true]', n + ' 반전 횃불(안 맞았으면 켜짐)')
    S(x + 2, TY, 896, 'light_blue_stained_glass', n + ' 횃불 위 유리(힘이 옆 기억줄로 새지 않게)')
    for yy in (96, 98):                                  # 과녁 테
        for dx in (0, 1): S(x + dx, yy, 900, 'polished_deepslate', '②과녁 테')
for x in range(4537, 4550):
    S(x, 94, 896, 'polished_deepslate', '②모음줄 받침')
    if x != 4540: wire(x, 95, 896, '②모음줄(하나라도 안 맞았으면 힘)')
S(4540, 95, 896, 'repeater[delay=1,facing=east,locked=false,powered=true]', '②모음줄 중계기')
for z in range(897, 900): S(4537, 94, z, 'polished_deepslate', '②모음줄 받침'); wire(4537, 95, z, '②모음줄')
S(4537, 94, 900, 'polished_deepslate', '②모음줄 받침'); S(4537, 95, 900, 'repeater[delay=1,facing=north,locked=false,powered=true]', '②모음줄 내림 중계기')
S(4537, 95, 901, 'polished_deepslate', '②내림 블록(중계기가 힘 → 밑 줄)')
for z in range(901, 905): S(4537, 93, z, 'polished_deepslate', '②모음줄 받침'); wire(4537, 94, z, '②모음줄(아래)')
for z in range(902, 906): S(4537, 95, z, 'polished_deepslate', '②모음줄 덮개')
S(4537, 94, 905, 'polished_deepslate', '②문 횃불 받침(모음줄이 힘)')
S(4536, 94, 905, 'redstone_wall_torch[facing=west,lit=false]', '②문 횃불(셋 다 맞으면 켜짐)'); S(4536, 95, 905, 'polished_deepslate', '②문 옆 벽(힘 전달)')
# 가림: 과녁2 앞 얼음 기둥, 과녁3 앞 얼음 벽과 틈
for y in range(95, 101):
    for x in (4544, 4545): S(x, y, 904, 'packed_ice', '②얼음 기둥(과녁2 가림)')
    for x in (4546, 4547, 4548):
        if not (x == 4546 and y in (97, 98)): S(x, y, 903, 'blue_ice' if y in (95, 100) else 'packed_ice', '②얼음 벽(과녁3 가림, 서쪽 틈)')
sign(4547, 96, 913, 'north', ['상자의 활과 화살로', '낮은 담 너머', '붉은 과녁 셋을', '맞혀라'])
sign(4545, 96, 913, 'north', ['맞은 과녁은', '옆 등이 켜진다', '셋 다 켜지면', '큰 방 철문이 열림'])
sign(4543, 96, 913, 'north', ['안 보이는 과녁은', '왼쪽·오른쪽으로', '옮겨 서서 얼음', '틈 사이로 쏴라'])
for (x, z) in ((4542, 911), (4546, 911), (4541, 906), (4547, 906), (4542, 902), (4547, 901)): lamp(x, 100, z, '과녁 방 등')
# ============ 2층으로: 큰 방 북쪽 철문 → 계단 8단(서쪽으로) ============
room(4533, 4535, 901, 904, F1, 3, '철문 안', FL1); lamp(4534, 97, 903, '철문 안 등')
S(4535, 95, 905, 'iron_door[facing=north,half=lower,hinge=left,open=false,powered=false]', '②철문'); S(4535, 96, 905, 'iron_door[facing=north,half=upper,hinge=left,open=false,powered=false]', '②철문')
S(4535, 94, 905, 'polished_deepslate', '②문 밑 바닥')
BTN = (4534, 96, 904); S(*BTN, 'stone_button[face=wall,facing=north,powered=false]', '②문 안쪽 단추')      # 2층에서 접속을 끊은 사이 되돌려져 문이 닫혀도 안에서 열고 나오게
sign(4533, 96, 904, 'north', ['문이 닫혀 있으면', '옆 단추를 눌러라', '잠깐 열린다', ''])
for x in range(4525, 4533):
    T = 94 - (4532 - x)
    for z in (901, 902, 903):
        S(x, T, z, 'polished_deepslate_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]', '2층 계단')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '2층 계단 머리')
    shell(x, x, T - 1, T + 4, 900, 904, '2층 계단 벽', yf=T)
    if x in (4530, 4526): lamp(x, T + 3, 902, '2층 계단 등')
# ============ 2층 C → ③ 가루눈 복도 → E ============
room(4518, 4524, 900, 904, F2, 4, '2층 들머리', FL2)
for z in (901, 902, 903): hollow(4525, 4525, 88, 90, z, z, '2층 계단 머리')
STEPS.append(('2층 들머리', 4522, 87, 902))
shell(4518, 4524, 83, 91, 904, 918, '가루눈 복도 벽', yf=86)
hollow(4519, 4523, 87, 90, 905, 917, '가루눈 복도'); hollow(4519, 4523, 84, 85, 905, 917, '③가루눈 밑 굴')
for x in range(4519, 4524):
    for z in range(905, 918):
        S(x, 86, z, 'powder_snow', '③가루눈'); S(x, 83, z, 'sea_lantern' if (x, z) in ((4521, 907), (4521, 911), (4521, 915)) else 'deepslate_tiles', '③밑 굴 바닥')
for x in range(4519, 4524):                             # 2층 들머리와 복도가 이어지게(벽 z904 는 들머리 안칸)
    for y in range(87, 91): S(x, y, 904, 'cave_air', '2층 들머리')
for x in (4519, 4520):                                  # 밑 굴 → 들머리로 돌아오는 계단
    for (y, z) in ((84, 904), (85, 903), (86, 902)): S(x, y, z, 'polished_deepslate_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]', '③돌아오는 계단')
    for (y, z) in ((85, 904), (86, 904), (86, 903)): S(x, y, z, 'cave_air', '③돌아오는 계단 머리')
for (y, z) in ((83, 904), (84, 903), (85, 902)):
    for x in (4519, 4520): S(x, y, z, 'deepslate_tiles', '③돌아오는 계단 받침')
for x in (4518, 4521):
    for (y, z) in ((84, 904), (85, 904), (85, 903)): S(x, y, z, 'deepslate_tiles', '③돌아오는 계단 옆벽')
for x in range(4521, 4524):
    for y in (84, 85): S(x, y, 904, 'deepslate_tiles', '③밑 굴 북벽')
room(4518, 4524, 918, 924, F2, 4, '복도 끝 방', FL2)
for x in range(4519, 4524):
    for y in (84, 85): S(x, y, 918, 'deepslate_tiles', '③밑 굴 남벽')
for x in range(4519, 4524):
    for y in range(87, 91): S(x, y, 918, 'cave_air', '복도 끝 방')
STEPS += [('③밑 굴(빠진 곳)', 4521, 84, 912), ('복도 끝 방', 4521, 87, 921)]
sign(4524, 88, 904, 'west', ['가루눈 복도', '눈길 장화를', '신고 건너라', '(안 신으면 빠짐)'])
sign(4518, 88, 900, 'south', ['빠져도 된다', '밑 굴 끝 계단으로', '다시 올라와', '장화를 신어라'])
sign(4521, 88, 900, 'south', ['장화가 없으면', '위층 미끄럼 방', '건너편 상자에서', '꺼내 와라'])
for (x, z) in ((4520, 901), (4523, 902), (4521, 907), (4521, 911), (4521, 915), (4521, 920), (4521, 923)): lamp(x, 90, z, '2층 등')
# ============ 2층 G 얼음 묘실 ============
room(4525, 4527, 920, 922, F2, 3, '묘실 통로', FL2)
room(4528, 4538, 917, 927, F2, 5, '얼음 묘실', FL2)
STEPS.append(('얼음 묘실', 4530, 87, 924))
for (x0, z0) in ((4528, 917), (4538, 917), (4528, 927), (4538, 927)):
    for y in range(87, 92): S(x0, y, z0, 'blue_ice', '묘실 얼음 기둥')
for x in range(4532, 4535):
    for z in (920, 921, 922): S(x, 87, z, 'blue_ice' if z == 921 else 'polished_deepslate', '얼음 관'); S(x, 88, z, 'polished_deepslate_slab[type=bottom,waterlogged=false]', '얼음 관 뚜껑')
CHESTS.append(dict(곳='얼음 묘실(보물 상자, 하나)', 키='treasure', x=4537, y=87, z=921, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_ingot', 6, None), (15, 'minecraft:cooked_salmon', 6, None)]))
for (x, z) in ((4537, 918), (4537, 924), (4530, 918), (4530, 926)): S(x, 87, z, 'candle[candles=4,lit=true,waterlogged=false]', '묘실 촛불')
for (x, z) in ((4531, 919), (4531, 925), (4536, 919), (4536, 925), (4533, 922)): lamp(x, 91, z, '묘실 등')
sign(4538, 89, 923, 'west', ['나가는 길 →', '사다리 맨 위', '레버를 당기면', '다락문이 열린다'])
# ============ 지름길: 묘실 동쪽 통로 → 사다리 → 들머리 바닥 다락문 ============
room(4539, 4548, 924, 926, F2, 3, '지름길 통로', FL2)
for y in range(87, 94): S(4548, y, 925, 'ladder[facing=west,waterlogged=false]', '지름길 사다리')
shell(4546, 4549, 90, 93, 924, 926, '사다리 굴 벽')
S(4547, 93, 925, 'lever[face=ceiling,facing=west,powered=false]', '다락문 레버(사다리 꼭대기 옆, 밑에서만 닿음)')
S(4547, 92, 925, 'deepslate_tiles', '레버 밑 막이')
lamp(4542, 89, 925, '지름길 등'); lamp(4546, 89, 925, '지름길 등')
STEPS.append(('지름길 사다리 밑', 4546, 87, 925))
for c in CHESTS: S(c['x'], c['y'], c['z'], c['상태'], c['곳'])
for sg in SIGNS: S(sg['x'], sg['y'], sg['z'], sg['상태'], '표지')

# ======================= 공용: 뒤 상태 읽기·힘 계산 =======================
def after(p, st=None):
    s = (st or {}).get(p) or D.get(p); return (s if s else cur(*p)).replace('minecraft:', '')
def nm(s): return s.split('[')[0]
def prop(s, k):
    if '[' in s:
        for kv in s[s.index('[') + 1:-1].split(','):
            a, b = kv.split('=')
            if a == k: return b
DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}; HZ = ('north', 'south', 'east', 'west')
def add(p, n): q = DIRS[n]; return (p[0] + q[0], p[1] + q[1], p[2] + q[2])
CONN = {}
for p in DUST:
    cs = set()
    for dn in HZ:
        q = add(p, dn); s = after(q); n = nm(s)
        if q in DUST or n in ('redstone_wall_torch', 'lever', 'target'): cs.add(dn)
        elif n == 'repeater' and prop(s, 'facing') in (dn, OPP[dn]): cs.add(dn)
    if len(cs) == 1: cs.add(OPP[next(iter(cs))])
    CONN[p] = cs or set(HZ)
vert = [(p, q) for p in DUST for q in DUST if abs(p[1] - q[1]) == 1 and abs(p[0] - q[0]) + abs(p[2] - q[2]) == 1]
NONCOND = set(AIRS) | {'redstone_wire', 'repeater', 'lever', 'redstone_wall_torch', 'soul_lantern', 'candle', 'chest', 'ladder', 'iron_door', 'iron_trapdoor', 'powder_snow', 'light_blue_stained_glass', 'stone_button', SIGN}
def cond(s): n = nm(s); return not (n in NONCOND or n.endswith(('_slab', '_stairs', '_wall')))
def attached(p, s): return add(p, 'up') if prop(s, 'face') == 'ceiling' else add(p, OPP[prop(s, 'facing')])
def settle(st, hits=()):
    """시작 상태 st(덮어쓰기)에서 가루·중계기·횃불·등·문·다락문을 멈출 때까지 다시 계산. hits = 지금 힘을 내는 과녁. 바뀐 상태 사전을 돌려줌"""
    st = dict(st); DV = [p for p in D if nm(D[p]) in ('repeater', 'redstone_wall_torch', 'redstone_lamp', 'iron_door', 'iron_trapdoor')]
    for _ in range(60):
        strong = set()
        for p in DV:
            s = after(p, st)
            if nm(s) == 'repeater' and prop(s, 'powered') == 'true': strong.add(add(p, OPP[prop(s, 'facing')]))
            if nm(s) == 'redstone_wall_torch' and prop(s, 'lit') == 'true': strong.add(add(p, 'up'))
        for p in D:
            s = after(p, st)
            if nm(s) in ('lever', 'stone_button') and prop(s, 'powered') == 'true': strong.add(attached(p, s))
        def src(q, p):                                  # q 칸이 이웃 p 에 바로 주는 힘(가루 빼고)
            s = after(q, st); n = nm(s)
            if q in hits: return 1
            if n == 'redstone_wall_torch': return 15 if prop(s, 'lit') == 'true' and attached(q, s) != p else 0
            if n == 'repeater': return 15 if prop(s, 'powered') == 'true' and add(q, OPP[prop(s, 'facing')]) == p else 0
            if n in ('lever', 'stone_button'): return 15 if prop(s, 'powered') == 'true' else 0
            return 15 if q in strong and cond(s) else 0
        pw = {p: max(src(add(p, dn), p) for dn in DIRS) for p in DUST}; q = collections.deque(p for p in pw if pw[p])
        while q:
            p = q.popleft()
            for dn in HZ:
                r = add(p, dn)
                if r in DUST and pw[r] < pw[p] - 1: pw[r] = pw[p] - 1; q.append(r)
        def weak(b):                                    # 가루가 온 블록 b 를 힘받게 하는가
            return any((add(b, dn) in DUST and pw[add(b, dn)] > 0 and (dn == 'up' or OPP[dn] in CONN[add(b, dn)])) for dn in HZ + ('up',))
        def sig(p, into=True):                          # p(장치)가 이웃에서 받는 힘이 있는가
            for dn in DIRS:
                r = add(p, dn)
                if src(r, p): return True
                if r in DUST and pw[r] > 0 and (dn == 'up' or (dn in HZ and OPP[dn] in CONN[r])): return True
                if cond(after(r, st)) and weak(r): return True
            return False
        new = {}
        for p in DV:
            s = after(p, st); n = nm(s)
            if n == 'repeater':
                b = add(p, prop(s, 'facing')); on = (b in DUST and pw[b] > 0) or src(b, p) > 0 or (cond(after(b, st)) and weak(b)); t = s.replace('powered=' + prop(s, 'powered'), 'powered=' + str(bool(on)).lower())
            elif n == 'redstone_wall_torch':
                b = attached(p, s); on = not (b in strong or weak(b)); t = s.replace('lit=' + prop(s, 'lit'), 'lit=' + str(on).lower())
            elif n == 'redstone_lamp': t = 'redstone_lamp[lit=' + str(sig(p)).lower() + ']'
            else:
                o = p if n == 'iron_trapdoor' or prop(s, 'half') == 'lower' else add(p, 'down'); on = sig(o) or (n == 'iron_door' and sig(add(o, 'up')))
                t = s.replace('open=' + prop(s, 'open'), 'open=' + str(on).lower()).replace('powered=' + prop(s, 'powered'), 'powered=' + str(on).lower())
            if t != s: new[p] = t
        if not new: return st, pw
        st.update(new)
    raise SystemExit('장치가 멈추지 않음 ' + str(list(new.items())[:4]) + str(hits))
st0, PW0 = settle({}); bad0 = [(p, D[p], s) for p, s in st0.items()]
for p in DUST:
    cs = CONN[p]; S(*p, 'redstone_wire[' + ','.join(f'{k}={"side" if k in cs else "none"}' for k in ('east', 'north')) + f',power={PW0[p]},' + ','.join(f'{k}={"side" if k in cs else "none"}' for k in ('south', 'west')) + ']', WHY[p])
DOOR = (4535, 95, 905); TG = [(x, TY, 900) for x in TX]; LAMPS = [(x + 1, TY, 900) for x in TX]
SIM = {}
def door_open(st): return 'open=true' in after(DOOR, st)
for order in ((0, 1, 2), (2, 1, 0), (1,), (0, 2), (0, 1), (1, 2)):
    st = {}
    for i in order: st, _ = settle(st, {TG[i]}); st, pw = settle(st)
    SIM['맞힌 과녁 ' + '·'.join(str(i + 1) for i in order)] = dict(문열림=door_open(st), 등=[('lit=true' in after(p, st)) for p in LAMPS])
    if order == (0, 1, 2): OPENST = {k: v for k, v in st.items()}; OPENPW = pw
stT, _ = settle({(4547, 93, 925): 'lever[face=ceiling,facing=west,powered=true]'}); SIM['지름길 레버 켬 → 다락문'] = 'open=true' in after((4548, F1, 925), stT)
stB, pwB = settle({BTN: 'stone_button[face=wall,facing=north,powered=true]'}); SIM['문 안쪽 단추 → 철문(등은 그대로 꺼짐)'] = [door_open(stB), any('lit=true' in after(p, stB) for p in LAMPS)]; SIM['단추 뒤 철문 닫힘'] = not door_open(settle({**stB, BTN: D[BTN]})[0])
OPEN = dict(OPENST); OPEN.update({k: v for k, v in stT.items()})
# ======================= 빛 =======================
LIGHT = {'soul_lantern': 10, 'sea_lantern': 15}
PASS = set(AIRS) | {'ladder', 'candle', 'soul_lantern', 'lever', 'redstone_wire', 'repeater', 'redstone_wall_torch', 'iron_door', 'iron_trapdoor', 'chest', 'stone_button', SIGN}     # 가루눈은 막는 것으로 셈(안전 쪽)
BX, BY, BZ = (4502, 4554), (80, 124), (890, 944)
def emit(s):
    n = nm(s)
    if n == 'candle' and 'lit=true' in s: return 3 * int(prop(s, 'candles'))
    if n == 'redstone_wall_torch': return 7 if 'lit=true' in s else 0
    return LIGHT.get(n, 0)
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
def lights(st=None, th=1):
    Lm, tr = light_map(st); out = []; lo = collections.Counter()
    for p, s in D.items():
        if nm(after(p, st)) not in AIRS or p[1] >= G(p[0], p[2]) - 1: continue
        x, y, z = p; b = nm(after((x, y - 1, z), st))
        if b in PASS: continue
        v = int(Lm[x - BX[0], y - BY[0], z - BZ[0]]); lo[v] += 1
        if v < th: out.append(p)
    return out, lo
filled = []
for _ in range(6):                                      # 글과 길이 보이게 빛 5 이상까지 채움
    dk, _lo = lights(None, 5)
    if not dk: break
    left = list(dk)
    while left:
        x, y, z = left[0]; yy = y
        while nm(after((x, yy + 1, z))) in AIRS: yy += 1
        top = (x, yy + 1, z)
        if WHY.get(top, '').endswith('벽') or top not in D: S(*top, 'sea_lantern', '빛 채움 천장 바다 등불')
        elif yy - y >= 2: S(x, yy, z, LANT, '빛 채움 등')
        else: NOTES.append(f'빛 채움 자리 못 찾음 {(x, y, z)}')
        filled.append((x, yy, z)); left = [p for p in left if abs(p[0] - x) + abs(p[1] - y) + abs(p[2] - z) > 6]
# ======================= 검사 =======================
chk = {}
def jcheck(s):
    e = jarchk.check(s)
    if e and '_wall[' in s and '=none' in s: e = jarchk.check(s.replace('=none', '=low'))      # 담 '없음'은 그림 파일에 안 나옴
    if e and nm(s) == 'target': return None if '속성 확인' in e else e
    return e
STATES = set(D.values()) | set(OPEN.values()); bad = [(s, jcheck(s)) for s in sorted(STATES) if jcheck(s)]
chk['jar에 없는 블록·속성'] = bad
NL = set(zipfile.ZipFile(jarchk.JAR).namelist()); chk['jar에 없는 물건'] = [i for i in ('leather_boots', 'bow', 'arrow', 'gold_ingot', 'cooked_salmon', 'echo_shard') if f'assets/minecraft/items/{i}.json' not in NL]
chk['자작'] = sum('birch' in s for s in D.values()); chk['녹는 얼음(ice·snow 층)'] = sum(nm(s) in ('ice', 'snow', 'frosted_ice') for s in D.values()); chk['물 칸'] = sum('water' == nm(s) or 'waterlogged=true' in s for s in D.values())
chk['돌무덤 상자 ±6 안 바뀐 칸'] = sum(near_tomb(*k) for k in D)
chk['자연 땅·빈칸이 아닌 것을 바꾸는 칸'] = [(k, cur(*k), WHY.get(k)) for k in D if curn(*k) not in NATURAL | set(AIRS) | {'snow', 'short_grass', 'fern'}]
surf = [k for k in D if k[1] >= G(k[0], k[2]) - 1 and not (ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3])]; chk['입구 둘레 밖 겉 땅 바뀐 칸'] = surf
chk['가장 얇은 덮개(입구 둘레 밖: 지면-칸, 칸)'] = sorted(((G(k[0], k[2]) - k[1], k) for k in D if not (ENT[0] <= k[0] <= ENT[1] and ENT[2] - 4 <= k[2] <= ENT[3])))[:3]
def solid(p, st=None): n = nm(after(p, st)); return n not in PASS | {'powder_snow', 'water', 'short_grass', 'snow'}
def support(st=None):
    out = []
    for p in D:
        s = after(p, st); n = nm(s)
        if (n in ('candle', 'redstone_wire', 'repeater') or (n == 'iron_door' and 'half=lower' in s)) and not solid(add(p, 'down'), st): out.append((p, n))
        if n == 'soul_lantern' and not solid(add(p, 'up'), st): out.append((p, n))
        if n in ('ladder', SIGN, 'redstone_wall_torch', 'lever') and not solid(attached(p, s), st): out.append((p, n))
        if n in AIRS + ('powder_snow',) and nm(after(add(p, 'up'), st)) in ('gravel', 'sand'): out.append((add(p, 'up'), '떨어질 자갈'))
    return out
chk['받침 없는 블록·떨어질 블록'] = support()
chk['서는 자리 문제'] = [s for s in STEPS if not ((solid((s[1], s[2] - 1, s[3]))) and all(nm(after((s[1], s[2] + i, s[3]))) in AIRS for i in (0, 1)))]
dk, lo = lights(); dko, loo = lights(OPEN); chk['서는 칸 빛 0(처음)'] = dk; chk['서는 칸 빛 0(다 풀린 뒤)'] = dko; chk['서는 칸 블록 빛 분포(처음)'] = {str(k): lo[k] for k in sorted(lo)}; chk['빛 채움 등'] = len(filled)
chk['가루 위아래 이웃'] = vert; chk['장치 처음 상태 어긋남'] = bad0; chk['장치 모의'] = SIM
# ======================= 동선(걷기 모델: 오르기 1, 내리기 3, 곧은 뛰기 빈틈 3칸까지, 사다리) =======================
class W:
    def __init__(s, door, boots, trap): s.st = {k: v for k, v in OPEN.items() if (door and nm(v) == 'iron_door') or (trap and nm(v) == 'iron_trapdoor')}; s.boots = boots
    def free(s, p):
        t = after(p, s.st); n = nm(t)
        if n in ('iron_door', 'iron_trapdoor'): return 'open=true' in t
        if n == 'powder_snow': return not s.boots
        return n in set(AIRS) | {'ladder', 'candle', SIGN, 'lever', 'stone_button', 'short_grass', 'snow'}
    def hard(s, p): n = nm(after(p, s.st)); return not s.free(p) and n not in ('iron_door', 'iron_trapdoor', 'soul_lantern') and not n.endswith('_wall')
    def lad(s, p): return nm(after(p, s.st)) == 'ladder'
    def stand(s, p): x, y, z = p; return s.free(p) and s.free((x, y + 1, z)) and (s.hard((x, y - 1, z)) or s.lad(p))
    def walk(s, a):
        seen = {a}; q = collections.deque([a])
        while q:
            x, y, z = q.popleft(); nb = []
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for dy in (1, 0, -1, -2, -3):
                    p = (x + dx, y + dy, z + dz)
                    if dy == 1 and not s.free((x, y + 2, z)): continue
                    if s.stand(p) and all(s.free((p[0], yy, p[2])) for yy in range(p[1], y + 2)): nb.append(p); break
                for g in (2, 3, 4):                      # 빈틈 g-1 칸 뛰기(같은 높이)
                    if not all(s.free((x + dx * i, yy, z + dz * i)) for i in range(0, g) for yy in (y + 1, y + 2)) or not all(s.free((x + dx * i, y, z + dz * i)) for i in range(1, g)): break
                    p = (x + dx * g, y, z + dz * g)
                    if s.stand(p): nb.append(p)
            for dy in (1, -1):
                p = (x, y + dy, z)
                if (s.lad((x, y, z)) or s.lad((x, y - 1, z))) and s.free(p) and s.free((x, y + dy + 1, z)): nb.append(p)
            for p in nb:
                if p not in seen and 4500 <= p[0] <= 4552 and 82 <= p[1] <= 119 and 894 <= p[2] <= 939: seen.add(p); q.append(p)
        return seen
SP = {s[0]: tuple(s[1:]) for s in STEPS}; WK = {}
def reach(door, boots, trap, a='입구 앞(바깥)'): R = W(door, boots, trap).walk(SP[a]); return [n for n, p in SP.items() if p in R]
WK['문 닫힘·장화 없음'] = reach(0, 0, 0); WK['문 닫힘·장화 신음'] = reach(0, 1, 0); WK['문 열림·장화 없음'] = reach(1, 0, 0); WK['문 열림·장화 신음'] = reach(1, 1, 0)
low = W(0, 0, 0).walk(SP['①아래 바닥']); WK['①아래 바닥 → 들머리 턱'] = SP['①들머리 턱'] in low
noj = W(0, 0, 0)                                        # 아래 바닥에서 길을 거치지 않고 끝 턱으로 바로 오르는 칸이 있는가
WK['①아래 바닥에서 끝 턱(z897–899)으로 바로 오르는 칸(없어야)'] = [p for p in low if p[1] == 93 and p[2] == 900 and noj.hard((p[0], 93, 899)) and not noj.hard((p[0], 94, 899))]
WK['③빠진 곳 → 2층 들머리(장화 없음)'] = '2층 들머리' in reach(1, 0, 0, '③밑 굴(빠진 곳)'); WK['③빠진 곳 → 복도 끝 방(장화 없음, 거짓이어야)'] = '복도 끝 방' in reach(1, 0, 0, '③밑 굴(빠진 곳)')
WK['②문 안 → 큰 방으로 되돌아감'] = '큰 방' in reach(1, 0, 0, '2층 들머리')
WK['묘실 → 바깥(다락문 엶)'] = '입구 앞(바깥)' in reach(0, 0, 1, '얼음 묘실'); WK['들머리 → 지름길(다락문 닫힘, 거짓이어야)'] = '지름길 사다리 밑' in reach(0, 0, 0, '들머리')
F_ = W(0, 0, 0); far = [(x, 95, z) for x in range(4540, 4549) for z in range(901, 908) if F_.stand((x, 95, z))]
WK['②담 너머에 갇히지 않음(디딤 (4540,95,907)이 있음)'] = F_.stand((4540, 96, 907))
chk['동선'] = WK; chk['메모'] = NOTES
fixes = [dict(x=k[0], y=k[1], z=k[2], 전=cur(*k), 후='minecraft:' + s, 무엇=WHY.get(k, '')) for k, s in sorted(D.items()) if cur(*k).replace('minecraft:', '') != s]
chk['바뀌는 칸'] = len(fixes); chk['리전'] = sorted({f"r.{f['x'] >> 9}.{f['z'] >> 9}.mca" for f in fixes}); chk['청크'] = len({(f['x'] >> 4, f['z'] >> 4) for f in fixes}); chk['범위'] = [[min(f[a] for f in fixes), max(f[a] for f in fixes)] for a in 'xyz']
chk['바뀌는 칸의 지금 블록'] = collections.Counter(curn(f['x'], f['y'], f['z']) for f in fixes).most_common()
J = lambda n, o, i=None: json.dump(o, open(os.path.join(HERE, n), 'w', encoding='utf8'), ensure_ascii=False, indent=i, default=str)
J('던전3_칸.json', dict(칸=fixes, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS)); J('던전3_검사.json', chk, 1)
J('던전3_열림.json', {f'{k[0]},{k[1]},{k[2]}': v for k, v in OPEN.items()})
J('던전3_장치.json', dict(과녁=TG, 등=LAMPS, 문=DOOR, 가루=sorted(DUST), 중계기=[p for p in D if nm(D[p]) == 'repeater'], 횃불=[p for p in D if nm(D[p]) == 'redstone_wall_torch'], 레버=(4547, 93, 925), 다락문=(4548, F1, 925),
                          촛불=[p for p in D if nm(D[p]) == 'candle']), 1)
print(json.dumps(chk, ensure_ascii=False, indent=1, default=str)[:9000])
