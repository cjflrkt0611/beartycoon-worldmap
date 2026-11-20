"""특수 건축물 오브제(11/21 사용자 "특수 건축물마다 한 가지 오브제를 정해 입구나 지붕에 설치, 보는 동시에 특징이 떠오르게").

입구 옆 돌 받침(3×3, 높이 2) 위 큰 조형물(높이 약 8–10). 좌표 (u, y, v): u = 면을 따라 옆, v = 바깥쪽, y = 땅 위.
- 대장간: 모루 + 위에 세운 망치 + 달군 쇳덩이
- 연금술: 둥근 물약 병(아래 보라 물약, 위 맑은 유리, 안에서 빛남) + 코르크
- 요리: 세 발 무쇠 솥 + 국물 + 솥에서 오르는 김(모닥불 연기) + 국자
- 상점: 돈 자루(삼베) + 앞뒤 에메랄드 무늬 + 묶은 끈
- 무역: 금 천칭 저울(양 접시에 상자와 에메랄드)
"""
import math

PED = [(u, y, v, ('chiseled_stone_bricks' if abs(u) == 1 and abs(v) == 1 and y == 0 else
                  'polished_andesite' if y == 0 else 'smooth_stone'))
       for u in (-1, 0, 1) for v in (-1, 0, 1) for y in (0, 1)]


def smithy():
    out = []
    D = 'polished_blackstone'
    for u in (-1, 0, 1):
        for v in (-1, 0, 1):
            out.append((u, 2, v, D))
    for v in (-1, 0, 1):
        out.append((0, 3, v, D))
    for u in range(-2, 3):
        for v in (-1, 0, 1):
            out.append((u, 4, v, D))
            out.append((u, 5, v, 'polished_blackstone_bricks'))
    out.append((3, 5, 0, 'polished_blackstone_slab[type=top,waterlogged=false]'))      # 뿔
    out.append((-3, 5, 0, 'polished_blackstone_slab[type=top,waterlogged=false]'))
    out.append((-1, 6, 0, 'magma_block'))                                              # 달군 쇳덩이
    for y in (6, 7, 8):
        out.append((1, y, 0, 'stripped_dark_oak_log[axis=y]'))                         # 망치 자루
    for u in (0, 1, 2):
        for y in (9, 10):
            out.append((u, y, 0, 'iron_block'))                                        # 망치 머리(가로 3 × 높이 2, 얇게)
    out.append((-1, 9, 0, 'iron_block'))                                               # 머리 앞 두드리는 면
    return out


def alchemy():
    out = []
    c = 4.3
    for u in range(-3, 4):
        for v in range(-3, 4):
            for y in range(2, 8):
                if math.sqrt(u * u + v * v + (y - c) ** 2) <= 2.5:
                    s = 'purple_concrete' if y <= 4 else 'glass'                    # 아래는 진한 보라 물약(불투명), 위는 맑은 유리
                    if (u, v) == (0, 0) and y in (3, 4):
                        s = 'pearlescent_froglight[axis=y]'                         # 물약 안에서 빛
                    out.append((u, y, v, s))
    for y in (7, 8):
        out.append((0, y, 0, 'glass'))                                                # 목
    for (u, v) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out.append((u, 8, v, 'glass_pane'))                                           # 입술
    out.append((0, 9, 0, 'stripped_oak_wood[axis=y]'))                                 # 코르크
    out.append((0, 10, 0, 'end_rod[facing=up]'))                                       # 피어오르는 기운
    return out


def kitchen():
    out = []
    D = 'polished_blackstone'
    for (u, v) in ((-1, -1), (1, -1), (0, 1)):
        out.append((u, 2, v, 'polished_blackstone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]'))                             # 세 발
    for u in range(-2, 3):
        for v in range(-2, 3):
            d = math.hypot(u, v)
            if d <= 2.5:
                out.append((u, 3, v, D))
                if d > 1.5:
                    out.append((u, 4, v, D)); out.append((u, 5, v, D))
                else:
                    out.append((u, 4, v, 'orange_terracotta'))                        # 국물
    out.append((0, 5, 0, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]'))   # 솥에서 오르는 김
    out.append((0, 4, 0, 'hay_block[axis=y]'))                                         # 김이 높이 오르게(신호 연기)
    for y in (5, 6, 7):
        out.append((1, y, -1, 'stripped_spruce_log[axis=y]'))                          # 국자
    out.append((1, 8, -1, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]'))
    for s in (-1, 1):
        out.append((s * 3, 4, 0, 'polished_blackstone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]'))                         # 솥 손잡이
    return out


def shop():
    out = []
    for u in range(-3, 4):
        for v in range(-2, 3):
            for y in range(2, 8):
                e = (u / 2.3) ** 2 + (v / 1.8) ** 2 + ((y - 4.4) / 2.7) ** 2
                if e <= 1.0:
                    out.append((u, y, v, 'brown_wool'))
    for (u, v) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        out.append((u, 7, v, 'yellow_wool'))                                          # 묶은 끈
    for (u, v) in ((1, 1), (-1, 1), (1, -1), (-1, -1), (0, 0)):
        out.append((u, 8, v, 'brown_wool'))                                           # 자루 주둥이
    for v in (-2, 2):                                                                  # 앞뒤 에메랄드 무늬
        for y in (4, 5):
            out.append((0, y, v, 'emerald_block'))
    out.append((2, 2, 1, 'emerald_block'))                                            # 흘러나온 에메랄드
    out.append((-2, 2, -1, 'emerald_block'))
    return out


def trade():
    out = []
    out.append((0, 2, 0, 'chiseled_deepslate'))
    for y in range(3, 9):
        out.append((0, y, 0, 'gold_block'))
    for u in range(-4, 5):
        out.append((u, 9, 0, 'gold_block'))
    out.append((0, 10, 0, 'gold_block')); out.append((0, 11, 0, 'end_rod[facing=up]'))
    for s in (-1, 1):
        for y in (7, 8):
            out.append((s * 4, y, 0, 'iron_chain[axis=y,waterlogged=false]'))
        for u in (3, 4, 5):
            for v in (-1, 0, 1):
                out.append((s * u, 6, v, 'waxed_cut_copper_slab[type=top,waterlogged=false]'))
    out.append((-3, 7, 0, 'emerald_block'))
    out.append((3, 7, 0, 'barrel[facing=up,open=false]'))
    return out


EMBLEM = {'대장간': smithy, '연금술': alchemy, '요리': kitchen, '상점': shop, '무역': trade}


def _big(st_):
    """2배로 키울 때 반블록·유리판은 꽉 찬 블록으로."""
    n = st_.split('[')[0]
    if n.endswith('_slab'):
        base = n[:-5]
        return {'polished_blackstone': 'polished_blackstone', 'waxed_cut_copper': 'waxed_cut_copper'}.get(base, base)
    if n == 'glass_pane':
        return 'glass'
    return st_


def cells(role, scale=2):
    """조형물 칸 목록. scale=2: 한 칸을 2×2×2 로(높이 약 20, 2배로 커진 건물 옆에서도 멀리서 보이게, 11/21)."""
    src = PED + EMBLEM[role]()
    if scale == 1:
        return src
    out = {}
    for (u, y, v, st_) in src:
        for du in range(scale):
            for dv in range(scale):
                for dy in range(scale):
                    out[(u * scale + du, y * scale + dy, v * scale + dv)] = _big(st_)
    return [(u, y, v, s) for (u, y, v), s in out.items()]
