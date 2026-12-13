r"""16-0 던전4 '잠긴 기계 저장고' 칸 설계(늪, 고대 기계 2 북쪽 발치). 판독_d4.npz → 던전4_칸.json, 던전4_검사.json, 던전4_장치.json(데이터팩·시험이 쓰는 자리).
모험 모드 기준. 차례: 들머리 → 기계 홀 → ② 흘림잎 건너기 → ③ 레버 조합(개구리불 차례) → ① 수문 돌리기(관 잇기 → 못 물 빠짐 → 못 바닥 문) → 2층 ④ 물기둥 고르기 → 가라앉은 저장고 → 사다리 → 들머리.
장치 판정은 모두 데이터팩(만들기4.py). 배선은 지름길 레버→다락문 하나뿐.
층: 1층 바닥 Y66(걷는 Y67), 흘림잎 구덩이 바닥 Y61(물 Y62), 못 바닥 Y61(물 Y62–66), 2층 바닥 Y56(걷는 Y57), 물기둥 밑 Y54, 위 복도 바닥 Y66.
python -I -X utf8 던전4_설계.py"""
import os, sys, json, hashlib, collections, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '소재다시'))
import jarchk
d = np.load(os.path.join(HERE, '판독_d4.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
KEYS = json.load(open(os.path.join(HERE, 'names_d4.json'), encoding='utf8')); GG = np.load(os.path.join(HERE, 'd4_G.npy'))
def cur(x, y, z): return KEYS[V[y + 64, z - Z0, x - X0]]
def curn(x, y, z): return cur(x, y, z).split('[')[0].replace('minecraft:', '')
def G(x, z): return int(GG[z - Z0, x - X0])
NATURAL = {'stone', 'dirt', 'grass_block', 'coarse_dirt'}
PLANT = {'short_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion'}
AIRS = ('air', 'cave_air')
D = {}; WHY = {}; NOTES = []
F1, F2 = 66, 56
def h(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:6], 16)
def S(x, y, z, st, why=''):
    D[(x, y, z)] = st
    if why: WHY[(x, y, z)] = why
WATER = 'water[level=0]'
def wall(x, y, z, yf):                                  # 밑단 두 줄 = 이끼 낀 돌 벽돌, 그 위 = 진흙 벽돌
    return 'mossy_stone_bricks' if y <= yf + 2 else 'mud_bricks'
def shell(x0, x1, y0, y1, z0, z1, why='벽', yf=None):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or y in (y0, y1) or z in (z0, z1)) and (x, y, z) not in D and curn(x, y, z) in NATURAL and y < G(x, z) - 1:
                    S(x, y, z, wall(x, y, z, y0 if yf is None else yf), why)
def box(x0, x1, y0, y1, z0, z1, st, why):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1): S(x, y, z, st(x, y, z) if callable(st) else st, why)
def hollow(x0, x1, y0, y1, z0, z1, why='방'): box(x0, x1, y0, y1, z0, z1, 'cave_air', why)
def room(x0, x1, z0, z1, yf, h_, why, floor=None):
    shell(x0 - 1, x1 + 1, yf, yf + h_ + 1, z0 - 1, z1 + 1, why + ' 벽')
    hollow(x0, x1, yf + 1, yf + h_, z0, z1, why)
    if floor:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): S(x, yf, z, floor(x, z, x0, x1, z0, z1), why + ' 바닥')
def edge(x, z, x0, x1, z0, z1): return x in (x0, x1) or z in (z0, z1)
def FL1(*a): return 'waxed_oxidized_cut_copper' if edge(*a) else 'mud_bricks'                # 1층 띠 = 푸른 녹 구리
def FL2(*a): return 'waxed_cut_copper' if edge(*a) else 'mossy_stone_bricks'                   # 2층 띠 = 주황 구리
LANT = 'lantern[hanging=true,waterlogged=false]'; SIGN = 'mangrove_wall_sign'
CHESTS = []; SIGNS = []; STEPS = []
def sign(x, y, z, facing, lines):
    assert len(lines) == 4; st = f'{SIGN}[facing={facing},waterlogged=false]'; S(x, y, z, st, '표지'); SIGNS.append(dict(x=x, y=y, z=z, 상태=st, 글=lines))
