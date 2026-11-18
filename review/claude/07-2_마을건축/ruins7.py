"""설원 모그윈 왕조(11/19 사용자: "모티브를 모그윈 왕조로, 구별된 설원 버전, 아주 오래 방치된 신전·교회, 석재 기본, 용은 없앰").

참고(웹): 모그윈 궁전 = 지하 강 섬 위 폐허, 피의 신전(왕조 영묘), 바깥은 벽 없는 높은 기둥 줄(파르테논 비교), 신성한 설원에서 이어짐.
여기서의 설원 버전(구별됨: 피 호수 → 얼어붙은 호수, 붉은 대신 창백한 얼음)
- 얼어붙은 호수 가운데 한쪽으로 치우친 바위섬(레아 루카리아식 비대칭), 서쪽은 절벽
- 꼭대기: 열주 영묘 신전(3단 기단, 바깥 기둥 둘레 + 안쪽 두 줄, 높이 40 넘는 기둥, 남은 들보·박공 조각, 무너진 안벽, 쓰러진 기둥 토막,
  가운데 큰 석관·제단·촛대)
- 아래 단: 고딕 교회(버팀벽·뾰족 창·가파른 지붕(반쯤 무너짐)·종탑, 속: 기둥·긴 의자·제단·궁륭 천장)
- 비탈: 무덤 단(묘비·십자 묘비·석관), 작은 영묘 여섯(기둥 넷 + 지붕), 절벽을 파낸 무덤 문(기둥·상인방), 굽은 큰 계단(나루 → 꼭대기)
- 오래 방치: 금 간 돌·잔해·쓰러진 기둥, 얇은 눈 덮개, 고드름
"""
import math
from kit2 import Build, st, stairs, slab, log, lantern, name_of, FULL, fill, column, disk, ring, M
import schemlib as _sl
import ruins3, ruins4
from ruins3 import nz, ruined_wall, RUBBLE

_sl.COL.update({'tuff_bricks': (98, 102, 92), 'polished_tuff': (100, 106, 98), 'chiseled_tuff_bricks': (98, 102, 92),
                'snow': (245, 248, 250), 'ice': (160, 190, 240), 'packed_ice': (140, 170, 230), 'blue_ice': (110, 150, 230),
                'deepslate_tiles': (58, 58, 62), 'light_blue_stained_glass_pane': (130, 170, 220)})
STONE = {'stone_bricks': 5, 'cracked_stone_bricks': 3, 'andesite': 1, 'tuff_bricks': 2, 'cobblestone': 1}
COLM = {'polished_andesite': 3, 'smooth_stone': 2, 'stone': 1, 'cracked_stone_bricks': 1}
ROCK = {'stone': 5, 'andesite': 2, 'tuff': 2, 'cobblestone': 1, 'diorite': 1}


def blob(x, z, cx, cz, R, ph):
    th = math.atan2(z - cz, x - cx)
    r = R * (1 + 0.2 * math.sin(2 * th + ph[0]) + 0.1 * math.sin(3 * th + ph[1]) + 0.05 * math.sin(6 * th + ph[2]))
    return math.hypot(x - cx, z - cz) / r


def gcolumn(b, x, z, y0, h, r=1, broken=None):
    """굵은 기둥(r=1 → 3×3 십자형 + 가운데): 받침·몸(세로 홈 느낌 두 재질)·머리(벌어진 받침돌). broken: 부러진 높이."""
    hh = broken if broken is not None else h
    for y in range(y0, y0 + hh):
        k = y - y0
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) + abs(dz) > r + (1 if r >= 2 else 0):
                    continue
                s = 'chiseled_stone_bricks' if k in (0, 1) else ('polished_andesite' if (dx + dz + k) % 3 else 'smooth_stone')
                b.set(x + dx, y, z + dz, s)
        if k <= 1:
            for (dx, dz) in ((r + 1, 0), (-r - 1, 0), (0, r + 1), (0, -r - 1)):
                b.set(x + dx, y, z + dz, stairs('stone_brick', 'east' if dx < 0 else 'west' if dx > 0 else 'south' if dz < 0 else 'north'))
    if broken is None:
        yt = y0 + h
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                b.set(x + dx, yt, z + dz, 'chiseled_stone_bricks' if abs(dx) <= r and abs(dz) <= r else slab('stone_brick', 'top'))
        return yt
    else:
        for dx in range(-r, r + 1):        # 부러진 면 들쭉날쭉
            for dz in range(-r, r + 1):
                if b.rng.random() < 0.4:
                    b.set(x + dx, y0 + hh, z + dz, 'cracked_stone_bricks')
        return None


