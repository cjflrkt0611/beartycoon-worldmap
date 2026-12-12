"""16-0 던전6 '사당 밑 뿌리 서고' 칸 설계(엘프 서쪽 숲, 도로 사당 2 둘레). 정본 읽기만(판독_d6.npz) → 던전6_칸.json, 던전6_붙임.mcfunction, 던전6_검사.json.
모험 모드 기준: 캐기·놓기 없이 풀림(퇴비통 넣기·물건 버리기(Q)·사다리·덩굴·레버만).
층: 지상 입구 계단(사당 북쪽 x539–541, z2721–) → 1층 Y57(들머리 → 뿌리 홀 → 온실 ① 퇴비통 셋 → 철문 → 덩굴 굴 ② 뿌리·덩굴 점프 길 → 계단)
    → 2층 Y47(복도 → 저울 방 ③ 무게 맞추기 → 철문 → 뿌리 서고(보물 상자·조각) → 지름길 사다리 → 들머리 바닥 철 다락문).
몹: 생성기 없음, 빛 채움(서는 칸 블록 빛 0 없음). 보물: 상자만(붙임 함수로 내용).
python -I -X utf8 던전6_설계.py"""
import os, sys, json, hashlib, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '소재다시'))
import jarchk
d = np.load(os.path.join(HERE, '판독_d6.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
KEYS = json.load(open(os.path.join(HERE, 'names_d6.json'), encoding='utf8'))
GG = np.load(os.path.join(HERE, 'd6_G.npy'))


def cur(x, y, z): return KEYS[V[y + 64, z - Z0, x - X0]]
def curn(x, y, z): return cur(x, y, z).split('[')[0].replace('minecraft:', '')
def G(x, z): return int(GG[z - Z0, x - X0])


NATURAL = {'stone', 'deepslate', 'dirt', 'grass_block', 'andesite', 'granite', 'diorite', 'gravel', 'tuff', 'coarse_dirt', 'rooted_dirt', 'clay', 'podzol', 'moss_block'}
SOFTTOP = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'bush', 'moss_carpet', 'dandelion', 'poppy', 'firefly_bush', 'wildflowers', 'pink_petals'}
D = {}; WHY = {}
BLD = (535, 2739, 554, 2758, 84, 107)                           # 도로 사당 2 설치 상자(x1 z1 x2 z2 y1 y2)
KEEP = (BLD[0] - 6, BLD[1] - 6, BLD[2] + 6, BLD[3] + 6, BLD[4] - 6, BLD[5] + 6)   # ±6: 한 칸도 바꾸지 않음


def h(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:6], 16)


def wall(x, y, z, kind='R'):
    if kind == 'R': L = ['mossy_cobblestone'] * 4 + ['cobblestone'] * 2 + ['mossy_stone_bricks'] * 2 + ['stone_bricks', 'rooted_dirt']
    elif kind == 'B': L = ['mossy_stone_bricks'] * 4 + ['stone_bricks'] * 3 + ['cracked_stone_bricks', 'mossy_cobblestone']
    return L[h(x, y, z) % len(L)]


def S(x, y, z, st, why=''):
    D[(x, y, z)] = st
    if why: WHY[(x, y, z)] = why


def shell(x0, x1, y0, y1, z0, z1, kind='R', why='벽'):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or y in (y0, y1) or z in (z0, z1):
                    if (x, y, z) not in D and curn(x, y, z) in NATURAL: S(x, y, z, wall(x, y, z, kind), why)


def hollow(x0, x1, y0, y1, z0, z1, st='cave_air', why='방'):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1): S(x, y, z, st, why)


def room(x0, x1, z0, z1, yf, h_, kind='R', why='방', floor=None):
    shell(x0 - 1, x1 + 1, yf, yf + h_ + 1, z0 - 1, z1 + 1, kind, why + ' 벽')
    hollow(x0, x1, yf + 1, yf + h_, z0, z1, why=why)
    if floor:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): S(x, yf, z, floor(x, z), why + ' 바닥')


def wire(**c):
    p = {k: c.get(k, 'none') for k in ('east', 'north', 'south', 'west')}
    return 'redstone_wire[' + ','.join(f'{k}={v}' for k, v in sorted(p.items())) + ',power=0]'