def lamp(x, y, z, why='등'): S(x, y, z, LANT, why)
def stair(facing, mat='mud_brick_stairs'): return f'{mat}[facing={facing},half=bottom,shape=straight,waterlogged=false]'
# ============ 지상 입구: 기계 앞 골(x1836–1840, z4427–)과 마주 보는 작은 진흙 벽돌 문집 → 북쪽 계단 8단 → 계단참 → 동쪽 계단 7단 ============
ENT = (1833, 1843, 4416, 4427); EX = (1837, 1838, 1839)
for z in range(4416, 4424):
    T = 81 - (4423 - z)
    for x in EX:
        S(x, T, z, stair('south'), '입구 계단 1')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '입구 계단 1 머리')
    shell(1836, 1840, T - 1, T + 4, z, z, '입구 계단 1 벽', yf=T)
for z in range(4419, 4425):                              # 문집 옆벽
    for x in (1836, 1840):
        for y in range(79, 86): S(x, y, z, 'mossy_stone_bricks' if y <= 82 else 'mud_bricks', '입구 옆벽')
for x in range(1836, 1841):                              # 뒷벽
    for y in range(80, 86): S(x, y, 4418, 'mossy_stone_bricks' if y <= 82 else 'mud_bricks', '입구 뒷벽')
for z in range(4419, 4424):
    T = 81 - (4423 - z)
    for x in EX:
        for y in range(T + 1, 85): S(x, y, z, 'cave_air', '입구 안')
        S(x, 85, z, 'mud_bricks', '입구 천장')
for x in EX:                                             # 앞 문틀(z4424)
    S(x, 81, 4424, 'mossy_stone_bricks', '입구 문턱')
    for y in (82, 83, 84): S(x, y, 4424, 'air', '입구 구멍')
    S(x, 85, 4424, 'waxed_oxidized_cut_copper', '입구 윗돌')
for x in (1836, 1840): S(x, 85, 4424, 'waxed_oxidized_chiseled_copper', '문설주 머리')
for (x, f) in ((1837, 'west'), (1839, 'east')): S(x, 84, 4424, f'waxed_oxidized_cut_copper_stairs[facing={f},half=top,shape=straight,waterlogged=false]', '문 위 귀')
for z in range(4417, 4426):                              # 지붕(푸른 녹 구리 맞배, 앞뒤 처마 1칸)
    for (x, f) in ((1835, 'east'), (1841, 'west')): S(x, 85, z, stair(f, 'waxed_oxidized_cut_copper_stairs'), '지붕 처마')
    for (x, f) in ((1836, 'east'), (1840, 'west')): S(x, 86, z, stair(f, 'waxed_oxidized_cut_copper_stairs'), '지붕')
    for (x, f) in ((1837, 'east'), (1839, 'west')): S(x, 86, z, 'waxed_oxidized_cut_copper', '지붕 속'); S(x, 87, z, stair(f, 'waxed_oxidized_cut_copper_stairs'), '지붕')
    S(1838, 86, z, 'mud_bricks' if z not in (4417, 4425) else 'waxed_oxidized_cut_copper', '지붕 속'); S(1838, 87, z, 'waxed_oxidized_cut_copper', '지붕 마루'); S(1838, 88, z, 'waxed_oxidized_cut_copper_slab[type=bottom,waterlogged=false]', '지붕 마루')
for (x, z) in ((1835, 4422), (1841, 4422), (1835, 4419), (1841, 4419)):       # 버팀: 맹그로브 뿌리
    S(x, 81, z, 'muddy_mangrove_roots[axis=y]', '입구 버팀 밑')
    S(x, 82, z, 'muddy_mangrove_roots[axis=y]', '입구 버팀'); S(x, 83, z, 'mangrove_roots[waterlogged=false]', '입구 버팀')
lamp(1838, 84, 4424, '입구 등'); lamp(1838, 84, 4420, '입구 등')
sign(1840, 83, 4425, 'south', ['잠긴 기계 저장고', '↓ 내려가는 길', '', ''])
for (x, z) in ((1837, 4425), (1838, 4425), (1839, 4425), (1838, 4426), (1837, 4426), (1839, 4426)): S(x, 81, z, 'packed_mud', '입구 앞 흙길(기계 앞 골과 이음)')
for x in EX:
    for z in (4425, 4426):
        for y in (82, 83):
            if curn(x, y, z) in PLANT: S(x, y, z, 'air', '입구 앞 풀 걷기')
STEPS.append(('입구 앞(바깥)', 1838, 82, 4426))
room(1837, 1839, 4413, 4415, 73, 4, '계단참', FL1); lamp(1838, 77, 4414, '계단참 등')
for z in (4416,):
    for x in EX: hollow(x, x, 75, 77, z, z, '입구 계단 1 머리')