def fallen_column(b, x, z, y, length, axis):
    for k in range(length):
        for d in (-1, 0, 1):
            for dy in (0, 1):
                p = (x + (k if axis == 'x' else d), y + dy, z + (d if axis == 'x' else k))
                if b.rng.random() < 0.9:
                    b.set(*p, 'polished_andesite' if (k + dy) % 3 else 'cracked_stone_bricks')


def colonnade_temple(b, cx, cz, y0, W=56, L=104, H=42):
    """열주 영묘 신전: 3단 기단, 바깥 기둥 둘레(간격 7) + 안쪽 기둥 두 줄, 남은 들보·박공 조각, 무너진 안벽(셀라), 석관·제단."""
    rng = b.rng
    for i in range(3):          # 기단 3단
        for x in range(cx - W // 2 - 6 + 2 * i, cx + W // 2 + 7 - 2 * i):
            for z in range(cz - L // 2 - 6 + 2 * i, cz + L // 2 + 7 - 2 * i):
                b.set(x, y0 + i, z, 'polished_andesite' if (x + z) % 4 == 0 else M(b, STONE)())
                if i == 0:                               # 기단 밑을 땅(y=0)까지 채움
                    for yy in range(0, y0):
                        if (x, yy, z) not in b.b:
                            b.set(x, yy, z, 'stone')
    yb = y0 + 3
    for x in range(cx - W // 2, cx + W // 2 + 1):
        for z in range(cz - L // 2, cz + L // 2 + 1):
            b.set(x, yb - 1, z, 'chiseled_stone_bricks' if (x - cx) % 7 == 0 and (z - cz) % 7 == 0 else 'polished_andesite' if (x + z) % 2 else 'smooth_stone')
    tops = {}
    peri = [(x, z) for x in range(cx - W // 2, cx + W // 2 + 1, 7) for z in (cz - L // 2, cz + L // 2)] + \
           [(x, z) for z in range(cz - L // 2 + 7, cz + L // 2, 7) for x in (cx - W // 2, cx + W // 2)]
    inner = [(x, z) for z in range(cz - L // 2 + 14, cz + L // 2 - 6, 7) for x in (cx - 10, cx + 10)]
    for (x, z) in peri + inner:
        r = rng.random()
        hh = H if x in (cx - 10, cx + 10) else H - 6
        if r < 0.62:
            tops[(x, z)] = gcolumn(b, x, z, yb, hh)
        elif r < 0.85:
            gcolumn(b, x, z, yb, hh, broken=rng.randint(4, hh - 8))
            if rng.random() < 0.7:
                fallen_column(b, x + rng.choice([-2, 2]), z + 3, yb, rng.randint(6, 16), rng.choice(['x', 'z']))
        else:
            gcolumn(b, x, z, yb, hh, broken=2)
    # 남은 들보(서 있는 기둥 둘을 잇는 곳만)
    for (x, z), t in tops.items():
        for (dx, dz) in ((7, 0), (0, 7)):
            q = (x + dx, z + dz)
            if q in tops and tops[q] == t:
                for k in range(0, 8):
                    xx, zz = x + dx * k // 7, z + dz * k // 7
                    for yy in (t + 1, t + 2):
                        b.set(xx, yy, zz, M(b, STONE)() if yy == t + 1 else 'stone_brick_slab[type=bottom,waterlogged=false]')
    # 앞(남) 박공 조각(삼각, 절반)
    zf = cz + L // 2
    tf = H - 6 + yb + 2
    for k in range(0, W // 2):
        for x in range(cx - W // 2 + k, cx - W // 2 + k + 2):
            if x < cx + 4:
                b.set(x, tf + k // 2, zf, M(b, STONE)())
    # 셀라(안벽, 무너짐)
    cells = [(x, z) for x in range(cx - 8, cx + 9) for z in range(cz - 30, cz + 31) if (x in (cx - 8, cx + 8) or z in (cz - 30, cz + 30)) and not (z == cz + 30 and abs(x - cx) <= 3)]
    ruined_wall(b, cells, 22, mat=STONE, k=5, low=0.1, cren=False)
    for (x, y, z), s in list(b.b.items()):
        pass
    # 큰 석관 + 제단 + 촛대
    for x in range(cx - 3, cx + 4):
        for z in range(cz - 24, cz - 14):
            for y in range(yb, yb + 2):
                b.set(x, y, z, 'polished_andesite' if (x in (cx - 3, cx + 3) or z in (cz - 24, cz - 15)) else 'smooth_stone')
            b.set(x, yb + 2, z, slab('stone_brick') if rng.random() < 0.8 else None)
    for x in range(cx - 5, cx + 6):
        b.set(x, yb, cz - 27, 'chiseled_stone_bricks'); b.set(x, yb + 1, cz - 27, 'stone_brick_wall')
    for (x, z) in ((cx - 6, cz - 12), (cx + 6, cz - 12), (cx - 6, cz + 6), (cx + 6, cz + 6)):
        b.set(x, yb, z, 'chiseled_stone_bricks'); b.set(x, yb + 1, z, 'stone_brick_wall'); b.set(x, yb + 2, z, st('candle', candles=4, lit=False, waterlogged=False))
    return yb


def gothic_church(b, cx, cz, y0, rot=False):
    """고딕 교회(남북 길이 52, 폭 22): 버팀벽, 뾰족 창(빈 구멍·하늘색 유리 조금), 가파른 지붕(반쯤 무너짐), 앞 종탑, 속(기둥·긴 의자·제단·궁륭)."""
    rng = b.rng
    W, L, H = 22, 52, 22
    x0, x1, z0, z1 = cx - W // 2, cx + W // 2, cz - L // 2, cz + L // 2
    for y in range(y0, y0 + H):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    win = (z - z0) % 8 in (3, 4) and y0 + 5 <= y <= y0 + 15 and x in (x0, x1)
                    if win:
                        b.set(x, y, z, 'light_blue_stained_glass_pane' if rng.random() < 0.25 else None)
                    elif z == z1 and abs(x - cx) <= 2 and y < y0 + 8:
                        b.set(x, y, z, None)
                    else:
                        b.set(x, y, z, M(b, STONE)())
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.set(x, y0 - 1, z, 'polished_andesite' if (x + z) % 3 else 'stone_bricks')
    for z in range(z0, z1 + 1, 8):                     # 버팀벽
        for side in (-1, 1):
            for k in range(1, 5):
                for y in range(y0, y0 + H - 2 - k * 3):
                    b.set(cx + side * (W // 2 + k), y, z, M(b, STONE)())
    for k in range(W // 2 + 2):                        # 가파른 지붕(경사 1.5), 북쪽 절반 무너짐
        y = y0 + H + int(k * 1.5)
        for z in range(z0 - 1, z1 + 2):
            if z < cz and nz(b, k, z, 6, 3) > 0.0:
                continue
            for x in (x0 - 1 + k, x1 + 1 - k):
                if x0 - 1 + k <= x1 + 1 - k:
                    b.set(x, y, z, 'deepslate_tiles'); b.set(x, y - 1, z, 'deepslate_tiles') if k > 0 else None
    for z in range(z0 + 4, z1 - 3, 6):                 # 속: 기둥 두 줄·궁륭
        for x in (cx - 5, cx + 5):
            column(b, x, z, y0, H - 1, COLM, base='chiseled_stone_bricks', cap='chiseled_stone_bricks')
    for z in range(z0 + 1, z1):
        for k in range(4):
            b.set(x0 + 1 + k, y0 + H - 2 - k, z, stairs('stone_brick', 'east', 'top')); b.set(x1 - 1 - k, y0 + H - 2 - k, z, stairs('stone_brick', 'west', 'top'))
    for z in range(cz - 6, z1 - 4, 2):
        for x in list(range(x0 + 2, cx - 6)) + list(range(cx + 7, x1 - 1)):
            if rng.random() < 0.85:
                b.set(x, y0, z, stairs('spruce', 'south'))
    for x in range(cx - 4, cx + 5):
        for z in range(z0 + 2, z0 + 6):
            b.set(x, y0, z, 'polished_andesite')
    b.set(cx, y0 + 1, z0 + 3, 'chiseled_stone_bricks'); b.set(cx, y0 + 2, z0 + 3, st('candle', candles=4, lit=False, waterlogged=False))
    for (x, z) in ((cx - 3, z0 + 4), (cx + 3, z0 + 4)):
        b.set(x, y0 + 1, z, 'stone_brick_wall'); b.set(x, y0 + 2, z, st('candle', candles=3, lit=False, waterlogged=False))
    tx0, tz0 = cx - 5, z1 + 1                          # 앞 종탑(11×11, 높이 46, 뾰족 지붕 반쯤)
    for y in range(y0, y0 + 46):
        for x in range(tx0, tx0 + 11):
            for z in range(tz0, tz0 + 11):
                if x in (tx0, tx0 + 10) or z in (tz0, tz0 + 10):
                    if (y - y0) % 12 in (8, 9, 10) and (x == tx0 + 5 or z == tz0 + 5):
                        continue
                    if z == tz0 + 10 and abs(x - (tx0 + 5)) <= 1 and y < y0 + 6:
                        continue
                    b.set(x, y, z, M(b, STONE)())
    for k in range(6):
        for x in range(tx0 + k, tx0 + 11 - k):
            for z in range(tz0 + k, tz0 + 11 - k):
                if (x in (tx0 + k, tx0 + 10 - k) or z in (tz0 + k, tz0 + 10 - k)) and not (x > tx0 + 6 and k > 2):
                    b.set(x, y0 + 46 + 2 * k, z, 'deepslate_tiles'); b.set(x, y0 + 47 + 2 * k, z, 'deepslate_tiles')
    b.set(tx0 + 5, y0 + 40, tz0 + 5, 'bell[attachment=ceiling,facing=north,powered=false]')
    for x in range(tx0 + 1, tx0 + 10):
        b.set(x, y0 + 41, tz0 + 5, 'stone_bricks')


def small_mausoleum(b, cx, cz, y0):
    """작은 영묘: 단 + 기둥 넷 + 납작 지붕(박공 조각), 안 석관."""
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 6, cz + 7):
            b.set(x, y0 - 1, z, 'polished_andesite' if (x + z) % 2 else 'stone_bricks')
    for (x, z) in ((cx - 4, cz - 5), (cx + 4, cz - 5), (cx - 4, cz + 5), (cx + 4, cz + 5)):
        for y in range(y0, y0 + 9):
            b.set(x, y, z, 'polished_andesite' if y < y0 + 8 else 'chiseled_stone_bricks')
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 6, cz + 7):
            if b.rng.random() < 0.85:
                b.set(x, y0 + 9, z, 'stone_bricks')
    for k in range(4):
        for z in range(cz - 6, cz + 7):
            if b.rng.random() < 0.8:
                b.set(cx - 4 + k, y0 + 10 + k // 2, z, stairs('stone_brick', 'east')); b.set(cx + 4 - k, y0 + 10 + k // 2, z, stairs('stone_brick', 'west'))
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 2, cz + 3):
            b.set(x, y0, z, 'polished_andesite')
    b.set(cx, y0 + 1, cz, slab('stone_brick'))


def snow_mohgwyn(seed=981):
    b = Build('설원 모그윈 왕조', seed)
    rng = b.rng
    IX, IZ, R = 20, -24, 128                     # 섬(북동 치우침)
    ph = [rng.uniform(0, 6.28) for _ in range(3)]
    LR = 182                                     # 호수
    phL = [rng.uniform(0, 6.28) for _ in range(3)]
    TOP = 36
    PX, PZ = 46, -52                             # 꼭대기 신전 자리(섬 안에서도 치우침)

    CX, CZ, CY = IX - 40, IZ + 40, 18                 # 교회 단(아래 단)

    def raw(x, z):
        s = blob(x, z, IX, IZ, R, ph)
        if s > 1:
            return None
        dP = math.hypot(x - PX, z - PZ)
        g = max(0.0, min(1.0, (1 - s) / 0.8)) ** 1.3          # 바깥 → 안쪽 서서히
        g = max(g, max(0.0, 1 - (dP - 60) / 150) ** 1.5)       # 꼭대기 쪽으로 더 높게(치우친 봉우리)
        h = g * TOP + 3 * nz(b, x, z, 26, 1)                    # 큰 물결만(잔물결 없음)
        t = max(0.0, min(1.0, (IX - 60 - x) / 16)) if s < 0.9 else 0.0
        h = h * (1 + 0.3 * t) + 4 * t                           # 서쪽 절벽: 16칸에 걸쳐 높아짐(곧은 단면 없음)
        return max(1.0, min(float(TOP), h))
    HF = {}
    for x in range(-LR - 20, LR + 21):
        for z in range(-LR - 20, LR + 21):
            if blob(x, z, 0, 0, LR, phL) <= 1:
                h = raw(x, z)
                if h is None:
                    b.set(x, -1, z, 'ice' if rng.random() < 0.6 else 'packed_ice')
                    b.set(x, -2, z, st('water', level=0))
                    b.set(x, -3, z, 'gravel')
                else:
                    HF[(x, z)] = h
            elif blob(x, z, 0, 0, LR + 12, phL) <= 1:
                b.set(x, -1, z, rng.choice(['snow_block', 'stone', 'snow_block', 'gravel']))
    # 평평한 단 둘(꼭대기 신전·아래 교회): 둘레 14칸에 걸쳐 지형과 완만하게 이음
    pads = [(PX - 36, PZ - 60, PX + 36, PZ + 60, float(TOP)), (CX - 22, CZ - 36, CX + 22, CZ + 44, float(CY - 1))]
    BL = 14.0
    inpad = set()
    for (x, z) in list(HF):
        h = HF[(x, z)]
        for (a0, c0, a1, c1, lv) in pads:
            d = math.hypot(max(a0 - x, 0, x - a1), max(c0 - z, 0, z - c1))
            if d <= 0:
                h = lv; inpad.add((x, z))
            elif d < BL:
                t = d / BL; t = t * t * (3 - 2 * t)
                h = lv + (h - lv) * t
        HF[(x, z)] = h
    # 굽은 큰 계단 길: 나루 → 교회 단 → 꼭대기. 지형을 따라가되 한 칸에 1단까지만 오르내림
    path = ruins4.spline([(IX - 110, 0, IZ + 120), (CX - 10, 0, CZ + 74), (CX + 4, 0, CZ + 62), (CX + 30, 0, CZ + 10),
                          (CX + 46, 0, CZ - 20), (PX - 40, 0, PZ + 72), (PX - 6, 0, PZ + 64)], 4)
    pts = []
    for k in range(len(path) - 1):                      # 촘촘하게(이웃 칸끼리 이어지게)
        (x0, _, z0), (x1, _, z1) = path[k], path[k + 1]
        n = max(1, int(math.hypot(x1 - x0, z1 - z0) * 2))
        for m in range(n):
            q = (int(round(x0 + (x1 - x0) * m / n)), int(round(z0 + (z1 - z0) * m / n)))
            if not pts or pts[-1] != q:
                pts.append(q)
    ph_ = []
    for k, q in enumerate(pts):
        w = HF.get(q, 0.0)
        if k:
            w = max(ph_[-1] - 0.7, min(ph_[-1] + 0.7, w))
        ph_.append(w)
    for k in range(len(ph_) - 2, -1, -1):               # 끝(꼭대기)에서도 맞춤
        ph_[k] = max(ph_[k], ph_[k + 1] - 0.7)
    PH = {}
    for q, hp in zip(pts, ph_):
        for w in range(-9, 10):
            for w2 in range(-9, 10):
                d = math.hypot(w, w2)
                c = (q[0] + w, q[1] + w2)
                if d > 9 or c not in HF:
                    continue
                if d <= 4.5:
                    if c not in PH:
                        PH[c] = hp
                elif c not in PH and c not in inpad:
                    t = (d - 4.5) / 4.5; t = t * t * (3 - 2 * t)
                    HF[c] = hp + (HF[c] - hp) * t        # 길 둘레를 길 높이로 완만하게
    for c, hp in PH.items():
        HF[c] = hp
    keep = set(PH) | inpad
    for _ in range(3):                                  # 매끄럽게(3×3 평균)
        nh = {}
        for (x, z), h in HF.items():
            if (x, z) in keep:
                nh[(x, z)] = h; continue
            vs = [HF.get((x + dx, z + dz), h) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
            nh[(x, z)] = sum(vs) / 9
        HF = nh
    HM = {k: max(1, int(round(v))) for k, v in HF.items()}
    for (x, z), h in HM.items():                        # 바위섬(속까지 채움: 무너진 굴·빈 속 없음)
        for y in range(0, h):
            b.set(x, y, z, M(b, ROCK)() if y > h - 6 else 'stone')
        if (x, z) not in PH:
            b.set(x, h, z, 'snow_block' if nz(b, x, z, 14, 9) > 0.15 else M(b, ROCK)())
    # 길 윗면: 다음 칸이 한 단 높으면 계단(오르는 쪽을 봄), 아니면 돌 포장
    for k, q in enumerate(pts):
        nxt = pts[min(k + 3, len(pts) - 1)]; prv = pts[max(k - 3, 0)]
        ddx, ddz = nxt[0] - prv[0], nxt[1] - prv[1]
        sx = (ddx > 0) - (ddx < 0); sz = (ddz > 0) - (ddz < 0)
        for w in range(-4, 5):
            for w2 in range(-4, 5):
                c = (q[0] + w, q[1] + w2)
                if c not in PH or w * w + w2 * w2 > 20:
                    continue
                h = HM[c]
                b.set(c[0], h, c[1], 'stone_bricks' if (c[0] * 3 + c[1]) % 7 else 'polished_andesite')
                up = [d for d in ((1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north'))
                      if HM.get((c[0] + d[0], c[1] + d[1]), h) > h and (c[0] + d[0], c[1] + d[1]) in PH]
                if up:
                    pref = [d for d in up if (d[0], d[1]) in ((sx, 0), (-sx, 0), (0, sz), (0, -sz))] or up
                    b.set(c[0], h + 1, c[1], stairs('stone_brick', pref[0][2]))
        if k % 40 == 20:                                 # 길가 낡은 등 기둥
            c = (q[0] + 5, q[1])
            if c in HM and c not in PH:
                y = HM[c] + 1
                b.set(c[0], y, c[1], 'stone_brick_wall'); b.set(c[0], y + 1, c[1], 'stone_brick_wall'); b.set(c[0], y + 2, c[1], lantern(False))
    # 꼭대기 신전(기단 밑은 colonnade_temple이 땅까지 채움)
    yb = colonnade_temple(b, PX, PZ, TOP + 1)
    # 아래 단 고딕 교회
    gothic_church(b, CX, CZ, CY)
    # 무덤 단(동쪽 비탈): 묘비·십자 묘비·석관(평평한 곳만)
    for _ in range(320):
        x, z = rng.randint(IX, IX + R), rng.randint(IZ - 40, IZ + R)
        if (x, z) not in HM or (x, z) in PH or (x, z) in inpad or HM[(x, z)] >= TOP - 1 or HM[(x, z)] < 3:
            continue
        y = HM[(x, z)] + 1
        if (x, y, z) in b.b:
            continue
        r = rng.random()
        if r < 0.5:
            b.set(x, y, z, 'stone_brick_wall'); b.set(x, y + 1, z, slab('stone_brick'))
        elif r < 0.8:
            b.set(x, y, z, 'stone_brick_wall'); b.set(x, y + 1, z, 'stone_brick_wall'); b.set(x + 1, y + 1, z, 'stone_button[face=wall,facing=east,powered=false]')
            b.set(x - 1, y + 1, z, 'stone_button[face=wall,facing=west,powered=false]')
        elif HM.get((x + 1, z)) == HM[(x, z)] and HM.get((x + 2, z)) == HM[(x, z)]:
            for k in range(3):
                b.set(x + k, y, z, 'polished_andesite')
            b.set(x + 1, y + 1, z, slab('stone_brick'))
    # 작은 영묘 여섯: 기단 밑을 땅까지 채움(뜬 바닥 없음)
    n = 0
    for _ in range(800):
        if n >= 6:
            break
        x, z = rng.randint(IX - R, IX + R), rng.randint(IZ - R, IZ + R)
        hs = [HM.get((x + dx, z + dz)) for dx in (-6, 0, 6) for dz in (-7, 0, 7)]
        if None in hs or max(hs) - min(hs) > 3 or max(hs) >= TOP - 1 or math.hypot(x - CX, z - CZ) < 50 \
                or any((x + dx, z + dz) in PH or (x + dx, z + dz) in inpad for dx in (-8, 0, 8) for dz in (-9, 0, 9)):
            continue
        y0 = max(hs) + 1
        for xx in range(x - 7, x + 8):
            for zz in range(z - 8, z + 9):
                for y in range(HM.get((xx, zz), y0), y0):
                    b.set(xx, y, zz, 'stone_bricks' if (xx in (x - 7, x + 7) or zz in (z - 8, z + 8)) else 'stone')
        small_mausoleum(b, x, z, y0)
        n += 1
    # 절벽 무덤 문(서쪽 절벽 밑): 기둥 둘 + 상인방 + 어두운 굴
    for _ in range(40):
        x, z = rng.randint(IX - R, IX - 50), rng.randint(IZ - R // 2, IZ + R // 2)
        if (x, z) not in HM or HM[(x, z)] < 16 or HM.get((x - 1, z), 99) > 8 or (x, z) in PH:
            continue
        y = HM[(x - 1, z)] + 1
        for dz in range(-2, 3):
            for dy in range(0, 5):
                for dx in range(0, 5):
                    b.b.pop((x + dx, y + dy, z + dz), None)
        for dz in (-3, 3):
            for dy in range(0, 6):
                b.set(x - 1, y + dy, z + dz, 'polished_andesite')
        for dz in range(-3, 4):
            b.set(x - 1, y + 6, z + dz, 'chiseled_stone_bricks')
    for x in range(IX - 122, IX - 104):                # 나루(얼음 위 돌 부두)
        for z in range(IZ + 116, IZ + 124):
            b.set(x, 0, z, 'stone_bricks' if (x + z) % 3 else 'polished_andesite')
    # 섬 둘레 쓰러진 기둥·잔해·열주 길 흔적
    for _ in range(14):
        x, z = rng.randint(IX - 90, IX + 90), rng.randint(IZ - 90, IZ + 90)
        if (x, z) in HM and (x, z) not in PH and (x, z) not in inpad:
            fallen_column(b, x, z, HM[(x, z)] + 1, rng.randint(5, 12), rng.choice(['x', 'z']))
    for _ in range(500):
        x, z = rng.randint(-LR, LR), rng.randint(-LR, LR)
        if (x, z) in HM and (x, z) not in PH:
            y = HM[(x, z)] + 1
            if (x, y, z) not in b.b:
                b.set(x, y, z, rng.choice(RUBBLE))
    # 얇은 눈·고드름
    for (x, y, z), s in list(b.b.items()):
        if name_of(s) in FULL and (x, y + 1, z) not in b.b and y >= 0 and nz(b, x, z, 12, 10) > -0.05 and not ((x, z) in PH and y == HM[(x, z)]):
            b.set(x, y + 1, z, st('snow', layers=rng.choice([1, 1, 2])))
    under = [(x, y, z) for (x, y, z), s in b.b.items() if name_of(s) in FULL and y >= 6 and (x, y - 1, z) not in b.b]
    for _ in range(600):
        x, y, z = rng.choice(under)
        for k in range(1, rng.randint(2, 4)):
            if (x, y - k, z) in b.b:
                break
            b.set(x, y - k, z, 'ice')
    return ruins3.done(b)


DESIGNS = [('ruin_snow_mohgwyn', '설원 모그윈 왕조(열주 영묘 신전·고딕 교회·무덤 비탈)', snow_mohgwyn)]