def stairs(f, half='bottom'): return f'mossy_stone_brick_stairs[facing={f},half={half},shape=straight,waterlogged=false]'
LANT = 'lantern[hanging=true,waterlogged=false]'
FLOOR_R = lambda x, z: ['mossy_cobblestone', 'mossy_stone_bricks', 'moss_block', 'cobblestone', 'mossy_stone_bricks', 'rooted_dirt'][h(x, z, 7) % 6]
FLOOR_B = lambda x, z: ['mossy_stone_bricks', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks'][h(x, z, 9) % 4]
FLOOR_P = lambda x, z: 'spruce_planks' if h(x, z, 5) % 5 else 'mossy_stone_bricks'
CHESTS = []; SIGNS = []; KICK = []; NOTES = []
STEPS = []                                                     # (이름, x,y,z 서는 칸) 투어·동선 검사용

# =============================== 지상 입구 + 계단(남쪽으로 내려감) ===============================
# 입구 마당(사당 북쪽 뒤 풀밭, 지면 Y73–74). 큰 정글나무 밑동(x537–539, z2719–2720)과 뿌리를 피해 그 동쪽: 계단 x542–544, 1단 z2721(Y72) … 15단 z2735(Y58)
SX = 543; SXS = (SX - 1, SX, SX + 1)
for i in range(1, 16):
    z = 2720 + i; yb = 73 - i
    for x in SXS:
        S(x, yb, z, stairs('north'), '입구 계단')
        for y in range(yb + 1, yb + 5):
            if y <= G(x, z) or curn(x, y, z) not in ('air', 'cave_air'): S(x, y, z, 'cave_air' if y <= G(x, z) else 'air', '입구 계단 머리')
    shell(SX - 2, SX + 2, yb - 1, yb + 5, z, z, 'B', '입구 계단 벽')
    if i % 5 == 0: S(SX, yb + 4, z, LANT, '입구 계단 등')
# 지붕이 시작되는 곳(z2724): 땅 윗면 Y74 를 이끼 돌벽돌 상인방으로, 그 밑 뿌리
for x in SXS:
    S(x, 74, 2724, 'mossy_stone_bricks', '입구 상인방(땅 윗면)'); S(x, 73, 2724, 'hanging_roots[waterlogged=false]', '입구 뿌리')
for x in (SX - 2, SX + 2):
    S(x, 74, 2724, 'chiseled_stone_bricks', '입구 기둥머리(땅 윗면)')
# 트인 구간(z2721–2723) 양옆 땅 위 낮은 담(옆에서 떨어지지 않게), 입구 표시 기둥
for z in (2721, 2722, 2723):
    for x in (SX - 2, SX + 2):
        S(x, 74, z, 'mossy_cobblestone_wall[east=none,north=low,south=low,up=true,waterlogged=false,west=none]', '입구 낮은 담')
for x in (SX - 2, SX + 2):
    S(x, 74, 2720, 'mossy_stone_bricks', '입구 기둥'); S(x, 75, 2720, 'mossy_cobblestone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]', '입구 기둥머리')
    S(x, 76, 2720, 'lantern[hanging=false,waterlogged=false]', '입구 등')
SIGNS.append(dict(x=SX + 2, y=74, z=2719, 상태='spruce_wall_sign[facing=north,waterlogged=false]', 글=['뿌리 서고', '사당 밑 옛 서고', '↓ 내려가는 길', '']))
STEPS.append(('입구 마당', SX, 74, 2718))
ENT = (SX - 4, SX + 4, 2716, 2726)                                # 겉 땅을 바꿔도 되는 입구 둘레
# =============================== 1층 (Y57, 걷는 높이 58) ===============================
room(536, 544, 2736, 2741, 57, 4, 'R', '들머리', FLOOR_R)                       # 들머리(계단 끝)
for x in SXS:                                                                 # 마지막 계단 칸이 들머리 북벽(z2735)을 지남 → 다시
    S(x, 58, 2735, stairs('north'), '입구 계단')
    for y in range(59, 63): S(x, y, 2735, 'cave_air', '입구 계단 머리')
room(530, 547, 2742, 2755, 57, 6, 'R', '뿌리 홀', FLOOR_R)                     # 뿌리 홀(들머리와 한 칸으로 이어짐)
room(550, 558, 2742, 2753, 57, 5, 'R', '온실', FLOOR_R)
for x in (548, 549):                                                          # 홀 ↔ 온실 트인 문(2칸 폭)
    for z in (2747, 2748):
        for y in (58, 59, 60): S(x, y, z, 'cave_air', '홀→온실 문')
STEPS += [('들머리', 540, 58, 2738), ('뿌리 홀', 536, 58, 2749), ('온실', 554, 58, 2748)]
# 홀 꾸밈: 가운데 뿌리 기둥(바닥~천장), 천장 뿌리 흙 조각 + 매달린 뿌리, 가문비 들보, 이끼 깔개
for (x, z) in ((538, 2749), (539, 2749), (538, 2750), (539, 2750)):
    for y in range(58, 64): S(x, y, z, 'rooted_dirt' if (y + x + z) % 3 else 'mangrove_roots[waterlogged=false]', '뿌리 기둥')
for (x, z) in ((537, 2749), (540, 2750), (538, 2748), (539, 2751)):
    S(x, 58, z, 'mangrove_roots[waterlogged=false]', '뿌리 기둥 발')
for x in range(530, 548):
    if h(x, 1) % 3 == 0: S(x, 64, 2745, 'rooted_dirt', '천장 뿌리 흙'); S(x, 63, 2745, 'hanging_roots[waterlogged=false]', '매달린 뿌리')
    if h(x, 2) % 3 == 0: S(x, 64, 2753, 'rooted_dirt', '천장 뿌리 흙'); S(x, 63, 2753, 'hanging_roots[waterlogged=false]', '매달린 뿌리')
for z in range(2742, 2756): S(534, 64, z, 'spruce_log[axis=z]', '가문비 들보'); S(544, 64, z, 'spruce_log[axis=z]', '가문비 들보')
for (x, z) in ((532, 2743), (533, 2743), (532, 2744), (545, 2754), (546, 2754), (546, 2753), (531, 2752), (531, 2753)):
    S(x, 58, z, 'moss_carpet', '이끼 깔개')
for (x, z) in ((534, 2748), (544, 2748), (534, 2752), (544, 2752), (539, 2744)): S(x, 63, z, LANT, '홀 등')
SIGNS.append(dict(x=547, y=59, z=2746, 상태='spruce_wall_sign[facing=west,waterlogged=false]', 글=['동쪽 온실', '퇴비통 셋을', '가득 채우면', '뿌리 길이 열린다']))
S(547, 59, 2746, 'spruce_wall_sign[facing=west,waterlogged=false]', '홀 안내 표지')
# ---------- ① 온실: 퇴비통 셋(북벽 앞, x552·554·556) → 비교기(북벽 속) → 문턱 줄 8칸(가득=8만 통과) → 중계기 → 입력 블록 + 반전 횃불 → C줄 → O → 횃불 → 철문(x560, z2743)
CX = (552, 554, 556)
for x in CX:
    S(x, 58, 2742, 'composter[level=0]', '①퇴비통')
    S(x, 58, 2741, 'comparator[facing=south,mode=compare,powered=false]', '①비교기(퇴비통 읽음)')
    for z in range(2733, 2741): S(x, 58, z, wire(north='side', south='side'), '①문턱 줄(8칸: 가득(8)만 통과)')
    S(x, 58, 2732, 'repeater[delay=1,facing=south,locked=false,powered=false]', '①중계기')
    S(x, 58, 2731, 'stone', '①입력 블록')
    S(x, 58, 2730, 'redstone_wall_torch[facing=north,lit=true]', '①반전 횃불(덜 찼으면 켜짐)')
    KICK.append((x, 58, 2730, 'redstone_wall_torch[facing=north,lit=true]'))
for x in range(552, 560): S(x, 58, 2729, wire(east='side', west='side'), '①C줄(횃불 하나라도 켜지면 힘)')
S(560, 58, 2729, wire(west='side', south='side'), '①C줄')
for z in range(2730, 2741):
    S(560, 58, z, 'repeater[delay=1,facing=north,locked=false,powered=false]' if z == 2735 else wire(north='side', south='side'), '①C줄')
S(560, 58, 2741, 'stone', '①O(셋 다 가득이면 힘 없음)')
S(560, 58, 2742, 'redstone_wall_torch[facing=south,lit=false]', '①문 옆 횃불(켜지면 철문 열림)')
KICK.append((560, 58, 2742, 'redstone_wall_torch[facing=south,lit=false]'))
for x in (559, 561):
    for y in (58, 59): S(x, y, 2743, 'cave_air', '온실→덩굴 굴 통로')
S(560, 58, 2743, 'iron_door[facing=west,half=lower,hinge=left,open=false,powered=false]', '①철문')
S(560, 59, 2743, 'iron_door[facing=west,half=upper,hinge=left,open=false,powered=false]', '①철문')
shell(558, 562, 57, 60, 2742, 2744, 'R', '통로 벽')
S(553, 61, 2742, 'chiseled_stone_bricks', '①퇴비통 위 표시'); S(555, 61, 2742, 'chiseled_stone_bricks', '①퇴비통 위 표시')
CHESTS.append(dict(곳='1층 온실(퇴비 상자)', x=551, y=58, z=2752, 상태='chest[facing=north,type=single,waterlogged=false]',
                   Items=[('minecraft:flowering_azalea', 64, None), ('minecraft:flowering_azalea', 32, None), ('minecraft:moss_block', 64, None)]))
S(551, 58, 2752, 'chest[facing=north,type=single,waterlogged=false]', '온실 상자')
SIGNS.append(dict(x=553, y=59, z=2753, 상태='spruce_wall_sign[facing=north,waterlogged=false]', 글=['꽃 진달래·이끼를', '퇴비통에 넣어라', '셋 다 가득 차면', '동쪽 문이 열린다']))
S(553, 59, 2753, 'spruce_wall_sign[facing=north,waterlogged=false]', '온실 표지')
for (x, z) in ((550, 2744), (550, 2745), (550, 2749), (550, 2750), (558, 2750), (558, 2751), (557, 2753), (555, 2753)):
    S(x, 57, z, 'moss_block', '온실 이끼 바닥'); S(x, 58, z, 'flowering_azalea' if h(x, z) % 2 else 'azalea', '온실 진달래')
for (x, z) in ((552, 2747), (556, 2747), (552, 2751), (556, 2751)): S(x, 62, z, 'shroomlight', '온실 천장 버섯불')

# =============================== ② 덩굴 굴(x562–573, z2734–2755, 바닥 Y47 물 1칸, 천장 Y68) ===============================
room(562, 573, 2734, 2755, 47, 20, 'R', '덩굴 굴', lambda x, z: 'mossy_cobblestone' if h(x, z) % 3 else 'gravel')
for x in range(562, 574):
    for z in range(2734, 2756): S(x, 48, z, 'water[level=0]', '②못(떨어져도 안 다침)')
PADS = [('E 들목 턱', (562, 564), (2741, 2746), 57), ('P1', (562, 563), (2738, 2739), 57), ('P2', (562, 563), (2735, 2736), 58),
        ('P3', (565, 567), (2735, 2736), 59), ('V 덩굴 벽', (568, 568), (2734, 2737), 62), ('X 나가는 턱', (570, 573), (2734, 2738), 62)]
for (nm_, (xa, xb), (za, zb), top) in PADS:
    for x in range(xa, xb + 1):
        for z in range(za, zb + 1):
            for y in range(48, top + 1):
                if y == top: st = 'moss_block'
                elif nm_.startswith('E') or nm_.startswith('V') or nm_.startswith('X'): st = wall(x, y, z, 'R')
                else: st = 'rooted_dirt' if (x + y + z) % 3 else 'mangrove_roots[waterlogged=' + ('true' if y == 48 else 'false') + ']'
                S(x, y, z, st, '②' + nm_ + (' 윗면' if y == top else ' 기둥'))
    STEPS.append(('②' + nm_, (xa + xb) // 2, top + 1, (za + zb) // 2))
for y in (60, 61, 62):                                                    # 덩굴: V 서쪽 면(x567, P3 동쪽 칸 위)
    for z in (2735, 2736): S(567, y, z, 'vine[east=true,north=false,south=false,up=false,west=false]', '②덩굴(타고 오름)')
for y in range(48, 58):                                                   # 떨어지면: 못 → 사다리(서벽) → E 턱
    S(562, y, 2747, 'ladder[facing=east,waterlogged=' + ('true' if y == 48 else 'false') + ']', '②돌아오는 사다리')
for y in (63, 64, 65):                                                    # 나가는 구멍(동벽 x574) → 계단 머리
    for z in (2735, 2736): S(574, y, z, 'cave_air', '②나가는 구멍')
CHESTS.append(dict(곳='덩굴 굴 X 턱(열매 상자)', x=573, y=63, z=2738, 상태='chest[facing=west,type=single,waterlogged=false]',
                   Items=[('minecraft:sweet_berries', 16, None), ('minecraft:glow_berries', 8, None)]))
S(573, 63, 2738, 'chest[facing=west,type=single,waterlogged=false]', '열매 상자')
SIGNS.append(dict(x=562, y=59, z=2744, 상태='spruce_wall_sign[facing=east,waterlogged=false]', 글=['뿌리를 딛고', '덩굴을 타라', '떨어지면 못,', '사다리로 다시']))
for (x, z) in ((565, 2740), (570, 2740), (565, 2748), (570, 2748), (567, 2753), (571, 2744), (564, 2752)):
    for y in range(64, 68): S(x, y, z, 'iron_chain[axis=y,waterlogged=false]', '굴 등 사슬')
    S(x, 63, z, LANT, '굴 등')
for (x, z) in ((563, 2737), (566, 2738), (572, 2736)): S(x, 68, z, 'shroomlight', '굴 천장 버섯불')
for (x, y, z) in ((573, 55, 2750), (562, 54, 2753), (573, 58, 2742), (569, 56, 2755), (566, 52, 2734)):
    S(x, y, z, 'shroomlight', '굴 벽 버섯불')
# 계단 탑: 나가는 구멍 → x575–577, z2734–2736 바닥 62 → 남쪽으로 15단(z2737 Y61 … z2751 Y47)
room(575, 577, 2734, 2736, 62, 4, 'B', '2층 가는 계단 머리', FLOOR_B)
for y in (63, 64, 65):
    for z in (2735, 2736): S(574, y, z, 'cave_air', '②나가는 구멍')
for i in range(1, 16):
    z = 2736 + i; yb = 62 - i
    for x in (575, 576, 577):
        S(x, yb, z, stairs('north'), '계단 1→2층')
        for y in range(yb + 1, yb + 5): S(x, y, z, 'cave_air', '계단 1→2층')
    shell(574, 578, yb - 1, yb + 5, z, z, 'B', '계단 벽')
    if i % 5 == 0: S(576, yb + 4, z, LANT, '계단 등')
STEPS.append(('계단 머리', 576, 63, 2735))

# =============================== 2층 (Y47, 걷는 높이 48) ===============================
room(575, 577, 2752, 2760, 47, 3, 'B', '2층 복도', FLOOR_B)
room(556, 574, 2758, 2760, 47, 3, 'B', '2층 복도', FLOOR_B)
for (x, z) in ((576, 2755), (570, 2759), (562, 2759)): S(x, 50, z, LANT, '복도 등')
room(542, 555, 2757, 2767, 47, 5, 'B', '③저울 방', FLOOR_B)
for z in (2758, 2759, 2760):                                               # 복도 → 저울 방 동벽(x556) 트임
    for y in (48, 49, 50): S(556, y, z, 'cave_air', '저울 방 들목')
STEPS += [('2층 복도', 576, 48, 2756), ('③저울 방', 550, 48, 2760)]
# ③ 무게 맞추기: 바닥 한 칸 오목(548,47,2762)에 가벼운 무게판. 추(부싯돌, 한 개씩만 쌓임) 4개 = 힘 4 일 때만 서쪽 철문 열림.
PX, PZ = 547, 2762                                                          # 접시 자리. 배선은 바닥 밑 두 칸(Y45)
S(PX, 47, PZ, 'light_weighted_pressure_plate[power=0]', '③저울 접시(가벼운 무게판, 바닥 한 칸 오목)')
S(PX, 46, PZ, 'polished_andesite', '③저울 받침(무게판이 힘 → 밑 가루)')
for (x, z) in ((PX - 1, PZ - 1), (PX, PZ - 1), (PX + 1, PZ - 1), (PX - 1, PZ), (PX + 1, PZ), (PX - 1, PZ + 1), (PX, PZ + 1), (PX + 1, PZ + 1)):
    S(x, 47, z, 'polished_andesite', '③저울 둘레 바닥')
S(PX, 45, PZ, wire(east='side', west='side'), '③가운데 가루(받침 밑, 힘 = 무게판 힘)')
for x in range(PX + 1, PX + 4): S(x, 45, PZ, wire(east='side', west='side'), '③A줄(가운데 포함 4칸: 힘 4 이상)')
S(PX + 4, 45, PZ, 'repeater[delay=1,facing=west,locked=false,powered=false]', '③A 중계기')
S(PX + 5, 45, PZ, 'stone', '③XA')
S(PX + 6, 45, PZ, 'redstone_wall_torch[facing=east,lit=true]', '③A 반전 횃불(4 미만이면 켜짐)')
KICK.append((PX + 6, 45, PZ, 'redstone_wall_torch[facing=east,lit=true]'))
for x in range(PX - 4, PX): S(x, 45, PZ, wire(east='side', west='side'), '③B줄(가운데 포함 5칸: 힘 5 이상)')
S(PX - 5, 45, PZ, 'repeater[delay=1,facing=east,locked=false,powered=false]', '③B 중계기')
S(PX - 6, 45, PZ, 'stone', '③O(4 미만·5 이상이면 힘)')
S(PX + 6, 45, PZ + 1, wire(north='side', south='side'), '③C줄'); S(PX + 6, 45, PZ + 2, wire(north='side', west='side'), '③C줄')
for x in range(PX - 5, PX + 6):
    if x == PX - 1: S(x, 45, PZ + 2, 'repeater[delay=1,facing=east,locked=false,powered=false]', '③C 중계기')
    else: S(x, 45, PZ + 2, wire(east='side', west='side'), '③C줄')
S(PX - 6, 45, PZ + 2, wire(east='side', north='side'), '③C줄'); S(PX - 6, 45, PZ + 1, wire(north='side', south='side'), '③C줄(끝이 O를 가리킴)')
S(PX - 6, 46, PZ, 'redstone_torch[lit=false]', '③문 밑 횃불(힘 4일 때 켜짐)')
KICK.append((PX - 6, 46, PZ, 'redstone_torch[lit=false]'))
S(PX - 6, 47, PZ, 'stone_bricks', '③문 밑 바닥(횃불이 힘 → 철문 열림)')
S(PX - 6, 48, PZ, 'iron_door[facing=west,half=lower,hinge=left,open=false,powered=false]', '③철문')
S(PX - 6, 49, PZ, 'iron_door[facing=west,half=upper,hinge=left,open=false,powered=false]', '③철문')
for y in (48, 49): S(PX - 7, y, PZ, 'cave_air', '저울 방→서고 문')
S(PX - 6, 50, PZ, 'stone_bricks', '문 위')
# 단서: 북벽 선반에 촛불 4개 + 표지. 추 상자(부싯돌 8개, 한 칸에 1개씩만 쌓임)
S(PX, 48, 2757, 'candle[candles=4,lit=true,waterlogged=false]', '③단서 촛불 넷'); S(PX - 1, 48, 2757, 'chiseled_stone_bricks', '③단서 받침'); S(PX + 1, 48, 2757, 'chiseled_stone_bricks', '③단서 받침')
SIGNS.append(dict(x=PX, y=50, z=2757, 상태='spruce_wall_sign[facing=south,waterlogged=false]', 글=['촛불의 수만큼', '추를 접시에 던져라', '(Q로 버리기)', '틀리면 접시에 들어가 줍기']))
S(PX, 50, 2757, 'spruce_wall_sign[facing=south,waterlogged=false]', '③표지')
CHESTS.append(dict(곳='2층 저울 방(추 상자)', x=553, y=48, z=2766, 상태='chest[facing=north,type=single,waterlogged=false]',
                   Items=[('minecraft:flint', 1, '돌 추')] * 8))
S(553, 48, 2766, 'chest[facing=north,type=single,waterlogged=false]', '추 상자')
for (x, z) in ((545, 2760), (552, 2760), (545, 2765), (552, 2765)): S(x, 52, z, LANT, '저울 방 등')
# ---------- 뿌리 서고(x523–539, z2752–2767, 바닥 47, 높이 6)
room(523, 539, 2752, 2767, 47, 6, 'B', '뿌리 서고', FLOOR_P)
for y in (48, 49): S(540, y, PZ, 'cave_air', '저울 방→서고 문')
STEPS.append(('뿌리 서고', 531, 48, 2760))
for z in range(2753, 2767):                                                # 서벽 책장(띄엄띄엄 뿌리)
    for y in range(48, 52):
        S(523, y, z, 'bookshelf' if h(z, y) % 6 else 'rooted_dirt', '서고 책장')
for x in range(524, 539):                                                  # 남벽 책장(가운데 보물 자리 비움)
    if x in (530, 531, 532): continue
    for y in range(48, 52): S(x, y, 2767, 'bookshelf' if h(x, y) % 7 else 'mangrove_roots[waterlogged=false]', '서고 책장')
for x in range(524, 539):                                                  # 북벽 책장(지름길 구멍 x530–531 비움)
    if x in (529, 530, 531, 532): continue
    for y in range(48, 51): S(x, y, 2752, 'bookshelf', '서고 책장')
for (x, z) in ((527, 2757), (527, 2762), (535, 2757), (535, 2762)):         # 책장 섬(가운데 줄)
    for dz in (0, 1, 2):
        for y in (48, 49): S(x, y, z + dz, 'bookshelf', '서고 책장 섬')
for x in range(523, 540):                                                  # 천장 들보 + 매달린 뿌리
    for z in (2755, 2764): S(x, 54, z, 'spruce_log[axis=x]', '서고 들보')
    if h(x, 3) % 3 == 0: S(x, 54, 2759, 'rooted_dirt', '서고 천장 뿌리 흙'); S(x, 53, 2759, 'hanging_roots[waterlogged=false]', '서고 매달린 뿌리')
S(531, 48, 2761, 'lectern[facing=south,has_book=false,powered=false]', '서고 독서대(빈)')
for (x, z) in ((526, 2755), (536, 2755), (526, 2764), (536, 2764), (531, 2759)): S(x, 53, z, LANT, '서고 등')
for (x, z) in ((524, 2753), (538, 2753), (524, 2766), (538, 2766)): S(x, 48, z, 'candle[candles=3,lit=true,waterlogged=false]', '서고 촛불')
TREAS = [(531, 2766, 'north', '조각'), (528, 2766, 'north', 'minecraft:chests/simple_dungeon'), (534, 2766, 'north', 'minecraft:chests/village/village_plains_house')]
for (x, z, f, k) in TREAS:
    st = f'chest[facing={f},type=single,waterlogged=false]'; S(x, 48, z, st, '보물 상자')
    if k == '조각':
        CHESTS.append(dict(곳='뿌리 서고(마지막 상자)', x=x, y=48, z=z, 상태=st, Items=[('SHARD', 1, None), ('minecraft:glow_berries', 16, None), ('minecraft:book', 3, None)]))
    else: CHESTS.append(dict(곳='뿌리 서고(보물 상자)', x=x, y=48, z=z, 상태=st, LootTable=k))
S(531, 49, 2767, 'chiseled_stone_bricks', '보물 자리 벽'); S(530, 49, 2767, 'mossy_stone_bricks', '보물 자리 벽'); S(532, 49, 2767, 'mossy_stone_bricks', '보물 자리 벽')
# 지름길: 서고 북벽(x530–531) → 북쪽 복도(z2739–2751) → 동쪽(z2739–2740, x532–542) → 사다리(543, 48–56, 2740) → 들머리 바닥 철 다락문(543,57,2740)
room(530, 531, 2739, 2751, 47, 3, 'B', '지름길', FLOOR_B)
room(532, 542, 2739, 2740, 47, 3, 'B', '지름길', FLOOR_B)
for y in range(48, 57): S(543, y, 2740, 'ladder[facing=west,waterlogged=false]', '지름길 사다리')
shell(542, 544, 47, 57, 2739, 2741, 'B', '사다리 굴 벽')
for y in (48, 49, 50): S(542, y, 2740, 'cave_air', '지름길')
S(542, 56, 2740, 'lever[face=ceiling,facing=west,powered=false]', '다락문 레버(밑에서만 닿음)')
S(543, 57, 2740, 'iron_trapdoor[facing=west,half=bottom,open=false,powered=false,waterlogged=false]', '들머리 바닥 철 다락문')
for (x, z) in ((530, 2745), (536, 2739)): S(x, 50, z, LANT, '지름길 등')
STEPS += [('지름길 복도', 531, 48, 2745), ('지름길 사다리 밑', 542, 48, 2740)]
SIGNS.append(dict(x=529, y=50, z=2752, 상태='spruce_wall_sign[facing=south,waterlogged=false]', 글=['나가는 길', '사다리 위 레버로', '다락문을 연다', '']))

# =============================== 빛 채우기(1호와 같은 방식) ===============================
LIGHT = {'lantern': 15, 'sea_lantern': 15, 'shroomlight': 15, 'glowstone': 15, 'torch': 14, 'wall_torch': 14}
PASS = ('air', 'cave_air', 'water', 'ladder', 'candle', 'lantern', 'lever', 'redstone_wire', 'repeater', 'comparator', 'redstone_torch', 'redstone_wall_torch',
        'iron_door', 'iron_trapdoor', 'chest', 'hanging_roots', 'vine', 'moss_carpet', 'iron_chain', 'spruce_wall_sign', 'light_weighted_pressure_plate', 'lectern',
        'flowering_azalea', 'azalea', 'mangrove_roots', 'composter', 'short_grass', 'fern', 'tall_grass')
BX = (515, 585); BY = (40, 80); BZ = (2715, 2772)


def after(x, y, z):
    s = D.get((x, y, z)); return (s if s else cur(x, y, z)).replace('minecraft:', '')


def nm(s): return s.split('[')[0]


def emit(s):
    n = nm(s)
    if n == 'candle' and 'lit=true' in s: return 3 * int(s.split('candles=')[1][0])
    if n in ('redstone_torch', 'redstone_wall_torch'): return 7 if 'lit=true' in s else 0
    return LIGHT.get(n, 0)


def light_map():
    nx, ny, nz = BX[1] - BX[0], BY[1] - BY[0], BZ[1] - BZ[0]
    Lm = np.zeros((nx, ny, nz), np.int8); tr = np.zeros((nx, ny, nz), bool); src = []
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                s = after(BX[0] + i, BY[0] + j, BZ[0] + k); n = nm(s)
                tr[i, j, k] = n in PASS or n.endswith(('_slab', '_stairs', '_wall', '_carpet'))
                e = emit(s)
                if e: Lm[i, j, k] = e; src.append((i, j, k))
    q = collections.deque(src)
    while q:
        i, j, k = q.popleft(); v = Lm[i, j, k] - 1
        if v <= 0: continue
        for (a, b, c) in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            p, r, t = i + a, j + b, k + c
            if 0 <= p < nx and 0 <= r < ny and 0 <= t < nz and tr[p, r, t] and Lm[p, r, t] < v: Lm[p, r, t] = v; q.append((p, r, t))
    return Lm, tr


AIRS = ('air', 'cave_air')


def dark_spots(Lm, tr):
    """몹이 설 수 있는 칸(빈칸 2칸 + 밑이 꽉 찬 블록)·물 칸 중 빛 0. 땅 밑(지면-1 아래)만."""
    out = []
    for i in range(Lm.shape[0]):
        for k in range(Lm.shape[2]):
            x, z = BX[0] + i, BZ[0] + k
            g = G(x, z)
            for j in range(1, Lm.shape[1] - 1):
                y = BY[0] + j
                if y >= g - 1: continue
                if not any(p in D for p in ((x, y, z), (x, y + 1, z), (x, y - 1, z))): continue     # 바뀌는 곳 둘레만
                a, b = nm(after(x, y, z)), nm(after(x, y + 1, z))
                if (a in AIRS and b in AIRS and not tr[i, j - 1, k]) or a == 'water':
                    if Lm[i, j, k] == 0: out.append((x, y, z))
    return out


MECH = ('횃불', '줄', '비교기', '중계기', '받침', '문', '퇴비통', 'XA', 'O(', '입력', '표시', '단서', '저울', '레버', '다락문', '②덩굴(', '기둥', '턱', '사다리')
Lm, tr = light_map(); dk = dark_spots(Lm, tr); added = 0; first_dark = list(dk)
for _ in range(8):
    if not dk: break
    left = list(dk)
    while left:
        x, y, z = left[0]; yy = y
        while nm(after(x, yy + 1, z)) in AIRS + ('water',) and yy < y + 25: yy += 1
        top = (x, yy + 1, z); mech = any(t in WHY.get(top, '') for t in MECH) or nm(after(*top)) not in NATURAL | {'mossy_cobblestone', 'cobblestone', 'mossy_stone_bricks', 'stone_bricks', 'cracked_stone_bricks', 'rooted_dirt'}
        if nm(after(x, y, z)) == 'water' or nm(after(x, y - 1, z)) in ('water',):
            mech = mech                                                    # 물 칸은 천장에서
        if nm(after(x, y, z)) == 'water' and nm(after(x, y - 1, z)) in NATURAL | {'mossy_cobblestone', 'gravel'}: S(x, y - 1, z, 'sea_lantern', '빛 채움 못 바닥 바다 등불')
        elif yy - y >= 2 and not mech: S(x, yy, z, LANT, '빛 채움 등(천장에 걸림)')
        elif not mech: S(*top, 'shroomlight', '빛 채움 천장 버섯불(낮은 곳이라 천장에 박음)')
        elif nm(after(x, y, z)) in AIRS and nm(after(x, y - 1, z)) not in ('water', 'light_weighted_pressure_plate') and not tr[x - BX[0], y - 1 - BY[0], z - BZ[0]]:
            S(x, y, z, 'candle[candles=3,lit=true,waterlogged=false]', '빛 채움 촛불')
        else: NOTES.append(f'빛 채움 자리 못 찾음 {(x, y, z)} 위={top} {after(*top)} {WHY.get(top, "")} yy={yy}')
        added += 1; left = [p for p in left if abs(p[0] - x) + abs(p[1] - y) + abs(p[2] - z) > 5]
    Lm, tr = light_map(); dk = dark_spots(Lm, tr)
for (x, y, z), s in list(D.items()):                                         # 깎은 땅 위 풀은 함께 걷음(뜸 방지)
    if nm(s) in AIRS and y == G(x, z) and curn(x, y + 1, z) in SOFTTOP and (x, y + 1, z) not in D: S(x, y + 1, z, 'air', '깎은 땅 위 풀 걷음')
NOTES.append(f'빛 채움 전 빛 0 칸 {len(first_dark)}(예: {first_dark[:6]}), 더한 등·촛불 {added}개, 남은 빛 0 칸 {len(dk)}')

# =============================== 검사 ===============================
chk = {}
def jcheck(s):
    e = jarchk.check(s)
    if e and '_wall[' in s and '=none' in s:                                  # 담 east/west/north/south=none 은 그림에 안 나올 뿐 있는 값 → none 을 low 로 바꿔 다시 확인
        e = jarchk.check(s.replace('=none', '=low'))
    if e and s.startswith('composter[level=0'): e = None                      # 퇴비통 level 0 은 빈 통(그림 파일에 안 나올 뿐)
    return e
bad = [(k, s, jcheck(s)) for k, s in D.items() if jcheck(s)]
chk['jar 확인 안 된 상태'] = [dict(칸=k, 상태=s, 이유=e) for k, s, e in bad][:50]
chk['자작'] = sum('birch' in s for s in D.values())
inkeep = [k for k in D if KEEP[0] <= k[0] <= KEEP[2] and KEEP[1] <= k[2] <= KEEP[3] and KEEP[4] <= k[1] <= KEEP[5]]
chk['사당 상자 ±6(3차원) 안 바뀐 칸'] = len(inkeep)
undercol = [k for k in D if KEEP[0] <= k[0] <= KEEP[2] and KEEP[1] <= k[2] <= KEEP[3]]
chk['사당 ±6 기둥 밑(땅속) 바뀐 칸·가장 높은 Y'] = (len(undercol), max((k[1] for k in undercol), default=None), min((G(k[0], k[2]) for k in undercol), default=None))
chk['엘프 폭포(1271–1350, 2791–2854) 안'] = sum(1271 <= k[0] <= 1350 and 2791 <= k[2] <= 2854 for k in D)
leak = []
for (x, y, z), s in D.items():
    if nm(s) == 'water' or 'waterlogged=true' in s:
        for (dx, dy, dz) in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
            n2 = nm(after(x + dx, y + dy, z + dz)); s2 = after(x + dx, y + dy, z + dz)
            if n2 in AIRS or (n2 in PASS and n2 != 'water' and 'waterlogged=true' not in s2 and n2 not in ('mangrove_roots',)): leak.append(((x, y, z), (x + dx, y + dy, z + dz), n2))
chk['물 샘 수'] = len(leak); chk['물 샘 의심'] = leak[:20]
cc = collections.Counter(curn(*k) for k in D); chk['바뀌는 칸의 지금 블록'] = cc.most_common(30)
odd = [(k, cur(*k)) for k in D if curn(*k) not in NATURAL | set(AIRS) | SOFTTOP]
chk['자연 돌·흙·빈칸·풀 아닌 것을 바꾸는 칸'] = [dict(칸=k, 지금=c, 무엇=WHY.get(k, '')) for k, c in odd][:40]; chk['그 수'] = len(odd)
# 겉 땅: 지면(G) 이상 또는 G-1 칸 중 바뀌는 칸 → 입구 둘레(x536–544, z2718–2726) 밖은 0 이어야
surf = [k for k in D if k[1] >= G(k[0], k[2]) - 1 and not (ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3])]
chk['입구 둘레 밖 겉 땅 바뀜'] = surf[:20]; chk['입구 둘레 밖 겉 땅 바뀜 수'] = len(surf)
# 덮개 두께(땅 윗면까지): 입구 둘레 밖 바뀌는 칸 중 지면과 가장 가까운 것
thin = sorted(((G(k[0], k[2]) - k[1], k) for k in D if not (ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3])))[:5]
chk['가장 얇은 덮개(지면-칸, 칸)'] = thin
# 지면 위 풀·나무가 바뀌는 칸 바로 위에 남아 뜨는 것
float_top = []
for (x, y, z), s in D.items():
    if nm(s) in AIRS and y == G(x, z):
        up = curn(x, y + 1, z)
        if up not in AIRS and (x, y + 1, z) not in D: float_top.append(((x, y + 1, z), up))
chk['깎은 땅 위에 남는 풀·나무(뜸)'] = float_top
# 붙어야 하는 블록(받침 확인)
for sg in SIGNS: S(sg['x'], sg['y'], sg['z'], sg['상태'], '표지')
NEEDDOWN = ('candle', 'composter', 'redstone_wire', 'repeater', 'comparator', 'redstone_torch', 'light_weighted_pressure_plate', 'flowering_azalea', 'azalea', 'moss_carpet', 'chest', 'lectern', 'iron_door', 'mossy_cobblestone_wall')
sup = []
SOLIDX = AIRS + ('water', 'vine', 'hanging_roots', 'lantern', 'iron_chain', 'ladder', 'candle', 'moss_carpet', 'redstone_wire', 'lever', 'spruce_wall_sign', 'redstone_wall_torch', 'redstone_torch')
def solid(p): n = nm(after(*p)); return n not in SOLIDX and n not in ('light_weighted_pressure_plate', 'iron_door')
for (x, y, z), s in D.items():
    n = nm(s)
    if n == 'iron_door' and 'half=upper' in s: continue
    if n in NEEDDOWN and not solid((x, y - 1, z)): sup.append(((x, y, z), n, '밑'))
    if n in ('hanging_roots',) and not solid((x, y + 1, z)): sup.append(((x, y, z), n, '위'))
    if n == 'lantern' and 'hanging=true' in s and nm(after(x, y + 1, z)) not in ('iron_chain',) and not solid((x, y + 1, z)): sup.append(((x, y, z), n, '위'))
    if n == 'iron_chain' and not (solid((x, y + 1, z)) or nm(after(x, y + 1, z)) == 'iron_chain'): sup.append(((x, y, z), n, '위'))
    if n in ('ladder', 'spruce_wall_sign', 'redstone_wall_torch'):
        f = s.split('facing=')[1].split(',')[0].split(']')[0]
        bx, bz = {'east': (-1, 0), 'west': (1, 0), 'south': (0, -1), 'north': (0, 1)}[f]
        if not solid((x + bx, y, z + bz)): sup.append(((x, y, z), n, '벽'))
    if n == 'vine' and not solid((x + 1, y, z)): sup.append(((x, y, z), n, '벽'))
    if n == 'lever' and not solid((x, y + 1, z)): sup.append(((x, y, z), n, '천장'))
chk['받침 없는 블록'] = sup
# 서는 자리: 밑 단단, 머리 2칸 빔
st_bad = []
for (nm_, x, y, z) in STEPS:
    a, b, c = after(x, y - 1, z), after(x, y, z), after(x, y + 1, z)
    if not (solid((x, y - 1, z)) or 'stairs' in a) or nm(b) not in AIRS + ('moss_carpet',) or nm(c) not in AIRS: st_bad.append((nm_, (x, y, z), a, b, c))
chk['서는 자리 문제'] = st_bad
chk['빛 0 남은 칸'] = dk[:20]
chk['메모'] = NOTES

fixes = []
for (x, y, z), s in sorted(D.items()):
    c = cur(x, y, z)
    if c.replace('minecraft:', '') == s: continue
    fixes.append(dict(x=x, y=y, z=z, 전=c, 후='minecraft:' + s, 무엇=WHY.get((x, y, z), '')))
json.dump(dict(칸=fixes, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS), open(os.path.join(HERE, '던전6_칸.json'), 'w', encoding='utf8'), ensure_ascii=False)
json.dump(chk, open(os.path.join(HERE, '던전6_검사.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)

# =============================== 붙임 함수 ===============================
SHARD = ('{id:"minecraft:echo_shard",count:1,components:{"minecraft:item_name":"뿌리 서고의 조각","minecraft:lore":["여섯째 조각 · 엘프 서쪽 숲","일곱 조각을 영묘 밑 제단에"],'
         '"minecraft:rarity":"epic","minecraft:enchantment_glint_override":true,"minecraft:max_stack_size":1,"minecraft:custom_data":{bt_shard:6b,bt_dungeon:"뿌리 서고"}}}')


def item(i, iid, n, name):
    if iid == 'SHARD': return SHARD.replace('{id', f'{{Slot:{i}b,id', 1)
    comp = f',components:{{"minecraft:item_name":"{name}","minecraft:max_stack_size":1}}' if name else ''
    return f'{{Slot:{i}b,id:"{iid}",count:{n}{comp}}}'


L_ = ['# 16-0 던전6 뿌리 서고 붙임: 칸 쓰기 뒤 던전 안(예: /tp 540 58 2738)에서 한 번 실행. 블록 엔티티(비교기·상자·독서대·표지)를 다시 놓아 만들고, 장치 처음 상태를 맞춘다.']
for k, s in sorted(D.items()):
    if nm(s) in ('comparator', 'lectern'):
        L_ += [f'setblock {k[0]} {k[1]} {k[2]} minecraft:air', f'setblock {k[0]} {k[1]} {k[2]} minecraft:{s}']
for c in CHESTS:
    L_.append(f"setblock {c['x']} {c['y']} {c['z']} minecraft:air")
    if 'LootTable' in c: L_.append(f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{LootTable:\"{c['LootTable']}\"}}")
    else: L_.append(f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{Items:[" + ','.join(item(i, *it) for i, it in enumerate(c['Items'])) + ']}')
for sg in SIGNS:
    msgs = ','.join('"' + t + '"' for t in sg['글'])
    L_ += [f"setblock {sg['x']} {sg['y']} {sg['z']} minecraft:air", f"setblock {sg['x']} {sg['y']} {sg['z']} minecraft:{sg['상태']}{{front_text:{{messages:[{msgs}]}},is_waxed:1b}}"]
L_.append('# 장치 처음 상태 맞추기(반전 횃불을 다시 놓아 줄을 갱신 → 문 옆 횃불 꺼짐 = 문 닫힘)')
for (x, y, z, s) in KICK:
    L_ += [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:{s}']
open(os.path.join(HERE, '던전6_붙임.mcfunction'), 'w', encoding='utf8').write('\n'.join(L_) + '\n')
print('칸', len(fixes), '상자', len(CHESTS), '표지', len(SIGNS))
print(json.dumps({k: (v if not isinstance(v, list) or len(v) < 8 else f'{len(v)}개: ' + str(v[:4])) for k, v in chk.items()}, ensure_ascii=False, default=str)[:4000])
