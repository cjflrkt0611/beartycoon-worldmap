"""22-0 겨울잠 설원 설산 산장 다섯 채(12/21 사용자 "겨울잠 설원의 설산에도 오두막을 지어주고, 어울리는 건축물들을 지어줘. 총 다해서 5가지 정도").

모두 가문비 통나무·조약돌 기초·짙은 참나무 지붕(눈과 대비), 지붕 위 눈.
1 설산 오두막    : 11×9 통나무집, 가파른 지붕(눈이 미끄러지는 경사 3), 다락, 돌 굴뚝, 앞 처마 마루, 곰 가죽 깔개.
2 장작 헛간      : 한쪽 지붕 헛간, 쌓은 장작, 도끼 받침, 썰매(상자 실음), 건초.
3 사냥꾼 훈제막  : 돌 아랫벽 훈제막(훈연기·모닥불 연기), 가죽 말리는 틀 둘, 고기 거는 걸이.
4 봉우리 돌탑    : 산꼭대기 돌무더기 탑(등불), 반원 바람막이 돌담·의자, 부르는 종.
5 곰 겨울잠 굴   : 바위 둔덕 속 굴(통나무 문틀), 짚·양털 둥지, 벌집, 곰 얼굴 토템.
원점 = 앞(남쪽) 가운데 땅 위, 땅 y=-1. 비탈에 놓을 때 기초·둔덕 밑은 설치 스크립트가 땅까지 채운다.
"""
import math
from kit2 import Build, st, stairs, slab, log, name_of, door, M
import lobby8 as L8
import island_houses as IH
import schemlib as _sl
_sl.COL.update({'spruce_log': (60, 42, 26), 'stripped_spruce_log': (115, 89, 52), 'spruce_planks': (114, 84, 48),
                'spruce_stairs': (114, 84, 48), 'spruce_slab': (114, 84, 48), 'spruce_fence': (100, 74, 42), 'spruce_trapdoor': (100, 74, 42),
                'snow': (240, 246, 248), 'snow_block': (240, 246, 248), 'packed_ice': (150, 180, 230), 'bee_nest': (200, 160, 60),
                'brown_terracotta': (77, 51, 36), 'bell': (220, 180, 60), 'smoker': (90, 80, 70), 'andesite': (136, 136, 136),
                'brown_carpet': (114, 72, 40), 'white_carpet': (234, 236, 236), 'bone_block': (226, 222, 200)})

P = dict(log='spruce_log', post='stripped_spruce_log', plank='spruce_planks', wood='spruce', roof='dark_oak', stilt='cobblestone')
ROCK = {'stone': 5, 'andesite': 3, 'cobblestone': 2, 'tuff': 1}
BASE = {'cobblestone': 4, 'mossy_cobblestone': 1, 'stone': 2, 'andesite': 1}
SNOW = 'snow[layers=1]'


def snow_top(b, chance=0.8, skip=()):
    """윗면이 막힌 블록 위에 눈 한 겹(계단·반블록 위 제외)."""
    tops = {}
    for (x, y, z) in b.b:
        if y > tops.get((x, z), -99):
            tops[(x, z)] = y
    for (x, z), y in tops.items():
        s = b.b[(x, y, z)]; nm = name_of(s)
        if (x, z) in skip or b.rng.random() > chance:
            continue
        if any(t in nm for t in ('stairs', 'slab', 'wall', 'pane', 'fence', 'lantern', 'campfire', 'bell', 'chain', 'torch', 'snow', 'carpet', 'trapdoor', 'rod', 'door', 'bed', 'chest', 'lectern', 'composter', 'skull')):
            if 'slab' in nm and 'top' not in s and b.rng.random() < 0.0:
                pass
            continue
        b.set(x, y + 1, z, SNOW)


PAD = True     # 설치 때(22-0 배치.py)는 False: 미리보기 바닥판을 세계에 찍지 않음


def pad(b, x0, z0, x1, z1, mat='snow_block', depth=2):
    if not PAD:
        return
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, -1, z) not in b.b:
                b.set(x, -1, z, mat)
                for d in range(2, depth + 1):
                    b.set(x, -d, z, 'dirt' if mat != 'stone' else 'stone')