for x in range(1840, 1848):
    T = 73 - (x - 1841) if x > 1840 else 73
    for z in (4413, 4414, 4415):
        S(x, T, z, stair('west') if x > 1840 else FL1(0, 0, 0, 0, 1, 1), '입구 계단 2')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '입구 계단 2 머리')
    shell(x, x, T - 1, T + 4, 4412, 4416, '입구 계단 2 벽', yf=T)
    if x in (1842, 1846): lamp(x, T + 3, 4414, '계단 등')
STEPS.append(('계단참', 1838, 74, 4414))
# ============ 1층 A 들머리 ============
room(1848, 1856, 4413, 4422, F1, 5, '들머리', FL1)
for z in (4413, 4414, 4415): hollow(1847, 1847, 68, 70, z, z, '입구 계단 2 머리')
STEPS.append(('들머리', 1852, 67, 4418))
for (x, z) in ((1850, 4415), (1854, 4415), (1850, 4420), (1854, 4420)): lamp(x, 71, z, '들머리 등')
sign(1848, 68, 4417, 'east', ['저장고로 가는 길', '← 기계 홀', '흘림잎 → 개구리불', '→ 수문 → 아래층'])
TRAP = (1856, F1, 4416); LEV = (1855, F1 - 1, 4416)
S(*TRAP, 'iron_trapdoor[facing=west,half=top,open=false,powered=false,waterlogged=false]', '지름길 철 다락문(들머리 바닥, 밑에서만 열림)')
S(1855, F1, 4416, 'waxed_oxidized_chiseled_copper', '다락문 옆 바닥(밑 레버가 힘을 줌)')
sign(1856, 68, 4413, 'south', ['바닥 철문은', '나오는 문이다', '아래에서만', '열린다'])
# ============ 1층 B 기계 홀 ============
room(1836, 1847, 4419, 4421, F1, 3, 'A→B 통로', FL1); lamp(1844, 69, 4420, '통로 등'); lamp(1839, 69, 4420, '통로 등')
room(1823, 1835, 4412, 4424, F1, 6, '기계 홀', FL1)
STEPS.append(('기계 홀', 1832, 67, 4420))
for (x, z) in ((1824, 4413), (1834, 4413), (1824, 4423), (1834, 4423)):
    for y in range(67, 73): S(x, y, z, 'mangrove_log[axis=y]', '기계 홀 기둥')
cx, cy = 4418, 69                                        # 서쪽 벽의 멈춘 톱니(장식, 지름 6)
for dz in range(-3, 4):
    for dy in range(-2, 4):
        r = (dz * dz + (dy - .5) ** 2) ** .5
        if r < 3.2: S(1822, cy + dy, cx + dz, 'waxed_weathered_copper' if r > 2.0 else ('waxed_copper_block' if r < .8 else 'polished_deepslate'), '멈춘 톱니(장식)')
for (x, y, z) in ((1827, 67, 4418), (1827, 67, 4419), (1828, 67, 4418), (1828, 67, 4419)): S(x, y, z, 'waxed_weathered_cut_copper', '멈춘 기계(장식)')
for (x, z) in ((1827, 4418), (1828, 4419)): S(x, 68, z, 'waxed_weathered_cut_copper', '멈춘 기계(장식)')
for (x, z) in ((1827, 4419), (1828, 4418)): S(x, 68, z, 'waxed_oxidized_cut_copper_slab[type=bottom,waterlogged=false]', '멈춘 기계(장식)')
for (x, z) in ((1826, 4415), (1832, 4415), (1826, 4421), (1832, 4421), (1829, 4418)): lamp(x, 72, z, '기계 홀 등')
sign(1835, 68, 4417, 'west', ['늪물이 저장고를', '잠갔다', '물을 빼야 아래층', '문이 열린다'])
sign(1834, 68, 4412, 'south', ['← 흘림잎 못', '', '', ''])
# ============ 1층 ② 흘림잎 건너기 ============
shell(1826, 1839, 61, 73, 4389, 4410, '흘림잎 방 벽', yf=64)
hollow(1827, 1838, 62, 72, 4390, 4409, '흘림잎 방')
box(1827, 1838, 60, 60, 4394, 4405, 'mossy_stone_bricks', '②구덩이 밑막이')
box(1827, 1838, 61, 61, 4394, 4405, lambda x, y, z: 'sea_lantern' if (x, z) in ((1829, 4396), (1836, 4399), (1831, 4403), (1836, 4403), (1833, 4396)) else 'mud_bricks', '②구덩이 바닥')
box(1827, 1838, 62, 62, 4394, 4405, WATER, '②얕은 물(떨어지면 여기)')
for (z0, z1) in ((4390, 4393), (4406, 4409)):
    box(1827, 1838, 62, 65, z0, z1, 'mud_bricks', '②턱 속'); box(1827, 1838, 61, 61, z0, z1, 'mud_bricks', '②턱 속')
    for x in range(1827, 1839):
        for z in range(z0, z1 + 1): S(x, 66, z, FL1(x, z, 1827, 1838, z0, z1), '②들머리 턱' if z0 > 4400 else '②끝 턱')
