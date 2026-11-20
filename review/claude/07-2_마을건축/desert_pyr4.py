"""사막 피라미드 4차(11/20 사용자 "크기가 비정상적으로 작음. 기존 월드맵 피라미드 크기의 0.9배, 보내는 파일 디자인 참고").

크기: 기존 월드맵 피라미드(큰 것 밑변 336·높이 144, 작은 것 202·86)의 0.9배 → 큰 것 밑변 302·높이 130, 작은 것 182·77.
참고 디자인(Downloads/pyramide.schem, 밑변 약 200·높이 약 90)에서 가져온 구조:
- 비탈진 넓은 받침 단(45°, 계단으로 매끈한 비탈) — 네 면 가운데에 큰 오르막 계단
- 받침 위를 한 바퀴 두른 열주 회랑(파피루스 기둥 세 줄, 바닥 물길, 지붕은 걷는 테라스 + 난간)
- 네 귀 작은 탑(금 갓돌), 네 면 가운데 튀어나온 입구 탑문(문 → 굴 → 큰 홀)
- 본체: 45° 계단 비탈 피라미드(띠 무늬), 중간 높이 둘레 턱(걷는 길·난간·네 면 작은 사당), 평평한 꼭대기 + 금 갓돌·작은 오벨리스크 넷
- 속: 기둥 숲 큰 홀(가운데 비움), 위층 방(물 고리·석관·금), 가운데 땅속 깊이 내려가는 갱도(사다리) → 맨 아래 보물방
- 둘레: 서쪽 모래 바다(바람 방향)
속은 겉 껍질(약 10칸)과 방·굴 벽만 짓는다(WorldEdit -a 로 붙이면 속은 원래 땅).
"""
import math
from kit2 import Build, st, stairs, slab, lantern, chain, name_of, FULL, M
from ruins3 import nz
import desert_pyr3 as P3
from desert_pyr3 import papyrus_column, obelisk, box, MURAL, BAND, PAVE, SS, sand_sea, settle

CORE = {'sandstone': 5, 'smooth_sandstone': 3, 'cut_sandstone': 1}
DIRS = ['south', 'east', 'north', 'west']


def T(k, u, v):
    """면 k(0 남·1 동·2 북·3 서)의 지역 좌표(u = 면을 따라, v = 가운데에서 바깥으로) → (x, z)."""
    return [(u, v), (v, -u), (-u, -v), (-v, u)][k]


def F(k, d):
    """지역 방향 → 실제 방향. d: 'out'(바깥) 'in'(안쪽) 'cw' 'ccw'."""
    i = {'out': 0, 'cw': 1, 'in': 2, 'ccw': 3}[d]
    return DIRS[(k + i) % 4]


