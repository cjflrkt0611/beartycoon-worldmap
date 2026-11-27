"""12-3 건축 시안 4채 (2026-11-27, 12-0 선택표 B3-A·B4-A). 시안만 — 게임 설계도 폴더·세계·기존 생성기는 고치지 않는다.

  az_alchemy_v2   아즈텍 약초 치료사 집(ㄱ자 + 증류 뜰 + 굴뚝)      → schem/bt_az_alchemy_시안.schem
  az_shop_obs_v2  아즈텍 흑요석 공예 가게(ㄷ자 좌판 + 차양 + 평지붕)   → schem/bt_az_shop_obsidian_시안.schem
  aka_beacon      아칼라 봉화 등대 망루(고상 통나무 탑, 높이 약 31)    → schem/bt_aka_beacon_시안.schem
  vol_stack       화산 마을 굴뚝 탑(가마 굴뚝, 높이 40)              → schem/bt_vol_stack_시안.schem

실행: python -I -X utf8 gen.py snap|schem   (snap = 규칙까지 적용한 블록을 snap/<key>.pkl, schem = .schem + 이름·속성 검사 + 왕복)
좌표: +X 동, +Z 남(앞), y=-1 땅 윗면, 원점 = 앞(남쪽) 가운데 땅 위.
아즈텍 2채는 `CLI작업장/Source/10-1_아즈텍.py` 의 부품(흙벽·초가·톱니·문)을 읽어 쓴다(그 파일은 안 고침).
자작나무 계열·글 간판·역할 깃발·오브제 없음.
"""
import sys
sys.dont_write_bytecode = True
import os, json, pickle, importlib.util, time  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import ROOT, ED  # noqa: E402
spec = importlib.util.spec_from_file_location('az101', os.path.join(ROOT, 'CLI작업장', 'Source', '10-1_아즈텍.py'))
az = importlib.util.module_from_spec(spec)
spec.loader.exec_module(az)
from kit2 import Build, st, stairs, slab, log, door, chimney  # noqa: E402
import schemlib as _sl  # noqa: E402
import island_houses as IH  # noqa: E402  (아칼라 색·재질)
import volcano2 as V2  # noqa: E402  (화산 재질 묶음)
import lobby8 as L8  # noqa: E402

SNAP = os.path.join(HERE, 'snap')
SCHEM = os.path.join(HERE, 'schem')
_sl.COL.update({'polished_basalt': (86, 86, 92), 'basalt': (76, 76, 82), 'iron_bars': (150, 150, 155), 'dark_oak_door': (66, 44, 26),
                'mangrove_door': (118, 54, 48), 'polished_blackstone_stairs': (54, 48, 56), 'polished_blackstone_slab': (54, 48, 56),
                'cobbled_deepslate_wall': (78, 78, 82), 'polished_tuff_slab': (100, 106, 98), 'stone_brick_stairs': (130, 128, 126),
                'gray_concrete_powder': (100, 102, 104), 'obsidian': (20, 18, 30), 'crying_obsidian': (40, 10, 70),
                'mud_brick_wall': (138, 104, 78), 'tuff': (106, 110, 100), 'cobbled_deepslate': (78, 78, 82),
                'cracked_stone_bricks': (120, 116, 112), 'cracked_deepslate_tiles': (66, 64, 64), 'blackstone': (44, 38, 44)})

MUD, MUDB, PLAST, WHITE, RED, JADE, HAY, JPL, PTUF, TUFB, FENCE = (az.MUD, az.MUDB, az.PLAST, az.WHITE, az.RED, az.JADE, az.HAY, az.JPL,
                                                                  az.PTUF, az.TUFB, az.FENCE)
JLOG, CAMP = az.JLOG, az.CAMP
POT = 'decorated_pot[cracked=false,facing=south,waterlogged=false]'