for i, z in enumerate((4402, 4403, 4404, 4405)):           # 돌아오는 계단(서쪽 벽, 꽉 찬 블록): 윗면 Y62·63·64·65
    for x in (1827, 1828):
        for y in range(62, 63 + i): S(x, y, z, 'mossy_stone_bricks', '②돌아오는 계단')
LEAVES = [(1834, 4404), (1835, 4401), (1832, 4400), (1832, 4398), (1835, 4397), (1836, 4395)]
for (x, z) in LEAVES:
    S(x, 61, z, 'moss_block', '②흘림잎 뿌리'); S(x, 62, z, 'big_dripleaf_stem[facing=south,waterlogged=true]', '②흘림잎 줄기')
    for y in (63, 64, 65): S(x, y, z, 'big_dripleaf_stem[facing=south,waterlogged=false]', '②흘림잎 줄기')
    S(x, 66, z, 'big_dripleaf[facing=south,tilt=none,waterlogged=false]', '②흘림잎')
for x in (1829, 1830):                                   # 쉬는 섬
    for z in (4399, 4400):
        for y in range(62, 66): S(x, y, z, 'muddy_mangrove_roots[axis=y]', '②쉬는 섬')
        S(x, 66, z, 'moss_block', '②쉬는 섬')
for (x, z) in ((1829, 4407), (1836, 4407), (1830, 4401), (1836, 4401), (1830, 4396), (1836, 4396), (1830, 4391), (1836, 4391)): lamp(x, 72, z, '흘림잎 방 등')
room(1831, 1833, 4410, 4411, F1, 3, 'B→② 통로', FL1)
sign(1830, 68, 4409, 'north', ['흘림잎은 밟으면', '곧 기울어진다', '서 있지 말고', '바로 건너뛰어라'])
sign(1834, 68, 4409, 'north', ['이끼 섬은 안전', '빠져도 된다', '서쪽 벽 계단으로', '올라온다'])
STEPS += [('②들머리 턱', 1832, 67, 4407), ('②쉬는 섬', 1830, 67, 4400), ('②끝 턱', 1835, 67, 4391)]
# ============ 1층 ③ 개구리불 방(레버 조합) ============
room(1839, 1841, 4390, 4392, F1, 3, '②→③ 통로', FL1)
room(1842, 1857, 4390, 4397, F1, 6, '개구리불 방', FL1)
STEPS.append(('③개구리불 방', 1850, 67, 4394))
LEVERS = dict(빨강=(1845, 68, 4390), 노랑=(1847, 68, 4390), 하늘=(1849, 68, 4390), 분홍=(1851, 68, 4390), 초록=(1853, 68, 4390))
CONC = dict(빨강='red_concrete', 노랑='yellow_concrete', 하늘='light_blue_concrete', 분홍='pink_concrete', 초록='lime_concrete')
LEVST = 'lever[face=wall,facing=south,powered=false]'
for n, (x, y, z) in LEVERS.items():
    for yy in (69, 70, 71): S(x, yy, 4389, CONC[n], f'③{n} 색판')
    S(x, 68, 4389, 'polished_deepslate', '③레버 받침'); S(x, y, z, LEVST, f'③{n} 레버'); sign(x, 67, 4390, 'south', [n, '', '', ''])
