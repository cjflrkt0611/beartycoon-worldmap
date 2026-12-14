r"""16-0 던전새 4호 '잠긴 기계 저장고'(늪) — 얽힌 3층 지하 맵. 판독4.npz(정본 복사본) + 옛 4호 칸(던전4_칸.json) → 던전새4_칸.json, 장치4.json, 검사4.json.
가운데 장치 = 물 높이 우물(높음 Y70 · 보통 Y60 · 빠짐). 처음 = 보통. 조종실 단추 '올림'·'내림'으로 한 단계씩.
  올림(보통→높음)은 개구리불(③)을 풀어야, 내림(보통→빠짐)은 개구리불(③)과 관 판(①)을 다 풀어야 된다.
층: 1층 바닥 Y70(걷는 Y71) · 2층 바닥 Y60 · 3층 바닥 Y48. 입구는 옛 장대 입구 집 그대로(표지를 좌우 둘로).
python -I -X utf8 설계4.py"""
import os, sys, json, hashlib, collections, zipfile
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; E = HERE.parents[1]
sys.path.insert(0, str(E / '소재다시'))
import jarchk
d = np.load(HERE / '판독4.npz'); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
KEYS = [k.replace('minecraft:', '') for k in json.load(open(HERE / 'names4.json', encoding='utf8'))]; GG = np.load(HERE / 'G4.npy')
OLD = {(c['x'], c['y'], c['z']): (c['전'].replace('minecraft:', ''), c['후'].replace('minecraft:', '')) for c in json.load(open(E / '던전4/던전4_칸.json', encoding='utf8'))['칸']}
def cur(x, y, z): return KEYS[V[y + 64, z - Z0, x - X0]]
def base(x, y, z):
    p = (x, y, z); return OLD[p][0] if p in OLD else cur(x, y, z)
def nm(s): return s.split('[')[0].replace('minecraft:', '')
def basen(x, y, z): return nm(base(x, y, z))
NATURAL = {'stone', 'dirt', 'grass_block', 'coarse_dirt', 'andesite', 'granite', 'diorite', 'tuff', 'gravel', 'clay', 'mud', 'deepslate', 'calcite'} | {k.split('[')[0] for k in KEYS if k.split('[')[0].endswith('_ore')}
PLANT = {'short_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion'}
AIRS = ('air', 'cave_air')
GB = GG.copy()                                           # 땅 꼭대기(옛 던전 넣기 전 땅 기준)
for (x, y, z), (a, b) in OLD.items():
    if nm(a) in NATURAL and y > GB[z - Z0, x - X0]: GB[z - Z0, x - X0] = y
def G(x, z): return int(GB[z - Z0, x - X0])
D = {}; WHY = {}; NOTES = []
F1, F2, F3 = 70, 60, 48
def h(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:6], 16)
def S(x, y, z, st, why=''):
    D[(x, y, z)] = st
    if why: WHY[(x, y, z)] = why
WATER = 'water[level=0]'
def wall(x, y, z, yf): return 'mossy_stone_bricks' if y <= yf + 2 else ('mud_bricks' if (h(x, y, z) % 9) else 'packed_mud')
def shell(x0, x1, y0, y1, z0, z1, why='벽', yf=None, mat=None):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or y in (y0, y1) or z in (z0, z1)) and (x, y, z) not in D and basen(x, y, z) in NATURAL | set(AIRS) and y < G(x, z) - 1:
                    S(x, y, z, mat(x, y, z) if mat else wall(x, y, z, y0 if yf is None else yf), why)
def box(x0, x1, y0, y1, z0, z1, st, why):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1): S(x, y, z, st(x, y, z) if callable(st) else st, why)
def hollow(x0, x1, y0, y1, z0, z1, why='방'): box(x0, x1, y0, y1, z0, z1, 'cave_air', why)
def edge(x, z, x0, x1, z0, z1): return x in (x0, x1) or z in (z0, z1)
def FL1(x, z, *a): return 'waxed_oxidized_cut_copper' if edge(x, z, *a) else 'mud_bricks'
def FL2(x, z, *a): return 'waxed_cut_copper' if edge(x, z, *a) else 'mossy_stone_bricks'
def FL3(x, z, *a): return 'waxed_weathered_cut_copper' if edge(x, z, *a) else ('packed_mud' if h(x, z) % 3 == 0 else 'mud_bricks')
def room(x0, x1, z0, z1, yf, h_, why, floor=None):
    shell(x0 - 1, x1 + 1, yf, yf + h_ + 1, z0 - 1, z1 + 1, why + ' 벽')
    hollow(x0, x1, yf + 1, yf + h_, z0, z1, why)
    if floor:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): S(x, yf, z, floor(x, z, x0, x1, z0, z1), why + ' 바닥')
LANT = 'lantern[hanging=true,waterlogged=false]'; LANTF = 'lantern[hanging=false,waterlogged=false]'; SIGN = 'mangrove_wall_sign'
CHESTS = []; SIGNS = []; STEPS = []
def sign(x, y, z, facing, lines):
    assert len(lines) == 4 and all(len(l) <= 15 for l in lines), lines
    st = f'{SIGN}[facing={facing},waterlogged=false]'; S(x, y, z, st, '표지'); SIGNS.append(dict(x=x, y=y, z=z, 상태=st, 글=lines))
def lamp(x, y, z, why='등'): S(x, y, z, LANT, why)
def stair(facing, mat='mud_brick_stairs', half='bottom'): return f'{mat}[facing={facing},half={half},shape=straight,waterlogged=false]'
def door(p, facing, why, kind='iron_door', hinge='left'):
    S(*p, f'{kind}[facing={facing},half=lower,hinge={hinge},open=false,powered=false]', why); S(p[0], p[1] + 1, p[2], f'{kind}[facing={facing},half=upper,hinge={hinge},open=false,powered=false]', why)
def step(n, x, y, z): STEPS.append((n, x, y, z))
DOORS = {}                                               # 이름 → (아래 칸, 바라봄)
def gate(n, p, facing, why): door(p, facing, why); DOORS[n] = (p, facing)

# ==================== 입구: 옛 장대 입구 집 그대로 + 표지 좌우 둘 ====================
for p, (a, b) in OLD.items():
    if 1833 <= p[0] <= 1843 and 4416 <= p[2] <= 4427: S(*p, b, '입구 집·계단 1(옛 그대로)')
sign(1840, 83, 4425, 'south', ['잠긴 기계 저장고', '↓ 내려가는 길', '', ''])
sign(1836, 83, 4425, 'south', ['잠긴 기계 저장고', '↓ 내려가는 길', '', ''])
step('입구 앞(바깥)', 1838, 82, 4426)
room(1837, 1839, 4413, 4415, 73, 4, '계단참', FL1); lamp(1838, 77, 4414, '계단참 등')
for x in (1837, 1838, 1839): hollow(x, x, 75, 77, 4416, 4416, '입구 계단 1 머리')
step('계단참', 1838, 74, 4414)
# 계단 2: 북쪽으로 내려감(z4412 Y72, z4411 Y71) → 부두 남쪽 통로(바닥 Y70)
for x in (1837, 1838, 1839):
    S(x, 72, 4412, stair('south'), '입구 계단 2'); S(x, 71, 4411, stair('south'), '입구 계단 2')
    hollow(x, x, 73, 75, 4412, 4412, '입구 계단 2 머리'); hollow(x, x, 72, 74, 4411, 4411, '입구 계단 2 머리')
    S(x, 71, 4412, 'mud_bricks', '계단 밑'); S(x, 70, 4411, 'mud_bricks', '계단 밑')