def pyramid4(name, seed, P, H, podium_h, gallery_h):
    """P: 받침 반폭, H: 전체 높이. 반환 Build(원점 = 남쪽 가운데 앞, 땅 y=0)."""
    b = Build(name, seed)
    rng = b.rng
    Ytop_pod = podium_h                        # 받침 윗면 y(이 높이가 회랑 바닥)
    G = P - podium_h - 1                       # 받침 윗면 반폭
    W = int(round(max(14, int(G * 0.18)) * 1.5))   # 회랑(계단 위 1층 베란다) 깊이 — 11/21 사용자 "지금의 1.5배"
    B = G - W                                  # 피라미드 밑변 반폭(회랑 안쪽 벽)
    Yr = Ytop_pod + gallery_h                  # 회랑 지붕(테라스) 높이
    top_half = max(8, B - (H - Yr))            # 꼭대기 평평한 면 반폭
    SH = 10                                    # 껍질 두께
    # ---------- 1) 받침(45° 비탈) ----------
    for y in range(0, Ytop_pod):
        half = P - y
        for x in range(-half, half + 1):
            for z in range(-half, half + 1):
                d = max(abs(x), abs(z))
                if d < half - 6 and y < Ytop_pod - 3:
                    continue
                if d == half:
                    if abs(x) == abs(z):
                        s = 'cut_sandstone'
                    else:
                        f = ('west' if x > 0 else 'east') if abs(x) > abs(z) else ('north' if z > 0 else 'south')
                        s = stairs('sandstone', f)
                else:
                    s = M(b, CORE)() if y < Ytop_pod - 1 else ('cut_sandstone' if (x + z) % 9 else 'chiseled_sandstone')
                b.set(x, y, z, s)
    # 네 면 큰 오르막 계단(가운데 폭 23) + 양 볼 벽
    for k in range(4):
        for y in range(0, Ytop_pod):
            v = P - y
            for u in range(-11, 12):
                x, z = T(k, u, v)
                b.set(x, y, z, stairs('smooth_sandstone', F(k, 'in')))
            for u in (-13, -12, 12, 13):
                x, z = T(k, u, v)
                for yy in range(max(0, y - 1), y + 2):
                    b.set(x, yy, z, 'cut_sandstone')
        for su in (-1, 1):                                  # 계단 아래 작은 오벨리스크 한 쌍
            x, z = T(k, su * 17, P + 6)
            obelisk(b, x, z, 14 + (P // 30))
    # ---------- 2) 열주 회랑(받침 위 둘레) ----------
    y0 = Ytop_pod
    for x in range(-G, G + 1):
        for z in range(-G, G + 1):
            d = max(abs(x), abs(z))
            if d > B and d <= G:
                b.set(x, y0 - 1, z, M(b, PAVE)())
                if d in (B + 3, B + 4) and (abs(x) > 14 and abs(z) > 14 or min(abs(x), abs(z)) > 14):
                    b.set(x, y0 - 1, z, st('water', level=0)); b.set(x, y0 - 2, z, 'cut_sandstone')
    rows = [G - 1, G - 1 - round(W * 0.31), B + round(W * 0.3)]   # 깊어진 회랑에 맞춰 기둥 줄 간격도 1.5배
    col_h = gallery_h - 2                      # 기둥머리가 회랑 지붕 밑면(Yr-2)에 바로 닿게(11/21 "천장과 맞닿지 않음")
    for x in range(-G, G + 1):
        for z in range(-G, G + 1):
            d = max(abs(x), abs(z))
            if d not in rows:
                continue
            along = abs(x) if abs(z) == d else abs(z)
            if along % 7 != 0 or (min(abs(x), abs(z)) < 16):
                continue
            papyrus_column(b, x, z, col_h, w=1) if False else None
            for y in range(y0, y0 + col_h):
                b.set(x, y, z, 'chiseled_sandstone' if y in (y0, y0 + col_h - 1) else (MURAL[(y // 4 + along) % 5] if (y - y0) % 6 == 3 else 'cut_sandstone'))
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if dx or dz:
                        f = 'east' if dx < 0 else 'west' if dx > 0 else 'south' if dz < 0 else 'north'
                        b.set(x + dx, y0 + col_h - 1, z + dz, stairs('smooth_sandstone', f, 'top'))
    for x in range(-G - 1, G + 2):                          # 지붕(테라스) + 난간 + 처마
        for z in range(-G - 1, G + 2):
            d = max(abs(x), abs(z))
            if B < d <= G + 1:
                b.set(x, Yr - 2, z, 'cut_sandstone' if d < G + 1 else stairs('smooth_sandstone', ('west' if x > 0 else 'east') if abs(x) >= abs(z) else ('north' if z > 0 else 'south'), 'top'))
                b.set(x, Yr - 1, z, 'smooth_sandstone' if d < G + 1 else M(b, BAND)())
                if d == G + 1:
                    b.set(x, Yr, z, 'sandstone_wall')
            if B < d <= G and d == G - 4 and (x + z) % 14 == 0 and min(abs(x), abs(z)) > 16:
                b.set(x, Yr - 3, z, chain()); b.set(x, Yr - 4, z, lantern(True))
    # 회랑 안쪽 벽(피라미드 밑동) 벽화 띠
    for x in range(-B, B + 1):
        for z in range(-B, B + 1):
            d = max(abs(x), abs(z))
            if B - SH <= d <= B:
                for y in range(y0, Yr):
                    if d == B and (y - y0) % 7 in (3, 4):
                        s = MURAL[(x + z + y) % 5]
                    elif d == B:
                        s = 'smooth_sandstone' if (x + z) % 6 else 'chiseled_sandstone'
                    else:
                        s = 'sandstone'
                    b.set(x, y, z, s)
    # ---------- 3) 네 귀 작은 탑(금 갓돌) ----------
    for (sx, sz) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        cx, cz = sx * (G - 6), sz * (G - 6)
        th = 16
        for y in range(Yr, Yr + th):
            ins = (y - Yr) // 6
            for x in range(cx - 5 + ins, cx + 6 - ins):
                for z in range(cz - 5 + ins, cz + 6 - ins):
                    edge = x in (cx - 5 + ins, cx + 5 - ins) or z in (cz - 5 + ins, cz + 5 - ins)
                    if edge or y == Yr + th - 1:
                        b.set(x, y, z, M(b, BAND)() if (y - Yr) % 6 == 5 else 'cut_sandstone')
        for i, r in enumerate((3, 2, 1, 0)):
            for x in range(cx - r, cx + r + 1):
                for z in range(cz - r, cz + r + 1):
                    b.set(x, Yr + th + i, z, 'gold_block' if (x + z + i) % 3 else 'raw_gold_block')
        for (dx, dz) in ((0, 5), (0, -5), (5, 0), (-5, 0)):  # 네 면 문
            for y in range(Yr, Yr + 4):
                b.b.pop((cx + dx, y, cz + dz), None)
    # ---------- 4) 본체 피라미드(45°, 껍질) ----------
    for y in range(Yr, H + 1):
        half = B - (y - Yr)
        if half < top_half:
            break
        for x in range(-half, half + 1):
            for z in range(-half, half + 1):
                d = max(abs(x), abs(z))
                if d < half - SH and y < H - 2:
                    continue
                if d == half and half > top_half:
                    if abs(x) == abs(z):
                        s = 'cut_sandstone'
                    else:
                        f = ('west' if x > 0 else 'east') if abs(x) > abs(z) else ('north' if z > 0 else 'south')
                        s = stairs('smooth_sandstone' if (y // 3) % 5 else 'sandstone', f)
                elif (y - Yr) % 12 in (6,) and d >= half - 1:
                    s = M(b, BAND)()
                else:
                    s = M(b, CORE)()
                b.set(x, y, z, s)
    Ytop = Yr + (B - top_half)
    for x in range(-top_half, top_half + 1):                 # 꼭대기 면
        for z in range(-top_half, top_half + 1):
            b.set(x, Ytop, z, 'smooth_sandstone' if (x + z) % 5 else 'cut_sandstone')
    gh = min(6, top_half // 2)
    for i in range(gh):                                       # 금 갓돌(계단식)
        r = gh - 1 - i
        for x in range(-r - 1, r + 2):
            for z in range(-r - 1, r + 2):
                b.set(x, Ytop + 1 + i, z, 'gold_block' if (x + z + i) % 4 else 'raw_gold_block')
    for (sx, sz) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        obelisk(b, sx * (top_half - 2), sz * (top_half - 2), 8)
    # 중간 높이 둘레 턱(걷는 길 + 난간 + 네 면 작은 사당)
    yl = Yr + (Ytop - Yr) // 2
    hl = B - (yl - Yr)
    for x in range(-hl - 3, hl + 4):
        for z in range(-hl - 3, hl + 4):
            d = max(abs(x), abs(z))
            if hl < d <= hl + 3:
                b.set(x, yl - 1, z, 'cut_sandstone'); b.set(x, yl, z, 'smooth_sandstone_slab[type=bottom,waterlogged=false]' if d < hl + 3 else 'smooth_sandstone')
                b.set(x, yl - 2, z, stairs('smooth_sandstone', ('west' if x > 0 else 'east') if abs(x) >= abs(z) else ('north' if z > 0 else 'south'), 'top')) if d == hl + 3 else None
                if d == hl + 3:
                    b.set(x, yl + 1, z, 'sandstone_wall')
    for k in range(4):                                        # 네 면 작은 사당(문틀 + 석상 받침)
        for u in range(-4, 5):
            for y in range(yl + 1, yl + 8):
                x, z = T(k, u, hl)
                if abs(u) == 4 or y == yl + 7:
                    b.set(x, y, z, 'chiseled_sandstone' if y == yl + 7 else 'cut_sandstone')
                else:
                    b.b.pop((x, y, z), None)
        x, z = T(k, 0, hl - 2)
        b.set(x, yl + 1, z, 'gold_block')
    # ---------- 5) 네 면 입구 탑문 + 굴 ----------
    for k in range(4):
        for su in (-1, 1):
            for y in range(y0, Yr + 10):
                ins = (y - y0) // 7
                for u in range(su * 6, su * 15 + su, su):
                    if abs(u) > 15 - ins:
                        continue
                    for v in range(G - 6 + ins // 2, G + 4 - ins // 2):
                        x, z = T(k, u, v)
                        edge = abs(u) in (6, 15 - ins) or v in (G - 6 + ins // 2, G + 3 - ins // 2) or y == Yr + 9
                        if edge:
                            b.set(x, y, z, M(b, BAND)() if (y - y0) % 7 == 6 else ('cut_sandstone' if (v == G + 3 - ins // 2 and (y // 2 + u) % 5) else 'sandstone'))
        for u in range(-5, 6):                                # 문 위 상인방
            for v in range(G - 6, G + 4):
                x, z = T(k, u, v)
                for y in range(y0 + 13, Yr + 2):
                    b.set(x, y, z, 'cut_sandstone' if y < Yr + 1 else M(b, BAND)())
        x, z = T(k, 0, G + 4)
        b.set(x, y0 + 14, z, 'gold_block')
        for v in range(30, G + 4):                            # 굴(폭 7, 높이 12)
            for u in range(-3, 4):
                x, z = T(k, u, v)
                for y in range(y0, y0 + 12):
                    b.b.pop((x, y, z), None)
                b.set(x, y0 - 1, z, 'cut_sandstone' if (u + v) % 3 else 'chiseled_sandstone')
                if v < B and abs(u) == 3:
                    pass
            for u in (-4, 4):
                x, z = T(k, u, v)
                if v <= B:
                    for y in range(y0, y0 + 12):
                        b.set(x, y, z, MURAL[(v // 3) % 5] if y == y0 + 6 else 'cut_sandstone')
            x, z = T(k, 0, v)
            for u in range(-4, 5):
                xx, zz = T(k, u, v)
                if v <= B:
                    b.set(xx, y0 + 12, zz, 'cut_sandstone')
            if v % 10 == 0:
                b.set(x, y0 + 11, z, lantern(True))
    # ---------- 6) 큰 홀(기둥 숲) + 위층 방 + 갱도 + 보물방 ----------
    R = min(B - SH - 4, int(B * 0.62))
    hy1 = Yr + int((Ytop - Yr) * 0.3)                         # 홀 천장
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            for y in range(y0, hy1 + 1):
                if y == hy1 or max(abs(x), abs(z)) == R:
                    b.set(x, y, z, 'cut_sandstone' if y < hy1 else 'smooth_sandstone')
                else:
                    b.b.pop((x, y, z), None)
            b.set(x, y0 - 1, z, 'smooth_sandstone' if (x + z) % 4 else 'chiseled_sandstone')
    for x in range(-R + 7, R - 6, 10):                        # 기둥 숲(가운데 비움)
        for z in range(-R + 7, R - 6, 10):
            if max(abs(x), abs(z)) < 14:
                continue
            for y in range(y0, hy1):
                for dx in (0, 1):
                    for dz in (0, 1):
                        b.set(x + dx, y, z + dz, 'chiseled_sandstone' if y in (y0, hy1 - 1) else (MURAL[(y // 5 + x) % 5] if (y - y0) % 8 == 4 else 'cut_sandstone'))
    for (x, z) in ((0, 12), (0, -12), (12, 0), (-12, 0)):
        b.set(x, hy1 - 1, z, chain()); b.set(x, hy1 - 2, z, lantern(True))
    R2 = max(10, R // 2)                                     # 위층 방(물 고리·석관·금)
    cy0, cy1 = hy1 + 4, hy1 + 4 + max(14, (Ytop - hy1) // 3)
    for x in range(-R2, R2 + 1):
        for z in range(-R2, R2 + 1):
            for y in range(cy0, cy1 + 1):
                if y == cy1 or max(abs(x), abs(z)) == R2:
                    b.set(x, y, z, 'cut_sandstone' if y < cy1 else 'smooth_sandstone')
                else:
                    b.b.pop((x, y, z), None)
            d = max(abs(x), abs(z))
            b.set(x, cy0 - 1, z, st('water', level=0) if R2 - 4 <= d <= R2 - 3 else ('smooth_sandstone' if (x + z) % 3 else 'cut_sandstone'))
    box(b, -2, 2, cy0, cy0, -3, 3, 'polished_blackstone'); box(b, -1, 1, cy0 + 1, cy0 + 1, -2, 2, 'gold_block')
    for (x, z) in ((-R2 + 2, -R2 + 2), (R2 - 2, -R2 + 2), (-R2 + 2, R2 - 2), (R2 - 2, R2 - 2)):
        b.set(x, cy0, z, 'decorated_pot[facing=south,waterlogged=false,cracked=false]')
    for y in range(hy1 - 1, cy0):                             # 홀 → 위층: 가운데 계단 구멍 + 사다리
        for x in range(-2, 3):
            for z in range(-2, 3):
                b.b.pop((x, y, z), None)
    # 홀 바닥 → 위층 사다리: 갱도 구멍(가운데 ±4) 밖 z=-6 에 바닥부터 위층 바닥까지 한 줄(뒤 받침 기둥 z=-7)
    # (예전엔 갱도 구멍 위 천장에 매달려 바닥에서 닿지 않음 — 11/21 통행 검토)
    for y in range(y0, cy0):
        b.set(0, y, -7, 'cut_sandstone'); b.set(0, y, -6, st('ladder', facing='south', waterlogged=False))
    sy = -min(60, int(H * 0.45))                              # 갱도(땅속) + 보물방
    for y in range(sy, y0):
        for x in range(-5, 6):
            for z in range(-5, 6):
                d = max(abs(x), abs(z))
                if d == 5:
                    b.set(x, y, z, 'cut_sandstone' if y % 8 else 'chiseled_sandstone')
                elif d <= 4:
                    b.b.pop((x, y, z), None)
        b.set(0, y, 4, st('ladder', facing='north', waterlogged=False)); b.set(0, y, 5, 'cut_sandstone')
        if y % 12 == 0:
            b.set(0, y, -4, lantern(False))
    for x in range(-5, 6):                                    # 갱도 입구 난간(홀 바닥)
        for z in range(-5, 6):
            if max(abs(x), abs(z)) == 5:
                b.set(x, y0, z, 'sandstone_wall')
    b.b.pop((0, y0, 5), None)
    tr = 12
    for x in range(-tr, tr + 1):
        for z in range(-tr, tr + 1):
            for y in range(sy - 10, sy + 1):
                d = max(abs(x), abs(z))
                if d == tr or y in (sy - 10, sy):
                    b.set(x, y, z, MURAL[(x + z) % 5] if y == sy - 5 and d == tr else 'cut_sandstone')
                else:
                    b.b.pop((x, y, z), None)
    for x in range(-4, 5):
        for z in range(-4, 5):
            b.b.pop((x, sy, z), None)
    for y in range(sy - 9, sy + 1):                           # 갱도 사다리를 보물방 바닥까지(뒤 받침 기둥)
        b.set(0, y, 5, 'cut_sandstone'); b.set(0, y, 4, st('ladder', facing='north', waterlogged=False))
    for (x, z) in [(a, c) for a in range(-tr + 2, tr - 1, 3) for c in (-tr + 2, tr - 2)]:
        b.set(x, sy - 9, z, 'gold_block' if (x + z) % 2 else 'raw_gold_block')
        if (x // 3) % 2:
            b.set(x, sy - 8, z, 'gold_block')
    for (x, z) in ((-tr + 2, 0), (tr - 2, 0)):
        b.set(x, sy - 9, z, st('chest', facing='east' if x < 0 else 'west', type='single', waterlogged=False))
    for (x, z) in ((-6, -6), (6, -6), (-6, 6), (6, 6)):
        b.set(x, sy - 9, z, st('suspicious_sand', dusted=0))
    # ---------- 7) 서쪽 모래 바다 ----------
    top = {}
    for (x, y, z) in b.b:
        if y > top.get((x, z), -99):
            top[(x, z)] = y
    sand_sea(b, -P - int(P * 0.45), -P + int(P * 0.12), -P - 20, P + 20, max(8, podium_h + 4), top, span=(-P, P))
    settle(b)
    fl = b.floating()
    for p in fl:
        b.b.pop(p, None)
    print('  외톨이 정리', len(fl), '꼭대기 y', Ytop + gh)
    return P3.P2.center_front(b)


def great(seed=21):
    return pyramid4('큰 피라미드 4차', seed, P=151, H=130, podium_h=16, gallery_h=22)


def lesser(seed=22):
    return pyramid4('작은 피라미드 4차', seed, P=91, H=77, podium_h=10, gallery_h=16)


DESIGNS = [
    ('des4_pyr_great', '사막 큰 피라미드 4차(기존 0.9배: 밑변 302·높이 130, 참고 설계도 구조)', great),
    ('des4_pyr_lesser', '사막 작은 피라미드 4차(기존 0.9배: 밑변 182·높이 77, 같은 구조)', lesser),
    ('des_oasis_lake', '사막 오아시스 호수(2차 그대로)', P3.P2.oasis),
]