FROG = dict(노랑=(4390, 4391), 초록=(4393, 4394), 분홍=(4396, 4397)); FB_ = dict(노랑='ochre_froglight[axis=y]', 초록='verdant_froglight[axis=y]', 분홍='pearlescent_froglight[axis=y]'); ORDER = ['초록', '분홍', '노랑']
OFF = 'gray_concrete'
for n, (z0, z1) in FROG.items(): box(1858, 1858, 69, 70, z0, z1, OFF, f'③{n} 개구리불 자리(꺼짐)')
for z in (4392, 4395): box(1858, 1858, 68, 71, z, z, 'polished_deepslate', '③개구리불 테')
for y in (68, 71): box(1858, 1858, y, y, 4390, 4397, 'polished_deepslate', '③개구리불 테')
sign(1849, 68, 4397, 'north', ['동쪽 벽 등 셋이', '차례로 켜진다', '같은 색 레버를', '그 차례로 내려라'])
sign(1851, 68, 4397, 'north', ['레버는 셋만 쓴다', '틀리면 모두', '다시 올라간다', '처음부터 다시'])
sign(1847, 68, 4397, 'north', ['레버 셋이 맞으면', '이 철문이 열린다', '→ 수문 조종실', ''])
for (x, z) in ((1844, 4392), (1850, 4392), (1855, 4392), (1844, 4396), (1850, 4396), (1855, 4396)): lamp(x, 72, z, '개구리불 방 등')
# ============ 1층 ① 수문 조종실과 잠긴 못 ============
box(1842, 1857, 66, 73, 4399, 4399, lambda x, y, z: wall(x, y, z, F1), '조종실 북벽')
shell(1841, 1858, 66, 73, 4399, 4404, '조종실 벽'); shell(1842, 1857, 60, 73, 4403, 4411, '못 벽', yf=66)
hollow(1842, 1857, 67, 72, 4400, 4403, '수문 조종실')
for x in range(1842, 1858):
    for z in range(4400, 4404): S(x, 66, z, FL1(x, z, 1842, 1857, 4400, 4403), '조종실 바닥')
    for y in range(61, 66): S(x, y, 4403, 'mossy_stone_bricks', '못 벽')
hollow(1843, 1856, 67, 72, 4404, 4410, '못 위')
box(1843, 1856, 61, 61, 4404, 4410, lambda x, y, z: 'sea_lantern' if (x, z) in ((1846, 4406), (1850, 4406), (1853, 4406), (1846, 4409), (1850, 4409), (1854, 4409)) else 'mossy_stone_bricks', '못 바닥')
POOL = (1843, 62, 4404, 1856, 66, 4410); box(1843, 1856, 62, 66, 4404, 4410, WATER, '①잠긴 못 물')
for i, z in enumerate((4404, 4405, 4406, 4407)):
    for x in (1855, 1856):
        for y in range(62, 66 - i): S(x, y, z, 'mossy_stone_bricks', '①못 계단')
for (x, y, z) in ((1857, 64, 4405), (1857, 66, 4404), (1857, 63, 4409), (1842, 64, 4405), (1850, 63, 4411), (1846, 64, 4411), (1854, 64, 4411)): S(x, y, z, 'sea_lantern', '못 벽 등')
DF = (1845, 67, 4398); DP = (1842, 62, 4408)
def door(p, facing, why):
    S(*p, f'iron_door[facing={facing},half=lower,hinge=left,open=false,powered=false]', why); S(p[0], p[1] + 1, p[2], f'iron_door[facing={facing},half=upper,hinge=left,open=false,powered=false]', why)
door(DF, 'south', '③철문(개구리불 방 → 조종실)'); S(1845, 66, 4398, 'waxed_oxidized_chiseled_copper', '③문 밑'); S(1845, 66, 4399, 'waxed_oxidized_chiseled_copper', '③문 밑')
hollow(1845, 1845, 67, 68, 4399, 4399, '③문 안')
# 관 판: 3×3 타일 여섯(z4399 벽면, 남쪽에서 봄: 왼쪽 = 서)
BG, PIPE, WET = 'polished_deepslate', 'waxed_copper_block', 'light_blue_concrete'
TILES = [(1848, 71), (1848, 68), (1851, 68), (1851, 71), (1854, 71), (1854, 68)]     # 물이 지나는 차례(윗줄1 → 아랫줄1 → 아랫줄2 → 윗줄2 → 윗줄3 → 아랫줄3)
SOL = [2, 0, 3, 1, 2, 0]; START = [0, 1, 2, 3, 1, 2]                          # 회전 r = 팔 둘(r, r+1), 팔 0 위·1 오른쪽·2 아래·3 왼쪽
ARM = [(0, 1), (1, 0), (0, -1), (-1, 0)]
def wetlist(r):                                          # 왼쪽에서 들어온 물이 닿는 타일
    IN = [3, 0, 3, 2, 3, 0]; OUT = [2, 1, 0, 1, 2, 1]; w = [0] * 6
    for i in range(6):
        if IN[i] not in (r[i], (r[i] + 1) % 4): break
        w[i] = 1
        if OUT[i] not in (r[i], (r[i] + 1) % 4): break
    return w, w[5] == 1 and OUT[5] in (r[5], (r[5] + 1) % 4)