shell(1836, 1840, 70, 76, 4411, 4412, '입구 계단 2 벽', yf=71)
room(1837, 1839, 4407, 4410, F1, 4, '부두 남쪽 통로', FL1); lamp(1838, 74, 4409, '통로 등')

# ==================== 가운데 우물(물 높이 장치) ====================
SH = (1826, 1841, 4382, 4397)                            # 안쪽 x0 x1 z0 z1, Y49..74
SHY = (49, 74)
shell(SH[0] - 1, SH[1] + 1, F3 - 1, 75, SH[2] - 1, SH[3] + 1, '우물 벽', yf=F3)
hollow(SH[0], SH[1], 49, 74, SH[2], SH[3], '우물')
for x in range(SH[0], SH[1] + 1):
    for z in range(SH[2], SH[3] + 1): S(x, F3, z, FL3(x, z, *SH) if not (x % 5 == 1 and z % 5 == 2) else 'sea_lantern', '우물 바닥(바닥 저장고)')
# 우물 벽의 바다 등불(물 속·바닥까지 밝게) — 문·사다리 자리 빼고
SLANT = []
for y in (51, 55, 59, 63, 67):
    for t in range(SH[0] + 1, SH[1] + 1, 4):
        for z in (SH[2] - 1, SH[3] + 1): SLANT.append((t + (y // 4) % 2, y, z))
    for t in range(SH[2] + 1, SH[3] + 1, 4):
        for x in (SH[0] - 1, SH[1] + 1): SLANT.append((x, y, t + (y // 4) % 2))
LADX = 1834                                              # 우물 남벽 안쪽 사다리(1층 부두 ~ 3층 바닥)
G2P = (1833, F2 + 1, SH[3] + 1)                          # 2층 기계 홀 수문(우물 남벽)
G1P = [(1833, F1 + 1, SH[2] - 1), (1834, F1 + 1, SH[2] - 1)]   # 다락 수문(우물 북벽, 높음에만 열림)
G4P = (SH[1] + 1, F3 + 1, 4392)                          # 관 판 계단 → 우물 바닥 수문(동벽)
G5P = (SH[0] - 1, F3 + 1, 4384)                          # 수문지기 통로 → 우물 바닥 수문(서벽)
for p in SLANT:
    if abs(p[0] - LADX) <= 1 and p[2] == SH[3] + 1 or abs(p[0] - 1833) <= 1 and p[2] == SH[2] - 1 or p[2] in (4391, 4392, 4393) and p[0] == SH[1] + 1 or p[2] in (4383, 4384, 4385) and p[0] == SH[0] - 1: continue
    if (p[0], p[1], p[2]) in D and nm(D[p]) in AIRS: continue
    S(*p, 'sea_lantern', '우물 벽 바다 등불')
for y in range(49, F1 + 1): S(LADX, y, SH[3], 'ladder[facing=north,waterlogged=false]', '우물 사다리')
# 2층 부두 턱(수문 앞) + 난간(벽돌 + 유리)
S(1833, F2, SH[3], 'waxed_cut_copper', '2층 턱(수문 앞)')
for (x, z) in ((1832, SH[3]), (1833, SH[3] - 1)):
    S(x, F2 + 1, z, 'mud_bricks', '2층 턱 난간'); S(x, F2 + 2, z, 'glass', '2층 턱 난간 유리')
S(1832, F2, SH[3], 'mud_bricks', '난간 밑'); S(1833, F2, SH[3] - 1, 'mud_bricks', '난간 밑')
# 3층 바닥 꾸밈: 멈춘 기계 상자(바닥 저장고)
for (x, z) in ((1828, 4384), (1829, 4384), (1828, 4385), (1839, 4395), (1839, 4394), (1838, 4395)): S(x, F3 + 1, z, 'waxed_weathered_cut_copper', '바닥 저장고 짐')
S(1828, F3 + 2, 4384, 'waxed_oxidized_cut_copper', '바닥 저장고 짐')  # 반 블록은 물이 빠질 때 물 잠김으로 남아 샘(시험에서 봄)
step('우물 바닥(빠짐)', 1833, 49, 4390)
WLEV = dict(높음=70, 보통=60, 빠짐=48)

# ==================== 1층: 떠 있는 부두 ====================
DK = (1819, 1845, 4399, 4406)
room(DK[0], DK[1], DK[2], DK[3], F1, 4, '떠 있는 부두', lambda x, z, *a: 'mangrove_planks' if 4400 <= z <= 4405 and 1820 <= x <= 1844 else 'waxed_oxidized_cut_copper')
for x in range(SH[0], SH[1] + 1):                        # 우물 쪽 열기: 남벽 맨 위(Y70)는 부두 바닥, 그 위 난간 2칸(벽돌+유리), 사다리 자리만 틈
    S(x, F1, SH[3] + 1, 'waxed_oxidized_cut_copper', '우물 가장자리(부두 바닥)')
    if x == LADX: hollow(x, x, F1 + 1, F1 + 4, SH[3] + 1, SH[3] + 1, '사다리 틈')
    else: S(x, F1 + 1, SH[3] + 1, 'mud_bricks', '부두 난간'); S(x, F1 + 2, SH[3] + 1, 'glass', '부두 난간 유리'); hollow(x, x, F1 + 3, F1 + 4, SH[3] + 1, SH[3] + 1, '난간 위')
for x in (1837, 1838, 1839): hollow(x, x, F1 + 1, F1 + 3, DK[3] + 1, DK[3] + 1, '부두 남쪽 문')
step('떠 있는 부두', 1838, 71, 4403)
for (x, z) in ((1822, 4402), (1828, 4403), (1833, 4404), (1840, 4403), (1844, 4401), (1822, 4405)): lamp(x, 74, z, '부두 등')
for (x, z) in ((1823, 4400), (1843, 4400), (1823, 4405), (1843, 4405)):
    for y in (71, 72, 73, 74): S(x, y, z, 'mangrove_log[axis=y]', '부두 기둥')
# 동쪽 걷는 턱(우물 동벽 옆) — 우물 창
EW = (1843, 1846, 4382, 4398)
room(EW[0], EW[1], EW[2], EW[3], F1, 4, '동쪽 걷는 턱', FL1)
hollow(1843, 1845, F1 + 1, F1 + 4, 4398, 4398, '동쪽 턱 이음')
for z in range(4384, 4397, 3):
    for y in (F1 + 1, F1 + 2): S(SH[1] + 1, y, z, 'glass', '우물 동창')
for (x, z) in ((1844, 4388), (1844, 4394), (1844, 4384)): lamp(x, 74, z, '동쪽 턱 등')
step('동쪽 걷는 턱', 1844, 71, 4390)
# 홀 → 부두 오름 다락문(아래 레버로만, 10초 뒤 닫힘)
HH = (1845, F1, 4406); HHL = (1844, F1 - 1, 4406)
S(*HH, 'iron_trapdoor[facing=west,half=top,open=false,powered=false,waterlogged=false]', '홀→부두 오름 다락문(밑에서만)')
S(1844, F1, 4406, 'waxed_oxidized_chiseled_copper', '다락문 옆 바닥(밑 레버가 힘을 줌)')
# 저장고 → 부두 물기둥 끝(동쪽 턱 바닥), 철 다락문(저장고 레버로 엶)
COL = (1845, 4384); CH = (1845, F1 + 1, 4384)
S(*CH, 'iron_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]', '물기둥 끝 철 다락문(저장고 레버로 엶)')

# ==================== 1층: 수위 조종실(서) ====================
TW = (1809, 1821, 4383, 4396)
room(TW[0], TW[1], TW[2], TW[3], F1, 4, '수위 조종실', FL1)
room(1819, 1821, 4397, 4398, F1, 3, '부두→조종실 통로', FL1)
step('수위 조종실', 1814, 71, 4390)
for (x, z) in ((1811, 4385), (1818, 4385), (1811, 4394), (1818, 4394), (1815, 4390)): lamp(x, 74, z, '조종실 등')
for x in range(TW[1] + 1, SH[0]):                        # 조종실 → 우물 들여다보는 창
    for z in (4389, 4390):
        for y in (F1 + 2, F1 + 3): S(x, y, z, 'glass', '조종실 우물 창')
# 조종 판(서벽 x1808): 올림·내림 단추, 높이 등 셋
BUP = (1809, F1 + 2, 4388); BDN = (1809, F1 + 2, 4392)
S(*BUP, 'stone_button[face=wall,facing=east,powered=false]', '물 올림 단추'); S(*BDN, 'stone_button[face=wall,facing=east,powered=false]', '물 내림 단추')
LV = {2: (1808, F1 + 4, 4389), 1: (1808, F1 + 3, 4390), 0: (1808, F1 + 2, 4391)}   # 높음·보통·빠짐 등(벽 안)
LVON = 'ochre_froglight[axis=y]'; LVOFF = 'black_concrete'
for k, p in LV.items(): S(*p, LVON if k == 1 else LVOFF, '물 높이 등')
sign(1809, F1 + 1, 4388, 'east', ['▲ 물 올림', '보통 → 높음은', '개구리불 셋이', '켜져야 된다'])
sign(1809, F1 + 1, 4392, 'east', ['▼ 물 내림', '보통 → 빠짐은', '개구리불과 관이', '다 이어져야'])
sign(1809, F1 + 1, 4390, 'east', ['물 높이', '위 등 = 높음', '가운데 = 보통', '아래 = 빠짐'])
sign(1809, F1 + 3, 4386, 'east', ['물이 높으면', '헤엄쳐 북쪽 다락', '빠지면 바닥 문이', '열린다'])
# 조종실 뒷문 구멍(개구리불 방에서 사다리로 올라옴)
BDH = (1820, F1, 4388)
for y in range(F2 + 1, F1 + 1): S(1820, y, 4388, 'ladder[facing=west,waterlogged=false]', '조종실 뒷문 사다리')
sign(1821, F1 + 1, 4388, 'west', ['↓ 뒷문 사다리', '개구리불 방 철문', '은 그 방에서만', '열린다'])

# ==================== 1층: 다락 창고(북, 높음에만) ====================
LF = (1829, 1838, 4373, 4380)
room(LF[0], LF[1], LF[2], LF[3], F1, 3, '다락 창고', FL1)
for p in G1P: hollow(p[0], p[0], F1 + 1, F1 + 2, SH[2] - 1, SH[2] - 1, '다락 수문 자리')
for p in G1P: S(p[0], F1, SH[2] - 1, 'waxed_oxidized_cut_copper', '다락 문턱')
door(G1P[0], 'south', '다락 수문(높음에만 열림)', hinge='left'); door(G1P[1], 'south', '다락 수문(높음에만 열림)', hinge='right')
DOORS['다락'] = (G1P, 'south')
step('다락 창고', 1833, 71, 4376)
for (x, z) in ((1831, 4375), (1836, 4375), (1831, 4379), (1836, 4379)): lamp(x, 74, z, '다락 등')
CHESTS.append(dict(곳='다락 창고 상자(곁가지 보물)', 키='loft', x=1838, y=F1 + 1, z=4376, 상태='chest[facing=west,type=single,waterlogged=false]', 표='minecraft:chests/simple_dungeon', Items=[]))
for (x, z) in ((1829, 4373), (1830, 4373), (1838, 4373), (1838, 4380)): S(x, F1 + 1, z, 'barrel[facing=up,open=false]' if h(x, z) % 2 else 'waxed_weathered_cut_copper', '다락 짐')
sign(1835, F1 + 2, 4380, 'north', ['다락 창고', '물이 높을 때만', '닿는다', '나가는 문은 서쪽'])
# 뒷문(안쪽 단추만, 저절로 닫힘) → 통로 → 조종실
LBD = (1828, F1 + 1, 4374)
room(1820, 1827, 4374, 4375, F1, 3, '다락 뒤 통로', FL1); room(1820, 1821, 4376, 4382, F1, 3, '다락 뒤 통로', FL1)
door(LBD, 'west', '다락 뒷문(안쪽 단추로만)'); S(1828, F1 + 1, 4375, 'mud_bricks', '뒷문 옆'); S(1828, F1 + 2, 4373, 'mud_bricks', '뒷문 단추 받침')
S(1829, F1 + 2, 4373, 'stone_button[face=wall,facing=east,powered=false]', '다락 뒷문 단추(안쪽만)')
S(1828, F1 + 2, 4373, 'mud_bricks', '단추 받침(문 위칸과 닿음)')
lamp(1824, 74, 4374, '통로 등'); lamp(1820, 74, 4379, '통로 등')
sign(1829, F1 + 1, 4373, 'south', ['단추 → 뒷문', '조종실로 가는 길', '밖에서는', '안 열린다'])
step('다락 뒤 통로', 1824, 71, 4375)

# ==================== 1층: 흘림잎 늪(서남) ====================
WD = (1795, 1816, 4398, 4413)
shell(WD[0] - 1, WD[1] + 1, F1, F1 + 5, WD[2] - 1, WD[3] + 1, '흘림잎 늪 벽', yf=F1)
hollow(WD[0], WD[1], F1 + 1, F1 + 4, WD[2], WD[3], '흘림잎 늪')
PIT = (1799, 1812, 4398, 4413)
for x in range(WD[0], WD[1] + 1):
    for z in range(WD[2], WD[3] + 1):
        if PIT[0] <= x <= PIT[1]: continue
        S(x, F1, z, FL1(x, z, WD[0], WD[1], WD[2], WD[3]), '늪 턱 바닥')
for x in range(WD[0], PIT[0]):                           # 서쪽 남은 바닥: 끝 턱(북쪽 z4398–4402)만, 남쪽은 막힌 바닥(물풀)
    for z in range(4403, WD[3] + 1): S(x, F1 + 1, z, 'moss_carpet', '늪 막힌 쪽 이끼')
hollow(1817, 1818, F1 + 1, F1 + 3, 4403, 4404, '부두→늪 문')
LEAVES = [(1811, 4408), (1810, 4405), (1807, 4404), (1805, 4406), (1801, 4402)]
ISL = [(1802, 4404), (1803, 4404), (1802, 4405), (1803, 4405)]
step('늪 들머리 턱', 1815, 71, 4404); step('늪 쉬는 섬', 1802, 71, 4404); step('늪 끝 턱', 1797, 71, 4400)
sign(1816, F1 + 2, 4400, 'west', ['흘림잎은 밟으면', '곧 기울어진다', '서 있지 말고', '바로 건너뛰어라'])
sign(1816, F1 + 2, 4410, 'west', ['떨어지면 아래층', '저장칸 물로 간다', '홀 사다리 다락문', '으로 올라온다'])
for (x, z) in ((1814, 4400), (1814, 4410), (1797, 4400), (1806, 4400), (1806, 4411), (1800, 4408), (1796, 4406), (1796, 4411)): lamp(x, 74, z, '늪 등')
# 끝 턱 → 북쪽 계단(10단) → 2층 개구리불 방 서쪽 문
for k in range(10):
    z = 4397 - k; T = 69 - k
    for x in (1795, 1796, 1797):
        S(x, T, z, stair('south') if k < 9 else FL2(x, z, 0, 0, 0, 0), '늪→개구리불 계단')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '계단 머리')
    shell(1794, 1798, T - 1, T + 4, z, z, '늪 계단 벽', yf=T)
room(1795, 1797, 4386, 4387, F2, 3, '계단 밑 턱', FL2)
hollow(1798, 1799, F2 + 1, F2 + 2, 4386, 4387, '개구리불 서쪽 문')
for z in (4394, 4390): lamp(1796, 69 - (4397 - z) + 3, z, '계단 등')
sign(1798, F1 + 2, 4398, 'south', ['↓ 개구리불 방', '', '', ''])

# ==================== 2층: 잠긴 저장칸(흘림잎 밑) ====================
ST = (1797, 1818, 4398, 4413)
room(ST[0], ST[1], ST[2], ST[3], F2, 5, '잠긴 저장칸', FL2)
for x in range(PIT[0], PIT[1] + 1):                      # 늪 구덩이: 저장칸 천장(Y66)~늪 바닥(Y70) 뚫림
    for z in range(PIT[2], PIT[3] + 1):
        hollow(x, x, F2 + 6, F1, z, z, '늪 구덩이')
        S(x, F2 - 2, z, 'mossy_stone_bricks', '저장칸 못 바닥'); S(x, F2 - 1, z, WATER, '저장칸 못(떨어지면 여기)'); S(x, F2, z, WATER, '저장칸 못(떨어지면 여기)')
for x in range(PIT[0] - 1, PIT[1] + 2):                  # 구덩이 테두리 벽(1층 Y66–69)
    for z in range(PIT[2] - 1, PIT[3] + 2):
        if PIT[0] <= x <= PIT[1] and PIT[2] <= z <= PIT[3]: continue
        for y in range(F2 + 6, F1):
            if (x, y, z) not in D or nm(D[(x, y, z)]) in AIRS: S(x, y, z, 'mud_bricks', '구덩이 테두리')
for (x, z) in LEAVES:
    S(x, F2 - 2, z, 'moss_block', '흘림잎 뿌리')
    for y in range(F2 - 1, F2 + 1): S(x, y, z, 'big_dripleaf_stem[facing=west,waterlogged=true]', '흘림잎 줄기(물 속)')
    for y in range(F2 + 1, F1): S(x, y, z, 'big_dripleaf_stem[facing=west,waterlogged=false]', '흘림잎 줄기')
    S(x, F1, z, 'big_dripleaf[facing=west,tilt=none,waterlogged=false]', '흘림잎')
for (x, z) in ((1805, 4409), (1809, 4401), (1809, 4411), (1801, 4410), (1801, 4399), (1805, 4400), (1811, 4402), (1806, 4404)): S(x, F2 - 2, z, 'sea_lantern', '저장칸 못 바닥 등')
for (x, z) in ISL:
    for y in range(F2 - 2, F1): S(x, y, z, 'muddy_mangrove_roots[axis=y]', '쉬는 섬 기둥')
    S(x, F1, z, 'moss_block', '쉬는 섬')
step('저장칸 못가', 1815, 61, 4405)
for (x, z) in ((1815, 4400), (1815, 4411), (1798, 4400), (1798, 4411)): lamp(x, 65, z, '저장칸 등')
for z in (4399, 4401, 4412, 4413):
    S(1818, F2 + 1, z, 'barrel[facing=up,open=false]' if h(z) % 2 else 'waxed_weathered_cut_copper', '저장칸 짐')
room(1819, 1825, 4408, 4409, F2, 3, '저장칸→홀 통로', FL2); lamp(1822, 64, 4408, '통로 등')
sign(1818, F2 + 2, 4410, 'west', ['→ 기계 홀', '홀 동쪽 사다리로', '부두에 오른다', ''])
# 저장칸 → 진흙 굴: 물에 잠긴 계단(빠짐에만 드러남)
WELL = (1784, 1795, 4409, 4411)
for k in range(12):
    x = 1795 - k; T = 59 - k
    for z in range(WELL[2], WELL[3] + 1):
        if k < 11: S(x, T, z, stair('east', 'mossy_stone_brick_stairs'), '잠긴 계단')
        else: S(x, F3, z, FL3(x, z, 0, 0, 0, 0), '잠긴 계단 밑')
        for y in range(T + 1, T + 4): S(x, y, z, 'cave_air', '잠긴 계단 머리')
    shell(x, x, T - 1, T + 4, WELL[2] - 1, WELL[3] + 1, '잠긴 계단 벽', yf=T)
for z in range(WELL[2], WELL[3] + 1):
    S(1784, F3 + 1 + 3, z, 'mud_bricks', '계단 밑 천장'); S(1783, F3, z, 'mud_bricks', '계단 밑 벽')
    for y in range(F3 + 1, F3 + 4): S(1783, y, z, 'mud_bricks', '계단 밑 벽')
hollow(1796, 1796, F2 + 1, F2 + 2, WELL[2], WELL[3], '저장칸 서쪽 문')
for k in range(1, 11, 3):
    x = 1795 - k; T = 59 - k
    for z in (WELL[2] - 1, WELL[3] + 1): S(x, T + 2, z, 'sea_lantern', '잠긴 계단 벽 바다 등불')
WELLW = [(x, y, z) for (x, y, z) in list(D) if WELL[0] <= x <= WELL[1] and WELL[2] <= z <= WELL[3] and F3 + 1 <= y <= F2 and nm(D[(x, y, z)]) in AIRS]
for p in WELLW: S(*p, WATER, '잠긴 계단 물(보통·높음)')
G3P = (1784, F3 + 1, WELL[2] - 1)
sign(1797, F2 + 2, 4408, 'east', ['물에 잠긴 계단', '물이 다 빠지면', '밑 수문이 열린다', '→ 진흙 굴'])

# ==================== 2층: 개구리불 방(북서) ====================
FR = (1800, 1818, 4378, 4392)
room(FR[0], FR[1], FR[2], FR[3], F2, 5, '개구리불 방', FL2)
step('개구리불 방', 1809, 61, 4386)
LEVERS = dict(빨강=(1803, F2 + 2, 4378), 노랑=(1806, F2 + 2, 4378), 하늘=(1809, F2 + 2, 4378), 분홍=(1812, F2 + 2, 4378), 초록=(1815, F2 + 2, 4378))
CONC = dict(빨강='red_concrete', 노랑='yellow_concrete', 하늘='light_blue_concrete', 분홍='pink_concrete', 초록='lime_concrete')
LEVST = 'lever[face=wall,facing=south,powered=false]'
for n, (x, y, z) in LEVERS.items():
    for yy in (F2 + 3, F2 + 4): S(x, yy, 4377, CONC[n], f'③{n} 색판')
    S(x, F2 + 2, 4377, 'polished_deepslate', '③레버 받침'); S(x, y, z, LEVST, f'③{n} 레버'); sign(x, F2 + 1, 4378, 'south', [n, '', '', ''])
FROG = dict(노랑=(4379, 4380), 초록=(4382, 4383), 분홍=(4385, 4386)); FB_ = dict(노랑='ochre_froglight[axis=y]', 초록='verdant_froglight[axis=y]', 분홍='pearlescent_froglight[axis=y]'); ORDER = ['초록', '분홍', '노랑']
FX = FR[1] + 1; FY = (F2 + 2, F2 + 3); OFF = 'gray_concrete'
for n, (z0, z1) in FROG.items(): box(FX, FX, FY[0], FY[1], z0, z1, OFF, f'③{n} 개구리불 자리(꺼짐)')
for z in (4378, 4381, 4384, 4387): box(FX, FX, F2 + 1, F2 + 4, z, z, 'polished_deepslate', '③개구리불 테')
for y in (F2 + 1, F2 + 4): box(FX, FX, y, y, 4378, 4387, 'polished_deepslate', '③개구리불 테')
sign(1810, F2 + 2, 4392, 'north', ['동쪽 벽 등 셋이', '차례로 켜진다', '같은 색 레버를', '그 차례로 내려라'])
sign(1806, F2 + 2, 4392, 'north', ['레버는 셋만 쓴다', '틀리면 모두', '다시 올라간다', '처음부터 다시'])
sign(1817, F2 + 2, 4392, 'north', ['맞으면 남쪽 철문', '(→ 저장칸)과', '동쪽 뒷문(→조종', '실)이 열린다'])
for (x, z) in ((1803, 4381), (1809, 4381), (1815, 4381), (1803, 4389), (1809, 4389), (1815, 4389)): lamp(x, 65, z, '개구리불 방 등')
# 남쪽 철문 → 저장칸, 동쪽 뒷문 → 사다리 → 조종실
FDS = (1814, F2 + 1, FR[3] + 1); FDB = (FX, F2 + 1, 4388)
room(1814, 1814, 4394, 4397, F2, 3, '개구리불→저장칸 통로', FL2)
door(FDS, 'south', '③남쪽 철문(개구리불을 풀면 열림)'); door(FDB, 'east', '③뒷문(개구리불을 풀면 열림, 조종실 지름길)')
S(1814, F2, FR[3] + 1, 'waxed_chiseled_copper', '문 밑'); S(FX, F2, 4388, 'waxed_chiseled_copper', '문 밑')
for y in range(F2 + 1, F1): hollow(1820, 1820, y, y, 4388, 4388, '뒷문 사다리 굴') if (1820, y, 4388) not in D else None
for y in range(F2 + 1, F1 + 1): S(1820, y, 4388, 'ladder[facing=west,waterlogged=false]', '조종실 뒷문 사다리')
shell(1819, 1821, F2, F1 - 1, 4387, 4389, '뒷문 사다리 굴 벽')
lamp(1814, 63, 4396, '통로 등')
sign(1813, F2 + 2, 4396, 'south', ['↑ 개구리불 방', '철문은 그 방', '레버를 풀어야', '열린다'])

# ==================== 2층: 잠긴 기계 홀(부두 밑) ====================
HL = (1826, 1845, 4399, 4410)
room(HL[0], HL[1], HL[2], HL[3], F2, 5, '잠긴 기계 홀', FL2)
step('잠긴 기계 홀', 1835, 61, 4405)
gate('홀', G2P, 'south', '2층 홀 수문(보통·빠짐에 열림)')
for yy in (0, 1): S(G2P[0], G2P[1] + yy, G2P[2], D[(G2P[0], G2P[1] + yy, G2P[2])].replace('open=false', 'open=true'), '2층 홀 수문(처음 = 보통 → 열림)')
for (x, z) in ((1828, 4401), (1828, 4409), (1843, 4409), (1838, 4401)):
    for y in range(F2 + 1, F2 + 6): S(x, y, z, 'mangrove_log[axis=y]', '홀 기둥')
cx, cy = 4403, F2 + 3                                    # 서벽의 멈춘 톱니(장식)
for dz in range(-3, 4):
    for dy in range(-2, 3):
        r = (dz * dz + (dy) ** 2) ** .5
        if r < 2.9: S(HL[0] - 1, cy + dy, cx + dz, 'waxed_weathered_copper' if r > 1.8 else ('waxed_copper_block' if r < .8 else 'polished_deepslate'), '멈춘 톱니(장식)')
room(1819, 1825, 4408, 4409, F2, 3, '저장칸→홀 통로', FL2)
for (x, z) in ((1830, 4404), (1836, 4404), (1841, 4404), (1830, 4408), (1836, 4408), (1841, 4408)): lamp(x, 65, z, '홀 등')
sign(1834, F2 + 2, 4399, 'south', ['수문 너머 우물', '물이 높으면 닫히고', '보통·빠짐이면', '열린다'])
sign(1836, F2 + 2, 4410, 'north', ['← 저장칸·개구리불', '→ 관 판 방', '↑ 북동 물기둥 방', '사다리 → 부두'])
# 오름 사다리 굴(홀 동북 → 부두 바닥 다락문)
for y in range(F2 + 1, F1): S(1845, y, 4406, 'ladder[facing=west,waterlogged=false]', '홀→부두 사다리')
for y in range(F2 + 6, F1): S(1844, y, 4405, 'mud_bricks', '사다리 굴 벽'); S(1844, y, 4407, 'mud_bricks', '사다리 굴 벽'); S(1845, y, 4405, 'mud_bricks', '사다리 굴 벽'); S(1845, y, 4407, 'mud_bricks', '사다리 굴 벽')
for y in range(F2 + 6, F1 - 1): S(1844, y, 4406, 'mud_bricks', '레버 밑 막이')
S(*HHL, 'lever[face=ceiling,facing=west,powered=false]', '다락문 레버(사다리 꼭대기 옆, 밑에서만 닿음)')
sign(1845, F2 + 2, 4405, 'west', ['↑ 부두로 나가는', '사다리', '꼭대기 레버로', '다락문을 연다'])
# 동북 통로 → 물기둥 방
room(1844, 1845, 4387, 4398, F2, 3, '홀→물기둥 방 통로', FL2)
hollow(1844, 1845, F2 + 1, F2 + 3, HL[2] - 1, HL[2] - 1, '통로 문')
lamp(1844, 64, 4392, '통로 등')

# ==================== 2층: 관 판 방(동남) ====================
PR = (1847, 1857, 4400, 4412)
room(PR[0], PR[1], PR[2], PR[3], F2, 6, '관 판 방', FL2)
hollow(1846, 1846, F2 + 1, F2 + 3, 4408, 4409, '홀→관 판 방 문')
step('관 판 방', 1852, 61, 4405)
BG, PIPE, WET = 'polished_deepslate', 'waxed_copper_block', 'light_blue_concrete'
PZ = PR[2] - 1
TILES = [(1849, F2 + 5), (1849, F2 + 2), (1852, F2 + 2), (1852, F2 + 5), (1855, F2 + 5), (1855, F2 + 2)]
SOL = [2, 0, 3, 1, 2, 0]; START = [0, 1, 2, 3, 1, 2]
ARM = [(0, 1), (1, 0), (0, -1), (-1, 0)]
IN_ = [3, 0, 3, 2, 3, 0]; OUT_ = [2, 1, 0, 1, 2, 1]
def wetlist(r):
    w = [0] * 6
    for i in range(6):
        if IN_[i] not in (r[i], (r[i] + 1) % 4): break
        w[i] = 1
        if OUT_[i] not in (r[i], (r[i] + 1) % 4): break
    return w, w[5] == 1 and OUT_[5] in (r[5], (r[5] + 1) % 4)
assert wetlist(SOL)[1] and not wetlist(START)[1]
w0, _ = wetlist(START)
BTNST = 'stone_button[face=wall,facing=south,powered=false]'
for i, (cx_, cy_) in enumerate(TILES):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): S(cx_ + dx, cy_ + dy, PZ, BG, '①관 판')
    S(cx_, cy_, PZ, WET if w0[i] else PIPE, '①관 가운데')
    for a in (START[i], (START[i] + 1) % 4): S(cx_ + ARM[a][0], cy_ + ARM[a][1], PZ, WET if w0[i] else PIPE, '①관')
    S(cx_, cy_, PZ + 1, BTNST, '①관 돌리는 단추')
SRC = (1847, F2 + 5, PZ); OUTP = (1857, F2 + 2, PZ); S(*SRC, WET, '①물통'); S(*OUTP, PIPE, '①배수구')
sign(1847, F2 + 4, PZ + 1, 'south', ['물통', '물이 오는 곳', '→ 오른쪽으로', '']); sign(1857, F2 + 3, PZ + 1, 'south', ['배수구', '물이 나갈 곳', '↓ 여기까지', ''])
sign(1847, F2 + 2, 4404, 'east', ['단추를 누르면', '관이 돌아간다', '물통에서 배수구', '까지 이어라'])
sign(1857, F2 + 2, 4404, 'west', ['다 이어지면', '우물 물을 다', '뺄 수 있다', '(조종실 ▼ 내림)'])
for (x, z) in ((1849, 4403), (1855, 4403), (1849, 4409), (1855, 4408)): lamp(x, 66, z, '관 판 방 등')
# 관 판 방 → 3층: 서쪽으로 내려가는 계단 → 수문 앞 통로 → 우물 동벽 수문
for k in range(12):
    x = 1855 - k; T = 59 - k
    for z in (4411, 4412):
        if k < 11: S(x, T, z, stair('east', 'mossy_stone_brick_stairs'), '배수 계단')
        else: S(x, F3, z, FL3(x, z, 0, 0, 0, 0), '배수 계단 밑')
        for y in range(T + 1, T + 3): S(x, y, z, 'cave_air', '배수 계단 머리')
    shell(x, x, T - 1, T + 3, 4410, 4413, '배수 계단 벽', yf=T)
hollow(1856, 1856, F2 + 1, F2 + 3, 4411, 4412, '계단 위')
room(1843, 1844, 4392, 4412, F3, 3, '배수 통로', FL3)
gate('배수', G4P, 'west', '배수 통로 → 우물 바닥 수문(빠짐에 열림)')
for z in (4396, 4402, 4408): lamp(1843, 51, z, '배수 통로 등')
sign(1843, F3 + 2, 4393, 'east', ['우물 바닥 수문', '물이 다 빠져야', '열린다', ''])
sign(1857, F2 + 2, 4410, 'west', ['↓ 배수 계단', '우물 바닥으로', '(물이 빠진 뒤)', ''])
step('배수 통로', 1844, 49, 4400)

# ==================== 2층: 물기둥 방(동북) / 3층: 앞방·물 밑 굴 ====================
VN = (1844, 1856, 4365, 4386)
room(VN[0], VN[1], VN[2], VN[3], F2, 5, '물기둥 방', FL2)
POOLV = (1847, 1853, 4367, 4383)
box(POOLV[0], POOLV[1], F2 - 2, F2 - 2, POOLV[2], POOLV[3], 'mossy_stone_bricks', '물기둥 방 못 바닥')
box(POOLV[0], POOLV[1], F2 - 1, F2, POOLV[2], POOLV[3], WATER, '물기둥 방 못')
step('물기둥 방', 1845, 61, 4375)
AN = (1849, 1857, 4362, 4371)
room(AN[0], AN[1], AN[2], AN[3], F3, 5, '물 밑 앞방', FL3)
box(1850, 1853, F3 - 2, F3 - 2, 4365, 4370, 'mossy_stone_bricks', '앞방 못 바닥'); box(1850, 1853, F3 - 1, F3, 4365, 4370, WATER, '앞방 못')
step('물 밑 앞방', 1856, 49, 4365)
TUBE = dict(초록=dict(x=1852, z=4368, up=0, g='lime_stained_glass'), 앞방오름=dict(x=1850, z=4370, up=1, g='glass'),
            주황=dict(x=1849, z=4376, up=0, g='orange_stained_glass', back=(1847, 4376)), 하늘=dict(x=1849, z=4380, up=0, g='light_blue_stained_glass', back=(1847, 4380)))
for n, t in TUBE.items():
    x0, z0 = t['x'], t['z']
    S(x0, F3 - 2, z0, 'soul_sand' if t['up'] else 'magma_block', f'④{n} 밑')
    for y in range(F3 - 1, F2 + 1): S(x0, y, z0, f'bubble_column[drag={"false" if t["up"] else "true"}]', f'④{n} 물기둥')
    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for y in (F2 - 1, F2):
            if not t['up']: S(x0 + dx, y, z0 + dz, t['g'], f'④{n} 테(못)')
        for y in range(F3 + 1, F2 - 1):
            if (x0 + dx, y, z0 + dz) not in D or nm(D[(x0 + dx, y, z0 + dz)]) in AIRS or AN[0] <= x0 + dx <= AN[1] and AN[2] <= z0 + dz <= AN[3]:
                S(x0 + dx, y, z0 + dz, t['g'] if AN[0] <= x0 + dx <= AN[1] and AN[2] <= z0 + dz <= AN[3] and y <= F3 + 5 else ('sea_lantern' if y in (F3 + 3, F3 + 8) and (dx, dz) == (0, 1) else 'mud_bricks'), f'④{n} 관 벽')
    if 'back' in t:                                      # 틀린 관: 물 밑 굴 → 옆 오름 기둥 → 못으로 돌아옴
        bx, bz = t['back']
        for x in range(bx, x0):
            for y in (F3 - 1, F3): S(x, y, z0, WATER, f'④{n} 물 밑 굴')
            S(x, F3 - 2, z0, 'mossy_stone_bricks', '굴 바닥')
        S(bx, F3 - 2, bz, 'soul_sand', f'④{n} 돌아오는 기둥 밑')
        for y in range(F3 - 1, F2 + 1): S(bx, y, bz, 'bubble_column[drag=false]', f'④{n} 돌아오는 기둥')
        for x in range(bx - 1, x0 + 2):
            for z in (z0 - 1, z0 + 1):
                for y in range(F3 - 2, F3 + 1):
                    if (x, y, z) not in D: S(x, y, z, 'mossy_stone_bricks', '굴 벽')
            for y in range(F3 + 1, F2 - 1):
                if (x, y, z0) not in D or x not in (bx, x0): S(x, y, z0, 'mud_bricks', '굴 위 막이') if (x, y, z0) not in D else None
        for y in range(F3 + 1, F2 - 1):
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (bx + dx, y, bz + dz) not in D: S(bx + dx, y, bz + dz, 'sea_lantern' if y in (F3 + 3, F3 + 8) and (dx, dz) == (0, -1) else 'mud_bricks', '돌아오는 기둥 벽')
        S(bx - 1, F3 - 1, z0, 'mossy_stone_bricks', '굴 끝'); S(bx - 1, F3, z0, 'mossy_stone_bricks', '굴 끝'); S(x0 + 1, F3 - 1, z0, 'mossy_stone_bricks', '굴 끝'); S(x0 + 1, F3, z0, 'mossy_stone_bricks', '굴 끝')
        S(bx, F3 - 3, bz, 'mossy_stone_bricks', '굴 밑'); S(x0, F3 - 3, z0, 'mossy_stone_bricks', '굴 밑')
        for x in range(bx, x0 + 1): S(x, F3 + 1, z0, 'mud_bricks', '굴 천장') if x not in (bx, x0) else None
for (x, y, z) in ((1849, F3 - 3, 4376), (1847, F3 - 3, 4376), (1849, F3 - 3, 4380), (1847, F3 - 3, 4380)): pass
# 들여다보는 창(물기둥 방 동쪽 바닥 → 앞방)
for x in (1855, 1856):
    for z in (4366, 4367, 4368):
        for y in range(F3 + 6, F2 + 1): S(x, y, z, 'glass', '④들여다보는 창')
sign(1856, F2 + 2, 4369, 'west', ['발밑 유리 너머가', '보물로 가는 앞방', '그 방에 내려온', '관의 색을 보라'])
sign(1856, F2 + 2, 4372, 'west', ['색 테 셋 가운데', '본 색의 테 안으로', '뛰어들어라', '틀리면 돌아온다'])
sign(1844, F2 + 2, 4384, 'east', ['물기둥 방', '불·물 속에서도', '다치지 않는다', '(이 방 안에서만)'])
sign(1845, F2 + 2, 4365, 'south', ['유리관 물기둥은', '저장고에서 부두로', '나가는 길', '(여기서는 못 탐)'])
for (x, z) in ((1845, 4367), (1845, 4373), (1845, 4380), (1855, 4369), (1855, 4375), (1855, 4382), (1850, 4365), (1850, 4385)): lamp(x, 65, z, '물기둥 방 등')
for (x, z) in ((1848, 4372), (1852, 4374), (1848, 4383), (1853, 4383), (1851, 4378), (1852, 4381)): S(x, F2 - 2, z, 'sea_lantern', '못 밑 등')
for (x, z) in ((1856, 4363), (1856, 4370), (1850, 4363), (1853, 4371)): lamp(x, 53, z, '앞방 등')
sign(1856, F3 + 2, 4371, 'north', ['수문지기 열쇠를', '가진 사람이', '이 철문 앞에 서면', '열린다'])
sign(1849, F3 + 2, 4363, 'east', ['↑ 유리관 오름', '기둥으로 물기둥', '방에 돌아간다', ''])
# 앞방 → 열쇠 철문 → 기계 심장
G6P = (1853, F3 + 1, AN[3] + 1)
room(1853, 1853, 4372, 4383, F3, 3, '앞방→심장 통로', FL3)
gate('열쇠', G6P, 'south', '기계 심장 철문(수문지기 열쇠)')
lamp(1853, 52, 4378, '통로 등')

# ==================== 3층: 기계 심장 · 증표 ====================
VT = (1847, 1857, 4384, 4397)
room(VT[0], VT[1], VT[2], VT[3], F3, 7, '기계 심장', FL3)
step('기계 심장', 1849, 49, 4390)
for dx in (-1, 0, 1):                                    # 가운데 멈춘 기계 심장(구리 덩이 + 개구리불)
    for dz in (-1, 0, 1):
        for y in (F3 + 1, F3 + 2, F3 + 3):
            S(1852 + dx, y, 4391 + dz, 'verdant_froglight[axis=y]' if (dx, dz) == (0, 0) and y == F3 + 2 else ('waxed_copper_block' if abs(dx) + abs(dz) < 2 else 'waxed_weathered_cut_copper'), '기계 심장(장식)')
for (x, z) in ((1849, 4386), (1855, 4386), (1849, 4396), (1855, 4396)):
    for y in range(F3 + 1, F3 + 8): S(x, y, z, 'waxed_weathered_cut_copper' if y in (F3 + 1, F3 + 7) else 'mangrove_log[axis=y]', '심장 방 기둥')
CHESTS.append(dict(곳='기계 심장 보물 상자', 키='treasure', x=1857, y=F3 + 1, z=4390, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_ingot', 6, None), (15, 'minecraft:cooked_cod', 6, None)]))
CHESTS.append(dict(곳='기계 심장 둘째 상자(보물표)', 키='loot', x=1857, y=F3 + 1, z=4393, 상태='chest[facing=west,type=single,waterlogged=false]', 표='minecraft:chests/simple_dungeon', Items=[]))
for (x, z) in ((1850, 4387), (1854, 4387), (1850, 4395), (1854, 4395), (1856, 4391), (1848, 4391), (1849, 4393), (1856, 4394), (1852, 4396), (1852, 4386)): lamp(x, 55, z, '심장 방 등')
# 나가는 물기둥(유리관, 부두 동쪽 턱까지) + 맹그로브 문
VLV = (1847, F3 + 2, 4386)
S(*VLV, 'lever[face=wall,facing=east,powered=false]', '물기둥 끝 다락문 레버')
door((VT[0] - 1, F3 + 1, COL[1]), 'east', '물기둥 들어가는 문(손으로 엶)', kind='mangrove_door')
S(COL[0], F3, COL[1], 'soul_sand', '나가는 물기둥 밑')
for y in range(F3 + 1, F1 + 1): S(COL[0], y, COL[1], 'bubble_column[drag=false]', '나가는 물기둥')
for y in range(F3, F1 + 1):
    for (dx, dz) in ((-1, 0), (0, -1), (0, 1), (1, 0)):
        p = (COL[0] + dx, y, COL[1] + dz)
        if p == (VT[0] - 1, F3 + 1, COL[1]) or p == (VT[0] - 1, F3 + 2, COL[1]): continue
        inside_vent = VN[0] <= p[0] <= VN[1] and VN[2] <= p[2] <= VN[3] and F2 + 1 <= y <= F2 + 5
        inside_ew = EW[0] <= p[0] <= EW[1] and EW[2] <= p[2] <= EW[3] and y == F1
        if inside_vent: S(*p, 'glass', '나가는 물기둥 유리관')
        elif inside_ew: S(*p, 'waxed_oxidized_cut_copper', '물기둥 둘레 바닥')
        elif p not in D or nm(D[p]) in AIRS: S(*p, 'mud_bricks', '나가는 물기둥 벽')
S(COL[0] - 1, F3 + 7, COL[1], 'sea_lantern', '물기둥 벽 등'); S(COL[0] - 1, F1 - 2, COL[1], 'sea_lantern', '물기둥 벽 등')
sign(1847, F3 + 2, 4385, 'east', ['나가는 길', '레버로 부두 다락문', '을 열고 서쪽', '문의 물기둥을 타라'])
sign(1848, F3 + 3, 4384, 'south', ['잠긴 기계 저장고', '기계 심장', '넷째 증표를', '얻는 곳'])

# ==================== 3층: 진흙 굴(서) → 수문지기 방(북서) → 우물 바닥 ====================
gate('계단밑', G3P, 'north', '잠긴 계단 밑 수문(빠짐에 열림)')
MUD = [(1785, 4406), (1785, 4393), (1790, 4393), (1790, 4381), (1786, 4381), (1786, 4366), (1791, 4366), (1791, 4361), (1796, 4361)]
mudcells = []
for (a, b), (c, e) in zip(MUD, MUD[1:]):
    for t in range(max(abs(c - a), abs(e - b)) + 1):
        x = a + (c > a) * t - (c < a) * t; z = b + (e > b) * t - (e < b) * t
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1): mudcells.append((x + dx, z + dz))
mudcells = sorted(set(mudcells))
MS = set(mudcells)
for (x, z) in mudcells:
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            q = (x + dx, z + dz)
            if q in MS: continue
            for y in range(F3, F3 + 5):
                if (q[0], y, q[1]) not in D: S(q[0], y, q[1], 'mud' if y <= F3 + 1 else ('mud_bricks' if h(q, y) % 4 else 'packed_mud'), '진흙 굴 벽')
for (x, z) in mudcells:
    S(x, F3, z, 'mud' if h(x, z) % 4 else 'packed_mud', '진흙 굴 바닥')
    for y in range(F3 + 1, F3 + 4): S(x, y, z, 'cave_air', '진흙 굴')
    S(x, F3 + 4, z, 'mud_bricks' if h(z, x) % 5 else 'packed_mud', '진흙 굴 천장')
for (x, z) in mudcells:
    if h(x, z, 1) % 11 == 0 and (x, F3 + 3, z) in D and (x - 1, z) in MS and (x + 1, z) in MS: S(x, F3 + 3, z, 'mangrove_roots[waterlogged=false]', '늘어진 뿌리')
step('진흙 굴', 1785, 49, 4400); step('진흙 굴 북쪽', 1786, 49, 4370)
for (x, z) in ((1785, 4403), (1785, 4396), (1789, 4389), (1790, 4383), (1786, 4376), (1786, 4369), (1790, 4364), (1794, 4361)): lamp(x, F3 + 3, z, '진흙 굴 등')
sign(1784, F3 + 2, 4406, 'east', ['진흙 굴', '북쪽 끝에', '수문지기 방', ''])
KR = (1798, 1812, 4356, 4367)
room(KR[0], KR[1], KR[2], KR[3], F3, 5, '수문지기 방', FL3)
hollow(1797, 1797, F3 + 1, F3 + 2, 4360, 4362, '수문지기 서쪽 문')
step('수문지기 방', 1805, 49, 4362)
CHESTS.append(dict(곳='수문지기 열쇠 상자', 키='key', x=1805, y=F3 + 1, z=4356, 상태='chest[facing=south,type=single,waterlogged=false]', Items=[(13, 'minecraft:tripwire_hook', 1, 'KEY')]))
for (x, z) in ((1800, 4358), (1810, 4358), (1800, 4365), (1810, 4365), (1805, 4361)): lamp(x, 53, z, '수문지기 방 등')
for x in (1803, 1804, 1806, 1807): S(x, F3 + 1, 4356, 'waxed_weathered_cut_copper', '수문지기 책상')
sign(1802, F3 + 2, 4356, 'south', ['수문지기 방', '열쇠는 기계 심장', '철문을 연다', '(물기둥 방 아래)'])
sign(1810, F3 + 2, 4367, 'north', ['→ 우물 바닥', '수문은 물이', '다 빠져야', '열린다'])
room(1811, 1812, 4368, 4385, F3, 3, '수문지기 통로', FL3); room(1813, 1824, 4383, 4385, F3, 3, '수문지기 통로', FL3)
gate('수문지기', G5P, 'east', '수문지기 통로 → 우물 바닥 수문(빠짐에 열림)')
for (x, z) in ((1811, 4372), (1812, 4379), (1817, 4384), (1822, 4384)): lamp(x, 51, z, '통로 등')

# 남은 풀(받침 없어질 것) 걷기·공기 줄 빼기
for sx in range(1833, 1844):
    for sz in range(4415, 4428):
        for y in (82, 83):
            if (sx, y, sz) not in D and nm(cur(sx, y, sz)) in PLANT:
                low = (sx, y - 1, sz)
                if low in D and nm(D[low]) not in ('grass_block',): S(sx, y, sz, 'air', '받침 없어질 풀 걷기')
for c in CHESTS: S(c['x'], c['y'], c['z'], c['상태'], c['곳'])
for sg in SIGNS: S(sg['x'], sg['y'], sg['z'], sg['상태'], '표지')
SHW = sorted(p for p in D if SH[0] <= p[0] <= SH[1] and SH[2] <= p[2] <= SH[3] and 49 <= p[1] <= 70 and (nm(D[p]) in AIRS or nm(D[p]) == 'ladder'))
for p in SHW:
    if p[1] <= WLEV['보통']: S(*p, WATER if nm(D[p]) in AIRS else D[p].replace('waterlogged=false', 'waterlogged=true'), '우물 물(처음 = 보통)')
ENT = (1833, 1843, 4411, 4427)
exec(open(HERE / '점검4.py', encoding='utf8').read())