def stone_base(b, x0, z0, x1, z1, y_top, rng_mat=BASE):
    """y=-1 부터 y_top 까지 돌 기초(둘레 + 속)."""
    m = M(b, rng_mat)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(-2, y_top + 1):
                b.set(x, y, z, m())


def bear_rug(b, cx, y, cz):
    """곰 가죽 깔개(갈색 양탄자 + 머리 흰 양탄자 점 없음, 다리 4)."""
    for dx in range(-1, 2):
        for dz in range(-2, 2):
            b.set(cx + dx, y, cz + dz, 'brown_carpet')
    for dx, dz in ((-2, -2), (2, -2), (-2, 1), (2, 1)):
        b.set(cx + dx, y, cz + dz, 'brown_carpet')
    b.set(cx, y, cz - 3, 'brown_carpet')


# ---------------- 1 설산 오두막 ----------------
def lodge(seed=2201):
    b = Build('설원 1. 설산 오두막', seed)
    R = 1                                               # 바닥 윗면(조약돌 기초 위 1칸)
    x0, z0, x1, z1 = 0, 0, 12, 9
    pad(b, -6, -6, 20, 18)
    stone_base(b, x0, z0, x1, z1, R - 2)
    top = IH.cabin(b, x0, z0, x1, z1, R, 5, P, (6, z1, "south"), roof_axis="x", pitch=2)
    # 다락 바닥 + 사다리(안 서쪽 벽)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.set(x, R + 5, z, 'spruce_planks')
    for y in range(R, R + 6):                           # 사다리는 다락 바닥 구멍 칸까지(올라서 바로 다락에 설 수 있게)
        b.set(x0 + 1, y, z0 + 4, st('ladder', facing='east', waterlogged=False))
    # 돌 굴뚝(동쪽 박공 바깥, 벽난로 안쪽)
    cx, cz = x1 + 1, (z0 + z1) // 2
    ytop = max(y for (x, y, z) in b.b if x == x1 and z == cz) + 2
    for y in range(-1, ytop):
        for dz in (-1, 0, 1):
            b.set(cx, y, cz + dz, M(b, {'cobblestone': 3, 'stone_bricks': 2, 'mossy_cobblestone': 1})())
        if y >= R + 3:
            for dz in (-1, 1):
                b.b.pop((cx, y, cz + dz), None)
    for y in range(-1, ytop):
        b.set(cx + 1, y, cz, M(b, {'cobblestone': 3, 'stone_bricks': 2})()) if y < R + 3 else None
    b.set(cx, ytop, cz, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    # 벽난로(안): 동쪽 벽을 뚫고 화로
    b.set(x1, R, cz, st('campfire', facing='west', lit=True, signal_fire=False, waterlogged=False))
    b.set(x1, R + 1, cz, 'cobblestone'); b.set(x1, R, cz - 1, 'cobblestone'); b.set(x1, R, cz + 1, 'cobblestone')
    for dz in (-1, 0, 1):
        b.set(x1 - 1, R - 1, cz + dz, 'stone_bricks')
    # 앞 처마 마루(3칸) + 한쪽 지붕 + 난간 + 계단
    for x in range(x0 - 1, x1 + 2):
        for z in range(z1 + 1, z1 + 4):
            b.set(x, R - 1, z, 'spruce_planks' if (x + z) % 5 else st('stripped_spruce_log', axis='x'))
            for y in range(-2, R - 1):
                if x in (x0 - 1, x1 + 1) or z == z1 + 3:
                    b.set(x, y, z, M(b, BASE)())
    for x in (x0 - 1, x0 + 3, x1 - 3, x1 + 1):
        for y in range(R, R + 3):
            b.set(x, y, z1 + 3, st('stripped_spruce_log', axis='y'))
    for x in range(x0 - 2, x1 + 3):
        b.set(x, R + 3, z1 + 4, stairs('dark_oak', 'north'))
        b.set(x, R + 3, z1 + 3, 'dark_oak_planks')
        for z in range(z1 + 1, z1 + 3):
            b.set(x, R + 4, z, stairs('dark_oak', 'north') if z == z1 + 2 else 'dark_oak_planks')
    for x in range(x0 - 1, x1 + 2):
        if abs(x - 6) > 1 and x not in (x0 - 1, x0 + 3, x1 - 3, x1 + 1):
            b.set(x, R, z1 + 3, 'spruce_fence')
    for z in range(z1 + 1, z1 + 3):
        for x in (x0 - 1, x1 + 1):
            b.set(x, R, z, 'spruce_fence')
    for dx in (-1, 0, 1):
        b.set(6 + dx, R - 1, z1 + 4, stairs('spruce', 'north'))
        b.set(6 + dx, R - 2, z1 + 5, stairs('spruce', 'north')) if R >= 2 else None
    b.set(2, R, z1 + 2, stairs('spruce', 'north')); b.set(3, R, z1 + 2, stairs('spruce', 'north'))     # 마루 의자
    b.set(x1 - 2, R, z1 + 1, 'barrel[facing=up,open=false]'); b.set(x1 - 1, R, z1 + 1, st('spruce_log', axis='y'))
    for x in (x0 + 3, x1 - 3):
        b.set(x, R + 2, z1 + 2, st('lantern', hanging=True, waterlogged=False)) if False else None
    b.set(4, R + 2, z1 + 2, st('lantern', hanging=True, waterlogged=False)); b.set(4, R + 3, z1 + 2, 'iron_chain[axis=y,waterlogged=false]')
    b.set(8, R + 2, z1 + 2, st('lantern', hanging=True, waterlogged=False)); b.set(8, R + 3, z1 + 2, 'iron_chain[axis=y,waterlogged=false]')
    # 안 살림
    b.set(x0 + 2, R, z0 + 1, st('red_bed', facing='north', occupied=False, part='head'))
    b.set(x0 + 2, R, z0 + 2, st('red_bed', facing='north', occupied=False, part='foot'))
    b.set(x0 + 3, R, z0 + 1, st('red_bed', facing='north', occupied=False, part='head'))
    b.set(x0 + 3, R, z0 + 2, st('red_bed', facing='north', occupied=False, part='foot'))
    b.set(x0 + 4, R, z0 + 1, 'chest[facing=south,type=single,waterlogged=false]')
    b.set(x0 + 5, R, z0 + 1, 'barrel[facing=south,open=false]')
    b.set(x0 + 7, R, z0 + 1, 'crafting_table'); b.set(x0 + 8, R, z0 + 1, st('smoker', facing='south', lit=False))
    b.set(x0 + 9, R, z0 + 1, st('furnace', facing='south', lit=False)); b.set(x0 + 10, R, z0 + 1, 'barrel[facing=up,open=false]')
    for x in (x0 + 5, x0 + 6):                          # 탁자 + 의자
        b.set(x, R, z0 + 5, 'spruce_fence'); b.set(x, R + 1, z0 + 5, 'spruce_pressure_plate[powered=false]')
    b.set(x0 + 4, R, z0 + 5, stairs('spruce', 'east')); b.set(x0 + 7, R, z0 + 5, stairs('spruce', 'west'))
    bear_rug(b, x1 - 3, R, z0 + 6)
    b.set(x0 + 1, R, z1 - 1, 'bookshelf'); b.set(x0 + 1, R + 1, z1 - 1, 'bookshelf')
    b.set(x0 + 1, R, z1 - 2, 'lectern[facing=east,has_book=false,powered=false]')
    # 다락: 건초·양털 잠자리, 통
    for x in range(x0 + 4, x0 + 7):                     # 다락 짐은 지붕이 높은 가운데 줄(처마 밑은 머리가 닿음)
        b.set(x, R + 6, z0 + 5, 'white_carpet' if x != x0 + 6 else 'hay_block')
    b.set(x1 - 2, R + 6, z0 + 5, 'barrel[facing=up,open=false]'); b.set(x1 - 3, R + 6, z0 + 5, 'chest[facing=north,type=single,waterlogged=false]')
    # 창 아래 바깥 장작(옆벽)
    for z in range(z0 + 1, z0 + 6):
        for y in range(R - 1, R + 1):
            b.set(x0 - 2, y, z, st('spruce_log', axis='z') if (z + y) % 3 else st('oak_log', axis='z'))
    snow_top(b, 0.85)
    return IH.finish(b)


# ---------------- 2 장작 헛간 ----------------
def woodshed(seed=2202):
    b = Build('설원 2. 장작 헛간', seed)
    pad(b, -4, -4, 16, 12)
    x0, z0, x1, z1 = 0, 0, 11, 5
    for x in range(x0, x1 + 1):                         # 바닥 판자 (땅 위)
        for z in range(z0, z1 + 1):
            b.set(x, -1, z, 'spruce_planks' if (x + 2 * z) % 6 else 'stripped_spruce_log[axis=x]')
    for x in (x0, 4, 7, x1):                            # 기둥: 뒤 5칸, 앞 4칸
        for y in range(0, 5):
            b.set(x, y, z0, st('spruce_log', axis='y'))
        for y in range(0, 4):
            b.set(x, y, z1, st('spruce_log', axis='y'))
    for x in range(x0, x1 + 1):                         # 뒷벽 판자
        for y in range(0, 4):
            if (x, y, z0) not in b.b:
                b.set(x, y, z0, 'spruce_planks')
    for z in range(z0 + 1, z1):                         # 옆벽 아래 반
        for x in (x0, x1):
            for y in range(0, 2):
                b.set(x, y, z, 'spruce_planks')
            b.set(x, 2, z, 'spruce_fence')
    for x in range(x0 - 1, x1 + 2):                     # 한쪽 지붕(뒤 높고 앞 낮음)
        for z in range(z0 - 1, z1 + 2):
            y = 5 - (z - z0) // 2 + (0 if z <= z1 else 0)
            yy = 5 + (-(z - (z0 - 1)) * 0.5)
            yh = 5 - (z - (z0 - 1)) // 2
            if (z - (z0 - 1)) % 2 == 0:
                b.set(x, yh, z, slab('dark_oak', 'bottom'))
            else:
                b.set(x, yh, z, slab('dark_oak', 'top'))
    # 쌓은 장작(뒷벽 따라 4층, 끝면 보이게)
    for x in range(x0 + 1, x1):
        if x in (4, 7):
            continue
        for z in (z0 + 1, z0 + 2):
            for y in range(0, 3 + (x % 2)):
                b.set(x, y, z, st('spruce_log' if (x + y + z) % 4 else 'oak_log', axis='z'))
    # 도끼 받침·톱질 받침
    b.set(5, 0, z1 + 2, st('stripped_spruce_log', axis='y'))
    b.set(6, 0, z1 + 2, st('spruce_log', axis='x')); b.set(6, 1, z1 + 2, 'spruce_slab[type=bottom,waterlogged=false]')
    b.set(4, 0, z1 + 3, st('oak_log', axis='x')); b.set(3, 0, z1 + 3, st('oak_log', axis='x'))
    # 썰매(동쪽 옆): 미끄럼 날 + 짐칸 + 상자
    sx, sz = x1 + 3, 1
    for z in range(sz, sz + 5):
        for x in (sx, sx + 2):
            b.set(x, -1 + 1, z, st('spruce_trapdoor', facing='north', half='bottom', open=False, powered=False, waterlogged=False))
        b.set(sx + 1, 0, z, slab('spruce', 'top'))
    for x in (sx, sx + 2):
        b.set(x, 0, sz - 1, stairs('spruce', 'south', half='top'))
    b.set(sx + 1, 1, sz + 1, 'chest[facing=south,type=single,waterlogged=false]')
    b.set(sx + 1, 1, sz + 3, 'barrel[facing=up,open=false]')
    b.set(sx, 1, sz + 4, 'spruce_fence'); b.set(sx + 2, 1, sz + 4, 'spruce_fence')
    for x in range(sx - 1, sx + 4):
        for z in range(sz - 2, sz + 6):
            if (x, -1, z) not in b.b:
                b.set(x, -1, z, 'snow_block')
    b.set(x1 - 1, 0, z1, 'hay_block'); b.set(x1 - 1, 1, z1 - 1, 'hay_block') if False else None
    b.set(2, 2, 3, st('lantern', hanging=True, waterlogged=False))     # 지붕 반블록 밑에 바로 매닮(22-0 검토 F)
    snow_top(b, 0.85)
    return IH.finish(b)


# ---------------- 3 사냥꾼 훈제막 ----------------
def smokehouse(seed=2203):
    b = Build('설원 3. 사냥꾼 훈제막', seed)
    pad(b, -4, -4, 20, 12)
    x0, z0, x1, z1 = 0, 0, 6, 6
    stone_base(b, x0, z0, x1, z1, -1)
    for y in range(0, 5):                               # 아래 2칸 돌, 위 통나무
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    if y < 2:
                        b.set(x, y, z, M(b, {'cobblestone': 3, 'mossy_cobblestone': 1, 'stone': 1})())
                    elif x in (x0, x1) and z in (z0, z1):
                        b.set(x, y, z, st('stripped_spruce_log', axis='y'))
                    else:
                        b.set(x, y, z, st('spruce_log', axis='x' if z in (z0, z1) else 'z'))
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.set(x, -1, z, 'packed_mud' if (x + z) % 2 else 'cobblestone')
    door(b, 3, 0, z1, 'south', 'spruce')
    S = {}
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            S[(x, z)] = 2 * 5 - 1 + min(z - (z0 - 1), (z1 + 1) - z) * 2
    top = L8.place_roof(b, S, 'dark_oak')
    for (x, z), yt in top.items():
        if x in (x0, x1) and z0 <= z <= z1:
            for y in range(5, yt):
                if (x, y, z) not in b.b or name_of(b.b[(x, y, z)]).endswith('_slab'):
                    b.set(x, y, z, 'spruce_planks')
    # 안: 훈연기·모닥불(연기가 지붕 구멍으로), 고기 걸이(쇠사슬)
    b.set(3, -1, 3, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'.replace('campfire', 'campfire'))
    b.set(3, -1, 3, 'cobblestone'); b.set(3, 0, 3, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    b.set(1, 0, 1, st('smoker', facing='east', lit=True)); b.set(5, 0, 1, st('smoker', facing='west', lit=True))
    b.set(1, 0, 5, 'barrel[facing=up,open=false]'); b.set(5, 0, 5, 'barrel[facing=up,open=false]')
    for x in (2, 4):                                    # 고기 걸이 쇠사슬: 지붕 밑면까지 잇고 끝에 고기(갈색 테라코타 대신 말린 다시마 덩이)
        y = 2
        while (x, y, 3) not in b.b and y < 20:
            b.set(x, y, 3, 'iron_chain[axis=y,waterlogged=false]'); y += 1
    yr = max(top.get((3, 3), 9) for _ in [0])
    for y in range(5, yr + 1):                          # 연기 구멍(꼭대기 한 칸 비움 대신 굴뚝 몸)
        pass
    cxh, czh = 3, 3
    ytop = top[(cxh, czh)]
    b.set(cxh, ytop, czh, 'cobblestone'); b.set(cxh, ytop + 1, czh, 'cobblestone')
    b.set(cxh, ytop + 2, czh, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    # 가죽 말리는 틀 둘(동쪽): 울타리 네모 + 갈색 양털 판 + 묶은 쇠사슬
    for k, fx in enumerate((x1 + 4, x1 + 9)):
        for y in range(0, 5):
            b.set(fx, y, 2, 'spruce_fence'); b.set(fx + 3, y, 2, 'spruce_fence')
        for x in range(fx, fx + 4):
            b.set(x, 4, 2, st('spruce_log', axis='x'))
        for x in range(fx + 1, fx + 3):
            for y in range(1, 4):
                b.set(x, y, 2, 'brown_wool' if (k + x + y) % 5 else 'white_wool')
        b.set(fx + 1, 0, 2, 'air') if False else None
    # 고기 거는 걸이(앞): 기둥 둘 + 가로대 + 쇠사슬 끝 등불 대신 돌무게
    for x in (-3, 1 + 0):
        pass
    for x in (-3, 0):
        for y in range(0, 4):
            b.set(x - 2, y, z1 + 3, st('spruce_log', axis='y')) if x == -3 else b.set(x - 1 + 0, y, z1 + 3, st('spruce_log', axis='y'))
    for x in range(-5, 0):
        b.set(x, 4, z1 + 3, st('spruce_log', axis='x'))
    for x in (-4, -3, -2):
        b.set(x, 3, z1 + 3, 'iron_chain[axis=y,waterlogged=false]')
        b.set(x, 2, z1 + 3, 'brown_terracotta' if x != -3 else 'dried_kelp_block')
    b.set(-1, 0, z1 + 1, 'barrel[facing=up,open=false]'); b.set(-2, 0, z1 + 1, 'composter[level=0]')
    snow_top(b, 0.85, skip={(3, 3)})
    return IH.finish(b)


# ---------------- 4 봉우리 돌탑 ----------------
def summit(seed=2204):
    b = Build('설원 4. 봉우리 돌탑', seed)
    rng = b.rng
    pad(b, -12, -16, 12, 6, 'stone', 2)
    # 돌무더기 탑(가운데 0,-6): 지름 7→1, 높이 9, 꼭대기 등불
    cx, cz = 0, -6
    for y in range(0, 9):
        r = 3.6 - y * 0.38
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                d = math.hypot(dx, dz) + rng.random() * 0.6
                if d <= r:
                    b.set(cx + dx, y, cz + dz, M(b, {'cobblestone': 4, 'andesite': 3, 'stone': 2, 'mossy_cobblestone': 1, 'tuff': 1})())
    b.set(cx, 9, cz, 'cobblestone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]')
    b.set(cx, 10, cz, st('lantern', hanging=False, waterlogged=False))
    # 반원 바람막이 돌담(북쪽을 막음) + 돌 의자
    for a in range(0, 181, 6):
        t = math.radians(180 + a)
        x, z = round(cx + 9 * math.cos(t)), round(cz + 9 * math.sin(t) * 0.8)
        h = 2 + (1 if 60 < a < 120 else 0) + (rng.random() < 0.3)
        for y in range(0, h):
            b.set(x, y, z, M(b, {'cobblestone': 3, 'stone_bricks': 2, 'andesite': 2, 'mossy_cobblestone': 1})())
        b.set(x, h, z, M(b, {'cobblestone_slab[type=bottom,waterlogged=false]': 2, 'andesite_slab[type=bottom,waterlogged=false]': 1})())
    for x in (-5, -4, 4, 5):
        b.set(x, 0, cz - 4, stairs('stone_brick', 'north'))
    # 부르는 종(나무 틀)
    bx, bz = 6, 0
    for y in range(0, 4):
        b.set(bx - 1, y, bz, st('spruce_log', axis='y')); b.set(bx + 1, y, bz, st('spruce_log', axis='y'))
    b.set(bx - 1, 4, bz, st('spruce_log', axis='x')); b.set(bx, 4, bz, st('spruce_log', axis='x')); b.set(bx + 1, 4, bz, st('spruce_log', axis='x'))
    b.set(bx, 3, bz, 'bell[attachment=ceiling,facing=north,powered=false]')
    # 길표 돌(앞으로 내려가는 쪽)
    for k, (x, z) in enumerate(((-2, 2), (1, 4), (-1, 6))):
        b.set(x, 0, z, 'cobblestone'); b.set(x, 1, z, 'cobblestone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]') if k == 0 else None
    # 둘레 바위 몇 개
    for (x, z) in ((-8, -1), (8, -10), (-10, -9)):
        for dx in range(-1, 2):
            for dz in range(-1, 1):
                b.set(x + dx, 0, z + dz, M(b, ROCK)())
        b.set(x, 1, z, M(b, ROCK)())
    snow_top(b, 0.7)
    return IH.finish(b)


# ---------------- 5 곰 겨울잠 굴 ----------------
def bear_den(seed=2205):
    b = Build('설원 5. 곰 겨울잠 굴', seed)
    rng = b.rng
    W, D, Hh = 12, 11, 9                                 # 둔덕 반지름 x, z, 높이
    cz0 = -11                                            # 둔덕 가운데 z
    pad(b, -16, -24, 16, 6)
    # 바위 둔덕(타원 반구 + 울퉁불퉁)
    for x in range(-W - 2, W + 3):
        for z in range(cz0 - D - 2, cz0 + D + 3):
            u, v = x / W, (z - cz0) / D
            r2 = u * u + v * v
            if r2 >= 1.15:
                continue
            h = Hh * math.sqrt(max(0.0, 1 - r2)) + 1.2 * math.sin(x * 0.9 + z * 0.5) + rng.random() * 0.8
            for y in range(-1, int(h)):
                b.set(x, y, z, M(b, ROCK)())
            if h > 1:
                b.set(x, int(h), z, 'snow_block' if rng.random() < 0.7 else SNOW)
    # 굴: 들머리(폭 3·높이 4) → 안 방(타원 7×6, 높이 5)
    for z in range(cz0 + D + 3, cz0 - 1, -1):
        for x in range(-1, 2):
            for y in range(0, 4 if abs(x) < 1 or z < cz0 + D else 3):
                b.b.pop((x, y, z), None)
        b.set(-1, -1, z, 'coarse_dirt'); b.set(0, -1, z, 'coarse_dirt'); b.set(1, -1, z, 'coarse_dirt')
    rx, rz, rh = 5, 4, 5
    for x in range(-rx, rx + 1):
        for z in range(cz0 - rz, cz0 + rz + 1):
            u, v = x / rx, (z - cz0) / rz
            if u * u + v * v > 1:
                continue
            for y in range(0, rh - int(2 * (u * u + v * v))):
                b.b.pop((x, y, z), None)
            b.set(x, -1, z, M(b, {'coarse_dirt': 3, 'podzol': 2, 'rooted_dirt': 1})())
    # 통나무 문틀(입구 앞): 기둥 둘 + 윗 통나무
    ez = cz0 + D
    for y in range(0, 4):
        b.set(-2, y, ez, st('spruce_log', axis='y')); b.set(2, y, ez, st('spruce_log', axis='y'))
    for x in range(-3, 4):
        b.set(x, 4, ez, st('spruce_log', axis='x'))
    for x in range(-1, 2):
        for y in range(0, 4):
            b.b.pop((x, y, ez), None)
    # 둥지: 짚·양털·이끼, 뼈 조각, 벌집(꿀)
    for x in range(-3, 4):
        for z in range(cz0 - 3, cz0 + 1):
            if abs(x) + abs(z - cz0 + 1) <= 4:
                b.set(x, 0, z, 'hay_block' if (x + z) % 3 == 0 else ('brown_carpet' if (x + z) % 3 == 1 else 'moss_carpet'))
    b.set(-4, 0, cz0 + 2, 'bone_block[axis=x]'); b.set(4, 0, cz0 + 1, st('skeleton_skull', rotation=3) if False else 'bone_block[axis=z]')
    b.set(4, 0, cz0 - 2, 'bee_nest[facing=west,honey_level=5]')
    b.set(-4, 0, cz0 - 1, 'barrel[facing=up,open=false]')
    b.set(0, 3, cz0, st('lantern', hanging=True, waterlogged=False)); b.set(0, 4, cz0, 'iron_chain[axis=y,waterlogged=false]')
    # 곰 얼굴 토템(입구 왼쪽 앞): 기둥 5 + 곰 머리 3×3×3 + 귀 + 눈 + 코
    tx, tz = -6, ez + 3
    for y in range(0, 5):
        b.set(tx, y, tz, st('stripped_spruce_log', axis='y'))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for y in (5, 6, 7):
                b.set(tx + dx, y, tz + dz, 'brown_terracotta')
    for dx in (-1, 1):
        b.set(tx + dx, 8, tz, 'brown_terracotta')                         # 귀
    b.set(tx - 1, 7, tz + 1, 'black_concrete'); b.set(tx + 1, 7, tz + 1, 'black_concrete')   # 눈
    b.set(tx, 6, tz + 2, 'packed_mud'); b.set(tx, 6, tz + 2, 'brown_terracotta')
    b.set(tx, 5, tz + 2, 'black_concrete')                                # 주둥이 끝(코)
    b.set(tx, 6, tz + 2, 'packed_mud')
    # 입구 앞 발자국(눈 위 굵은 흙 점)
    for k, (x, z) in enumerate(((0, ez + 2), (1, ez + 4), (-1, ez + 6), (0, ez + 8))):
        b.set(x, -1, z, 'coarse_dirt')
    snow_top(b, 0.6, skip={(0, cz0)})
    return IH.finish(b)


DESIGNS = [
    ('snow_lodge', '설산 오두막', lodge),
    ('snow_woodshed', '장작 헛간', woodshed),
    ('snow_smokehouse', '사냥꾼 훈제막', smokehouse),
    ('snow_summit', '봉우리 돌탑', summit),
    ('snow_bear_den', '곰 겨울잠 굴', bear_den),
]