assert wetlist(SOL)[1] and not wetlist(START)[1]
w0, _ = wetlist(START)
BTNST = 'stone_button[face=wall,facing=south,powered=false]'
for i, (cx_, cy_) in enumerate(TILES):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): S(cx_ + dx, cy_ + dy, 4399, BG, '①관 판')
    S(cx_, cy_, 4399, WET if w0[i] else PIPE, '①관 가운데')
    for a in (START[i], (START[i] + 1) % 4): S(cx_ + ARM[a][0], cy_ + ARM[a][1], 4399, WET if w0[i] else PIPE, '①관')
    S(cx_, cy_, 4400, BTNST, '①관 돌리는 단추')
SRC = (1846, 71, 4399); OUTP = (1856, 68, 4399); S(*SRC, WET, '①물통(물이 오는 곳)'); S(*OUTP, PIPE, '①배수구(물이 나갈 곳)')
sign(1846, 70, 4400, 'south', ['물통', '물이 오는 곳', '→ 오른쪽으로', '']); sign(1856, 69, 4400, 'south', ['배수구', '물이 나갈 곳', '↓ 여기까지', ''])
sign(1842, 68, 4401, 'east', ['단추를 누르면', '관이 돌아간다', '물통에서 배수구', '까지 이어라'])
sign(1857, 68, 4401, 'west', ['물이 닿은 관은', '하늘색이 된다', '다 이어지면', '못의 물이 빠진다'])
sign(1857, 68, 4403, 'west', ['물이 빠지면', '못 바닥 서쪽', '철문이 열린다', '계단으로 내려가라'])
for (x, z) in ((1844, 4401), (1850, 4401), (1855, 4401), (1845, 4407), (1850, 4407), (1854, 4407)): lamp(x, 72, z, '조종실·못 등')
STEPS += [('①수문 조종실', 1850, 67, 4402), ('①못 바닥(물 빠진 뒤)', 1846, 62, 4408)]
# ============ 못 바닥 문 → 계단 5단 → 2층 복도 → ④ 물기둥 굴 ============
for x in range(1837, 1842):
    T = 61 - (1841 - x)
    for z in (4407, 4408, 4409):
        S(x, T, z, stair('east', 'mossy_stone_brick_stairs'), '2층 계단')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '2층 계단 머리')
    shell(x, x, T - 1, T + 4, 4406, 4410, '2층 계단 벽', yf=T)
    if x in (1840, 1837): lamp(x, T + 3, 4408, '2층 계단 등')
door(DP, 'west', '①못 바닥 철문(물이 빠지면 열림)'); S(1842, 61, 4408, 'waxed_chiseled_copper', '①못 문 밑')
room(1824, 1836, 4407, 4409, F2, 3, '2층 복도', FL2)
for x in (1834, 1829): lamp(x, 59, 4408, '2층 복도 등')
for z in (4407, 4408, 4409): hollow(1837, 1837, 58, 60, z, z, '2층 계단 머리')
STEPS.append(('2층 복도', 1832, 57, 4408))
# ④ 큰 굴: 아래(물가·못·서쪽 물길) + 위 복도, 동북쪽에 유리창 너머 방(V)
shell(1812, 1824, 53, 66, 4389, 4411, '물기둥 굴 벽', yf=56)
hollow(1813, 1823, 57, 65, 4401, 4410, '물기둥 굴'); hollow(1813, 1816, 57, 65, 4390, 4400, '서쪽 물길'); hollow(1818, 1823, 57, 65, 4390, 4399, '창 너머 방')
box(1817, 1817, 54, 65, 4390, 4400, lambda x, y, z: wall(x, y, z, 56), '굴 사이벽'); box(1817, 1823, 54, 65, 4400, 4400, lambda x, y, z: wall(x, y, z, 56), '굴 사이벽')
box(1819, 1823, 57, 60, 4400, 4400, 'glass', '④들여다보는 창')
box(1813, 1823, 53, 54, 4390, 4410, 'mossy_stone_bricks', '④굴 밑막이')
box(1813, 1823, 55, 56, 4390, 4410, 'mossy_stone_bricks', '④바닥 속')
for x in range(1813, 1824):
    for z in range(4407, 4411): S(x, 56, z, FL2(x, z, 1813, 1823, 4407, 4410), '④물가 바닥')