# ====================================================================== ② 아즈텍 약초 치료사 집(시안)
def alchemy2(seed=208):
    """ㄱ자 평면: 서쪽 살림채(초가, 용마루 남북 = 박공이 길 쪽) + 동쪽 뒤 증류실(회반죽 평지붕·옥색 톱니·흙 굴뚝 1개)
    + ㄱ자 안쪽 앞의 증류 뜰(화덕 위 솥, 약초 말리는 걸이, 약초밭, 낮은 흙담)."""
    b = Build('약초 치료사 집(시안)', seed)
    X0, X1, Z0, Z1 = -8, -2, -14, -3                                          # 살림채
    x0, x1, z0, z1 = -2, 7, -14, -8                                           # 증류실
    for (a0, c0, a1, c1) in ((X0, Z0, X1, Z1), (x0, z0, x1, z1)):
        az.floor_fill(b, a0, c0, a1, c1, -1, MUD)
        for x in range(a0, a1 + 1):
            for z in range(c0, c1 + 1):
                b.set(x, -2, z, 'dirt')
    az.mud_walls(b, x0, z0, x1, z1, 0, 4, JADE, plaster=True)
    az.mud_walls(b, X0, Z0, X1, Z1, 0, 4, JADE)
    az.clear_in(b, X0 + 1, Z0 + 1, X1 - 1, Z1 - 1, 0, 3)
    az.clear_in(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, 0, 3)
    for x in range(x0, x1 + 1):                                               # 증류실 평지붕 + 북·동·남 톱니
        for z in range(z0, z1 + 1):
            b.set(x, 4, z, PLAST)
    for x in range(0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x == x1 or z in (z0, z1):
                b.set(x, 5, z, WHITE)
                if (x + z) % 2 == 0:
                    b.set(x, 6, z, JADE)
    az.thatch(b, X0, Z0, X1, Z1, 4, 'z')                                      # 살림채 초가(박공이 남·북)
    az.put_door(b, -5, 0, Z1, 'south')                                        # 바깥 입구 1개
    for z in (-11, -10):                                                      # 두 채 사이 문 없는 통로(인방 통나무)
        b.set(-2, 0, z, None); b.set(-2, 1, z, None)
        b.set(-2, 2, z, JLOG('z'))
    # 증류실 안: 구석 화덕 + 흙 굴뚝(지붕 위로 3칸), 약 탁자, 물 솥, 항아리, 약초 걸이 들보
    chimney(b, 6, -13, 0, 7, MUDB)
    b.set(5, 0, -13, CAMP)
    b.set(4, 0, -13, 'water_cauldron[level=3]')
    for x in (0, 1, 2):
        b.set(x, 0, -13, slab('jungle', 'top'))
    b.set(0, 1, -13, 'brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]')
    b.set(2, 1, -13, 'brewing_stand[has_bottle_0=false,has_bottle_1=true,has_bottle_2=true]')
    b.set(1, 1, -13, 'flower_pot')
    b.set(6, 0, -10, POT); b.set(6, 0, -9, 'barrel[facing=up,open=false]')
    for x in range(-1, 7):
        b.set(x, 3, -11, JLOG('x'))
        if x % 2 and x not in (-1,):
            b.set(x, 2, -11, 'hanging_roots[waterlogged=false]')
    # 살림채 안
    az.bed(b, -7, 0, -13, 'north', 'white')
    b.set(-3, 0, -13, st('chest', facing='south', type='single', waterlogged=False))
    b.set(-4, 0, -13, 'barrel[facing=up,open=false]')
    for z in (-9, -8):
        b.set(-7, 0, z, slab('jungle', 'top'))
    b.set(-7, 1, -9, 'potted_fern'); b.set(-7, 1, -8, 'potted_azure_bluet')
    b.set(-7, 0, -5, 'potted_red_tulip'); b.set(-3, 0, -5, 'potted_cornflower')
    # 증류 뜰(ㄱ자 안쪽 앞): 바닥, 화덕 + 솥, 걸이, 약초밭, 낮은 담
    for x in range(-8, 9):
        for z in range(-7, 1):
            if (x, -1, z) not in b.b:
                b.set(x, -1, z, MUD)
    b.set(6, 0, -7, CAMP)
    b.set(5, 0, -7, MUDB); b.set(7, 0, -7, MUDB)
    b.set(6, 1, -7, 'water_cauldron[level=3]')                                # 불 위 솥
    b.set(5, 1, -7, slab('mud_brick', 'bottom')); b.set(7, 1, -7, slab('mud_brick', 'bottom'))
    b.set(3, 0, -7, POT); b.set(2, 0, -7, 'water_cauldron[level=2]')
    for x in (1, 4):                                                          # 약초 말리는 걸이
        for y in (0, 1):
            b.set(x, y, -3, FENCE)
    for x in range(1, 5):
        b.set(x, 2, -3, JLOG('x'))
    b.set(2, 1, -3, 'hanging_roots[waterlogged=false]'); b.set(3, 1, -3, 'hanging_roots[waterlogged=false]')
    fl = ['poppy', 'azure_bluet', 'allium', 'cornflower', 'oxeye_daisy', 'dandelion', 'allium', 'poppy', 'azure_bluet']
    i = 0
    for x in (6, 7):
        for z in (-5, -4, -3, -2):
            b.set(x, -1, z, 'grass_block[snowy=false]')
            b.set(x, 0, z, fl[i % len(fl)]); i += 1
    for z in range(-7, 1):                                                    # 동쪽·앞쪽 낮은 흙담
        b.set(8, 0, z, 'mud_brick_wall')
    for x in range(5, 8):
        b.set(x, 0, 0, 'mud_brick_wall')
    b.set(8, 1, 0, 'potted_fern')
    return az.finish(b)


# ====================================================================== ② 아즈텍 흑요석 공예 가게(시안)
def shop_obs2(seed=204):
    """ㄷ자 평면: 뒤쪽 가로로 긴 작업장(회반죽 벽·붉은 띠·평지붕, 흑요석 톱니, 가운데 한 단 높은 단) +
    앞으로 나온 양쪽 진열 칸(앞·안쪽이 트인 좌판) + 그 사이 차양 뜰. 초가 없음."""
    b = Build('흑요석 공예 가게(시안)', seed)
    for x in range(-6, 7):
        for z in range(-10, 1):
            b.set(x, -1, z, PTUF if z >= -5 and abs(x) <= 2 else MUD)
            b.set(x, -2, z, 'dirt')
    # 작업장(13×5, 벽 5칸)
    for x in range(-6, 7):
        for z in range(-10, -5):
            if not (x in (-6, 6) or z in (-10, -6)):
                continue
            corner = x in (-6, 6) and z in (-10, -6)
            for y in range(0, 5):
                b.set(x, y, z, PTUF if corner else TUFB if y == 0 else WHITE if y == 4 else RED if y == 3 else PLAST)
    az.clear_in(b, -5, -9, 5, -7, 0, 4)
    for x in range(-6, 7):
        for z in range(-10, -5):
            b.set(x, 5, z, PLAST)
    for x in range(-6, 7):                                                    # 톱니: 흰 단 + 흑요석 이
        for z in range(-10, -5):
            if x in (-6, 6) or z in (-10, -6):
                b.set(x, 6, z, WHITE)
                if (x + z) % 2 == 0:
                    b.set(x, 7, z, 'obsidian')
    for x in range(-2, 3):                                                    # 정면 가운데 한 단 높은 단(계단식 머리)
        b.set(x, 7, -6, WHITE)
    for x in (-1, 0, 1):
        b.set(x, 8, -6, WHITE if x else 'obsidian')
    az.put_door(b, 0, 0, -6, 'south')
    # 양쪽 진열 칸(4×4, 바깥 벽 + 뒤는 작업장 벽, 앞·안쪽 트임, 평지붕)
    for sx in (-1, 1):
        xo, xi = 6 * sx, 3 * sx
        for z in range(-5, -1):
            for y in range(0, 3):
                b.set(xo, y, z, PTUF if z == -2 else (TUFB if y == 0 else PLAST))
        for y in range(0, 3):
            b.set(xi, y, -2, JLOG())                                          # 안쪽 앞 기둥
        for x in range(min(xo, xi), max(xo, xi) + 1):
            for z in range(-5, -1):
                b.set(x, 3, z, PLAST)
                if x == xo or z == -2:
                    b.set(x, 4, z, WHITE)
        for z in (-5, -4, -3):                                                # 바깥 벽 쪽 진열대
            b.set(5 * sx, 0, z, slab('jungle', 'top'))
        b.set(5 * sx, 1, -5, 'obsidian'); b.set(5 * sx, 1, -4, slab('polished_blackstone')); b.set(5 * sx, 1, -3, 'crying_obsidian')
        b.set(4 * sx, 0, -2, slab('jungle', 'top')); b.set(5 * sx, 0, -2, slab('jungle', 'top'))   # 앞 좌판
        b.set(4 * sx, 1, -2, 'obsidian' if sx < 0 else slab('polished_blackstone'))
    # 가운데 차양 뜰(정글 반블록 지붕 + 울타리 기둥 + 들보)
    az.awning(b, -2, 2, -5, -1, 3)
    # 작업장 안: 뒤 벽 선반(흑요석 거울)·작업대
    for x in (-4, -3, -2, 2, 3, 4):
        b.set(x, 0, -9, JPL)
        b.set(x, 1, -9, 'obsidian' if x % 2 else slab('polished_blackstone'))
    b.set(-5, 0, -8, 'stonecutter[facing=east]'); b.set(-5, 0, -7, 'grindstone[face=floor,facing=east]')
    b.set(5, 0, -8, st('chest', facing='west', type='single', waterlogged=False)); b.set(5, 0, -7, 'barrel[facing=up,open=false]')
    return az.finish(b)


# ====================================================================== 공통: 네모 벽 안쪽을 도는 계단
def spiral(b, r, s0, s1, stair_mat, landing, start=0):
    """안쪽 반지름 r(안 = -r..r) 둘레를 따라 도는 계단. 모서리 = 계단참(꽉 찬 블록), 변 = 계단(한 칸에 1단).
    s0: 시작 발 높이(바닥 블록 y = s0-1 이 이미 있음), s1: 끝 발 높이. 시작 모서리 start: 0 남동 → 반시계(동쪽 변을 북으로).
    반환: 마지막 발 칸 (x, s, z), 지나간 칸 목록 [(x, z, 발 높이, 종류)]."""
    corners = [(r, r), (r, -r), (-r, -r), (-r, r)]                            # 남동, 북동, 북서, 남서
    dirs = [(0, -1, 'north'), (-1, 0, 'west'), (0, 1, 'south'), (1, 0, 'east')]
    s = s0
    i = start
    x, z = corners[i % 4]
    path = [(x, z, s, 'land')]
    while s < s1:
        dx, dz, f = dirs[i % 4]
        for _ in range(2 * r - 1):
            x += dx; z += dz
            if s >= s1:                                                       # 다 올랐으면 남은 변은 평평한 바닥
                path.append((x, z, s, 'flat'))
                continue
            b.set(x, s, z, stairs(stair_mat, f))
            s += 1
            path.append((x, z, s, 'stair'))
        x += dx; z += dz
        if (x, s - 1, z) not in b.b or s < s1:
            b.set(x, s - 1, z, landing() if callable(landing) else landing)
        path.append((x, z, s, 'land'))
        i += 1
    return (x, s, z), path


# ====================================================================== ③ 아칼라 봉화 등대 망루(시안)
def aka_beacon(seed=1211):
    """고상가옥 양식 그대로 키운 탑: 통나무 기둥 위 마루(3칸 띄움) → 7×7 맹그로브 통나무 탑 몸체(모서리 엇갈린 통나무 끝)
    → 밖으로 2칸 내민 전망 마루(난간) → 사방이 트인 봉화 칸(가운데 화로) → 대나무 사모 지붕. 안쪽 벽을 도는 계단으로 꼭대기까지."""
    b = Build('아칼라 봉화 등대 망루(시안)', seed)
    P = IH.AKA
    LOGX, LOGZ = st(P['log'], axis='x'), st(P['log'], axis='z')
    POST = st(P['post'], axis='y')
    for x in range(-8, 9):
        for z in range(-8, 12):
            b.set(x, -1, z, 'sand'); b.set(x, -2, z, 'dirt')
    # 마루(윗면 y=3) + 통나무 기둥 + 난간 + 앞 계단
    for x in range(-6, 7):
        for z in range(-6, 7):
            b.set(x, 2, z, P['plank'] if (x + z) % 7 else st(P['post'], axis='x'))
    for x in (-6, -3, 0, 3, 6):
        for z in (-6, -3, 0, 3, 6):
            if abs(x) == 6 or abs(z) == 6 or (abs(x) == 3 and abs(z) == 3):
                for y in (0, 1):
                    b.set(x, y, z, st(P['stilt'], axis='y'))
    for k in range(3):                                                        # 앞 계단(폭 3): z=7,8,9
        for x in (-1, 0, 1):
            b.set(x, 2 - k, 7 + k, stairs(P['wood'], 'north'))
            for yb in range(0, 2 - k):
                b.set(x, yb, 7 + k, P['plank'])
    for x in range(-6, 7):
        for z in range(-6, 7):
            if (abs(x) == 6 or abs(z) == 6) and not (z == 6 and abs(x) <= 1):
                b.set(x, 3, z, f"{P['wood']}_fence")
    # 탑 몸체 7×7, 벽 y=3..19
    for y in range(3, 20):
        for x in range(-3, 4):
            for z in range(-3, 4):
                if not (abs(x) == 3 or abs(z) == 3):
                    continue
                if abs(x) == 3 and abs(z) == 3:
                    b.set(x, y, z, POST)
                else:
                    b.set(x, y, z, LOGX if abs(z) == 3 else LOGZ)
        for cx in (-3, 3):                                                    # 모서리 엇갈린 통나무 끝
            for cz in (-3, 3):
                if (y - 3) % 2 == 0:
                    b.set(cx + (1 if cx > 0 else -1), y, cz, LOGX)
                else:
                    b.set(cx, y, cz + (1 if cz > 0 else -1), LOGZ)
    door(b, 0, 3, 3, 'south', P['wood'])
    for y in range(3, 21):                                                    # 가운데 통나무 기둥(화로 받침)
        b.set(0, y, 0, POST)
    # 전망 마루(y=20, 11×11) + 받침 + 난간
    for x in range(-5, 6):
        for z in range(-5, 6):
            b.set(x, 20, z, P['plank'] if (x - z) % 5 else st(P['post'], axis='z'))
    for t in range(-4, 5):
        b.set(t, 19, -4, stairs(P['wood'], 'south', 'top')); b.set(t, 19, 4, stairs(P['wood'], 'north', 'top'))
        b.set(-4, 19, t, stairs(P['wood'], 'east', 'top')); b.set(4, 19, t, stairs(P['wood'], 'west', 'top'))
    for cx in (-4, 4):
        for cz in (-4, 4):
            b.set(cx, 19, cz, P['plank'])
    for x in range(-5, 6):
        for z in range(-5, 6):
            if abs(x) == 5 or abs(z) == 5:
                b.set(x, 21, z, f"{P['wood']}_fence")
    # 안쪽 계단(발 높이 3 → 21)
    end, path = spiral(b, 2, 3, 21, P['wood'], P['plank'])
    for (x, z, s, kind) in path:                                              # 마지막 계단참·계단 위 머리 칸 비우기(마루 구멍)
        if s < 21 and s + 2 >= 20:
            b.set(x, 20, z, None)
    # 봉화 칸: 모서리 기둥 + 도리 + 화로
    for cx in (-3, 3):
        for cz in (-3, 3):
            for y in range(21, 25):
                b.set(cx, y, cz, POST)
    for t in range(-2, 3):
        b.set(t, 24, -3, LOGX); b.set(t, 24, 3, LOGX); b.set(-3, 24, t, LOGZ); b.set(3, 24, t, LOGZ)
    b.set(0, 21, 0, 'cobblestone'); b.set(0, 22, 0, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    for (x, z) in ((0, -3), (0, 3), (-3, 0), (3, 0)):
        b.set(x, 23, z, 'lantern[hanging=true,waterlogged=false]')
    # 대나무 사모 지붕(처마 11×11) + 꼭대기 기둥
    S = {}
    for x in range(-5, 6):
        for z in range(-5, 6):
            d = min(x + 5, 5 - x, z + 5, 5 - z)
            S[(x, z)] = 2 * 25 - 1 + d * 2
    top = L8.place_roof(b, S, P['roof'])
    ty = top[(0, 0)]
    b.set(0, ty + 1, 0, POST)
    # 마루 살림: 그물 걸이(서), 통·말린 다시마(동), 모서리 등
    for z in (-5, 1):
        for y in (3, 4, 5):
            b.set(-5, y, z, f"{P['wood']}_fence")
    for z in range(-5, 2):
        b.set(-5, 6, z, LOGZ)
    for z in range(-4, 1):
        b.set(-5, 5, z, 'cobweb')
        if z % 2 == 0:
            b.set(-5, 4, z, 'cobweb')
    b.set(5, 3, -5, 'barrel[facing=up,open=false]'); b.set(5, 3, -4, 'barrel[facing=up,open=true]')
    b.set(4, 3, -5, 'dried_kelp_block'); b.set(5, 4, -5, 'dried_kelp_block')
    b.set(5, 3, 1, 'water_cauldron[level=3]')
    for x in (-6, 6):
        b.set(x, 4, 6, 'lantern[hanging=false,waterlogged=false]')
    b.connect()
    b.shift(0, -11)
    return b


# ====================================================================== ③ 화산 마을 굴뚝 탑(시안)
def vol_stack(seed=2111):
    """큰 가마 굴뚝: 아래가 두꺼운 3단 네모 굴뚝(11→9→7칸, 속은 5×5 그대로) + 양옆 달개 지붕 가마 방 + 꼭대기 전망 테(톱니).
    가운데 현무암 연도 끝에서 연기. 벽 안쪽을 도는 계단으로 꼭대기까지, 계단참마다 철창 틈창."""
    b = Build('화산 마을 굴뚝 탑(시안)', seed)
    from kit import Mat
    WALL, WALL2, FOUND, REDM, FLOOR, SCOR = (Mat(b, V2.WALL), Mat(b, V2.WALL2), Mat(b, V2.FOUND), Mat(b, V2.RED), Mat(b, V2.FLOOR),
                                              Mat(b, {'blackstone': 3, 'cobbled_deepslate': 2, 'cracked_stone_bricks': 1}))
    SECT = [(5, 0, 14), (4, 15, 27), (3, 28, 35)]                             # (바깥 반지름, y 아래, y 위)
    for x in range(-10, 11):
        for z in range(-5, 6):
            b.set(x, -2, z, FOUND())
            b.set(x, -1, z, FLOOR() if max(abs(x), abs(z)) <= 2 or (6 <= abs(x) <= 9 and abs(z) <= 3) else FOUND())
    for x in range(-10, 11):
        b.set(x, -1, 6, 'tuff')
    for (R, ya, yb) in SECT:
        for y in range(ya, yb + 1):
            for x in range(-R, R + 1):
                for z in range(-R, R + 1):
                    m = max(abs(x), abs(z))
                    if m <= 2:
                        continue
                    if y <= 1:
                        s = FOUND()
                    elif m == R and abs(x) == R and abs(z) == R:
                        s = 'polished_basalt[axis=y]'                         # 모서리 기둥
                    elif m == R and y == yb - 1 and R > 3:
                        s = REDM()                                            # 붉은 칠 띠
                    elif m == R and y == yb and R > 3:
                        s = 'chiseled_tuff'
                    elif y >= 30:
                        s = SCOR() if (y >= 33 or b.rng.random() < 0.5) else WALL2()
                    else:
                        s = WALL() if m == R else WALL2()
                    b.set(x, y, z, s)
    for (R, ya, yb) in SECT[:2]:                                              # 단 턱 위 응회암 반블록
        for x in range(-R, R + 1):
            for z in range(-R, R + 1):
                if max(abs(x), abs(z)) == R:
                    b.set(x, yb + 1, z, slab('polished_tuff', 'bottom'))
    # 꼭대기: 바닥 y=35, 내민 테(y=35 거꾸로 계단) + 톱니 난간(y=36)
    for x in range(-2, 3):
        for z in range(-2, 3):
            b.set(x, 35, z, 'polished_tuff')
    for t in range(-4, 5):
        b.set(t, 35, -4, stairs('polished_blackstone', 'south', 'top')); b.set(t, 35, 4, stairs('polished_blackstone', 'north', 'top'))
        b.set(-4, 35, t, stairs('polished_blackstone', 'east', 'top')); b.set(4, 35, t, stairs('polished_blackstone', 'west', 'top'))
    for cx in (-4, 4):
        for cz in (-4, 4):
            b.set(cx, 35, cz, 'polished_blackstone')
    for x in range(-4, 5):
        for z in range(-4, 5):
            if max(abs(x), abs(z)) == 4:
                b.set(x, 36, z, 'polished_blackstone' if abs(x) == 4 and abs(z) == 4 else 'cobbled_deepslate_wall')   # 성 톱니가 아니라 낮은 난간
    # 가운데 연도 + 꼭대기 굴뚝 머리(3×3, 그을린 돌) + 연기
    for y in range(0, 40):
        b.set(0, y, 0, 'polished_basalt[axis=y]')
    for y in range(36, 41):
        for x in (-1, 0, 1):
            for z in (-1, 0, 1):
                if (x, z) != (0, 0):
                    b.set(x, y, z, 'polished_blackstone' if y == 40 else SCOR())
    b.set(0, 40, 0, 'hay_block[axis=y]')
    b.set(0, 41, 0, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    # 남쪽 입구(벽 3겹을 지나는 통로) + 문
    for z in (3, 4, 5):
        for y in (0, 1):
            b.set(0, y, z, None)
        b.set(0, 2, z, 'chiseled_tuff')
    door(b, 0, 0, 5, 'south', 'dark_oak')
    # 안쪽 계단(발 높이 0 → 36)
    end, path = spiral(b, 2, 0, 36, 'polished_blackstone', lambda: 'polished_tuff')
    for (x, z, s, kind) in path:                                              # 마지막 계단참·계단 위 머리 칸 비우기
        if s < 36 and s + 2 >= 35:
            b.set(x, 35, z, None)
    # 계단참 틈창(철창): 모서리마다 한쪽 벽을 뚫음
    def radius(y):
        return 5 if y <= 14 else 4 if y <= 27 else 3
    slits = []
    for L in range(3):
        slits += [('E', 3 + 12 * L), ('N', 6 + 12 * L), ('W', 9 + 12 * L), ('S', 12 + 12 * L)]
    for (side, s) in slits:
        y = s + 1
        if y > 34 or (side == 'E' and s == 3):                                # 맨 아래 동쪽은 가마 방 속이라 뺌
            continue
        R = radius(y)
        for t in range(3, R + 1):
            p = {'E': (t, y, -2), 'N': (-2, y, -t), 'W': (-t, y, 2), 'S': (2, y, t)}[side]
            b.set(*p, 'iron_bars' if t == R else None)
    for t in range(3, 6):                                                     # 바닥층 뒤(북) 틈창
        b.set(0, 1, -t, 'iron_bars' if t == 5 else None)
    # 양옆 가마 방(달개 지붕): 바깥 벽 x=±10, 끝 벽 z=±4, 지붕이 굴뚝 쪽으로 오름
    for sx in (-1, 1):
        for z in range(-4, 5):
            for k in range(0, 5):                                             # k = 바깥에서 안으로 0..4 (x = ±10 .. ±6)
                x = sx * (10 - k)
                top = 3 + k                                                   # 벽·끝 벽 높이(지붕 밑)
                if k == 0 or abs(z) == 4:
                    for y in range(0, top + 1):
                        b.set(x, y, z, FOUND() if y == 0 else REDM() if (y == 2 and k == 0) else WALL())
                b.set(x, top + 1, z, stairs('polished_blackstone', 'east' if sx < 0 else 'west'))
        for z in range(-3, 4):
            for k in range(1, 5):
                for y in range(0, 3 + k):
                    p = (sx * (10 - k), y, z)
                    if p in b.b and abs(z) != 4:
                        b.set(*p, None)
        door(b, sx * 8, 0, 4, 'south', 'spruce')
    # 서쪽 = 풀무 가마, 동쪽 = 땔감·재 창고
    b.set(-6, 0, -2, 'blast_furnace[facing=west,lit=false]'); b.set(-6, 0, 0, 'blast_furnace[facing=west,lit=false]')
    b.set(-6, -1, -1, 'magma_block'); b.set(-9, 0, -3, 'water_cauldron[level=3]'); b.set(-9, 0, -1, 'anvil[facing=north]')
    b.set(-6, 0, 2, 'smithing_table')
    b.set(6, 0, -3, 'barrel[facing=up,open=false]'); b.set(6, 0, -2, 'barrel[facing=up,open=false]'); b.set(6, 1, -3, 'barrel[facing=up,open=false]')
    b.set(9, 0, -3, V2.AMPHORA); b.set(9, 0, -2, V2.AMPHORA_C)
    b.set(6, 0, 1, 'gray_concrete_powder'); b.set(6, 0, 2, 'gray_concrete_powder'); b.set(6, 1, 2, 'gray_concrete_powder')
    b.connect()
    b.shift(0, -6)
    return b


DESIGNS = [
    ('az_alchemy_v2', '바람(아즈텍) 시안 약초 치료사 집', alchemy2, 'bt_az_alchemy_시안'),
    ('az_shop_obs_v2', '바람(아즈텍) 시안 흑요석 공예 가게', shop_obs2, 'bt_az_shop_obsidian_시안'),
    ('aka_beacon', '아칼라 시안 봉화 등대 망루', aka_beacon, 'bt_aka_beacon_시안'),
    ('vol_stack', '화산 마을 시안 굴뚝 탑', vol_stack, 'bt_vol_stack_시안'),
]


def cmd_snap(only):
    os.makedirs(SNAP, exist_ok=True)
    for key, title, fn, _ in DESIGNS:
        if only and key not in only:
            continue
        t = time.time()
        raw = fn()
        pickle.dump({'b': dict(raw.b)}, open(os.path.join(SNAP, key + '_규칙전.pkl'), 'wb'))
        b, rr = az.build(key, title, fn)
        pickle.dump({'g': '12-3 시안', 'key': key, 'title': title, 'b': dict(b.b), 'rules': rr}, open(os.path.join(SNAP, key + '.pkl'), 'wb'))
        (x0, y0, z0), (x1, y1, z1) = b.bounds()
        print(key, '크기(동서·남북·높이)', [x1 - x0 + 1, z1 - z0 + 1, y1 + 1], '블록', len(b.b), f'{time.time() - t:.1f}s', rr, flush=True)


def _props():
    real = json.load(open(az.PROPS, encoding='utf-8'))
    WOODS = ['oak', 'spruce', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'bamboo', 'crimson', 'warped']
    for w in WOODS:
        for suf in ('_door', '_stairs', '_slab', '_fence', '_trapdoor', '_fence_gate'):
            if 'spruce' + suf in real:
                real.setdefault(w + suf, real['spruce' + suf])
    for c in ('white', 'red', 'yellow'):
        real.setdefault(c + '_bed', [['facing', 'occupied', 'part']])
    p = os.path.join(HERE, '_속성기준.json')
    json.dump(real, open(p, 'w', encoding='utf-8'))
    return p


def cmd_schem(only):
    os.makedirs(SCHEM, exist_ok=True)
    props = _props()
    res = {}
    for key, title, fn, fname in DESIGNS:
        if only and key not in only:
            continue
        d = pickle.load(open(os.path.join(SNAP, key + '.pkl'), 'rb'))
        b = Build(title, 1)
        b.b = dict(d['b'])
        errs = _sl.validate(list(b.b.values()), az.JAR, props)
        path = os.path.join(SCHEM, fname + '.schem')
        W, H, L, npal = b.save_schem(path)
        same = _sl.read_schem(path) == {k: _sl.bare(v) for k, v in b.b.items()}
        names = sorted({_sl.name_of(s) for s in b.b.values()})
        banned = [n for n in names if 'birch' in n or n.endswith(('_sign', '_banner')) or 'banner' in n]
        res[key] = {'설계도': path, '크기(가로X·높이·세로Z)': [W, H, L], '팔레트': npal, '이름속성오류': errs, '왕복일치': same,
                    '금지블록': banned, '블록종류': names}
        print(key, [W, H, L], '이름·속성 오류', len(errs), errs[:5], '왕복', same, '금지', banned, flush=True)
    json.dump(res, open(os.path.join(HERE, '설계도.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    mode, rest = sys.argv[1], set(sys.argv[2:])
    {'snap': cmd_snap, 'schem': cmd_schem}[mode](rest)