for x in range(1818, 1824):
    for z in range(4390, 4400): S(x, 56, z, FL2(x, z, 1818, 1823, 4390, 4399), '창 너머 방 바닥')
for (a, b, c, e) in ((1813, 1823, 4401, 4406), (1813, 1816, 4390, 4400), (1819, 1822, 4391, 4396)): box(a, b, 55, 56, c, e, WATER, '④물')
for (x, z) in ((1821, 4405), (1821, 4402), (1813, 4391), (1813, 4400), (1819, 4391), (1819, 4396), (1822, 4396), (1813, 4405), (1819, 4405)): S(x, 54, z, 'sea_lantern', '④물 밑 등')
TUBE = dict(낮은관=dict(x=1814, z=4402, top=60, up=1, g='glass'), 높은관=dict(x=1818, z=4402, top=66, up=1, g='glass'),
            주황=dict(x=1814, z=4397, top=66, up=0, g='orange_stained_glass', r='orange_concrete', n=1), 하늘=dict(x=1814, z=4392, top=66, up=0, g='light_blue_stained_glass', r='light_blue_concrete', n=1),
            초록=dict(x=1820, z=4393, top=66, up=0, g='lime_stained_glass', r='lime_concrete'))
shell(1812, 1824, 66, 71, 4389, 4406, '위 복도 벽', yf=66); hollow(1813, 1823, 67, 70, 4390, 4405, '위 복도')
for x in range(1813, 1824):
    for z in range(4390, 4406): S(x, 66, z, FL1(x, z, 1813, 1823, 4390, 4405), '위 복도 바닥')
for n, t in TUBE.items():
    x0, z0 = t['x'], t['z']
    n_ = t.get('n', 2)
    for x in range(x0 - 1, x0 + n_ + 1):
        for z in range(z0 - 1, z0 + n_ + 1):
            inn = x0 <= x < x0 + n_ and z0 <= z < z0 + n_
            if x < 1813: continue
            if inn:
                S(x, 54, z, 'soul_sand' if t['up'] else 'magma_block', f'④{n} 밑(' + ('영혼 모래' if t['up'] else '마그마') + ')')
                for y in range(55, t['top'] + 1): S(x, y, z, f'bubble_column[drag={"false" if t["up"] else "true"}]', f'④{n} 물기둥')
            else:
                for y in range(57, t['top']): S(x, y, z, t['g'], f'④{n} 유리')
                S(x, t['top'], z, t.get('r', 'waxed_cut_copper'), f'④{n} 테')
for x in range(1813, 1817):                              # 낮은 관 꼭대기 턱(막다른 곳)
    for z in (4405,): S(x, 60, z, 'waxed_cut_copper', '④낮은 턱')
for y in range(61, 63): pass
STEPS += [('④물가', 1820, 57, 4408), ('④낮은 턱(막다름)', 1815, 61, 4405), ('④위 복도', 1820, 67, 4398), ('④창 너머 방', 1820, 57, 4398)]
sign(1823, 58, 4410, 'north', ['거품이 오르는 관', '둘 가운데 높은', '것으로 들어가', '위층에 올라라']); sign(1821, 58, 4410, 'north', ['물에 들어가', '유리관 밑으로', '헤엄쳐 들어간다', '숨은 막히지 않음'])
sign(1818, 58, 4410, 'north', ['북쪽 유리창 너머가', '보물로 가는 방', '그 방 관의 색을', '기억해 두어라'])
sign(1813, 61, 4405, 'east', ['여기는 막다른 곳', '남쪽 물로 뛰어내려', '더 높은 관으로', '다시 올라가라'])
sign(1822, 68, 4405, 'north', ['색 관 셋은 아래로', '끌어내린다', '창 너머에서 본', '색으로 들어가라']); sign(1814, 68, 4405, 'north', ['틀린 관이면', '물가로 돌아간다', '창을 다시 보고', '올라오면 된다'])
for (x, z) in ((1822, 4408), (1814, 4408), (1818, 4408), (1822, 4404), (1817, 4405), (1814, 4400), (1818, 4398), (1822, 4398), (1818, 4391)): lamp(x, 65, z, '물기둥 굴 등')
for (x, z) in ((1814, 4409), (1818, 4409), (1822, 4408)): S(x, 56, z, 'sea_lantern', '④물가 바닥 등')
for (x, y, z) in ((1822, 58, 4390), (1818, 58, 4399)): pass
for (x, z) in ((1818, 4398), (1822, 4403), (1818, 4395), (1822, 4391), (1814, 4401)): lamp(x, 70, z, '위 복도 등')
# ============ 2층 북쪽 복도 → 가라앉은 저장고 ============
room(1824, 1842, 4391, 4393, F2, 3, '북쪽 복도', FL2)
for x in (1826, 1831, 1836, 1840): lamp(x, 59, 4392, '북쪽 복도 등')
room(1843, 1856, 4390, 4399, F2, 5, '가라앉은 저장고', FL2)
STEPS.append(('가라앉은 저장고', 1848, 57, 4395))
box(1846, 1853, 55, 55, 4396, 4397, 'mossy_stone_bricks', '저장고 물길 밑'); box(1846, 1853, 56, 56, 4396, 4397, WATER, '저장고 얕은 물길')
box(1846, 1853, 55, 55, 4391, 4392, 'mossy_stone_bricks', '저장고 물길 밑'); box(1846, 1853, 56, 56, 4391, 4392, WATER, '저장고 얕은 물길')
for (x, z) in ((1845, 4393), (1854, 4393), (1845, 4398), (1854, 4398)):
    for y in range(57, 62): S(x, y, z, 'waxed_weathered_cut_copper' if y in (57, 61) else 'mangrove_log[axis=y]', '저장고 기둥')
for z in range(4391, 4399):                              # 동쪽 선반
    if z not in (4394, 4395, 4396): S(1856, 57, z, 'barrel[facing=west,open=false]' if h(z) % 2 else 'waxed_weathered_cut_copper', '저장고 선반(장식)')
for (x, y, z) in ((1843, 57, 4390), (1844, 57, 4390), (1843, 58, 4390), (1843, 57, 4399), (1844, 57, 4399)): S(x, y, z, 'waxed_weathered_cut_copper', '저장고 짐(장식)')
CHESTS.append(dict(곳='저장고 보물 상자', 키='treasure', x=1856, y=57, z=4395, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_ingot', 6, None), (15, 'minecraft:cooked_cod', 6, None)]))
CHESTS.append(dict(곳='저장고 둘째 상자(보물표)', 키='loot', x=1850, y=57, z=4390, 상태='chest[facing=south,type=single,waterlogged=false]', 표='minecraft:chests/simple_dungeon', Items=[]))
for (x, z) in ((1845, 4395), (1850, 4394), (1854, 4395), (1848, 4398), (1852, 4398), (1848, 4391), (1853, 4391)): lamp(x, 61, z, '저장고 등')
sign(1848, 58, 4399, 'north', ['나가는 길 →', '사다리 맨 위', '레버를 당기면', '다락문이 열린다'])
# ============ 지름길: 저장고 남쪽 → 사다리 → 들머리 바닥 다락문 ============
room(1849, 1851, 4400, 4417, F2, 3, '지름길 통로', FL2); room(1852, 1856, 4415, 4417, F2, 3, '지름길 통로', FL2)
for z in (4402, 4407, 4412, 4416): lamp(1850, 59, z, '지름길 등')
for z in (4415, 4416, 4417): hollow(1851, 1852, 57, 59, z, z, '지름길 통로')
lamp(1854, 59, 4416, '지름길 등')
for y in range(57, 66): S(1856, y, 4416, 'ladder[facing=west,waterlogged=false]', '지름길 사다리')
shell(1854, 1857, 60, 65, 4415, 4417, '사다리 굴 벽')
S(*LEV, 'lever[face=ceiling,facing=west,powered=false]', '다락문 레버(사다리 꼭대기 옆, 밑에서만 닿음)'); S(1855, 64, 4416, 'mud_bricks', '레버 밑 막이')
STEPS.append(('지름길 사다리 밑', 1854, 57, 4416))
for c in CHESTS: S(c['x'], c['y'], c['z'], c['상태'], c['곳'])
for sg in SIGNS: S(sg['x'], sg['y'], sg['z'], sg['상태'], '표지')
for sx in range(1833, 1844):                              # 바뀐 땅·건물 위에 남는 풀 걷기
    for sz in range(4415, 4428):
        for y in (82, 83):
            if (sx, y, sz) not in D and curn(sx, y, sz) in PLANT:
                low = (sx, y - 1, sz)
                if low in D and D[low].split('[')[0] not in ('grass_block',): S(sx, y, sz, 'air', '받침 없어질 풀 걷기')
# 공기 → 공기(이름만 다름) 줄은 뺌
for k in [k for k in D if D[k] in AIRS and curn(*k) in AIRS]: del D[k]
exec(open(os.path.join(HERE, '던전4_점검.py'), encoding='utf8').read())
